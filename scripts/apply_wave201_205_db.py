#!/usr/bin/env python3
"""Wave 201-205 database update:
Attach 6 verified 1-to-1 canonical direct RF store cards (DNS & Citilink) to 5 existing unlinked models in database_master.json.
Prices strictly remain 0.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "database_master.json"

EXACT_LINK_UPGRADES_W205 = [
    (
        "benq ex321ux",
        "DNS",
        "https://www.dns-shop.ru/product/c824b7a26f22d9cb/315-monitor-benq-mobiuz-ex321ux-belyj/",
    ),
    (
        "dell e2225hm",
        "Ситилинк",
        "https://www.citilink.ru/product/monitor-dell-21-5-e2225hm-ips-fhd-cher-5ms-hdmi-dp-vga-100hz-250cd-2128007/",
    ),
    (
        "asus vg32aql1a",
        "DNS",
        "https://www.dns-shop.ru/product/cabcee0bd1cced20/315-monitor-asus-tuf-gaming-vg32aql1a-cernyj/",
    ),
    (
        "asus vg32aql1a",
        "Ситилинк",
        "https://www.citilink.ru/product/monitor-asus-31-5-tuf-gaming-vg32aql1a-ips-2560x1440-170hz-350cd-m2-16-1897894/",
    ),
    (
        "asus vg259qm",
        "Ситилинк",
        "https://www.citilink.ru/product/monitor-asus-25-vg259qm-chernyi-ips-led-1ms-16-9-hdmi-displayport-m-m-1392044/",
    ),
    (
        "msi g251f",
        "DNS",
        "https://www.dns-shop.ru/product/0abdf4ac6550ed20/245-monitor-msi-optix-g251f-cernyj/",
    ),
]


def main():
    with open(DB_PATH, "r", encoding="utf-8") as f:
        db = json.load(f)

    existing_by_name = {(m.get("model") or "").strip().lower(): m for m in db["catalog"]}
    links_added = 0
    newly_covered = set()

    for exact_key, sname, surl in EXACT_LINK_UPGRADES_W205:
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

    if "meta" in db and isinstance(db["meta"], dict):
        db["meta"]["version"] = "Wave 201-205 (2026-11-30)"

    with open(DB_PATH, "w", encoding="utf-8") as f:
        json.dump(db, f, ensure_ascii=False, indent=2)

    direct_total = sum(1 for m in db["catalog"] if len(m.get("stores") or []) > 0)
    print(f"Links added: {links_added} across {len(newly_covered)} newly covered models")
    print(f"Newly covered: {sorted(newly_covered)}")
    print(f"Total catalog: {len(db['catalog'])}, direct RF models: {direct_total}")


if __name__ == "__main__":
    main()
