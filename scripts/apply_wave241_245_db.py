#!/usr/bin/env python3
"""Wave 241-245 database update:
Attach verified 1-to-1 canonical direct RF store cards (Citilink)
to existing unlinked models, add multi-store upgrades (2+ stores),
and add missing 2024-2025 RF retail models to cross 1,410+ in COVERAGE_REPORT.md
and 1,425+ in api/v1/direct_rf.json. Prices strictly remain 0.
"""
import json
from pathlib import Path
from scripts.apply_wave231_235_db import _mk

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "database_master.json"

EXISTING_LINK_ATTACHMENTS_W245 = [
    # Previously unlinked (stores=0 -> 1)
    ("msi pro mp273w e14a", "Ситилинк", "https://www.citilink.ru/product/monitor-msi-27-mp273w-e14a-ips-bel-hdmi-dp-vga-m-m-144hz-250cd-ex-2170391/"),
    ("gigabyte mo27q28gr", "Ситилинк", "https://www.citilink.ru/product/monitor-gigabyte-27-mo27q28gr-oled-2k-cher-0-03ms-hdmi-dp-usb-m-m-has-2158679/"),
    ("gigabyte g27q20", "Ситилинк", "https://www.citilink.ru/product/monitor-gigabyte-27-g27q20-ips-2k-cher-hdmi-dp-has-piv-200hz-350cd-in-2158712/"),
    ("aoc q27g4zmn", "Ситилинк", "https://www.citilink.ru/product/monitor-aoc-27-q27g4zmn-va-quad-2k-1440p-cher-1ms-hdmi-dp-has-piv-240h-2122198/"),
    ("aoc q27b35e", "Ситилинк", "https://www.citilink.ru/product/monitor-aoc-27-q27b35e-ips-2k-cher-1ms-hdmi-dp-has-75hz-350cd-ex-2135440/"),
    ("lg 32u720a", "Ситилинк", "https://www.citilink.ru/product/monitor-lg-31-5-32u720a-b-va-4k-cher-5ms-hdmi-dp-usb-m-m-has-piv-60hz-2128137/"),
    # Multi-store upgrades (1 -> 2+ or 2 -> 3+ stores)
    ("asus rog strix oled xg27ucdmg", "Ситилинк", "https://www.citilink.ru/product/monitor-asus-26-5-xg27ucdmg-qd-oled-quad-4k-2160p-cher-0-03ms-hdmi-dp-2116015/"),
    ("gigabyte go27q24a", "Ситилинк", "https://www.citilink.ru/product/monitor-gigabyte-27-go27q24a-oled-2k-cher-0-03ms-hdmi-dp-m-m-piv-240hz-2158683/"),
    ("gigabyte mo27q28g", "Ситилинк", "https://www.citilink.ru/product/monitor-gigabyte-27-mo27q28g-oled-2k-cher-0-03ms-hdmi-dp-usb-m-m-has-p-2158681/"),
    ("tcl 27p2a pro", "Ситилинк", "https://www.citilink.ru/product/monitor-tcl-27-27p2a-pro-ips-qhd-cher-hdmi-dp-has-350cd-2193534/"),
    ("aoc cs24a", "Ситилинк", "https://www.citilink.ru/product/monitor-aoc-24-1-cs24a-tn-cher-0-3ms-hdmi-has-piv-610hz-in-2165139/"),
]

MODELS_W245 = [
    _mk("MSI", "MSI Pro MP275QPDG", 2025, 27.0, "2560x1440 (QHD)", "QHD 27\"", 100, "IPS", 1300, 300,
        "1x HDMI, 1x DP, 1x USB-C (PD 98W), USB Hub", "Высота, наклон, поворот, Pivot, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-msi-27-mp275qpdg-ips-qhd-cher-hdmi-dp-usb-m-m-cam-has-piv-100h-2109621/"}],
        use="Офис / USB-C / Веб-камера / QHD", has_spk=True),
    _mk("Acer", "Acer VG271UM3BMIIPX", 2024, 27.0, "2560x1440 (QHD)", "QHD 27\"", 180, "IPS", 1000, 250,
        "2x HDMI 2.0, 1x DP 1.2", "Наклон, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-acer-vg271um3bmiipx-27-chernyi-um-hv1ee-301-1957390/"}],
        use="Игры 180 Гц / QHD", has_spk=True),
    _mk("Philips", "Philips 27E1N2100D", 2025, 27.0, "1920x1080 (Full HD)", "FHD 27\"", 100, "IPS", 1300, 300,
        "1x HDMI, 1x DP, 1x VGA", "Наклон, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-philips-27-27e1n2100d-ips-fhd-cher-4ms-hdmi-dp-vga-100hz-300cd-2136943/"}],
        use="Офис / Дом / 100 Гц"),
    _mk("Lenovo", "Lenovo ThinkVision C27-30", 2024, 27.0, "1920x1080 (Full HD)", "FHD 27\"", 75, "VA", 3000, 250,
        "1x HDMI, 1x VGA", "Наклон, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-lenovo-27-c27-30-va-fhd-cher-4ms-hdmi-vga-75hz-250cd-in-2167348/"}],
        use="Офис / Дом / Контраст VA"),
    _mk("LG", "LG 32UN650K-W", 2025, 31.5, "3840x2160 (4K UHD)", "4K 32\"", 60, "IPS", 1000, 350,
        "2x HDMI, 1x DP", "Высота, наклон, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-lg-31-5-32un650k-w-ips-4k-bel-5ms-hdmi-dp-m-m-has-60hz-350cd-2078601/"}],
        use="4K Работа / Белый корпус / Динамики", has_spk=True),
    _mk("Philips", "Philips E Line 24E1N1100A", 2024, 23.8, "1920x1080 (Full HD)", "FHD 24\"", 120, "IPS", 1500, 300,
        "1x HDMI, 1x VGA", "Наклон, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-philips-23-8-24e1n1100a-ips-fhd-cher-1ms-hdmi-vga-m-m-100hz-25-2031975/"}],
        use="Офис / Дом / 120 Гц", has_spk=True),
    _mk("Philips", "Philips 24E2N2100", 2025, 23.8, "1920x1080 (Full HD)", "FHD 24\"", 120, "IPS", 1500, 300,
        "1x HDMI, 1x VGA", "Наклон, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-philips-23-8-24e2n2100-ips-fhd-cher-4ms-hdmi-vga-120hz-300cd-2127095/"}],
        use="Офис / Дом / 120 Гц"),
    _mk("Philips", "Philips E Line 24E1N1100D", 2024, 23.8, "1920x1080 (Full HD)", "FHD 24\"", 100, "IPS", 1300, 250,
        "1x HDMI, 1x DP, 1x VGA", "Наклон, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-philips-23-8-24e1n1100d-ips-fhd-cher-4ms-hdmi-dp-vga-m-m-120hz-2078903/"}],
        use="Офис / Дом", has_spk=True),
    _mk("Philips", "Philips 24E1N2100D", 2025, 23.8, "1920x1080 (Full HD)", "FHD 24\"", 120, "IPS", 1500, 300,
        "1x HDMI, 1x DVI, 1x VGA", "Наклон, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-philips-23-8-24e1n2100d-ips-fhd-cher-4ms-dvi-hdmi-vga-120hz-30-2136947/"}],
        use="Офис / Дом / 120 Гц"),
    _mk("Philips", "Philips 24E1N2100A", 2025, 23.8, "1920x1080 (Full HD)", "FHD 24\"", 120, "IPS", 1500, 300,
        "1x HDMI, 1x VGA", "Наклон, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-philips-23-8-24e1n2100a-ips-fhd-cher-4ms-hdmi-vga-m-m-120hz-30-2136945/"}],
        use="Офис / Дом / 120 Гц", has_spk=True),
    _mk("Acer", "Acer Vero V247YGbi", 2025, 23.8, "1920x1080 (Full HD)", "FHD 24\"", 120, "IPS", 1500, 250,
        "1x HDMI, 1x VGA", "Наклон, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-acer-23-8-v247ygbi-ips-fhd-cher-4ms-hdmi-120hz-250cd-2079756/"}],
        use="Офис / Дом / 120 Гц"),
    _mk("Acer", "Acer SB243YG0bi", 2025, 23.8, "1920x1080 (Full HD)", "FHD 24\"", 120, "IPS", 1000, 250,
        "1x HDMI, 1x VGA", "Наклон, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-acer-23-8-sb243yg0bi-ips-fhd-cher-1ms-hdmi-vga-120hz-250cd-ex-2068852/"}],
        use="Офис / Дом / Ультратонкий 120 Гц"),
    _mk("Acer", "Acer Vero V247YGbmipx", 2025, 23.8, "1920x1080 (Full HD)", "FHD 24\"", 120, "IPS", 1500, 250,
        "1x HDMI, 1x DP", "Наклон, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-acer-23-8-v247ygbmipx-ips-fhd-cher-4ms-hdmi-dp-120hz-250cd-2106541/"}],
        use="Офис / Дом / 120 Гц", has_spk=True),
    _mk("AOC", "AOC Basic-Line 24B3HA2", 2024, 23.8, "1920x1080 (Full HD)", "FHD 24\"", 100, "IPS", 1300, 250,
        "1x HDMI, 1x VGA", "Наклон, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-aoc-23-8-24b3ha2-ips-fhd-cher-4ms-hdmi-vga-100hz-250cd-2014743/"}],
        use="Офис / Дом", has_spk=True),
    _mk("AOC", "AOC 24G4HA", 2025, 23.8, "1920x1080 (Full HD)", "FHD 24\"", 200, "IPS", 1000, 300,
        "2x HDMI, 1x DP", "Высота, наклон, поворот, Pivot, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-aoc-24-24g4ha-ips-fhd-cher-kr-1ms-hdmi-dp-m-m-has-200hz-300cd-2177687/"}],
        use="Игры 200 Гц / Киберспорт", has_spk=True),
    _mk("Samsung", "Samsung Essential S3 S24D300GAIXCI", 2024, 24.0, "1920x1080 (Full HD)", "FHD 24\"", 100, "IPS", 1000, 250,
        "1x HDMI, 1x VGA", "Наклон, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-samsung-24-s24d300gaixci-ips-fhd-cher-5ms-hdmi-vga-usb-100hz-2-2088631/"}],
        use="Офис / Дом"),
    _mk("Samsung", "Samsung Essential S3 S24F330EAIXCI", 2025, 24.0, "1920x1080 (Full HD)", "FHD 24\"", 100, "VA", 3000, 250,
        "1x HDMI, 1x VGA", "Наклон, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-samsung-24-s24f330eaixci-va-4k-cher-5ms-hdmi-vga-100hz-250cd-e-2152834/"}],
        use="Офис / Дом / Контраст VA"),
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
    newly_covered = []
    multi_upgraded = []
    added_models = []

    for exact_key, sname, surl in EXISTING_LINK_ATTACHMENTS_W245:
        ex = existing_by_name.get(exact_key)
        assert ex is not None, f"Existing model not found: {exact_key}"
        norm_url = surl.lower().rstrip("/")
        ex_urls = {s["url"].lower().rstrip("/") for s in (ex.get("stores") or []) if isinstance(s, dict)}
        if norm_url not in ex_urls:
            had_none = len(ex.get("stores") or []) == 0
            ex.setdefault("stores", []).append({"name": sname, "url": surl})
            ex["is_ru"] = True
            all_existing_urls.add(norm_url)
            links_added += 1
            if had_none:
                newly_covered.append(ex["model"])
            else:
                multi_upgraded.append(ex["model"])

    for nm in MODELS_W245:
        assert nm["year"] >= 2024
        assert nm["brand"] in valid_brands, f"Invalid brand: {nm['brand']}"
        st_url = nm["stores"][0]["url"].lower().rstrip("/")
        if st_url in all_existing_urls:
            continue
        key = nm["model"].strip().lower()
        if key in existing_by_name:
            ex = existing_by_name[key]
            had_none = len(ex.get("stores") or []) == 0
            ex.setdefault("stores", []).append(nm["stores"][0])
            ex["is_ru"] = True
            all_existing_urls.add(st_url)
            links_added += 1
            if had_none:
                newly_covered.append(ex["model"])
            else:
                multi_upgraded.append(ex["model"])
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
        db["meta"]["version"] = "Wave 241-245 (2026-11-30)"

    with open(DB_PATH, "w", encoding="utf-8") as f:
        json.dump(db, f, ensure_ascii=False, indent=2)

    direct_total = sum(1 for m in db["catalog"] if len(m.get("stores") or []) > 0)
    multi_total = sum(1 for m in db["catalog"] if len(m.get("stores") or []) >= 2)
    print(f"Links added to existing: {links_added} (newly covered={len(newly_covered)}: {newly_covered}; multi-store={len(multi_upgraded)}: {multi_upgraded})")
    print(f"New 2024-2025 retail models added: {len(added_models)}: {added_models}")
    print(f"Total catalog: {len(db['catalog'])}, direct RF models: {direct_total}, multi-store (2+): {multi_total}")


if __name__ == "__main__":
    main()
