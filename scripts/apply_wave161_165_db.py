#!/usr/bin/env python3
"""Wave 161-165 database update:
Add verified 2025-2026 models with exact canonical Citilink direct product cards (prices = 0, year >= 2024).
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "database_master.json"

NEW_MODELS_W165 = [
    {
        "brand": "Dell (Alienware)",
        "brand_canonical": "Dell (Alienware)",
        "subbrand": "S-Series",
        "model": "Dell S2725DC",
        "reg": "RU / Global",
        "is_ru": True,
        "oem": "IPS QHD 144Hz 1500:1",
        "year": 2025,
        "ver": "Серия 2025",
        "tier": "A+",
        "use": "Работа / Игры / MacBook / USB-C 65W",
        "diag": 27.0,
        "res": "2560x1440 (QHD)",
        "cat": "QHD 27\"",
        "hz": "144 Гц",
        "max_hz": 144,
        "gtg80": "4 мс",
        "gtg100": "6 мс",
        "od": "Fast",
        "in_lag": "4.5 мс",
        "vrr": "FreeSync / Adaptive-Sync",
        "osd": "Dell Display Manager",
        "ptype": "IPS",
        "pmodel": "27\" QHD IPS 144Hz 1500:1",
        "subp": "RGB Stripe (109 PPI чёткий текст)",
        "coat": "Матовое антибликовое 3H (Matte)",
        "zones": 0,
        "fald": "Нет",
        "cr": 1500,
        "sdr_min": "35 нит",
        "sdr_max": "350 нит",
        "hdr": 350,
        "hdr_apl": "SDR 350 нит",
        "hdr_full": "350 нит",
        "srgb": "99%",
        "argb": "82%",
        "dci": "90%",
        "srgb_audit": "99% sRGB",
        "ports": "1x HDMI 2.1, 1x DisplayPort 1.4, USB-C PD 65W, 2x USB-A",
        "spk": "Встроенные динамики 2x6 Вт (12 Вт)",
        "has_spk": True,
        "kvm": "Нет",
        "has_kvm": False,
        "ergo": "Высота 110 мм, наклон, поворот, Pivot, VESA 100x100",
        "h_mm": 110,
        "comm": "Универсальный 27″ QHD IPS 144 Гц (1500:1) с USB-C PD 65 Вт, мощной акустикой 12 Вт и прямой карточкой Ситилинка.",
        "risk": "Нет Mini-LED FALD — базовый SDR.",
        "stores": [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-dell-27-s2725dc-ips-uhd-cher-hdmi-dp-usb-m-m-has-piv-144hz-350-2159709/"}],
        "aspect": "16:9",
        "panel_gen": "IPS 144Hz 1500:1 (2025)",
    },
    {
        "brand": "Dell (Alienware)",
        "brand_canonical": "Dell (Alienware)",
        "subbrand": "S-Series",
        "model": "Dell S2725QS",
        "reg": "RU / Global",
        "is_ru": True,
        "oem": "IPS 4K 120Hz 1500:1",
        "year": 2025,
        "ver": "Серия 2025",
        "tier": "A+",
        "use": "Работа / Консоли / Дом 4K 120 Гц",
        "diag": 27.0,
        "res": "3840x2160 (4K UHD)",
        "cat": "4K 27\"",
        "hz": "120 Гц",
        "max_hz": 120,
        "gtg80": "4 мс",
        "gtg100": "6 мс",
        "od": "Fast",
        "in_lag": "5.0 мс",
        "vrr": "FreeSync Premium / VRR",
        "osd": "Dell Display Manager",
        "ptype": "IPS",
        "pmodel": "27\" 4K IPS 120Hz 1500:1",
        "subp": "RGB Stripe (163 PPI чёткий текст)",
        "coat": "Матовое антибликовое 3H (Matte)",
        "zones": 0,
        "fald": "Нет",
        "cr": 1500,
        "sdr_min": "35 нит",
        "sdr_max": "350 нит",
        "hdr": 350,
        "hdr_apl": "SDR 350 нит",
        "hdr_full": "350 нит",
        "srgb": "99%",
        "argb": "82%",
        "dci": "90%",
        "srgb_audit": "99% sRGB",
        "ports": "2x HDMI 2.1, 1x DisplayPort 1.4",
        "spk": "Встроенные динамики 2x5 Вт",
        "has_spk": True,
        "kvm": "Нет",
        "has_kvm": False,
        "ergo": "Высота 130 мм, наклон, поворот, Pivot, VESA 100x100",
        "h_mm": 130,
        "comm": "Доступный 27″ 4K IPS 120 Гц (1500:1) с HDMI 2.1, DisplayPort, встроенными динамиками и прямой карточкой Ситилинка.",
        "risk": "Без USB-C хаба (в отличие от S2725QC).",
        "stores": [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-dell-27-s2725qs-ips-4k-cher-bel-4ms-hdmi-dp-m-m-has-piv-120hz-2159717/"}],
        "aspect": "16:9",
        "panel_gen": "IPS 4K 120Hz 1500:1 (2025)",
    },
    {
        "brand": "MSI",
        "brand_canonical": "MSI",
        "subbrand": "MAG",
        "model": "MSI MAG 272URDF E16",
        "reg": "RU / Global",
        "is_ru": True,
        "oem": "Fast IPS Dual-Mode 4K 160Hz / FHD 320Hz",
        "year": 2025,
        "ver": "Серия 2025",
        "tier": "A+",
        "use": "Игры 4K / Киберспорт 320 Гц / Работа",
        "diag": 27.0,
        "res": "3840x2160 (4K UHD)",
        "cat": "4K 27\"",
        "hz": "160/320 Гц",
        "max_hz": 320,
        "gtg80": "0.5 мс",
        "gtg100": "4.5 мс",
        "od": "Fast",
        "in_lag": "3.0 мс",
        "vrr": "Adaptive-Sync",
        "osd": "MSI Gaming Intelligence",
        "ptype": "IPS",
        "pmodel": "27\" 4K 160Hz / FHD 320Hz Dual-Mode Fast IPS",
        "subp": "RGB Stripe (163 PPI чёткий текст)",
        "coat": "Матовое антибликовое (Matte)",
        "zones": 0,
        "fald": "Нет",
        "cr": 1000,
        "sdr_min": "40 нит",
        "sdr_max": "400 нит",
        "hdr": 400,
        "hdr_apl": "DisplayHDR 400 (400 нит)",
        "hdr_full": "400 нит",
        "srgb": "100%",
        "argb": "90%",
        "dci": "95%",
        "srgb_audit": "ΔE < 2",
        "ports": "2x HDMI 2.1, 1x DisplayPort 1.4a, USB-хаб, 3.5 мм",
        "spk": "Нет встроенных колонок",
        "has_spk": False,
        "kvm": "Нет",
        "has_kvm": False,
        "ergo": "Высота, наклон, поворот, Pivot, VESA 100x100",
        "h_mm": 130,
        "comm": "27″ Dual-Mode Fast IPS: 4K 160 Гц для работы и сюжетных игр + FHD 320 Гц для шутеров, с прямой карточкой Ситилинка.",
        "risk": "Нет Mini-LED FALD — базовый HDR400.",
        "stores": [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-msi-27-272urdf-e16-ips-4k-cher-0-5ms-hdmi-dp-usb-has-piv-160hz-2166784/"}],
        "aspect": "16:9",
        "panel_gen": "Fast IPS Dual-Mode 4K/320Hz (2025)",
    },
    {
        "brand": "GIGABYTE",
        "brand_canonical": "GIGABYTE",
        "subbrand": "",
        "model": "GIGABYTE GS25F14",
        "reg": "RU / Global",
        "is_ru": True,
        "oem": "IPS 144Hz 1500:1",
        "year": 2025,
        "ver": "Серия 2025",
        "tier": "B",
        "use": "Игры FHD / Работа / Бюджет",
        "diag": 24.5,
        "res": "1920x1080 (Full HD)",
        "cat": "FHD 24-25\"",
        "hz": "144 Гц",
        "max_hz": 144,
        "gtg80": "1 мс",
        "gtg100": "5 мс",
        "od": "Smart OD",
        "in_lag": "3.5 мс",
        "vrr": "Adaptive-Sync",
        "osd": "GIGABYTE OSD",
        "ptype": "IPS",
        "pmodel": "24.5\" FHD IPS 144Hz 1500:1",
        "subp": "RGB Stripe (чёткий текст)",
        "coat": "Матовое антибликовое (Matte)",
        "zones": 0,
        "fald": "Нет",
        "cr": 1500,
        "sdr_min": "40 нит",
        "sdr_max": "300 нит",
        "hdr": 300,
        "hdr_apl": "SDR 300 нит",
        "hdr_full": "300 нит",
        "srgb": "99%",
        "argb": "78%",
        "dci": "85%",
        "srgb_audit": "99% sRGB",
        "ports": "1x HDMI, 1x DisplayPort",
        "spk": "Нет встроенных колонок",
        "has_spk": False,
        "kvm": "Нет",
        "has_kvm": False,
        "ergo": "Наклон, VESA 100x100",
        "h_mm": 0,
        "comm": "Бюджетный 24.5″ IPS 144 Гц с повышенным контрастом 1500:1, встроенным БП и прямой карточкой Ситилинка.",
        "risk": "Подставка только с наклоном.",
        "stores": [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-gigabyte-23-8-gs25f14-ips-fhd-cher-hdmi-dp-144hz-300cd-in-2190741/"}],
        "aspect": "16:9",
        "panel_gen": "IPS 144Hz 1500:1 (2025)",
    },
    {
        "brand": "AOC",
        "brand_canonical": "AOC",
        "subbrand": "B-Series",
        "model": "AOC 27B36XE",
        "reg": "RU / Global",
        "is_ru": True,
        "oem": "IPS 144Hz",
        "year": 2025,
        "ver": "Серия 2025",
        "tier": "B",
        "use": "Работа / Офис / Плавные 144 Гц",
        "diag": 27.0,
        "res": "1920x1080 (Full HD)",
        "cat": "FHD 27\"",
        "hz": "144 Гц",
        "max_hz": 144,
        "gtg80": "4 мс",
        "gtg100": "7 мс",
        "od": "Medium",
        "in_lag": "5.0 мс",
        "vrr": "Adaptive-Sync",
        "osd": "AOC i-Menu",
        "ptype": "IPS",
        "pmodel": "27\" FHD IPS 144Hz",
        "subp": "RGB Stripe",
        "coat": "Матовое антибликовое (Matte)",
        "zones": 0,
        "fald": "Нет",
        "cr": 1500,
        "sdr_min": "40 нит",
        "sdr_max": "300 нит",
        "hdr": 300,
        "hdr_apl": "SDR 300 нит",
        "hdr_full": "300 нит",
        "srgb": "99%",
        "argb": "78%",
        "dci": "85%",
        "srgb_audit": "Flicker-Free",
        "ports": "1x HDMI, 1x VGA",
        "spk": "Нет встроенных колонок",
        "has_spk": False,
        "kvm": "Нет",
        "has_kvm": False,
        "ergo": "Наклон, VESA 100x100",
        "h_mm": 0,
        "comm": "Доступный 27″ IPS 144 Гц для дома и офиса с яркостью 300 нит и прямой карточкой Ситилинка.",
        "risk": "Нет DisplayPort; низкая плотность 82 PPI для 27″ FHD.",
        "stores": [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-aoc-27-27b36xe-ips-fhd-cher-4ms-hdmi-vga-144hz-300cd-ex-2176316/"}],
        "aspect": "16:9",
        "panel_gen": "IPS 144Hz (2025)",
    },
]

EXACT_UPGRADES_W165 = [
    ("dell ultrasharp u2725qe", "Ситилинк", "https://www.citilink.ru/product/monitor-dell-27-u2725qe-ips-4k-cher-5ms-hdmi-dp-usb-has-piv-120hz-450c-2159728/"),
]


def main():
    with open(DB_PATH, "r", encoding="utf-8") as f:
        db = json.load(f)

    existing_by_name = {(m.get("model") or "").strip().lower(): m for m in db["catalog"]}
    template_keys = list(db["catalog"][0].keys())
    max_id = max(m.get("id", 0) for m in db["catalog"])
    added = []
    upgraded = []

    for nm in NEW_MODELS_W165:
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

    for exact_key, sname, surl in EXACT_UPGRADES_W165:
        ex = existing_by_name.get(exact_key)
        if ex:
            ex_urls = {s["url"].lower().rstrip("/") for s in (ex.get("stores") or []) if isinstance(s, dict)}
            if surl.lower().rstrip("/") not in ex_urls:
                ex.setdefault("stores", []).append({"name": sname, "url": surl})
                upgraded.append(ex["model"])

    if "meta" in db and isinstance(db["meta"], dict):
        db["meta"]["version"] = "Wave 161-165 (2026-11-30)"

    with open(DB_PATH, "w", encoding="utf-8") as f:
        json.dump(db, f, ensure_ascii=False, indent=2)

    print(f"Added 2025-2026 models ({len(added)}): {added}")
    print(f"Upgraded exact Citilink cards ({len(upgraded)}): {upgraded}")
    print(f"New total catalog count: {len(db['catalog'])}")


if __name__ == "__main__":
    main()
