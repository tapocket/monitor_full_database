#!/usr/bin/env python3
"""Wave 268-272 database update:
1. Enrich existing models with verified 1-to-1 Citilink/Regard product cards (multi-store boost)
   and add any genuinely new models (assigning sequential integer IDs).
2. Add 3 verified Citilink RUB prices observed on 2026-12-23 into data/verified_prices.json
   with min_price_rub/max_price_rub fields initialized.
"""
import json
from pathlib import Path
from scripts.apply_wave231_235_db import _mk

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "database_master.json"
PRICES_PATH = ROOT / "data" / "verified_prices.json"

CANDIDATES_W272 = [
    _mk("ASUS", "ASUS ROG Swift OLED PG34WCDM", 2024, 34.0, "3440x1440 (UWQHD)", "UWQHD 34\"", 240, "OLED (WOLED)", 1500000, 275,
        "2x HDMI 2.1, 1x DP 1.4, 1x USB-C (PD 90W), KVM, USB Hub", "Высота, наклон, поворот, VESA 100x100, изогнутый 800R",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-asus-34-pg34wcdm-oled-2k-cher-0-03ms-hdmi-dp-usb-has-240hz-250-2061786/"}],
        use="Ultrawide Игры / OLED 240 Гц / KVM / USB-C 90W"),
    _mk("ASUS", "ASUS ROG Strix OLED XG27AQDMG", 2024, 26.5, "2560x1440 (QHD)", "QHD 27\"", 240, "OLED (Glossy WOLED)", 1500000, 450,
        "2x HDMI 2.0, 1x DP 1.4, USB Hub", "Высота, наклон, поворот, Pivot, VESA 100x100",
        [{"name": "Регард", "url": "https://www.regard.ru/product/720225/monitor-asus-27-xg27aqdmg-rog-strix-oled"}],
        use="QHD Игры / Glossy OLED 240 Гц"),
    _mk("MSI", "MSI MAG 341CQP QD-OLED X28", 2026, 34.0, "3440x1440 (UWQHD)", "UWQHD 34\"", 280, "OLED (QD-OLED)", 1500000, 250,
        "2x HDMI 2.1, 1x DP 1.4a, 1x USB-C, USB Hub", "Высота, наклон, поворот, VESA 100x100, изогнутый",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-msi-34-341cqp-qd-oled-x28-qd-oled-uw-cher-hdmi-dp-usb-has-280h-2185525/"}],
        use="Ultrawide Игры / QD-OLED 280 Гц"),
    _mk("MSI", "MSI MPG 341CQR QD-OLED X36", 2026, 34.0, "3440x1440 (UWQHD)", "UWQHD 34\"", 360, "OLED (QD-OLED)", 1500000, 250,
        "2x HDMI 2.1, 1x DP 2.1, 1x USB-C, USB Hub", "Высота, наклон, поворот, VESA 100x100, изогнутый",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-msi-34-341cqr-qd-oled-x36-qd-oled-uw-cher-hdmi-dp-usb-has-360h-2185524/"}],
        use="Ultrawide Игры / QD-OLED 360 Гц"),
    _mk("MSI", "MSI MPG 491CQPX QD-OLED", 2025, 49.0, "5120x1440 (DQHD)", "DQHD 49\"", 240, "OLED (QD-OLED)", 1500000, 250,
        "2x HDMI 2.1, 1x DP 1.4a, 1x USB-C (PD 98W), 2x USB-A, KVM", "Высота, наклон, поворот, VESA 100x100, изогнутый 1800R",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-msi-49-mpg-491cqpx-qd-oled-qd-oled-dq-cher-0-03ms-hdmi-dp-usb-2109448/"}],
        use="Super-Ultrawide 32:9 / QD-OLED 240 Гц / KVM"),
    _mk("LG", "LG UltraGear 27GX700A-B", 2025, 26.5, "2560x1440 (QHD)", "QHD 27\"", 280, "OLED (Tandem WOLED)", 1500000, 335,
        "2x HDMI 2.1, 1x DP 1.4, USB Hub", "Высота, наклон, поворот, Pivot, VESA 100x100",
        [{"name": "Регард", "url": "https://www.regard.ru/product/759679/monitor-lg-27-27gx700a-b-ultragear"}],
        use="QHD Игры / Tandem OLED 280 Гц"),
    _mk("Samsung", "Samsung Odyssey G7 G75F S37FG756E", 2025, 37.0, "3840x2160 (4K UHD)", "4K 37\"", 165, "VA", 3000, 350,
        "2x HDMI 2.1, 1x DP 1.4, USB Hub", "Высота, наклон, поворот, VESA 100x100, изогнутый",
        [{"name": "Регард", "url": "https://www.regard.ru/product/798567/monitor-samsung-37-s37fg756e-odyssey-g7-g75f"}],
        use="4K Игры / 37″ Изогнутый VA"),
]

NEW_PRICES_W272 = [
    {
        "model": "ASUS ROG Swift OLED PG34WCDN",
        "price_rub": 153420,
        "store": "Ситилинк",
        "checked_at": "2026-12-23",
        "url": "https://www.citilink.ru/product/monitor-asus-34-pg34wcdn-qd-oled-2k-cher-hdmi-dp-usb-has-piv-360hz-130-2173199/",
    },
    {
        "model": "TCL 32G64",
        "price_rub": 31990,
        "store": "Ситилинк",
        "checked_at": "2026-12-23",
        "url": "https://www.citilink.ru/product/monitor-tcl-31-5-32g64-va-qhd-cher-1ms-hdmi-dp-m-m-has-piv-180hz-600cd-2089921/",
    },
    {
        "model": "MSI MPG 341CQR QD-OLED X36",
        "price_rub": 102360,
        "store": "Ситилинк",
        "checked_at": "2026-12-23",
        "url": "https://www.citilink.ru/product/monitor-msi-34-341cqr-qd-oled-x36-qd-oled-uw-cher-hdmi-dp-usb-has-360h-2185524/",
    },
]


def main():
    db = json.loads(DB_PATH.read_text(encoding="utf-8"))
    cat = db["catalog"]
    max_id = max((int(m.get("id") or 0) for m in cat), default=0)
    by_model = {str(m.get("model") or "").strip().lower(): m for m in cat}
    all_urls = set()
    for m in cat:
        for st in (m.get("stores") or []):
            if isinstance(st, dict) and st.get("url"):
                all_urls.add(st["url"].strip().rstrip("/").lower())

    added_models = []
    enriched_models = []
    skipped_models = []

    for item in CANDIDATES_W272:
        st_obj = item["stores"][0]
        url_norm = st_obj["url"].strip().rstrip("/").lower()
        key = item["model"].strip().lower()

        if key in by_model:
            existing = by_model[key]
            existing_urls = {str(s.get("url") or "").strip().rstrip("/").lower() for s in (existing.get("stores") or []) if isinstance(s, dict)}
            if url_norm not in existing_urls and url_norm not in all_urls:
                existing.setdefault("stores", []).append(st_obj)
                all_urls.add(url_norm)
                enriched_models.append((existing["model"], len(existing["stores"]), st_obj["url"]))
            else:
                skipped_models.append((item["model"], "URL already attached"))
        elif url_norm in all_urls:
            skipped_models.append((item["model"], "URL already used on another model"))
        else:
            max_id += 1
            item["id"] = max_id
            cat.append(item)
            by_model[key] = item
            all_urls.add(url_norm)
            added_models.append((item["model"], st_obj["url"]))

    DB_PATH.write_text(json.dumps(db, ensure_ascii=False, indent=2), encoding="utf-8")

    # Update verified_prices.json with new verified prices observed on 2026-12-23
    reg = json.loads(PRICES_PATH.read_text(encoding="utf-8"))
    by_p = {str(x.get("model") or "").strip().lower(): x for x in reg.get("prices", []) if isinstance(x, dict)}
    prices_added = 0
    for np in NEW_PRICES_W272:
        k = np["model"].strip().lower()
        # Only store if model exists in catalog with direct store links
        if k in by_model and len(by_model[k].get("stores") or []) > 0:
            old = by_p.get(k) or {}
            old_pr = int(old.get("price_rub") or 0)
            pr = int(np["price_rub"])
            prev_pr = int(old.get("prev_price_rub") or 0)
            if old_pr > 0 and old_pr != pr:
                prev_pr = old_pr
            min_pr = min(p for p in [int(old.get("min_price_rub") or 0), old_pr, pr] if p > 0)
            max_pr = max(p for p in [int(old.get("max_price_rub") or 0), old_pr, pr] if p > 0)
            by_p[k] = {
                "model": np["model"],
                "price_rub": pr,
                "prev_price_rub": prev_pr,
                "min_price_rub": min_pr,
                "max_price_rub": max_pr,
                "store": np["store"],
                "checked_at": np["checked_at"],
                "url": np["url"],
            }
            prices_added += 1

    # Ensure every existing price entry has min_price_rub / max_price_rub / prev_price_rub
    for x in by_p.values():
        pr = int(x.get("price_rub") or 0)
        x.setdefault("prev_price_rub", 0)
        if not x.get("min_price_rub") and pr > 0:
            x["min_price_rub"] = pr
        if not x.get("max_price_rub") and pr > 0:
            x["max_price_rub"] = pr

    reg["updated_at"] = "2026-12-23"
    reg["prices"] = sorted(by_p.values(), key=lambda x: str(x.get("model") or "").lower())
    PRICES_PATH.write_text(json.dumps(reg, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"Wave 268-272 DB done: +{len(added_models)} new, +{len(enriched_models)} enriched, {len(skipped_models)} skipped, +{prices_added} verified prices")
    for n, u in added_models:
        print(f"  [NEW] {n} -> {u}")
    for n, cnt, u in enriched_models:
        print(f"  [ENRICHED stores={cnt}] {n} -> {u}")
    for n, r in skipped_models:
        print(f"  [SKIP] {n}: {r}")
    print(f"Total catalog: {len(cat)} | Total verified_prices entries: {len(reg['prices'])}")


if __name__ == "__main__":
    main()
