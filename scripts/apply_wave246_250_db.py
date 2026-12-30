#!/usr/bin/env python3
"""Wave 246-250 (Jubilee Wave 250) database update:
Attach verified 1-to-1 canonical direct RF store cards (Citilink)
as multi-store upgrades (DNS + Citilink) and add missing 2024-2026 RF retail models
(MSI, Acer, LG, Dahua). Prices strictly remain 0.
"""
import json
from pathlib import Path
from scripts.apply_wave231_235_db import _mk

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "database_master.json"

MULTI_STORE_UPGRADES_W250 = [
    ("asus rog strix xg32ucg", "Ситилинк", "https://www.citilink.ru/product/monitor-asus-31-5-xg32ucg-ips-4k-cher-1ms-hdmi-dp-usb-has-piv-180hz-40-2132824/"),
    ("asus pa278cgrv", "Ситилинк", "https://www.citilink.ru/product/monitor-asus-27-pa278cgrv-ips-2k-cher-4ms-hdmi-dp-usb-m-m-has-piv-144h-2196387/"),
    ("asus va249hg", "Ситилинк", "https://www.citilink.ru/product/monitor-asus-23-8-va249hg-ips-fhd-cher-1ms-hdmi-vga-120hz-300cd-2147059/"),
    ("asus pa248qfv", "Ситилинк", "https://www.citilink.ru/product/monitor-asus-24-pa248qfv-ips-fhd-cher-hdmi-dp-vga-usb-m-m-has-piv-350c-2183782/"),
    ("aoc cu34g4", "Ситилинк", "https://www.citilink.ru/product/monitor-aoc-34-cu34g4-va-fhd-cher-1ms-hdmi-dp-has-180hz-300cd-cur-2105180/"),
]

MODELS_W250 = [
    _mk("MSI", "MSI MAG401QR", 2024, 40.0, "3440x1440 (UWQHD)", "UWQHD 40\"", 155, "IPS", 1000, 400,
        "2x HDMI 2.0b, 1x DP 1.4a, 1x USB-C (PD 65W), USB Hub", "Наклон, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-msi-mag401qr-40-chernyi-9s6-3ea54h-005-1977733/"}],
        use="Ультраширокий 40″ / Игры 155 Гц / USB-C"),
    _mk("Acer", "Acer Vero CB272UGbmiiprx", 2025, 27.0, "2560x1440 (QHD)", "QHD 27\"", 120, "IPS", 1300, 350,
        "2x HDMI, 1x DP", "Высота, наклон, поворот, Pivot, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-acer-27-cb272ugbmiiprx-ips-2k-cher-1ms-hdmi-dp-m-m-has-piv-350-2084554/"}],
        use="Офис / QHD / 120 Гц / Эргономика", has_spk=True),
    _mk("LG", "LG UltraWide 29WP500-B", 2024, 29.0, "2560x1080 (WFHD)", "WFHD 29\"", 75, "IPS", 1000, 350,
        "2x HDMI 1.4", "Наклон, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-lg-ultrawide-29wp500-b-29-chernyi-29wp500-b-aruz-1886779/"}],
        use="Ультраширокий 21:9 / Офис / Дом"),
    _mk("LG", "LG UltraWide 29WQ600-W", 2024, 29.0, "2560x1080 (WFHD)", "WFHD 29\"", 100, "IPS", 1000, 250,
        "1x HDMI, 1x DP, 1x USB-C", "Наклон, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-lg-ultrawide-29wq600-w-29-serebristyi-29wq600-w-aruz-1913017/"}],
        use="Ультраширокий 21:9 / USB-C / 100 Гц", has_spk=True),
    _mk("Dahua", "Dahua DHI-LM27-B221S", 2025, 27.0, "1920x1080 (Full HD)", "FHD 27\"", 144, "IPS", 1000, 250,
        "1x HDMI, 1x DP", "Наклон, VESA 75x75",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-dahua-27-dhi-lm27-b221s-ips-fhd-cher-1ms-hdmi-dp-m-m-144hz-250-2128373/"}],
        use="Офис / Дом / 144 Гц", has_spk=True),
    _mk("Dahua", "Dahua DHI-LM24-B221YS", 2025, 23.8, "1920x1080 (Full HD)", "FHD 24\"", 144, "IPS", 1200, 250,
        "1x HDMI 2.0, 1x VGA", "Наклон, VESA 75x75",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-dahua-23-8-dhi-lm24-b221ys-ips-fhd-cher-1ms-hdmi-vga-m-m-144hz-2194996/"}],
        use="Дом / Игры 144 Гц", has_spk=True),
    _mk("Dahua", "Dahua DHI-LM24-C221P", 2026, 23.8, "1920x1080 (Full HD)", "FHD 24\"", 144, "IPS", 1000, 250,
        "1x HDMI 1.4, 1x VGA", "Наклон, VESA 75x75",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-dahua-23-8-dhi-lm24-c221p-ips-fhd-s-seryi-5ms-hdmi-vga-144hz-2-2201930/"}],
        use="Офис / Дом / 144 Гц"),
    _mk("Dahua", "Dahua DHI-LM24-A221Y", 2025, 23.8, "1920x1080 (Full HD)", "FHD 24\"", 144, "IPS", 1200, 250,
        "1x HDMI, 1x VGA", "Наклон, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-dahua-23-8-dhi-lm24-a221y-ips-fhd-cher-1ms-hdmi-vga-144hz-250c-2149473/"}],
        use="Офис / Дом / 144 Гц"),
    _mk("Dahua", "Dahua DHI-LM24-A200Y", 2025, 23.8, "1920x1080 (Full HD)", "FHD 24\"", 100, "VA", 3000, 250,
        "1x HDMI, 1x VGA", "Наклон, VESA 75x75",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-dahua-23-8-dhi-lm24-a200y-va-fhd-cher-5ms-hdmi-vga-m-m-100hz-2-2105784/"}],
        use="Офис / Дом / Контраст VA"),
    _mk("Dahua", "Dahua DHI-LM24-B201E", 2024, 23.8, "1920x1080 (Full HD)", "FHD 24\"", 100, "IPS", 1000, 300,
        "1x HDMI, 1x DP, 1x VGA", "Наклон, VESA 75x75",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-dahua-23-8-dhi-lm24-b201e-ips-fhd-cher-7ms-hdmi-vga-100hz-300c-2026830/"}],
        use="Офис / Дом / 100 Гц"),
    _mk("Dahua", "Dahua DHI-LM32-E330CA", 2025, 31.5, "2560x1440 (QHD)", "QHD 32\"", 180, "VA", 3000, 300,
        "2x HDMI, 1x DP", "Высота, наклон, поворот, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-dahua-31-5-dhi-lm32-e330ca-va-2k-cher-1ms-hdmi-dp-has-180hz-30-2149330/"}],
        use="Игры 180 Гц / QHD 32″ / Изогнутый"),
    _mk("Dahua", "Dahua DHI-LM32-C301B", 2025, 31.5, "2560x1440 (QHD)", "QHD 32\"", 75, "IPS", 1200, 300,
        "2x HDMI, 1x DP", "Наклон, VESA 75x75",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-dahua-31-5-dhi-lm32-c301b-ips-qhd-cher-5ms-hdmi-dp-100hz-300cd-2078298/"}],
        use="Офис / QHD 32″"),
    _mk("Dahua", "Dahua LM32-P301A", 2024, 31.5, "2560x1440 (QHD)", "QHD 32\"", 75, "IPS", 1200, 350,
        "1x HDMI, 1x DP, 1x USB-C", "Высота, наклон, поворот, Pivot, VESA 75x75",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-dahua-31-5-lm32-p301a-ips-2k-cher-4ms-hdmi-dp-usb-has-piv-75hz-2033034/"}],
        use="Офис / USB-C / QHD 32″"),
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

    for exact_key, sname, surl in MULTI_STORE_UPGRADES_W250:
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

    for nm in MODELS_W250:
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
        db["meta"]["version"] = "Wave 246-250 (2026-11-30)"

    with open(DB_PATH, "w", encoding="utf-8") as f:
        json.dump(db, f, ensure_ascii=False, indent=2)

    direct_total = sum(1 for m in db["catalog"] if len(m.get("stores") or []) > 0)
    multi_total = sum(1 for m in db["catalog"] if len(m.get("stores") or []) >= 2)
    print(f"Links added to existing: {links_added} (newly covered={len(newly_covered)}: {newly_covered}; multi-store={len(multi_upgraded)}: {multi_upgraded})")
    print(f"New 2024-2026 retail models added: {len(added_models)}: {added_models}")
    print(f"Total catalog: {len(db['catalog'])}, direct RF models: {direct_total}, multi-store (2+): {multi_total}")


if __name__ == "__main__":
    main()
