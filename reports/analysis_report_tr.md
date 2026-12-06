# Aralıklı İhale Simülasyonu: İlk Turun İstatistiksel Analizi

## 1. Amaç

Bu raporda, Batak ve Oh Hell ailesine önerilen aralıklı ihale kurallarının ilk Monte Carlo turu incelenmiştir. Önce oyunların sonuçları tanımlayıcı istatistiklerle özetlenmiş, ardından tasarım kararlarına temel oluşturan bulgular hipotez testleriyle sınanmıştır. Tüm sayılar `analysis/01_statistical_analysis.ipynb` ile üretilmiş ve `reports/stats.json` dosyasında saklanmıştır. İngilizce sürüm: [analysis_report_en.md](analysis_report_en.md).

## 2. Veri ve yöntem

**Veri.** Toplam 36.300 el oynatılmıştır: Aralıklı Oh Hell (Oyun A) için 28.300 el ve 104.800 oyuncu tahmini, Aralıklı Batak (Oyun B) için 8.000 el. Deneyler dört gruptadır:

| Deney | İçerik | El sayısı |
| --- | --- | --- |
| E1 | Zorunlu aralık genişliği (g = 0–6), 4 ve 3 kişi | 16.800 |
| E2 | Oyun A, beş modül bileşimi, serbest seçim ve g = 1 | 8.000 |
| E3 | Oyun B, beş modül bileşimi × deklaran çarpanı (×1, ×2) | 8.000 |
| E4 | Modül 4 kör sürüm, el sayısı k = 1–13 | 3.500 |

**Botlar.** Her oyuncunun elindeki el sayısı tahmini, kendi eli bilinirken kalan kartların 40 kez rastgele dağıtılmasıyla elde edilmiştir. Aralık, bu dağılım altında beklenen puanı en yüksek yapacak biçimde seçilmiştir. Oyun sırasında botlar hedefe göre oynamaktadır: aralığın altındayken el almaya, içindeyken ya da üstündeyken kaçmaya çalışılmaktadır.

**Bağımlılık düzeltmesi.** Aynı eldeki oyuncular aynı dağıtımı paylaştığından gözlemler bağımsız değildir. Bu nedenle güven aralıkları eller üzerinden küme bootstrap ile (2.000 tekrar), regresyon standart hataları el kümelerine göre sağlam (cluster-robust) olarak hesaplanmıştır. Ki-kare testlerine Rao-Scott tasarım etkisi düzeltmesi uygulanmış, çoklu karşılaştırmalarda Holm düzeltmesi kullanılmıştır. Anlamlılık düzeyi α = 0,05 alınmıştır.

**Motor doğrulaması.** Simülasyon motorunun kart dağıtımı, kombinatorik olarak hesaplanabilen bir olasılıkla sınanmıştır (H9). Ayrıca el oynama kuralları 10 birim testiyle (`tests/`) denetlenmiştir.

## 3. Tanımlayıcı bulgular

![Genişlik seçimi](figures/tr/f1_width_choice.png)

Serbest seçimde (Oyun A, temel kurallar, 3.200 tahmin) tahminlerin %62,7'si 3 genişlikte, %32,6'sı 4 genişlikte verilmiştir. 2 ve 5 genişlikler birlikte %5'in altında kalmış, nokta tahmini hiç seçilmemiştir. Tahminlerin %96,9'u tutturulmuş, dört oyuncunun birlikte tutturduğu el oranı %88 olmuştur.

![Genişlik ve isabet](figures/tr/f2_width_hit_rate.png)

Oyuncuların belirli bir genişliği söylemeye zorlandığı deneyde isabet oranı, 4 kişide nokta tahmininde %49,4 iken 2 genişlikte %90,6'ya, 4 genişlikte %97,8'e çıkmıştır. 3 kişide aynı değerler %37,7, %83,8 ve %97,6'dır.

| Oyun B (temel) | ×1 | ×2 |
| --- | --- | --- |
| Batma oranı | %21,0 | %19,1 |
| Deklaranın ortalama puanı | +64,2 | +137,7 |
| Rakiplerin ortalama puanı | +23,8 | +23,8 |
| 100 elde herkesin pas geçtiği dağıtım | 7,1 | 6,0 |

## 4. Çıkarımsal testler

| | Hipotez | Test | Sonuç | Karar |
| --- | --- | --- | --- | --- |
| H1 | Serbest seçimde genişlikler eşit dağılmaz; en sık 3 söylenir | Rao-Scott χ², küme bootstrap | χ²(3) = 3.340, p < 0,001; p₃ − p₄ farkı %95 GA [27,2; 33,2] puan | Kabul |
| H1b | Deklaran rolü genişlik seçimini etkiler | Küme-sağlam EKK | β = 0,02 el, p = 0,33 | Red |
| H2 | Genişlik arttıkça isabet artar | Küme-sağlam lojistik regresyon | Her genişlik adımında OR = 2,78 [2,71; 2,84], p < 0,001 | Kabul |
| H3 | 0–0 tahmini diğer nokta tahminlerinden daha kolay tutar | Fisher kesin testi, küme-sağlam lojit | %85,1 (n = 47) ile %49,0; OR = 5,57 [2,49; 12,46], p < 0,001 | Kabul |
| H4 | Oyun A'da deklaran dezavantajlıdır | Eşleştirilmiş t, Wilcoxon | Puan farkı −8,2 [−11,7; −4,7], t(799) = −4,63, p < 0,001; d_z = −0,16; Wilcoxon p = 0,054 | Zayıf kabul |
| H5 | Modül 2 deklaranın aldığı eli azaltır | Kruskal-Wallis, Welch t + Holm | H = 37,2, p < 0,001; M2: −0,31 el (p_Holm = 0,001); M1: fark yok (p_Holm = 0,58) | Kabul |
| H6 | Deklaran çarpanı (×2) batma oranını değiştirir | Lojistik regresyon (modül kontrollü) | OR = 1,03 [0,92; 1,15], p = 0,65 | Red |
| H7 | Modül 2, Batak'ta herkesin pas geçtiği dağıtımları artırır | Poisson regresyonu | Oran oranı = 4,08 [3,52; 4,74], p < 0,001 | Kabul |
| H8 | Kör sürümde el sayısı küçüldükçe puan oynaklığı azalır | Brown-Forsythe, Spearman | W = 37,3, p < 0,001; ρ = 1,00 (7 nokta) | Kabul |
| H9 | Simülasyondaki el bozma sıklığı kesin olasılıkla uyuşur | Binom testi | 4 kişi: %7,74 [7,35; 8,14] ile kesin %7,55, p = 0,36; 3 kişi: p = 0,75 | Uyumlu |

### 4.1 Genişlik seçimi (H1)

Genişliklerin eşit dağıldığı sıfır hipotezi kesin biçimde reddedilmiştir. 3 genişliğin payı (%62,7, GA [61,2; 64,4]) 4 genişliğin payından (%32,6, GA [31,0; 34,2]) anlamlı olarak yüksektir. Seçimlerin %95,3'ü bu iki genişlikte toplanmıştır. Deklaranın ortalama genişliği (3,32) diğer oyunculardan (3,30) farklı bulunmamıştır. Bu bulgu, mevcut puan formülünde (10 · (n − g)) genişliği daraltmanın getirisinin isabet kaybını karşılamadığını göstermektedir.

### 4.2 Genişlik ve isabet (H2)

Lojistik modelde genişliğin her bir adım artışı isabet olasılığını 2,78 kat artırmıştır. 4 kişilik oyunda isabet, 3 kişiliğe göre 1,62 kat daha olasıdır (OR GA [1,54; 1,71]). Deklaran rolünün isabete etkisi bu deneyde bulunmamıştır (OR = 1,00, p = 0,91). Genişliği kategorik alan modelle karşılaştırıldığında doğrusal logit varsayımı reddedilmiştir (LR χ²(5) = 54,2, p < 0,001); bu yüzden Bölüm 3'teki genişlik başına oranlar temel bulgu olarak alınmalıdır.

### 4.3 0–0 tahmini (H3)

Eli uygun olan oyuncunun 0–0 söylediği 47 durumda isabet %85,1'dir (Clopper-Pearson GA [71,7; 93,8]). Diğer nokta tahminlerinde bu oran %49,0'dır. Fark yükseltme kuralına rağmen anlamlıdır. Ancak 0–0'ın yalnızca eli buna uygun olduğunda seçildiği unutulmamalıdır; bulgu, "0 tutturmak kolaydır" biçiminde değil, "uygun elde 0 tahmini güvenilirdir" biçiminde okunmalıdır.

### 4.4 Deklaranın konumu (H4)

Oyun A'da deklaran el başına ortalama 8,2 puan geride kalmıştır. Etki küçüktür (d_z = −0,16) ve dağılımdan bağımsız Wilcoxon testinde sınırda kalmaktadır (p = 0,054). Deklaran diğer oyunculardan ortalama 2,05 el fazla almaktadır, fakat aldığı el sayısının dağılımı daha geniş değildir (SS 1,82 ile 1,84, Brown-Forsythe p = 0,27). Deklaranın 49 ıskasından 48'i üst sınırın aşılmasından kaynaklanmıştır. Dezavantajın kaynağı belirsizlik değil, kozu elinde tutan oyuncunun fazladan el almaktan kaçamamasıdır.

### 4.5 Modüllerin etkisi (H5)

![Modüller](figures/tr/f3_module_declarer_tricks.png)

Modül bileşimleri deklaranın aldığı eli anlamlı biçimde değiştirmiştir. Temel kurala göre Modül 2 deklaranın elini 0,31, Modül 1 ile birlikte 0,39 azaltmıştır (Holm düzeltmeli p sırasıyla 0,001 ve < 0,001). Modül 1'in tek başına etkisi bulunmamıştır. Modül 3 eklendiğinde deklaranın eli temel düzeye dönmüş (+0,10, p_Holm = 0,58), isabet ise en çok bu bileşimde düşmüştür (OR = 0,32, p < 0,001). Modül 2 koz çekmeyi zayıflatmakta, Modül 3 ise oyunu öngörülemez kılmaktadır.

### 4.6 Oyun B: çarpan ve pas (H6, H7)

Deklaran çarpanının ×2 yapılması ne batma oranını (OR = 1,03, p = 0,65) ne de seçilen aralık genişliğini (Mann-Whitney p = 0,45) değiştirmiştir. Çarpan yalnızca deklaranın payını büyütmektedir: ×1'de bile deklaran bir rakibin 2,79 katı puan almaktadır. Bu nedenle ×1 yeterli görülmüştür.

Modül 2 açıkken herkesin pas geçtiği dağıtım sayısı 4,08 kat artmıştır (100 elde 6,6'dan 26,5'e). Modül 3'ün azaltıcı etkisi (oran oranı 0,38) bu tasarımda yalnızca Modül 2 ile birlikte görüldüğünden ayrı olarak yorumlanamaz.

### 4.7 Kör sürümde el sayısı (H8)

![Kör sürüm](figures/tr/f4_blind_k_volatility.png)

Puanın standart sapması k = 1'de 6,1'den k = 13'te 37,1'e çıkmış, varyansların eşitliği reddedilmiştir (Brown-Forsythe p < 0,001). Öndeki oyuncunun kısa el seçerek farkı koruyabileceği öngörüsü doğrulanmıştır. Standart sapma en yüksek puana (10k) bölündüğünde ilişki tek yönlü değildir (k = 1'de 0,61, k = 9'da 0,20, k = 13'te 0,29); kısa ellerde mutlak oynaklık düşerken göreli oynaklık yüksektir.

### 4.8 Motor doğrulaması (H9)

Herhangi bir oyuncunun elinde vale, kız ya da papaz bulunmaması olasılığı içerme-dışlama ilkesiyle kesin olarak hesaplanmıştır: 4 kişide %7,55, 3 kişide %1,82. Simülasyondaki oranlar (%7,74 ve %1,77) bu değerlerden ayırt edilememiştir (p = 0,36 ve 0,75). Dağıtım mekanizmasının doğru çalıştığı kabul edilmiştir.

## 5. Sonuç

İlk tur, mevcut aralık formülünün fazla cömert olduğunu istatistiksel olarak ortaya koymuştur: oyuncular 3–4 genişliğe yığılmakta ve neredeyse her elde tutturmaktadır. Formüle bir darlık katsayısı eklenmesi gerekmektedir; bu düzeltme ikinci turda sınanmıştır. Modül 2'nin koz çekmeyi zayıflattığı doğrulanmış, ancak Batak'ta ihaleyi tıkadığı görülmüştür. Deklaran çarpanının ×2 yapılması gereksiz bulunmuştur.

## 6. Sınırlar

- Botlar kendi hedeflerine oynamakta, fakat rakiplerin tahminini bozmaya çalışmamaktadır. Gerçek masada isabet oranlarının daha düşük çıkması beklenmektedir.
- El tahmini, herkesin el almaya oynadığı varsayımıyla yapılmaktadır. Bu varsayım düşük tahminlerin (özellikle 0–0) az seçilmesine yol açmaktadır.
- Koz seçimi, kart değiştirme ve ihale stratejileri basit kurallara dayanmaktadır.
- Bulgular tasarım kararları için yön göstericidir; kesin değerler pilot oyunlarla belirlenecektir.
