#!/usr/bin/env python3
"""Wave 216-220 database update:
Attach 18 verified 1-to-1 canonical direct RF store cards (DNS & Citilink)
to 17 previously unlinked models in database_master.json.
Prices strictly remain 0.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "database_master.json"

EXACT_LINK_UPGRADES_W220 = [
    (
        "asus vg27aq",
        "DNS",
        "https://www.dns-shop.ru/product/5d7fccef5f16ed20/27-monitor-asus-tuf-gaming-vg27aq-cernyj/",
    ),
    (
        "asus vg27aqz",
        "DNS",
        "https://www.dns-shop.ru/product/92e1f7b800a1d763/27-monitor-asus-tuf-gaming-vg27aqz-cernyj/",
    ),
    (
        "asus xg259cm",
        "DNS",
        "https://www.dns-shop.ru/product/d6d000c1d1cced20/monitor-asus-245-rog-strix-xg259cm-240-hz-1920x1080-169-has-ips-1-ms-gtg-400-cdm-freesync-g-sync-hdmi-dp-usb-s-15w/",
    ),
    (
        "asus xg27aq",
        "DNS",
        "https://www.dns-shop.ru/product/551beef6acb22ff1/27-monitor-asus-rog-strix-xg27aq-cernyj/",
    ),
    (
        "asus vg259qr",
        "DNS",
        "https://www.dns-shop.ru/product/e223f78f038b3332/245-monitor-asus-tuf-gaming-vg259qr-cernyj/",
    ),
    (
        "asus vp249qgr",
        "DNS",
        "https://www.dns-shop.ru/product/3aff9d18e0ca1b80/238-monitor-asus-vp249qgr-cernyj/",
    ),
    (
        "asus vg27aql1a",
        "Ситилинк",
        "https://www.citilink.ru/product/monitor-igrovoi-asus-tuf-gaming-vg27aql1a-chernyi-90lm05z0-b01370-1430673/",
    ),
    (
        "aoc agon ag275qxl league of legends edition",
        "DNS",
        "https://www.dns-shop.ru/product/42d7eac1bc90ed20/monitor-aoc-27-ag275qxl-170-hz-2560x1440-169-has-ips-1-ms-gtg-400-cdm-freesync-g-sync-hdmi-dp/",
    ),
    (
        "aoc agon ag275qxn/eu",
        "DNS",
        "https://www.dns-shop.ru/product/bf7bd9b7d57ced20/monitor-aoc-27-ag275qxn-165-hz-2560x1440-169-has-va-1-ms-gtg-1-ms-mprt-400-cdm-freesync-hdmi-dp-usb-hub/",
    ),
    (
        "aoc 24g2spu",
        "DNS",
        "https://www.dns-shop.ru/product/830c9f9c66dced20/238-monitor-aoc-24g2spubk-cernyj/",
    ),
    (
        "aoc 24g2spu",
        "Ситилинк",
        "https://www.citilink.ru/product/monitor-aoc-gaming-24g2spu-23-8-chernyi-krasnyi-1867071/",
    ),
    (
        "lg 29u511a",
        "DNS",
        "https://www.dns-shop.ru/product/39e758d344e5d582/29-monitor-lg-ultrawide-29u511a-b-cernyj/",
    ),
    (
        "lg 24gn60r-b",
        "DNS",
        "https://www.dns-shop.ru/product/8f3b8028ef98ed20/238-monitor-lg-ultragear-24gn60r-b-cernyj/",
    ),
    (
        "lg 24gn65r-b",
        "DNS",
        "https://www.dns-shop.ru/product/fade02ccef9aed20/238-monitor-lg-ultragear-24gn65r-b-cernyj/",
    ),
    (
        "lg 27gn800",
        "DNS",
        "https://www.dns-shop.ru/product/e9f9c6ba4f63ed20/27-monitor-lg-ultragear-27gn800-b-cernyj/",
    ),
    (
        "samsung odyssey g7 s28bg700ei",
        "DNS",
        "https://www.dns-shop.ru/product/433a91c0d954ed20/28-smart-monitor-samsung-odyssey-g7-g70b-s28bg700ei-cernyj/",
    ),
    (
        "philips 24m1n3200za evnia 3000",
        "DNS",
        "https://www.dns-shop.ru/product/4591180815eded20/238-monitor-philips-evnia-24m1n3200za00-cernyj/",
    ),
    (
        "acer kg242ypbmiipx",
        "DNS",
        "https://www.dns-shop.ru/product/3e2943c727f6ed20/238-monitor-acer-nitro-kg242ypbmiipx-cernyj/",
    ),
]


def main():
    with open(DB_PATH, "r", encoding="utf-8") as f:
        db = json.load(f)

    existing_by_name = {(m.get("model") or "").strip().lower(): m for m in db["catalog"]}
    links_added = 0
    newly_covered = set()

    for exact_key, sname, surl in EXACT_LINK_UPGRADES_W220:
        ex = existing_by_name.get(exact_key)
        assert ex is not None, f"Model not found in database_master.json: {exact_key}"
        had_none = len(ex.get("stores") or []) == 0
        ex_urls = {s["url"].lower().rstrip("/") for s in (ex.get("stores") or []) if isinstance(s, dict)}
        if surl.lower().rstrip("/") not in ex_urls:
            ex.setdefault("stores", []).append({"name": sname, "url": surl})
            ex["is_ru"] = True
            links_added += 1
            if had_none:
                newly_covered.add(ex["model"])

    # Guarantee all prices remain strictly 0
    for m in db["catalog"]:
        for pk in ("rub", "duty", "hand", "usd", "cny", "min_rub", "price_retail_rf", "price_mp_rf"):
            if pk in m and m[pk] != 0:
                m[pk] = 0

    if "meta" in db and isinstance(db["meta"], dict):
        db["meta"]["version"] = "Wave 216-220 (2026-11-30)"

    with open(DB_PATH, "w", encoding="utf-8") as f:
        json.dump(db, f, ensure_ascii=False, indent=2)

    direct_total = sum(1 for m in db["catalog"] if len(m.get("stores") or []) > 0)
    print(f"Links added: {links_added} (newly covered: {len(newly_covered)} models: {sorted(newly_covered)})")
    print(f"Total catalog: {len(db['catalog'])}, direct RF models: {direct_total}")


if __name__ == "__main__":
    main()
