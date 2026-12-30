#!/usr/bin/env python3
"""Wave 273-277 database & verified prices update:
1. Enrich existing models with verified 1-to-1 Citilink cards (multi-store boost)
   and add genuinely new models with sequential IDs.
2. Add freshly verified Citilink RUB prices observed on 2026-12-23 (only for models
   present in catalog with direct RF store links).
"""
import json
from pathlib import Path
from scripts.apply_wave231_235_db import _mk

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "database_master.json"
PRICES_PATH = ROOT / "data" / "verified_prices.json"

CANDIDATES_W277 = [
    _mk("MSI", "MSI MPG 271QRX QD-OLED", 2024, 26.5, "2560x1440 (QHD)", "QHD 27\"", 360, "OLED (QD-OLED)", 1500000, 250,
        "2x HDMI 2.1, 1x DP 1.4a, 1x USB-C (PD 90W), USB Hub, KVM", "Высота, наклон, поворот, Pivot, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-msi-27-mpg-271qrx-qd-oled-oled-2k-cher-hdmi-dp-usb-m-m-has-piv-2009163/"}],
        use="QHD Игры / QD-OLED 360 Гц / KVM / USB-C 90W"),
    _mk("MSI", "MSI MAG 271QPX QD-OLED", 2024, 26.5, "2560x1440 (QHD)", "QHD 27\"", 360, "OLED (QD-OLED)", 1500000, 250,
        "2x HDMI 2.1, 1x DP 1.4a, 1x USB-C (PD 15W)", "Высота, наклон, поворот, Pivot, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-msi-27-271qpx-qd-oled-oled-2k-cher-1ms-hdmi-dp-usb-m-m-has-piv-2019810/"}],
        use="QHD Игры / QD-OLED 360 Гц"),
    _mk("ASUS", "ASUS TUF Gaming VG27AQM5A", 2025, 27.0, "2560x1440 (QHD)", "QHD 27\"", 300, "IPS", 1300, 300,
        "2x HDMI 2.1, 1x DP 1.4, 1x USB-A", "Наклон, поворот, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-asus-27-vg27aqm5a-ips-quad-hd-2k-1440p-cher-1ms-hdmi-dp-usb-m-2135598/"}],
        use="QHD Игры / 300 Гц Fast IPS", has_spk=True),
    _mk("ASUS", "ASUS ROG Strix XG27AQDNG", 2025, 27.0, "2560x1440 (QHD)", "QHD 27\"", 360, "OLED (QD-OLED)", 1500000, 450,
        "2x HDMI 2.1, 1x DP 1.4, 2x USB-A", "Высота, наклон, поворот, Pivot, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-asus-27-xg27aqdng-qd-oled-2k-cher-hdmi-dp-usb-has-piv-360hz-45-2181047/"}],
        use="QHD Игры / QD-OLED 360 Гц / Glossy"),
    _mk("ASUS", "ASUS TUF Gaming VG279Q5A", 2025, 27.0, "1920x1080 (FHD)", "FHD 27\"", 200, "IPS", 1000, 300,
        "2x HDMI 2.0, 1x DP 1.2", "Наклон, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-asus-27-vg279q5a-ips-fhd-cher-1ms-hdmi-dp-m-m-200hz-300cd-2143173/"}],
        use="FHD Игры / 200 Гц IPS / Бюджетный", has_spk=True),
    _mk("ASUS", "ASUS TUF Gaming VG27AQME5F", 2026, 27.0, "2560x1440 (QHD)", "QHD 27\"", 255, "IPS (Fast IPS)", 1000, 300,
        "2x HDMI, 1x DP", "Наклон, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-asus-27-vg27aqme5f-ips-wq-cher-1ms-hdmi-dp-m-m-255hz-300cd-2223676/"}],
        use="QHD Игры / Fast IPS 255 Гц"),
    _mk("MSI", "MSI Modern MD273U" if False else "MSI MP273U", 2024, 27.0, "3840x2160 (4K UHD)", "4K 27\"", 60, "IPS", 1000, 300,
        "2x HDMI 2.0, 1x DP 1.4", "Наклон, VESA 75x75",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-msi-27-mp273u-ips-4k-cher-hdmi-dp-m-m-60hz-300cd-2019802/"}],
        use="4K Работа / Офис / 98% DCI-P3", has_spk=True),
    _mk("LG", "LG UltraGear 27GN600-B", 2024, 27.0, "1920x1080 (FHD)", "FHD 27\"", 144, "IPS", 1000, 350,
        "2x HDMI 2.0, 1x DP 1.4", "Наклон, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-lg-27-ultragear-27gn600-b-ips-1920x1080-144hz-350cd-m2-16-9-1887601/"}],
        use="FHD Игры / 144 Гц IPS"),
]

# Prices observed directly in Citilink snippets on 2026-12-23
PRICES_W277 = [
    ("AOC Q27G4XF", 19460, "Ситилинк", "2026-12-23", "https://www.citilink.ru/product/monitor-aoc-27-q27g4xf-fast-ips-2k-cher-0-5ms-hdmi-dp-has-piv-180hz-30-2135466/"),
    ("ASUS TUF Gaming VG279Q5A", 14290, "Ситилинк", "2026-12-23", "https://www.citilink.ru/product/monitor-asus-27-vg279q5a-ips-fhd-cher-1ms-hdmi-dp-m-m-200hz-300cd-2143173/"),
    ("ASUS TUF Gaming VG27AQ5A", 22420, "Ситилинк", "2026-12-23", ""),
    ("GIGABYTE G27Q24T", 22700, "Ситилинк", "2026-12-23", ""),
    ("GIGABYTE MO27Q3 EK", 61150, "Ситилинк", "2026-12-23", ""),
    ("AOC Q27G40ZDF", 46720, "Ситилинк", "2026-12-23", ""),
    ("Xiaomi G Pro 27Qi 2026", 31700, "Ситилинк", "2026-12-23", ""),
    ("Samsung Odyssey OLED G5 S27FG502S", 46570, "Регард", "2026-12-23", ""),
]


def main():
    db = json.loads(DB_PATH.read_text(encoding="utf-8"))
    cat = db["catalog"]
    max_id = max((int(m.get("id") or 0) for m in cat), default=0)
    by_model = {str(m.get("model") or "").strip().lower(): m for m in cat}
    all_urls = set()
    for m in cat:
        for st in (m.get("stores") or []):
            if isinstance(st, dict) and st.get("url"):
                all_urls.add(st["url"].strip().rstrip("/").lower())

    added, enriched, skipped = [], [], []
    for item in CANDIDATES_W277:
        st_obj = item["stores"][0]
        url_norm = st_obj["url"].strip().rstrip("/").lower()
        key = item["model"].strip().lower()
        if key in by_model:
            existing = by_model[key]
            ex_urls = {str(s.get("url") or "").strip().rstrip("/").lower() for s in (existing.get("stores") or []) if isinstance(s, dict)}
            if url_norm not in ex_urls and url_norm not in all_urls:
                existing.setdefault("stores", []).append(st_obj)
                all_urls.add(url_norm)
                enriched.append((existing["model"], len(existing["stores"]), st_obj["url"]))
            else:
                skipped.append((item["model"], "URL already attached"))
        elif url_norm in all_urls:
            skipped.append((item["model"], "URL already used on another model"))
        else:
            max_id += 1
            item["id"] = max_id
            cat.append(item)
            by_model[key] = item
            all_urls.add(url_norm)
            added.append((item["model"], st_obj["url"]))

    DB_PATH.write_text(json.dumps(db, ensure_ascii=False, indent=2), encoding="utf-8")

    # Add verified prices strictly for models that exist in catalog with direct RF store links
    reg = json.loads(PRICES_PATH.read_text(encoding="utf-8"))
    by_p = {str(x.get("model") or "").strip().lower(): x for x in reg.get("prices", []) if isinstance(x, dict)}
    added_prices = []
    for model_name, pr, store_name, dt, url in PRICES_W277:
        # exact or fuzzy substring match among models with direct store links
        k = model_name.strip().lower()
        target = by_model.get(k)
        if not target:
            cand = [m for m in cat if k in str(m.get("model") or "").lower() and isinstance(m.get("stores"), list) and len(m["stores"]) > 0]
            if len(cand) == 1:
                target = cand[0]
        if target and isinstance(target.get("stores"), list) and len(target["stores"]) > 0:
            tk = str(target["model"]).strip().lower()
            old = by_p.get(tk) or {}
            old_pr = int(old.get("price_rub") or 0)
            prev_pr = int(old.get("prev_price_rub") or 0)
            if old_pr > 0 and old_pr != pr:
                prev_pr = old_pr
            min_pr = min(p for p in [int(old.get("min_price_rub") or 0), old_pr, pr] if p > 0)
            max_pr = max(p for p in [int(old.get("max_price_rub") or 0), old_pr, pr] if p > 0)
            use_url = url or (target["stores"][0].get("url") or "")
            by_p[tk] = {
                "model": target["model"],
                "price_rub": pr,
                "prev_price_rub": prev_pr,
                "min_price_rub": min_pr,
                "max_price_rub": max_pr,
                "store": store_name,
                "checked_at": dt,
                "url": use_url,
            }
            added_prices.append((target["model"], pr, store_name))

    reg["updated_at"] = "2026-12-23"
    reg["prices"] = sorted(by_p.values(), key=lambda x: str(x.get("model") or "").lower())
    PRICES_PATH.write_text(json.dumps(reg, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"Wave 273-277 DB done: +{len(added)} new, +{len(enriched)} enriched, {len(skipped)} skipped, +{len(added_prices)} verified prices")
    for n, u in added:
        print(f"  [NEW] {n} -> {u}")
    for n, c, u in enriched:
        print(f"  [ENRICHED stores={c}] {n} -> {u}")
    for n, pr, st in added_prices:
        print(f"  [PRICE] {n}: {pr:,} RUB ({st}, 2026-12-23)")
    print(f"Total catalog: {len(cat)} | Total verified_prices entries: {len(reg['prices'])}")


if __name__ == "__main__":
    main()
