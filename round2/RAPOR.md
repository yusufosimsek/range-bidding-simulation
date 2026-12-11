# Aralıklı Batak: Pilot Oyunlar, Bot Simülasyonları ve Çıkarımsal Testler

*English version: [REPORT.md](REPORT.md)*

## 1. Amaç

Bu raporda aralıklı batak üç aşamada değerlendirilmiştir:

1. Arkadaşlarla oynanan pilot oyunlarda puanlamanın yarattığı sorunlar ve bunlar için yapılan düzeltmeler,
2. Batak, Oh Hell ve aralıklı batakta farklı beceri düzeyindeki botların karşılaştırıldığı simülasyonlar,
3. Hangi bilgi kaynağıyla (batak, Oh Hell, ikisi birden ya da doğrudan aralıklı batak) eğitilen botların daha başarılı olduğunu sınayan çıkarımsal istatistik testleri.

Bütün testlerde α = 0,05 alınmış, %95 güven aralıkları raporlanmıştır.

## 2. Pilot oyunlar ve puanlama düzeltmeleri

### 2.1 Oyun bilgisi

Aralık 2026'da 4 oyuncuyla iki el oynanmış, bir el ise hatalı dağıtım nedeniyle iptal edilmiştir. Kullanılan kurallar şunlardır:

- Herkes bir [alt, üst] aralığı söyler. Söylemeyen ya da pas diyen oyuncu 5–13 aralığını (ya da en düşük ihaleyi) söylemiş sayılır. "El almaz" (0–0) ihalesi de oyuna dahildir.
- Puan S = 10 × (13 − 2g) olarak hesaplanır (g = üst − alt). Aralığı tutturan +S, tutturamayan −S alır.

El kayıtları oyun kâğıdına şu biçimde tutulmuştur: her oyuncu için ihale ve genişlik (g) yazılmış, tutturulamayan ihalelerin önüne eksi işareti konmuştur. g ≥ 6 olan ihalelerde puan her durumda eksi olduğundan bu ihalelere işaret konmamıştır.

| El | Y | T | F | M |
|---|---|---|---|---|
| İptal edilen | 0–0 | — | — | 0–0 |
| 1 | 5–7, tutturamadı | 5–13 (pas) | 5–13 (pas) | 5–13 (pas) |
| 2 | 7–8, tutturamadı | **8–13, tutturdu** | 5–8, tutturamadı | 5–8, tutturamadı |

Bu kayıtlar S = 10 × (13 − 2g) formülüyle puana dönüştürülmüştür:

| El | Y | T | F | M |
|---|---|---|---|---|
| 1 | −90 | −30 | −30 | −30 |
| 2 | −110 | +30 | −70 | −70 |
| **Toplam** | **−200** | **0** | **−100** | **−100** |

Oyun iki elden sonra, oyuncuların sıkılması üzerine bırakılmış ve bir kazanan belirlenmemiştir. Kayıtlardan üç gözlem çıkarılmıştır:

- 1. elde üç oyuncu pas geçmiş ve varsayılan 5–13 aralığını almıştır. Toplam 13 el olduğundan üç oyuncunun birlikte en az 15 el alması olanaksızdır, ancak üçü de aynı sabit −30 puanı almıştır.
- 2. elde yalnızca geniş aralık söyleyen oyuncu (8–13) ihalesini tutturmuştur.
- Dar aralık söylenen beş ihalenin yalnızca biri tutturulmuş ve bütün toplam puanlar sıfır ya da eksi çıkmıştır. Botlarda ise ihalelerin %90'ından fazlası tutturulmaktadır. Bu karşıtlık, dar aralığın insan oyuncular için botlardan daha riskli olduğunu düşündürmektedir. Oyuncuların kısa sürede sıkılmasında, herkese ceza yazan bu yapının etkili olduğu değerlendirilmektedir.

### 2.2 Gözlenen sorunlar

1. **Aralık içinde fazladan alınan el puan getirmemektedir.** 7–12 aralığında 7 el alan ile 8 el alan aynı puanı almıştır. Bu durum bir sorun olarak değil, bilinçli bir tasarım tercihi olarak değerlendirilmiştir: hassasiyetin ödülü aralığın darlığında saklıdır ve oyuncu risk alıp nokta tahmini yapabilmektedir. Bu nedenle ek el puanı eklenmemiştir.
2. **Aralığı genişletmek bir sigorta işlevi görmektedir.** Simetrik puanlamada ceza da ödülle birlikte küçüldüğünden, 7–8 demesi beklenen bir oyuncu 8–13 diyerek olası cezasını −110'dan −30'a indirebilmiştir. Böylece aralığı genişletmek bedelli bir risk olmaktan çıkmış, yalnızca varyansı azaltan bir tercihe dönüşmüştür.
3. **Negatif puan sorunu ortaya çıkmıştır.** g ≥ 7 olduğunda S eksiye düşmektedir; örneğin 5–13 için S = 10 × (13 − 16) = −30'dur. Başarısızlıkta işaret çevrildiğinde bu değer +30 olacağından, bu ihalelerde sonuç ne olursa olsun −30 sabitlenmiştir. Bu da söz konusu ihaleleri anlamsız kılmıştır.
4. **Pas diyenin otomatik aralığı (5–13) bedava bir sigorta olmuştur.**

### 2.3 Yapılan düzeltmeler

| Sorun | Düzeltme |
|---|---|
| Genişletmenin cezayı küçültmesi | Başarısızlıkta genişlikten bağımsız olarak sabit **−50** |
| Negatif S | Genişliğe üst sınır: **g ≤ 6** |
| Bedava pas | Pas diyen tutturursa **0**, tutturamazsa **−50** alır |
| Aralık içindeki fazla eller | Değişiklik yapılmamıştır (bilinçli tasarım tercihi) |

Yeni puanlamada S yalnızca ödülün büyüklüğünü belirlemekte, cezayı değiştirmemektedir. Simülasyonlar (Bölüm 4.4), eski puanlamanın genişletmeyi gerçekten teşvik ettiğini doğrulamıştır.

## 3. Yöntem

### 3.1 Kurallar

| | 4 kişi | 3 kişi |
|---|---|---|
| Deste | 52 kart, 13'er | 2'ler çıkarılır, 48 kart, 16'şar |
| Batak en düşük ihale | 5 | 6 |

- **Batak:** En yüksek ihaleyi veren koz rengini seçer. Renge uyma, yükseltme ve koz çakma zorunlulukları uygulanmıştır. İhaleyi tutturan aldığı el kadar puan alır, tutturamayan −ihale alır. Savunmada hiç el alamayan da −ihale alır.
- **Oh Hell:** Sabit el büyüklüğüyle (13/16) oynanır. Herkes tam el sayısını söyler, son söyleyen toplamı el sayısına eşitleyemez. Tutturan 10 + ihale, tutturamayan 0 alır.
- **Aralıklı batak:** Puanlama Bölüm 2.3'teki düzeltilmiş kurallarla yapılmıştır. En yüksek alt sınırı veren oyuncu kozu seçer. Oyun batak zorunluluklarıyla oynanır, muafiyet kuralı uygulanmamıştır.

### 3.2 Botlar

Botların kart seçimi Monte Carlo aramayla (PIMC) yapılmıştır. Bilinmeyen kartlar rastgele dağıtılmış ve olası her kart için oyun sonuna kadar oynatılmıştır. İhale kararı için her bot, elinin özelliklerinden (koz uzunluğu, koz onörleri, yan as ve papazlar) kaç el alacağının dağılımını kendi eğitim oyunlarından öğrenmiştir.

| Grup | Oyun düzeyi | Eğitim |
|---|---|---|
| A (amatör) | Sezgisel kurallar, hamlelerin %20'si rastgele | 20.000 aralıklı batak |
| M (orta) | PIMC, 3 olası dağılım | 40.000 batak + 40.000 Oh Hell |
| EB (batak uzmanı) | PIMC, 16 olası dağılım | 80.000 batak |
| EO (Oh Hell uzmanı) | PIMC, 16 olası dağılım | 80.000 Oh Hell |
| E (iki oyunda uzman) | PIMC, 16 olası dağılım | 80.000 batak + 80.000 Oh Hell |
| Eh (hibrit uzmanı) | PIMC, 16 olası dağılım | 80.000 aralıklı batak |

### 3.3 Veri setleri

- **Karşılaşma simülasyonları (Bölüm 4):** Homojen ve karışık masalardan oluşan 38 yapılandırma, her biri 40.000 el.
- **Çalışma A, bağımsız örneklem (Bölüm 5):** Yalnızca aralıklı batak oynanmıştır. Her masada incelenen gruptan bir odak bot ve referans olarak orta seviye (M) rakipler yer almıştır. Her grup kendi 40.000 elini oynamıştır (6 grup × 2 masa büyüklüğü = 480.000 odak el).
- **Çalışma B, eşleştirilmiş (Bölüm 5):** Altı grup, üç oyunun her birinde **aynı 20.000 eli** oynamıştır (6 × 3 × 2 = 720.000 odak el). Eşleştirme, her elin kovaryatlarının gruplar arasında aynı olmasıyla doğrulanmıştır.

Bağımlı değişkenler şunlardır: puan, göreli puan (odak puanı eksi rakiplerin ortalaması), ihaleyi tutturma (tutturdu/tutturamadı), eli kazanma, 12 ellik maçı kazanma, aralık genişliği ve sapma (aralığın dışında kalan el sayısı). Kovaryatlar onör puanı (A=4, K=3, Q=2, J=1) ve en uzun renk uzunluğudur.

## 4. Bulgular I: Karşılaşma simülasyonları

### 4.1 Beceri en çok Oh Hell'de belirleyicidir

![Beceri farkı](out/figures/skill_gap_by_game.png)

| Uzman − amatör farkı (SD birimi) | Batak | Oh Hell | Aralıklı batak |
|---|---|---|---|
| 4 kişi (E-M-A-A) | 0,18 | 0,32 | 0,23 |
| 3 kişi (E-M-A) | 0,28 | 0,52 | 0,14 |

### 4.2 Batak zorunlulukları arama derinliğinin etkisini sınırlamaktadır

Batakta uzman ile orta seviye arasında fark bulunamamıştır (4 kişide −0,01 ile +0,02 SD arası). Oh Hell'de ise uzman, orta seviyeden 0,13–0,16 SD öndedir. Renge uyma, yükseltme ve koz çakma zorunlulukları seçenekleri daralttığından, derin aramanın sağladığı avantaj küçülmektedir. Bu bulgu, muafiyet kuralının test edilmesini anlamlı kılmaktadır.

### 4.3 Aktarım mı, doğrudan eğitim mi

Aralıklı batakta doğrudan eğitilmiş uzmanlar (Eh), aktarımla oynayan uzmanları (E) küçük ama anlamlı bir farkla geçmiştir. Maç kazanma oranları 4 kişide 0,30'a 0,20'dir. Eh daha dar aralıklar söylemiştir (g 2,15'e karşı 2,53).

### 4.4 Puanlama

![İhale genişliği](out/figures/hybrid_width_old_vs_new.png)

| 4 uzman | Ortalama g | g ≥ 4 payı | Başarı |
|---|---|---|---|
| Yeni puanlama (−50) | 2,54 | %3,9 | %92,8 |
| Eski puanlama (simetrik) | 2,97 | %14,3 | %95,2 |

Eski puanlama geniş ihalelerin payını yaklaşık dört katına çıkarmış, böylece pilot oyunlardaki sigortalanma davranışı doğrulanmıştır. Yeni puanlamada ise ihalelerin %95'inden fazlası g = 2–3 aralığında yoğunlaşmış ve başarı oranı %90'ın üzerine çıkmıştır. 10 × (H − 2g) eğrisinin dar aralığı yeterince ödüllendirmediği görülmüştür.

## 5. Bulgular II: Çıkarımsal testler

Bütün testler `analysis/inferential_tests.ipynb` defterinde yer almaktadır. 133 testin tamamı `out/stats/all_tests.csv` dosyasına aktarılmıştır.

> **Örneklem büyüklüğüne ilişkin uyarı:** Grup başına 20.000–40.000 el bulunduğundan çok küçük farklar bile anlamlı çıkmaktadır. Bu nedenle her sonuç, etki büyüklüğüyle birlikte yorumlanmıştır.

![Grup ortalamaları](out/figures/study_a_group_means.png)

### 5.1 Betimsel istatistikler (Çalışma A, aralıklı batak)

| Grup | 4 kişi: puan [%95 GA] | Tutturma | Ort. g | 3 kişi: puan [%95 GA] | Tutturma | Ort. g |
|---|---|---|---|---|---|---|
| A | 59,3 [58,8; 59,8] | 0,849 | 2,54 | 74,1 [73,5; 74,6] | 0,833 | 3,04 |
| M | 66,5 [66,1; 66,9] | 0,904 | 2,55 | 80,5 [80,0; 80,9] | 0,891 | 3,18 |
| EB | 70,7 [70,4; 71,1] | 0,933 | 2,52 | 86,1 [85,7; 86,5] | 0,928 | 3,17 |
| EO | 69,6 [69,2; 70,1] | 0,873 | 2,14 | 86,8 [86,3; 87,4] | 0,861 | 2,54 |
| E | 69,8 [69,4; 70,1] | 0,929 | 2,54 | 85,4 [85,0; 85,9] | 0,911 | 3,07 |
| Eh | **71,4** [71,0; 71,8] | 0,888 | 2,15 | **89,1** [88,6; 89,7] | 0,861 | 2,42 |

### 5.2 Varsayım kontrolleri

- **Levene:** Varyanslar homojen değildir (4 kişi W = 320,4; 3 kişi W = 925,7; p < 0,001). Bu nedenle Welch ANOVA ve Games–Howell testleri de raporlanmıştır.
- **Shapiro–Wilk:** 5.000 ellik alt örneklemlerde normallik reddedilmiştir. Puan dağılımı birkaç değerde toplandığından bu beklenen bir sonuçtur. Ancak grup başına N = 40.000 olduğundan merkezî limit teoremi gereği ortalamaların örneklem dağılımı normaldir. Parametrik olmayan Kruskal–Wallis testi de ayrıca uygulanmıştır.

### 5.3 Tek yönlü ANOVA, Welch ANOVA ve Kruskal–Wallis

| Test | 4 kişi | 3 kişi |
|---|---|---|
| ANOVA | F(5; 239.994) = 477,4; p < 0,001; η² = 0,010; ω² = 0,010 | F = 474,5; p < 0,001; η² = 0,010 |
| Welch ANOVA | F(5; 111.678) = 407,8; p < 0,001 | F(5; 111.585) = 408,6; p < 0,001 |
| Kruskal–Wallis | H(5) = 12.406; p < 0,001; ε² = 0,052 | H(5) = 23.979; p < 0,001; ε² = 0,100 |

Gruplar arasındaki fark bütün testlerde anlamlı bulunmuştur. Ancak puan varyansının yalnızca yaklaşık %1'i gruplarla açıklanmaktadır. Varyansın büyük kısmı kartların dağılımından kaynaklanmaktadır. Sıra temelli testte etkinin daha büyük çıkması, farkın uç değerlerden çok tipik ellerde ortaya çıktığını göstermektedir.

**Çoklu karşılaştırmalar (Games–Howell):** 15 ikili karşılaştırmanın 13'ü anlamlı bulunmuştur. Anlamlı olmayan çiftler şunlardır: 4 kişide EB–Eh ve EO–E, 3 kişide EB–EO ve EB–E. Tukey HSD testi de aynı tabloyu vermiştir (`out/stats/study_a_tukey.csv`).

### 5.4 Planlı karşılaştırmalar: Welch t ve iki oran z testleri

Bonferroni düzeltmesi uygulanmıştır (α/6 = 0,0083). d, Cohen etki büyüklüğüdür.

| Karşılaştırma | 4 kişi: t (d) | 3 kişi: t (d) | Tutturma oranı farkı (4 / 3 kişi) |
|---|---|---|---|
| E − Eh | −5,80*** (−0,04) | −10,34*** (−0,07) | +0,041*** / +0,050*** |
| EB − EO | 3,81*** (0,03) | −2,10 (−0,01), anlamsız | +0,060*** / +0,067*** |
| E − EB | −3,85*** (−0,03) | −2,28 (−0,02), anlamsız | −0,004, anlamsız / −0,017*** |
| E − EO | 0,57, anlamsız | −3,89*** (−0,03) | +0,056*** / +0,050*** |
| M − E | −12,49*** (−0,09) | −15,49*** (−0,11) | −0,025*** / −0,020*** |
| A − M | −23,38*** (−0,17) | −17,47*** (−0,12) | −0,055*** / −0,058*** |

\*\*\* Bonferroni düzeltmesinden sonra p < 0,001.

Ortalamalar için z testi, anakütle varyansının bilinmesini gerektirir. Bu çalışmada bilinen bir varyans bulunmadığından ortalamalar t testiyle karşılaştırılmıştır. z testi yalnızca, varyansın H₀ tarafından belirlendiği (p₀(1 − p₀)/n) oran testlerinde uygulanmıştır.

**Tek örneklem z testi:** Bütün grupların el kazanma oranı 1/n'nin anlamlı olarak üzerindedir (p < 0,001). Bunun nedeni, beraberliklerin kazanç sayılmasıdır (aynı aralığı tutturan oyuncular aynı puanı alabilmektedir). Bu yüzden asıl karşılaştırma ölçütü olarak M grubunun oranı (4 kişide 0,498) kullanılmıştır.

### 5.5 Ki-kare bağımsızlık testleri

| Kategorik sonuç × grup | 4 kişi | 3 kişi |
|---|---|---|
| İhaleyi tutturdu / tutturamadı | χ²(5) = 2.277; V = 0,097 | χ²(5) = 2.400; V = 0,100 |
| Eli kazandı / kaybetti | χ²(5) = 10.422; V = 0,208 | χ²(5) = 2.934; V = 0,111 |
| 12 ellik maçı kazandı / kaybetti | χ²(5) = 726,6; V = 0,191 | χ²(5) = 689,5; V = 0,186 |
| Aralık genişliği sınıfı (≤2 / 3 / ≥4) | χ²(10) = 19.894; V = 0,204 | χ²(10) = 63.946; V = 0,365 |

Bütün testlerde p < 0,001'dir. En güçlü ilişki ihale genişliğiyle bulunmuştur (orta–büyük etki). Düzeltilmiş standart artıklar, Eh ve EO gruplarının dar aralıkta (g ≤ 2), A, M, EB ve E gruplarının ise g = 3 ve üzerinde yoğunlaştığını göstermektedir.

### 5.6 ANCOVA: el gücü kontrol edildiğinde

| | 4 kişi | 3 kişi |
|---|---|---|
| Grup etkisi | F(5; 239.992) = 485,1; p < 0,001; kısmi η² = 0,010 | F = 482,0; p < 0,001; kısmi η² = 0,010 |
| Onör puanı | F = 1,12; p = 0,289, anlamsız | F = 1.363; p < 0,001 |
| En uzun renk | F = 3.479; p < 0,001 | F = 3.089; p < 0,001 |
| Hata varyansındaki azalma | %1,4 | %1,8 |

Kovaryatlar hata varyansını yalnızca %1,4–1,8 oranında azaltmıştır. 4 kişilik masada onör puanı puanı hiç yordamamaktadır. Bu, oyun tasarımı açısından önemli bir bulgudur: aralıklı batakta oyuncu ihalesini eline göre ayarladığından, güçlü kart almak yüksek puan getirmemektedir. **Puanı belirleyen, elin gücü değil, o gücün ne kadar doğru tahmin edildiğidir.**

### 5.7 İki yönlü ANOVA: grup × masa büyüklüğü

Puanlar masa büyüklüğü içinde z-standartlaştırıldıktan sonra grup etkisi F(5; 479.988) = 941,3 (p < 0,001; kısmi η² = 0,010) olarak bulunmuştur. Etkileşim F(5; 479.988) = 10,6 (p < 0,001) ile anlamlı, ancak kısmi η² = 0,0001 ile önemsiz düzeydedir. Grupların sıralaması 3 ve 4 kişide büyük ölçüde aynıdır, ancak 3 kişide EO yükselmektedir.

### 5.8 MANOVA ve MANCOVA

Bağımlı değişkenler puan, genişlik, alınan el sayısı ve sapmadır.

| | 4 kişi: Pillai (F) | Wilks λ | 3 kişi: Pillai (F) | Wilks λ |
|---|---|---|---|---|
| MANOVA | 0,110 (F = 1.361) | 0,891 | 0,218 (F = 2.765) | 0,785 |
| MANCOVA (+ onör puanı, en uzun renk) | 0,123 (F = 1.521) | 0,879 | 0,241 (F = 3.073) | 0,764 |

Bütün testlerde p < 0,001'dir. Grupların sonuç profilleri tek tek ANOVA'ların gösterdiğinden belirgin biçimde ayrışmaktadır (Pillai 0,11–0,24). Bu ayrışmanın kaynağı yalnızca puan değil, oyun tarzıdır: dar aralık ve yüksek risk ile geniş aralık ve güvenli oyun arasındaki fark. Kovaryatlar eklendiğinde hata matrisi küçülmüş ve grup etkisi güçlenmiştir. Onör puanı çok değişkenli profili güçlü biçimde yordamaktadır (Pillai 0,37–0,41), çünkü alınan el sayısını belirlemektedir.

### 5.9 Eşleştirilmiş gözlemler (Çalışma B)

**Tek yönlü tekrarlı ölçümler ANOVA'sı** (Greenhouse–Geisser düzeltmeli; ε = 0,95–1,00) ve **Friedman testi**:

| Oyun | 4 kişi: F (kısmi η²) | Friedman W | 3 kişi: F (kısmi η²) | Friedman W |
|---|---|---|---|---|
| Batak | 293,4 (0,006) | 0,013 | 567,5 (0,013) | 0,033 |
| Oh Hell | 254,1 (0,010) | 0,009 | 483,1 (0,019) | 0,020 |
| Aralıklı batak | 258,2 (0,008) | 0,041 | 204,3 (0,006) | 0,101 |

Bütün testlerde p < 0,001'dir.

**İki yönlü tekrarlı ölçümler ANOVA'sı (grup × oyun):**

- Grup etkisi: 4 kişide F = 759,9; 3 kişide F = 1.111,4 (p < 0,001).
- **Etkileşim:** 4 kişide F(10; 199.990) = 11,5 (p < 0,001; kısmi η² = 0,0002); 3 kişide F = 64,7 (p < 0,001; kısmi η² = 0,0013).

Bir grubun üstünlüğü oynanan oyuna göre değişmektedir. Göreli puanların ortalaması (4 kişi) şöyledir:

| | A | M | EB | EO | E | Eh |
|---|---|---|---|---|---|---|
| Batak | −0,55 | 0,00 | 0,23 | 0,37 | 0,15 | 0,43 |
| Oh Hell | −1,07 | 0,02 | 1,06 | 0,86 | 0,86 | 1,04 |
| Aralıklı batak | −7,59 | −0,11 | 3,88 | 3,27 | 3,14 | 4,27 |

**Eşleştirilmiş t testleri (aralıklı batak, Bonferroni):**

| Karşılaştırma | 4 kişi: t (dz) | 3 kişi: t (dz) |
|---|---|---|
| E − Eh | −2,89* (−0,02) | −5,77*** (−0,04) |
| EB − EO | 1,50, anlamsız | −3,32** (−0,02) |
| E − EB | −2,23, anlamsız | −2,91* (−0,02) |
| E − EO | −0,32, anlamsız | −5,78*** (−0,04) |
| M − E | −9,18*** (−0,06) | −10,09*** (−0,07) |
| A − M | −18,00*** (−0,13) | −10,75*** (−0,08) |

\* p < 0,0083; \*\* p < 0,001; \*\*\* p < 0,0001.

**Cochran Q ve McNemar testleri (tutturdu/tutturamadı):** Altı grubun tutturma oranları her oyunda anlamlı olarak farklıdır (Q(5) = 1.292–2.473; p < 0,001). McNemar testlerine göre E ile EB arasında tutturma farkı yalnızca 4 kişide anlamsızdır (p = 0,39). Diğer bütün karşılaştırmalar anlamlıdır.

### 5.10 Testlerin ortak sonucu

1. **Beceri düzeyi en güçlü ayırıcıdır.** Sıralama A < M < (EB ≈ EO ≈ E) ≤ Eh biçimindedir ve bütün tasarımlarda aynıdır. En büyük adım amatörden orta seviyeye geçiştir (d ≈ 0,12–0,17), ardından ortadan uzmana geçiş gelmektedir (d ≈ 0,06–0,11).
2. **Hangi oyunda eğitildiği ikincil önemdedir.** EB, EO ve E arasındaki farklar ya anlamsızdır ya da d ≈ 0,02–0,04 düzeyindedir. İki oyunda birden eğitilmek (E), tek oyun uzmanlarını geçmemiştir. Bunun olası nedeni, ihale modelinin basit olması ve iki kaynaktan gelen bilginin ortalamasının alınmasıdır.
3. **Doğrudan aralıklı batak deneyimi küçük ama tutarlı bir avantaj sağlamaktadır.** Eh, bütün tasarımlarda E'yi geçmiştir (d ≈ 0,02–0,07). Eh bunu daha dar aralıkla ve daha düşük tutturma oranıyla başarmaktadır. Yani bu oyuna özgü öğrenilen şey, risk almanın ne zaman karşılığını verdiğidir.
4. **EB ve EO aynı puana farklı yollardan ulaşmaktadır.** EO dar aralık ve yüksek riskle (tutturma %87), EB geniş aralık ve güvenli oyunla (tutturma %93) oynamaktadır. Ki-kare ve MANOVA bu üslup farkını açıkça göstermektedir.
5. **El gücü puanı neredeyse hiç belirlememektedir** (ANCOVA). Aralıklı batak, şans oyunundan çok tahmin oyunu olarak işlemektedir.

## 6. Genel sonuç

Bulgular, aralıklı batağın batak, Oh Hell ya da her ikisinde deneyimli oyuncular tarafından kolayca kavranabilecek bir oyun olduğuna işaret etmektedir. Bu oyunlardan aktarılan bilgiyle oynayan uzman botlar, aralıklı batağı hiç oynamamış olmalarına karşın amatör ve orta düzeydeki botları açık farkla geçmiş, doğrudan bu oyunda eğitilen uzmanın ise yalnızca küçük bir farkla gerisinde kalmıştır. El gücü puanı neredeyse hiç yordamamaktadır. İyi kart gelmesi avantaj sağlamamakta, puanı elin ne kadar doğru tahmin edildiği belirlemektedir. Bu yönüyle oyun, mantığa ve tahmine dayalı, deneyimle gelişen bir oyundur. Şans ise iyi kart gelmesinden değil, kartların masada nasıl düşeceğine ilişkin belirsizlikten kaynaklanmaktadır. Bu nedenle beceri farkı tek bir elde değil, uzun maçlarda belirginleşmektedir. Bulgular botlara dayandığından, insan oyuncular için aynı sonucun geçerliliği pilot oyunlarla sınanmalıdır.

## 7. Sonraki adımlar

1. Dar aralığı daha cömert ödüllendiren puan eğrileri test edilmelidir (örneğin 10·H/(g + 1)). Hedef başarı oranı %60–75 bandı olarak belirlenebilir.
2. Muafiyet kuralı aynı tasarımla test edilmelidir: uzman ile orta seviye arasındaki fark büyüyor mu?
3. Pilot oyunların puan çizelgeleri eklenmeli ve insan oyuncuların genişlik tercihleri botlarla karşılaştırılmalıdır.

## 8. Sınırlılıklar

- Botlar insan davranışının modelleri değildir. PIMC, bilgi kümesi sorunları nedeniyle gerçek uzmanları tam olarak yansıtmaz.
- İhale modeli basit özniteliklere dayanmaktadır. Bu durum, eğitim kaynağının etkisini küçük göstermiş olabilir.
- Bölüm 4'teki karşılaşma simülasyonlarının tohum değerleri sabitlenmemiştir. Bölüm 5 ve sonrası için tohumlar sabittir.
- Pilot gözlemler iki elden oluşmaktadır ve nicel bir çıkarım için yeterli değildir.
- Ham veriler sıkıştırılmış olarak `data/` klasöründedir. Bölüm 4'ün verileri (`round2_match_runs.tar.gz`) sabit tohumla üretilmediğinden yalnızca bu arşivden elde edilebilir. Bölüm 5'in verileri (`round2_study_a_b.tar.gz`) ayrıca `run_stats_study.sh` ile aynı tohumlarla yeniden üretilebilir.
