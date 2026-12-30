#!/usr/bin/env python3
"""Wave 263-267 database update:
Attach verified 1-to-1 canonical Citilink product cards (new models + existing model enrichment / multi-store).
"""
import json
from pathlib import Path
from scripts.apply_wave231_235_db import _mk

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "database_master.json"

# Canonical 1-to-1 Citilink product cards verified in Wave 263-267
CANDIDATES_W267 = [
    _mk("MSI", "MSI MAG 322URDF E16", 2025, 31.5, "3840x2160 (4K UHD)", "4K 32\"", 160, "IPS", 1000, 400,
        "2x HDMI 2.1, 1x DP 1.4a, USB Hub", "Высота, наклон, поворот, Pivot, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-msi-31-5-322urdf-e16-ips-4k-cher-0-5ms-hdmi-dp-usb-has-piv-160-2176047/"}],
        use="4K Игры / Dual-Mode 320 Гц / Работа"),
    _mk("MSI", "MSI MAG 325CQRF QD", 2024, 31.5, "2560x1440 (QHD)", "QHD 32\"", 170, "VA (Rapid VA / QD)", 3500, 300,
        "2x HDMI 2.0b, 1x DP 1.2a, 1x USB-C (PD 15W), USB Hub", "Высота, наклон, VESA 100x100, изогнутый 1000R",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-msi-mag-325cqrf-qd-31-5-chernyi-9s6-3dc64t-009-1977727/"}],
        use="QHD Игры / Quantum Dot / Изогнутый"),
    _mk("Samsung", "Samsung U32J590UQMXUE", 2024, 31.5, "3840x2160 (4K UHD)", "4K 32\"", 60, "VA", 3000, 270,
        "2x HDMI (2.0 + 1.4), 1x DP 1.2", "Наклон, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-samsung-31-5-u32j590uqmxue-va-4k-t-ser-4ms-hdmi-dp-60hz-270cd-2147429/"}],
        use="4K Работа / Офис / Контрастный VA"),
    _mk("LG", "LG UltraFine 32UN880K-B", 2025, 31.5, "3840x2160 (4K UHD)", "4K 32\"", 60, "IPS", 1000, 380,
        "2x HDMI, 1x DP, 1x USB-C (PD 60W), 2x USB-A", "Ergo кронштейн, высота, наклон, поворот, Pivot, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-lg-31-5-32un880k-b-ips-4k-cher-5ms-hdmi-dp-usb-m-m-has-piv-60h-2117930/"}],
        use="4K Работа / MacBook / Ergo-кронштейн", has_spk=True),
    _mk("Dell (Alienware)", "Dell S2725QC", 2025, 27.0, "3840x2160 (4K UHD)", "4K 27\"", 120, "IPS", 1500, 350,
        "2x HDMI, 1x USB-C (PD 65W), USB Hub", "Высота, наклон, поворот, Pivot, VESA 100x100, белый корпус",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-dell-27-s2725qc-ips-4k-bel-4ms-hdmi-dp-usb-m-m-has-piv-120hz-3-2159714/"}],
        use="4K Работа / MacBook / Белый сетап / 120 Гц", has_spk=True),
    _mk("GIGABYTE", "GIGABYTE GS27QCA", 2025, 27.0, "2560x1440 (QHD)", "QHD 27\"", 180, "VA", 4000, 250,
        "2x HDMI 2.0, 1x DP 1.4", "Наклон, VESA 100x100, изогнутый 1500R",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-gigabyte-27-gs27qca-va-qhd-cher-1ms-hdmi-dp-180hz-250cd-in-cur-2178303/"}],
        use="QHD Игры / Изогнутый VA / 180 Гц"),
    _mk("Samsung", "Samsung Odyssey G5 LS27FG502EIXCI", 2025, 27.0, "2560x1440 (QHD)", "QHD 27\"", 180, "IPS", 1000, 300,
        "1x HDMI, 1x DP", "Высота, наклон, поворот, Pivot, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-samsung-27-s27fg502eixci-ips-4k-cher-1ms-hdmi-dp-has-piv-180hz-2152988/"}],
        use="QHD Игры / Fast IPS / 180 Гц / Pivot"),
    _mk("AOC", "AOC Q27G4XF", 2025, 27.0, "2560x1440 (QHD)", "QHD 27\"", 180, "IPS (Fast IPS)", 1000, 300,
        "1x HDMI 2.0, 1x DP 1.4", "Высота, наклон, поворот, Pivot, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-aoc-27-q27g4xf-fast-ips-2k-cher-0-5ms-hdmi-dp-has-piv-180hz-30-2135466/"}],
        use="QHD Игры / Fast IPS / 180 Гц / Pivot"),
    _mk("GIGABYTE", "GIGABYTE GS27QA", 2025, 27.0, "2560x1440 (QHD)", "QHD 27\"", 180, "IPS", 1000, 300,
        "2x HDMI 2.0, 1x DP 1.4", "Наклон, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-gigabyte-27-gs27qa-ips-qhd-cher-hdmi-dp-180hz-300cd-in-2104250/"}],
        use="QHD Игры / IPS / 180 Гц"),
    _mk("TCL", "TCL 27G64", 2025, 27.0, "2560x1440 (QHD)", "QHD 27\"", 180, "VA (HVA Mini-LED)", 4000, 600,
        "2x HDMI 2.1, 1x DP 1.4", "Высота, наклон, поворот, Pivot, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-tcl-27-27g64-va-qhd-cher-1ms-hdmi-dp-m-m-has-piv-180hz-600cd-2089871/"}],
        use="QHD Игры / Mini-LED / HDR", has_spk=True),
    _mk("GIGABYTE", "GIGABYTE M27QA", 2024, 27.0, "2560x1440 (QHD)", "QHD 27\"", 180, "IPS", 1000, 350,
        "2x HDMI 2.0, 1x DP 1.4, 1x USB-C, 2x USB-A, KVM", "Высота, наклон, VESA 100x100",
        [{"name": "Ситилинк", "url": "https://www.citilink.ru/product/monitor-gigabyte-27-m27qa-ips-2k-cher-0-5ms-hdmi-dp-usb-has-180hz-350c-2049204/"}],
        use="QHD Игры / Работа / KVM / USB-C"),
]


def main():
    db = json.loads(DB_PATH.read_text(encoding="utf-8"))
    cat = db["catalog"]
    by_model = {str(m.get("model") or "").strip().lower(): m for m in cat}
    all_urls = set()
    for m in cat:
        for st in (m.get("stores") or []):
            if isinstance(st, dict) and st.get("url"):
                all_urls.add(st["url"].strip().rstrip("/").lower())

    added_models = []
    enriched_models = []
    skipped_models = []

    for item in CANDIDATES_W267:
        url = item["stores"][0]["url"]
        url_norm = url.strip().rstrip("/").lower()
        key = item["model"].strip().lower()

        if key in by_model:
            existing = by_model[key]
            existing_urls = {str(s.get("url") or "").strip().rstrip("/").lower() for s in (existing.get("stores") or []) if isinstance(s, dict)}
            if url_norm not in existing_urls:
                existing.setdefault("stores", []).append(item["stores"][0])
                all_urls.add(url_norm)
                enriched_models.append((existing["model"], len(existing["stores"]), url))
            else:
                skipped_models.append((item["model"], "already has URL"))
        elif url_norm in all_urls:
            skipped_models.append((item["model"], "URL already used on another model"))
        else:
            cat.append(item)
            by_model[key] = item
            all_urls.add(url_norm)
            added_models.append((item["model"], url))

    DB_PATH.write_text(json.dumps(db, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wave 263-267 DB update done: +{len(added_models)} new models, +{len(enriched_models)} enriched, {len(skipped_models)} skipped")
    for name, u in added_models:
        print(f"  [NEW] {name} -> {u}")
    for name, cnt, u in enriched_models:
        print(f"  [ENRICHED stores={cnt}] {name} -> {u}")
    for name, reason in skipped_models:
        print(f"  [SKIP] {name}: {reason}")
    print(f"Total catalog: {len(cat)}")


if __name__ == "__main__":
    main()
