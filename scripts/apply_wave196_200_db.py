#!/usr/bin/env python3
"""Wave 196-200 database update:
Attach verified 1-to-1 canonical direct RF store cards (DNS & Citilink) to 9-10 existing unlinked models
to cross the 1,300+ direct RF models milestone. Prices strictly remain 0.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "database_master.json"

EXACT_LINK_UPGRADES_W200 = [
    (
        "gigabyte m27ua",
        "DNS",
        "https://www.dns-shop.ru/product/7769aed53237d9cb/27-monitor-gigabyte-m27ua-cernyj/",
    ),
    (
        "gigabyte gs25f2",
        "DNS",
        "https://www.dns-shop.ru/product/a2d48d923238d9cb/245-monitor-gigabyte-gs25f2-cernyj/",
    ),
    (
        "gigabyte g25f2",
        "DNS",
        "https://www.dns-shop.ru/product/7c2952d83238d9cb/245-monitor-gigabyte-g25f2-cernyj/",
    ),
    (
        "gigabyte gs27q",
        "DNS",
        "https://www.dns-shop.ru/product/ea63c34d066ced20/27-monitor-gigabyte-gs27q-cernyj/",
    ),
    (
        "lg 27g850a",
        "DNS",
        "https://www.dns-shop.ru/product/99d964fbf4bbd582/27-monitor-lg-27g850a-b-cernyj/",
    ),
    (
        "philips 27m2n3800a",
        "DNS",
        "https://www.dns-shop.ru/product/07c3d6ee34562c53/27-monitor-philips-evnia-27m2n3800a-cernyj/",
    ),
    (
        "philips 27m2n3800a",
        "Ситилинк",
        "https://www.citilink.ru/product/monitor-philips-27-27m2n3800a-ips-4k-cher-5ms-hdmi-dp-m-m-160hz-1000cd-2177372/",
    ),
    (
        "dell e2425hsm",
        "Ситилинк",
        "https://www.citilink.ru/product/monitor-dell-23-8-e2425hsm-ips-fhd-cher-5ms-hdmi-dp-vga-has-piv-100hz-2128012/",
    ),
    (
        "dell s2725hsm",
        "Ситилинк",
        "https://www.citilink.ru/product/monitor-dell-27-s2725hsm-ips-fhd-bel-4ms-hdmi-m-m-has-piv-144hz-300cd-2159711/",
    ),
    (
        "msi mpg 325cqrxf",
        "DNS",
        "https://www.dns-shop.ru/product/8d4c17020a56ed20/315-monitor-msi-mag-325cqrxf-cernyj/",
    ),
]

OPTIONAL_UPGRADES_W200 = [
    (
        "dell p2725h",
        "DNS",
        "https://www.dns-shop.ru/product/f133947cd92bd582/27-monitor-dell-p2725h-cernyj/",
    ),
]


def main():
    with open(DB_PATH, "r", encoding="utf-8") as f:
        db = json.load(f)

    existing_by_name = {(m.get("model") or "").strip().lower(): m for m in db["catalog"]}
    links_added = 0
    newly_covered = set()

    for exact_key, sname, surl in EXACT_LINK_UPGRADES_W200:
        ex = existing_by_name.get(exact_key)
        assert ex is not None, f"Exact model not found in DB: {exact_key}"
        had_none = len(ex.get("stores") or []) == 0
        ex_urls = {s["url"].lower().rstrip("/") for s in (ex.get("stores") or []) if isinstance(s, dict)}
        if surl.lower().rstrip("/") not in ex_urls:
            ex.setdefault("stores", []).append({"name": sname, "url": surl})
            ex["is_ru"] = True
            links_added += 1
            if had_none:
                newly_covered.add(ex["model"])

    for exact_key, sname, surl in OPTIONAL_UPGRADES_W200:
        ex = existing_by_name.get(exact_key)
        if ex is not None:
            had_none = len(ex.get("stores") or []) == 0
            ex_urls = {s["url"].lower().rstrip("/") for s in (ex.get("stores") or []) if isinstance(s, dict)}
            if surl.lower().rstrip("/") not in ex_urls:
                ex.setdefault("stores", []).append({"name": sname, "url": surl})
                ex["is_ru"] = True
                links_added += 1
                if had_none:
                    newly_covered.add(ex["model"])

    if "meta" in db and isinstance(db["meta"], dict):
        db["meta"]["version"] = "Wave 196-200 (2026-11-30)"

    with open(DB_PATH, "w", encoding="utf-8") as f:
        json.dump(db, f, ensure_ascii=False, indent=2)

    direct_total = sum(1 for m in db["catalog"] if len(m.get("stores") or []) > 0)
    print(f"Links added: {links_added} across {len(newly_covered)} newly covered models")
    print(f"Newly covered: {sorted(newly_covered)}")
    print(f"Total catalog: {len(db['catalog'])}, direct RF models: {direct_total}")


if __name__ == "__main__":
    main()
