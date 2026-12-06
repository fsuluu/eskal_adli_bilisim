# H1-e: 102 kişinin yüz özelliklerini ölç, 0/1/2 seviyelerine ayır.
# Girdi : sonuclar/noktalar.npz, veri/london/london_faces_info.csv
# Çıktı : sonuclar/ozellikler.csv, sonuclar/esikler.json, sonuclar/histogramlar/*.png
#
# NOT: olc_yap() fonksiyonu H2'de eşkal yüzüne de AYNEN uygulanacak;
# eşikler (esikler.json) sadece bu 102 kişiden bir kez çıkar, eşkal için yeniden hesaplanmaz.
from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

KOK = Path(__file__).resolve().parent.parent
SONUC = KOK / "sonuclar"
HIST = SONUC / "histogramlar"
HIST.mkdir(parents=True, exist_ok=True)


def mesafe(nk, a, b):
    """İki nokta arası öklid uzaklığı (piksel)."""
    return float(np.linalg.norm(nk[a] - nk[b]))


def olc_yap(nk):
    """478 noktalı bir yüzden 9 geometrik özelliği hesaplar (göz bebekleri arası mesafeye bölünmüş)."""
    ipd = mesafe(nk, 468, 473)  # göz bebeği merkezleri arası
    ozl = {}
    # Kaş kalınlığı: üst-alt kenar çiftlerinin ortalaması, iki kaş
    kas_cift = [(105, 52), (66, 65), (63, 53), (334, 282), (296, 295), (293, 283)]
    ozl["kas_kal"] = np.mean([mesafe(nk, a, b) for a, b in kas_cift]) / ipd
    # Göz büyüklüğü: iki gözün açıklığı ortalaması
    ozl["goz_buy"] = np.mean([mesafe(nk, 159, 145), mesafe(nk, 386, 374)]) / ipd
    # Gözler arası mesafe: iç göz köşeleri
    ozl["goz_arasi"] = mesafe(nk, 133, 362) / ipd
    # Burun genişliği (burun kanatları) ve uzunluğu (burun kökü - burun altı)
    ozl["burun_gen"] = mesafe(nk, 129, 358) / ipd
    ozl["burun_uz"] = mesafe(nk, 168, 2) / ipd
    # Ağız genişliği ve dudak kalınlığı (üst: 0-13, alt: 14-17; ağız açıklığı hariç)
    ozl["agiz_gen"] = mesafe(nk, 61, 291) / ipd
    ozl["dudak_kal"] = (mesafe(nk, 0, 13) + mesafe(nk, 14, 17)) / ipd
    # Yüz şekli: genişlik / yükseklik (oran, ipd'ye bölmeye gerek yok)
    ozl["yuz_sekli"] = mesafe(nk, 234, 454) / mesafe(nk, 10, 152)
    # Çene genişliği
    ozl["cene_gen"] = mesafe(nk, 172, 397) / ipd
    return ozl


if __name__ == "__main__":
    veri = np.load(SONUC / "noktalar.npz")
    adlar, noktalar = veri["adlar"], veri["noktalar"]

    satirlar = []
    for ad, nk in zip(adlar, noktalar):
        s = {"foto": str(ad), "face_id": str(ad).split("_")[0]}
        s.update(olc_yap(nk))
        satirlar.append(s)
    df = pd.DataFrame(satirlar)

    # Yaş ve cinsiyeti ekle (face_id metin olarak okunur: "001")
    bilgi = pd.read_csv(KOK / "veri" / "london" / "london_faces_info.csv", dtype={"face_id": str})
    df = df.merge(bilgi, on="face_id", how="left")

    ozellikler = ["kas_kal", "goz_buy", "goz_arasi", "burun_gen", "burun_uz",
                  "agiz_gen", "dudak_kal", "yuz_sekli", "cene_gen"]

    # Eşikler: dağılımın alt ve üst üçte biri (33. ve 67. yüzdelik)
    esikler = {}
    for oz in ozellikler:
        t1, t2 = np.percentile(df[oz], [100 / 3, 200 / 3])
        esikler[oz] = {"t1": float(t1), "t2": float(t2)}
        # seviye: < t1 -> 0 (az), t1..t2 -> 1 (orta), >= t2 -> 2 (çok)
        df[oz + "_sv"] = np.digitize(df[oz], [t1, t2])

    df.to_csv(SONUC / "ozellikler.csv", index=False, encoding="utf-8-sig")
    with open(SONUC / "esikler.json", "w", encoding="utf-8") as f:
        json.dump(esikler, f, indent=2, ensure_ascii=False)

    # Her özellik için histogram + eşik çizgileri
    for oz in ozellikler:
        fig, ax = plt.subplots(figsize=(6, 4))
        ax.hist(df[oz], bins=20, color="#4c78a8", edgecolor="white")
        ax.axvline(esikler[oz]["t1"], color="red", ls="--", label="eşik 1")
        ax.axvline(esikler[oz]["t2"], color="red", ls="--", label="eşik 2")
        ax.set_title(f"{oz}  (n={len(df)})")
        ax.set_xlabel("değer (ipd'ye normalize)")
        ax.set_ylabel("kişi sayısı")
        fig.tight_layout()
        fig.savefig(HIST / f"{oz}.png", dpi=120)
        plt.close(fig)

    print(f"Ölçülen kişi: {len(df)}")
    print(df[ozellikler].describe().round(3).T[["mean", "std", "min", "max"]])
    print("\nSeviye dağılımı (0/1/2 kişi sayısı):")
    for oz in ozellikler:
        print(f"  {oz:10s}", df[oz + "_sv"].value_counts().sort_index().tolist())
    print("\nEşikler ->", SONUC / "esikler.json")
    print("Tablo   ->", SONUC / "ozellikler.csv")
    print("Grafik  ->", HIST)
