# Tanığın sözlü tarifinden eşkal üretimi ve ölçüme dayalı şüpheli eşleştirme

Adli Bilişim dersi dönem projesi. Bir tanığın Türkçe sözlü tarifinden yüz özelliklerini çıkarıp
eşkal yüzü üreten, ardından bu eşkali bir yüz veritabanıyla **ölçüme dayalı** karşılaştırarak ilk 3
şüpheli adayı öneren, tamamen yerel çalışan (hiçbir bulut API'si kullanılmaz) bir sistem prototipi.

## Sistem akışı

1. Tanık, kendisine kısa süre gösterilen bir yüzü bir süre sonra sesli tarif eder.
2. Ses → metin: Whisper (yerel).
3. Metin → standart özellikler: yerel dil modeli (Ollama), yalnızca çevirmen olarak;
   her özellik 0 (az) / 1 (orta) / 2 (çok) ya da boş.
4. Özellikler → sabit komut tablosu → eşkal yüzü (Stable Diffusion tabanlı text2face, sabit seed).
5. Eşkal ve veritabanı fotoğraflarında MediaPipe ile yüz noktaları bulunur, oranlar ölçülüp
   0/1/2 seviyelerine ayrılır.
6. İki yöntemle karşılaştırma: ana yöntem kural tabanlı özellik puanı, kıyaslama yöntemi
   yüz tanıma modeliyle görsel benzerlik. Her yöntem ilk 3 kişiyi skorla gösterir.
7. Delil bütünlüğü: ses ve eşkal dosyalarının SHA-256 özeti, her sorgunun işlem günlüğü.

## Durum

| Hafta | İş | Durum |
|---|---|---|
| 1 (H1) | 102 kişinin 10 yüz özelliğini ölçüp üç seviyeye ayırma | Tamamlandı |
| 2 (H2) | Eşkal üretimi ve tanık düzeltmesi | Sırada |
| 3 (H3) | Şüpheli belirleme ve Streamlit arayüzü | Sırada |
| 3–4 (H4) | Gönüllü deneyi ve değerlendirme | Sırada |

### H1: ölçülen özellikler

Tüm oranlar göz bebekleri arası mesafeye bölünerek normalize edilir; seviyeler veritabanı
dağılımının alt/orta/üst üçte birine göre belirlenir (eşikler `sonuclar/esikler.json`).

`kas_kal` (kaş kalınlığı), `kas_kol` (kaş koyuluğu), `goz_buy` (göz büyüklüğü),
`goz_arasi` (gözler arası mesafe), `burun_gen`, `burun_uz`, `agiz_gen`, `dudak_kal`,
`yuz_sekli`, `cene_gen`.

## Veri seti

**Face Research Lab London Set** (önden nötr yüz fotoğrafları, 102 kişi):

> DeBruine, L., & Jones, B. (2017). *Face Research Lab London Set*. figshare.
> https://doi.org/10.6084/m9.figshare.5047666.v3

Lisans: CC BY 4.0. Fotoğraflar bu depoda **yer almaz**; yalnızca ölçüm sonuçları ve `sonuclar/`
altındaki kontrol görsellerinde bu veri setinden yüz kırpıntıları bulunur (atıfla).

## Klasörler

```
kod/        her adım ayrı bir Python dosyası
sonuclar/   ozellikler.csv, esikler.json, histogramlar, nokta haritaları
veri/       (depoda yok) London Set ve MediaPipe modeli
deney/      (depoda yok) gönüllü kayıtları, kişisel veri
```

## Çalıştırma (H1)

Python 3.11 gerekir.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install numpy pandas opencv-python mediapipe matplotlib
```

1. London Set `neutral_front.zip` dosyasını `veri/london/` içine koyup `veri/notr/` altına açın.
2. `face_landmarker.task` modelini `veri/` içine indirin (MediaPipe Face Landmarker).
3. Sırayla çalıştırın:

```powershell
python kod\01_nokta_bul.py        # 102 fotoğrafta 478 yüz noktası
python kod\02_bolge_haritalari.py # bölge haritaları (nokta seçimi için)
python kod\03_olc.py              # 9 geometrik özellik, eşikler, histogramlar
python kod\04_koyuluk.py          # kaş koyuluğu (10. özellik)
```

## Sınırlılıklar (H1)

- Seviye eşikleri 102 kişilik tek bir veri tabanından üretilir; orta seviye dar bir banttır.
- Saç perçemi kaşı kapatırsa kaş koyuluğu ölçümü saç koyuluğuna kayabilir.
