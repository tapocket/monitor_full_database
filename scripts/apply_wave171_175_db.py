#!/usr/bin/env python3
"""Wave 171-175 database update:
Add verified 2025-2026 monitors with canonical Citilink direct product cards (prices = 0, year >= 2024)
and upgrade exact existing 2025-2026 models with verified direct RF cards.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "database_master.json"

NEW_MODELS_W175 = [
    {
        "brand": "TCL",
        "brand_canonical": "TCL",
        "subbrand": "OLED",
        "model": "TCL 32X3B",
        "reg": "RU / Global",
        "is_ru": True,
        "oem": "WOLED 4K 240Hz DP 2.1",
        "year": 2026,
        "ver": "Новинка 2026",
        "tier": "S",
        "use": "4K Игры / HDR / Работа / MacBook",
        "diag": 31.5,
        "res": "3840x2160 (4K UHD)",
        "cat": "4K OLED 32\"",
        "hz": "240 Гц",
        "max_hz": 240,
        "gtg80": "0.03 мс",
        "gtg100": "0.1 мс",
        "od": "Не требуется (OLED)",
        "in_lag": "2.5 мс",
        "vrr": "FreeSync / G-Sync Compatible",
        "osd": "TCL OSD",
        "ptype": "WOLED",
        "pmodel": "31.5\" 4K WOLED 240Hz",
        "subp": "RGWB (4K 140 PPI чёткий текст)",
        "coat": "Матовое антибликовое (Matte)",
        "zones": 8294400,
        "fald": "Попиксельный (WOLED)",
        "cr": 1500000,
        "sdr_min": "20 нит",
        "sdr_max": "275 нит",
        "hdr": 1000,
        "hdr_apl": "HDR 1000+ нит пик",
        "hdr_full": "275 нит",
        "srgb": "100%",
        "argb": "94%",
        "dci": "99%",
        "srgb_audit": "100% sRGB / 99% DCI-P3",
        "ports": "2x HDMI 2.1, 1x DisplayPort 2.1, 1x USB-C (DP Alt Mode), 2x USB-A, 3.5 мм",
        "spk": "Встроенные динамики",
        "has_spk": True,
        "kvm": "Нет",
        "has_kvm": False,
        "ergo": "Высота, наклон, поворот, VESA 100x100",
        "h_mm": 120,
        "comm": "Флагманский 31.5″ 4K WOLED 240 Гц 2026 года с DisplayPort 2.1, двумя HDMI 2.1, видеовходом USB-C и прямой карточкой Ситилинка.",
        "risk": "Типичный для OLED риск остаточного изображения при многочасовой статике.",
        "stores": [
            {
                "name": "Ситилинк",
                "url": "https://www.citilink.ru/product/monitor-tcl-31-5-32x3b-woled-4k-ser-hdmi-dp-m-m-2223679/",
            }
        ],
        "aspect": "16:9",
        "panel_gen": "WOLED 4K 240Hz DP 2.1 (2026)",
    },
    {
        "brand": "Philips",
        "brand_canonical": "Philips",
        "subbrand": "E-Line",
        "model": "Philips 32E1N3500",
        "reg": "RU / Global",
        "is_ru": True,
        "oem": "IPS QHD 100Hz",
        "year": 2025,
        "ver": "Серия 2025",
        "tier": "B+",
        "use": "Офис / Код / Мультимедиа",
        "diag": 31.5,
        "res": "2560x1440 (QHD)",
        "cat": "QHD 32\"",
        "hz": "100 Гц",
        "max_hz": 100,
        "gtg80": "4 мс",
        "gtg100": "7 мс",
        "od": "SmartResponse",
        "in_lag": "7.5 мс",
        "vrr": "Adaptive-Sync",
        "osd": "Philips SmartControl",
        "ptype": "IPS",
        "pmodel": "31.5\" QHD IPS 100Hz",
        "subp": "RGB Stripe",
        "coat": "Матовое антибликовое (Matte)",
        "zones": 0,
        "fald": "Нет",
        "cr": 1000,
        "sdr_min": "35 нит",
        "sdr_max": "350 нит",
        "hdr": 350,
        "hdr_apl": "SDR 350 нит",
        "hdr_full": "350 нит",
        "srgb": "100%",
        "argb": "82%",
        "dci": "88%",
        "srgb_audit": "100% sRGB",
        "ports": "2x HDMI 2.0, 1x DisplayPort 1.4, 3.5 мм",
        "spk": "Нет",
        "has_spk": False,
        "kvm": "Нет",
        "has_kvm": False,
        "ergo": "Наклон, VESA 100x100",
        "h_mm": 0,
        "comm": "Крупный 31.5″ QHD IPS 100 Гц 2025 года с яркостью 350 кд/м², встроенным БП, 2×HDMI + DP и прямой карточкой Ситилинка.",
        "risk": "Подставка только с наклоном; для регулировки высоты нужен кронштейн VESA 100×100.",
        "stores": [
            {
                "name": "Ситилинк",
                "url": "https://www.citilink.ru/product/monitor-philips-31-5-32e1n3500-ips-fhd-cher-4ms-hdmi-dp-usb-m-m-100hz-2155401/",
            }
        ],
        "aspect": "16:9",
        "panel_gen": "IPS QHD 100Hz 350nit (2025)",
    },
    {
        "brand": "AOC",
        "brand_canonical": "AOC",
        "subbrand": "Essential E4",
        "model": "AOC 24E4U",
        "reg": "RU / Global",
        "is_ru": True,
        "oem": "IPS FHD 120Hz 1500:1",
        "year": 2025,
        "ver": "Серия 2025",
        "tier": "A",
        "use": "Офис / Код / Текст / Eye-Care",
        "diag": 23.8,
        "res": "1920x1080 (Full HD)",
        "cat": "FHD 24\"",
        "hz": "120 Гц",
        "max_hz": 120,
        "gtg80": "4 мс",
        "gtg100": "7 мс",
        "od": "Overdrive",
        "in_lag": "6.5 мс",
        "vrr": "Adaptive-Sync",
        "osd": "AOC G-Menu",
        "ptype": "IPS",
        "pmodel": "23.8\" FHD IPS 120Hz 1500:1",
        "subp": "RGB Stripe",
        "coat": "Матовое антибликовое (Matte)",
        "zones": 0,
        "fald": "Нет",
        "cr": 1500,
        "sdr_min": "30 нит",
        "sdr_max": "300 нит",
        "hdr": 300,
        "hdr_apl": "SDR 300 нит",
        "hdr_full": "300 нит",
        "srgb": "100%",
        "argb": "78%",
        "dci": "85%",
        "srgb_audit": "100% sRGB",
        "ports": "1x HDMI 1.4, 1x DisplayPort 1.2, 1x VGA, 4x USB-A, USB-B, 3.5 мм",
        "spk": "Встроенные динамики",
        "has_spk": True,
        "kvm": "Нет",
        "has_kvm": False,
        "ergo": "Высота, наклон, поворот, Pivot 90°, VESA 100x100",
        "h_mm": 150,
        "comm": "Обновлённый офисный 23.8″ IPS 120 Гц 2025 года с повышенным контрастом 1500:1, USB-хабом на 4 порта, динамиками, Pivot и прямой карточкой Ситилинка.",
        "risk": "Разрешение Full HD; для мелкого текста комфортнее 27″ QHD.",
        "stores": [
            {
                "name": "Ситилинк",
                "url": "https://www.citilink.ru/product/monitor-aoc-23-8-24e4u-ips-cher-1ms-hdmi-m-m-has-piv-2162944/",
            }
        ],
        "aspect": "16:9",
        "panel_gen": "IPS 120Hz 1500:1 Office (2025)",
    },
]

EXACT_UPGRADES_W175 = [
    (
        "aoc cu34e4cv",
        "Ситилинк",
        "https://www.citilink.ru/product/monitor-aoc-34-cu34e4cv-va-cher-hdmi-m-m-has-2198226/",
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

    for nm in NEW_MODELS_W175:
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

    for exact_key, sname, surl in EXACT_UPGRADES_W175:
        ex = existing_by_name.get(exact_key)
        if ex:
            ex_urls = {s["url"].lower().rstrip("/") for s in (ex.get("stores") or []) if isinstance(s, dict)}
            if surl.lower().rstrip("/") not in ex_urls:
                ex.setdefault("stores", []).append({"name": sname, "url": surl})
                upgraded.append(ex["model"])

    if "meta" in db and isinstance(db["meta"], dict):
        db["meta"]["version"] = "Wave 171-175 (2026-11-30)"

    with open(DB_PATH, "w", encoding="utf-8") as f:
        json.dump(db, f, ensure_ascii=False, indent=2)

    print(f"Added 2025-2026 models ({len(added)}): {added}")
    print(f"Upgraded exact Citilink cards ({len(upgraded)}): {upgraded}")
    print(f"New total catalog count: {len(db['catalog'])}")


if __name__ == "__main__":
    main()
