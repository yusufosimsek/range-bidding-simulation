# Aralıklı İhale Simülasyonu

Batak ve Oh Hell ailesi el alma (trick-taking) oyunları için önerilen yeni kuralların Monte Carlo simülasyonu ve istatistiksel analizi.

[English](README.md)

## Soru

Klasik Oh Hell ve Batak'ta oyuncular alacakları el sayısını tek bir sayıyla söylemektedir. Bu projede tahminin bir aralık olarak verildiği (ör. 3–5) bir puanlama önerilmiş ve şu sorular sınanmıştır:

- Oyuncular hangi genişlikte aralık söylemeyi seçer, bu seçim oyunun gerilimini korur mu?
- Aralık genişliği tutturma olasılığını ne kadar değiştirir?
- Önerilen kural modülleri (koz kesmeme, koz açılışında serbest atış, kör el sayısı) oyunu nasıl etkiler?

Kuralların tamamı [`docs/rules_tr.md`](docs/rules_tr.md) dosyasında yer almaktadır.

## Temel bulgular (ilk tur)

Kurallara göre oynayan botlarla 36.300 el (104.800 tahmin) simüle edilmiştir.

| Bulgu | Değer |
| --- | --- |
| Serbest seçimde en sık söylenen genişlik | 3 (%62,7, %95 GA [61,2; 64,4]) |
| Tutturulan tahmin oranı (mevcut formül) | %96,9; dört oyuncunun birlikte tutturduğu el %88 |
| Genişliğin her adımında tutturma olasılığındaki artış | OR = 2,78 [2,71; 2,84] |
| Uygun elde 0–0 tahmininin isabeti | %85,1 (diğer nokta tahminleri %49,0), p < 0,001 |
| Modül 2'nin deklaranın aldığı ele etkisi | −0,31 el, p_Holm = 0,001 |
| Modül 2'nin Batak'ta "herkes pas" sıklığına etkisi | 4,08 kat, p < 0,001 |
| Deklaran çarpanı ×2'nin batmaya etkisi | Yok (OR = 1,03, p = 0,65) |
| Motor doğrulaması (el bozma olasılığı) | Simülasyon %7,74, kesin %7,55, p = 0,36 |

![Genişlik ve isabet](reports/figures/tr/f2_width_hit_rate.png)

Mevcut formülün fazla cömert olduğu, oyuncuların 3–4 genişliğe yığılıp neredeyse her elde tutturduğu gösterilmiştir. Ayrıntılı analiz [`reports/analysis_report_tr.md`](reports/analysis_report_tr.md) dosyasındadır.

## İkinci tur: beceri düzeyleri, pilot oyunlar ve çıkarımsal testler

İkinci tur ([`round2/`](round2/)), üç beceri düzeyinde arama temelli (PIMC) botlar içeren bir C motorunu, insan oyuncularla oynanan ilk pilot oyunları ve kapsamlı bir çıkarımsal test setini içermektedir. Rapor: [`round2/RAPOR.md`](round2/RAPOR.md) · testler: [`round2/analysis/inferential_tests.ipynb`](round2/analysis/inferential_tests.ipynb).

- **Pilot:** Simetrik puanlamanın geniş "sigorta" ihalelerini ve pas geçmeyi teşvik ettiği görülmüştür. Kurallar buna göre değiştirilmiştir: tutturulamayan ihaleye sabit −50, genişlik için g ≤ 6 sınırı, pas için 0 / −50.
- **Beceri:** Beceri düzeyi, bot gruplarını bütün testlerde ayırmaktadır (A < M < uzmanlar ≤ aralıklı batak uzmanı; ANOVA F = 477, p < 0,001, η² = 0,010). Botun hangi oyundan öğrendiği (batak, Oh Hell ya da ikisi) çok daha az önemlidir.
- **Şans ve tahmin:** El gücü puanı neredeyse hiç yordamamaktadır (ANCOVA: hata varyansında −%1,4). Puanı elin gücü değil, ne kadar doğru tahmin edildiği belirlemektedir.

![İkinci tur grup ortalamaları](round2/out/figures/study_a_group_means.png)

## Yöntem

- **Botlar:** Her oyuncu, kendi elini bilerek kalan kartları 40 kez rastgele dağıtıp kaç el alacağının dağılımını tahmin eder ve beklenen puanı en yüksek aralığı seçer. Oyun sırasında hedefine göre el almaya ya da kaçmaya çalışır.
- **Bağımlılık:** Aynı eldeki oyuncular bağımsız olmadığından güven aralıkları el kümeleri üzerinden bootstrap ile, regresyon standart hataları küme-sağlam olarak hesaplanır.
- **Testler:** Rao-Scott düzeltmeli ki-kare, küme-sağlam lojistik ve Poisson regresyonu, Fisher kesin testi, eşleştirilmiş t ve Wilcoxon, Kruskal-Wallis, Brown-Forsythe; çoklu karşılaştırmalarda Holm düzeltmesi.
- **Doğrulama:** 10 birim testi ve kesin olarak hesaplanan el bozma olasılığıyla karşılaştırma.

## Klasör yapısı

```
src/            oyun motoru (engine.py) ve oyunlar (games.py)
experiments/    ilk turun tüm deneyleri, sabit tohumlarla
data/           ham sonuçlar (game_a.csv, game_b.csv)
analysis/       01_statistical_analysis.ipynb, 02_figures.ipynb (yorumlar İngilizce ve Türkçe)
reports/        raporlar (EN ve TR), stats.json, figures/en ve figures/tr
tests/          kural birim testleri
docs/           kural metni (EN ve TR)
```

## Çalıştırma

```bash
pip install -r requirements.txt
python experiments/run_experiments.py      # 2 çekirdekte ~6 dk, data/ klasörünü üretir
cd analysis
jupyter nbconvert --to notebook --execute --inplace 01_statistical_analysis.ipynb   # reports/stats.json
jupyter nbconvert --to notebook --execute --inplace 02_figures.ipynb                # reports/figures/
cd ..
python -m pytest tests
```

Notebook'lar Jupyter'da açılıp hücre hücre de çalıştırılabilir.

## Sınırlar

Botlar rakiplerin tahminini bozmaya çalışmamaktadır; gerçek masada isabet oranlarının daha düşük çıkması beklenmektedir. Bulgular tasarım kararları için yön göstericidir, kesin değerler pilot oyunlarla belirlenecektir.

## Kaynaklar

- Parlett, D. (1990). *The Oxford Guide to Card Games*. Oxford University Press.
- Parlett, D. (1991). *A History of Card Games*. Oxford University Press.
- McLeod, J. *Card Game Rules – pagat.com* (Rıfkı, Oh Hell, Exact Bidding Group).

## Yazar

Yusuf Onur Şimşek · [github.com/yusufosimsek](https://github.com/yusufosimsek)

Lisans: MIT
