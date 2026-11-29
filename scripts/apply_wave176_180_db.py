#!/usr/bin/env python3
"""Wave 176-180 database update:
Add verified 2024-2026 monitors with canonical Citilink direct product cards (prices = 0, year >= 2024)
and upgrade exact existing 2025-2026 models with verified direct RF cards.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "database_master.json"

NEW_MODELS_W180 = [
    {
        "brand": "ASUS",
        "brand_canonical": "ASUS",
        "subbrand": "ROG Strix",
        "model": "ASUS ROG Strix XG27AQDNG",
        "reg": "RU / Global",
        "is_ru": True,
        "oem": "QD-OLED QHD 360Hz",
        "year": 2026,
        "ver": "Новинка 2026",
        "tier": "S",
        "use": "Киберспорт / HDR / Универсальный QHD",
        "diag": 27.0,
        "res": "2560x1440 (QHD)",
        "cat": "QHD OLED 27\"",
        "hz": "360 Гц",
        "max_hz": 360,
        "gtg80": "0.03 мс",
        "gtg100": "0.1 мс",
        "od": "Не требуется (OLED)",
        "in_lag": "1.8 мс",
        "vrr": "FreeSync Premium Pro / G-Sync Compatible",
        "osd": "ASUS DisplayWidget Center",
        "ptype": "QD-OLED",
        "pmodel": "27\" QHD QD-OLED 360Hz",
        "subp": "QD-OLED Gen 3 (треугольный RGB)",
        "coat": "Глянцевое антибликовое (Glossy AR)",
        "zones": 3686400,
        "fald": "Попиксельный (QD-OLED)",
        "cr": 1500000,
        "sdr_min": "20 нит",
        "sdr_max": "250 нит",
        "hdr": 1000,
        "hdr_apl": "DisplayHDR True Black 400 / 1000 нит пик",
        "hdr_full": "250 нит",
        "srgb": "100%",
        "argb": "97%",
        "dci": "99%",
        "srgb_audit": "100% sRGB / 99% DCI-P3",
        "ports": "2x HDMI 2.1, 1x DisplayPort 1.4, 2x USB-A, 3.5 мм",
        "spk": "Нет",
        "has_spk": False,
        "kvm": "Нет",
        "has_kvm": False,
        "ergo": "Высота, наклон, поворот, Pivot 90°, VESA 100x100",
        "h_mm": 120,
        "comm": "Киберспортивный 27″ QHD QD-OLED 360 Гц 2026 года со встроенным БП, 2×HDMI 2.1, Pivot и прямой карточкой Ситилинка.",
        "risk": "Типичный для OLED риск остаточного изображения при многочасовой статике.",
        "stores": [
            {
                "name": "Ситилинк",
                "url": "https://www.citilink.ru/product/monitor-asus-27-xg27aqdng-qd-oled-2k-cher-hdmi-dp-usb-has-piv-360hz-45-2181047/",
            }
        ],
        "aspect": "16:9",
        "panel_gen": "QD-OLED Gen 3 360Hz (2026)",
    },
    {
        "brand": "Philips",
        "brand_canonical": "Philips",
        "subbrand": "Evnia",
        "model": "Philips Evnia 27M2N3200S",
        "reg": "RU / Global",
        "is_ru": True,
        "oem": "Fast IPS FHD 180Hz",
        "year": 2024,
        "ver": "Серия 2024",
        "tier": "B+",
        "use": "Игры / Универсальный FHD",
        "diag": 27.0,
        "res": "1920x1080 (Full HD)",
        "cat": "FHD 27\"",
        "hz": "180 Гц",
        "max_hz": 180,
        "gtg80": "1 мс",
        "gtg100": "4.5 мс",
        "od": "SmartResponse",
        "in_lag": "4.2 мс",
        "vrr": "Adaptive-Sync",
        "osd": "Philips SmartControl",
        "ptype": "IPS",
        "pmodel": "27\" FHD Fast IPS 180Hz",
        "subp": "RGB Stripe",
        "coat": "Матовое антибликовое (Matte)",
        "zones": 0,
        "fald": "Нет",
        "cr": 1000,
        "sdr_min": "35 нит",
        "sdr_max": "300 нит",
        "hdr": 300,
        "hdr_apl": "HDR10 (SDR 300 нит)",
        "hdr_full": "300 нит",
        "srgb": "100%",
        "argb": "82%",
        "dci": "90%",
        "srgb_audit": "100% sRGB",
        "ports": "2x HDMI 2.0, 1x DisplayPort 1.4, 3.5 мм",
        "spk": "Встроенные динамики",
        "has_spk": True,
        "kvm": "Нет",
        "has_kvm": False,
        "ergo": "Наклон, VESA 100x100",
        "h_mm": 0,
        "comm": "Игровой 27″ Fast IPS 180 Гц серии Evnia со встроенным БП, динамиками, 2×HDMI + DP и прямой карточкой Ситилинка.",
        "risk": "Плотность 82 PPI (Full HD на 27″); подставка без регулировки высоты.",
        "stores": [
            {
                "name": "Ситилинк",
                "url": "https://www.citilink.ru/product/monitor-philips-27-27m2n3200s-ips-fhd-cher-1ms-hdmi-dp-m-m-180hz-300cd-2012852/",
            }
        ],
        "aspect": "16:9",
        "panel_gen": "Fast IPS 180Hz (2024)",
    },
    {
        "brand": "ASUS",
        "brand_canonical": "ASUS",
        "subbrand": "TUF Gaming",
        "model": "ASUS TUF Gaming VG27VQ3B",
        "reg": "RU / Global",
        "is_ru": True,
        "oem": "Fast VA FHD 180Hz 1500R",
        "year": 2024,
        "ver": "Серия 2024",
        "tier": "B",
        "use": "Игры / Фильмы / Тёмная комната",
        "diag": 27.0,
        "res": "1920x1080 (Full HD)",
        "cat": "FHD 27\"",
        "hz": "180 Гц",
        "max_hz": 180,
        "gtg80": "4 мс",
        "gtg100": "8 мс",
        "od": "Variable Overdrive",
        "in_lag": "4.5 мс",
        "vrr": "AMD FreeSync",
        "osd": "ASUS DisplayWidget Center",
        "ptype": "VA",
        "pmodel": "27\" FHD Curved VA 180Hz 1500R",
        "subp": "RGB Stripe",
        "coat": "Матовое антибликовое (Matte)",
        "zones": 0,
        "fald": "Нет",
        "cr": 3000,
        "sdr_min": "35 нит",
        "sdr_max": "250 нит",
        "hdr": 250,
        "hdr_apl": "SDR 250 нит",
        "hdr_full": "250 нит",
        "srgb": "99%",
        "argb": "78%",
        "dci": "85%",
        "srgb_audit": "99% sRGB",
        "ports": "2x HDMI 2.0, 1x DisplayPort 1.2, 3.5 мм",
        "spk": "Встроенные динамики 2x2 Вт",
        "has_spk": True,
        "kvm": "Нет",
        "has_kvm": False,
        "ergo": "Наклон, VESA 100x100",
        "h_mm": 0,
        "comm": "Изогнутый 27″ 1500R VA 180 Гц со встроенным БП, динамиками 2×2 Вт, 2×HDMI + DP и прямой карточкой Ситилинка.",
        "risk": "Типичное для VA смазывание в тёмных переходах и яркость 250 кд/м².",
        "stores": [
            {
                "name": "Ситилинк",
                "url": "https://www.citilink.ru/product/monitor-asus-27-vg27vq3b-va-fhd-cher-1ms-dvi-hdmi-dp-m-m-180hz-250cd-2046676/",
            }
        ],
        "aspect": "16:9",
        "panel_gen": "Curved VA 1500R 180Hz (2024)",
    },
    {
        "brand": "ASUS",
        "brand_canonical": "ASUS",
        "subbrand": "TUF Gaming",
        "model": "ASUS TUF Gaming VG249Q3A",
        "reg": "RU / Global",
        "is_ru": True,
        "oem": "Fast IPS FHD 180Hz",
        "year": 2024,
        "ver": "Серия 2024",
        "tier": "B+",
        "use": "Игры / Киберспорт 24\"",
        "diag": 23.8,
        "res": "1920x1080 (Full HD)",
        "cat": "FHD 24\"",
        "hz": "180 Гц",
        "max_hz": 180,
        "gtg80": "1 мс",
        "gtg100": "4.5 мс",
        "od": "Variable Overdrive",
        "in_lag": "4.0 мс",
        "vrr": "AMD FreeSync",
        "osd": "ASUS DisplayWidget Center",
        "ptype": "IPS",
        "pmodel": "23.8\" FHD Fast IPS 180Hz",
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
        "argb": "78%",
        "dci": "85%",
        "srgb_audit": "99% sRGB",
        "ports": "2x HDMI 2.0, 1x DisplayPort 1.2, 3.5 мм",
        "spk": "Встроенные динамики 2x2 Вт",
        "has_spk": True,
        "kvm": "Нет",
        "has_kvm": False,
        "ergo": "Наклон, VESA 100x100",
        "h_mm": 0,
        "comm": "Компактный игровой 23.8″ Fast IPS 180 Гц со встроенным БП, динамиками 4 Вт, 2×HDMI + DP и прямой карточкой Ситилинка.",
        "risk": "Подставка только с наклоном; для регулировки высоты нужен VESA 100×100.",
        "stores": [
            {
                "name": "Ситилинк",
                "url": "https://www.citilink.ru/product/monitor-asus-23-8-vg249q3a-ips-fhd-cher-1ms-hdmi-dp-m-m-180hz-250cd-in-2046277/",
            }
        ],
        "aspect": "16:9",
        "panel_gen": "Fast IPS 180Hz (2024)",
    },
]

EXACT_UPGRADES_W180 = [
    (
        "asus rog strix xg27jcg",
        "Ситилинк",
        "https://www.citilink.ru/product/monitor-asus-27-xg27jcg-ips-5k-cher-0-03ms-hdmi-dp-usb-has-piv-180hz-3-2173076/",
    ),
]


def main():
    with open(DB_PATH, "r", encoding="utf-8") as f:
        db = json.load(f)

    existing_by_name = {(m.get("model") or "").strip().lower(): m for m in db["catalog"]}
    template_keys = list(db["catalog"][0].keys())
    max_id = max(m.get("id", 0) for m in db["catalog"])
    added = []
    upgraded = []

    for nm in NEW_MODELS_W180:
        assert nm["year"] >= 2024, f"Obsolete model blocked: {nm['model']}"
        key = nm["model"].strip().lower()
        if key in existing_by_name:
            ex = existing_by_name[key]
            ex_urls = {s["url"].lower().rstrip("/") for s in (ex.get("stores") or []) if isinstance(s, dict)}
            for st in nm.get("stores") or []:
                if st["url"].lower().rstrip("/") not in ex_urls:
                    ex.setdefault("stores", []).append(st)
                    upgraded.append(nm["model"])
        else:
            max_id += 1
            rec = {k: "" for k in template_keys}
            rec.update({
                "id": max_id,
                "is_ru": bool(nm.get("is_ru", False)),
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
            rec["has_ld"] = ("OLED" in rec["ptype"]) or ("Mini-LED" in rec["ptype"])
            db["catalog"].append(rec)
            existing_by_name[key] = rec
            added.append(nm["model"])

    for exact_key, sname, surl in EXACT_UPGRADES_W180:
        ex = existing_by_name.get(exact_key)
        if ex:
            ex_urls = {s["url"].lower().rstrip("/") for s in (ex.get("stores") or []) if isinstance(s, dict)}
            if surl.lower().rstrip("/") not in ex_urls:
                ex.setdefault("stores", []).append({"name": sname, "url": surl})
                upgraded.append(ex["model"])

    if "meta" in db and isinstance(db["meta"], dict):
        db["meta"]["version"] = "Wave 176-180 (2026-11-30)"

    with open(DB_PATH, "w", encoding="utf-8") as f:
        json.dump(db, f, ensure_ascii=False, indent=2)

    print(f"Added 2024-2026 models ({len(added)}): {added}")
    print(f"Upgraded exact Citilink cards ({len(upgraded)}): {upgraded}")
    print(f"New total catalog count: {len(db['catalog'])}")


if __name__ == "__main__":
    main()
