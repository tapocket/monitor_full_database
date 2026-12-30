#!/usr/bin/env python3
"""Wave 258-262 database update:
Add verified 2024-2026 RF retail models (Citilink 1-to-1 canonical links)
and ensure verified price fields are initialized cleanly.
"""
import json
from pathlib import Path
from scripts.apply_wave231_235_db import _mk

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "database_master.json"

MODELS_W262 = [
    _mk("Samsung", "Samsung ViewFinity S27H804UAIXCI", 2026, 27.0, "3840x2160 (4K UHD)", "4K 27\"", 60, "IPS", 1000, 350,
        "1x HDMI 2.0, 1x DP 1.2, 1x USB-C (PD 90W), RJ-45, KVM, USB Hub", "Высота, наклон, поворот, Pivot, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-samsung-27-s27h804uaixci-ips-4k-cher-5ms-hdmi-dp-usb-has-piv-6-2207707/"}],
        use="4K Работа / MacBook / USB-C 90W / KVM"),
    _mk("Acer", "Acer Vero B277KLBbmipruzx", 2025, 27.0, "3840x2160 (4K UHD)", "4K 27\"", 72, "IPS", 1000, 350,
        "1x HDMI, 1x DP, 1x USB-C, USB Hub", "Высота, наклон, поворот, Pivot, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-acer-27-b277klbbmipruzx-ips-quad-4k-2160p-cher-hdmi-dp-usb-m-m-2117796/"}],
        use="4K Работа / MacBook / Pivot", has_spk=True),
    _mk("AOC", "AOC U27E4CV", 2025, 27.0, "3840x2160 (4K UHD)", "4K 27\"", 60, "IPS", 1200, 400,
        "2x HDMI, 1x DP, 1x USB-C (PD 90W), USB Hub", "Высота, наклон, поворот, Pivot, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-aoc-27-u27e4cv-ips-4k-cher-hdmi-dp-usb-m-m-has-piv-60hz-400cd-2155491/"}],
        use="4K Работа / MacBook / USB-C / Pivot", has_spk=True),
    _mk("LG", "LG UltraGear 24G414B-B", 2025, 23.8, "1920x1080 (Full HD)", "FHD 24\"", 144, "IPS", 1500, 300,
        "1x HDMI 2.0, 1x DP 1.4", "Высота, наклон, Pivot, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-lg-24-24g414b-b-ips-cher-1ms-hdmi-2169902/"}],
        use="Игры 144 Гц / Дом / Pivot", has_spk=True),
    _mk("LG", "LG 27U421A-B", 2025, 27.0, "1920x1080 (Full HD)", "FHD 27\"", 100, "VA", 3000, 250,
        "1x HDMI, USB-C", "Наклон, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-lg-27-27u421a-b-va-fhd-cher-5ms-hdmi-usb-m-m-100hz-250cd-ex-2194058/"}],
        use="Офис / Дом / Изогнутый VA", has_spk=True),
    _mk("Acer", "Acer Vero V277Gbip", 2025, 27.0, "1920x1080 (Full HD)", "FHD 27\"", 120, "IPS", 1500, 250,
        "1x HDMI, 1x DP, 1x VGA", "Наклон, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-acer-27-v277gbip-ips-fhd-cher-4ms-hdmi-dp-vga-120hz-250cd-in-2167205/"}],
        use="Офис / Дом / 120 Гц"),
    _mk("AOC", "AOC Gaming 27G2ZNE", 2024, 27.0, "1920x1080 (Full HD)", "FHD 27\"", 240, "VA", 3000, 250,
        "2x HDMI, 1x DP", "Наклон, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-aoc-27-27g2zne-va-fhd-cher-kr-0-5ms-hdmi-dp-240hz-250cd-2052780/"}],
        use="Игры 240 Гц / Киберспорт"),
    _mk("AOC", "AOC 27B36XE", 2025, 27.0, "1920x1080 (Full HD)", "FHD 27\"", 144, "IPS", 1000, 300,
        "1x HDMI, 1x VGA", "Наклон, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-aoc-27-27b36xe-ips-fhd-cher-4ms-hdmi-vga-144hz-300cd-ex-2176316/"}],
        use="Офис / Дом / 144 Гц"),
    _mk("AOC", "AOC 24G10ZNE", 2026, 23.8, "1920x1080 (Full HD)", "FHD 24\"", 180, "VA", 4000, 300,
        "2x HDMI 2.0, 1x DP 1.4", "Наклон, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-aoc-23-8-24g10zne-va-fhd-cher-kr-0-3ms-hdmi-dp-m-m-has-piv-240-2202210/"}],
        use="Игры 180–240 Гц / Контраст VA", has_spk=True),
    _mk("MSI", "MSI Pro MP245PG E14", 2025, 23.8, "1920x1080 (Full HD)", "FHD 24\"", 144, "IPS", 1500, 300,
        "1x HDMI, 1x DP, 1x VGA", "Высота, наклон, поворот, Pivot, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-msi-23-8-mp245pg-e14-ips-fhd-cher-hdmi-dp-vga-m-m-has-piv-144h-2160194/"}],
        use="Офис / Дом / 144 Гц / Pivot", has_spk=True),
    _mk("AOC", "AOC 24B30H3", 2025, 23.8, "1920x1080 (Full HD)", "FHD 24\"", 120, "IPS", 1500, 250,
        "1x HDMI, 1x VGA", "Наклон, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-aoc-23-8-24b30h3-ips-fhd-cher-1ms-hdmi-vga-120hz-250cd-2078873/"}],
        use="Офис / Дом / 120 Гц"),
]


def main():
    with open(DB_PATH, "r", encoding="utf-8") as f:
        db = json.load(f)

    valid_brands = {m.get("brand") for m in db["catalog"]}
    existing_by_name = {(m.get("model") or "").strip().lower(): m for m in db["catalog"]}
    all_existing_urls = {
        s["url"].lower().rstrip("/")
        for m in db["catalog"]
        for s in (m.get("stores") or [])
        if isinstance(s, dict) and s.get("url")
    }
    template_keys = list(db["catalog"][0].keys())
    max_id = max(m.get("id", 0) for m in db["catalog"])
    links_added = 0
    added_models = []

    for nm in MODELS_W262:
        assert nm["year"] >= 2024
        assert nm["brand"] in valid_brands, f"Invalid brand: {nm['brand']}"
        st_url = nm["stores"][0]["url"].lower().rstrip("/")
        if st_url in all_existing_urls:
            continue
        key = nm["model"].strip().lower()
        if key in existing_by_name:
            ex = existing_by_name[key]
            ex.setdefault("stores", []).append(nm["stores"][0])
            ex["is_ru"] = True
            all_existing_urls.add(st_url)
            links_added += 1
        else:
            max_id += 1
            rec = {k: "" for k in template_keys}
            rec.update({
                "id": max_id,
                "is_ru": True,
                "max_hz": 0,
                "hdr": 0,
                "has_spk": False,
                "has_kvm": False,
                "h_mm": 0,
                "rub": 0,
                "duty": 0,
                "hand": 0,
                "usd": 0,
                "cny": 0,
                "min_rub": 0,
                "price_retail_rf": 0,
                "price_mp_rf": 0,
                "is_rev_pair": False,
                "has_ld": False,
                "stores": [],
                "rev_url": "",
                "rev_auth": "",
                "rel_date": str(nm["year"]),
            })
            rec.update(nm)
            rec["id"] = max_id
            db["catalog"].append(rec)
            existing_by_name[key] = rec
            all_existing_urls.add(st_url)
            added_models.append(nm["model"])

    for m in db["catalog"]:
        for pk in ("rub", "duty", "hand", "usd", "cny", "min_rub", "price_retail_rf", "price_mp_rf"):
            if pk in m and m[pk] != 0:
                m[pk] = 0

    if "meta" in db and isinstance(db["meta"], dict):
        db["meta"]["version"] = "Wave 258-262 (2026-11-30)"

    with open(DB_PATH, "w", encoding="utf-8") as f:
        json.dump(db, f, ensure_ascii=False, indent=2)

    direct_total = sum(1 for m in db["catalog"] if len(m.get("stores") or []) > 0)
    print(f"Links added: {links_added}, New models: {len(added_models)}: {added_models}")
    print(f"Total catalog: {len(db['catalog'])}, direct RF models: {direct_total}")


if __name__ == "__main__":
    main()
