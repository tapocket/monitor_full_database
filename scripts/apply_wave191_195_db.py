#!/usr/bin/env python3
"""Wave 191-195 database update:
Attach 11 verified 1-to-1 canonical direct RF store cards (DNS & Citilink) to 10 existing unlinked models in database_master.json.
Prices strictly remain 0.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "database_master.json"

EXACT_LINK_UPGRADES_W195 = [
    (
        "dell s3225qc",
        "DNS",
        "https://www.dns-shop.ru/product/4cc804ecad6cd0a4/32-monitor-dell-s3225qc-belyj/",
    ),
    (
        "dell s3225qc",
        "Ситилинк",
        "https://www.citilink.ru/product/monitor-dell-32-s3225qc-qled-4k-bel-hdmi-usb-m-m-has-piv-120hz-1000cd-2159718/",
    ),
    (
        "msi mag 274urfw",
        "DNS",
        "https://www.dns-shop.ru/product/562ae001ecb9d582/27-monitor-msi-mag-274urfw-belyj/",
    ),
    (
        "asus xg27ucg",
        "DNS",
        "https://www.dns-shop.ru/product/90bde221fa40d9cb/27-monitor-asus-rog-strix-xg27ucg-cernyj/",
    ),
    (
        "asus xg259cms",
        "DNS",
        "https://www.dns-shop.ru/product/581fb01c1725d9cb/245-monitor-asus-rog-strix-xg259cms-cernyj/",
    ),
    (
        "dell alienware aw3225dm",
        "DNS",
        "https://www.dns-shop.ru/product/427affa2ad6cd0a4/315-monitor-dell-alienware-aw3225dm-cernyj/",
    ),
    (
        "dell s2725dsm",
        "DNS",
        "https://www.dns-shop.ru/product/65e9bf0eef3fb80a/27-monitor-dell-s2725dsm-belyj/",
    ),
    (
        "benq zowie xl2546x",
        "DNS",
        "https://www.dns-shop.ru/product/c9110e8853b7d582/245-monitor-benq-zowie-xl2546x-cernyj/",
    ),
    (
        "lg ultragear 27gs65f-b",
        "Ситилинк",
        "https://www.citilink.ru/product/monitor-lg-24-27gs65f-b-ips-fhd-cher-1ms-hdmi-dp-has-piv-144hz-400cd-2021494/",
    ),
    (
        "samsung s27dg500ei",
        "DNS",
        "https://www.dns-shop.ru/product/6a512e0d118fd582/27-monitor-samsung-odyssey-g5-g50d-s27dg500ei-cernyj/",
    ),
    (
        "aoc q24g4e",
        "Ситилинк",
        "https://www.citilink.ru/product/monitor-aoc-23-8-q24g4e-ips-quad-hd-2k-1440p-cher-1ms-hdmi-dp-180hz-35-2122240/",
    ),
]


def main():
    with open(DB_PATH, "r", encoding="utf-8") as f:
        db = json.load(f)

    existing_by_name = {(m.get("model") or "").strip().lower(): m for m in db["catalog"]}
    links_added = 0
    newly_covered_models = set()

    for exact_key, sname, surl in EXACT_LINK_UPGRADES_W195:
        ex = existing_by_name.get(exact_key)
        assert ex is not None, f"Exact model not found in DB: {exact_key}"
        had_none = len(ex.get("stores") or []) == 0
        ex_urls = {s["url"].lower().rstrip("/") for s in (ex.get("stores") or []) if isinstance(s, dict)}
        if surl.lower().rstrip("/") not in ex_urls:
            ex.setdefault("stores", []).append({"name": sname, "url": surl})
            ex["is_ru"] = True
            links_added += 1
            if had_none:
                newly_covered_models.add(ex["model"])

    if "meta" in db and isinstance(db["meta"], dict):
        db["meta"]["version"] = "Wave 191-195 (2026-11-30)"

    with open(DB_PATH, "w", encoding="utf-8") as f:
        json.dump(db, f, ensure_ascii=False, indent=2)

    direct_total = sum(1 for m in db["catalog"] if len(m.get("stores") or []) > 0)
    print(f"Links added: {links_added} across {len(newly_covered_models)} newly covered models")
    print(f"Newly covered: {sorted(newly_covered_models)}")
    print(f"Total catalog: {len(db['catalog'])}, direct RF models: {direct_total}")


if __name__ == "__main__":
    main()
