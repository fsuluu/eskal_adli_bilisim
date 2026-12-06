# PROJE: Tanığın sözlü tarifinden eşkal üretimi ve ölçüme dayalı şüpheli eşleştirme
Adli Bilişim dersi, bireysel proje (Fatma Sulu, 231118032). Toplam 4 hafta. NVIDIA GPU var. Windows.
Ayrıntılar için klasördeki proje öneri formu PDF'ini oku.

## Sistem akışı
1. Tanık, kendisine 10 sn gösterilen bir yüzü 5 dk sonra Türkçe ve sesli tarif eder.
2. Ses → metin: Whisper ("small", language="tr"), yerel.
3. Metin → standart özellikler: Ollama ile yerel dil modeli (qwen3:8b). Model SADECE çevirmen:
   Pydantic şemasına uyan JSON (her özellik 0=az, 1=orta, 2=çok veya boş), temperature=0. Sözlük YOK.
4. Özellikler → İngilizce komut (kod otomatik oluşturur, sabit kelime tablosu) → eşkal yüzü:
   Hugging Face michaeltrs/text2face (Stable Diffusion 2.1 + LoRA, diffusers), sabit seed.
   Eşkale "SENTETIK ESKAL" filigranı. Tanık bir özelliği düzeltirse eşkal yeniden üretilir.
5. Eşkal ve veritabanı fotoğraflarında yüz noktaları MediaPipe Face Landmarker (Tasks API,
   veri/face_landmarker.task) ile OTOMATİK bulunur; oranlar ölçülüp 0/1/2 seviyelerine ayrılır.
6. Karşılaştırma iki yöntemle:
   - ANA: eşkalin seviyeleri vs 102 kişinin seviyeleri, kural tabanlı puan
     (fark 0 → 1.0 ✓, 1 → 0.5 ~, 2 → 0 ✗; sadece tanığın söylediği özellikler), yüzde skora çevrilir.
   - KIYASLAMA: hazır bir yüz tanıma modeliyle (ArcFace/insightface) görsel benzerlik skoru.
   Her yöntem İLK 3 KİŞİYİ skorlarıyla gösterir; ilk sıradaki = şüpheli önerisi, her aday için
   uyan/uymayan özellikler. İlk sıradakinin skoru eşiğin altındaysa "güvenilir eşleşme bulunamadı" uyarısı.
7. Delil bütünlüğü: ses ve eşkal dosyalarının SHA-256 özeti; her sorgu sonuclar/islem_gunlugu.jsonl'a
   (zaman, metin, özellikler, komut, seed, iki yöntemin ilk 3'ü ve skorları).
8. Hiçbir API (OpenAI, Gemini vb.) kullanılmayacak; her şey yerel.

## Hedefler (öneri formuyla aynı)
- H1 (Hafta 1): Veri tabanı: 102 kişinin en az 10 yüz özelliğini ölçüp üç seviyeye ayırmak.
- H2 (Hafta 2): Eşkal üretimi + tanık düzeltmesi. Ölçüt: eşkalden ölçülen seviyeler tarifle ≥ %70 aynı.
- H3 (Hafta 3): Şüpheli belirleme: ilk 3 aday, skor, gerekçe, eşik uyarısı; Streamlit arayüzü.
- H4 (Hafta 3–4): 10–15 gönüllü, ≥40 tarif. Ölçütler: doğru kişi ≥ %15 ilk sırada, ≥ %30 ilk 3'te;
  iki yöntemin sonuçları, tanıkların hangi özellikleri doğru hatırladığı, eşkalin tarife sadakati.

## Veri
Face Research Lab London Set (DeBruine & Jones, 2017, CC-BY). veri/london/neutral_front.zip içinde
001_03.jpg ... şeklinde 102 önden nötr fotoğraf (+ .tem dosyaları, KULLANILMAYACAK).
veri/london/london_faces_info.csv: yaş, cinsiyet. Tanığa veritabanındaki aynı fotoğraf gösterilir.

## Klasörler
veri/london/, veri/notr/, kod/, deney/kayitlar/, sonuclar/, sonuclar/eskaller/

## Çalışma kuralları
- Yorumlar Türkçe, değişken adları ASCII (kas_kal, burun_gen). Her adım ayrı .py dosyası.
- Her adımdan sonra çıktıyı göster ve onayımı bekle. Dosya formatını/adını varsayma, önce kontrol et.
- Python 3.11 kullan (sanal ortam: .venv). Rastgelelikte sabit seed.

## İLK İŞ
1. Bu metni projenin CLAUDE.md dosyası olarak kaydet.
2. BU HAFTA SADECE H1'i yap:
   a) .venv oluştur, gerekli paketleri kur (numpy, pandas, opencv-python, mediapipe, matplotlib).
   b) neutral_front.zip'i veri/notr/'a aç, 102 fotoğraf olduğunu kontrol et.
   c) MediaPipe ile 102 fotoğrafta noktaları bul; bulunamayanları listele.
      Bir fotoğrafa noktaları numaralı çiz → sonuclar/nokta_haritasi.png.
   d) Hangi noktaların hangi özelliği ölçeceğini benimle birlikte belirle (kaş kalınlığı, burun genişliği,
      göz büyüklüğü, gözler arası mesafe, dudak kalınlığı, ağız genişliği, yüz şekli, burun uzunluğu,
      kaş koyuluğu, sakal...). Oranları göz bebekleri arası mesafeye bölerek normalize et.
   e) 102 kişiyi ölç, her özelliği veritabanı dağılımına göre 0/1/2'ye ayır (eşikleri kaydet),
      sonuclar/ozellikler.csv ve her özelliğin histogramını oluştur.
   f) Sonunda bu haftaki işlerin kısa bir özetini ver (ilerleme raporuna yazacağım).
