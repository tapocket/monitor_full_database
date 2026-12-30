#!/usr/bin/env python3
"""Wave 283-287 database & verified prices update."""
import json
from pathlib import Path
from scripts.apply_wave231_235_db import _mk

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "database_master.json"
PRICES_PATH = ROOT / "data" / "verified_prices.json"

CANDIDATES_W287 = [
    _mk("LG", "LG UltraGear 32G600A-B", 2025, 31.5, "2560x1440 (QHD)", "QHD 32\"", 180, "VA", 3000, 300,
        "2x HDMI 2.0, 1x DP 1.4", "Высота, наклон, поворот, Pivot, VESA 100x100, изогнутый",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-lg-32-32g600a-b-va-2k-cher-1ms-hdmi-has-piv-300cd-ex-2169913/"}],
        use="QHD Игры / Изогнутый VA / 180 Гц"),
    _mk("AOC", "AOC Gaming 24G4XE", 2024, 23.8, "1920x1080 (FHD)", "FHD 24\"", 180, "IPS", 1000, 300,
        "2x HDMI 2.0, 1x DP 1.4", "Наклон, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-aoc-23-8-24g4xe-ips-fhd-cher-hdmi-dp-m-m-180hz-300cd-2025182/"}],
        use="FHD Игры / 180 Гц IPS / Бюджетный", has_spk=True),
    _mk("AOC", "AOC Q24G4E", 2025, 23.8, "2560x1440 (QHD)", "QHD 24\"", 180, "IPS", 1000, 350,
        "2x HDMI 2.0, 1x DP 1.4", "Наклон, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-aoc-23-8-q24g4e-ips-quad-hd-2k-1440p-cher-1ms-hdmi-dp-180hz-35-2122240/"}],
        use="QHD 24\" / Компактный / 180 Гц IPS"),
    _mk("LG", "LG UltraFine 32U830SA-W", 2025, 31.5, "3840x2160 (4K UHD)", "4K 32\"", 60, "IPS", 1000, 400,
        "2x HDMI, 1x USB-C (PD 65W)", "Высота, наклон, поворот, Pivot, VESA 100x100, белый корпус",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-lg-31-5-32u830sa-w-ips-4k-bel-5ms-hdmi-usb-m-m-has-piv-60hz-40-2095011/"}],
        use="4K Работа / Белый сетап / Smart OS", has_spk=True),
    _mk("LG", "LG 32U720A-B", 2025, 31.5, "3840x2160 (4K UHD)", "4K 32\"", 60, "VA", 3000, 300,
        "2x HDMI, 1x DP, 1x USB-C (PD 90W)", "Высота, наклон, поворот, Pivot, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-lg-31-5-32u720a-b-va-4k-cher-5ms-hdmi-dp-usb-m-m-has-piv-60hz-2128137/"}],
        use="4K Работа / MacBook / USB-C 90W", has_spk=True),
    _mk("GIGABYTE", "GIGABYTE MO32U24", 2025, 31.5, "3840x2160 (4K UHD)", "4K 32\"", 240, "OLED (QD-OLED)", 1500000, 300,
        "2x HDMI 2.1, 1x DP 1.4, 2x USB-A, USB-B", "Высота, наклон, поворот, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-gigabyte-31-5-mo32u24-qd-oled-4k-cher-hdmi-dp-usb-m-m-has-piv-2158673/"}],
        use="4K Игры / QD-OLED 240 Гц", has_spk=True),
    _mk("GIGABYTE", "GIGABYTE GS32QCA", 2025, 31.5, "2560x1440 (QHD)", "QHD 32\"", 180, "VA", 3500, 250,
        "2x HDMI 2.0, 1x DP 1.4", "Наклон, VESA 100x100, изогнутый 1500R",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-gigabyte-31-5-gs32qca-va-2k-cher-1ms-hdmi-dp-m-m-180hz-250cd-i-2158678/"}],
        use="QHD Игры / Изогнутый VA / 180 Гц"),
    _mk("GIGABYTE", "GIGABYTE MO32U", 2025, 31.5, "3840x2160 (4K UHD)", "4K 32\"", 165, "OLED (QD-OLED)", 1500000, 250,
        "2x HDMI 2.1, 1x DP 1.4, USB-C, USB Hub", "Высота, наклон, поворот, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-gigabyte-31-5-mo32u-qd-oled-4k-cher-hdmi-dp-usb-m-m-has-piv-16-2104211/"}],
        use="4K Игры / QD-OLED 165 Гц", has_spk=True),
]

PRICES_W287 = [
    ("LG UltraGear 32G600A-B", 23300, "Ситилинк", "2026-12-24", "https://www.citilink.ru/product/monitor-lg-32-32g600a-b-va-2k-cher-1ms-hdmi-has-piv-300cd-ex-2169913/"),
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

    added, enriched, skipped = [], [], []
    for item in CANDIDATES_W287:
        st_obj = item["stores"][0]
        url_norm = st_obj["url"].strip().rstrip("/").lower()
        key = item["model"].strip().lower()
        if key in by_model:
            existing = by_model[key]
            ex_urls = {str(s.get("url") or "").strip().rstrip("/").lower() for s in (existing.get("stores") or []) if isinstance(s, dict)}
            if url_norm not in ex_urls and url_norm not in all_urls:
                existing.setdefault("stores", []).append(st_obj)
                all_urls.add(url_norm)
                enriched.append((existing["model"], len(existing["stores"]), st_obj["url"]))
            else:
                skipped.append((item["model"], "URL already attached"))
        elif url_norm in all_urls:
            skipped.append((item["model"], "URL already used on another model"))
        else:
            max_id += 1
            item["id"] = max_id
            cat.append(item)
            by_model[key] = item
            all_urls.add(url_norm)
            added.append((item["model"], st_obj["url"]))

    DB_PATH.write_text(json.dumps(db, ensure_ascii=False, indent=2), encoding="utf-8")

    reg = json.loads(PRICES_PATH.read_text(encoding="utf-8"))
    by_p = {str(x.get("model") or "").strip().lower(): x for x in reg.get("prices", []) if isinstance(x, dict)}
    added_prices = []
    for model_name, pr, store_name, dt, url in PRICES_W287:
        k = model_name.strip().lower()
        target = by_model.get(k)
        if target and isinstance(target.get("stores"), list) and len(target["stores"]) > 0:
            tk = str(target["model"]).strip().lower()
            old = by_p.get(tk) or {}
            old_pr = int(old.get("price_rub") or 0)
            prev_pr = int(old.get("prev_price_rub") or 0)
            if old_pr > 0 and old_pr != pr:
                prev_pr = old_pr
            min_pr = min(p for p in [int(old.get("min_price_rub") or 0), old_pr, pr] if p > 0)
            max_pr = max(p for p in [int(old.get("max_price_rub") or 0), old_pr, pr] if p > 0)
            by_p[tk] = {
                "model": target["model"],
                "price_rub": pr,
                "prev_price_rub": prev_pr,
                "min_price_rub": min_pr,
                "max_price_rub": max_pr,
                "store": store_name,
                "checked_at": dt,
                "url": url,
            }
            added_prices.append((target["model"], pr, store_name))

    reg["updated_at"] = "2026-12-24"
    reg["prices"] = sorted(by_p.values(), key=lambda x: str(x.get("model") or "").lower())
    PRICES_PATH.write_text(json.dumps(reg, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"Wave 283-287 DB done: +{len(added)} new, +{len(enriched)} enriched, {len(skipped)} skipped, +{len(added_prices)} verified prices")
    for n, u in added:
        print(f"  [NEW] {n} -> {u}")
    for n, c, u in enriched:
        print(f"  [ENRICHED stores={c}] {n} -> {u}")
    for n, pr, st in added_prices:
        print(f"  [PRICE] {n}: {pr:,} RUB ({st}, 2026-12-24)")
    print(f"Total catalog: {len(cat)} | Total verified_prices entries: {len(reg['prices'])}")


if __name__ == "__main__":
    main()
