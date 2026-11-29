#!/usr/bin/env python3
"""Wave 206-210 database update:
Attach verified 1-to-1 canonical direct RF store cards (DNS & Citilink) to cross 1,300+ direct RF cards in COVERAGE_REPORT.md.
Prices strictly remain 0.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "database_master.json"

EXACT_LINK_UPGRADES_W210 = [
    (
        "aoc u27g4",
        "DNS",
        "https://www.dns-shop.ru/product/a60648fb0b82d582/27-monitor-aoc-u27g4-cernyj/",
    ),
    (
        "aoc 24g4xe",
        "Ситилинк",
        "https://www.citilink.ru/product/monitor-aoc-23-8-24g4xe-ips-fhd-cher-hdmi-dp-m-m-180hz-300cd-2048993/",
    ),
    (
        "asus rog strix xg27wcs",
        "DNS",
        "https://www.dns-shop.ru/product/bffc03bf4275d582/27-monitor-asus-rog-strix-xg27wcs-cernyj/",
    ),
]

NEW_MODELS_W210 = [
    {
        "brand": "Acer",
        "brand_canonical": "Acer",
        "subbrand": "SA2",
        "model": "Acer SA272P1bi",
        "reg": "RU / Global",
        "is_ru": True,
        "oem": "IPS FHD 144Hz",
        "year": 2025,
        "ver": "Серия 2025",
        "tier": "B",
        "use": "Офис / Дом / Базовые игры 144 Гц",
        "diag": 27.0,
        "res": "1920x1080 (Full HD)",
        "cat": "FHD 27\"",
        "hz": "144 Гц",
        "max_hz": 144,
        "gtg80": "4 мс",
        "gtg100": "7 мс",
        "od": "Normal",
        "in_lag": "6.5 мс",
        "vrr": "Adaptive-Sync",
        "osd": "Acer Display Widget",
        "ptype": "IPS",
        "pmodel": "27\" FHD IPS 144Hz",
        "subp": "RGB Stripe",
        "coat": "Матовое антибликовое (Matte)",
        "zones": 0,
        "fald": "Нет",
        "cr": 1000,
        "sdr_min": "35 нит",
        "sdr_max": "250 нит",
        "hdr": 250,
        "hdr_apl": "SDR 250 нит",
        "hdr_full": "250 нит",
        "srgb": "99%",
        "argb": "75%",
        "dci": "82%",
        "srgb_audit": "99% sRGB",
        "ports": "1x HDMI 1.4, 1x VGA",
        "spk": "Нет",
        "has_spk": False,
        "kvm": "Нет",
        "has_kvm": False,
        "ergo": "Наклон, VESA 75x75",
        "h_mm": 0,
        "comm": "Ультратонкий 27″ IPS 144 Гц 2025 года для офиса и повседневных задач с прямой карточкой Ситилинка.",
        "risk": "Нет DisplayPort; подставка только с наклоном.",
        "stores": [
            {
                "name": "Ситилинк",
                "url": "https://www.citilink.ru/product/monitor-acer-27-sa272p1bi-ips-fhd-cher-4ms-hdmi-vga-144hz-250cd-2127148/",
            }
        ],
        "aspect": "16:9",
        "panel_gen": "IPS 144Hz Office (2025)",
    },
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

    for exact_key, sname, surl in EXACT_LINK_UPGRADES_W210:
        ex = existing_by_name.get(exact_key)
        if ex is not None:
            had_none = len(ex.get("stores") or []) == 0
            ex_urls = {s["url"].lower().rstrip("/") for s in (ex.get("stores") or []) if isinstance(s, dict)}
            if surl.lower().rstrip("/") not in ex_urls:
                ex.setdefault("stores", []).append({"name": sname, "url": surl})
                ex["is_ru"] = True
                links_added += 1
                if had_none:
                    newly_covered.add(ex["model"])

    for nm in NEW_MODELS_W210:
        assert nm["year"] >= 2024
        assert nm["brand"] in valid_brands
        key = nm["model"].strip().lower()
        if key not in existing_by_name:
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

    if "meta" in db and isinstance(db["meta"], dict):
        db["meta"]["version"] = "Wave 206-210 (2026-11-30)"

    with open(DB_PATH, "w", encoding="utf-8") as f:
        json.dump(db, f, ensure_ascii=False, indent=2)

    direct_total = sum(1 for m in db["catalog"] if len(m.get("stores") or []) > 0)
    print(f"Links added: {links_added} (newly covered: {sorted(newly_covered)}), new models: {added_models}")
    print(f"Total catalog: {len(db['catalog'])}, direct RF models: {direct_total}")


if __name__ == "__main__":
    main()
