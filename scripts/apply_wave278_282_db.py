#!/usr/bin/env python3
"""Wave 278-282 database & verified prices update."""
import json
from pathlib import Path
from scripts.apply_wave231_235_db import _mk

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "database_master.json"
PRICES_PATH = ROOT / "data" / "verified_prices.json"

CANDIDATES_W282 = [
    _mk("Samsung", "Samsung Odyssey G5 S32CG550EI", 2024, 31.5, "2560x1440 (QHD)", "QHD 32\"", 165, "VA", 2500, 300,
        "1x HDMI 2.0, 1x DP 1.2", "Наклон, VESA 75x75, изогнутый 1000R",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-samsung-odyssey-g5-s32cg550ei-32-chernyi-ls32cg550eixci-2002406/"}],
        use="QHD Игры / Изогнутый VA / 165 Гц"),
    _mk("Samsung", "Samsung Odyssey 3D LS27FG900XIXCI", 2025, 27.0, "3840x2160 (4K UHD)", "4K 27\"", 165, "IPS", 1000, 350,
        "2x HDMI 2.1, 1x DP 1.4, USB Hub", "Высота, наклон, поворот, Pivot, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-samsung-27-ls27fg900xixci-ips-4k-cher-1ms-hdmi-dp-m-m-has-piv-2106383/"}],
        use="4K Игры / 3D-экран / 165 Гц", has_spk=True),
    _mk("Samsung", "Samsung Odyssey G7 S32BG700EI", 2024, 31.5, "3840x2160 (4K UHD)", "4K 32\"", 144, "IPS", 1000, 400,
        "2x HDMI 2.1, 1x DP 1.4, 2x USB-A, Wi-Fi, Bluetooth", "Высота, наклон, поворот, Pivot, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-samsung-odyssey-g7-s32bg700ei-32-chernyi-ls32bg700eixci-1890242/"}],
        use="4K Игры / Smart OS / 144 Гц", has_spk=True),
    _mk("Philips", "Philips Evnia 27M2N8800", 2025, 26.5, "3840x2160 (4K UHD)", "4K 27\"", 240, "OLED (QD-OLED)", 1500000, 250,
        "2x HDMI 2.1, 1x DP 1.4, 2x USB-A, USB-B", "Высота, наклон, поворот, VESA 100x100, белый корпус",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-philips-27-27m2n8800-qd-oled-2k-bel-0-03ms-hdmi-dp-usb-has-240-2117195/"}],
        use="4K Игры / QD-OLED 240 Гц / Белый сетап", has_spk=True),
    _mk("Acer", "Acer Nitro XV270UX1bmiiprx", 2025, 27.0, "2560x1440 (QHD)", "QHD 27\"", 200, "IPS", 1000, 250,
        "2x HDMI 2.0, 1x DP 1.4", "Высота, наклон, поворот, Pivot, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-acer-27-xv270ux1bmiiprx-ips-2k-cher-1ms-hdmi-dp-m-m-has-piv-20-2157687/"}],
        use="QHD Игры / IPS 200 Гц / Pivot", has_spk=True),
    _mk("Acer", "Acer Nitro XV270UF3bmiiprx", 2026, 27.0, "2560x1440 (QHD)", "QHD 27\"", 320, "IPS", 1000, 250,
        "2x HDMI 2.1, 1x DP 1.4", "Высота, наклон, поворот, Pivot, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-acer-27-xv270uf3bmiiprx-ips-cher-0-5ms-hdmi-m-m-has-piv-2193829/"}],
        use="QHD Киберспорт / 320 Гц IPS / Pivot", has_spk=True),
    _mk("Acer", "Acer Nitro VG270UZ2bmiipx", 2026, 27.0, "2560x1440 (QHD)", "QHD 27\"", 275, "IPS", 1000, 250,
        "2x HDMI 2.0, 1x DP 1.4", "Высота, наклон, поворот, Pivot, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-acer-27-vg270uz2bmiipx-ips-cher-1ms-hdmi-m-m-has-piv-2199919/"}],
        use="QHD Игры / 275 Гц IPS / Pivot", has_spk=True),
]

PRICES_W282 = [
    ("Samsung Odyssey G5 S32CG550EI", 22540, "Ситилинк", "2026-12-23", "https://www.citilink.ru/product/monitor-samsung-odyssey-g5-s32cg550ei-32-chernyi-ls32cg550eixci-2002406/"),
    ("Samsung Odyssey 3D LS27FG900XIXCI", 79990, "Ситилинк", "2026-12-23", "https://www.citilink.ru/product/monitor-samsung-27-ls27fg900xixci-ips-4k-cher-1ms-hdmi-dp-m-m-has-piv-2106383/"),
    ("Philips Evnia 27M2N8800", 89990, "Ситилинк", "2026-12-23", "https://www.citilink.ru/product/monitor-philips-27-27m2n8800-qd-oled-2k-bel-0-03ms-hdmi-dp-usb-has-240-2117195/"),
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
    for item in CANDIDATES_W282:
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
    for model_name, pr, store_name, dt, url in PRICES_W282:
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

    reg["updated_at"] = "2026-12-23"
    reg["prices"] = sorted(by_p.values(), key=lambda x: str(x.get("model") or "").lower())
    PRICES_PATH.write_text(json.dumps(reg, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"Wave 278-282 DB done: +{len(added)} new, +{len(enriched)} enriched, {len(skipped)} skipped, +{len(added_prices)} verified prices")
    for n, u in added:
        print(f"  [NEW] {n} -> {u}")
    for n, c, u in enriched:
        print(f"  [ENRICHED stores={c}] {n} -> {u}")
    for n, pr, st in added_prices:
        print(f"  [PRICE] {n}: {pr:,} RUB ({st}, 2026-12-23)")
    print(f"Total catalog: {len(cat)} | Total verified_prices entries: {len(reg['prices'])}")


if __name__ == "__main__":
    main()
