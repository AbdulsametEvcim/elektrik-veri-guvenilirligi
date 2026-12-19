# ⚡ Türkiye Elektrik Verisi Güvenilirlik Platformu

EPİAŞ Şeffaflık Platformu'ndaki elektrik üretim verilerinin güvenilirliğini ölçmeyi amaçlayan bir veri mühendisliği projesidir. Gerçek zamanlı (ön) üretim verisinin, sonradan kesinleşen uzlaştırma verisinden ne kadar saptığını ve verilerin zaman içinde nasıl revize edildiğini inceler.

## 🎯 Problem

EPİAŞ, üretim verisini önce gerçek zamanlı olarak yayımlar; kesinleşmiş değerler ise sonradan gelir. Bu iki veri arasındaki fark, ve verinin sonradan değişmesi, kullanıcıların bu rakamlara ne kadar güvenebileceğini belirler. Bu proje, bu farkı günlük kopyalar (snapshot) tutarak ve veri kalitesi kurallarıyla sistematik olarak ölçmeyi hedefler.

## 📡 Veri Kaynakları

Tüm kaynaklar EPİAŞ Şeffaflık Platformu'ndan `eptr2` kütüphanesi ile alınır.

| Kaynak | eptr2 anahtarı | Açıklama |
|---|---|---|
| ⏱️ Gerçek zamanlı üretim | `rt-gen` | Kaynak bazında saatlik ön üretim verisi |
| ✅ UEVM | `uevm` | Uzlaştırmaya esas veriş miktarı |
| ☀️ Lisanssız üretim | `ren-ul-gen` | Lisanssız üretim besleme miktarı |
| 🏭 Santral listesi | `pp-list` | Santral bilgileri |

## 📁 Proje Yapısı

```
elektrik-veri-guvenilirligi/
├── src/            Python kodu (toplayıcı)
├── sql/            Analiz sorguları
├── notebooks/      Bronze, Silver, Gold katmanları
├── tests/          Testler
└── docs/           Dokümantasyon
```

## 🛠️ Kurulum

Gereksinimler: Python 3.11+ ve EPİAŞ Şeffaflık Platformu hesabı.

```bash
git clone https://github.com/AbdulsametEvcim/elektrik-veri-guvenilirligi.git
cd elektrik-veri-guvenilirligi
python -m venv .venv
.venv\Scripts\Activate.ps1        # Windows PowerShell
pip install eptr2 python-dotenv pandas
```

Kök dizinde `.env` dosyası oluşturup EPİAŞ bilgilerinizi girin (bu dosya depoya eklenmez):

```
EPTR_USERNAME=kullanici_adi
EPTR_PASSWORD=sifre
```

## ▶️ Kullanım

```bash
python src/collect.py --start 2024-10-15 --end 2024-10-15
```

Çıktılar `data/snapshot_tarihi=<çekilme tarihi>/` klasörüne CSV olarak yazılır. Aynı komut tekrar çalıştırıldığında aynı dosyaların üzerine yazılır, veri çoğalmaz. Bir kaynak çekilemezse program hata koduyla sonlanır.

## 🚧 Proje Durumu

| Aşama | Durum |
|---|---|
| Toplayıcı (`collect.py`), 4 kaynak | ✅ Tamamlandı |
| GitHub Actions ile günlük otomatik toplama | 🗓️ Planlanan |
| RT–UEVM fark analizi (SQL) | 🗓️ Planlanan |
| Bronze / Silver / Gold katmanları | 🗓️ Planlanan |
| Veri kalitesi kuralları ve testler | 🗓️ Planlanan |
| Dashboard | 🗓️ Planlanan |

## 🔍 Doğrulama

Toplayıcı çıktısı, 15.10.2024 tarihli veriler için sitedeki ekranla karşılaştırılmıştır: saat 12:00 satırında RT toplamı 29.463,10 ve UEVM toplamı 36.866,70 olarak birebir eşleşir.