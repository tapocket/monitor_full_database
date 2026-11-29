#!/usr/bin/env python3
"""Wave 126-130 database update:
1. Zero out all prices, duties, norms, minimums, and clear price_history JSONL.
2. Strict store-link audit across catalog, market_rf, and flagships:
   - Remove all search/category URLs.
   - Canonicalize DNS/Citilink/Market subpage URLs to direct product pages.
   - Remove all verified wrong-model / sibling-model / generic-slug URLs.
3. Add verified 2025-2026 models (year >= 2024, 0 obsolete) with direct Citilink URLs and 0 prices.
4. Enrich top 2024-2026 OLED / Mini-LED cards with verified RTINGS & TFTCentral review URLs.
"""
import json
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "database_master.json"
PH_FILE = ROOT / "data" / "price_history" / "2026-11.jsonl"

# Curated set of (catalog_id, url_substring_to_remove) for confirmed wrong-model / generic-slug links
WRONG_MODEL_REMOVALS = {
    (8, "xg259qns"),
    (17, "xg27acdms"),
    (64, "va249qgs-w"),
    (93, "pa32ucdm"),
    (95, "xg27aqdmg"),
    (97, "xg27aqdmg"),
    (116, "vg27aq3a"),
    (150, "vg259q"),
    (174, "vg259q"),
    (188, "271qpx"),
    (223, "mag274qrfw"),
    (293, "msi-27-monitor-chernyy-1444509330"),
    (298, "mpg-321urxw"),
    (305, "mag274qrf-qd"),
    (347, "s27fg812sixci"),
    (351, "s27fg502sixci"),
    (481, "27gs85q"),
    (555, "gs27qe"),
    (673, "titan-army-27-monitor-qd-oled-5k"),
    (716, "p2510g"),
    (735, "p27a6s"),
    (740, "p2718r2"),
    (743, "titan-army-34-monitor-chernyy"),
    (774, "innocn-49-monitor-2003007312617"),
    (781, "innocn-27-monitor-2003007312716"),
    (789, "innocn-27-0-monitor-2560x1440"),
    (791, "innocn-27-0-monitor-3840x2160"),
    (995, "s2725ds"),
    (1028, "benq-gw2490-cernyj"),
    (1054, "benq-gw2490-cernyj"),
    (1055, "benq-gw2490-cernyj"),
    (1062, "xl2546-zowie"),
    (1070, "mo27q28g"),
    (1077, "mo32u-cernyj"),
    (1090, "gs27fc-ips"),
    (1119, "27m2n5500-cernyj"),
    (1124, "34m2c8600"),
    (1131, "27m2n3500pf"),
    (1135, "27m2n3500pf"),
    (1146, "27m2n3500pf"),
    (1154, "27b2n3500j-"),
    (1166, "27m2n8500-qd-oled"),
    (1174, "27m2n3500pf"),
    (1175, "27m2n5500-cernyj"),
    (1176, "27m2n5500-cernyj"),
    (1177, "27m2n3500pf"),
    (1217, "27e2n1500-ips"),
    (1324, "xv270ubmiiprx"),
    (1349, "xv270bmiprx"),
    (1352, "xv270ubmiiprx"),
    (1360, "xv270bmiprx"),
    (1396, "ek271gbi"),
    (1466, "q27g4s-ips"),
    (1485, "cu34g4"),
    (1486, "q27g4z-ips"),
    (1521, "q27g42he"),
    (1523, "q27g42he"),
    (1642, "ag276qzd-cernyj"),
    (1658, "24g42e-cernyj"),
    (1663, "27g4x-cernyj"),
    (1670, "24g42e-cernyj"),
    (1671, "27g4x-cernyj"),
    (1681, "q27g42he"),
    (1683, "q27g4x-cernyj"),
    (1775, "24g4x-cernyj"),
    (1777, "24g4x"),
    (1778, "q27g2seu"),
    (1782, "24g2sp-cernyj"),
    (1783, "24g2sp-cernyj"),
    (2076, "aq27h1u-cernyj"),
    (2270, "aceline-gs-cq27n1s"),
    (2497, "xg259qns"),
    (2528, "27m2n5500-cernyj"),
    (2544, "redmi-g-pro-27u"),
    (2612, "cu34g2xp-bk"),
    (2649, "zq27f540e"),
    (2653, "27up850-w"),
    (2990, "kibersportivnyy-monitor-qd-oled"),
    (2993, "hkc-27-dyuymovyy-2k-240hz"),
    (3217, "mb24v15fs7"),
    (3384, "vision-s-ips-2k-bel"),
}

# Also remove wrong-model links from market_rf & flagships by model_name substring + url substring
WRONG_MODEL_BY_NAME = [
    ("DEXP GS DQ27N1S2", "aceline-gs-cq27n1s"),
    ("Philips Evnia 27M2N5500X", "27m2n5500-cernyj"),
    ("Xiaomi Redmi A27U Type-C 2027", "redmi-g-pro-27u"),
    ("GIGABYTE MO32U24", "mo32u-cernyj"),
]

SEARCH_CAT_PATTERNS = ("/search", "?q=", "?text=", "/category/")


def canonicalize_url(url: str) -> str:
    u = url.strip()
    # DNS subpages: /product/(opinion|analog|characteristics|driver|buy-together)/<hash>/<slug>/ -> /product/<hash>/<slug>/
    u = re.sub(
        r"(https?://(?:www\.)?dns-shop\.ru/product/)(?:opinion|analog|characteristics|driver|buy-together)/",
        r"\1",
        u,
        flags=re.IGNORECASE,
    )
    # Citilink subpages: /otzyvy/ or /properties/ or /overviews/
    u = re.sub(
        r"(https?://(?:www\.)?citilink\.ru/product/[^/?#]+/)(?:otzyvy|properties|overviews)/?$",
        r"\1",
        u,
        flags=re.IGNORECASE,
    )
    # Market /spec suffix
    u = re.sub(
        r"(https?://market\.yandex\.ru/card/[^/?#]+/\d+)/spec/?$",
        r"\1",
        u,
        flags=re.IGNORECASE,
    )
    return u


def clean_stores(stores, cat_id=None, model_name=""):
    if not isinstance(stores, list):
        return [], 0, 0, 0
    cleaned = []
    seen = set()
    rem_search_cat = 0
    rem_mismatch = 0
    canon_fixed = 0

    for st in stores:
        if not isinstance(st, dict):
            continue
        url = (st.get("url") or "").strip()
        name = (st.get("name") or "").strip()
        if not url:
            continue
        ul = url.lower()
        # 1. Remove search or category URLs
        if any(p in ul for p in SEARCH_CAT_PATTERNS) or name.lower().startswith("поиск "):
            rem_search_cat += 1
            continue
        # 2. Check wrong-model removals by cat_id
        bad_mismatch = False
        if cat_id is not None:
            for cid, sub in WRONG_MODEL_REMOVALS:
                if cid == cat_id and sub in ul:
                    bad_mismatch = True
                    break
        if not bad_mismatch and model_name:
            for msub, usub in WRONG_MODEL_BY_NAME:
                if msub.lower() in model_name.lower() and usub in ul:
                    bad_mismatch = True
                    break
        if bad_mismatch:
            rem_mismatch += 1
            continue
        # 3. Canonicalize subpage URLs
        new_url = canonicalize_url(url)
        if new_url != url:
            canon_fixed += 1
        key = new_url.lower().rstrip("/")
        if key in seen:
            continue
        seen.add(key)
        cleaned.append({"name": name, "url": new_url})

    return cleaned, rem_search_cat, rem_mismatch, canon_fixed


NEW_MODELS_2025_2026 = [
    {
        "brand": "ASUS",
        "brand_canonical": "ASUS",
        "subbrand": "ROG Swift",
        "model": "ASUS ROG Swift OLED PG34WCDN",
        "reg": "RU / Global",
        "is_ru": True,
        "oem": "Samsung Display QD-OLED",
        "year": 2026,
        "ver": "Новинка 2026",
        "tier": "S",
        "use": "Топ-игры / HDR / Ultrawide",
        "diag": "34\"",
        "res": "3440x1440 (UWQHD)",
        "cat": "Ultrawide 21:9",
        "hz": "360 Гц",
        "max_hz": 360,
        "gtg80": "0.03 мс",
        "gtg100": "0.3 мс",
        "od": "Не требуется (OLED)",
        "in_lag": "1.2 мс",
        "vrr": "FreeSync Premium Pro / G-SYNC Comp.",
        "osd": "ASUS DisplayWidget Center",
        "ptype": "QD-OLED",
        "pmodel": "Samsung 34\" QD-OLED 360Hz",
        "subp": "Треугольный RGB (QD-OLED)",
        "coat": "Матовое антибликовое (Matte)",
        "zones": "Самоизлучающие пиксели (4 953 600)",
        "fald": "Пиксельное (OLED)",
        "cr": "1 500 000:1 (∞:1)",
        "sdr_min": "30 нит",
        "sdr_max": "250 нит",
        "hdr": 1300,
        "hdr_apl": "1300 / 450 / 250 нит",
        "hdr_full": "250 нит",
        "srgb": "100%",
        "argb": "97%",
        "dci": "99%",
        "srgb_audit": "ΔE < 2 (заводская калибровка)",
        "ports": "1x DisplayPort, 2x HDMI 2.1, 3x USB-A, 3.5 мм",
        "spk": "Нет встроенных колонок (3.5 мм выход)",
        "has_spk": False,
        "kvm": "Есть (KVM + USB-хаб)",
        "has_kvm": True,
        "ergo": "Высота, наклон, поворот, VESA 100x100",
        "h_mm": 110,
        "comm": "34″ изогнутый UWQHD QD-OLED 360 Гц с пиковой яркостью 1300 нит и встроенным БП.",
        "risk": "Риск выгорания OLED при длительной статике; особенности шрифтов QD-OLED.",
        "stores": [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-asus-34-pg34wcdn-qd-oled-2k-cher-hdmi-dp-usb-has-piv-360hz-130-2173199/"}],
        "aspect": "21:9",
        "panel_gen": "QD-OLED 360Hz (2026)",
    },
    {
        "brand": "MSI",
        "brand_canonical": "MSI",
        "subbrand": "MAG",
        "model": "MSI MAG 272QP QD-OLED X24",
        "reg": "RU / Global",
        "is_ru": True,
        "oem": "Samsung Display QD-OLED",
        "year": 2025,
        "ver": "Серия 2025",
        "tier": "S",
        "use": "Игры / Киберспорт / HDR",
        "diag": "26.5\"",
        "res": "2560x1440 (QHD)",
        "cat": "QHD 27\"",
        "hz": "240 Гц",
        "max_hz": 240,
        "gtg80": "0.03 мс",
        "gtg100": "0.3 мс",
        "od": "Не требуется (OLED)",
        "in_lag": "1.5 мс",
        "vrr": "Adaptive-Sync (FreeSync / G-SYNC Comp.)",
        "osd": "MSI OLED Care 2.0",
        "ptype": "QD-OLED",
        "pmodel": "Samsung 26.5\" QD-OLED 240Hz",
        "subp": "Треугольный RGB (QD-OLED)",
        "coat": "Полуглянцевое (Semi-Glossy QD-OLED)",
        "zones": "Самоизлучающие пиксели (3 686 400)",
        "fald": "Пиксельное (OLED)",
        "cr": "1 500 000:1 (∞:1)",
        "sdr_min": "30 нит",
        "sdr_max": "250 нит",
        "hdr": 1000,
        "hdr_apl": "1000 / 450 / 250 нит",
        "hdr_full": "250 нит",
        "srgb": "100%",
        "argb": "97%",
        "dci": "99%",
        "srgb_audit": "ΔE ≤ 2",
        "ports": "1x DisplayPort 1.4a, 2x HDMI 2.1, 3.5 мм",
        "spk": "Нет встроенных колонок",
        "has_spk": False,
        "kvm": "Нет",
        "has_kvm": False,
        "ergo": "Высота, наклон, поворот, Pivot, VESA 100x100",
        "h_mm": 110,
        "comm": "Доступная 26.5″ QHD QD-OLED модель MSI 2025 года на 240 Гц со встроенным БП.",
        "risk": "Риск выгорания OLED при длительной статике.",
        "stores": [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-msi-26-5-272qp-qd-oled-x24-oled-quad-2k-1440p-cher-hdmi-dp-usb-2185521/"}],
        "aspect": "16:9",
        "panel_gen": "QD-OLED Gen 3 (240Hz)",
    },
    {
        "brand": "Dahua",
        "brand_canonical": "Dahua",
        "subbrand": "",
        "model": "Dahua DHI-LM27-GO34A",
        "reg": "RU / Global",
        "is_ru": True,
        "oem": "Samsung Display QD-OLED",
        "year": 2025,
        "ver": "Серия 2025",
        "tier": "A",
        "use": "Игры / HDR / Универсальный",
        "diag": "26.5\"",
        "res": "2560x1440 (QHD)",
        "cat": "QHD 27\"",
        "hz": "240 Гц",
        "max_hz": 240,
        "gtg80": "0.03 мс",
        "gtg100": "0.3 мс",
        "od": "Не требуется (OLED)",
        "in_lag": "2.0 мс",
        "vrr": "Adaptive-Sync",
        "osd": "Джойстик OSD",
        "ptype": "QD-OLED",
        "pmodel": "Samsung 26.5\" QD-OLED 240Hz",
        "subp": "Треугольный RGB (QD-OLED)",
        "coat": "Полуглянцевое (Semi-Glossy QD-OLED)",
        "zones": "Самоизлучающие пиксели (3 686 400)",
        "fald": "Пиксельное (OLED)",
        "cr": "1 500 000:1 (∞:1)",
        "sdr_min": "30 нит",
        "sdr_max": "250 нит",
        "hdr": 1000,
        "hdr_apl": "1000 / 450 / 250 нит",
        "hdr_full": "250 нит",
        "srgb": "100%",
        "argb": "95%",
        "dci": "99%",
        "srgb_audit": "ΔE < 2",
        "ports": "1x DisplayPort 1.4, 2x HDMI 2.1, 3.5 мм",
        "spk": "Встроенные динамики",
        "has_spk": True,
        "kvm": "Нет",
        "has_kvm": False,
        "ergo": "Высота, наклон, поворот, VESA 100x100",
        "h_mm": 110,
        "comm": "26.5″ QHD QD-OLED 240 Гц с откликом 0.03 мс GtG и официальной розничной карточкой РФ.",
        "risk": "Риск выгорания OLED при длительной статике.",
        "stores": [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-dahua-26-5-dhi-lm27-go34a-qd-oled-2k-cher-0-03ms-hdmi-dp-m-m-h-2138673/"}],
        "aspect": "16:9",
        "panel_gen": "QD-OLED 240Hz",
    },
    {
        "brand": "GIGABYTE",
        "brand_canonical": "GIGABYTE",
        "subbrand": "",
        "model": "GIGABYTE GO27Q24",
        "reg": "RU / Global",
        "is_ru": True,
        "oem": "Samsung Display QD-OLED",
        "year": 2026,
        "ver": "Новинка 2026",
        "tier": "S",
        "use": "Игры / Киберспорт / HDR",
        "diag": "26.5\"",
        "res": "2560x1440 (QHD)",
        "cat": "QHD 27\"",
        "hz": "240 Гц",
        "max_hz": 240,
        "gtg80": "0.03 мс",
        "gtg100": "0.3 мс",
        "od": "Не требуется (OLED)",
        "in_lag": "1.5 мс",
        "vrr": "FreeSync Premium Pro / G-SYNC Comp.",
        "osd": "GIGABYTE Control Center / OLED Care",
        "ptype": "QD-OLED",
        "pmodel": "Samsung 26.5\" QD-OLED 240Hz",
        "subp": "Треугольный RGB (QD-OLED)",
        "coat": "Полуглянцевое (Semi-Glossy QD-OLED)",
        "zones": "Самоизлучающие пиксели (3 686 400)",
        "fald": "Пиксельное (OLED)",
        "cr": "1 500 000:1 (∞:1)",
        "sdr_min": "30 нит",
        "sdr_max": "250 нит",
        "hdr": 1000,
        "hdr_apl": "1000 / 450 / 250 нит",
        "hdr_full": "250 нит",
        "srgb": "100%",
        "argb": "97%",
        "dci": "99%",
        "srgb_audit": "ΔE < 2",
        "ports": "1x DisplayPort 1.4, 2x HDMI 2.1, USB-хаб, 3.5 мм",
        "spk": "Встроенные динамики",
        "has_spk": True,
        "kvm": "Есть (KVM)",
        "has_kvm": True,
        "ergo": "Высота, наклон, поворот, Pivot, VESA 100x100",
        "h_mm": 130,
        "comm": "Новая 26.5″ QHD QD-OLED 240 Гц модель GIGABYTE 2026 года с динамиками и USB-хабом.",
        "risk": "Риск выгорания OLED при длительной статике.",
        "stores": [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-gigabyte-26-5-go27q24-qd-oled-quad-2k-1440p-cher-hdmi-dp-usb-m-2158690/"}],
        "aspect": "16:9",
        "panel_gen": "QD-OLED 240Hz (2026)",
    },
    {
        "brand": "GIGABYTE",
        "brand_canonical": "GIGABYTE",
        "subbrand": "",
        "model": "GIGABYTE M27Q2 QD ICE",
        "reg": "RU / Global",
        "is_ru": True,
        "oem": "IPS Quantum Dot",
        "year": 2025,
        "ver": "Серия 2025",
        "tier": "A",
        "use": "Игры / Работа / Белый сетап",
        "diag": "27\"",
        "res": "2560x1440 (QHD)",
        "cat": "QHD 27\"",
        "hz": "200 Гц",
        "max_hz": 200,
        "gtg80": "1 мс",
        "gtg100": "4.5 мс",
        "od": "Smart OD",
        "in_lag": "3.0 мс",
        "vrr": "FreeSync Premium / G-SYNC Comp.",
        "osd": "GIGABYTE Control Center + KVM",
        "ptype": "IPS",
        "pmodel": "27\" QHD Fast IPS QD 200Hz",
        "subp": "RGB Stripe (чёткий текст)",
        "coat": "Матовое антибликовое (Matte)",
        "zones": "Нет (Edge-lit)",
        "fald": "Нет",
        "cr": "1000:1",
        "sdr_min": "50 нит",
        "sdr_max": "350 нит",
        "hdr": 400,
        "hdr_apl": "400 нит (DisplayHDR 400)",
        "hdr_full": "350 нит",
        "srgb": "100%",
        "argb": "95%",
        "dci": "95%",
        "srgb_audit": "Режим sRGB",
        "ports": "1x DisplayPort 1.4, 2x HDMI 2.0, USB-C, USB-хаб, 3.5 мм",
        "spk": "Нет встроенных колонок",
        "has_spk": False,
        "kvm": "Есть (KVM)",
        "has_kvm": True,
        "ergo": "Высота, наклон, поворот, Pivot, VESA 100x100",
        "h_mm": 130,
        "comm": "Белая версия QHD Fast IPS Quantum Dot 200 Гц с эргономичной подставкой и KVM.",
        "risk": "Нет локального затемнения — базовый HDR400.",
        "stores": [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-gigabyte-27-m27q2-qd-ice-ips-2k-bel-hdmi-dp-usb-has-piv-200hz-2158682/"}],
        "aspect": "16:9",
        "panel_gen": "Fast IPS QD 200Hz",
    },
    {
        "brand": "Lenovo (Legion / Lecoo)",
        "brand_canonical": "Lenovo (Legion / Lecoo)",
        "subbrand": "ThinkVision",
        "model": "Lenovo ThinkVision T27q-40",
        "reg": "RU / Global",
        "is_ru": True,
        "oem": "IPS (120Hz Office)",
        "year": 2025,
        "ver": "Серия 2025",
        "tier": "A",
        "use": "Работа / Офис / Код",
        "diag": "27\"",
        "res": "2560x1440 (QHD)",
        "cat": "QHD 27\"",
        "hz": "120 Гц",
        "max_hz": 120,
        "gtg80": "4 мс",
        "gtg100": "6 мс",
        "od": "Standard",
        "in_lag": "6.0 мс",
        "vrr": "Adaptive-Sync (48–120 Гц)",
        "osd": "Lenovo Accessories & Display Manager",
        "ptype": "IPS",
        "pmodel": "27\" QHD IPS 120Hz",
        "subp": "RGB Stripe (чёткий текст)",
        "coat": "Матовое антибликовое (Matte)",
        "zones": "Нет (Edge-lit)",
        "fald": "Нет",
        "cr": "1500:1",
        "sdr_min": "40 нит",
        "sdr_max": "350 нит",
        "hdr": 350,
        "hdr_apl": "SDR 350 нит",
        "hdr_full": "350 нит",
        "srgb": "99%",
        "argb": "80%",
        "dci": "85%",
        "srgb_audit": "99% sRGB / 99% BT.709",
        "ports": "1x HDMI 2.1, 1x DisplayPort 1.4, USB-C PD 15W, USB-хаб",
        "spk": "Нет встроенных колонок",
        "has_spk": False,
        "kvm": "Нет",
        "has_kvm": False,
        "ergo": "Высота, наклон, поворот, Pivot, VESA 100x100",
        "h_mm": 155,
        "comm": "Обновлённый корпоративный QHD IPS 120 Гц с повышенным контрастом 1500:1 и эргономикой 155 мм.",
        "risk": "USB-C PD ограничен 15 Вт (не заряжает мощные ноутбуки).",
        "stores": [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-lenovo-27-t27q-40-ips-2k-cher-4ms-hdmi-dp-usb-has-piv-120hz-35-2102532/"}],
        "aspect": "16:9",
        "panel_gen": "IPS 120Hz 1500:1",
    },
    {
        "brand": "Lenovo (Legion / Lecoo)",
        "brand_canonical": "Lenovo (Legion / Lecoo)",
        "subbrand": "ThinkVision",
        "model": "Lenovo ThinkVision P27qd-40",
        "reg": "RU / Global",
        "is_ru": True,
        "oem": "IPS (120Hz Pro Dock)",
        "year": 2025,
        "ver": "Серия 2025",
        "tier": "A",
        "use": "Работа / MacBook / Док-станция",
        "diag": "27\"",
        "res": "2560x1440 (QHD)",
        "cat": "QHD 27\"",
        "hz": "120 Гц",
        "max_hz": 120,
        "gtg80": "4 мс",
        "gtg100": "6 мс",
        "od": "Standard",
        "in_lag": "6.0 мс",
        "vrr": "Adaptive-Sync (48–120 Гц)",
        "osd": "Lenovo Accessories & Display Manager",
        "ptype": "IPS",
        "pmodel": "27\" QHD IPS 120Hz",
        "subp": "RGB Stripe (чёткий текст)",
        "coat": "Матовое антибликовое (Matte)",
        "zones": "Нет (Edge-lit)",
        "fald": "Нет",
        "cr": "1500:1",
        "sdr_min": "40 нит",
        "sdr_max": "350 нит",
        "hdr": 350,
        "hdr_apl": "SDR 350 нит",
        "hdr_full": "350 нит",
        "srgb": "99%",
        "argb": "85%",
        "dci": "98%",
        "srgb_audit": "ΔE < 2 (заводская калибровка)",
        "ports": "1x HDMI 2.1, 1x DP 1.4, DP-Out, USB-C PD 100W, RJ-45 LAN, USB-хаб",
        "spk": "Нет встроенных колонок",
        "has_spk": False,
        "kvm": "Есть (eKVM)",
        "has_kvm": True,
        "ergo": "Высота, наклон, поворот, Pivot, VESA 100x100",
        "h_mm": 155,
        "comm": "Профессиональный QHD 120 Гц монитор-док с USB-C PD 100 Вт, RJ-45, Daisy Chain и заводской калибровкой.",
        "risk": "Не предназначен для HDR-контента (нет FALD).",
        "stores": [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-lenovo-27-p27qd-40-ips-qhd-cher-4ms-hdmi-dp-usb-has-piv-120hz-2150298/"}],
        "aspect": "16:9",
        "panel_gen": "IPS 120Hz 1500:1",
    },
    {
        "brand": "Acer",
        "brand_canonical": "Acer",
        "subbrand": "Nitro",
        "model": "Acer Nitro VG270KV4bmiipx",
        "reg": "RU / Global",
        "is_ru": True,
        "oem": "IPS 4K 160Hz",
        "year": 2025,
        "ver": "Серия 2025",
        "tier": "A",
        "use": "Игры 4K / Работа / Универсальный",
        "diag": "27\"",
        "res": "3840x2160 (4K UHD)",
        "cat": "4K 27\"",
        "hz": "160 Гц",
        "max_hz": 160,
        "gtg80": "1 мс",
        "gtg100": "5 мс",
        "od": "Normal",
        "in_lag": "4.0 мс",
        "vrr": "FreeSync Premium / Adaptive-Sync",
        "osd": "Acer Display Widget",
        "ptype": "IPS",
        "pmodel": "27\" 4K IPS 160Hz",
        "subp": "RGB Stripe (чёткий текст)",
        "coat": "Матовое антибликовое (Matte)",
        "zones": "Нет (Edge-lit)",
        "fald": "Нет",
        "cr": "1000:1",
        "sdr_min": "45 нит",
        "sdr_max": "250 нит",
        "hdr": 250,
        "hdr_apl": "SDR 250 нит",
        "hdr_full": "250 нит",
        "srgb": "99%",
        "argb": "80%",
        "dci": "90%",
        "srgb_audit": "99% sRGB",
        "ports": "2x HDMI 2.1, 1x DisplayPort 1.4, 3.5 мм",
        "spk": "Встроенные динамики 2x2 Вт",
        "has_spk": True,
        "kvm": "Нет",
        "has_kvm": False,
        "ergo": "Наклон, VESA 100x100",
        "h_mm": 0,
        "comm": "Бюджетный 27″ 4K IPS 160 Гц монитор 2025 года со встроенными динамиками.",
        "risk": "Невысокая яркость 250 нит и базовая подставка без регулировки высоты.",
        "stores": [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-acer-27-vg270kv4bmiipx-ips-cher-1ms-hdmi-dp-m-m-160hz-250cd-2117971/"}],
        "aspect": "16:9",
        "panel_gen": "Fast IPS 4K 160Hz",
    },
]

# Verified RTINGS & TFTCentral review enrichments (model substring match -> (rev_auth, rev_url))
VERIFIED_REVIEWS = [
    ("FO32U2P", "RTINGS", "https://www.rtings.com/monitor/reviews/gigabyte/aorus-fo32u2p"),
    ("MPG 321URX", "RTINGS", "https://www.rtings.com/monitor/reviews/msi/mpg-321urx-qd-oled"),
    ("MPG 271QRX", "RTINGS", "https://www.rtings.com/monitor/reviews/msi/mpg-271qrx-qd-oled"),
    ("PG32UCDM", "RTINGS", "https://www.rtings.com/monitor/reviews/asus/rog-swift-oled-pg32ucdm"),
    ("PG27UCDM", "RTINGS", "https://www.rtings.com/monitor/reviews/asus/rog-swift-oled-pg27ucdm"),
    ("XG32UCWMG", "RTINGS", "https://www.rtings.com/monitor/reviews/asus/rog-strix-oled-xg32ucwmg"),
    ("PG32UCWM", "RTINGS", "https://www.rtings.com/monitor/reviews/asus/rog-swift-oled-pg32ucwm"),
    ("PG27UCWM", "RTINGS", "https://www.rtings.com/monitor/reviews/asus/rog-swift-oled-pg27ucwm"),
    ("XG32UQWMS", "RTINGS", "https://www.rtings.com/monitor/reviews/asus/rog-strix-oled-xg32uqwms"),
    ("XG27AQDMGR", "TFTCentral", "https://tftcentral.co.uk/reviews/asus-rog-strix-xg27aqdmg-gen-2"),
    ("XG27AQWMG", "TFTCentral", "https://tftcentral.co.uk/reviews/asus-rog-strix-xg27aqwmg"),
    ("MO27Q28G", "TFTCentral", "https://tftcentral.co.uk/reviews/gigabyte-mo27q28g"),
    ("45GX950A", "TFTCentral", "https://tftcentral.co.uk/reviews/lg-ultragear-45gx950a"),
    ("32R84", "RTINGS", "https://www.rtings.com/monitor/reviews/tcl/32r84"),
    ("XV275K P3", "RTINGS", "https://www.rtings.com/monitor/reviews/acer/nitro-xv275k-p3biipruzx"),
]


def main():
    with open(DB_PATH, "r", encoding="utf-8") as f:
        db = json.load(f)

    # 1. Zero ALL prices across catalog, market_rf, flagships
    zeroed_cat = 0
    for m in db["catalog"]:
        if any((m.get(k) or 0) != 0 for k in ("rub", "duty", "hand", "usd", "cny", "price_retail_rf", "price_mp_rf", "min_rub")):
            zeroed_cat += 1
        m["rub"] = 0
        m["duty"] = 0
        m["hand"] = 0
        m["usd"] = 0
        m["cny"] = 0
        m["price_retail_rf"] = 0
        m["price_mp_rf"] = 0
        m["min_rub"] = 0

    for item in db.get("market_rf", []):
        item["rub"] = 0
        item["duty"] = 0
        item["hand"] = 0
        item["min_rub"] = 0

    for item in db.get("flagships", []):
        item["rub"] = 0
        item["usd"] = 0

    # Clear price_history JSONL
    if PH_FILE.exists():
        PH_FILE.write_text("", encoding="utf-8")

    # 2. Clean ALL store links across catalog, market_rf, flagships
    stats = {"cat_sc": 0, "cat_mis": 0, "cat_canon": 0, "rf_sc": 0, "rf_mis": 0, "rf_canon": 0, "fl_sc": 0, "fl_mis": 0, "fl_canon": 0}
    for m in db["catalog"]:
        cleaned, sc, mis, can = clean_stores(m.get("stores"), cat_id=m.get("id"), model_name=m.get("model", ""))
        m["stores"] = cleaned
        stats["cat_sc"] += sc
        stats["cat_mis"] += mis
        stats["cat_canon"] += can

    for item in db.get("market_rf", []):
        cleaned, sc, mis, can = clean_stores(item.get("stores"), cat_id=item.get("cat_id"), model_name=item.get("model", ""))
        item["stores"] = cleaned
        stats["rf_sc"] += sc
        stats["rf_mis"] += mis
        stats["rf_canon"] += can

    for item in db.get("flagships", []):
        cleaned, sc, mis, can = clean_stores(item.get("stores"), cat_id=item.get("cat_id"), model_name=item.get("model", ""))
        item["stores"] = cleaned
        stats["fl_sc"] += sc
        stats["fl_mis"] += mis
        stats["fl_canon"] += can

    # 3. Add / upgrade verified 2025-2026 models (zero prices, exact canonical direct URLs)
    existing_models = {(m.get("model") or "").strip().lower(): m for m in db["catalog"]}
    template_keys = list(db["catalog"][0].keys())
    max_id = max(m.get("id", 0) for m in db["catalog"])
    added = []
    upgraded = []

    for nm in NEW_MODELS_2025_2026:
        assert nm["year"] >= 2024, f"Obsolete model blocked: {nm['model']}"
        key = nm["model"].strip().lower()
        # Check if an existing model has the exact same primary code
        if key in existing_models:
            ex = existing_models[key]
            ex_urls = {s["url"].lower().rstrip("/") for s in (ex.get("stores") or []) if isinstance(s, dict)}
            for st in nm["stores"]:
                if st["url"].lower().rstrip("/") not in ex_urls:
                    ex.setdefault("stores", []).append(st)
                    upgraded.append(nm["model"])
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
            rec["has_ld"] = ("OLED" in rec["ptype"]) or ("Mini-LED" in rec["ptype"])
            db["catalog"].append(rec)
            existing_models[key] = rec
            added.append(nm["model"])

    # 4. Enrich verified RTINGS / TFTCentral review links on matching 2024-2026 models
    reviews_enriched = 0
    for m in db["catalog"]:
        if (m.get("year") or 0) < 2024:
            continue
        mname = (m.get("model") or "").upper()
        cur_rev = (m.get("rev_url") or "").strip()
        # Only fill if empty or not already RTINGS/TFTCentral
        if cur_rev and ("rtings.com" in cur_rev.lower() or "tftcentral.co.uk" in cur_rev.lower()):
            continue
        for token, auth, rurl in VERIFIED_REVIEWS:
            if token.upper() in mname:
                # avoid false match like MO27Q28GR matching MO27Q28G
                if token == "MO27Q28G" and "MO27Q28GR" in mname:
                    continue
                if token == "PG32UCDM" and "PG32UCDMR" in mname:
                    continue
                m["rev_auth"] = auth
                m["rev_url"] = rurl
                reviews_enriched += 1
                break

    # Update meta timestamp / wave note
    if "meta" in db and isinstance(db["meta"], dict):
        db["meta"]["version"] = "Wave 126-130 (2026-11-30)"
        db["meta"]["pricing_mode"] = "zeroed_awaiting_verified_prices"

    with open(DB_PATH, "w", encoding="utf-8") as f:
        json.dump(db, f, ensure_ascii=False, indent=2)

    print(f"Zeroed catalog prices: {zeroed_cat} models")
    print(f"Store link audit stats: {stats}")
    print(f"Added 2025-2026 models ({len(added)}): {added}")
    print(f"Upgraded existing models ({len(upgraded)}): {upgraded}")
    print(f"Reviews enriched (RTINGS/TFTCentral): {reviews_enriched}")
    print(f"New total catalog count: {len(db['catalog'])}")
    direct_rf = sum(1 for m in db["catalog"] if m.get("stores"))
    print(f"Catalog models with verified direct store links: {direct_rf}")


if __name__ == "__main__":
    main()
