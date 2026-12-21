"""EPİAŞ toplayıcı v1: kaynakları çekip CSV olarak kaydeder."""
import argparse
import logging
import sys
import time
from datetime import date, timedelta
from pathlib import Path

from eptr2 import EPTR2

# eptr2 anahtarı -> dosya adı (tarih aralığı alan kaynaklar)
TARIHLI = {
    "rt-gen": "rt_gen",
    "uevm": "uevm",
    "ren-ul-gen": "lisanssiz",
}
BEKLEME_SANIYE = 5     # istekler arası bekleme (siteden engel yememek için)
DENEME = 3             # her kaynak için en fazla deneme sayısı
DENEME_BEKLEME = 20    # denemeler arası bekleme (saniye)
OKUMA_TIMEOUT = 120    # cevap bekleme süresi (saniye)

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("collect")


def cek(eptr, anahtar, **param):
    """Hata olursa DENEME kez dener, aralarda bekler."""
    for deneme in range(1, DENEME + 1):
        try:
            return eptr.call(anahtar, read_timeout=OKUMA_TIMEOUT, **param)
        except Exception as e:
            log.warning("%s deneme %d/%d başarısız: %s", anahtar, deneme, DENEME, e)
            if deneme == DENEME:
                raise
            time.sleep(DENEME_BEKLEME)


def kaydet(df, klasor, ad, snapshot):
    """DataFrame'i CSV yazar. Aynı dosya varsa üzerine yazar (idempotent)."""
    df = df.copy()
    df["snapshot_tarihi"] = snapshot
    yol = klasor / f"{ad}.csv"
    df.to_csv(yol, index=False, encoding="utf-8-sig")
    log.info("%s: %d satır -> %s", ad, len(df), yol)


def main():
    dun = (date.today() - timedelta(days=1)).isoformat()
    ap = argparse.ArgumentParser()
    ap.add_argument("--start", default=dun, help="YYYY-MM-DD")
    ap.add_argument("--end", default=dun, help="YYYY-MM-DD")
    args = ap.parse_args()

    snapshot = date.today().isoformat()
    klasor = Path("data") / f"snapshot_tarihi={snapshot}"
    klasor.mkdir(parents=True, exist_ok=True)

    eptr = EPTR2(use_dotenv=True, recycle_tgt=True)  # bilgileri .env'den okur
    hatalar = []

    for anahtar, ad in TARIHLI.items():
        try:
            df = cek(eptr, anahtar, start_date=args.start, end_date=args.end)
            if df is None or len(df) == 0:
                log.warning("%s: veri boş geldi", ad)
            kaydet(df, klasor, f"{ad}_{args.start}_{args.end}", snapshot)
        except Exception as e:
            log.error("%s çekilemedi: %s", ad, e)
            hatalar.append(ad)
        time.sleep(BEKLEME_SANIYE)

    try:
        df = cek(eptr, "pp-list")  # santral listesi, tarih almaz
        kaydet(df, klasor, "santral_listesi", snapshot)
    except Exception as e:
        log.error("santral_listesi çekilemedi: %s", e)
        hatalar.append("santral_listesi")

    if hatalar:
        log.error("Hatalı kaynaklar: %s", hatalar)
        sys.exit(1)  # Actions'ta iş kırmızı yansın
    log.info("Bitti, hata yok.")


if __name__ == "__main__":
    main()