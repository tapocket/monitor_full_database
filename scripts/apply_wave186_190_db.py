#!/usr/bin/env python3
"""Wave 186-190 database update:
Attach 17 verified 1-to-1 canonical direct RF store cards (Citilink & DNS) to 13 existing models in database_master.json
(10 of which previously had 0 RF store links). Prices strictly remain 0.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "database_master.json"

EXACT_LINK_UPGRADES_W190 = [
    # 10 existing models that previously had stores=[]
    (
        "lg ultragear 27gx790a",
        "Ситилинк",
        "https://www.citilink.ru/product/monitor-lg-26-5-27gx790a-b-oled-2k-cher-0-03ms-hdmi-dp-usb-has-piv-480-2083353/",
    ),
    (
        "lg ultragear 27gx790a",
        "DNS",
        "https://www.dns-shop.ru/product/38ff54f0f4b9d582/265-monitor-lg-27gx790a-b-cernyj/",
    ),
    (
        "dell ultrasharp u4025qw",
        "Ситилинк",
        "https://www.citilink.ru/product/monitor-dell-39-7-u4025qw-ips-4k-bel-5ms-hdmi-dp-usb-m-m-has-120hz-450-2159730/",
    ),
    (
        "dell ultrasharp u4025qw",
        "DNS",
        "https://www.dns-shop.ru/product/f3c4347a4745ad05/397-monitor-dell-u4025qw-belyj/",
    ),
    (
        "lg 32u850sa",
        "Ситилинк",
        "https://www.citilink.ru/product/monitor-lg-31-5-32u850sa-w-ips-4k-bel-5ms-hdmi-usb-m-m-cam-has-piv-60h-2094958/",
    ),
    (
        "lg 32u850sa",
        "DNS",
        "https://www.dns-shop.ru/product/1fa32b8b40e6d582/315-smart-monitor-lg-32u850sa-w-belyj/",
    ),
    (
        "dell s2522hg",
        "Ситилинк",
        "https://www.citilink.ru/product/monitor-dell-24-5-s2522hg-chernyi-ips-led-1ms-16-9-hdmi-displayport-ma-1543514/",
    ),
    (
        "dell s2522hg",
        "DNS",
        "https://www.dns-shop.ru/product/6e06f87cd406d763/245-monitor-dell-s2522hg-cernyj/",
    ),
    (
        "dell ultrasharp u3425we",
        "DNS",
        "https://www.dns-shop.ru/product/20172f67dc7e97a6/34-monitor-dell-ultrasharp-u3425we-belyj/",
    ),
    (
        "gigabyte aorus fo27q2",
        "DNS",
        "https://www.dns-shop.ru/product/9d59a6843236d9cb/27-monitor-gigabyte-aorus-fo27q2-cernyj/",
    ),
    (
        "gigabyte mo32u24",
        "Ситилинк",
        "https://www.citilink.ru/product/monitor-gigabyte-31-5-mo32u24-qd-oled-4k-cher-hdmi-dp-usb-m-m-has-piv-2158673/",
    ),
    (
        "gigabyte gs27fca",
        "Ситилинк",
        "https://www.citilink.ru/product/monitor-gigabyte-27-gs27fca-va-fhd-cher-hdmi-dp-200hz-250cd-in-cur-2188159/",
    ),
    (
        "aoc q27g4zd",
        "DNS",
        "https://www.dns-shop.ru/product/be46b3b9d7b8d9cb/27-monitor-aoc-q27g4zd-cernyj/",
    ),
    (
        "benq zowie xl2586x",
        "DNS",
        "https://www.dns-shop.ru/product/d61af31aabafd582/241-monitor-benq-zowie-xl2586x-cernyj/",
    ),
    # 3 existing models getting additional verified Citilink direct card
    (
        "philips evnia 27m2n8500",
        "Ситилинк",
        "https://www.citilink.ru/product/monitor-philips-26-5-27m2n8500-qd-oled-2k-bel-hdmi-dp-usb-m-m-has-360h-2112534/",
    ),
    (
        "philips evnia 5000 27m2n5500",
        "Ситилинк",
        "https://www.citilink.ru/product/monitor-philips-27-27m2n5500-ips-qhd-cher-hdmi-dp-has-piv-180hz-400cd-2023599/",
    ),
    (
        "lg 39gx90sa",
        "Ситилинк",
        "https://www.citilink.ru/product/monitor-lg-38-39gx90sa-w-ips-quad-2k-1440p-bel-hdmi-dp-usb-m-m-has-240-2093132/",
    ),
]


def main():
    with open(DB_PATH, "r", encoding="utf-8") as f:
        db = json.load(f)

    existing_by_name = {(m.get("model") or "").strip().lower(): m for m in db["catalog"]}
    links_added = 0
    newly_covered_models = set()
    upgraded_models = set()

    for exact_key, sname, surl in EXACT_LINK_UPGRADES_W190:
        ex = existing_by_name.get(exact_key)
        assert ex is not None, f"Exact model not found in DB: {exact_key}"
        had_none = len(ex.get("stores") or []) == 0
        ex_urls = {s["url"].lower().rstrip("/") for s in (ex.get("stores") or []) if isinstance(s, dict)}
        if surl.lower().rstrip("/") not in ex_urls:
            ex.setdefault("stores", []).append({"name": sname, "url": surl})
            ex["is_ru"] = True
            links_added += 1
            upgraded_models.add(ex["model"])
            if had_none:
                newly_covered_models.add(ex["model"])

    if "meta" in db and isinstance(db["meta"], dict):
        db["meta"]["version"] = "Wave 186-190 (2026-11-30)"

    with open(DB_PATH, "w", encoding="utf-8") as f:
        json.dump(db, f, ensure_ascii=False, indent=2)

    direct_total = sum(1 for m in db["catalog"] if len(m.get("stores") or []) > 0)
    print(f"Links added: {links_added} across {len(upgraded_models)} models (newly covered from 0 links: {len(newly_covered_models)})")
    print(f"Newly covered: {sorted(newly_covered_models)}")
    print(f"Total catalog: {len(db['catalog'])}, direct RF models: {direct_total}")


if __name__ == "__main__":
    main()
