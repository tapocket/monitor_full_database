#!/usr/bin/env python3
"""Wave 221-225 database update:
Attach 17 verified 1-to-1 canonical direct RF store cards (DNS & Citilink)
to 17 previously unlinked models in database_master.json.
Prices strictly remain 0.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "database_master.json"

EXACT_LINK_UPGRADES_W225 = [
    (
        "philips 279m1rv",
        "DNS",
        "https://www.dns-shop.ru/product/a2a97bb666dced20/monitor-philips-27-279m1rv00-144-hz-3840x2160-169-nano-ips-1-ms-gtg-450-cdm-hdmi-usb-type-c-65w/",
    ),
    (
        "acer xv240ypbmiiprx",
        "DNS",
        "https://www.dns-shop.ru/product/8d151a0c27ef3332/238-monitor-acer-nitro-xv240ypbmiiprx-cernyj/",
    ),
    (
        "acer vg240ym3bmiipx",
        "DNS",
        "https://www.dns-shop.ru/product/3302d503f250d9cb/238-monitor-acer-nitro-vg240ym3bmiipx-cernyj/",
    ),
    (
        "viewsonic vx2882-4kp",
        "DNS",
        "https://www.dns-shop.ru/product/e948966b9afff377/monitor-28-viewsonic-vx2882-4kp-150-gc-ips-3840x2160-2-x-2-vt-178178-amd-freesync-premium-10001-300-kdm-pivot-swivel-ha-displayport/",
    ),
    (
        "msi mag 274qrf",
        "DNS",
        "https://www.dns-shop.ru/product/fe9a7b597a2a2eb0/monitor-msi-27-optix-mag274qrf-165hz-2560x1440-ips-1msgtg-gsync-comp-2xhdmi-dp-usb-has-pivot/",
    ),
    (
        "msi mag245r2",
        "DNS",
        "https://www.dns-shop.ru/product/70354d621a33ed20/monitor-msi-238-mag245r2-170-hz-1920-x-1080-ips-1-ms-250-cdm-freesync-has-hdmi-dp/",
    ),
    (
        "benq zowie xl2566k",
        "DNS",
        "https://www.dns-shop.ru/product/f28463a6908b1e03/245-monitor-benq-xl2566k-cernyj/",
    ),
    (
        "aoc ag274uxp",
        "DNS",
        "https://www.dns-shop.ru/product/8e481f8315e3ed20/27-monitor-aoc-agon-pro-ag274uxp-cernyj/",
    ),
    (
        "aoc 24e3qaf",
        "Ситилинк",
        "https://www.citilink.ru/product/monitor-aoc-24e3qaf-24-chernyi-1978388/",
    ),
    (
        "aoc u27g3x",
        "DNS",
        "https://www.dns-shop.ru/product/684a058219a7d582/27-monitor-aoc-u27g3xbk-cernyj/",
    ),
    (
        "asus vg27aq1a",
        "DNS",
        "https://www.dns-shop.ru/product/252583655f0eed20/27-monitor-asus-tuf-gaming-vg27aq1a-cernyj/",
    ),
    (
        "asus tuf gaming vg27aql5a",
        "DNS",
        "https://www.dns-shop.ru/product/b127ae09802f216e/27-monitor-asus-tuf-gaming-vg27aql5a-cernyj/",
    ),
    (
        "asus tuf gaming vg249q5a",
        "Ситилинк",
        "https://www.citilink.ru/product/monitor-asus-23-8-vg249q5a-ips-fhd-cher-1ms-hdmi-dp-m-m-200hz-300cd-2141342/",
    ),
    (
        "asus rog strix xg27acmes",
        "DNS",
        "https://www.dns-shop.ru/product/fde579130e04d582/27-monitor-asus-rog-strix-xg27acmes-cernyj/",
    ),
    (
        "asus xg27aqv",
        "DNS",
        "https://www.dns-shop.ru/product/a0da4984f39eed20/27-monitor-asus-rog-strix-xg27aqv-cernyj/",
    ),
    (
        "asus xg27uqr",
        "DNS",
        "https://www.dns-shop.ru/product/4294e002435ced20/27-monitor-asus-rog-strix-xg27uqr-cernyj/",
    ),
    (
        "lg ultragear 27gs65f-b",
        "DNS",
        "https://www.dns-shop.ru/product/4dbda462199ed582/27-monitor-lg-ultragear-27gs65f-b-cernyj/",
    ),
]


def main():
    with open(DB_PATH, "r", encoding="utf-8") as f:
        db = json.load(f)

    existing_by_name = {(m.get("model") or "").strip().lower(): m for m in db["catalog"]}
    links_added = 0
    newly_covered = set()

    for exact_key, sname, surl in EXACT_LINK_UPGRADES_W225:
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
        db["meta"]["version"] = "Wave 221-225 (2026-11-30)"

    with open(DB_PATH, "w", encoding="utf-8") as f:
        json.dump(db, f, ensure_ascii=False, indent=2)

    direct_total = sum(1 for m in db["catalog"] if len(m.get("stores") or []) > 0)
    print(f"Links added: {links_added} (newly covered: {len(newly_covered)} models: {sorted(newly_covered)})")
    print(f"Total catalog: {len(db['catalog'])}, direct RF models: {direct_total}")


if __name__ == "__main__":
    main()
