# H1-d hazırlık: Okunabilir bölge haritaları (göz-kaş, burun, ağız, çene/yüz çevresi).
# Girdi: sonuclar/noktalar.npz (01_nokta_bul.py üretir)
# Çıktı: sonuclar/harita_<bolge>.png  (her biri büyütülmüş, sadece o bölgenin noktaları numaralı)
from pathlib import Path
import cv2
import numpy as np

KOK = Path(__file__).resolve().parent.parent
SONUC = KOK / "sonuclar"
veri = np.load(SONUC / "noktalar.npz")
adlar, noktalar = veri["adlar"], veri["noktalar"]

# Hangi fotoğraf: ilki (001_03)
foto_ad = str(adlar[0])
yol = next(p for p in (KOK / "veri" / "notr").rglob(foto_ad + ".jpg") if not p.name.startswith("._"))
img0 = cv2.imread(str(yol))
nk = noktalar[0]

# MediaPipe yüz örgüsünde bölgelere ait nokta numaraları (seçilmiş altküme, okunabilir olsun diye)
BOLGELER = {
    "goz_kas": [
        # sağ kaş, sol kaş (resimde tanığın sağ/solu değil, görüntünün sağ/solu karışmasın diye ikisi de)
        70, 63, 105, 66, 107, 46, 53, 52, 65, 55,
        300, 293, 334, 296, 336, 276, 283, 282, 295, 285,
        # gözler: köşeler, üst/alt kapak
        33, 133, 159, 145, 160, 144, 158, 153, 157, 154,
        362, 263, 386, 374, 385, 380, 387, 373, 384, 381,
        # göz bebeği merkezleri
        468, 473,
        # iki kaş arası, burun kökü
        168, 6, 9,
    ],
    "burun": [1, 2, 4, 5, 6, 168, 197, 195, 98, 327, 129, 358, 49, 279, 48, 278, 64, 294, 94, 19, 3, 51, 281, 45, 275],
    "agiz": [0, 13, 14, 17, 37, 39, 40, 61, 91, 181, 84, 267, 269, 270, 291, 321, 405, 314, 78, 308, 80, 81, 82, 87, 178, 88, 95, 310, 311, 312, 317, 402, 318, 324],
    "yuz_cevresi": [10, 338, 297, 332, 284, 251, 389, 356, 454, 323, 361, 288, 397, 365, 379, 378, 400, 377, 152,
                    148, 176, 149, 150, 136, 172, 58, 132, 93, 234, 127, 162, 21, 54, 103, 67, 109],
}


def ciz(ad, idx, dolgu=0.35, hedef=1400):
    p = nk[idx]
    x0, y0 = p.min(0)
    x1, y1 = p.max(0)
    gen, yuk = x1 - x0, y1 - y0
    kare = max(gen, yuk) * (1 + dolgu)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    xa, ya = int(max(cx - kare / 2, 0)), int(max(cy - kare / 2, 0))
    xb, yb = int(min(cx + kare / 2, img0.shape[1])), int(min(cy + kare / 2, img0.shape[0]))
    kes = img0[ya:yb, xa:xb].copy()
    olcek = hedef / max(kes.shape[:2])
    kes = cv2.resize(kes, None, fx=olcek, fy=olcek, interpolation=cv2.INTER_CUBIC)
    for i in idx:
        x, y = (nk[i] - [xa, ya]) * olcek
        cv2.circle(kes, (int(x), int(y)), 4, (0, 0, 255), -1)
        cv2.putText(kes, str(i), (int(x) + 6, int(y) - 6), cv2.FONT_HERSHEY_SIMPLEX,
                    0.6, (0, 200, 0), 2, cv2.LINE_AA)
    cv2.imwrite(str(SONUC / f"harita_{ad}.png"), kes)
    print("Yazıldı:", SONUC / f"harita_{ad}.png")


for ad, idx in BOLGELER.items():
    ciz(ad, idx)
print("Foto:", foto_ad)
