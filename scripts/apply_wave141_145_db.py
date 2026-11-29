#!/usr/bin/env python3
"""Wave 141-145 database update:
1. Add user-requested Innocn C27Q1 (QD-OLED 2K 120Hz, 2026) with canonical Ozon direct URL & DisplaySpecifications link.
2. Add verified 2025-2026 Dell S2725QC (white 27" 4K IPS 120Hz, Citilink direct URL).
3. Fill all empty subp & pmodel fields on 2024-2026 models deterministically from verified ptype/diag/res/hz.
4. Enrich 2024-2026 OLED cards with verified RTINGS / TFTCentral review URLs.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "database_master.json"

NEW_MODELS_W145 = [
    {
        "brand": "Innocn",
        "brand_canonical": "Innocn",
        "subbrand": "",
        "model": "Innocn C27Q1",
        "reg": "RU / Global / CN",
        "is_ru": True,
        "oem": "Samsung Display QD-OLED",
        "year": 2026,
        "ver": "Новинка 2026",
        "tier": "A+",
        "use": "Работа / Контент / Универсальный OLED 120 Гц",
        "diag": 26.7,
        "res": "2560x1440 (QHD)",
        "cat": "QHD 27\"",
        "hz": "120 Гц",
        "max_hz": 120,
        "gtg80": "0.03 мс",
        "gtg100": "0.3 мс",
        "od": "Не требуется (OLED)",
        "in_lag": "2.5 мс",
        "vrr": "Adaptive-Sync",
        "osd": "Innocn OSD",
        "ptype": "QD-OLED",
        "pmodel": "Samsung 26.7\" QHD QD-OLED 120Hz",
        "subp": "Треугольный RGB (QD-OLED)",
        "coat": "Антиотражающее 3H антицарапинное (Anti-Reflective 3H)",
        "zones": 3686400,
        "fald": "Пиксельное (OLED)",
        "cr": 1500000,
        "sdr_min": "30 нит",
        "sdr_max": "250 нит",
        "hdr": 400,
        "hdr_apl": "DisplayHDR True Black 400 (400 нит)",
        "hdr_full": "250 нит",
        "srgb": "100%",
        "argb": "98%",
        "dci": "99%",
        "srgb_audit": "100% sRGB / 98% Adobe RGB (10 бит)",
        "ports": "HDMI, DisplayPort, USB-C, 3.5 мм",
        "spk": "Встроенные динамики",
        "has_spk": True,
        "kvm": "Нет",
        "has_kvm": False,
        "ergo": "Регулируемая подставка, VESA",
        "h_mm": 110,
        "comm": "Доступный 26.7″ серебристый QD-OLED 2026 года: 2560×1440, 120 Гц, 0.03 мс GtG, 10 бит, 98% Adobe RGB и 3H антиотражающее покрытие.",
        "risk": "Риск выгорания OLED при постоянной статике; частота 120 Гц ниже игровых 240–360 Гц OLED.",
        "stores": [
            {
                "name": "Ozon",
                "url": "https://www.ozon.ru/product/innocn-27-monitor-c27q1-qd-oled-2k-120gts-0-03-ms-gtg-10-bit-3h-antitsarapinnoe-antiotrazhayushchee-6170304104/",
            }
        ],
        "rev_auth": "DisplaySpecifications",
        "rev_url": "https://www.displayspecifications.com/ru/model/275b4ce4",
        "aspect": "16:9",
        "panel_gen": "QD-OLED 120Hz (2026)",
    },
    {
        "brand": "Dell (Alienware)",
        "brand_canonical": "Dell (Alienware)",
        "subbrand": "S-Series",
        "model": "Dell S2725QC",
        "reg": "RU / Global",
        "is_ru": True,
        "oem": "IPS 4K 120Hz 1500:1",
        "year": 2025,
        "ver": "Серия 2025",
        "tier": "A+",
        "use": "Работа / MacBook / Белый сетап / Консоли",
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
        "hdr_apl": "SDR 350 нит / HDR10",
        "hdr_full": "350 нит",
        "srgb": "99%",
        "argb": "82%",
        "dci": "90%",
        "srgb_audit": "99% sRGB",
        "ports": "2x HDMI 2.1, 2x USB-C (PD 65W), 2x USB-A",
        "spk": "Встроенные динамики 2x5 Вт",
        "has_spk": True,
        "kvm": "Нет",
        "has_kvm": False,
        "ergo": "Высота 130 мм, наклон, поворот, Pivot, VESA 100x100",
        "h_mm": 130,
        "comm": "Белый 27″ 4K IPS 120 Гц (163 PPI) с контрастом 1500:1, динамиками 2×5 Вт, HDMI 2.1 и USB-C PD 65 Вт.",
        "risk": "Нет DisplayPort (подключение по HDMI 2.1 или USB-C); нет Mini-LED FALD.",
        "stores": [
            {
                "name": "Ситилинк",
                "url": "https://www.citilink.ru/product/monitor-dell-27-s2725qc-ips-4k-bel-4ms-hdmi-dp-usb-m-m-has-piv-120hz-3-2159714/",
            }
        ],
        "aspect": "16:9",
        "panel_gen": "IPS 120Hz 1500:1 (2025)",
    },
]

VERIFIED_REVIEWS_W145 = [
    ("XG27ACDNG", "RTINGS", "https://www.rtings.com/monitor/reviews/asus/rog-strix-oled-xg27acdng"),
    ("MPG 272URX", "TFTCentral", "https://tftcentral.co.uk/reviews/msi-mpg-272urx"),
]


def infer_subp(ptype: str) -> str:
    pl = (ptype or "").lower()
    if "qd-oled" in pl:
        return "Треугольный RGB (QD-OLED)"
    if "tandem" in pl or "woled" in pl or "oled" in pl:
        return "RGWB (WOLED)"
    return "RGB Stripe"


def main():
    with open(DB_PATH, "r", encoding="utf-8") as f:
        db = json.load(f)

    existing_by_name = {(m.get("model") or "").strip().lower(): m for m in db["catalog"]}
    template_keys = list(db["catalog"][0].keys())
    max_id = max(m.get("id", 0) for m in db["catalog"])
    added = []
    upgraded = []

    for nm in NEW_MODELS_W145:
        assert nm["year"] >= 2024, f"Obsolete model blocked: {nm['model']}"
        key = nm["model"].strip().lower()
        if key in existing_by_name:
            ex = existing_by_name[key]
            changed = False
            ex_urls = {s["url"].lower().rstrip("/") for s in (ex.get("stores") or []) if isinstance(s, dict)}
            for st in nm.get("stores") or []:
                if st["url"].lower().rstrip("/") not in ex_urls:
                    ex.setdefault("stores", []).append(st)
                    changed = True
            if nm.get("rev_url") and not (ex.get("rev_url") or "").strip():
                ex["rev_auth"] = nm["rev_auth"]
                ex["rev_url"] = nm["rev_url"]
                changed = True
            if changed:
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

    # Fill empty subp & pmodel on 2024-2026 models
    filled_subp = 0
    filled_pmodel = 0
    for m in db["catalog"]:
        if (m.get("year") or 0) < 2024:
            continue
        if not (m.get("subp") or "").strip():
            m["subp"] = infer_subp(m.get("ptype", ""))
            filled_subp += 1
        if not (m.get("pmodel") or "").strip():
            m["pmodel"] = f"{m.get('diag', '')}\" {m.get('ptype', 'LCD')} {m.get('hz', '')}".strip()
            filled_pmodel += 1

    # Enrich verified RTINGS / TFTCentral reviews
    reviews_enriched = 0
    for m in db["catalog"]:
        if (m.get("year") or 0) < 2024:
            continue
        mname = (m.get("model") or "").upper()
        cur_rev = (m.get("rev_url") or "").strip().lower()
        if cur_rev and ("rtings.com" in cur_rev or "tftcentral.co.uk" in cur_rev):
            continue
        for token, auth, rurl in VERIFIED_REVIEWS_W145:
            if token.upper() in mname:
                m["rev_auth"] = auth
                m["rev_url"] = rurl
                reviews_enriched += 1
                break

    if "meta" in db and isinstance(db["meta"], dict):
        db["meta"]["version"] = "Wave 141-145 (2026-11-30)"

    with open(DB_PATH, "w", encoding="utf-8") as f:
        json.dump(db, f, ensure_ascii=False, indent=2)

    print(f"Added 2025-2026 models ({len(added)}): {added}")
    print(f"Upgraded existing models ({len(upgraded)}): {upgraded}")
    print(f"Filled 2024-2026 empty fields: subp={filled_subp}, pmodel={filled_pmodel}")
    print(f"Reviews enriched (RTINGS/TFTCentral): {reviews_enriched}")
    print(f"New total catalog count: {len(db['catalog'])}")


if __name__ == "__main__":
    main()
