import argparse
import os
import sys
import time
import warnings
from datetime import date, timedelta

import pandas as pd
from eptr2 import EPTR2

BEKLEME_SANIYE = 5      # istekler arası bekleme (site engellemesin)
DENEME = 3
DENEME_BEKLEME = 20
OKUMA_TIMEOUT = 120

# anahtar -> (dosya adı, daily modda kaç gün geriye)
TARIHLI = {
    "rt-gen": ("rt_gen", 60),
    "uevm": ("uevm", 90),
    "ren-ul-gen": ("lisanssiz", 90),
}


def cek(eptr, anahtar, **param):
    """Tek çağrı, hata olursa DENEME kez dener."""
    for i in range(1, DENEME + 1):
        try:
            return eptr.call(anahtar, read_timeout=OKUMA_TIMEOUT, **param)
        except Exception as e:
            warnings.warn(f"{anahtar} {param} deneme {i}/{DENEME} hata: {e}")
            if i == DENEME:
                raise
            time.sleep(DENEME_BEKLEME)


def parcala(bas, bit, chunk):
    """bas..bit aralığını chunk günlük parçalara böler."""
    while bas <= bit:
        son = min(bas + timedelta(days=chunk - 1), bit)
        yield bas, son
        bas = son + timedelta(days=1)


def cek_parcali(eptr, anahtar, bas, bit, chunk):
    parcalar = []
    for b, s in parcala(bas, bit, chunk):
        df = cek(eptr, anahtar, start_date=str(b), end_date=str(s))
        print(f"  {anahtar} {b}..{s}: {len(df)} satır")
        parcalar.append(df)
        time.sleep(BEKLEME_SANIYE)
    return pd.concat(parcalar, ignore_index=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["manual", "daily"], default="manual")
    ap.add_argument("--start")
    ap.add_argument("--end")
    ap.add_argument("--chunk", type=int, default=7, help="parça başına gün")
    ap.add_argument("--gun", type=int, help="daily modda geriye gün sayısını ezer (test için)")
    a = ap.parse_args()

    bugun = date.today()
    dun = bugun - timedelta(days=1)
    eptr = EPTR2(use_dotenv=True, recycle_tgt=True)
    cikis = os.path.join("data", f"snapshot_tarihi={bugun}")
    os.makedirs(cikis, exist_ok=True)
    hatali = []

    for anahtar, (ad, gun) in TARIHLI.items():
        if a.mode == "daily":
            bit = dun
            bas = dun - timedelta(days=(a.gun or gun) - 1)
        else:
            bit = date.fromisoformat(a.end) if a.end else dun
            bas = date.fromisoformat(a.start) if a.start else bit
        try:
            print(f"{anahtar}: {bas}..{bit}")
            df = cek_parcali(eptr, anahtar, bas, bit, a.chunk)
            df["snapshot_tarihi"] = str(bugun)
            yol = os.path.join(cikis, f"{ad}_{bas}_{bit}.csv")
            df.to_csv(yol, index=False, encoding="utf-8-sig")  # üzerine yazar = idempotent
            print(f"-> {yol}: {len(df)} satır")
        except Exception as e:
            print(f"HATA {anahtar}: {e}")
            hatali.append(anahtar)

    # santral listesi her gün tam
    try:
        df = cek(eptr, "pp-list")
        df["snapshot_tarihi"] = str(bugun)
        yol = os.path.join(cikis, "santral_listesi.csv")
        df.to_csv(yol, index=False, encoding="utf-8-sig")
        print(f"-> {yol}: {len(df)} satır")
    except Exception as e:
        print(f"HATA pp-list: {e}")
        hatali.append("pp-list")

    if hatali:
        print("Başarısız kaynaklar:", hatali)
        sys.exit(1)


if __name__ == "__main__":
    main()