# Çelik Kubbe İFF - Elektro-Optik Renk Uzayı Tabanlı Dost-Düşman Ayrım Altsistemi

Bu depo, çok katmanlı hava savunma mimarisi (Çelik Kubbe) konsepti altında, alçak irtifa tehditlerinin elektro-optik kamera verileriyle **dost (mavi tonları) ve düşman (kırmızı tonları)** olarak sınıflandırılmasını sağlayan saf yazılım tabanlı bilgisayarla görü altsistemine aittir. Proje, donanımdan bağımsız olarak saf Python ve OpenCV üzerinde çalışmaktadır.

* **Başarı Ölçütü:** Doğruluk en az %75.

---

## 1. İşleme Hattı (Pipeline) Blok Şeması

```text
[USB Kamera / Canlı Akış] 
       ↓
[Ön İşleme: BGR → HSV Renk Uzayı Dönüşümü]
       ↓
[Morfolojik Filtreleme (Gürültü ve Arka Plan Temizliği)]
       ↓
[Kontur Analizi & Renk Eşikleme Kararı]
       ↓
[Sınıflandırma ve Arayüz Çıktısı (Dost / Düşman / FPS)]

* **Renk Uzayları:** RGB ve HSV yapılandırmaları değerlendirilmiştir; CIE-LAB renk uzayı henüz denenmedi.


2. Donanım ve Sistem Gereksinimleri
Bu altsistem herhangi bir harici mikrodenetleyici (STM32 vb.) veya özel gömülü kart gerektirmez; tamamen ana bilgisayar kaynaklarını kullanır.

Kamera: 720p veya 1080p, min. 30 FPS USB Web Kamera

Aydınlatma: Sabit kontrollü LED masa lambası (Test ortamı aydınlatma standardizasyonu için)

Sabitleme: Masaüstü mini tripod

İşlem Birimi: Standart PC (CPU tabanlı işleme yeterlidir, harici GPU zorunlu değildir)



3. Veri Seti Açıklaması
Örneklem Boyutu: İlk aşamada 10 adet standartlaştırılmış test karesi üzerinden doğrulama yapılmıştır.

Işık Koşulları:

Standart İç Mekan Aydınlatması

Düşük Işık / Gölgeli Koşullar

Etiket Biçimi: Görüntülerdeki hedef nesneler manuel olarak etiketlenmiş (Ground Truth) ve tahmin sonuçları ile karşılaştırılarak Confusion Matrix (Karışıklık Matrisi) metrikleri üretilmiştir.

Veri Depolama: Büyük ölçekli test veri seti harici bulut depolama alanında tutulmakta olup, repoda yalnızca örnek test kareleri yer almaktadır.

## Veri Seti

Bu çalışmada dost (`dost`), düşman (`dusman`) ve hedef bulunmayan (`yok`) sınıfları için kontrollü ışık ve düşük ışık koşullarında eşit sayıda kare toplanmıştır. Çekimler farklı mesafe ve açılarda yapılarak `dosya,gercek_sınıf` sütunlarına sahip `data/etiketler.csv` dosyasıyla manuel olarak etiketlenmiştir. Büyük ham veri seti yerine örnek kareler ve etiket tablosu kullanılmaktadır.



4. Kurulum
1-Projeyi çalıştırmak için sisteminizde Python yüklü olmalıdır.

git clone [https://github.com/kullaniciadi/celik-kubbe-iff-vision.git](https://github.com/kullaniciadi/celik-kubbe-iff-vision.git)
cd celik-kubbe-iff-vision

2-Gerekli kütüphaneleri yükleyin (Önerilen: Python 3.x):

pip install opencv-python numpy


5. Nasıl Çalıştırırım?

Ana betiği çalıştırmak ve kameradan canlı renk tabanlı IFF analizi almak için:
python main.py
(Not: Kamera indeksini değiştirmek için cv2.VideoCapture(0) parametresini güncelleyebilirsiniz.)


6. Arayüz ve Entegrasyon Sözleşmesi (Interface Contract)
Bu altsistem, üst seviye komuta-kontrol simülasyon yazılımlarıyla veya diğer takım üyelerinin modülleriyle şu sözleşme üzerinden haberleşir:

Girdi:

cv2 video yakalama akışı (frame) veya diskten okunan test görselleri.

Çıktı (Arayüz Verisi):

Her kare için tespit edilen nesnenin sınıfı (Dost / Düşman), güven skoru ve işleme süresi (ms).

Konsol log çıktısı ve OpenCV GUI penceresi üzerinde bounding box (sınırlayıcı kutu) çizimleri.


7. İlk Deneysel Performans ve Doğrulama Sonuçları
İlk pilot ölçüm sonuçları (10 adet test karesi, ortalama işlem süresi: 61 ms / kare):

================================================================================
ÇELİK KUBBE C2 SİMYASUONİ - DENEYSEL PERFORMANS VE DOĞRULAMA RAPORU
================================================================================

8. Test ve Ölçüm Sonuçları

Veri setinde toplam **20** kare bulunmaktadır (**mavi 6**, **kırmızı 8**, **hedef dışı 6**; **standart ışık 10**, **düşük ışık 10**). Etiket ve tahmin kayıtları `data/etiketler.csv.txt` dosyasında tutulmuş, metrikler `src/olcum.py` ile hesaplanmıştır.

### 1. Karmaşıklık Matrisi (D / Y ve TP / FP / FN / TN)

Her ışık koşulunda **7 hedef nesne** (`4 kırmızı`, `3 mavi`) ve **3 hedef dışı nesne** (`siyah/gri`) test edilmiştir. Tüm yapılandırmalarda yanlış alarm (`FP = 0`) oluşmamış ve hedef dışı 3 nesne hatasız elenmiştir (`TN = 3`).

| Işık Koşulu | Mod | Doğru / Yanlış | TP | FP | FN | TN |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: |
| `standart` | `rgb_filtresiz` | `8D / 2Y` | 5 | 0 | 2 | 3 |
| `standart` | `rgb_filtreli` | `5D / 5Y` | 2 | 0 | 5 | 3 |
| `standart` | `hsv_filtresiz` | `9D / 1Y` | 6 | 0 | 1 | 3 |
| `standart` | `hsv_filtreli` | `10D / 0Y` | 7 | 0 | 0 | 3 |
| `dusuk` | `rgb_filtresiz` | `8D / 2Y` | 5 | 0 | 2 | 3 |
| `dusuk` | `rgb_filtreli` | `8D / 2Y` | 5 | 0 | 2 | 3 |
| `dusuk` | `hsv_filtresiz` | `10D / 0Y` | 7 | 0 | 0 | 3 |
| `dusuk` | `hsv_filtreli` | `9D / 1Y` | 6 | 0 | 1 | 3 |

### 2. Performans Metrikleri ve Kare Alma Süreleri

* **Doğruluk (`Accuracy`):** $(TP + TN) / 10$
* **Kesinlik (`Precision`):** $TP / (TP + FP)$
* **Duyarlılık (`Recall`):** $TP / (TP + FN)$

| Işık Koşulu | Mod | Doğruluk (`D`) | Kesinlik (`K`) | Duyarlılık (`Du`) | Kare Alma Süresi |
| :--- | :--- | :---: | :---: | :---: | :---: |
| `standart` | `rgb_filtresiz` | `%80.0` | `%100.0` | `%71.4` | `30.72 ms` |
| `standart` | `rgb_filtreli` | `%50.0` | `%100.0` | `%28.6` | `28.50 ms` |
| `standart` | `hsv_filtresiz` | `%90.0` | `%100.0` | `%85.7` | `29.30 ms` |
| `standart` | `hsv_filtreli` | `%100.0` | `%100.0` | `%100.0` | `27.40 ms` |
| `dusuk` | `rgb_filtresiz` | `%80.0` | `%100.0` | `%71.4` | `126.05 ms` |
| `dusuk` | `rgb_filtreli` | `%80.0` | `%100.0` | `%71.4` | `142.30 ms` |
| `dusuk` | `hsv_filtresiz` | `%100.0` | `%100.0` | `%100.0` | `133.70 ms` |
| `dusuk` | `hsv_filtreli` | `%90.0` | `%100.0` | `%85.7` | `118.50 ms` |
--------------------------------------------------------------------------------
 3.Bilimsel Çıkarım ve Tartışma

### 1. Renk Uzayı Etkisi (RGB ve HSV Karşılaştırması)
* **HSV uzayının üstünlüğü:** Her iki ışık koşulunda da **HSV** tabanlı modlar, **RGB** tabanlı modlara kıyasla daha yüksek doğruluk ve duyarlılık üretmiştir. Standart ışıkta `hsv_filtresiz` **%90.0** doğruluk (**%85.7** duyarlılık) ve `hsv_filtreli` **%100.0** doğruluk (**%100.0** duyarlılık) sağlarken; düşük ışıkta `hsv_filtresiz` **%100.0** doğruluk (**%100.0** duyarlılık) ve `hsv_filtreli` **%90.0** doğruluk (**%85.7** duyarlılık) elde etmiştir.
* **RGB uzayının hassasiyeti:** RGB uzayında parlaklık (aydınlanma) değişimi doğrudan `R`, `G` ve `B` kanallarını birlikte etkilediğinden, standart ışıkta `rgb_filtresiz` **%80.0** doğrulukta (**%71.4** duyarlılık), `rgb_filtreli` ise **%50.0** doğrulukta (**%28.6** duyarlılık) kalmıştır. HSV uzayında ton (`H`) bileşeninin aydınlanma şiddetinden nispeten ayrışabilmesi, hedef renklerin (kırmızı/mavi) daha kararlı ayrıştırılmasını desteklemektedir.

### 2. Filtreleme Etkisinin Işık Koşuluna Göre Değişimi
* **Standart ışıkta filtreleme:** Filtreleme uygulandığında HSV modunda doğruluk **%90.0**'dan (`hsv_filtresiz`, `FN=1`) **%100.0**'a (`hsv_filtreli`, `FN=0`) yükselmiştir. Buna karşın standart ışıkta `rgb_filtreli` modunda yanlış negatif sayısı `5`'e (`FN=5`, duyarlılık **%28.6**) çıkarak en düşük performansı vermiştir.
* **Düşük ışıkta filtreleme:** Düşük ışıkta `hsv_filtresiz` **%100.0** doğruluk (`FN=0`) verirken `hsv_filtreli` **%90.0** doğruluk (`FN=1`, `yelek` kaçırılması) göstermiştir. `rgb_filtresiz` ve `rgb_filtreli` modları ise düşük ışıkta aynı noktada (**%80.0** doğruluk, **%71.4** duyarlılık, `FN=2`) seyretmiştir. Bu durum, tek başına filtre eklemenin her senaryoda duyarlılığı artırmadığını, eşik/filtre parametrelerinin ışık seviyesine göre davranışı değiştirebildiğini göstermektedir.

### 3. Yanlış Alarm (FP) ve Hedef Dışı Nesne Eleme (TN) Davranışı
* Test edilen tüm ışık koşullarında ve tüm modlarda **yanlış pozitif (`FP = 0`) sıfır** gerçekleşmiş ve **kesinlik (`Precision`) tüm satırlarda `%100.0`** olarak ölçülmüştür.
* Hedef dışı (`siyah` ve `gri`) 3 nesne her iki ışık koşulunda ve tüm modlarda hatasız elenmiştir (`TN = 3`). Sistemin temel hata kaynağı yanlış alarm üretmek değil, bazı hedef karelerde tespit kaçırmaktır (`FN` kaynaklı duyarlılık düşüşleri; örneğin standart ışıkta `silgi`/`kutu` veya `yelek`, düşük ışıkta `yelek`/`kalem`).

### 4. Kare Alma Süresi ve Gerçek Zamanlılık Değerlendirmesi
* **Işık koşuluna göre süre sıçraması:** Kare alma süreleri standart ışıkta `27.40 ms – 30.72 ms` bandında iken düşük ışıkta `118.50 ms – 142.30 ms` bandına yükselmiştir (yaklaşık **4x – 5x** artış). Düşük ışıkta pozlama/kazanç veya görüntü elde etme sürecindeki gecikme, uçtan uca kare başına süreyi doğrudan sınırlayan ana etken olarak öne çıkmaktadır.
* **Mod bazlı süre farkları:** Standart ışıkta en hızlı kare alma süresi `27.40 ms` (`hsv_filtreli`), en yavaş süre `30.72 ms` (`rgb_filtresiz`) olmuştur. Düşük ışıkta ise en düşük süre `118.50 ms` (`hsv_filtreli`), en yüksek süre `142.30 ms` (`rgb_filtreli`) olarak kaydedilmiştir. Hem doğruluk hem de kare alma süresi birlikte değerlendirildiğinde, **HSV tabanlı yaklaşım** incelenen veri setinde hız ve tespit kararlılığı açısından en dengeli profili sunmaktadır.

### 5. Sınırlılıklar ve İyileştirme Alanları
* Mevcut değerlendirme, her ışık koşulunda **10 kare** olmak üzere toplam **20 karelik** kontrollü bir test setine ve sabit etiket kayıtlarına (`data/etiketler.csv.txt`) dayanmaktadır.
* Düşük ışıkta `118.50 ms – 142.30 ms` seviyesine çıkan kare alma sürelerinin iyileştirilmesi ve `FN` oluşan nesnelerde (özellikle `yelek`, `silgi`, `kutu` ve `kalem` örneklerinde) renk/parlaklık aralıklarının daha geniş bir örneklemle doğrulanması sonraki çalışmalar için önceliklidir.
================================================================================

