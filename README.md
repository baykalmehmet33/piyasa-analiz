# Piyasa Teknik Analiz

Nasdaq 100, S&P 500, Dow Jones ve Altın için günlük / haftalık / aylık teknik analiz paneli:
WMA 5/20/50/200, Parabolik SAR, RSI(14), trend çizgileri, destek/direnç ve otomatik formasyon tespiti
(çift tepe/dip, OBO / ters OBO, boğa/ayı bayrağı, fincan-kulp / ters fincan-kulp, boğa/ayı tuzağı).
Yardımcı grafikler: ABD 10Y faizi, DXY, Brent.

- Site: `site/index.html` (tek dosya, statik)
- Veri: `scripts/fetch_data.py` Yahoo Finance'ten çeker; GitHub Action hafta içi seans saatlerinde 30 dakikada bir çalışıp siteyi yeniden yayınlar.
- Elle güncelleme: Actions → "Veriyi güncelle ve yayınla" → Run workflow.

Yatırım tavsiyesi değildir.
