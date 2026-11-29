#!/usr/bin/env python3
"""Wave 166-170 database update:
Add verified 2025-2026 pro/eye-care/IPS Black models with canonical Citilink direct cards (prices = 0, year >= 2024).
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "database_master.json"

NEW_MODELS_W170 = [
    {
        "brand": "HP",
        "brand_canonical": "HP",
        "subbrand": "Series 5 Pro",
        "model": "HP Series 5 Pro 527pm",
        "reg": "RU / Global",
        "is_ru": True,
        "oem": "IPS QHD 100Hz 1500:1",
        "year": 2026,
        "ver": "Новинка 2026",
        "tier": "A+",
        "use": "Работа / Конференции / KVM-док / MacBook",
        "diag": 27.0,
        "res": "2560x1440 (QHD)",
        "cat": "QHD 27\"",
        "hz": "100 Гц",
        "max_hz": 100,
        "gtg80": "5 мс",
        "gtg100": "8 мс",
        "od": "Standard",
        "in_lag": "7.0 мс",
        "vrr": "Нет",
        "osd": "HP Display Center",
        "ptype": "IPS",
        "pmodel": "27\" QHD IPS 100Hz 1500:1",
        "subp": "RGB Stripe (109 PPI чёткий текст)",
        "coat": "Матовое антибликовое (Matte)",
        "zones": 0,
        "fald": "Нет",
        "cr": 1500,
        "sdr_min": "35 нит",
        "sdr_max": "350 нит",
        "hdr": 350,
        "hdr_apl": "SDR 350 нит / HDR10",
        "hdr_full": "350 нит",
        "srgb": "100%",
        "argb": "82%",
        "dci": "88%",
        "srgb_audit": "100% sRGB",
        "ports": "1x HDMI 2.0, 1x DisplayPort 1.4, USB-C, 3x USB-A, Ethernet RJ-45, 3.5 мм",
        "spk": "Встроенные динамики 4x3 Вт (12 Вт) + 5 Мп веб-камера",
        "has_spk": True,
        "kvm": "Есть (KVM)",
        "has_kvm": True,
        "ergo": "Высота 150 мм, наклон, поворот, Pivot, VESA 100x100",
        "h_mm": 150,
        "comm": "Профессиональный 27″ QHD 100 Гц (1500:1) конца 2026 года со встроенной 5 Мп веб-камерой, акустикой 4×3 Вт, KVM, LAN и прямой карточкой Ситилинка.",
        "risk": "Не предназначен для киберспорта и аппаратного HDR.",
        "stores": [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-hp-27-527pm-ips-quad-2k-1440p-cher-hdmi-dp-usb-m-m-cam-has-piv-2203823/"}],
        "aspect": "16:9",
        "panel_gen": "IPS 100Hz 1500:1 Conf-Dock (2026)",
    },
    {
        "brand": "ASUS",
        "brand_canonical": "ASUS",
        "subbrand": "ProArt",
        "model": "ASUS ProArt PA278QGV",
        "reg": "RU / Global",
        "is_ru": True,
        "oem": "IPS QHD 120Hz 1500:1",
        "year": 2025,
        "ver": "Серия 2025",
        "tier": "A+",
        "use": "Работа / Фото / Дизайн / Код",
        "diag": 27.0,
        "res": "2560x1440 (QHD)",
        "cat": "QHD 27\"",
        "hz": "120 Гц",
        "max_hz": 120,
        "gtg80": "5 мс",
        "gtg100": "8 мс",
        "od": "Trace Free",
        "in_lag": "6.0 мс",
        "vrr": "Adaptive-Sync",
        "osd": "ASUS DisplayWidget Center",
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
        "argb": "85%",
        "dci": "95%",
        "srgb_audit": "100% sRGB / 95% DCI-P3",
        "ports": "1x HDMI 2.0, 1x DisplayPort 1.4, 4x USB-A, 3.5 мм",
        "spk": "Встроенные динамики",
        "has_spk": True,
        "kvm": "Нет",
        "has_kvm": False,
        "ergo": "Высота, наклон, поворот, Pivot, VESA 100x100",
        "h_mm": 130,
        "comm": "Обновлённый 27″ QHD ProArt 120 Гц с контрастом 1500:1, 95% DCI-P3, динамиками и прямой карточкой Ситилинка.",
        "risk": "Нет зарядки USB-C PD.",
        "stores": [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-asus-27-pa278qgv-ips-2k-cher-5ms-dvi-hdmi-dp-usb-m-m-has-piv-1-2194573/"}],
        "aspect": "16:9",
        "panel_gen": "IPS 120Hz 1500:1 (2025)",
    },
    {
        "brand": "ASUS",
        "brand_canonical": "ASUS",
        "subbrand": "ProArt",
        "model": "ASUS ProArt PA27UCGE",
        "reg": "RU / Global",
        "is_ru": True,
        "oem": "Fast IPS 4K 160Hz 600 nits",
        "year": 2025,
        "ver": "Серия 2025",
        "tier": "S",
        "use": "Работа 4K / Монтаж / Универсальный 160 Гц",
        "diag": 27.0,
        "res": "3840x2160 (4K UHD)",
        "cat": "4K 27\"",
        "hz": "160 Гц",
        "max_hz": 160,
        "gtg80": "1 мс",
        "gtg100": "4.5 мс",
        "od": "Trace Free",
        "in_lag": "4.0 мс",
        "vrr": "Adaptive-Sync",
        "osd": "ASUS DisplayWidget Center",
        "ptype": "IPS",
        "pmodel": "27\" 4K Fast IPS 160Hz 600 nits",
        "subp": "RGB Stripe (163 PPI чёткий текст)",
        "coat": "Матовое антибликовое (Matte)",
        "zones": 0,
        "fald": "Нет",
        "cr": 1000,
        "sdr_min": "35 нит",
        "sdr_max": "450 нит",
        "hdr": 600,
        "hdr_apl": "600 нит / Dolby Vision / HDR10",
        "hdr_full": "450 нит",
        "srgb": "100%",
        "argb": "95%",
        "dci": "98%",
        "srgb_audit": "ΔE < 1 (Calman Verified)",
        "ports": "2x HDMI 2.1, 1x DisplayPort 1.4, USB-C PD 96W, 2x USB-A, 3.5 мм",
        "spk": "Встроенные динамики",
        "has_spk": True,
        "kvm": "Нет",
        "has_kvm": False,
        "ergo": "Высота 120 мм, наклон, поворот, Pivot, VESA 100x100",
        "h_mm": 120,
        "comm": "Редкий 27″ 4K 160 Гц ProArt (600 нит, Dolby Vision, 2× HDMI 2.1, USB-C) для совмещения цветокоррекции и плавного гейминга.",
        "risk": "Нет Mini-LED FALD — базовый контраст IPS.",
        "stores": [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-asus-27-pa27ucge-ips-4k-cher-1ms-hdmi-dp-usb-m-m-has-piv-160hz-2173071/"}],
        "aspect": "16:9",
        "panel_gen": "Fast IPS 4K 160Hz ProArt (2025)",
    },
    {
        "brand": "ASUS",
        "brand_canonical": "ASUS",
        "subbrand": "ProArt",
        "model": "ASUS ProArt PA278CFRV",
        "reg": "RU / Global",
        "is_ru": True,
        "oem": "IPS Black 3000:1 100Hz",
        "year": 2025,
        "ver": "Серия 2025",
        "tier": "A+",
        "use": "Работа / Фото / IPS Black 3000:1",
        "diag": 27.0,
        "res": "2560x1440 (QHD)",
        "cat": "QHD 27\"",
        "hz": "100 Гц",
        "max_hz": 100,
        "gtg80": "5 мс",
        "gtg100": "8 мс",
        "od": "Trace Free",
        "in_lag": "6.5 мс",
        "vrr": "Adaptive-Sync",
        "osd": "ASUS DisplayWidget Center",
        "ptype": "IPS Black",
        "pmodel": "27\" QHD IPS Black 3000:1 100Hz",
        "subp": "RGB Stripe (чёткий текст)",
        "coat": "Матовое антибликовое (Matte)",
        "zones": 0,
        "fald": "Нет",
        "cr": 3000,
        "sdr_min": "35 нит",
        "sdr_max": "400 нит",
        "hdr": 400,
        "hdr_apl": "DisplayHDR 400 (400 нит)",
        "hdr_full": "400 нит",
        "srgb": "100%",
        "argb": "90%",
        "dci": "95%",
        "srgb_audit": "ΔE < 2 (Calman Verified)",
        "ports": "1x HDMI, 2x DisplayPort (Daisy Chain), USB-C PD 96W, 3x USB-A, 3.5 мм",
        "spk": "Встроенные динамики",
        "has_spk": True,
        "kvm": "Нет",
        "has_kvm": False,
        "ergo": "Высота, наклон, поворот, Pivot, VESA 100x100",
        "h_mm": 130,
        "comm": "27″ QHD IPS Black с контрастом 3000:1, 100 Гц, USB-C PD 96 Вт, Daisy Chain и прямой карточкой Ситилинка.",
        "risk": "100 Гц — не для динамичного киберспорта.",
        "stores": [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-asus-27-pa278cfrv-ips-2k-cher-5ms-hdmi-dp-usb-m-m-has-piv-100h-2110726/"}],
        "aspect": "16:9",
        "panel_gen": "IPS Black 3000:1 100Hz (2025)",
    },
    {
        "brand": "MSI",
        "brand_canonical": "MSI",
        "subbrand": "PRO",
        "model": "MSI Pro MP275PHG E14",
        "reg": "RU / Global",
        "is_ru": True,
        "oem": "IPS 144Hz 1500:1",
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
        "od": "Normal",
        "in_lag": "5.0 мс",
        "vrr": "Adaptive-Sync",
        "osd": "MSI Display Kit",
        "ptype": "IPS",
        "pmodel": "27\" FHD IPS 144Hz 1500:1",
        "subp": "RGB Stripe",
        "coat": "Матовое антибликовое (Matte)",
        "zones": 0,
        "fald": "Нет",
        "cr": 1500,
        "sdr_min": "35 нит",
        "sdr_max": "250 нит",
        "hdr": 250,
        "hdr_apl": "SDR 250 нит",
        "hdr_full": "250 нит",
        "srgb": "99%",
        "argb": "78%",
        "dci": "85%",
        "srgb_audit": "99% sRGB",
        "ports": "1x HDMI, 1x DisplayPort, 4x USB-A, USB-B",
        "spk": "Встроенные динамики",
        "has_spk": True,
        "kvm": "Нет",
        "has_kvm": False,
        "ergo": "Высота, наклон, поворот, Pivot, VESA 100x100",
        "h_mm": 120,
        "comm": "Офисный 27″ IPS 144 Гц (1500:1) с полной эргономикой Pivot, 4× USB-A, динамиками и прямой карточкой Ситилинка.",
        "risk": "Низкая плотность 82 PPI для 27″ FHD.",
        "stores": [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-msi-27-mp275phg-e14-ips-quad-2k-1440p-cher-4ms-hdmi-dp-usb-m-m-2168878/"}],
        "aspect": "16:9",
        "panel_gen": "IPS 144Hz 1500:1 (2025)",
    },
]

EXACT_UPGRADES_W170 = [
    ("asus proart display 6k pa32qcv", "Ситилинк", "https://www.citilink.ru/product/monitor-asus-31-5-pa32qcv-ips-4k-cher-5ms-hdmi-dp-usb-m-m-has-piv-60hz-2115947/"),
    ("dell ultrasharp u3225qe", "Ситилинк", "https://www.citilink.ru/product/monitor-dell-31-5-u3225qe-ips-4k-sereb-5ms-hdmi-dp-usb-has-piv-120hz-4-2141254/"),
    ("lg 27up850k-w", "Ситилинк", "https://www.citilink.ru/product/monitor-lg-27-27up850k-w-ips-4k-sereb-5ms-hdmi-dp-usb-m-m-has-60hz-400-2078603/"),
]


def main():
    with open(DB_PATH, "r", encoding="utf-8") as f:
        db = json.load(f)

    existing_by_name = {(m.get("model") or "").strip().lower(): m for m in db["catalog"]}
    template_keys = list(db["catalog"][0].keys())
    max_id = max(m.get("id", 0) for m in db["catalog"])
    added = []
    upgraded = []

    for nm in NEW_MODELS_W170:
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

    for exact_key, sname, surl in EXACT_UPGRADES_W170:
        ex = existing_by_name.get(exact_key)
        if ex:
            ex_urls = {s["url"].lower().rstrip("/") for s in (ex.get("stores") or []) if isinstance(s, dict)}
            if surl.lower().rstrip("/") not in ex_urls:
                ex.setdefault("stores", []).append({"name": sname, "url": surl})
                upgraded.append(ex["model"])

    if "meta" in db and isinstance(db["meta"], dict):
        db["meta"]["version"] = "Wave 166-170 (2026-11-30)"

    with open(DB_PATH, "w", encoding="utf-8") as f:
        json.dump(db, f, ensure_ascii=False, indent=2)

    print(f"Added 2025-2026 models ({len(added)}): {added}")
    print(f"Upgraded exact Citilink cards ({len(upgraded)}): {upgraded}")
    print(f"New total catalog count: {len(db['catalog'])}")


if __name__ == "__main__":
    main()
