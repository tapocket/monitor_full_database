#!/usr/bin/env python3
"""Wave 226-230 database update:
Attach 22 verified 1-to-1 canonical direct RF store cards (DNS & Citilink)
to 16 previously unlinked models + 3 multi-store upgrades in database_master.json.
Prices strictly remain 0.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "database_master.json"

EXACT_LINK_UPGRADES_W230 = [
    (
        "samsung s27ag520pi",
        "DNS",
        "https://www.dns-shop.ru/product/1b4d4dbfade8ed20/27-monitor-samsung-odyssey-g5-g52a-s27ag520pi-cernyj/",
    ),
    (
        "samsung s27fg53",
        "DNS",
        "https://www.dns-shop.ru/product/ed581339539a6115/27-monitor-samsung-odyssey-g5-g53f-s27fg532ei-cernyj/",
    ),
    (
        "xiaomi mi 2k gaming monitor",
        "DNS",
        "https://www.dns-shop.ru/product/eda41d8300aad763/27-monitor-xiaomi-mi-2k-gaming-monitor-cernyj/",
    ),
    (
        "asus xg27aq-w",
        "DNS",
        "https://www.dns-shop.ru/product/4ea6127e5cb9ed20/27-monitor-asus-rog-strix-xg27aq-w-belyj/",
    ),
    (
        "asus pg27uqr",
        "DNS",
        "https://www.dns-shop.ru/product/f14dddccc401ed20/27-monitor-asus-rog-swift-pg27uqr-cernyj/",
    ),
    (
        "acer xv252qfbmiiprx",
        "DNS",
        "https://www.dns-shop.ru/product/8b93830dd3102ff2/245-monitor-acer-nitro-xv252qfbmiiprx-cernyj/",
    ),
    (
        "acer vg252qxbmiipx",
        "DNS",
        "https://www.dns-shop.ru/product/9b21eb0927e73332/245-monitor-acer-nitro-vg252qxbmiipx-cernyj/",
    ),
    (
        "gigabyte m27q2",
        "DNS",
        "https://www.dns-shop.ru/product/e07bc84574ead582/27-monitor-gigabyte-m27q2-cernyj/",
    ),
    (
        'huawei mateview se 23.8" 100hz standard edition',
        "Ситилинк",
        "https://www.citilink.ru/product/monitor-huawei-23-8-se-ssn-24bz-ips-fhd-cher-5ms-hdmi-vga-250cd-2111527/",
    ),
    (
        "sanc n50pro ii/m2442",
        "DNS",
        "https://www.dns-shop.ru/product/f6c2ef740e292885/238-monitor-sanc-m2442-cernyj/",
    ),
    (
        "dell p2425de",
        "Ситилинк",
        "https://www.citilink.ru/product/monitor-dell-24-p2425de-ips-wq-hd-2k-1440p-cher-5ms-hdmi-dp-usb-has-pi-2141252/",
    ),
    (
        "dell p2425d",
        "DNS",
        "https://www.dns-shop.ru/product/4ca505a357a4d9cb/238-monitor-dell-p2425d-cernyj/",
    ),
    (
        "dell p2425d",
        "Ситилинк",
        "https://www.citilink.ru/product/monitor-dell-24-p2425d-ips-wq-cher-5ms-hdmi-dp-usb-has-piv-100hz-350cd-2120073/",
    ),
    (
        "dell p2725d",
        "Ситилинк",
        "https://www.citilink.ru/product/monitor-dell-27-p2725d-ips-wq-cher-hdmi-dp-usb-has-piv-100hz-350cd-2120078/",
    ),
    (
        "dell p3225qe",
        "DNS",
        "https://www.dns-shop.ru/product/bda1b60a244521ce/315-monitor-dell-p3225qe-cernyj/",
    ),
    (
        "dell p3225qe",
        "Ситилинк",
        "https://www.citilink.ru/product/monitor-dell-31-5-p3225qe-ips-4k-cher-hdmi-dp-usb-has-piv-100hz-350cd-2120083/",
    ),
    (
        "dell p3425we",
        "Ситилинк",
        "https://www.citilink.ru/product/monitor-dell-34-1-p3425we-ips-wq-sereb-cher-hdmi-dp-usb-has-piv-100hz-2159722/",
    ),
    (
        "dell se2725hm",
        "DNS",
        "https://www.dns-shop.ru/product/6c5b19ca24cfd582/27-monitor-dell-se2725hm-cernyj/",
    ),
    # Multi-store upgrades for already-linked models
    (
        "dell p2425he",
        "DNS",
        "https://www.dns-shop.ru/product/3faaeb30bb30a5de/238-monitor-dell-p2425he-cernyj/",
    ),
    (
        "dell p2425he",
        "Ситилинк",
        "https://www.citilink.ru/product/monitor-dell-23-8-p2425he-ips-fhd-cher-5ms-hdmi-dp-usb-has-piv-100hz-2-2048999/",
    ),
    (
        "dell p2725he",
        "Ситилинк",
        "https://www.citilink.ru/product/monitor-dell-27-p2725he-ips-fhd-cher-5ms-hdmi-dp-usb-has-piv-100hz-300-2026383/",
    ),
    (
        "dell s2725ds",
        "Ситилинк",
        "https://www.citilink.ru/product/monitor-dell-27-s2725ds-ips-2k-cher-4ms-hdmi-dp-m-m-has-piv-100hz-350c-2019068/",
    ),
]


def main():
    with open(DB_PATH, "r", encoding="utf-8") as f:
        db = json.load(f)

    existing_by_name = {(m.get("model") or "").strip().lower(): m for m in db["catalog"]}
    links_added = 0
    newly_covered = set()

    for exact_key, sname, surl in EXACT_LINK_UPGRADES_W230:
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

    for m in db["catalog"]:
        for pk in ("rub", "duty", "hand", "usd", "cny", "min_rub", "price_retail_rf", "price_mp_rf"):
            if pk in m and m[pk] != 0:
                m[pk] = 0

    if "meta" in db and isinstance(db["meta"], dict):
        db["meta"]["version"] = "Wave 226-230 (2026-11-30)"

    with open(DB_PATH, "w", encoding="utf-8") as f:
        json.dump(db, f, ensure_ascii=False, indent=2)

    direct_total = sum(1 for m in db["catalog"] if len(m.get("stores") or []) > 0)
    multi_total = sum(1 for m in db["catalog"] if len(m.get("stores") or []) >= 2)
    print(f"Links added: {links_added} (newly covered: {len(newly_covered)} models: {sorted(newly_covered)})")
    print(f"Total catalog: {len(db['catalog'])}, direct RF models: {direct_total}, multi-store (2+): {multi_total}")


if __name__ == "__main__":
    main()
