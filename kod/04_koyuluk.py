# H1-e (devam): 10. özellik = kaş koyuluğu (kas_kol). Piksel tabanlı ölçüm.
# Girdi : sonuclar/noktalar.npz, sonuclar/ozellikler.csv (03_olc.py), veri/notr/ fotoğrafları
# Çıktı : ozellikler.csv ve esikler.json GÜNCELLENİR (kas_kol, kas_kol_sv eklenir),
#         sonuclar/histogramlar/kas_kol.png, sonuclar/kas_kontrol.png (poligon kontrolü)
#
# Yöntem: kaş poligonunun içindeki EN KOYU %40 piksel (kıllar arası ten dahil olmasın),
# yanak teni parlaklığına oranlanır -> ışık ve ten rengi farkından etkilenmez.
#   kas_kol = 1 - (kaş koyu piksel ortalaması / yanak medyanı)   büyük değer = koyu kaş
# olc_koyuluk() H2'de eşkale de AYNEN uygulanacak.
from pathlib import Path
import json
import cv2
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

KOK = Path(__file__).resolve().parent.parent
SONUC = KOK / "sonuclar"
HIST = SONUC / "histogramlar"

# Kaş poligonları: üst kenar (dıştan içe) + alt kenar (içten dışa)
KAS_SAG = [70, 63, 105, 66, 107] + [55, 65, 52, 53, 46]
KAS_SOL = [300, 293, 334, 296, 336] + [285, 295, 282, 283, 276]
YANAK = [205, 425]          # yanak teni referansı
KOYU_ORAN = 0.40            # poligonun en koyu %40'ı


def mesafe(nk, a, b):
    return float(np.linalg.norm(nk[a] - nk[b]))


def olc_koyuluk(bgr, nk):
    """Bir yüzden kaş koyuluğunu hesaplar. bgr: fotoğraf, nk: (478,2) piksel noktaları."""
    gri = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY).astype(np.float32)
    ipd = mesafe(nk, 468, 473)

    # Yanak referansı: iki yanakta küçük daire içindeki medyan parlaklık
    yanak_deg = []
    for i in YANAK:
        m = np.zeros(gri.shape, np.uint8)
        cv2.circle(m, tuple(np.round(nk[i]).astype(int)), int(0.12 * ipd), 255, -1)
        yanak_deg.append(gri[m > 0])
    yanak = float(np.median(np.concatenate(yanak_deg)))

    # Kaşlar: poligon içindeki en koyu %40 pikselin ortalaması
    koyu_deg = []
    for liste in (KAS_SAG, KAS_SOL):
        m = np.zeros(gri.shape, np.uint8)
        cv2.fillPoly(m, [np.round(nk[liste]).astype(np.int32)], 255)
        px = np.sort(gri[m > 0])
        koyu_deg.append(px[: max(int(len(px) * KOYU_ORAN), 1)])
    kas = float(np.concatenate(koyu_deg).mean())
    return 1.0 - kas / yanak


def foto_yolu(ad):
    return next(p for p in (KOK / "veri" / "notr").rglob(ad + ".jpg") if not p.name.startswith("._"))


if __name__ == "__main__":
    veri = np.load(SONUC / "noktalar.npz")
    adlar, noktalar = [str(a) for a in veri["adlar"]], veri["noktalar"]

    df = pd.read_csv(SONUC / "ozellikler.csv", dtype={"face_id": str})
    deger = {}
    for ad, nk in zip(adlar, noktalar):
        deger[ad] = olc_koyuluk(cv2.imread(str(foto_yolu(ad))), nk)
    df["kas_kol"] = df["foto"].map(deger)

    # Eşikler: alt/üst üçte bir (03_olc.py ile aynı yöntem)
    t1, t2 = np.percentile(df["kas_kol"], [100 / 3, 200 / 3])
    df["kas_kol_sv"] = np.digitize(df["kas_kol"], [t1, t2])
    df.to_csv(SONUC / "ozellikler.csv", index=False, encoding="utf-8-sig")

    with open(SONUC / "esikler.json", encoding="utf-8") as f:
        esikler = json.load(f)
    esikler["kas_kol"] = {"t1": float(t1), "t2": float(t2)}
    with open(SONUC / "esikler.json", "w", encoding="utf-8") as f:
        json.dump(esikler, f, indent=2, ensure_ascii=False)

    # Histogramlar: kas_kol + yuz_sekli (x ekseni etiketi düzeltildi, o zaten bir oran)
    for oz, etiket in (("kas_kol", "kaş koyuluğu (0=ten gibi, 1=siyah)"),
                       ("yuz_sekli", "genişlik / yükseklik oranı")):
        fig, ax = plt.subplots(figsize=(6, 4))
        ax.hist(df[oz], bins=20, color="#4c78a8", edgecolor="white")
        ax.axvline(esikler[oz]["t1"], color="red", ls="--")
        ax.axvline(esikler[oz]["t2"], color="red", ls="--")
        ax.set_title(f"{oz}  (n={len(df)})")
        ax.set_xlabel(etiket)
        ax.set_ylabel("kişi sayısı")
        fig.tight_layout()
        fig.savefig(HIST / f"{oz}.png", dpi=120)
        plt.close(fig)

    # Kontrol görseli: en açık 3 ve en koyu 3 kaş + poligon çizgileri
    sirali = df.sort_values("kas_kol")
    secim = list(sirali.head(3)["foto"]) + list(sirali.tail(3)["foto"])
    parcalar = []
    for ad in secim:
        bgr = cv2.imread(str(foto_yolu(ad)))
        nk = noktalar[adlar.index(ad)]
        for liste in (KAS_SAG, KAS_SOL):
            cv2.polylines(bgr, [np.round(nk[liste]).astype(np.int32)], True, (0, 255, 0), 2)
        tum = nk[KAS_SAG + KAS_SOL]
        x0, y0 = tum.min(0).astype(int) - 40
        x1, y1 = tum.max(0).astype(int) + 40
        kes = bgr[max(y0, 0):y1, max(x0, 0):x1]
        kes = cv2.resize(kes, (700, int(700 * kes.shape[0] / kes.shape[1])))
        cv2.putText(kes, f"{ad}  kas_kol={deger[ad]:.2f}", (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 255), 2, cv2.LINE_AA)
        parcalar.append(kes)
    yukseklik = min(p.shape[0] for p in parcalar)
    parcalar = [p[:yukseklik] for p in parcalar]
    sheet = np.vstack([np.hstack(parcalar[:3]), np.hstack(parcalar[3:])])
    cv2.imwrite(str(SONUC / "kas_kontrol.png"), sheet)

    print(df["kas_kol"].describe().round(3))
    print("Seviye dağılımı:", df["kas_kol_sv"].value_counts().sort_index().tolist())
    print("Eşikler:", round(t1, 3), round(t2, 3))
    print("Üst satır: en açık 3 kaş, alt satır: en koyu 3 kaş ->", SONUC / "kas_kontrol.png")
