#!/usr/bin/env python3
"""Wave 156-160 database update:
Add verified 2025-2026 USB-C work & 4K OLED models with canonical direct Citilink URLs (prices = 0, year >= 2024).
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "database_master.json"

NEW_MODELS_W160 = [
    {
        "brand": "Philips",
        "brand_canonical": "Philips",
        "subbrand": "B-Line",
        "model": "Philips 24B2U4301",
        "reg": "RU / Global",
        "is_ru": True,
        "oem": "IPS 120Hz 1500:1",
        "year": 2025,
        "ver": "Серия 2025",
        "tier": "A",
        "use": "Работа / Офис / USB-C Док",
        "diag": 23.8,
        "res": "1920x1080 (Full HD)",
        "cat": "FHD 24-25\"",
        "hz": "120 Гц",
        "max_hz": 120,
        "gtg80": "4 мс",
        "gtg100": "7 мс",
        "od": "Standard",
        "in_lag": "6.0 мс",
        "vrr": "Adaptive-Sync",
        "osd": "Philips SmartControl",
        "ptype": "IPS",
        "pmodel": "23.8\" FHD IPS 120Hz 1500:1",
        "subp": "RGB Stripe (чёткий текст)",
        "coat": "Матовое антибликовое (Matte)",
        "zones": 0,
        "fald": "Нет",
        "cr": 1500,
        "sdr_min": "35 нит",
        "sdr_max": "300 нит",
        "hdr": 300,
        "hdr_apl": "SDR 300 нит",
        "hdr_full": "300 нит",
        "srgb": "100%",
        "argb": "80%",
        "dci": "85%",
        "srgb_audit": "99% sRGB",
        "ports": "1x HDMI, 1x DisplayPort, USB-C PD, 3x USB-A, 3.5 мм",
        "spk": "Встроенные динамики",
        "has_spk": True,
        "kvm": "Нет",
        "has_kvm": False,
        "ergo": "Высота, наклон, поворот, Pivot, VESA 100x100",
        "h_mm": 150,
        "comm": "Корпоративный 23.8″ IPS 120 Гц с контрастом 1500:1, USB-хабом, динамиками и прямой карточкой Ситилинка.",
        "risk": "Разрешение Full HD — базовое для мелкого текста.",
        "stores": [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-philips-23-8-24b2u4301-ips-fhd-cher-4ms-hdmi-dp-usb-m-m-has-pi-2127091/"}],
        "aspect": "16:9",
        "panel_gen": "IPS 120Hz 1500:1 (2025)",
    },
    {
        "brand": "Philips",
        "brand_canonical": "Philips",
        "subbrand": "B-Line",
        "model": "Philips 27B2U3601",
        "reg": "RU / Global",
        "is_ru": True,
        "oem": "IPS QHD 120Hz 1500:1",
        "year": 2025,
        "ver": "Серия 2025",
        "tier": "A+",
        "use": "Работа / Офис / MacBook / USB-C Док",
        "diag": 27.0,
        "res": "2560x1440 (QHD)",
        "cat": "QHD 27\"",
        "hz": "120 Гц",
        "max_hz": 120,
        "gtg80": "4 мс",
        "gtg100": "6 мс",
        "od": "Standard",
        "in_lag": "6.0 мс",
        "vrr": "Adaptive-Sync",
        "osd": "Philips SmartControl",
        "ptype": "IPS",
        "pmodel": "27\" QHD IPS 120Hz 1500:1",
        "subp": "RGB Stripe (чёткий текст)",
        "coat": "Матовое антибликовое (Matte)",
        "zones": 0,
        "fald": "Нет",
        "cr": 1500,
        "sdr_min": "35 нит",
        "sdr_max": "350 нит",
        "hdr": 350,
        "hdr_apl": "SDR 350 нит",
        "hdr_full": "350 нит",
        "srgb": "100%",
        "argb": "82%",
        "dci": "90%",
        "srgb_audit": "99% sRGB",
        "ports": "1x HDMI, 1x DisplayPort, USB-C PD 90W, 4x USB-A, 3.5 мм",
        "spk": "Встроенные динамики",
        "has_spk": True,
        "kvm": "Есть (KVM)",
        "has_kvm": True,
        "ergo": "Высота, наклон, поворот, Pivot, VESA 100x100",
        "h_mm": 150,
        "comm": "Рабочий 27″ QHD IPS 120 Гц (1500:1) с зарядкой USB-C PD, 4 портами USB-A, динамиками и прямой карточкой Ситилинка.",
        "risk": "Нет Mini-LED FALD — предназначен для работы и SDR.",
        "stores": [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-philips-27-27b2u3601-ips-quad-hd-2k-1440p-cher-4ms-hdmi-dp-usb-2135715/"}],
        "aspect": "16:9",
        "panel_gen": "IPS 120Hz 1500:1 (2025)",
    },
    {
        "brand": "Dell (Alienware)",
        "brand_canonical": "Dell (Alienware)",
        "subbrand": "P-Series",
        "model": "Dell P2725DE",
        "reg": "RU / Global",
        "is_ru": True,
        "oem": "IPS QHD 100Hz 1500:1",
        "year": 2025,
        "ver": "Серия 2025",
        "tier": "A+",
        "use": "Работа / Офис / MacBook / Док-станция",
        "diag": 27.0,
        "res": "2560x1440 (QHD)",
        "cat": "QHD 27\"",
        "hz": "100 Гц",
        "max_hz": 100,
        "gtg80": "5 мс",
        "gtg100": "8 мс",
        "od": "Fast",
        "in_lag": "7.0 мс",
        "vrr": "Нет",
        "osd": "Dell Display Manager",
        "ptype": "IPS",
        "pmodel": "27\" QHD IPS 100Hz 1500:1",
        "subp": "RGB Stripe (чёткий текст)",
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
        "argb": "80%",
        "dci": "85%",
        "srgb_audit": "99% sRGB / ComfortView Plus",
        "ports": "1x HDMI, 2x DisplayPort (In/Out Daisy Chain), USB-C PD 90W, RJ-45 LAN, 3x USB-A",
        "spk": "Нет встроенных колонок",
        "has_spk": False,
        "kvm": "Нет",
        "has_kvm": False,
        "ergo": "Высота 150 мм, наклон, поворот, Pivot, VESA 100x100",
        "h_mm": 150,
        "comm": "Обновлённый 27″ QHD 100 Гц IPS (1500:1) с USB-C PD 90W, LAN RJ-45, Daisy Chain и прямой карточкой Ситилинка.",
        "risk": "Не игровой (100 Гц без VRR); без встроенных динамиков.",
        "stores": [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-dell-27-p2725de-ips-2k-cher-5ms-hdmi-dp-usb-has-piv-100hz-350c-2095091/"}],
        "aspect": "16:9",
        "panel_gen": "IPS 100Hz 1500:1 (2025)",
    },
]

EXACT_UPGRADES_W160 = [
    ("gigabyte mo27u2", "Ситилинк", "https://www.citilink.ru/product/monitor-gigabyte-27-mo27u2-qd-oled-4k-cher-0-03ms-hdmi-dp-usb-m-m-has-2166782/"),
    ("asus rog strix oled xg32ucds", "Ситилинк", "https://www.citilink.ru/product/monitor-asus-31-5-xg32ucds-qd-oled-4k-cher-0-03ms-hdmi-dp-usb-has-165h-2146842/"),
]


def main():
    with open(DB_PATH, "r", encoding="utf-8") as f:
        db = json.load(f)

    existing_by_name = {(m.get("model") or "").strip().lower(): m for m in db["catalog"]}
    template_keys = list(db["catalog"][0].keys())
    max_id = max(m.get("id", 0) for m in db["catalog"])
    added = []
    upgraded = []

    for nm in NEW_MODELS_W160:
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

    for exact_key, sname, surl in EXACT_UPGRADES_W160:
        ex = existing_by_name.get(exact_key)
        if ex:
            ex_urls = {s["url"].lower().rstrip("/") for s in (ex.get("stores") or []) if isinstance(s, dict)}
            if surl.lower().rstrip("/") not in ex_urls:
                ex.setdefault("stores", []).append({"name": sname, "url": surl})
                upgraded.append(ex["model"])

    if "meta" in db and isinstance(db["meta"], dict):
        db["meta"]["version"] = "Wave 156-160 (2026-11-30)"

    with open(DB_PATH, "w", encoding="utf-8") as f:
        json.dump(db, f, ensure_ascii=False, indent=2)

    print(f"Added 2025-2026 models ({len(added)}): {added}")
    print(f"Upgraded exact Citilink cards ({len(upgraded)}): {upgraded}")
    print(f"New total catalog count: {len(db['catalog'])}")


if __name__ == "__main__":
    main()
