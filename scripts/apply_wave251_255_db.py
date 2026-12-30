#!/usr/bin/env python3
"""Wave 251-255 database update:
Attach verified 1-to-1 canonical direct RF store cards (Citilink)
for 2024-2025 Dell (P2425/P2725 Pivot + USB-C 90W), MSI, AOC, Acer, Huawei
models (both new models and multi-store upgrades). Prices strictly remain 0.
"""
import json
from pathlib import Path
from scripts.apply_wave231_235_db import _mk

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "database_master.json"

MODELS_W255 = [
    _mk("Dell (Alienware)", "Dell P2725HE", 2024, 27.0, "1920x1080 (Full HD)", "FHD 27\"", 100, "IPS", 1500, 300,
        "1x HDMI 1.4, 1x DP 1.4, 1x USB-C (PD 90W), RJ-45, USB Hub", "Высота, наклон, поворот, Pivot, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-dell-27-p2725he-ips-fhd-cher-5ms-hdmi-dp-usb-has-piv-100hz-300-2026383/"}],
        use="Офис / USB-C 90W / Pivot / 100 Гц"),
    _mk("Dell (Alienware)", "Dell S2425H", 2024, 23.8, "1920x1080 (Full HD)", "FHD 24\"", 100, "IPS", 1500, 250,
        "2x HDMI", "Наклон, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-dell-23-8-s2425h-ips-fhd-cher-8ms-hdmi-vga-m-m-100hz-250cd-2024335/"}],
        use="Офис / Дом / 100 Гц", has_spk=True),
    _mk("Dell (Alienware)", "Dell P2425", 2024, 24.0, "1920x1200 (WUXGA)", "WUXGA 24\"", 100, "IPS", 1500, 300,
        "1x HDMI 1.4, 1x DP 1.2, 1x VGA, USB-C (PD 15W), USB Hub", "Высота, наклон, поворот, Pivot, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-dell-23-8-p2425-ips-wu-cher-5ms-hdmi-dp-usb-has-piv-100hz-300c-2043960/"}],
        use="Офис 16:10 / Pivot / 100 Гц"),
    _mk("Dell (Alienware)", "Dell P2725H", 2024, 27.0, "1920x1080 (Full HD)", "FHD 27\"", 100, "IPS", 1500, 300,
        "1x HDMI, 1x DP, 1x VGA, USB-C (PD 15W), USB Hub", "Высота, наклон, поворот, Pivot, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-dell-27-p2725h-ips-fhd-cher-5ms-hdmi-dp-vga-usb-m-m-has-piv-10-2024339/"}],
        use="Офис / Pivot / 100 Гц"),
    _mk("Dell (Alienware)", "Dell P2425HE", 2024, 23.8, "1920x1080 (Full HD)", "FHD 24\"", 100, "IPS", 1500, 250,
        "1x HDMI 1.4, 1x DP 1.4, 1x USB-C (PD 90W), RJ-45, USB Hub", "Высота, наклон, поворот, Pivot, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-dell-23-8-p2425he-ips-fhd-cher-5ms-hdmi-dp-usb-has-piv-100hz-2-2048999/"}],
        use="Офис / USB-C 90W / Pivot / 100 Гц"),
    _mk("Dell (Alienware)", "Dell P2425H", 2024, 23.8, "1920x1080 (Full HD)", "FHD 24\"", 100, "IPS", 1500, 250,
        "1x HDMI, 1x DP, 1x VGA, USB-C (PD 15W), USB Hub", "Высота, наклон, поворот, Pivot, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-dell-23-8-p2425h-ips-fhd-cher-hdmi-dp-vga-usb-has-piv-100hz-25-2024467/"}],
        use="Офис / Pivot / 100 Гц"),
    _mk("MSI", "MSI Pro MP271 E14A", 2025, 27.0, "1920x1080 (Full HD)", "FHD 27\"", 144, "IPS", 1500, 300,
        "1x HDMI, 1x DP, 1x VGA", "Наклон, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-msi-27-mp271-e14a-ips-fhd-cher-1ms-hdmi-dp-vga-m-m-144hz-300cd-2131928/"}],
        use="Офис / Дом / 144 Гц", has_spk=True),
    _mk("MSI", "MSI Pro MP242 E14A", 2025, 23.8, "1920x1080 (Full HD)", "FHD 24\"", 144, "IPS", 1500, 300,
        "1x HDMI, 1x DP, 1x VGA", "Наклон, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-msi-23-8-mp242-e14a-ips-fhd-cher-hdmi-dp-vga-m-m-144hz-300cd-i-2160163/"}],
        use="Офис / Дом / 144 Гц", has_spk=True),
    _mk("MSI", "MSI MAG 274QF X24", 2025, 27.0, "2560x1440 (QHD)", "QHD 27\"", 240, "IPS", 1000, 250,
        "2x HDMI, 1x DP", "Наклон, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-msi-27-274qf-x24-ips-quad-2k-1440p-cher-hdmi-dp-usb-has-piv-24-2109598/"}],
        use="Игры 240 Гц / QHD"),
    _mk("MSI", "MSI MAG 274UPF E2", 2024, 27.0, "3840x2160 (4K UHD)", "4K 27\"", 160, "IPS", 1000, 400,
        "2x HDMI 2.1, 1x DP 1.4a, 1x USB-C (PD 15W)", "Высота, наклон, поворот, Pivot, VESA 75x75",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-msi-27-mag-274upf-e2-ips-4k-cher-hdmi-dp-usb-has-piv-144hz-400-2009156/"}],
        use="Игры 4K 160 Гц / Консоли / Pivot"),
    _mk("AOC", "AOC 27G42E", 2025, 27.0, "1920x1080 (Full HD)", "FHD 27\"", 180, "IPS", 1000, 300,
        "1x HDMI, 1x DP", "Наклон, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-aoc-27-27g42e-ips-fhd-cher-1ms-hdmi-dp-m-m-180hz-300cd-in-2105173/"}],
        use="Игры 180 Гц / Киберспорт"),
    _mk("Acer", "Acer EK271Gbmix", 2025, 27.0, "1920x1080 (Full HD)", "FHD 27\"", 120, "IPS", 1500, 250,
        "1x HDMI, 1x VGA", "Наклон, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-acer-27-ek271gbmix-ips-fhd-cher-1ms-hdmi-vga-m-m-120hz-250cd-e-2102542/"}],
        use="Офис / Дом / 120 Гц", has_spk=True),
    _mk("Acer", "Acer SA272UG0bmiipx", 2025, 27.0, "2560x1440 (QHD)", "QHD 27\"", 120, "IPS", 1300, 250,
        "2x HDMI, 1x DP", "Наклон, VESA 75x75",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-acer-27-sa272ug0bmiipx-ips-fhd-cher-4ms-hdmi-dp-m-m-120hz-250c-2117749/"}],
        use="Офис / QHD / 120 Гц", has_spk=True),
    _mk("Huawei", "Huawei MateView SE SSN-24BZ", 2024, 23.8, "1920x1080 (Full HD)", "FHD 24\"", 100, "IPS", 1000, 250,
        "1x HDMI, 1x DP", "Наклон, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-huawei-23-8-se-ssn-24bz-ips-fhd-cher-5ms-hdmi-vga-250cd-2111527/"}],
        use="Офис / Дом / Eye-Care"),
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

    for nm in MODELS_W255:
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
        db["meta"]["version"] = "Wave 251-255 (2026-11-30)"

    with open(DB_PATH, "w", encoding="utf-8") as f:
        json.dump(db, f, ensure_ascii=False, indent=2)

    direct_total = sum(1 for m in db["catalog"] if len(m.get("stores") or []) > 0)
    multi_total = sum(1 for m in db["catalog"] if len(m.get("stores") or []) >= 2)
    print(f"Links added to existing: {links_added} (newly covered={len(newly_covered)}: {newly_covered}; multi-store={len(multi_upgraded)}: {multi_upgraded})")
    print(f"New 2024-2025 retail models added: {len(added_models)}: {added_models}")
    print(f"Total catalog: {len(db['catalog'])}, direct RF models: {direct_total}, multi-store (2+): {multi_total}")


if __name__ == "__main__":
    main()
