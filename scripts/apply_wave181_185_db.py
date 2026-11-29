#!/usr/bin/env python3
"""Wave 181-185 database update:
Add verified 2025-2026 monitors with canonical Citilink direct cards and upgrade exact DNS card (prices = 0, year >= 2024).
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "database_master.json"

NEW_MODELS_W185 = [
    {
        "brand": "Dahua",
        "brand_canonical": "Dahua",
        "subbrand": "Gaming",
        "model": "Dahua DHI-LM27-E431A",
        "reg": "RU / Global",
        "is_ru": True,
        "oem": "Fast IPS 4K 160Hz / FHD 320Hz Dual-Mode",
        "year": 2026,
        "ver": "Новинка 2026",
        "tier": "A",
        "use": "4K Игры / Dual-Mode 320 Гц / HiDPI 163 PPI",
        "diag": 27.0,
        "res": "3840x2160 (4K UHD)",
        "cat": "4K 27\"",
        "hz": "160 Гц (Dual-Mode 320 Гц FHD)",
        "max_hz": 160,
        "gtg80": "1 мс",
        "gtg100": "4.2 мс",
        "od": "Fast",
        "in_lag": "3.6 мс",
        "vrr": "Adaptive-Sync",
        "osd": "Dahua OSD",
        "ptype": "IPS",
        "pmodel": "27\" 4K IPS 160Hz / FHD 320Hz Dual-Mode",
        "subp": "RGB Stripe (163 PPI HiDPI)",
        "coat": "Матовое антибликовое (Matte)",
        "zones": 0,
        "fald": "Нет",
        "cr": 1000,
        "sdr_min": "35 нит",
        "sdr_max": "300 нит",
        "hdr": 300,
        "hdr_apl": "HDR10 (300 нит)",
        "hdr_full": "300 нит",
        "srgb": "100%",
        "argb": "90%",
        "dci": "98%",
        "srgb_audit": "100% sRGB / 98% DCI-P3",
        "ports": "2x HDMI 2.1, 2x DisplayPort 1.4, 3.5 мм",
        "spk": "Нет",
        "has_spk": False,
        "kvm": "Нет",
        "has_kvm": False,
        "ergo": "Высота 110 мм, наклон, поворот, Pivot 90°, VESA 100x100",
        "h_mm": 110,
        "comm": "Двухрежимный 27″ 4K 160 Гц / FHD 320 Гц IPS 2026 года с охватом 98% DCI-P3, 2×HDMI 2.1 + 2×DP 1.4, Pivot 90° и прямой карточкой Ситилинка.",
        "risk": "Внешний блок питания; нет аппаратного FALD для яркого HDR.",
        "stores": [
            {
                "name": "Ситилинк",
                "url": "https://www.citilink.ru/product/monitor-dahua-27-dhi-lm27-e431a-ips-4k-cher-1ms-hdmi-dp-has-piv-320hz-2201941/",
            }
        ],
        "aspect": "16:9",
        "panel_gen": "Fast IPS 4K 160Hz Dual-Mode (2026)",
    },
    {
        "brand": "Dahua",
        "brand_canonical": "Dahua",
        "subbrand": "OLED",
        "model": "Dahua DHI-LM27-GO34A",
        "reg": "RU / Global",
        "is_ru": True,
        "oem": "QD-OLED QHD 240Hz",
        "year": 2025,
        "ver": "Серия 2025",
        "tier": "A+",
        "use": "QHD OLED Игры / HDR / Универсальный",
        "diag": 26.5,
        "res": "2560x1440 (QHD)",
        "cat": "QHD OLED 27\"",
        "hz": "240 Гц",
        "max_hz": 240,
        "gtg80": "0.03 мс",
        "gtg100": "0.1 мс",
        "od": "Не требуется (OLED)",
        "in_lag": "2.2 мс",
        "vrr": "Adaptive-Sync / FreeSync",
        "osd": "Dahua OSD",
        "ptype": "QD-OLED",
        "pmodel": "26.5\" QHD QD-OLED 240Hz",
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
        "argb": "95%",
        "dci": "99%",
        "srgb_audit": "100% sRGB / 99% DCI-P3",
        "ports": "2x HDMI 2.1, 1x DisplayPort 1.4, 3.5 мм",
        "spk": "Встроенные динамики",
        "has_spk": True,
        "kvm": "Нет",
        "has_kvm": False,
        "ergo": "Высота, наклон, поворот, VESA 75x75",
        "h_mm": 110,
        "comm": "Доступный 26.5″ QHD QD-OLED 240 Гц (0.03 мс) со встроенными динамиками, 2×HDMI 2.1 + DP и прямой карточкой Ситилинка.",
        "risk": "Крепление VESA 75×75; внешний БП и типовой для OLED риск выгорания при статике.",
        "stores": [
            {
                "name": "Ситилинк",
                "url": "https://www.citilink.ru/product/monitor-dahua-26-5-dhi-lm27-go34a-qd-oled-2k-cher-0-03ms-hdmi-dp-m-m-h-2138673/",
            }
        ],
        "aspect": "16:9",
        "panel_gen": "QD-OLED Gen 3 240Hz (2025)",
    },
]

EXACT_UPGRADES_W185 = [
    (
        "tcl 32r84",
        "DNS",
        "https://www.dns-shop.ru/product/4463ce20aaead299/315-monitor-tcl-32r84-belyj/",
    ),
]


def main():
    with open(DB_PATH, "r", encoding="utf-8") as f:
        db = json.load(f)

    valid_brands = {m.get("brand") for m in db["catalog"]}
    existing_by_name = {(m.get("model") or "").strip().lower(): m for m in db["catalog"]}
    template_keys = list(db["catalog"][0].keys())
    max_id = max(m.get("id", 0) for m in db["catalog"])
    added = []
    upgraded = []

    for nm in NEW_MODELS_W185:
        assert nm["year"] >= 2024, f"Obsolete model blocked: {nm['model']}"
        assert nm["brand"] in valid_brands, f"Non-canonical brand: {nm['brand']}"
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

    for exact_key, sname, surl in EXACT_UPGRADES_W185:
        ex = existing_by_name.get(exact_key)
        if ex:
            ex_urls = {s["url"].lower().rstrip("/") for s in (ex.get("stores") or []) if isinstance(s, dict)}
            if surl.lower().rstrip("/") not in ex_urls:
                ex.setdefault("stores", []).append({"name": sname, "url": surl})
                upgraded.append(ex["model"])

    if "meta" in db and isinstance(db["meta"], dict):
        db["meta"]["version"] = "Wave 181-185 (2026-11-30)"

    with open(DB_PATH, "w", encoding="utf-8") as f:
        json.dump(db, f, ensure_ascii=False, indent=2)

    print(f"Added 2025-2026 models ({len(added)}): {added}")
    print(f"Upgraded exact RF cards ({len(upgraded)}): {upgraded}")
    print(f"New total catalog count: {len(db['catalog'])}")


if __name__ == "__main__":
    main()
