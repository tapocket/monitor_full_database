#!/usr/bin/env python3
"""Wave 211-215 database update:
Attach 18 verified 1-to-1 canonical direct RF store cards (DNS & Citilink)
to 17 previously unlinked 2024-2025 models in database_master.json.
Prices strictly remain 0.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "database_master.json"

EXACT_LINK_UPGRADES_W215 = [
    (
        "gigabyte gs27qxa",
        "DNS",
        "https://www.dns-shop.ru/product/fa343b7e3237d9cb/27-monitor-gigabyte-gs27qxa-cernyj/",
    ),
    (
        "gigabyte g25f2a",
        "Ситилинк",
        "https://www.citilink.ru/product/monitor-gigabyte-24-5-g25f2a-ek-ips-fhd-cher-1ms-hdmi-dp-m-m-has-piv-2-2178302/",
    ),
    (
        "msi mag 272f",
        "Ситилинк",
        "https://www.citilink.ru/product/monitor-msi-27-mag-272f-ips-fhd-cher-hdmi-dp-200hz-in-2109605/",
    ),
    (
        "msi pro mp273q e7",
        "Ситилинк",
        "https://www.citilink.ru/product/monitor-msi-27-mp273q-e7-ips-quad-2k-1440p-cher-hdmi-dp-75hz-250cd-ex-2160157/",
    ),
    (
        "dahua dhi-lm25-e231b",
        "Ситилинк",
        "https://www.citilink.ru/product/monitor-dahua-24-5-dhi-lm25-e231b-ips-fhd-cher-0-5ms-hdmi-dp-180hz-300-2078304/",
    ),
    (
        "dahua lm24-e231",
        "Ситилинк",
        "https://www.citilink.ru/product/monitor-dahua-23-8-lm24-e231-ips-fhd-cher-1ms-hdmi-dp-165hz-300cd-2033046/",
    ),
    (
        "asus pa32uce",
        "DNS",
        "https://www.dns-shop.ru/product/5b6f26a17436d582/315-monitor-asus-proart-display-pa32uce-cernyj/",
    ),
    (
        "asus tuf gaming vg259ql5a",
        "Ситилинк",
        "https://www.citilink.ru/product/monitor-asus-24-5-vg259ql5a-ips-fhd-cher-1ms-hdmi-dp-m-m-has-piv-200hz-2181048/",
    ),
    (
        "asus vg249qm1a",
        "DNS",
        "https://www.dns-shop.ru/product/48abe2705cb9ed20/238-monitor-asus-tuf-gaming-vg249qm1a-cernyj/",
    ),
    (
        "lg 24u421a",
        "DNS",
        "https://www.dns-shop.ru/product/2716a3981833ce29/238-monitor-lg-24u421a-b-cernyj/",
    ),
    (
        "lg 24gn600-b",
        "DNS",
        "https://www.dns-shop.ru/product/0701ea96b4633332/238-monitor-lg-ultragear-24gn600-b-cernyj/",
    ),
    (
        "lg 27gp83b-b",
        "DNS",
        "https://www.dns-shop.ru/product/87883a49a346ed20/monitor-lg-27-27gp83b-b-165-gc-nano-ips-2560x1440-169-1msgtg-178178-400-kdm2-g-sync-hdr-400-hdmi-dp/",
    ),
    (
        "lg 32gp850-b",
        "DNS",
        "https://www.dns-shop.ru/product/7e8346d1dd332ff2/315-monitor-lg-ultragear-32gp850-b-cernyj/",
    ),
    (
        "aoc 24b3qa2",
        "DNS",
        "https://www.dns-shop.ru/product/5d2ad82321b6d0a4/238-monitor-aoc-24b3qa2-cernyj/",
    ),
    (
        "aoc 24b3qa2",
        "Ситилинк",
        "https://www.citilink.ru/product/monitor-aoc-23-8-24b3qa2-ips-fhd-cher-1ms-hdmi-dp-vga-m-m-120hz-300cd-2093246/",
    ),
    (
        "aoc 24b35hm2",
        "Ситилинк",
        "https://www.citilink.ru/product/monitor-aoc-23-8-24b35hm2-va-cher-1ms-hdmi-2162943/",
    ),
    (
        "viewsonic vx2479-hd-pro",
        "DNS",
        "https://www.dns-shop.ru/product/ba0f5cc2114ebffd/238-monitor-viewsonic-vx2479-hd-pro-cernyj/",
    ),
    (
        "viewsonic va2432-h-2",
        "Ситилинк",
        "https://www.citilink.ru/product/monitor-viewsonic-24-va2432-h-2-ips-fhd-cher-1ms-hdmi-vga-100hz-250cd-2152033/",
    ),
]


def main():
    with open(DB_PATH, "r", encoding="utf-8") as f:
        db = json.load(f)

    existing_by_name = {(m.get("model") or "").strip().lower(): m for m in db["catalog"]}
    links_added = 0
    newly_covered = set()

    for exact_key, sname, surl in EXACT_LINK_UPGRADES_W215:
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
        db["meta"]["version"] = "Wave 211-215 (2026-11-30)"

    with open(DB_PATH, "w", encoding="utf-8") as f:
        json.dump(db, f, ensure_ascii=False, indent=2)

    direct_total = sum(1 for m in db["catalog"] if len(m.get("stores") or []) > 0)
    print(f"Links added: {links_added} (newly covered: {len(newly_covered)} models: {sorted(newly_covered)})")
    print(f"Total catalog: {len(db['catalog'])}, direct RF models: {direct_total}")


if __name__ == "__main__":
    main()
