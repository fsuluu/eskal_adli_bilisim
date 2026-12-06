# H1-c: MediaPipe Face Landmarker ile 102 fotoğrafta yüz noktalarını bul.
# Çıktılar: sonuclar/noktalar.npz, sonuclar/nokta_bulunamayan.txt, sonuclar/nokta_haritasi.png
from pathlib import Path
import json
import cv2
import numpy as np
import mediapipe as mp
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision

KOK = Path(__file__).resolve().parent.parent
FOTO_KLASOR = KOK / "veri" / "notr"
MODEL = KOK / "veri" / "face_landmarker.task"
SONUC = KOK / "sonuclar"
SONUC.mkdir(exist_ok=True)

# Fotoğrafları bul (sadece .jpg; .tem dosyaları kullanılmaz).
# Zip bir Mac'te hazırlanmış: her fotoğrafın yanında "._001_03.jpg" gibi sahte
# macOS artık dosyaları var; bunlar atlanır.
fotolar = sorted(p for p in FOTO_KLASOR.rglob("*.jpg") if not p.name.startswith("._"))
print(f"Bulunan fotoğraf sayısı: {len(fotolar)} (beklenen: 102)")

secenek = vision.FaceLandmarkerOptions(
    base_options=mp_python.BaseOptions(model_asset_path=str(MODEL)),
    running_mode=vision.RunningMode.IMAGE,
    num_faces=1,
    min_face_detection_confidence=0.3,
)
bulucu = vision.FaceLandmarker.create_from_options(secenek)

adlar, noktalar, bulunamayan = [], [], []
for yol in fotolar:
    bgr = cv2.imread(str(yol))
    if bgr is None:
        bulunamayan.append((yol.name, "dosya okunamadı"))
        continue
    h, w = bgr.shape[:2]
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    sonuc = bulucu.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb))
    if not sonuc.face_landmarks:
        bulunamayan.append((yol.name, "yüz bulunamadı"))
        continue
    nk = np.array([[p.x * w, p.y * h] for p in sonuc.face_landmarks[0]], dtype=np.float32)
    adlar.append(yol.stem)
    noktalar.append(nk)

np.savez(SONUC / "noktalar.npz", adlar=np.array(adlar), noktalar=np.array(noktalar))
print(f"Nokta bulunan: {len(adlar)}  |  bulunamayan: {len(bulunamayan)}")
if noktalar:
    print(f"Her yüzde nokta sayısı: {noktalar[0].shape[0]}")
with open(SONUC / "nokta_bulunamayan.txt", "w", encoding="utf-8") as f:
    for ad, neden in bulunamayan:
        f.write(f"{ad}\t{neden}\n")
        print("BULUNAMADI:", ad, neden)

# Nokta haritası: ilk fotoğrafa numaralı noktaları çiz
if adlar:
    yol = next(p for p in fotolar if p.stem == adlar[0])
    img = cv2.imread(str(yol))
    # Numaralar okunsun diye 2 kat büyüt
    olcek = 2
    img = cv2.resize(img, None, fx=olcek, fy=olcek)
    for i, (x, y) in enumerate(noktalar[0] * olcek):
        cv2.circle(img, (int(x), int(y)), 2, (0, 0, 255), -1)
        cv2.putText(img, str(i), (int(x) + 2, int(y) - 2),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.28, (0, 160, 0), 1, cv2.LINE_AA)
    cv2.imwrite(str(SONUC / "nokta_haritasi.png"), img)
    print("Harita:", SONUC / "nokta_haritasi.png", "(foto:", yol.name + ")")
