# Kural metni

Bu dosyada simülasyonda kullanılan kurallar özetlenmiştir. İlk turun puan formülü ile sonradan önerilen güncel formül ayrıca belirtilmiştir. İngilizcesi: [rules_en.md](rules_en.md).

## Ortak kurallar

- Standart 52'lik deste; As en büyük, 2 en küçük.
- 4 kişide 13'er kart; 3 kişide 16'şar kart ve 4 kart gömü (deklarana).
- Elinde hiç vale, kız ya da papaz bulunmayan oyuncu varsa kartlar yeniden dağıtılır.
- Açılan renk izlenir; geçebilen geçmek zorundadır (yükseltme).
- Renk yoksa koz atılır; masada koz varsa ve daha büyüğü varsa üstüne çıkılır, yoksa alttan koz atılır.

## Oyun A – Aralıklı Oh Hell

- Deklaran her elde sırayla değişir ve yalnızca kozu belirler; ihale yoktur.
- Deklaranın solundan başlayarak herkes bir aralık [a, b] söyler; deklaran en son söyler.
- g = b − a (aralığın genişliği), n = oynanan el sayısı.
- **İlk turun formülü:** tutarsa +10 · (n − g), tutmazsa −10 · (n − g).
- **Güncel öneri (ikinci turdan sonra):** D = 10 · (n − 2g); tutarsa +D, tutmazsa −|D|. Böylece dar aralık ödüllendirilir, 7 ve üstü genişlik tutsa da eksi yazar.

## Oyun B – Aralıklı Batak

- İhale aralıkla verilir; alt sınır en az 5 (3 kişide 8). Daha dar aralık daha yüksek ihaledir, eşit genişlikte alt sınırı yüksek olan kazanır.
- İhaleyi alan kozu seçer ve ilk eli açar. Diğer oyuncular aldıkları her el için +10 alır.
- Deklaran: tutarsa +10 · (n − g), tutmazsa −10 · (n − g). İlk turda ×2 çarpanı da denenmiş, gereksiz bulunmuştur.

## Modüller

| Modül | Kural |
| --- | --- |
| M1 | Renk yoksa koz atmak yalnızca eli alabilecek bir koz varsa zorunludur (Call Break'ten aktarım). |
| M2 | Koz açıldığında masadaki en büyük kozu geçemeyen oyuncu istediği kartı atar. |
| M3 | M2'nin tüm renklere genişletilmesi: açılan rengi geçemeyen renk izlemek zorunda değildir. |
| M4 | Deklaran el sayısını k (1–13) seçer; kör sürümde kartları görmeden seçer, kalan kartlar sırayla çekilip değiştirilir. |
| M5 | Toplanan kartlara King cezalarının onda biri ödül olarak yazılır (kupa papazı +32, kız +10, papaz ve vale +6, diğer kupalar +3). |

## King eki

Koz ellerine ihale getirilir (alt sınır 5). Deklaran tutarsa +50 × alınan el, batarsa −50 × ihale yazar.
