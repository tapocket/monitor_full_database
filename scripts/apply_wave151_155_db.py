#!/usr/bin/env python3
"""Wave 151-155 database update:
1. Add verified 2025 portable ASUS ZenScreen MB166CR (direct Citilink URL, price = 0).
2. Attach exact canonical Citilink direct URLs to MSI MPG 341CQR QD-OLED X36, MSI Pro Max 271QPX14G, ASUS ROG Strix OLED XG27ACDNG.
3. Normalize ports formatting (HDMI 2.1, DisplayPort 2.1, whitespace) across 2024-2026 models.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "database_master.json"

NEW_MODELS_W155 = [
    {
        "brand": "ASUS",
        "brand_canonical": "ASUS",
        "subbrand": "ZenScreen",
        "model": "ASUS ZenScreen MB166CR",
        "reg": "RU / Global",
        "is_ru": True,
        "oem": "Portable 15.6\" FHD IPS",
        "year": 2025,
        "ver": "Серия 2025",
        "tier": "A",
        "use": "Портативный / Ноутбук / Командировки",
        "diag": 15.6,
        "res": "1920x1080 (Full HD)",
        "cat": "Портативные 13–18\"",
        "hz": "60 Гц",
        "max_hz": 60,
        "gtg80": "5 мс",
        "gtg100": "8 мс",
        "od": "Standard",
        "in_lag": "8.0 мс",
        "vrr": "Нет",
        "osd": "ASUS DisplayWidget",
        "ptype": "IPS",
        "pmodel": "15.6\" FHD Portable IPS 60Hz",
        "subp": "RGB Stripe (141 PPI чёткий текст)",
        "coat": "Матовое антибликовое (Matte)",
        "zones": 0,
        "fald": "Нет",
        "cr": 800,
        "sdr_min": "35 нит",
        "sdr_max": "250 нит",
        "hdr": 250,
        "hdr_apl": "SDR 250 нит",
        "hdr_full": "250 нит",
        "srgb": "99%",
        "argb": "72%",
        "dci": "75%",
        "srgb_audit": "Flicker-Free / Low Blue Light",
        "ports": "1x USB-C (DP Alt Mode + питание)",
        "spk": "Нет встроенных колонок",
        "has_spk": False,
        "kvm": "Нет",
        "has_kvm": False,
        "ergo": "Складная 360° подставка-подпорка (без VESA)",
        "h_mm": 0,
        "comm": "Компактный 15.6″ портативный IPS-монитор с подключением одним кабелем USB-C, 360° подставкой и прямой карточкой Ситилинка.",
        "risk": "Нет HDMI и крепления VESA; яркость 250 нит для помещений.",
        "stores": [
            {
                "name": "Ситилинк",
                "url": "https://www.citilink.ru/product/monitor-asus-15-6-mb166cr-ips-fhd-cher-5ms-usb-250cd-2125827/",
            }
        ],
        "aspect": "16:9",
        "panel_gen": "Portable IPS 60Hz (2025)",
    },
]

DIRECT_UPGRADES_W155 = [
    ("341CQR", "Ситилинк", "https://www.citilink.ru/product/monitor-msi-34-341cqr-qd-oled-x36-qd-oled-uw-cher-hdmi-dp-usb-has-360h-2185524/"),
    ("271QPX14G", "Ситилинк", "https://www.citilink.ru/product/monitor-msi-26-5-271qpx14g-qd-oled-quad-hd-2k-1440p-bel-hdmi-dp-usb-ha-2185495/"),
    ("XG27ACDNG", "Ситилинк", "https://www.citilink.ru/product/monitor-asus-26-5-xg27acdng-qd-oled-2k-cher-0-03ms-hdmi-dp-usb-has-piv-2146924/"),
]


def main():
    with open(DB_PATH, "r", encoding="utf-8") as f:
        db = json.load(f)

    existing_by_name = {(m.get("model") or "").strip().lower(): m for m in db["catalog"]}
    template_keys = list(db["catalog"][0].keys())
    max_id = max(m.get("id", 0) for m in db["catalog"])
    added = []

    for nm in NEW_MODELS_W155:
        assert nm["year"] >= 2024, f"Obsolete model blocked: {nm['model']}"
        key = nm["model"].strip().lower()
        if key not in existing_by_name:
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

    upgraded = []
    for m in db["catalog"]:
        mname = (m.get("model") or "").upper()
        for tok, sname, surl in DIRECT_UPGRADES_W155:
            if tok.upper() in mname:
                ex_urls = {s["url"].lower().rstrip("/") for s in (m.get("stores") or []) if isinstance(s, dict)}
                if surl.lower().rstrip("/") not in ex_urls:
                    m.setdefault("stores", []).append({"name": sname, "url": surl})
                    upgraded.append(m["model"])

    # Normalize ports formatting on 2024-2026 models
    norm_ports = 0
    for m in db["catalog"]:
        if (m.get("year") or 0) < 2024:
            continue
        p = str(m.get("ports") or "")
        np = re.sub(r"\bHDMI2\.1\b", "HDMI 2.1", p, flags=re.I)
        np = re.sub(r"\bDP2\.1\b", "DP 2.1", np, flags=re.I)
        np = re.sub(r"\bDisplayPort2\.1\b", "DisplayPort 2.1", np, flags=re.I)
        np = re.sub(r"\s{2,}", " ", np).strip()
        if np != p:
            m["ports"] = np
            norm_ports += 1

    if "meta" in db and isinstance(db["meta"], dict):
        db["meta"]["version"] = "Wave 151-155 (2026-11-30)"

    with open(DB_PATH, "w", encoding="utf-8") as f:
        json.dump(db, f, ensure_ascii=False, indent=2)

    print(f"Added 2025-2026 models ({len(added)}): {added}")
    print(f"Upgraded direct Citilink cards ({len(upgraded)}): {upgraded}")
    print(f"Normalized ports strings (2024-2026): {norm_ports}")
    print(f"New total catalog count: {len(db['catalog'])}")


if __name__ == "__main__":
    main()
