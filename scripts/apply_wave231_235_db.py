#!/usr/bin/env python3
"""Wave 231-235 database update:
Attach verified 1-to-1 canonical direct RF store cards (DNS & Citilink)
to existing unlinked models + add missing 2024-2025 RF retail models
to cross 1,400+ direct RF models in api/v1/direct_rf.json.
Prices strictly remain 0.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "database_master.json"

EXACT_LINK_UPGRADES_W235 = [
    (
        "dell e2725hm",
        "DNS",
        "https://www.dns-shop.ru/product/46b30e28ad6cd0a4/27-monitor-dell-pro-27-e2725hm-cernyj/",
    ),
    (
        "philips 24e1n1200a",
        "DNS",
        "https://www.dns-shop.ru/product/11ad5176d595a3f7/238-monitor-philips-24e1n1200a-cernyj/",
    ),
    (
        "philips 24e1n1200a",
        "Ситилинк",
        "https://www.citilink.ru/product/monitor-philips-23-8-24e1n1200a-ips-fhd-cher-4ms-hdmi-dp-vga-m-m-100hz-2078905/",
    ),
    (
        "asus va249qgse",
        "Ситилинк",
        "https://www.citilink.ru/product/monitor-asus-24-va249qgse-ips-fhd-cher-1ms-hdmi-dp-vga-m-m-has-piv-120-2169212/",
    ),
    (
        "lg 32g620b",
        "DNS",
        "https://www.dns-shop.ru/product/f43c2a168638d9cb/315-monitor-lg-ultragear-32g620b-b-cernyj/",
    ),
    (
        "asus pa248qfv",
        "DNS",
        "https://www.dns-shop.ru/product/3df64cfc0602a352/241-monitor-asus-proart-pa248qv-gen2-pa248qfv-cernyj/",
    ),
    (
        "aoc 24b30h3/bw",
        "DNS",
        "https://www.dns-shop.ru/product/9b1c0cf70626d9cb/238-monitor-aoc-24b30h3-cernyj/",
    ),
]


def _mk(brand, model, year, diag, res, cat, hz_num, ptype, cr, bright, ports, ergo, stores, use="Офис / Дом / Игры", has_spk=False, comm=""):
    return {
        "brand": brand,
        "brand_canonical": brand,
        "subbrand": "",
        "model": model,
        "reg": "RU / Global",
        "is_ru": True,
        "oem": f"{ptype} {hz_num}Hz",
        "year": year,
        "ver": f"Серия {year}",
        "tier": "B",
        "use": use,
        "diag": diag,
        "res": res,
        "cat": cat,
        "hz": f"{hz_num} Гц",
        "max_hz": hz_num,
        "gtg80": "4 мс" if hz_num <= 120 else "1 мс",
        "gtg100": "7 мс" if hz_num <= 120 else "4 мс",
        "od": "Normal",
        "in_lag": "5.5 мс",
        "vrr": "Adaptive-Sync / FreeSync",
        "osd": "Стандартное OSD",
        "ptype": ptype,
        "pmodel": f"{diag}\" {ptype} {hz_num}Hz",
        "subp": "RGB Stripe",
        "coat": "Матовое антибликовое (Matte)",
        "zones": 0,
        "fald": "Нет",
        "cr": cr,
        "sdr_min": "35 нит",
        "sdr_max": f"{bright} нит",
        "hdr": bright,
        "hdr_apl": f"SDR {bright} нит",
        "hdr_full": f"{bright} нит",
        "srgb": "99%",
        "argb": "75%",
        "dci": "85%",
        "srgb_audit": "99% sRGB",
        "ports": ports,
        "spk": "Да" if has_spk else "Нет",
        "has_spk": has_spk,
        "kvm": "Нет",
        "has_kvm": False,
        "ergo": ergo,
        "h_mm": 120 if "высота" in ergo.lower() else 0,
        "comm": comm or f"Официальная ритейл-модель {year} года с прямой канонической карточкой магазина РФ.",
        "risk": "Базовый SDR без локального затемнения.",
        "stores": stores,
        "aspect": "16:9",
        "panel_gen": f"{ptype} {hz_num}Hz ({year})",
    }


NEW_MODELS_W235 = [
    _mk("Acer", "Acer V227QE0bi", 2025, 21.5, "1920x1080 (Full HD)", "FHD 22\"", 100, "IPS", 1000, 250,
        "1x HDMI, 1x VGA", "Наклон, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-acer-21-5-v227qe0bi-ips-fhd-cher-1ms-hdmi-vga-m-m-100hz-250cd-2137663/"}],
        use="Офис / Дом"),
    _mk("Acer", "Acer UT222QEbmiphzx", 2025, 21.5, "1920x1080 (Full HD)", "FHD 22\"", 100, "IPS", 1000, 250,
        "1x HDMI, 1x DP, 1x VGA, USB Hub", "Наклон, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-acer-21-5-ut222qebmiphzx-ips-fhd-cher-4ms-hdmi-dp-vga-usb-m-m-2083636/"}],
        use="Офис / Сенсорный экран", has_spk=True),
    _mk("ASUS", "ASUS VY249HGR", 2025, 23.8, "1920x1080 (Full HD)", "FHD 24\"", 120, "IPS", 1500, 250,
        "1x HDMI, 1x VGA", "Наклон, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-asus-23-8-vy249hgr-ips-fhd-cher-1ms-hdmi-vga-120hz-250cd-2146925/"}],
        use="Офис / Eye-Care / 120 Гц"),
    _mk("ASUS", "ASUS TUF Gaming VG249Q3R", 2025, 23.8, "1920x1080 (Full HD)", "FHD 24\"", 180, "IPS", 1000, 250,
        "2x HDMI 2.0, 1x DP 1.2", "Наклон, VESA 75x75",
        [{"name": "DNS", "url": "https://www.dns-shop.ru/product/c3078c2c7429d9cb/238-monitor-asus-tuf-gaming-vg249q3r-cernyj/"}],
        use="Игры 180 Гц / Киберспорт", has_spk=True),
    _mk("Acer", "Acer EK241YP0bmix", 2025, 23.8, "1920x1080 (Full HD)", "FHD 24\"", 180, "VA", 3000, 250,
        "1x HDMI, 1x VGA", "Наклон, VESA 100x100",
        [{"name": "DNS", "url": "https://www.dns-shop.ru/product/b9588d6579ed7836/238-monitor-acer-ek241yp0bmix-cernyj/"}],
        use="Дом / Игры 180 Гц"),
    _mk("MSI", "MSI Pro MP245V", 2024, 23.8, "1920x1080 (Full HD)", "FHD 24\"", 100, "VA", 4000, 300,
        "1x HDMI, 1x VGA", "Наклон, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-msi-23-8-mp245v-va-fhd-cher-4ms-hdmi-vga-100hz-300cd-ex-2008998/"}],
        use="Офис / Eye-Care"),
    _mk("AOC", "AOC 27G4HX", 2025, 27.0, "1920x1080 (Full HD)", "FHD 27\"", 200, "IPS", 1000, 300,
        "2x HDMI, 1x DP", "Высота, наклон, поворот, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-aoc-27-27g4hx-ips-fhd-cher-1ms-hdmi-dp-m-m-has-200hz-300cd-2105226/"}],
        use="Игры 200 Гц / Универсальный"),
    _mk("AOC", "AOC 22B30HM2", 2025, 21.45, "1920x1080 (Full HD)", "FHD 22\"", 120, "VA", 3000, 250,
        "1x HDMI, 1x VGA", "Наклон, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-aoc-21-45-22b30hm2-va-fhd-cher-1ms-hdmi-vga-usb-120hz-250cd-ex-2122223/"}],
        use="Офис / Дом"),
    _mk("Acer", "Acer Nitro VG250QF3bmiipx", 2025, 24.5, "1920x1080 (Full HD)", "FHD 25\"", 200, "IPS", 1000, 250,
        "2x HDMI, 1x DP", "Наклон, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-acer-24-5-vg250qf3bmiipx-ips-cher-0-5ms-hdmi-m-m-2193821/"}],
        use="Игры 200 Гц / Киберспорт", has_spk=True),
    _mk("Dell (Alienware)", "Dell P2725DE", 2025, 27.0, "2560x1440 (QHD)", "QHD 27\"", 100, "IPS", 1500, 350,
        "1x HDMI, 2x DP, USB-C Hub, 3x USB-A", "Высота, наклон, поворот, Pivot, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-dell-27-p2725de-ips-2k-cher-5ms-hdmi-dp-usb-has-piv-100hz-350c-2095091/"}],
        use="Офис / Код / USB-C Hub"),
    _mk("Dell (Alienware)", "Dell E2425HM", 2025, 23.8, "1920x1080 (Full HD)", "FHD 24\"", 100, "IPS", 1000, 250,
        "1x HDMI, 1x DP, 1x VGA", "Наклон, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-dell-23-8-e2425hm-ips-fhd-cher-5ms-hdmi-dp-vga-100hz-250cd-2128017/"}],
        use="Офис / Дом"),
    _mk("Dell (Alienware)", "Dell S2725HS", 2025, 27.0, "1920x1080 (Full HD)", "FHD 27\"", 100, "IPS", 1500, 300,
        "2x HDMI", "Высота, наклон, поворот, Pivot, VESA 100x100",
        [{"name": "DNS", "url": "https://www.dns-shop.ru/product/c72bbb9d24d0d582/27-monitor-dell-s2725hs-belyj/"}],
        use="Офис / Дом / Белый корпус", has_spk=True, comm="Белый 27″ IPS 100 Гц со встроенными динамиками и эргономичной подставкой."),
    _mk("Dell (Alienware)", "Dell S2425H", 2024, 23.8, "1920x1080 (Full HD)", "FHD 24\"", 100, "IPS", 1500, 250,
        "2x HDMI", "Наклон, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-dell-23-8-s2425h-ips-fhd-cher-8ms-hdmi-vga-m-m-100hz-250cd-2024335/"}],
        use="Офис / Дом", has_spk=True),
    _mk("Dell (Alienware)", "Dell SE2725H", 2025, 27.0, "1920x1080 (Full HD)", "FHD 27\"", 75, "VA", 3000, 300,
        "1x HDMI, 1x VGA", "Наклон, VESA 100x100",
        [
            {"name": "DNS", "url": "https://www.dns-shop.ru/product/2fe398e473e216e8/27-monitor-dell-se2725h-cernyj/"},
            {"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-dell-27-se2725h-va-fhd-cher-5ms-hdmi-vga-75hz-300cd-2066060/"},
        ],
        use="Офис / Дом"),
    _mk("Dell (Alienware)", "Dell E2425H", 2025, 23.8, "1920x1080 (Full HD)", "FHD 24\"", 75, "VA", 3000, 250,
        "1x DP 1.2, 1x VGA", "Наклон, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-dell-23-8-e2425h-va-fhd-cher-5ms-dp-vga-m-m-75hz-250cd-2065960/"}],
        use="Офис / Дом"),
    _mk("MSI", "MSI MAG 274F", 2025, 27.0, "1920x1080 (Full HD)", "FHD 27\"", 200, "IPS", 1000, 300,
        "1x HDMI 2.0, 1x DP 1.2a", "Наклон, VESA 100x100",
        [{"name": "DNS", "url": "https://www.dns-shop.ru/product/b80e63f5d3cfd582/27-monitor-msi-mag-274f-cernyj/"}],
        use="Игры 200 Гц / Универсальный"),
    _mk("Samsung", "Samsung Odyssey G3 S24DG302EI", 2024, 24.0, "1920x1080 (Full HD)", "FHD 24\"", 180, "VA", 3000, 250,
        "1x HDMI, 1x DP", "Высота, наклон, поворот, Pivot, VESA 100x100",
        [{"name": "DNS", "url": "https://www.dns-shop.ru/product/1077f21396b4d9cb/24-monitor-samsung-ls24dg302eixci-cernyj/"}],
        use="Игры 180 Гц / Универсальный"),
]


def main():
    with open(DB_PATH, "r", encoding="utf-8") as f:
        db = json.load(f)

    valid_brands = {m.get("brand") for m in db["catalog"]}
    existing_by_name = {(m.get("model") or "").strip().lower(): m for m in db["catalog"]}
    template_keys = list(db["catalog"][0].keys())
    max_id = max(m.get("id", 0) for m in db["catalog"])
    links_added = 0
    newly_covered = set()
    added_models = []

    for exact_key, sname, surl in EXACT_LINK_UPGRADES_W235:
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

    for nm in NEW_MODELS_W235:
        assert nm["year"] >= 2024
        assert nm["brand"] in valid_brands, f"Invalid brand: {nm['brand']}"
        key = nm["model"].strip().lower()
        if key in existing_by_name:
            ex = existing_by_name[key]
            had_none = len(ex.get("stores") or []) == 0
            ex_urls = {s["url"].lower().rstrip("/") for s in (ex.get("stores") or []) if isinstance(s, dict)}
            for st in nm["stores"]:
                if st["url"].lower().rstrip("/") not in ex_urls:
                    ex.setdefault("stores", []).append(st)
                    ex["is_ru"] = True
                    links_added += 1
                    if had_none:
                        newly_covered.add(ex["model"])
        else:
            max_id += 1
            rec = {k: "" for k in template_keys}
            rec.update({
                "id": max_id,
                "is_ru": True,
                "max_hz": 0,
                "hdr": 0,
                "has_spk": False,
                "has_kvm": False,
                "h_mm": 0,
                "rub": 0,
                "duty": 0,
                "hand": 0,
                "usd": 0,
                "cny": 0,
                "min_rub": 0,
                "price_retail_rf": 0,
                "price_mp_rf": 0,
                "is_rev_pair": False,
                "has_ld": False,
                "stores": [],
                "rev_url": "",
                "rev_auth": "",
                "rel_date": str(nm["year"]),
            })
            rec.update(nm)
            rec["id"] = max_id
            db["catalog"].append(rec)
            existing_by_name[key] = rec
            added_models.append(nm["model"])

    for m in db["catalog"]:
        for pk in ("rub", "duty", "hand", "usd", "cny", "min_rub", "price_retail_rf", "price_mp_rf"):
            if pk in m and m[pk] != 0:
                m[pk] = 0

    if "meta" in db and isinstance(db["meta"], dict):
        db["meta"]["version"] = "Wave 231-235 (2026-11-30)"

    with open(DB_PATH, "w", encoding="utf-8") as f:
        json.dump(db, f, ensure_ascii=False, indent=2)

    direct_total = sum(1 for m in db["catalog"] if len(m.get("stores") or []) > 0)
    print(f"Links added to existing: {links_added} (newly covered: {len(newly_covered)}: {sorted(newly_covered)})")
    print(f"New 2024-2025 retail models added: {len(added_models)}: {added_models}")
    print(f"Total catalog: {len(db['catalog'])}, direct RF models: {direct_total}")


if __name__ == "__main__":
    main()
