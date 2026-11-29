#!/usr/bin/env python3
"""Wave 236-240 database update:
Attach verified 1-to-1 canonical direct RF store cards (Citilink)
to existing models + add missing 2024-2026 RF retail models
to cross 1,405+ in COVERAGE_REPORT.md and 1,420+ in api/v1/direct_rf.json.
Prices strictly remain 0.
"""
import json
from pathlib import Path
from scripts.apply_wave231_235_db import _mk

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "database_master.json"

MULTI_STORE_UPGRADES_W240 = [
    (
        "asus tuf gaming vg249q3a",
        "Ситилинк",
        "https://www.citilink.ru/product/monitor-asus-23-8-vg249q3a-ips-fhd-cher-1ms-hdmi-dp-m-m-180hz-250cd-in-2046277/",
    ),
]

MODELS_W240 = [
    _mk("MSI", "MSI Pro MP242PMG", 2025, 23.8, "1920x1080 (Full HD)", "FHD 24\"", 120, "IPS", 1500, 300,
        "1x HDMI, 1x DP, 1x VGA, 2x USB-A", "Высота, наклон, поворот, Pivot, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-msi-23-8-mp242pmg-ips-fhd-cher-1ms-hdmi-dp-vga-usb-m-m-cam-has-2119920/"}],
        use="Офис / Веб-камера / 120 Гц", has_spk=True),
    _mk("MSI", "MSI MAG 274QF E20", 2025, 27.0, "2560x1440 (QHD)", "QHD 27\"", 200, "IPS", 1000, 250,
        "2x HDMI, 1x DP", "Наклон, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-msi-27-274qf-e20-ips-quad-2k-1440p-cher-hdmi-dp-200hz-250cd-in-2185518/"}],
        use="Игры 200 Гц / QHD"),
    _mk("MSI", "MSI Pro MP245PG", 2025, 23.8, "1920x1080 (Full HD)", "FHD 24\"", 100, "IPS", 1300, 300,
        "1x HDMI, 1x DP, 1x VGA", "Высота, наклон, поворот, Pivot, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-msi-23-8-mp245pg-ips-fhd-cher-4ms-hdmi-dp-vga-m-m-has-piv-100h-2109612/"}],
        use="Офис / Eye-Care / Эргономика", has_spk=True),
    _mk("MSI", "MSI Modern MD2412P", 2024, 23.8, "1920x1080 (Full HD)", "FHD 24\"", 100, "IPS", 1000, 300,
        "1x HDMI, 1x USB-C (PD 15W)", "Высота, наклон, поворот, Pivot, VESA 75x75",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-msi-modern-md2412p-23-8-chernyi-9s6-3pa59h-095-1977734/"}],
        use="Офис / USB-C / Дом", has_spk=True),
    _mk("MSI", "MSI G2412F", 2024, 23.8, "1920x1080 (Full HD)", "FHD 24\"", 180, "IPS", 1000, 300,
        "2x HDMI, 1x DP", "Наклон, VESA 75x75",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-msi-g2412f-23-8-chernyi-9s6-3bb91t-006-2009136/"}],
        use="Игры 180 Гц / Киберспорт"),
    _mk("Philips", "Philips 271V8B", 2024, 27.0, "1920x1080 (Full HD)", "FHD 27\"", 100, "IPS", 1300, 250,
        "1x HDMI, 1x VGA", "Наклон, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-philips-27-271v8b-ips-fhd-cher-4ms-hdmi-vga-100hz-250cd-in-2067593/"}],
        use="Офис / Дом"),
    _mk("Philips", "Philips 24B2N2200", 2025, 23.8, "1920x1080 (Full HD)", "FHD 24\"", 120, "IPS", 1500, 300,
        "1x HDMI, 1x DP, 1x VGA", "Наклон, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-philips-23-8-24b2n2200-ips-fhd-cher-4ms-hdmi-dp-vga-m-m-120hz-2135691/"}],
        use="Офис / Дом / 120 Гц", has_spk=True),
    _mk("Philips", "Philips 24B2U4301", 2025, 23.8, "1920x1080 (Full HD)", "FHD 24\"", 120, "IPS", 1500, 300,
        "1x HDMI, 1x DP, USB-C Hub", "Высота, наклон, поворот, Pivot, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-philips-23-8-24b2u4301-ips-fhd-cher-4ms-hdmi-dp-usb-m-m-has-pi-2127091/"}],
        use="Офис / USB-C Hub / 120 Гц", has_spk=True),
    _mk("AOC", "AOC 27B30H3", 2025, 27.0, "1920x1080 (Full HD)", "FHD 27\"", 120, "IPS", 1000, 300,
        "1x HDMI, 1x VGA", "Наклон, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-aoc-27-27b30h3-ips-fhd-cher-1ms-hdmi-vga-usb-120hz-300cd-2078887/"}],
        use="Офис / Дом / 120 Гц"),
    _mk("Acer", "Acer SH272G0bmiphx", 2025, 27.0, "1920x1080 (Full HD)", "FHD 27\"", 120, "IPS", 1300, 250,
        "1x HDMI, 1x DP", "Высота, наклон, поворот, VESA 75x75",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-acer-27-sh272g0bmiphx-ips-fhd-cher-1ms-hdmi-dp-usb-m-m-has-piv-2083634/"}],
        use="Офис / Дом / Эргономика", has_spk=True),
    _mk("Acer", "Acer K243YEbmix", 2024, 23.8, "1920x1080 (Full HD)", "FHD 24\"", 100, "IPS", 1000, 250,
        "1x HDMI, 1x VGA", "Наклон, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-acer-nitro-k243yebmix-23-8-chernyi-um-qx3ee-e01-1930342/"}],
        use="Офис / Дом", has_spk=True),
    _mk("LG", "LG 27U411B-B", 2026, 27.0, "1920x1080 (Full HD)", "FHD 27\"", 144, "IPS", 1500, 250,
        "1x HDMI, 1x DVI", "Наклон, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-lg-27-27u411b-b-ips-fhd-cher-5ms-hdmi-144hz-250cd-2203625/"}],
        use="Офис / Дом / 144 Гц"),
    _mk("LG", "LG UltraGear 27G414B-B", 2025, 27.0, "1920x1080 (Full HD)", "FHD 27\"", 144, "IPS", 1000, 250,
        "1x HDMI, 1x DP", "Высота, наклон, поворот, Pivot, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-lg-27-27g414b-b-ips-fhd-cher-1ms-hdmi-m-m-has-piv-250cd-ex-2169905/"}],
        use="Игры 144 Гц / Универсальный"),
    _mk("LG", "LG 24U411A-B", 2025, 23.8, "1920x1080 (Full HD)", "FHD 24\"", 120, "IPS", 1300, 250,
        "1x HDMI, 1x VGA", "Наклон, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-lg-23-8-24u411a-b-ips-fhd-cher-5ms-hdmi-vga-120hz-250cd-ex-2117816/"}],
        use="Офис / Дом / 120 Гц"),
    _mk("LG", "LG 24BA550-B", 2025, 23.8, "1920x1080 (Full HD)", "FHD 24\"", 100, "IPS", 1300, 250,
        "1x HDMI, 1x DP, 1x VGA", "Высота, наклон, поворот, Pivot, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-lg-23-8-24ba550-b-ips-fhd-cher-5ms-hdmi-dp-vga-m-m-has-100hz-2-2082017/"}],
        use="Офис / Эргономика", has_spk=True),
    _mk("Samsung", "Samsung S27D300GAIXCI", 2024, 27.0, "1920x1080 (Full HD)", "FHD 27\"", 100, "IPS", 1000, 250,
        "1x HDMI, 1x VGA", "Наклон, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-samsung-27-s27d300gaixci-ips-fhd-cher-5ms-hdmi-vga-100hz-250cd-2077570/"}],
        use="Офис / Дом"),
    _mk("ASUS", "ASUS VZ279HG", 2025, 27.0, "1920x1080 (Full HD)", "FHD 27\"", 120, "IPS", 1500, 250,
        "1x HDMI, 1x VGA", "Наклон, VESA 75x75",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-asus-27-vz279hg-ips-fhd-cher-hdmi-vga-120hz-250cd-2141373/"}],
        use="Офис / Дом / Ультратонкий 120 Гц"),
    _mk("ASUS", "ASUS VA279QGS", 2025, 27.0, "1920x1080 (Full HD)", "FHD 27\"", 120, "IPS", 1500, 350,
        "1x HDMI, 1x DP, 1x VGA", "Высота, наклон, поворот, Pivot, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-asus-27-va279qgs-ips-fhd-cher-1ms-hdmi-dp-vga-m-m-350cd-2125835/"}],
        use="Офис / Эргономика / 120 Гц", has_spk=True),
    _mk("ASUS", "ASUS Business VA249QGS", 2025, 23.8, "1920x1080 (Full HD)", "FHD 24\"", 120, "IPS", 1500, 300,
        "1x HDMI, 1x DP, 1x VGA, USB Hub", "Высота, наклон, поворот, Pivot, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-asus-23-8-va249qgs-ips-fhd-cher-1ms-hdmi-dp-vga-usb-m-m-has-pi-2139012/"}],
        use="Офис / Эргономика / 120 Гц", has_spk=True),
]


def main():
    with open(DB_PATH, "r", encoding="utf-8") as f:
        db = json.load(f)

    valid_brands = {m.get("brand") for m in db["catalog"]}
    existing_by_name = {(m.get("model") or "").strip().lower(): m for m in db["catalog"]}
    template_keys = list(db["catalog"][0].keys())
    max_id = max(m.get("id", 0) for m in db["catalog"])
    links_added = 0
    newly_covered = set()
    added_models = []

    for exact_key, sname, surl in MULTI_STORE_UPGRADES_W240:
        ex = existing_by_name.get(exact_key)
        if ex is not None:
            ex_urls = {s["url"].lower().rstrip("/") for s in (ex.get("stores") or []) if isinstance(s, dict)}
            if surl.lower().rstrip("/") not in ex_urls:
                ex.setdefault("stores", []).append({"name": sname, "url": surl})
                ex["is_ru"] = True
                links_added += 1

    for nm in MODELS_W240:
        assert nm["year"] >= 2024
        assert nm["brand"] in valid_brands, f"Invalid brand: {nm['brand']}"
        key = nm["model"].strip().lower()
        if key in existing_by_name:
            ex = existing_by_name[key]
            had_none = len(ex.get("stores") or []) == 0
            ex_urls = {s["url"].lower().rstrip("/") for s in (ex.get("stores") or []) if isinstance(s, dict)}
            for st in nm["stores"]:
                if st["url"].lower().rstrip("/") not in ex_urls:
                    ex.setdefault("stores", []).append(st)
                    ex["is_ru"] = True
                    links_added += 1
                    if had_none:
                        newly_covered.add(ex["model"])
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
            added_models.append(nm["model"])

    for m in db["catalog"]:
        for pk in ("rub", "duty", "hand", "usd", "cny", "min_rub", "price_retail_rf", "price_mp_rf"):
            if pk in m and m[pk] != 0:
                m[pk] = 0

    if "meta" in db and isinstance(db["meta"], dict):
        db["meta"]["version"] = "Wave 236-240 (2026-11-30)"

    with open(DB_PATH, "w", encoding="utf-8") as f:
        json.dump(db, f, ensure_ascii=False, indent=2)

    direct_total = sum(1 for m in db["catalog"] if len(m.get("stores") or []) > 0)
    print(f"Links added to existing: {links_added} (newly covered: {len(newly_covered)}: {sorted(newly_covered)})")
    print(f"New 2024-2026 retail models added: {len(added_models)}: {added_models}")
    print(f"Total catalog: {len(db['catalog'])}, direct RF models: {direct_total}")


if __name__ == "__main__":
    main()
