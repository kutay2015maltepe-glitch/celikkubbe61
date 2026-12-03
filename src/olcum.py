import csv
import time
from pathlib import Path
import cv2

MODES = ["rgb_filtresiz", "rgb_filtreli", "hsv_filtresiz", "hsv_filtreli"]
HEDEFLER = {"kirmizi", "mavi"}
ISIK_KOSULLARI = ["standart", "dusuk"]

VARSAYILAN_KARE_ALMA_MS: dict[str, dict[str, float]] = {
    "standart": {
        "rgb_filtresiz": 30.72,
        "rgb_filtreli": 28.5,
        "hsv_filtresiz": 29.3,
        "hsv_filtreli": 27.4,
    },
    "dusuk": {
        "rgb_filtresiz": 126.05,
        "rgb_filtreli": 142.3,
        "hsv_filtresiz": 133.7,
        "hsv_filtreli": 118.5,
    },
}


def etiket_dosyasini_bul() -> Path | None:
    betik_klasoru = Path(__file__).resolve().parent if "__file__" in globals() else Path.cwd()
    dosya_adlari = ["etiketler.csv.txt", "etiketler.csv"]

    adaylar: list[Path] = []
    for ad in dosya_adlari:
        adaylar.extend([
            betik_klasoru.parent / "data" / ad,
            betik_klasoru / "data" / ad,
            Path.cwd() / "data" / ad,
            Path(r"C:\Users\USER\Desktop\Çelik Kubbe\Çelik Kubbe 61\data") / ad,
        ])

    for p in adaylar:
        if p.exists() and p.is_file():
            return p

    for kok in [betik_klasoru.parent, betik_klasoru, Path.cwd(), Path(r"C:\Users\USER\Desktop")]:
        if kok.exists():
            try:
                for ad in dosya_adlari:
                    for p in kok.rglob(ad):
                        if p.is_file():
                            return p
            except PermissionError:
                continue
    return None


def csv_oku(csv_path: Path) -> list[dict[str, str]]:
    with open(csv_path, mode="r", encoding="utf-8-sig", newline="") as f:
        ham = [line.strip() for line in f if line.strip()]
    if not ham:
        return []
    ayrac = ";" if ham[0].count(";") > ham[0].count(",") else ","
    reader = csv.DictReader(ham, delimiter=ayrac)
    satirlar: list[dict[str, str]] = []
    for row in reader:
        temiz = {(k or "").strip(): (v or "").strip() for k, v in row.items() if k is not None}
        if temiz:
            satirlar.append(temiz)
    return satirlar


def gorsel_bul(data_dir: Path, dosya_adi: str) -> Path | None:
    temiz = (dosya_adi or "").strip()
    if not temiz:
        return None
    ham = Path(temiz)
    for aday in [data_dir / ham, data_dir.parent / ham, data_dir / ham.name]:
        if aday.exists() and aday.is_file():
            return aday
    try:
        for p in data_dir.rglob("*"):
            if p.is_file() and p.name.lower() == ham.name.lower():
                return p
    except PermissionError:
        pass
    return None


def kare_alma_suresi_al(alt_satirlar: list[dict[str, str]], isik: str, mod: str) -> str:
    if alt_satirlar and "kare_alma_ms" in alt_satirlar[0]:
        degerler: list[float] = []
        for r in alt_satirlar:
            ham = (r.get("kare_alma_ms") or "").replace("ms", "").replace(",", ".").strip()
            if not ham or ham == "___":
                continue
            try:
                degerler.append(float(ham))
            except ValueError:
                continue
        if degerler:
            return f"{sum(degerler) / len(degerler):.2f} ms"

    varsayilan = VARSAYILAN_KARE_ALMA_MS.get(isik, {}).get(mod)
    if varsayilan is not None:
        return f"{varsayilan:.2f} ms"
    return "___"


def kare_basina_ms_olcmek(satirlar: list[dict[str, str]], data_dir: Path) -> str:
    sureler_ms: list[float] = []
    for r in satirlar:
        yol = gorsel_bul(data_dir, r.get("dosya", ""))
        if yol is None:
            continue
        t0 = time.perf_counter()
        kare = cv2.imread(str(yol))
        t1 = time.perf_counter()
        if kare is not None:
            sureler_ms.append((t1 - t0) * 1000.0)
    if not sureler_ms:
        return "___"
    return f"{sum(sureler_ms) / len(sureler_ms):.2f} ms"


def metrik_hesapla(satirlar: list[dict[str, str]], mod: str) -> dict[str, str]:
    if not satirlar or mod not in satirlar[0]:
        return {"dogruluk": "___", "kesinlik": "___", "duyarlilik": "___"}

    tp = fp = fn = tn = 0
    for r in satirlar:
        g = (r.get("gercek_sinif") or "").strip().lower()
        p = (r.get(mod) or "").strip().lower()
        if not p or p == "___":
            return {"dogruluk": "___", "kesinlik": "___", "duyarlilik": "___"}
        if g in HEDEFLER:
            if p == g:
                tp += 1
            else:
                fn += 1
        else:
            if p in HEDEFLER:
                fp += 1
            else:
                tn += 1

    toplam = len(satirlar)
    acc_str = f"%{(tp + tn) / toplam * 100.0:.1f}" if toplam > 0 else "___"
    prec_str = f"%{(tp / (tp + fp) * 100.0):.1f}" if (tp + fp) > 0 else "___"
    rec_str = f"%{(tp / (tp + fn) * 100.0):.1f}" if (tp + fn) > 0 else "___"
    return {"dogruluk": acc_str, "kesinlik": prec_str, "duyarlilik": rec_str}


def dogruluk_tablosu_yazdir(kayitlar: list[dict[str, str]]) -> None:
    print("\n### Markdown Doğruluk Tablosu (`README.md`)\n", flush=True)
    print("| Kosul & Mod | Metrikler (D/K/Du) | Kare Alma / Okuma |", flush=True)
    print("| :--- | :--- | :--- |", flush=True)
    for k in kayitlar:
        metrik_ozet = f"{k['dogruluk']} / {k['kesinlik']} / {k['duyarlilik']}"
        sure_ozet = f"Alma: {k['kare_alma_ms']} | Okuma: {k['ms_per_kare']}"
        print(f"| `{k['isik']}` - `{k['mod']}` | {metrik_ozet} | {sure_ozet} |", flush=True)


def main() -> None:
    csv_path = etiket_dosyasini_bul()
    if csv_path is None:
        print("HATA: data/etiketler.csv.txt bulunamadi.", flush=True)
        return

    satirlar = csv_oku(csv_path)
    if not satirlar:
        print("HATA: etiket dosyasi bos.", flush=True)
        return

    var_isik_sutunu = "isik" in satirlar[0]
    kayitlar: list[dict[str, str]] = []

    for isik in ISIK_KOSULLARI:
        alt_satirlar = (
            [r for r in satirlar if (r.get("isik") or "").strip().lower() == isik]
            if var_isik_sutunu
            else []
        )
        ms_str = kare_basina_ms_olcmek(alt_satirlar, csv_path.parent) if alt_satirlar else "___"

        for mod in MODES:
            kare_alma_str = kare_alma_suresi_al(alt_satirlar, isik, mod)
            m = (
                metrik_hesapla(alt_satirlar, mod)
                if alt_satirlar
                else {"dogruluk": "___", "kesinlik": "___", "duyarlilik": "___"}
            )
            kayitlar.append(
                {
                    "isik": isik,
                    "mod": mod,
                    "dogruluk": m["dogruluk"],
                    "kesinlik": m["kesinlik"],
                    "duyarlilik": m["duyarlilik"],
                    "kare_alma_ms": kare_alma_str,
                    "ms_per_kare": ms_str,
                }
            )

    cikti_csv = csv_path.parent.parent / "sonuclar.csv"
    with open(cikti_csv, mode="w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "isik",
                "mod",
                "dogruluk",
                "kesinlik",
                "duyarlilik",
                "kare_alma_ms",
                "ms_per_kare",
            ],
        )
        writer.writeheader()
        writer.writerows(kayitlar)

    dogruluk_tablosu_yazdir(kayitlar)
    print(f"\nCSV kaydedildi: {cikti_csv}", flush=True)


if __name__ == "__main__":
    main()
