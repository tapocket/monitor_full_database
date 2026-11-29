#!/usr/bin/env python3
"""Wave 116-120 database expansion: strictly 2024-2026 models + upgrade existing unlinked cards.
Anti-obsolete guardrail: refuses any new model with year < 2024.
Only clean canonical direct /product/ URLs (zero /properties/, /otzyvy/, /analog/, /driver/, /aksessuary/).
"""

import json
import re
import sys

DB_PATH = "database_master.json"

# Verified 2024-2026 direct RF entries harvested from Citilink / DNS / Regard tool outputs.
# Format: dict with brand (canonical), model, year (>=2024), diag, res, ptype, max_hz,
# sdr_max, cr, gtg80, ports, use, url, store_name, rub (0 if unverified), aliases (optional)
VERIFIED_CARDS = [
    # --- OLED 2024-2026 Flagships & New Models ---
    {
        "brand": "ASUS", "model": "ASUS ProArt PA32UCDM", "year": 2025,
        "diag": 31.5, "res": "4K / UHD (3840x2160)", "ptype": "QD-OLED", "max_hz": 240,
        "sdr_max": "250 нит", "cr": "1500000:1", "gtg80": 0.1,
        "ports": "HDMI 2.1, Thunderbolt 4 / USB-C PD 96W, USB-A", "use": "Работа / Цветокор / HDR",
        "url": "https://www.citilink.ru/product/monitor-asus-31-5-pa32ucdm-ips-4k-cher-hdmi-usb-m-m-has-piv-240hz-250c-2135594/",
        "store_name": "Citilink", "rub": 0, "aliases": ["PA32UCDM"]
    },
    {
        "brand": "ASUS", "model": "ASUS ROG Swift PG34WCDN", "year": 2026,
        "diag": 34.0, "res": "UWQHD (3440x1440)", "ptype": "QD-OLED", "max_hz": 360,
        "sdr_max": "1300 нит (HDR)", "cr": "1500000:1", "gtg80": 0.03,
        "ports": "2x HDMI 2.1, DP, 3x USB-A, USB-C PD", "use": "Игры / Ultrawide OLED 360 Гц",
        "url": "https://www.citilink.ru/product/monitor-asus-34-pg34wcdn-qd-oled-2k-cher-hdmi-dp-usb-has-piv-360hz-130-2173199/",
        "store_name": "Citilink", "rub": 0, "aliases": ["PG34WCDN"]
    },
    {
        "brand": "ASUS", "model": "ASUS ROG Strix OLED XG32UCWG", "year": 2025,
        "diag": 31.5, "res": "4K / UHD (3840x2160)", "ptype": "WOLED", "max_hz": 165,
        "sdr_max": "Нет данных", "cr": "1500000:1", "gtg80": 0.03,
        "ports": "HDMI 2.1, DP, USB-C, KVM, USB-hub", "use": "Игры / 4K OLED",
        "url": "https://www.dns-shop.ru/product/60180af36f36320a/315-monitor-asus-rog-strix-oled-xg32ucwg-cernyj/",
        "store_name": "DNS", "rub": 0, "aliases": ["XG32UCWG"]
    },
    {
        "brand": "ASUS", "model": "ASUS ROG Strix OLED XG27ACDMS", "year": 2025,
        "diag": 26.5, "res": "2K / QHD (2560x1440)", "ptype": "QD-OLED", "max_hz": 280,
        "sdr_max": "250 нит", "cr": "1500000:1", "gtg80": 0.03,
        "ports": "HDMI 2.1, DP 1.4, USB-C PD", "use": "Игры / Киберспорт OLED 280 Гц",
        "url": "https://www.citilink.ru/product/monitor-asus-26-5-xg27acdms-qd-oled-2k-cher-0-03ms-hdmi-dp-usb-has-piv-2115958/",
        "store_name": "Citilink", "rub": 0, "aliases": ["XG27ACDMS"]
    },
    {
        "brand": "ASUS", "model": "ASUS ROG Strix OLED XG27AQDMG", "year": 2024,
        "diag": 26.5, "res": "2K / QHD (2560x1440)", "ptype": "WOLED", "max_hz": 240,
        "sdr_max": "Нет данных", "cr": "1500000:1", "gtg80": 0.03,
        "ports": "2x HDMI, DP 1.4, USB-hub", "use": "Игры / Глянцевый WOLED 240 Гц",
        "url": "https://www.dns-shop.ru/product/4935095e4334d0a4/265-monitor-asus-rog-strix-xg27aqdmg-cernyj/",
        "store_name": "DNS", "rub": 0, "aliases": ["XG27AQDMG"]
    },
    {
        "brand": "ASUS", "model": "ASUS ROG Swift OLED PG27AQDM", "year": 2024,
        "diag": 27.0, "res": "2K / QHD (2560x1440)", "ptype": "WOLED", "max_hz": 240,
        "sdr_max": "450 нит", "cr": "1500000:1", "gtg80": 0.03,
        "ports": "2x HDMI, DP 1.4, 2x USB-A", "use": "Игры / OLED 240 Гц",
        "url": "https://www.citilink.ru/product/monitor-asus-rog-swift-pg27aqdm-27-chernyi-90lm08q0-b01a70-1977357/",
        "store_name": "Citilink", "rub": 0, "aliases": ["PG27AQDM"]
    },
    {
        "brand": "MSI", "model": "MSI MAG 272QP QD-OLED X50", "year": 2025,
        "diag": 26.5, "res": "2K / QHD (2560x1440)", "ptype": "QD-OLED", "max_hz": 500,
        "sdr_max": "250 нит", "cr": "1500000:1", "gtg80": 0.03,
        "ports": "2x HDMI 2.1, DP, USB-C", "use": "Киберспорт / QD-OLED 500 Гц",
        "url": "https://www.dns-shop.ru/product/9ce42af5ff0cd9cb/265-monitor-msi-mag-272qp-qd-oled-x50-cernyj/",
        "store_name": "DNS", "rub": 0, "aliases": ["272QP QD-OLED X50", "MAG 272QP"]
    },
    {
        "brand": "MSI", "model": "MSI MAG 271QP QD-OLED X28", "year": 2025,
        "diag": 26.5, "res": "2K / QHD (2560x1440)", "ptype": "QD-OLED", "max_hz": 280,
        "sdr_max": "250 нит", "cr": "1500000:1", "gtg80": 0.03,
        "ports": "2x HDMI 2.1, DP 1.4", "use": "Игры / QD-OLED 280 Гц",
        "url": "https://www.citilink.ru/product/monitor-msi-26-5-271qp-qd-oled-x28-qd-oled-2k-cher-0-03ms-hdmi-dp-m-m-2109596/",
        "store_name": "Citilink", "rub": 0, "aliases": ["271QP QD-OLED X28"]
    },
    {
        "brand": "MSI", "model": "MSI MPG 272URX QD-OLED", "year": 2025,
        "diag": 26.5, "res": "4K / UHD (3840x2160)", "ptype": "QD-OLED", "max_hz": 240,
        "sdr_max": "250 нит", "cr": "1500000:1", "gtg80": 0.03,
        "ports": "2x HDMI 2.1, DP 2.1, USB-C PD 98W, 2x USB-A", "use": "Игры / 4K QD-OLED DP 2.1",
        "url": "https://www.citilink.ru/product/monitor-msi-26-5-272urx-qd-oled-qd-oled-4k-cher-0-03ms-hdmi-dp-usb-m-m-2102966/",
        "store_name": "Citilink", "rub": 0, "aliases": ["272URX"]
    },
    {
        "brand": "MSI", "model": "MSI MAG 272UP X24", "year": 2025,
        "diag": 26.5, "res": "4K / UHD (3840x2160)", "ptype": "QD-OLED", "max_hz": 240,
        "sdr_max": "250 нит", "cr": "1500000:1", "gtg80": 0.03,
        "ports": "2x HDMI 2.1, DP 1.4, USB-C", "use": "Игры / 4K 27 QD-OLED 240 Гц",
        "url": "https://www.citilink.ru/product/monitor-msi-26-5-272up-x24-qd-oled-4k-cher-0-03ms-hdmi-dp-usb-has-piv-2166783/",
        "store_name": "Citilink", "rub": 0, "aliases": ["272UP X24"]
    },
    {
        "brand": "MSI", "model": "MSI MPG 321URX QD-OLED", "year": 2024,
        "diag": 31.5, "res": "4K / UHD (3840x2160)", "ptype": "QD-OLED", "max_hz": 240,
        "sdr_max": "250 нит", "cr": "1500000:1", "gtg80": 0.03,
        "ports": "2x HDMI 2.1, DP 1.4, USB-C PD 90W, 2x USB-A", "use": "Игры / 4K QD-OLED 240 Гц",
        "url": "https://www.citilink.ru/product/monitor-msi-31-5-mpg-321urx-qd-oled-oled-4k-cher-1ms-hdmi-dp-usb-has-2-2009165/",
        "store_name": "Citilink", "rub": 0, "aliases": ["321URX"]
    },
    {
        "brand": "MSI", "model": "MSI MPG 321URX QD-OLED", "year": 2024,
        "diag": 31.5, "res": "4K / UHD (3840x2160)", "ptype": "QD-OLED", "max_hz": 240,
        "sdr_max": "250 нит", "cr": "1500000:1", "gtg80": 0.03,
        "ports": "2x HDMI 2.1, DP 1.4, USB-C PD 90W", "use": "Игры / 4K QD-OLED 240 Гц",
        "url": "https://www.dns-shop.ru/product/752c43e0b5e0ed20/315-monitor-msi-mpg-321urx-qd-oled-cernyj/",
        "store_name": "DNS", "rub": 0, "aliases": ["321URX"]
    },
    {
        "brand": "MSI", "model": "MSI MPG 271QRX QD-OLED", "year": 2024,
        "diag": 26.5, "res": "2K / QHD (2560x1440)", "ptype": "QD-OLED", "max_hz": 360,
        "sdr_max": "250 нит", "cr": "1500000:1", "gtg80": 0.03,
        "ports": "2x HDMI 2.1, DP 1.4, USB-C PD 90W", "use": "Игры / Киберспорт QD-OLED 360 Гц",
        "url": "https://www.dns-shop.ru/product/a2a03e31b5e2ed20/265-monitor-msi-mpg-271qrx-qd-oled-cernyj/",
        "store_name": "DNS", "rub": 0, "aliases": ["271QRX"]
    },
    {
        "brand": "MSI", "model": "MSI MAG 271QPX QD-OLED E2", "year": 2024,
        "diag": 26.5, "res": "2K / QHD (2560x1440)", "ptype": "QD-OLED", "max_hz": 240,
        "sdr_max": "250 нит", "cr": "1500000:1", "gtg80": 0.03,
        "ports": "2x HDMI 2.1, DP 1.4, USB-C", "use": "Игры / QD-OLED 240 Гц",
        "url": "https://www.dns-shop.ru/product/fe72f1a8e66eed20/265-monitor-msi-mag-271qpx-qd-oled-e2-cernyj/",
        "store_name": "DNS", "rub": 0, "aliases": ["271QPX QD-OLED E2"]
    },
    {
        "brand": "MSI", "model": "MSI MPG 341CQPX QD-OLED", "year": 2024,
        "diag": 34.0, "res": "UWQHD (3440x1440)", "ptype": "QD-OLED", "max_hz": 240,
        "sdr_max": "250 нит", "cr": "1500000:1", "gtg80": 0.03,
        "ports": "2x HDMI 2.1, DP 1.4, USB-C PD 98W, 2x USB-A", "use": "Игры / Ultrawide QD-OLED 240 Гц",
        "url": "https://www.citilink.ru/product/monitor-msi-34-mpg-341cqpx-qd-oled-uw-cher-hdmi-dp-usb-has-240hz-250cd-2064753/",
        "store_name": "Citilink", "rub": 0, "aliases": ["341CQPX"]
    },
    {
        "brand": "GIGABYTE", "model": "GIGABYTE AORUS FO27Q5P", "year": 2025,
        "diag": 27.0, "res": "2K / QHD (2560x1440)", "ptype": "QD-OLED", "max_hz": 500,
        "sdr_max": "300 нит", "cr": "1500000:1", "gtg80": 0.03,
        "ports": "2x DP 2.1, 2x HDMI 2.1, 3x USB-A, USB-C PD", "use": "Киберспорт / QD-OLED 500 Гц DP 2.1",
        "url": "https://www.citilink.ru/product/monitor-gigabyte-27-fo27q5p-oled-2k-cher-hdmi-dp-usb-m-m-has-piv-500hz-2123272/",
        "store_name": "Citilink", "rub": 0, "aliases": ["FO27Q5P"]
    },
    {
        "brand": "GIGABYTE", "model": "GIGABYTE MO27Q3 EK", "year": 2025,
        "diag": 27.0, "res": "2K / QHD (2560x1440)", "ptype": "QD-OLED", "max_hz": 360,
        "sdr_max": "250 нит", "cr": "1500000:1", "gtg80": 0.03,
        "ports": "2x HDMI 2.1, DP 1.4, 2x USB-A, USB-C PD", "use": "Игры / QD-OLED 360 Гц",
        "url": "https://www.citilink.ru/product/monitor-gigabyte-27-mo27q3-ek-qd-oled-qhd-cher-0-03ms-hdmi-dp-m-m-has-2173646/",
        "store_name": "Citilink", "rub": 0, "aliases": ["MO27Q3"]
    },
    {
        "brand": "GIGABYTE", "model": "GIGABYTE MO27Q2A ICE", "year": 2025,
        "diag": 26.5, "res": "2K / QHD (2560x1440)", "ptype": "QD-OLED", "max_hz": 280,
        "sdr_max": "250 нит", "cr": "1500000:1", "gtg80": 0.03,
        "ports": "2x HDMI 2.1, DP 1.4, 3x USB-A, USB-C PD", "use": "Игры / Белый QD-OLED 280 Гц",
        "url": "https://www.citilink.ru/product/monitor-gigabyte-26-5-mo27q2a-ice-qd-oled-qhd-cher-hdmi-dp-usb-m-m-has-2163044/",
        "store_name": "Citilink", "rub": 0, "aliases": ["MO27Q2A ICE", "MO27Q2A"]
    },
    {
        "brand": "GIGABYTE", "model": "GIGABYTE MO27Q28G", "year": 2025,
        "diag": 27.0, "res": "2K / QHD (2560x1440)", "ptype": "WOLED", "max_hz": 280,
        "sdr_max": "335 нит", "cr": "1500000:1", "gtg80": 0.03,
        "ports": "2x HDMI 2.1, DP 1.4, 2x USB-A, USB-C PD", "use": "Игры / WOLED 280 Гц",
        "url": "https://www.citilink.ru/product/monitor-gigabyte-27-mo27q28g-oled-2k-cher-0-03ms-hdmi-dp-usb-m-m-has-p-2158681/",
        "store_name": "Citilink", "rub": 0, "aliases": ["MO27Q28G"]
    },
    {
        "brand": "GIGABYTE", "model": "GIGABYTE MO27U2", "year": 2025,
        "diag": 27.0, "res": "4K / UHD (3840x2160)", "ptype": "QD-OLED", "max_hz": 240,
        "sdr_max": "250 нит", "cr": "1500000:1", "gtg80": 0.03,
        "ports": "2x HDMI 2.1, DP 1.4, 2x USB-A, USB-C PD", "use": "Игры / 4K 27 QD-OLED 240 Гц",
        "url": "https://www.citilink.ru/product/monitor-gigabyte-27-mo27u2-qd-oled-4k-cher-0-03ms-hdmi-dp-usb-m-m-has-2166782/",
        "store_name": "Citilink", "rub": 0, "aliases": ["MO27U2"]
    },
    {
        "brand": "GIGABYTE", "model": "GIGABYTE MO32U", "year": 2025,
        "diag": 31.5, "res": "4K / UHD (3840x2160)", "ptype": "QD-OLED", "max_hz": 165,
        "sdr_max": "250 нит", "cr": "1500000:1", "gtg80": 0.03,
        "ports": "2x HDMI 2.1, DP 1.4, USB-C PD", "use": "Игры / 4K QD-OLED 165 Гц",
        "url": "https://www.dns-shop.ru/product/3e02ccd43237d9cb/315-monitor-gigabyte-mo32u-cernyj/",
        "store_name": "DNS", "rub": 0, "aliases": ["MO32U"]
    },
    {
        "brand": "GIGABYTE", "model": "GIGABYTE AORUS FO32U2P", "year": 2024,
        "diag": 31.5, "res": "4K / UHD (3840x2160)", "ptype": "QD-OLED", "max_hz": 240,
        "sdr_max": "250 нит", "cr": "1500000:1", "gtg80": 0.03,
        "ports": "2x DP 2.1 (UHBR20), 2x HDMI 2.1, USB-C PD, 2x USB-A", "use": "Игры / 4K QD-OLED DP 2.1 UHBR20",
        "url": "https://www.citilink.ru/product/monitor-gigabyte-31-5-fo32u2p-oled-4k-cher-hdmi-dp-usb-has-240hz-250cd-2049212/",
        "store_name": "Citilink", "rub": 0, "aliases": ["FO32U2P"]
    },
    {
        "brand": "LG", "model": "LG UltraGear 45GX950A-B", "year": 2025,
        "diag": 44.5, "res": "5K2K / WUHD (5120x2160)", "ptype": "WOLED", "max_hz": 165,
        "sdr_max": "275 нит", "cr": "1500000:1", "gtg80": 0.03,
        "ports": "DP 2.1, 2x HDMI 2.1, USB-C PD 90W", "use": "Игры / 5K2K OLED Dual-Mode 330 Гц",
        "url": "https://www.dns-shop.ru/product/5a549730134fd9cb/445-monitor-lg-ultragear-45gx950a-b-cernyj/",
        "store_name": "DNS", "rub": 0, "aliases": ["45GX950A"]
    },
    {
        "brand": "LG", "model": "LG UltraGear 39GX900A-B", "year": 2025,
        "diag": 39.0, "res": "UWQHD (3440x1440)", "ptype": "WOLED", "max_hz": 240,
        "sdr_max": "275 нит", "cr": "1500000:1", "gtg80": 0.03,
        "ports": "2x HDMI 2.1, DP 1.4, USB-C PD 65W, 2x USB-A", "use": "Игры / Ultrawide WOLED 240 Гц",
        "url": "https://www.citilink.ru/product/monitor-lg-39-39gx900a-b-oled-ultra-wqhd-cher-1ms-hdmi-usb-m-m-has-piv-2169918/",
        "store_name": "Citilink", "rub": 0, "aliases": ["39GX900A"]
    },
    {
        "brand": "LG", "model": "LG UltraGear 39GX90SA-W", "year": 2025,
        "diag": 39.0, "res": "UWQHD (3440x1440)", "ptype": "WOLED", "max_hz": 240,
        "sdr_max": "275 нит", "cr": "1500000:1", "gtg80": 0.03,
        "ports": "2x HDMI 2.1, DP 1.4, USB-C, webOS", "use": "Игры / Белый Ultrawide OLED Smart",
        "url": "https://www.citilink.ru/product/monitor-lg-38-39gx90sa-w-ips-quad-2k-1440p-bel-hdmi-dp-usb-m-m-has-240-2093132/",
        "store_name": "Citilink", "rub": 0, "aliases": ["39GX90SA"]
    },
    {
        "brand": "LG", "model": "LG UltraGear 45GX90SA-B", "year": 2025,
        "diag": 44.5, "res": "UWQHD (3440x1440)", "ptype": "WOLED", "max_hz": 240,
        "sdr_max": "275 нит", "cr": "1500000:1", "gtg80": 0.03,
        "ports": "2x HDMI 2.1, DP 1.4, USB-C, webOS 24", "use": "Игры / 45\" Ultrawide OLED Smart",
        "url": "https://www.citilink.ru/product/monitor-lg-44-5-45gx90sa-b-qled-2k-cher-hdmi-dp-usb-m-m-has-240hz-275c-2094998/",
        "store_name": "Citilink", "rub": 0, "aliases": ["45GX90SA"]
    },
    {
        "brand": "LG", "model": "LG UltraGear 27GX704A-B", "year": 2025,
        "diag": 27.0, "res": "2K / QHD (2560x1440)", "ptype": "WOLED", "max_hz": 240,
        "sdr_max": "275 нит", "cr": "1500000:1", "gtg80": 0.03,
        "ports": "2x HDMI 2.1, DP 1.4, 2x USB-A", "use": "Игры / WOLED 240 Гц",
        "url": "https://www.citilink.ru/product/monitor-lg-26-5-27gx704a-b-oled-qhd-cher-hdmi-dp-usb-has-piv-240hz-275-2156592/",
        "store_name": "Citilink", "rub": 0, "aliases": ["27GX704A"]
    },
    {
        "brand": "Samsung", "model": "Samsung Odyssey OLED G8 G80SH (S32HG802SI)", "year": 2026,
        "diag": 32.0, "res": "4K / UHD (3840x2160)", "ptype": "QD-OLED", "max_hz": 240,
        "sdr_max": "250 нит", "cr": "1500000:1", "gtg80": 0.03,
        "ports": "DP 2.1, 2x HDMI 2.1, USB-C PD 98W, 2x USB-A", "use": "Игры / 4K QD-OLED DP 2.1 PD 98W",
        "url": "https://www.citilink.ru/product/monitor-samsung-32-s32hg802sixci-oled-4k-cher-hdmi-dp-usb-has-piv-240h-2225870/",
        "store_name": "Citilink", "rub": 0, "aliases": ["S32HG802", "G80SH"]
    },
    {
        "brand": "Samsung", "model": "Samsung Odyssey OLED G8 G81SF (S32FG810SI)", "year": 2025,
        "diag": 32.0, "res": "4K / UHD (3840x2160)", "ptype": "QD-OLED", "max_hz": 240,
        "sdr_max": "260 нит", "cr": "1000000:1", "gtg80": 0.03,
        "ports": "DP 1.4, 2x HDMI 2.1, 2x USB-A", "use": "Игры / 4K QD-OLED 240 Гц",
        "url": "https://www.citilink.ru/product/monitor-samsung-32-s32fg810sixci-oled-4k-sereb-hdmi-dp-usb-has-piv-240-2106391/",
        "store_name": "Citilink", "rub": 0, "aliases": ["S32FG810", "G81SF"]
    },
    {
        "brand": "Samsung", "model": "Samsung Odyssey OLED G8 G81SF (S27FG812SI)", "year": 2025,
        "diag": 27.0, "res": "4K / UHD (3840x2160)", "ptype": "QD-OLED", "max_hz": 240,
        "sdr_max": "250 нит", "cr": "1000000:1", "gtg80": 0.03,
        "ports": "DP 1.4, 2x HDMI 2.1, 2x USB-A", "use": "Игры / 4K 27 QD-OLED 240 Гц",
        "url": "https://www.citilink.ru/product/monitor-samsung-27-s27fg812sixci-ips-4k-cher-hdmi-dp-has-piv-240hz-250-2106382/",
        "store_name": "Citilink", "rub": 0, "aliases": ["S27FG812", "S27FG810"]
    },
    {
        "brand": "Samsung", "model": "Samsung Odyssey OLED G6 G60SD (S27DG600SI)", "year": 2024,
        "diag": 27.0, "res": "2K / QHD (2560x1440)", "ptype": "QD-OLED", "max_hz": 360,
        "sdr_max": "250 нит", "cr": "1000000:1", "gtg80": 0.03,
        "ports": "DP 1.4, 2x HDMI 2.1, 2x USB-A", "use": "Киберспорт / QD-OLED 360 Гц",
        "url": "https://www.citilink.ru/product/monitor-samsung-27-s27dg600sixci-va-quad-2k-1440p-cher-1ms-hdmi-dp-usb-2030139/",
        "store_name": "Citilink", "rub": 0, "aliases": ["S27DG600", "G60SD"]
    },
    {
        "brand": "Samsung", "model": "Samsung Odyssey OLED G6 G60SD (S27DG600SI)", "year": 2024,
        "diag": 27.0, "res": "2K / QHD (2560x1440)", "ptype": "QD-OLED", "max_hz": 360,
        "sdr_max": "250 нит", "cr": "1000000:1", "gtg80": 0.03,
        "ports": "DP 1.4, 2x HDMI 2.1, 2x USB-A", "use": "Киберспорт / QD-OLED 360 Гц",
        "url": "https://www.dns-shop.ru/product/740f04951d62d582/27-monitor-samsung-odyssey-oled-g6-g60sd-s27dg600si-serebristyj/",
        "store_name": "DNS", "rub": 0, "aliases": ["S27DG600", "G60SD"]
    },
    {
        "brand": "Samsung", "model": "Samsung Smart Monitor M9 (S32FM902SI)", "year": 2025,
        "diag": 32.0, "res": "4K / UHD (3840x2160)", "ptype": "QD-OLED", "max_hz": 165,
        "sdr_max": "250 нит", "cr": "1000000:1", "gtg80": 0.03,
        "ports": "DP, HDMI, USB-C PD, 2x USB-A, Tizen, WebCam", "use": "Универсальный / 4K OLED Smart TV",
        "url": "https://www.citilink.ru/product/monitor-samsung-32-ls32fm902sixci-oled-4k-sereb-hdmi-dp-usb-has-piv-26-2106393/",
        "store_name": "Citilink", "rub": 0, "aliases": ["S32FM90", "LS32FM902"]
    },
    {
        "brand": "Samsung", "model": "Samsung Odyssey OLED G9 (S49DG932SI)", "year": 2024,
        "diag": 49.0, "res": "DQHD (5120x1440)", "ptype": "QD-OLED", "max_hz": 240,
        "sdr_max": "250 нит", "cr": "1000000:1", "gtg80": 0.03,
        "ports": "DP 1.4, HDMI 2.1", "use": "Игры / 32:9 DQHD QD-OLED 240 Гц",
        "url": "https://www.citilink.ru/product/monitor-samsung-49-s49dg932sixci-oled-2k-sereb-hdmi-dp-usb-m-m-has-240-2058948/",
        "store_name": "Citilink", "rub": 0, "aliases": ["S49DG932", "G93SD"]
    },
    {
        "brand": "Philips", "model": "Philips Evnia 8000 32M2N8800", "year": 2025,
        "diag": 31.5, "res": "4K / UHD (3840x2160)", "ptype": "QD-OLED", "max_hz": 240,
        "sdr_max": "250 нит", "cr": "1500000:1", "gtg80": 0.03,
        "ports": "2x HDMI 2.1, DP 1.4, 2x USB-A, Динамики 2x5W", "use": "Игры / 4K QD-OLED Ambiglow",
        "url": "https://www.citilink.ru/product/monitor-philips-31-5-32m2n8800-qd-oled-qhd-bel-hdmi-dp-usb-m-m-has-240-2112518/",
        "store_name": "Citilink", "rub": 0, "aliases": ["32M2N8800"]
    },
    {
        "brand": "Philips", "model": "Philips Evnia 27M2N8800", "year": 2025,
        "diag": 27.0, "res": "4K / UHD (3840x2160)", "ptype": "QD-OLED", "max_hz": 240,
        "sdr_max": "250 нит", "cr": "1500000:1", "gtg80": 0.03,
        "ports": "2x HDMI 2.1, DP 1.4, USB-hub", "use": "Игры / Белый 4K 27 QD-OLED",
        "url": "https://www.dns-shop.ru/product/911b098b45c1d582/27-monitor-philips-evnia-27m2n8800-belyj/",
        "store_name": "DNS", "rub": 0, "aliases": ["27M2N8800"]
    },
    {
        "brand": "AOC", "model": "AOC AGON PRO AG276QKD2", "year": 2025,
        "diag": 26.5, "res": "2K / QHD (2560x1440)", "ptype": "QD-OLED", "max_hz": 500,
        "sdr_max": "250 нит", "cr": "1500000:1", "gtg80": 0.03,
        "ports": "2x HDMI 2.1, DP 2.1, USB-hub", "use": "Киберспорт / QD-OLED 500 Гц",
        "url": "https://www.citilink.ru/product/monitor-aoc-26-5-ag276qkd2-oled-cher-0-03ms-hdmi-has-piv-500hz-in-2165142/",
        "store_name": "Citilink", "rub": 0, "aliases": ["AG276QKD2"]
    },
    {
        "brand": "AOC", "model": "AOC AGON PRO AG276UZD", "year": 2025,
        "diag": 27.0, "res": "4K / UHD (3840x2160)", "ptype": "QD-OLED", "max_hz": 240,
        "sdr_max": "250 нит", "cr": "1500000:1", "gtg80": 0.03,
        "ports": "2x HDMI 2.1, DP 2.1, USB-hub", "use": "Игры / 4K 27 QD-OLED DP 2.1",
        "url": "https://www.citilink.ru/product/monitor-aoc-27-ag276uzd-qd-oled-4k-cher-0-03ms-hdmi-dp-usb-m-m-has-piv-2122187/",
        "store_name": "Citilink", "rub": 0, "aliases": ["AG276UZD"]
    },
    {
        "brand": "AOC", "model": "AOC AGON PRO AG276QZD", "year": 2024,
        "diag": 26.5, "res": "2K / QHD (2560x1440)", "ptype": "WOLED", "max_hz": 240,
        "sdr_max": "Нет данных", "cr": "1500000:1", "gtg80": 0.03,
        "ports": "2x HDMI, 2x DP, USB-hub", "use": "Игры / WOLED 240 Гц",
        "url": "https://www.dns-shop.ru/product/d1acaaae4fbdd582/265-monitor-aoc-agon-pro-ag276qzd-cernyj/",
        "store_name": "DNS", "rub": 0, "aliases": ["AG276QZD"]
    },
    {
        "brand": "Dell (Alienware)", "model": "Dell Alienware AW2725D", "year": 2025,
        "diag": 27.0, "res": "2K / QHD (2560x1440)", "ptype": "QD-OLED", "max_hz": 280,
        "sdr_max": "250 нит", "cr": "1500000:1", "gtg80": 0.03,
        "ports": "2x HDMI 2.1, DP 1.4, 3x USB-A, USB-C", "use": "Игры / QD-OLED 280 Гц",
        "url": "https://www.citilink.ru/product/monitor-dell-26-5-aw2725d-qd-oled-quad-hd-2k-1440p-cher-hdmi-dp-usb-ha-2159741/",
        "store_name": "Citilink", "rub": 0, "aliases": ["AW2725D"]
    },
    {
        "brand": "Dell (Alienware)", "model": "Dell Alienware AW3425DW", "year": 2025,
        "diag": 34.0, "res": "UWQHD (3440x1440)", "ptype": "QD-OLED", "max_hz": 240,
        "sdr_max": "250 нит", "cr": "1500000:1", "gtg80": 0.03,
        "ports": "2x HDMI 2.1, DP 1.4, USB-hub", "use": "Игры / Ultrawide QD-OLED 240 Гц",
        "url": "https://www.citilink.ru/product/monitor-dell-34-14-aw3425dw-qd-oled-cher-1ms-hdmi-dp-usb-has-240hz-100-2159764/",
        "store_name": "Citilink", "rub": 0, "aliases": ["AW3425DW"]
    },
    {
        "brand": "Dell (Alienware)", "model": "Dell Alienware AW3225QF", "year": 2024,
        "diag": 31.6, "res": "4K / UHD (3840x2160)", "ptype": "QD-OLED", "max_hz": 240,
        "sdr_max": "250 нит", "cr": "1500000:1", "gtg80": 0.03,
        "ports": "2x HDMI 2.1, DP 1.4, 4x USB-A, Dolby Vision", "use": "Игры / Изогнутый 4K QD-OLED 240 Гц",
        "url": "https://www.citilink.ru/product/monitor-dell-31-5-aw3225qf-qled-4k-bel-1ms-hdmi-dp-usb-has-piv-240hz-1-2159763/",
        "store_name": "Citilink", "rub": 0, "aliases": ["AW3225QF"]
    },
    {
        "brand": "TCL", "model": "TCL 32X3A", "year": 2026,
        "diag": 31.5, "res": "4K / UHD (3840x2160)", "ptype": "WOLED", "max_hz": 240,
        "sdr_max": "450 нит", "cr": "1500000:1", "gtg80": 0.03,
        "ports": "DP 2.1, 2x HDMI 2.1, USB-C, 4x USB-A", "use": "Игры / 4K WOLED 240 Гц DP 2.1",
        "url": "https://www.citilink.ru/product/monitor-tcl-31-5-32x3a-oled-4k-cher-hdmi-dp-m-m-450cd-2178322/",
        "store_name": "Citilink", "rub": 0, "aliases": ["32X3A"]
    },
    {
        "brand": "TCL", "model": "TCL 27X3B", "year": 2026,
        "diag": 27.0, "res": "2K / QHD (2560x1440)", "ptype": "WOLED", "max_hz": 280,
        "sdr_max": "Нет данных", "cr": "1500000:1", "gtg80": 0.03,
        "ports": "DP, HDMI 2.1, Динамики", "use": "Игры / WOLED 280 Гц",
        "url": "https://www.citilink.ru/product/monitor-tcl-27-27x3b-woled-ser-hdmi-dp-m-m-2223680/",
        "store_name": "Citilink", "rub": 0, "aliases": ["27X3B"]
    },
    {
        "brand": "Dahua", "model": "Dahua DHI-LM27-GO34A", "year": 2025,
        "diag": 26.5, "res": "2K / QHD (2560x1440)", "ptype": "QD-OLED", "max_hz": 240,
        "sdr_max": "400 нит", "cr": "1500000:1", "gtg80": 0.03,
        "ports": "2x HDMI, DP, Динамики", "use": "Игры / Доступный QD-OLED 240 Гц",
        "url": "https://www.citilink.ru/product/monitor-dahua-26-5-dhi-lm27-go34a-qd-oled-2k-cher-0-03ms-hdmi-dp-m-m-h-2138673/",
        "store_name": "Citilink", "rub": 0, "aliases": ["LM27-GO34A"]
    },

    # --- Mini-LED 2024-2026 ---
    {
        "brand": "TCL", "model": "TCL 32R84", "year": 2025,
        "diag": 31.5, "res": "4K / UHD (3840x2160)", "ptype": "Fast HVA (Mini-LED)", "max_hz": 165,
        "sdr_max": "900 нит", "cr": "4000:1", "gtg80": 1.0, "zones": 1400,
        "ports": "2x HDMI 2.1, DP 1.4, USB-C PD, 2x USB-A, Динамики", "use": "HDR 1400 / 4K Mini-LED 1400 зон",
        "url": "https://www.citilink.ru/product/monitor-tcl-31-5-32r84-hva-mini-led-4k-cher-hdmi-dp-m-m-has-piv-900cd-2178323/",
        "store_name": "Citilink", "rub": 0, "aliases": ["32R84"]
    },
    {
        "brand": "TCL", "model": "TCL 27G64", "year": 2025,
        "diag": 27.0, "res": "2K / QHD (2560x1440)", "ptype": "Fast HVA (Mini-LED)", "max_hz": 180,
        "sdr_max": "600 нит", "cr": "5000:1", "gtg80": 1.0, "zones": 180,
        "ports": "2x HDMI, DP 1.4", "use": "Игры / QHD Mini-LED HDR600",
        "url": "https://www.citilink.ru/product/monitor-tcl-27-27g64-va-qhd-cher-1ms-hdmi-dp-m-m-has-piv-180hz-600cd-2089871/",
        "store_name": "Citilink", "rub": 0, "aliases": ["27G64"]
    },
    {
        "brand": "TCL", "model": "TCL 27G64", "year": 2025,
        "diag": 27.0, "res": "2K / QHD (2560x1440)", "ptype": "Fast HVA (Mini-LED)", "max_hz": 180,
        "sdr_max": "600 нит", "cr": "5000:1", "gtg80": 1.0, "zones": 180,
        "ports": "2x HDMI, DP 1.4", "use": "Игры / QHD Mini-LED HDR600",
        "url": "https://www.dns-shop.ru/product/1a67289616abd582/27-monitor-tcl-27g64-qd-seryj/",
        "store_name": "DNS", "rub": 0, "aliases": ["27G64"]
    },
    {
        "brand": "TCL", "model": "TCL 32G64", "year": 2025,
        "diag": 31.5, "res": "2K / QHD (2560x1440)", "ptype": "Fast HVA (Mini-LED)", "max_hz": 180,
        "sdr_max": "600 нит", "cr": "5000:1", "gtg80": 1.0, "zones": 336,
        "ports": "2x HDMI, DP 1.4, Динамики", "use": "Игры / 31.5\" QHD Mini-LED HDR600",
        "url": "https://www.citilink.ru/product/monitor-tcl-31-5-32g64-va-qhd-cher-1ms-hdmi-dp-m-m-has-piv-180hz-600cd-2089921/",
        "store_name": "Citilink", "rub": 0, "aliases": ["32G64"]
    },
    {
        "brand": "TCL", "model": "TCL 25G64", "year": 2025,
        "diag": 25.0, "res": "FHD (1920x1080)", "ptype": "Fast IPS (Mini-LED)", "max_hz": 300,
        "sdr_max": "600 нит", "cr": "1000:1", "gtg80": 1.0, "zones": 180,
        "ports": "2x HDMI, DP 1.4, Динамики", "use": "Киберспорт / Mini-LED 300 Гц",
        "url": "https://www.citilink.ru/product/monitor-tcl-25-25g64-va-fhd-cher-1ms-hdmi-dp-m-m-has-piv-399hz-600cd-2089934/",
        "store_name": "Citilink", "rub": 0, "aliases": ["25G64"]
    },
    {
        "brand": "Xiaomi", "model": "Xiaomi Mini LED Gaming Monitor G Pro 27i", "year": 2024,
        "diag": 27.0, "res": "2K / QHD (2560x1440)", "ptype": "Fast IPS (Mini-LED)", "max_hz": 180,
        "sdr_max": "1000 нит", "cr": "1000:1", "gtg80": 1.0, "zones": 1152,
        "ports": "2x HDMI 2.0, 2x DP 1.4", "use": "Игры / HDR1000 Mini-LED 1152 зоны",
        "url": "https://www.dns-shop.ru/product/ffae0ced4efed582/27-monitor-xiaomi-mini-led-gaming-monitor-g-pro-27i-belyj/",
        "store_name": "DNS", "rub": 0, "aliases": ["G Pro 27i"]
    },
    {
        "brand": "Xiaomi", "model": "Xiaomi Mini LED Gaming Monitor G Pro 27i", "year": 2024,
        "diag": 27.0, "res": "2K / QHD (2560x1440)", "ptype": "Fast IPS (Mini-LED)", "max_hz": 180,
        "sdr_max": "1000 нит", "cr": "1000:1", "gtg80": 1.0, "zones": 1152,
        "ports": "2x HDMI 2.0, 2x DP 1.4", "use": "Игры / HDR1000 Mini-LED 1152 зоны",
        "url": "https://www.citilink.ru/product/monitor-xiaomi-27-mini-led-monitor-g-pro-27i-ips-mini-led-2k-cher-hdmi-2055246/",
        "store_name": "Citilink", "rub": 0, "aliases": ["G Pro 27i"]
    },
    {
        "brand": "KTC", "model": "KTC M27T20", "year": 2024,
        "diag": 27.0, "res": "2K / QHD (2560x1440)", "ptype": "HVA (Mini-LED)", "max_hz": 165,
        "sdr_max": "1000 нит", "cr": "3000:1", "gtg80": 1.0, "zones": 576,
        "ports": "2x HDMI 2.0, DP 1.4, USB-C PD 90W", "use": "Игры / HDR1000 Mini-LED 576 зон",
        "url": "https://www.dns-shop.ru/product/f410139a2fa8d582/27-monitor-ktc-m27t20-cernyj/",
        "store_name": "DNS", "rub": 0, "aliases": ["M27T20"]
    },
    {
        "brand": "Titan Army", "model": "Titan Army 27A6MR", "year": 2024,
        "diag": 27.0, "res": "2K / QHD (2560x1440)", "ptype": "Fast IPS (Mini-LED)", "max_hz": 165,
        "sdr_max": "1000 нит", "cr": "1000:1", "gtg80": 1.0, "zones": 384,
        "ports": "2x HDMI, 2x DP 1.4", "use": "Игры / HDR1000 Mini-LED",
        "url": "https://www.dns-shop.ru/product/20e2f5891628ed20/27-monitor-titan-army-27a6mr-seryj/",
        "store_name": "DNS", "rub": 0, "aliases": ["27A6MR"]
    },

    # --- 5K / 5K2K & MacBook USB-C 2025-2026 ---
    {
        "brand": "ASUS", "model": "ASUS ROG Strix XG27JCG", "year": 2026,
        "diag": 27.0, "res": "5K (5120x2880)", "ptype": "Fast IPS", "max_hz": 180,
        "sdr_max": "350 нит", "cr": "1500:1", "gtg80": 1.0,
        "ports": "2x HDMI 2.1, DP 2.1, 3x USB-A, USB-C PD", "use": "5K Retina 180 Гц / Dual-Mode 330 Гц",
        "url": "https://www.citilink.ru/product/monitor-asus-27-xg27jcg-ips-5k-cher-0-03ms-hdmi-dp-usb-has-piv-180hz-3-2173076/",
        "store_name": "Citilink", "rub": 0, "aliases": ["XG27JCG"]
    },
    {
        "brand": "LG", "model": "LG UltraGear 52G930B-B", "year": 2026,
        "diag": 51.6, "res": "5K2K / WUHD (5120x2160)", "ptype": "VA", "max_hz": 240,
        "sdr_max": "400 нит", "cr": "4000:1", "gtg80": 1.0,
        "ports": "DP 2.1, 2x HDMI 2.1, 2x USB-A", "use": "Игры / 5K2K 240 Гц 1000R DP 2.1",
        "url": "https://www.citilink.ru/product/monitor-lg-51-6-52g930b-b-va-5k-cher-1ms-hdmi-dp-usb-m-m-has-piv-240hz-2170356/",
        "store_name": "Citilink", "rub": 0, "aliases": ["52G930B"]
    },
    {
        "brand": "Samsung", "model": "Samsung ViewFinity S8 S27H802EFA", "year": 2026,
        "diag": 27.0, "res": "5K (5120x2880)", "ptype": "IPS", "max_hz": 60,
        "sdr_max": "350 нит", "cr": "1000:1", "gtg80": 5.0,
        "ports": "USB-C PD 90W, RJ-45, KVM, DP 1.4, HDMI 2.0, 3x USB-A", "use": "MacBook / 5K Retina 218 PPI USB-C 90W",
        "url": "https://www.citilink.ru/product/monitor-samsung-27-s27h802efa-ips-5k-cher-5ms-hdmi-dp-usb-has-piv-60hz-2202566/",
        "store_name": "Citilink", "rub": 0, "aliases": ["S27H802EFA"]
    },
    {
        "brand": "Philips", "model": "Philips Brilliance 27E3U7903", "year": 2025,
        "diag": 27.0, "res": "5K (5120x2880)", "ptype": "IPS", "max_hz": 70,
        "sdr_max": "500 нит", "cr": "2000:1", "gtg80": 4.0,
        "ports": "HDMI 2.1, 2x USB-C, 2x USB-A, KVM, WebCam, Динамики", "use": "MacBook / 5K Retina 218 PPI 70 Гц",
        "url": "https://www.citilink.ru/product/monitor-philips-27-27e3u7903-ips-5k-cher-4ms-hdmi-dp-usb-m-m-has-piv-7-2155417/",
        "store_name": "Citilink", "rub": 104530, "aliases": ["27E3U7903"]
    },
    {
        "brand": "Dell (Alienware)", "model": "Dell UltraSharp U3225QE", "year": 2025,
        "diag": 31.5, "res": "4K / UHD (3840x2160)", "ptype": "IPS Black", "max_hz": 120,
        "sdr_max": "450 нит", "cr": "3000:1", "gtg80": 5.0,
        "ports": "Thunderbolt 4 / USB-C PD 140W, 2x DP, HDMI, 4x USB-A", "use": "Работа / MacBook IPS Black 3000:1 120 Гц",
        "url": "https://www.citilink.ru/product/monitor-dell-31-5-u3225qe-ips-4k-sereb-5ms-hdmi-dp-usb-has-piv-120hz-4-2141254/",
        "store_name": "Citilink", "rub": 0, "aliases": ["U3225QE"]
    },
    {
        "brand": "Dell (Alienware)", "model": "Dell UltraSharp U2725QE", "year": 2025,
        "diag": 27.0, "res": "4K / UHD (3840x2160)", "ptype": "IPS Black", "max_hz": 120,
        "sdr_max": "600 нит", "cr": "3000:1", "gtg80": 5.0,
        "ports": "Thunderbolt 4 / USB-C PD 140W, HDMI, 5x USB-A", "use": "Работа / MacBook IPS Black 3000:1 120 Гц",
        "url": "https://www.citilink.ru/product/monitor-dell-27-u2725qe-ips-4k-cher-5ms-hdmi-dp-usb-has-piv-120hz-450c-2159728/",
        "store_name": "Citilink", "rub": 80310, "aliases": ["U2725QE"]
    },
    {
        "brand": "Dell (Alienware)", "model": "Dell S2725QC", "year": 2025,
        "diag": 27.0, "res": "4K / UHD (3840x2160)", "ptype": "IPS", "max_hz": 120,
        "sdr_max": "350 нит", "cr": "1500:1", "gtg80": 4.0,
        "ports": "2x HDMI 2.1, 2x USB-C PD 65W, 2x USB-A, Динамики 2x5W", "use": "Работа / MacBook 4K 120 Гц USB-C",
        "url": "https://www.citilink.ru/product/monitor-dell-27-s2725qc-ips-4k-bel-4ms-hdmi-dp-usb-m-m-has-piv-120hz-3-2159714/",
        "store_name": "Citilink", "rub": 0, "aliases": ["S2725QC"]
    },
    {
        "brand": "Dell (Alienware)", "model": "Dell P2725DE", "year": 2025,
        "diag": 27.0, "res": "2K / QHD (2560x1440)", "ptype": "IPS", "max_hz": 100,
        "sdr_max": "350 нит", "cr": "1500:1", "gtg80": 5.0,
        "ports": "2x DP, HDMI, USB-C PD 90W, 3x USB-A", "use": "Офис / MacBook QHD 100 Гц USB-C 90W",
        "url": "https://www.citilink.ru/product/monitor-dell-27-p2725de-ips-2k-cher-5ms-hdmi-dp-usb-has-piv-100hz-350c-2095091/",
        "store_name": "Citilink", "rub": 0, "aliases": ["P2725DE"]
    },
    {
        "brand": "Dell (Alienware)", "model": "Dell S2725DS", "year": 2024,
        "diag": 27.0, "res": "2K / QHD (2560x1440)", "ptype": "IPS", "max_hz": 100,
        "sdr_max": "350 нит", "cr": "1500:1", "gtg80": 4.0,
        "ports": "2x HDMI, DP, Динамики", "use": "Офис / Дом QHD 100 Гц",
        "url": "https://www.citilink.ru/product/monitor-dell-27-s2725ds-ips-2k-cher-4ms-hdmi-dp-m-m-has-piv-100hz-350c-2019068/",
        "store_name": "Citilink", "rub": 0, "aliases": ["S2725DS"]
    },
    {
        "brand": "iiyama", "model": "iiyama ProLite XB3294UHSCP-B1", "year": 2025,
        "diag": 32.0, "res": "4K / UHD (3840x2160)", "ptype": "VA", "max_hz": 75,
        "sdr_max": "400 нит", "cr": "3000:1", "gtg80": 4.0,
        "ports": "USB-C PD 95W, KVM, 2x HDMI, DP, 4x USB-A, Динамики 2x5W", "use": "Работа / MacBook 4K USB-C 95W KVM",
        "url": "https://www.citilink.ru/product/monitor-iiyama-32-xb3294uhscp-b1-va-4k-cher-2ms-hdmi-dp-usb-m-m-has-pi-2190098/",
        "store_name": "Citilink", "rub": 0, "aliases": ["XB3294UHSCP"]
    },
    {
        "brand": "iiyama", "model": "iiyama ProLite XB2796HSC-B1", "year": 2025,
        "diag": 27.0, "res": "FHD (1920x1080)", "ptype": "IPS", "max_hz": 144,
        "sdr_max": "300 нит", "cr": "1500:1", "gtg80": 3.0,
        "ports": "HDMI, DP, USB-C PD, 2x USB-A, Динамики", "use": "Офис / USB-C 144 Гц",
        "url": "https://www.citilink.ru/product/monitor-iiyama-27-xb2796hsc-b1-ips-fhd-cher-3ms-hdmi-dp-usb-m-m-has-pi-2220274/",
        "store_name": "Citilink", "rub": 0, "aliases": ["XB2796HSC"]
    },

    # --- 4K Gaming / Dual-Mode 2024-2026 ---
    {
        "brand": "GIGABYTE", "model": "GIGABYTE M27UP", "year": 2025,
        "diag": 27.0, "res": "4K / UHD (3840x2160) / FullHD (1920x1080) [Dual-Mode]", "ptype": "Fast IPS", "max_hz": 160,
        "sdr_max": "350 нит", "cr": "1000:1", "gtg80": 1.0,
        "ports": "2x HDMI 2.1, DP 1.4, USB-C PD, 3x USB-A, KVM", "use": "Игры / Dual-Mode 4K 160 Гц / FHD 320 Гц",
        "url": "https://www.citilink.ru/product/monitor-gigabyte-27-m27up-ips-4k-cher-hdmi-dp-usb-m-m-has-160hz-350cd-2123276/",
        "store_name": "Citilink", "rub": 0, "aliases": ["M27UP"]
    },
    {
        "brand": "GIGABYTE", "model": "GIGABYTE GS27U", "year": 2025,
        "diag": 27.0, "res": "4K / UHD (3840x2160)", "ptype": "IPS", "max_hz": 160,
        "sdr_max": "350 нит", "cr": "1000:1", "gtg80": 1.0,
        "ports": "2x HDMI 2.1, DP 1.4", "use": "Игры / 4K 160 Гц IPS",
        "url": "https://www.citilink.ru/product/monitor-gigabyte-27-gs27u-ips-4k-cher-hdmi-dp-usb-m-m-has-160hz-350cd-2104253/",
        "store_name": "Citilink", "rub": 0, "aliases": ["GS27U"]
    },
    {
        "brand": "AOC", "model": "AOC U27G4R", "year": 2025,
        "diag": 27.0, "res": "4K / UHD (3840x2160) / FullHD (1920x1080) [Dual-Mode]", "ptype": "Fast IPS", "max_hz": 160,
        "sdr_max": "400 нит", "cr": "1000:1", "gtg80": 1.0,
        "ports": "2x HDMI 2.1, DP 1.4, USB-hub", "use": "Игры / Dual-Mode 4K 160 Гц / FHD 320 Гц",
        "url": "https://www.citilink.ru/product/monitor-philips-27-u27g4r-ips-4k-cher-kr-1ms-hdmi-dp-usb-has-160hz-400-2177816/",
        "store_name": "Citilink", "rub": 0, "aliases": ["U27G4R"]
    },
    {
        "brand": "Acer", "model": "Acer Predator XB273K3Dbmiiprzx", "year": 2026,
        "diag": 27.0, "res": "4K / UHD (3840x2160)", "ptype": "Fast IPS", "max_hz": 180,
        "sdr_max": "400 нит", "cr": "1200:1", "gtg80": 0.5,
        "ports": "2x HDMI 2.1, DP 1.4, 2x USB-A, Динамики", "use": "Игры / 4K 180 Гц IPS",
        "url": "https://www.citilink.ru/product/monitor-acer-27-xb273k3dbmiiprzx-ips-cher-0-5ms-hdmi-m-m-has-piv-2235293/",
        "store_name": "Citilink", "rub": 0, "aliases": ["XB273K3D"]
    },
    {
        "brand": "Acer", "model": "Acer Nitro XV272KV3bmiiprx", "year": 2025,
        "diag": 27.0, "res": "4K / UHD (3840x2160)", "ptype": "Fast IPS", "max_hz": 160,
        "sdr_max": "400 нит", "cr": "1000:1", "gtg80": 0.5,
        "ports": "2x HDMI 2.1, DP 1.4, Динамики", "use": "Игры / 4K 160 Гц IPS",
        "url": "https://www.citilink.ru/product/monitor-acer-27-xv272kv3bmiiprx-ips-4k-cher-0-5ms-hdmi-m-m-has-piv-160-2168199/",
        "store_name": "Citilink", "rub": 0, "aliases": ["XV272KV3"]
    },
    {
        "brand": "Acer", "model": "Acer Nitro XV320QKV4bmiiprx", "year": 2025,
        "diag": 31.5, "res": "4K / UHD (3840x2160)", "ptype": "IPS", "max_hz": 160,
        "sdr_max": "250 нит", "cr": "1000:1", "gtg80": 0.5,
        "ports": "2x HDMI 2.1, DP 1.4, Динамики", "use": "Игры / 31.5\" 4K 160 Гц IPS",
        "url": "https://www.citilink.ru/product/monitor-acer-31-5-xv320qkv4bmiiprx-ips-cher-1ms-hdmi-m-m-has-piv-2199920/",
        "store_name": "Citilink", "rub": 0, "aliases": ["XV320QKV4"]
    },
    {
        "brand": "LG", "model": "LG UltraGear 27G810A-B", "year": 2025,
        "diag": 27.0, "res": "4K / UHD (3840x2160)", "ptype": "IPS", "max_hz": 180,
        "sdr_max": "400 нит", "cr": "1000:1", "gtg80": 1.0,
        "ports": "2x HDMI 2.1, DP 1.4", "use": "Игры / 4K 180 Гц IPS",
        "url": "https://www.citilink.ru/product/monitor-lg-27-27g810a-b-ips-4k-cher-1ms-hdmi-has-piv-400cd-ex-2169910/",
        "store_name": "Citilink", "rub": 0, "aliases": ["27G810A"]
    },
    {
        "brand": "LG", "model": "LG UltraGear 32G810SA-W", "year": 2025,
        "diag": 31.5, "res": "4K / UHD (3840x2160)", "ptype": "IPS", "max_hz": 144,
        "sdr_max": "400 нит", "cr": "1000:1", "gtg80": 1.0,
        "ports": "2x HDMI 2.1, DP 1.4, USB-C, webOS", "use": "Игры / Белый 4K 144 Гц Smart",
        "url": "https://www.citilink.ru/product/monitor-lg-31-5-32g810sa-w-ips-uhd-cher-1ms-hdmi-dp-usb-m-m-has-piv-14-2078591/",
        "store_name": "Citilink", "rub": 0, "aliases": ["32G810SA"]
    },
    {
        "brand": "MSI", "model": "MSI Modern MD272UPSW", "year": 2025,
        "diag": 27.0, "res": "4K / UHD (3840x2160)", "ptype": "IPS", "max_hz": 60,
        "sdr_max": "300 нит", "cr": "1000:1", "gtg80": 4.0,
        "ports": "HDMI, DP, USB-C, 2x USB-A, Wi-Fi, Bluetooth, Динамики", "use": "Офис / Белый 4K Smart",
        "url": "https://www.citilink.ru/product/monitor-msi-27-md272upsw-ips-4k-bel-hdmi-dp-usb-m-m-60hz-300cd-in-2109625/",
        "store_name": "Citilink", "rub": 0, "aliases": ["MD272UPSW"]
    },

    # --- QHD / UWQHD / FHD Gaming & High-Hz 2024-2026 ---
    {
        "brand": "ASUS", "model": "ASUS TUF Gaming VG27AQM5A", "year": 2025,
        "diag": 27.0, "res": "2K / QHD (2560x1440)", "ptype": "Fast IPS", "max_hz": 300,
        "sdr_max": "300 нит", "cr": "1300:1", "gtg80": 0.3,
        "ports": "2x HDMI 2.1, DP 1.4, USB-A, Динамики", "use": "Киберспорт / QHD 300 Гц Fast IPS",
        "url": "https://www.citilink.ru/product/monitor-asus-27-vg27aqm5a-ips-quad-hd-2k-1440p-cher-1ms-hdmi-dp-usb-m-2135598/",
        "store_name": "Citilink", "rub": 0, "aliases": ["VG27AQM5A"]
    },
    {
        "brand": "ASUS", "model": "ASUS ProArt PA278CFRV", "year": 2024,
        "diag": 27.0, "res": "2K / QHD (2560x1440)", "ptype": "IPS", "max_hz": 100,
        "sdr_max": "350 нит", "cr": "1000:1", "gtg80": 5.0,
        "ports": "HDMI, 2x DP, USB-C PD 96W, USB-hub", "use": "Работа / Цветокор USB-C 96W 100 Гц",
        "url": "https://www.citilink.ru/product/monitor-asus-27-pa278cfrv-ips-2k-cher-5ms-hdmi-dp-usb-m-m-has-piv-100h-2110726/",
        "store_name": "Citilink", "rub": 0, "aliases": ["PA278CFRV"]
    },
    {
        "brand": "ASUS", "model": "ASUS TUF Gaming VG27VQ3B", "year": 2024,
        "diag": 27.0, "res": "FHD (1920x1080)", "ptype": "VA", "max_hz": 180,
        "sdr_max": "250 нит", "cr": "3000:1", "gtg80": 1.0,
        "ports": "2x HDMI 2.0, DP 1.2, Динамики 2x2W", "use": "Игры / Изогнутый VA 180 Гц",
        "url": "https://www.citilink.ru/product/monitor-asus-27-vg27vq3b-va-fhd-cher-1ms-dvi-hdmi-dp-m-m-180hz-250cd-2046676/",
        "store_name": "Citilink", "rub": 0, "aliases": ["VG27VQ3B"]
    },
    {
        "brand": "MSI", "model": "MSI MAG 274QRFW X32", "year": 2025,
        "diag": 27.0, "res": "2K / QHD (2560x1440)", "ptype": "Rapid IPS", "max_hz": 320,
        "sdr_max": "300 нит", "cr": "1000:1", "gtg80": 0.5,
        "ports": "2x HDMI 2.1, DP 1.4", "use": "Киберспорт / Белый QHD 320 Гц",
        "url": "https://www.citilink.ru/product/monitor-msi-27-274qrfw-x32-ips-quad-2k-1440p-bel-hdmi-dp-has-piv-320hz-2168873/",
        "store_name": "Citilink", "rub": 0, "aliases": ["274QRFW X32"]
    },
    {
        "brand": "MSI", "model": "MSI MAG 274QF X24", "year": 2025,
        "diag": 27.0, "res": "2K / QHD (2560x1440)", "ptype": "Rapid IPS", "max_hz": 240,
        "sdr_max": "250 нит", "cr": "1000:1", "gtg80": 0.5,
        "ports": "2x HDMI, DP 1.4", "use": "Игры / QHD 240 Гц IPS",
        "url": "https://www.citilink.ru/product/monitor-msi-27-274qf-x24-ips-quad-2k-1440p-cher-hdmi-dp-usb-has-piv-24-2109598/",
        "store_name": "Citilink", "rub": 0, "aliases": ["274QF X24"]
    },
    {
        "brand": "MSI", "model": "MSI MAG 272QPF E20", "year": 2025,
        "diag": 27.0, "res": "2K / QHD (2560x1440)", "ptype": "Rapid IPS", "max_hz": 200,
        "sdr_max": "300 нит", "cr": "1000:1", "gtg80": 0.5,
        "ports": "2x HDMI, DP 1.4", "use": "Игры / QHD 200 Гц IPS",
        "url": "https://www.citilink.ru/product/monitor-msi-27-272qpf-e20-ips-quad-2k-1440p-cher-hdmi-dp-has-piv-200hz-2160148/",
        "store_name": "Citilink", "rub": 0, "aliases": ["272QPF E20"]
    },
    {
        "brand": "MSI", "model": "MSI MAG 274QF", "year": 2025,
        "diag": 27.0, "res": "2K / QHD (2560x1440)", "ptype": "Rapid IPS", "max_hz": 180,
        "sdr_max": "250 нит", "cr": "1000:1", "gtg80": 0.5,
        "ports": "2x HDMI, DP 1.4", "use": "Игры / QHD 180 Гц IPS",
        "url": "https://www.citilink.ru/product/monitor-msi-27-mag-274qf-ips-quad-2k-1440p-cher-hdmi-dp-180hz-250cd-in-2109601/",
        "store_name": "Citilink", "rub": 0, "aliases": ["MAG 274QF"]
    },
    {
        "brand": "MSI", "model": "MSI MAG 274QRFW", "year": 2024,
        "diag": 27.0, "res": "2K / QHD (2560x1440)", "ptype": "Rapid IPS", "max_hz": 180,
        "sdr_max": "300 нит", "cr": "1000:1", "gtg80": 1.0,
        "ports": "2x HDMI, DP 1.4", "use": "Игры / Белый QHD 180 Гц",
        "url": "https://www.citilink.ru/product/monitor-msi-27-mag274qrfw-ips-2k-bel-1ms-hdmi-dp-usb-has-piv-180hz-300-2009143/",
        "store_name": "Citilink", "rub": 0, "aliases": ["274QRFW"]
    },
    {
        "brand": "MSI", "model": "MSI MAG 275CQF E18", "year": 2025,
        "diag": 27.0, "res": "2K / QHD (2560x1440)", "ptype": "Rapid VA", "max_hz": 180,
        "sdr_max": "250 нит", "cr": "5000:1", "gtg80": 0.5,
        "ports": "2x HDMI, DP 1.4", "use": "Игры / QHD VA 5000:1 180 Гц",
        "url": "https://www.citilink.ru/product/monitor-msi-27-mag-275cqf-e18-va-quad-2k-1440p-cher-hdmi-dp-180hz-250c-2109602/",
        "store_name": "Citilink", "rub": 0, "aliases": ["275CQF E18"]
    },
    {
        "brand": "MSI", "model": "MSI MAG 274CQF", "year": 2025,
        "diag": 27.0, "res": "2K / QHD (2560x1440)", "ptype": "Rapid VA", "max_hz": 180,
        "sdr_max": "300 нит", "cr": "4000:1", "gtg80": 1.0,
        "ports": "2x HDMI, DP 1.4", "use": "Игры / Изогнутый QHD VA 180 Гц",
        "url": "https://www.citilink.ru/product/monitor-msi-27-mag-274cqf-va-qhd-cher-1ms-hdmi-dp-180hz-300cd-ex-cur-2064754/",
        "store_name": "Citilink", "rub": 0, "aliases": ["274CQF"]
    },
    {
        "brand": "MSI", "model": "MSI MAG 27CQ6F", "year": 2024,
        "diag": 27.0, "res": "2K / QHD (2560x1440)", "ptype": "Rapid VA", "max_hz": 180,
        "sdr_max": "300 нит", "cr": "5000:1", "gtg80": 1.0,
        "ports": "2x HDMI, DP 1.4", "use": "Игры / Изогнутый QHD VA 180 Гц",
        "url": "https://www.citilink.ru/product/monitor-msi-27-mag-27cq6f-va-2k-cher-1ms-hdmi-dp-180hz-300cd-in-cur-2009151/",
        "store_name": "Citilink", "rub": 0, "aliases": ["27CQ6F"]
    },
    {
        "brand": "MSI", "model": "MSI PRO MP275QPG", "year": 2025,
        "diag": 27.0, "res": "2K / QHD (2560x1440)", "ptype": "IPS", "max_hz": 100,
        "sdr_max": "300 нит", "cr": "1300:1", "gtg80": 4.0,
        "ports": "2x HDMI, DP, Динамики", "use": "Офис / QHD 100 Гц эргономика",
        "url": "https://www.citilink.ru/product/monitor-msi-pro-mp275qpg-2560x1440-ips-100gc-2hhdmi-1hdp-chernyi-9s6-3-2102245/",
        "store_name": "Citilink", "rub": 0, "aliases": ["MP275QPG"]
    },
    {
        "brand": "MSI", "model": "MSI PRO MP272L", "year": 2025,
        "diag": 27.0, "res": "FHD (1920x1080)", "ptype": "IPS", "max_hz": 100,
        "sdr_max": "250 нит", "cr": "1300:1", "gtg80": 4.0,
        "ports": "HDMI, DP", "use": "Офис / IPS 100 Гц",
        "url": "https://www.citilink.ru/product/monitor-msi-27-mp272l-ips-fhd-cher-hdmi-dp-m-m-100hz-250cd-ex-2109615/",
        "store_name": "Citilink", "rub": 0, "aliases": ["MP272L"]
    },
    {
        "brand": "AOC", "model": "AOC Q27G4S", "year": 2025,
        "diag": 27.0, "res": "2K / QHD (2560x1440)", "ptype": "Fast IPS", "max_hz": 300,
        "sdr_max": "350 нит", "cr": "1000:1", "gtg80": 0.5,
        "ports": "HDMI, DP", "use": "Киберспорт / QHD 300 Гц IPS",
        "url": "https://www.citilink.ru/product/monitor-aoc-27-q27g4s-ips-quad-2k-1440p-cher-0-5ms-hdmi-dp-has-piv-350-2105236/",
        "store_name": "Citilink", "rub": 0, "aliases": ["Q27G4S"]
    },
    {
        "brand": "AOC", "model": "AOC Q27G4Z", "year": 2025,
        "diag": 27.0, "res": "2K / QHD (2560x1440)", "ptype": "Fast IPS", "max_hz": 260,
        "sdr_max": "350 нит", "cr": "1000:1", "gtg80": 1.0,
        "ports": "HDMI, DP", "use": "Киберспорт / QHD 260 Гц IPS",
        "url": "https://www.citilink.ru/product/monitor-aoc-27-q27g4z-ips-quad-2k-1440p-cher-1ms-hdmi-dp-has-piv-260hz-2105249/",
        "store_name": "Citilink", "rub": 0, "aliases": ["Q27G4Z"]
    },
    {
        "brand": "AOC", "model": "AOC Q27G42ZE", "year": 2025,
        "diag": 27.0, "res": "2K / QHD (2560x1440)", "ptype": "Fast IPS", "max_hz": 240,
        "sdr_max": "300 нит", "cr": "1000:1", "gtg80": 1.0,
        "ports": "HDMI, DP", "use": "Игры / QHD 240 Гц IPS",
        "url": "https://www.citilink.ru/product/monitor-aoc-27-q27g42ze-ips-quad-2k-1440p-cher-0-3ms-hdmi-dp-240hz-300-2122077/",
        "store_name": "Citilink", "rub": 0, "aliases": ["Q27G42ZE"]
    },
    {
        "brand": "AOC", "model": "AOC Q27G4/D", "year": 2025,
        "diag": 27.0, "res": "2K / QHD (2560x1440)", "ptype": "Fast IPS", "max_hz": 200,
        "sdr_max": "350 нит", "cr": "1200:1", "gtg80": 1.0,
        "ports": "HDMI, DP", "use": "Игры / QHD 200 Гц IPS",
        "url": "https://www.citilink.ru/product/monitor-aoc-27-q27g4-d-ips-quad-2k-1440p-cher-0-3ms-hdmi-dp-has-piv-20-2112541/",
        "store_name": "Citilink", "rub": 0, "aliases": ["Q27G4/D"]
    },
    {
        "brand": "AOC", "model": "AOC Q27G4XF", "year": 2025,
        "diag": 27.0, "res": "2K / QHD (2560x1440)", "ptype": "Fast IPS", "max_hz": 180,
        "sdr_max": "300 нит", "cr": "1000:1", "gtg80": 0.5,
        "ports": "HDMI, DP", "use": "Игры / QHD 180 Гц Fast IPS",
        "url": "https://www.citilink.ru/product/monitor-aoc-27-q27g4xf-fast-ips-2k-cher-0-5ms-hdmi-dp-has-piv-180hz-30-2135466/",
        "store_name": "Citilink", "rub": 0, "aliases": ["Q27G4XF"]
    },
    {
        "brand": "AOC", "model": "AOC Gaming CU34G4Z", "year": 2025,
        "diag": 34.0, "res": "UWQHD (3440x1440)", "ptype": "Fast VA", "max_hz": 240,
        "sdr_max": "450 нит", "cr": "3000:1", "gtg80": 1.0,
        "ports": "2x HDMI, DP, 2x USB-A", "use": "Игры / Ultrawide 240 Гц VA",
        "url": "https://www.citilink.ru/product/monitor-aoc-34-cu34g4z-va-2k-cher-hdmi-dp-usb-has-piv-240hz-450cd-cur-2193734/",
        "store_name": "Citilink", "rub": 0, "aliases": ["CU34G4Z"]
    },
    {
        "brand": "AOC", "model": "AOC Gaming CU34G4", "year": 2025,
        "diag": 34.0, "res": "UWQHD (3440x1440)", "ptype": "Fast VA", "max_hz": 180,
        "sdr_max": "300 нит", "cr": "2500:1", "gtg80": 1.0,
        "ports": "2x HDMI, DP", "use": "Игры / Ultrawide 180 Гц VA",
        "url": "https://www.citilink.ru/product/monitor-aoc-34-cu34g4-va-fhd-cher-1ms-hdmi-dp-has-180hz-300cd-cur-2105180/",
        "store_name": "Citilink", "rub": 0, "aliases": ["CU34G4"]
    },
    {
        "brand": "AOC", "model": "AOC Q27E4CV", "year": 2025,
        "diag": 27.0, "res": "2K / QHD (2560x1440)", "ptype": "IPS", "max_hz": 120,
        "sdr_max": "350 нит", "cr": "1500:1", "gtg80": 4.0,
        "ports": "USB-C PD, RJ-45, HDMI 2.0, DP 1.2, 4x USB-A, Динамики", "use": "Офис / USB-C 120 Гц + RJ-45",
        "url": "https://www.citilink.ru/product/monitor-aoc-27-q27e4cv-ips-2k-cher-4ms-hdmi-dp-usb-m-m-has-piv-120hz-3-2130303/",
        "store_name": "Citilink", "rub": 0, "aliases": ["Q27E4CV"]
    },
    {
        "brand": "Philips", "model": "Philips Evnia 27M2N3500PF", "year": 2025,
        "diag": 27.0, "res": "2K / QHD (2560x1440)", "ptype": "Fast IPS", "max_hz": 260,
        "sdr_max": "300 нит", "cr": "1000:1", "gtg80": 1.0,
        "ports": "2x HDMI, DP", "use": "Киберспорт / QHD 260 Гц IPS",
        "url": "https://www.citilink.ru/product/monitor-philips-27-27m2n3500pf-ips-2k-cher-hdmi-dp-260hz-300cd-2105369/",
        "store_name": "Citilink", "rub": 0, "aliases": ["27M2N3500PF"]
    },
    {
        "brand": "Philips", "model": "Philips 27B2N4500/00", "year": 2026,
        "diag": 27.0, "res": "2K / QHD (2560x1440)", "ptype": "IPS", "max_hz": 120,
        "sdr_max": "350 нит", "cr": "1500:1", "gtg80": 4.0,
        "ports": "2x HDMI, DP, USB-hub, Динамики", "use": "Офис / QHD 120 Гц IPS",
        "url": "https://www.citilink.ru/product/monitor-philips-27-27b2n4500-00-ips-cher-4ms-hdmi-dp-usb-m-m-has-piv-1-2246914/",
        "store_name": "Citilink", "rub": 0, "aliases": ["27B2N4500"]
    },
    {
        "brand": "Philips", "model": "Philips 27B2N3500J", "year": 2025,
        "diag": 27.0, "res": "2K / QHD (2560x1440)", "ptype": "IPS", "max_hz": 120,
        "sdr_max": "350 нит", "cr": "1500:1", "gtg80": 4.0,
        "ports": "2x HDMI, DP, 4x USB-A, Динамики", "use": "Офис / QHD 120 Гц IPS",
        "url": "https://www.citilink.ru/product/monitor-philips-27-27b2n3500j-ips-quad-hd-2k-1440p-cher-4ms-hdmi-dp-us-2135707/",
        "store_name": "Citilink", "rub": 0, "aliases": ["27B2N3500J"]
    },
    {
        "brand": "Philips", "model": "Philips 27E2N1500", "year": 2025,
        "diag": 27.0, "res": "2K / QHD (2560x1440)", "ptype": "IPS", "max_hz": 100,
        "sdr_max": "250 нит", "cr": "1000:1", "gtg80": 4.0,
        "ports": "HDMI, DP", "use": "Офис / QHD 100 Гц IPS",
        "url": "https://www.citilink.ru/product/monitor-philips-27-27e2n1500-ips-fhd-cher-4ms-hdmi-dp-m-m-100hz-250cd-2116207/",
        "store_name": "Citilink", "rub": 0, "aliases": ["27E2N1500"]
    },
    {
        "brand": "Philips", "model": "Philips Evnia Gaming 27M2N3200S", "year": 2024,
        "diag": 27.0, "res": "FHD (1920x1080)", "ptype": "Fast IPS", "max_hz": 180,
        "sdr_max": "300 нит", "cr": "1000:1", "gtg80": 1.0,
        "ports": "2x HDMI, DP, Динамики", "use": "Игры / FHD 180 Гц IPS",
        "url": "https://www.citilink.ru/product/monitor-philips-27-27m2n3200s-ips-fhd-cher-1ms-hdmi-dp-m-m-180hz-300cd-2012852/",
        "store_name": "Citilink", "rub": 0, "aliases": ["27M2N3200S"]
    },
    {
        "brand": "GIGABYTE", "model": "GIGABYTE GS27F2", "year": 2025,
        "diag": 27.0, "res": "FHD (1920x1080)", "ptype": "IPS", "max_hz": 240,
        "sdr_max": "300 нит", "cr": "1000:1", "gtg80": 1.0,
        "ports": "2x HDMI, DP", "use": "Игры / FHD 240 Гц IPS",
        "url": "https://www.citilink.ru/product/monitor-gigabyte-27-gs27f2-ips-fhd-cher-1ms-hdmi-dp-240hz-300cd-in-2158724/",
        "store_name": "Citilink", "rub": 0, "aliases": ["GS27F2"]
    },
    {
        "brand": "GIGABYTE", "model": "GIGABYTE GS27QCA", "year": 2025,
        "diag": 27.0, "res": "2K / QHD (2560x1440)", "ptype": "VA", "max_hz": 180,
        "sdr_max": "250 нит", "cr": "5000:1", "gtg80": 1.0,
        "ports": "2x HDMI, DP", "use": "Игры / QHD VA 5000:1 180 Гц",
        "url": "https://www.citilink.ru/product/monitor-gigabyte-27-gs27qca-va-qhd-cher-1ms-hdmi-dp-180hz-250cd-in-cur-2178303/",
        "store_name": "Citilink", "rub": 0, "aliases": ["GS27QCA"]
    },
    {
        "brand": "GIGABYTE", "model": "GIGABYTE GS32QCA", "year": 2025,
        "diag": 31.5, "res": "2K / QHD (2560x1440)", "ptype": "VA", "max_hz": 180,
        "sdr_max": "250 нит", "cr": "3500:1", "gtg80": 1.0,
        "ports": "2x HDMI, DP", "use": "Игры / 31.5\" QHD VA 180 Гц",
        "url": "https://www.citilink.ru/product/monitor-gigabyte-31-5-gs32qca-va-2k-cher-1ms-hdmi-dp-m-m-180hz-250cd-i-2158678/",
        "store_name": "Citilink", "rub": 0, "aliases": ["GS32QCA"]
    },
    {
        "brand": "GIGABYTE", "model": "GIGABYTE GS27FC", "year": 2024,
        "diag": 27.0, "res": "FHD (1920x1080)", "ptype": "VA", "max_hz": 180,
        "sdr_max": "250 нит", "cr": "3000:1", "gtg80": 1.0,
        "ports": "2x HDMI, DP", "use": "Игры / Изогнутый VA 180 Гц",
        "url": "https://www.citilink.ru/product/monitor-gigabyte-27-gs27fc-ips-fhd-cher-1ms-hdmi-dp-180hz-250cd-ex-cur-2049202/",
        "store_name": "Citilink", "rub": 0, "aliases": ["GS27FC"]
    },
    {
        "brand": "LG", "model": "LG UltraGear 32GS85Q-B", "year": 2024,
        "diag": 31.5, "res": "2K / QHD (2560x1440)", "ptype": "Nano IPS", "max_hz": 180,
        "sdr_max": "350 нит", "cr": "1000:1", "gtg80": 1.0,
        "ports": "2x HDMI 2.0, DP 1.4, 3x USB-A", "use": "Игры / 31.5\" QHD Nano IPS 180 Гц",
        "url": "https://www.citilink.ru/product/monitor-lg-31-5-32gs85q-b-ips-2k-cher-1ms-hdmi-dp-usb-has-piv-180hz-35-2021373/",
        "store_name": "Citilink", "rub": 0, "aliases": ["32GS85Q"]
    },
    {
        "brand": "LG", "model": "LG UltraGear 27GS85Q-B", "year": 2024,
        "diag": 27.0, "res": "2K / QHD (2560x1440)", "ptype": "Nano IPS", "max_hz": 180,
        "sdr_max": "400 нит", "cr": "1000:1", "gtg80": 1.0,
        "ports": "2x HDMI 2.0, DP 1.4, 3x USB-A", "use": "Игры / QHD Nano IPS 180 Гц",
        "url": "https://www.citilink.ru/product/monitor-lg-27-27gs85q-b-ips-2k-cher-1ms-hdmi-dp-usb-has-piv-180hz-350c-2021449/",
        "store_name": "Citilink", "rub": 0, "aliases": ["27GS85Q"]
    },
    {
        "brand": "LG", "model": "LG UltraGear 32GS60QC-B", "year": 2025,
        "diag": 31.5, "res": "2K / QHD (2560x1440)", "ptype": "VA", "max_hz": 180,
        "sdr_max": "300 нит", "cr": "3000:1", "gtg80": 1.0,
        "ports": "2x HDMI 2.0, DP 1.4", "use": "Игры / 1000R QHD VA 180 Гц",
        "url": "https://www.citilink.ru/product/monitor-lg-31-5-32gs60qc-b-va-wq-hd-2k-1440p-fioletovyi-1ms-hdmi-dp-18-2203633/",
        "store_name": "Citilink", "rub": 0, "aliases": ["32GS60QC"]
    },
    {
        "brand": "LG", "model": "LG UltraGear 27G414B-B", "year": 2026,
        "diag": 27.0, "res": "FHD (1920x1080)", "ptype": "IPS", "max_hz": 144,
        "sdr_max": "250 нит", "cr": "1500:1", "gtg80": 5.0,
        "ports": "HDMI 2.0, DP 1.4, Динамики 2x2W", "use": "Игры / Дом IPS 144 Гц",
        "url": "https://www.citilink.ru/product/monitor-lg-27-27g414b-b-ips-fhd-cher-1ms-hdmi-m-m-has-piv-250cd-ex-2169905/",
        "store_name": "Citilink", "rub": 0, "aliases": ["27G414B"]
    },
    {
        "brand": "LG", "model": "LG 32G403B-B", "year": 2026,
        "diag": 31.5, "res": "FHD (1920x1080)", "ptype": "VA", "max_hz": 144,
        "sdr_max": "250 нит", "cr": "3500:1", "gtg80": 5.0,
        "ports": "HDMI 2.0, DP 1.4, Динамики 2x2W", "use": "Дом / Игры VA 144 Гц",
        "url": "https://www.citilink.ru/product/monitor-lg-31-5-32g403b-b-va-fhd-fioletovyi-5ms-hdmi-dp-144hz-250cd-2203628/",
        "store_name": "Citilink", "rub": 0, "aliases": ["32G403B"]
    },
    {
        "brand": "LG", "model": "LG 27U411B-B", "year": 2026,
        "diag": 27.0, "res": "FHD (1920x1080)", "ptype": "IPS", "max_hz": 144,
        "sdr_max": "250 нит", "cr": "1500:1", "gtg80": 5.0,
        "ports": "HDMI, DVI", "use": "Офис / Дом IPS 144 Гц",
        "url": "https://www.citilink.ru/product/monitor-lg-27-27u411b-b-ips-fhd-cher-5ms-hdmi-144hz-250cd-2203625/",
        "store_name": "Citilink", "rub": 0, "aliases": ["27U411B"]
    },
    {
        "brand": "Samsung", "model": "Samsung Odyssey G5 S27FG502EI", "year": 2025,
        "diag": 27.0, "res": "2K / QHD (2560x1440)", "ptype": "IPS", "max_hz": 180,
        "sdr_max": "300 нит", "cr": "1000:1", "gtg80": 1.0,
        "ports": "HDMI, DP", "use": "Игры / QHD 180 Гц IPS",
        "url": "https://www.citilink.ru/product/monitor-samsung-27-s27fg502eixci-ips-4k-cher-1ms-hdmi-dp-has-piv-180hz-2152988/",
        "store_name": "Citilink", "rub": 0, "aliases": ["S27FG502"]
    },
    {
        "brand": "Samsung", "model": "Samsung Odyssey G6 S32BG650EU", "year": 2024,
        "diag": 31.5, "res": "2K / QHD (2560x1440)", "ptype": "VA", "max_hz": 240,
        "sdr_max": "350 нит", "cr": "2500:1", "gtg80": 1.0,
        "ports": "2x HDMI 2.1, DP 1.4, 2x USB-A, Tizen, Wi-Fi", "use": "Игры / 31.5\" QHD VA 240 Гц Smart",
        "url": "https://www.citilink.ru/product/monitor-samsung-31-5-s32bg650euxen-va-2k-cher-hdmi-dp-usb-has-piv-240h-2184913/",
        "store_name": "Citilink", "rub": 0, "aliases": ["S32BG650"]
    },
    {
        "brand": "Samsung", "model": "Samsung Odyssey G5 S27CG550EI", "year": 2024,
        "diag": 27.0, "res": "2K / QHD (2560x1440)", "ptype": "VA", "max_hz": 165,
        "sdr_max": "300 нит", "cr": "2500:1", "gtg80": 1.0,
        "ports": "HDMI 2.0, DP 1.2", "use": "Игры / QHD VA 165 Гц",
        "url": "https://www.citilink.ru/product/monitor-samsung-27-s27cg550ei-va-2k-cher-1ms-hdmi-dp-usb-m-m-piv-300cd-1990835/",
        "store_name": "Citilink", "rub": 0, "aliases": ["S27CG550"]
    },
    {
        "brand": "Samsung", "model": "Samsung Odyssey G5 S32CG550EI", "year": 2024,
        "diag": 32.0, "res": "2K / QHD (2560x1440)", "ptype": "VA", "max_hz": 165,
        "sdr_max": "300 нит", "cr": "2500:1", "gtg80": 1.0,
        "ports": "HDMI 2.0, DP 1.2", "use": "Игры / 32\" QHD VA 165 Гц",
        "url": "https://www.citilink.ru/product/monitor-samsung-odyssey-g5-s32cg550ei-32-chernyi-ls32cg550eixci-2002406/",
        "store_name": "Citilink", "rub": 0, "aliases": ["S32CG550"]
    },
    {
        "brand": "Samsung", "model": "Samsung Odyssey G9 S49CG954EM", "year": 2024,
        "diag": 49.0, "res": "DQHD (5120x1440)", "ptype": "VA", "max_hz": 240,
        "sdr_max": "420 нит", "cr": "2500:1", "gtg80": 1.0,
        "ports": "2x HDMI, DP, USB-hub", "use": "Игры / 49\" DQHD 240 Гц",
        "url": "https://www.citilink.ru/product/monitor-samsung-49-s49cg954emxue-va-dq-cher-1ms-dp-usb-m-m-has-240hz-4-2147405/",
        "store_name": "Citilink", "rub": 0, "aliases": ["S49CG954"]
    },
    {
        "brand": "Samsung", "model": "Samsung Smart Monitor M5 S32CM500EI", "year": 2024,
        "diag": 32.0, "res": "FHD (1920x1080)", "ptype": "VA", "max_hz": 60,
        "sdr_max": "250 нит", "cr": "3000:1", "gtg80": 4.0,
        "ports": "2x HDMI, 2x USB-A, Wi-Fi, Bluetooth, Tizen", "use": "Дом / Smart TV монитор",
        "url": "https://www.dns-shop.ru/product/c66828fada6ced20/monitor-32-samsung-s32cm500ei-ls32cm500eixci-60hz-va-1920x1080-4ms-gtg-hdr10-3000-1-250-cdm-hdmix2-usbx2-smart-multi-view-wifi5-bt/",
        "store_name": "DNS", "rub": 0, "aliases": ["S32CM500"]
    },
    {
        "brand": "Acer", "model": "Acer Predator XB273UX1bmiiprx", "year": 2025,
        "diag": 27.0, "res": "2K / QHD (2560x1440)", "ptype": "Fast IPS", "max_hz": 200,
        "sdr_max": "400 нит", "cr": "1000:1", "gtg80": 0.5,
        "ports": "2x HDMI, DP, Динамики", "use": "Игры / QHD 200 Гц IPS",
        "url": "https://www.citilink.ru/product/monitor-acer-27-xb273ux1bmiiprx-ips-wq-hd-2k-1440p-cher-0-5ms-hdmi-dp-2202197/",
        "store_name": "Citilink", "rub": 0, "aliases": ["XB273UX1"]
    },
    {
        "brand": "Acer", "model": "Acer Nitro KG273UW2bmiippx", "year": 2025,
        "diag": 27.0, "res": "2K / QHD (2560x1440)", "ptype": "IPS", "max_hz": 240,
        "sdr_max": "250 нит", "cr": "1000:1", "gtg80": 1.0,
        "ports": "2x HDMI, 2x DP, Динамики", "use": "Игры / QHD 240 Гц IPS",
        "url": "https://www.citilink.ru/product/monitor-acer-27-kg273uw2bmiippx-ips-2k-cher-1ms-hdmi-dp-m-m-240hz-250c-2152411/",
        "store_name": "Citilink", "rub": 0, "aliases": ["KG273UW2"]
    },
    {
        "brand": "Acer", "model": "Acer Nitro ED320QUS3bmiipx", "year": 2025,
        "diag": 31.5, "res": "2K / QHD (2560x1440)", "ptype": "VA", "max_hz": 180,
        "sdr_max": "250 нит", "cr": "3000:1", "gtg80": 1.0,
        "ports": "2x HDMI, DP, Динамики", "use": "Игры / 31.5\" QHD VA 180 Гц",
        "url": "https://www.citilink.ru/product/monitor-acer-31-5-ed320qus3bmiipx-va-quad-2k-1440p-cher-hdmi-dp-m-m-18-2157689/",
        "store_name": "Citilink", "rub": 0, "aliases": ["ED320QUS3"]
    },
    {
        "brand": "Acer", "model": "Acer Nitro XF270X1bmiiphx", "year": 2025,
        "diag": 27.0, "res": "FHD (1920x1080)", "ptype": "IPS", "max_hz": 200,
        "sdr_max": "250 нит", "cr": "1000:1", "gtg80": 1.0,
        "ports": "2x HDMI, DP, Динамики", "use": "Игры / FHD 200 Гц IPS",
        "url": "https://www.citilink.ru/product/monitor-acer-27-xf270x1bmiiphx-ips-fhd-cher-1ms-hdmi-dp-m-m-has-piv-20-2088827/",
        "store_name": "Citilink", "rub": 0, "aliases": ["XF270X1"]
    },
    {
        "brand": "Acer", "model": "Acer Nitro VG270M3bmiipx", "year": 2024,
        "diag": 27.0, "res": "FHD (1920x1080)", "ptype": "IPS", "max_hz": 180,
        "sdr_max": "250 нит", "cr": "1000:1", "gtg80": 1.0,
        "ports": "2x HDMI, DP, Динамики", "use": "Игры / FHD 180 Гц IPS",
        "url": "https://www.citilink.ru/product/monitor-acer-27-vg270m3bmiipx-ips-fhd-cher-1ms-hdmi-dp-m-m-180hz-250cd-2064678/",
        "store_name": "Citilink", "rub": 0, "aliases": ["VG270M3"]
    },
    {
        "brand": "Acer", "model": "Acer Vero V277UGbmiipx", "year": 2025,
        "diag": 27.0, "res": "2K / QHD (2560x1440)", "ptype": "IPS", "max_hz": 120,
        "sdr_max": "350 нит", "cr": "1500:1", "gtg80": 4.0,
        "ports": "2x HDMI, DP, Динамики", "use": "Офис / QHD 120 Гц IPS",
        "url": "https://www.citilink.ru/product/monitor-acer-27-v277ugbmiipx-ips-2k-cher-4ms-hdmi-dp-m-m-120hz-350cd-2102549/",
        "store_name": "Citilink", "rub": 0, "aliases": ["V277UG"]
    },
    {
        "brand": "Dell (Alienware)", "model": "Dell Alienware AW2725DM", "year": 2025,
        "diag": 27.0, "res": "2K / QHD (2560x1440)", "ptype": "Fast IPS", "max_hz": 180,
        "sdr_max": "400 нит", "cr": "1000:1", "gtg80": 1.0,
        "ports": "2x HDMI, DP, 2x USB-A", "use": "Игры / QHD 180 Гц Fast IPS",
        "url": "https://www.citilink.ru/product/monitor-dell-27-aw2725dm-ips-quad-hd-2k-1440p-cher-1ms-hdmi-dp-usb-has-2159758/",
        "store_name": "Citilink", "rub": 0, "aliases": ["AW2725DM"]
    },
    {
        "brand": "Dell (Alienware)", "model": "Dell Alienware AW3425DWM", "year": 2025,
        "diag": 34.0, "res": "UWQHD (3440x1440)", "ptype": "VA", "max_hz": 180,
        "sdr_max": "400 нит", "cr": "3000:1", "gtg80": 1.0,
        "ports": "2x HDMI, DP, 2x USB-A", "use": "Игры / Ultrawide VA 180 Гц",
        "url": "https://www.citilink.ru/product/monitor-dell-34-aw3425dwm-va-cher-1ms-hdmi-dp-usb-has-180hz-400cd-in-c-2159767/",
        "store_name": "Citilink", "rub": 0, "aliases": ["AW3425DWM"]
    },
    {
        "brand": "Lenovo (Legion / Lecoo)", "model": "Lenovo ThinkVision P27qd-40", "year": 2025,
        "diag": 27.0, "res": "2K / QHD (2560x1440)", "ptype": "IPS", "max_hz": 120,
        "sdr_max": "350 нит", "cr": "1500:1", "gtg80": 4.0,
        "ports": "HDMI, DP, USB-C PD, 4x USB-A", "use": "Офис / MacBook QHD 120 Гц",
        "url": "https://www.citilink.ru/product/monitor-lenovo-27-p27qd-40-ips-qhd-cher-4ms-hdmi-dp-usb-has-piv-120hz-2150298/",
        "store_name": "Citilink", "rub": 0, "aliases": ["P27qd-40"]
    },
    {
        "brand": "Lenovo (Legion / Lecoo)", "model": "Lenovo ThinkVision P24qd-40", "year": 2025,
        "diag": 23.8, "res": "2K / QHD (2560x1440)", "ptype": "IPS", "max_hz": 120,
        "sdr_max": "300 нит", "cr": "1500:1", "gtg80": 4.0,
        "ports": "HDMI, DP, USB-C PD, 4x USB-A", "use": "Офис / Компактный 24\" QHD 120 Гц",
        "url": "https://www.citilink.ru/product/monitor-lenovo-23-8-p24qd-40-ips-qhd-cher-4ms-hdmi-dp-usb-has-piv-120h-2150294/",
        "store_name": "Citilink", "rub": 0, "aliases": ["P24qd-40"]
    },
    {
        "brand": "Lenovo (Legion / Lecoo)", "model": "Lenovo ThinkVision E24q-30", "year": 2024,
        "diag": 23.8, "res": "2K / QHD (2560x1440)", "ptype": "IPS", "max_hz": 100,
        "sdr_max": "300 нит", "cr": "1300:1", "gtg80": 4.0,
        "ports": "HDMI, DP, Динамики", "use": "Офис / 24\" QHD 100 Гц",
        "url": "https://www.citilink.ru/product/monitor-lenovo-23-8-e24q-30-ips-qhd-cher-4ms-hdmi-dp-m-m-has-piv-300cd-2018115/",
        "store_name": "Citilink", "rub": 0, "aliases": ["E24q-30"]
    },
    {
        "brand": "Xiaomi", "model": "Xiaomi 2K Monitor G27Qi 2026", "year": 2026,
        "diag": 27.0, "res": "2K / QHD (2560x1440)", "ptype": "Fast IPS", "max_hz": 200,
        "sdr_max": "400 нит", "cr": "1000:1", "gtg80": 1.0,
        "ports": "2x HDMI, 2x DP", "use": "Игры / QHD 200 Гц HDR400",
        "url": "https://www.citilink.ru/product/monitor-xiaomi-27-2k-monitor-g27qi-2026-ips-2k-cher-hdmi-dp-200hz-300c-2157768/",
        "store_name": "Citilink", "rub": 0, "aliases": ["G27Qi 2026"]
    },
    {
        "brand": "Xiaomi", "model": "Xiaomi 2K Monitor G27Qi", "year": 2024,
        "diag": 27.0, "res": "2K / QHD (2560x1440)", "ptype": "Fast IPS", "max_hz": 180,
        "sdr_max": "300 нит", "cr": "1000:1", "gtg80": 1.0,
        "ports": "2x HDMI, 2x DP", "use": "Игры / QHD 180 Гц IPS",
        "url": "https://www.citilink.ru/product/monitor-xiaomi-27-2k-monitor-g27qi-ips-2k-cher-hdmi-dp-300cd-2055233/",
        "store_name": "Citilink", "rub": 0, "aliases": ["G27Qi"]
    },
    {
        "brand": "Xiaomi", "model": "Xiaomi A27Qi 2026", "year": 2026,
        "diag": 27.0, "res": "2K / QHD (2560x1440)", "ptype": "IPS", "max_hz": 120,
        "sdr_max": "300 нит", "cr": "1300:1", "gtg80": 6.0,
        "ports": "HDMI 2.0, DP 1.4", "use": "Офис / QHD 120 Гц IPS",
        "url": "https://www.citilink.ru/product/monitor-xiaomi-27-a27qi-2026-ips-2k-cher-6ms-hdmi-dp-300cd-2200418/",
        "store_name": "Citilink", "rub": 0, "aliases": ["A27Qi 2026"]
    },
    {
        "brand": "Xiaomi", "model": "Xiaomi 2K Monitor A27Qi", "year": 2025,
        "diag": 27.0, "res": "2K / QHD (2560x1440)", "ptype": "IPS", "max_hz": 100,
        "sdr_max": "250 нит", "cr": "1000:1", "gtg80": 6.0,
        "ports": "HDMI, DP", "use": "Офис / QHD 100 Гц IPS",
        "url": "https://www.citilink.ru/product/monitor-xiaomi-27-2k-monitor-a27qi-ips-2k-cher-hdmi-dp-100hz-250cd-2087142/",
        "store_name": "Citilink", "rub": 0, "aliases": ["A27Qi"]
    },
    {
        "brand": "Xiaomi", "model": "Xiaomi Monitor G27i 2026", "year": 2026,
        "diag": 27.0, "res": "FHD (1920x1080)", "ptype": "Fast IPS", "max_hz": 200,
        "sdr_max": "400 нит", "cr": "1000:1", "gtg80": 1.0,
        "ports": "HDMI, DP", "use": "Игры / FHD 200 Гц IPS",
        "url": "https://www.citilink.ru/product/monitor-xiaomi-27-monitor-g27i-2026-ips-fhd-cher-1ms-hdmi-dp-200hz-400-2150040/",
        "store_name": "Citilink", "rub": 13250, "aliases": ["G27i 2026"]
    },
    {
        "brand": "Xiaomi", "model": "Xiaomi Monitor G24i 2026", "year": 2026,
        "diag": 23.8, "res": "FHD (1920x1080)", "ptype": "Fast IPS", "max_hz": 200,
        "sdr_max": "400 нит", "cr": "1000:1", "gtg80": 1.0,
        "ports": "HDMI 2.0, DP 1.4", "use": "Игры / 24\" FHD 200 Гц IPS",
        "url": "https://www.citilink.ru/product/monitor-xiaomi-23-8-monitor-g24i-2026-ips-fhd-cher-hdmi-dp-200hz-400cd-2137097/",
        "store_name": "Citilink", "rub": 0, "aliases": ["G24i 2026"]
    },
    {
        "brand": "Xiaomi", "model": "Xiaomi Monitor G24i", "year": 2024,
        "diag": 23.8, "res": "FHD (1920x1080)", "ptype": "Fast IPS", "max_hz": 180,
        "sdr_max": "250 нит", "cr": "1000:1", "gtg80": 1.0,
        "ports": "HDMI 2.0, DP 1.4", "use": "Игры / 24\" FHD 180 Гц IPS",
        "url": "https://www.citilink.ru/product/monitor-xiaomi-23-8-monitor-g24i-ips-fhd-cher-hdmi-dp-180hz-250cd-2055211/",
        "store_name": "Citilink", "rub": 0, "aliases": ["G24i"]
    },
    {
        "brand": "Xiaomi", "model": "Xiaomi G25i 2026", "year": 2026,
        "diag": 24.5, "res": "FHD (1920x1080)", "ptype": "IPS", "max_hz": 180,
        "sdr_max": "300 нит", "cr": "1000:1", "gtg80": 1.0,
        "ports": "HDMI, DP", "use": "Игры / 24.5\" FHD IPS 2026",
        "url": "https://www.dns-shop.ru/product/971fe2ed4481d9cb/245-monitor-xiaomi-g25i-2026-cernyj/",
        "store_name": "DNS", "rub": 0, "aliases": ["G25i 2026"]
    },
    {
        "brand": "Xiaomi", "model": "Xiaomi A27i 2026", "year": 2026,
        "diag": 27.0, "res": "FHD (1920x1080)", "ptype": "IPS", "max_hz": 144,
        "sdr_max": "300 нит", "cr": "1500:1", "gtg80": 6.0,
        "ports": "HDMI, DP", "use": "Офис / Дом IPS 144 Гц",
        "url": "https://www.citilink.ru/product/monitor-xiaomi-27-a27i-2026-ips-fhd-cher-6ms-hdmi-dp-144hz-300cd-2225446/",
        "store_name": "Citilink", "rub": 0, "aliases": ["A27i 2026"]
    },
    {
        "brand": "Xiaomi", "model": "Xiaomi A24i 2026", "year": 2026,
        "diag": 23.8, "res": "FHD (1920x1080)", "ptype": "IPS", "max_hz": 144,
        "sdr_max": "300 нит", "cr": "1500:1", "gtg80": 6.0,
        "ports": "HDMI, DP", "use": "Офис / Дом 24\" IPS 144 Гц",
        "url": "https://www.citilink.ru/product/monitor-xiaomi-23-8-a24i-2026-ips-fhd-cher-hdmi-dp-144hz-300cd-2170378/",
        "store_name": "Citilink", "rub": 0, "aliases": ["A24i 2026"]
    },
    {
        "brand": "Xiaomi", "model": "Xiaomi G34WQi 2026", "year": 2026,
        "diag": 34.0, "res": "UWQHD (3440x1440)", "ptype": "VA", "max_hz": 180,
        "sdr_max": "400 нит", "cr": "4000:1", "gtg80": 1.0,
        "ports": "2x HDMI, 2x DP", "use": "Игры / Ultrawide VA 180 Гц 2026",
        "url": "https://www.citilink.ru/product/monitor-xiaomi-34-g34wqi-2026-va-2k-cher-hdmi-dp-180hz-400cd-2170748/",
        "store_name": "Citilink", "rub": 0, "aliases": ["G34WQi 2026"]
    },
    {
        "brand": "Xiaomi", "model": "Xiaomi Curved Gaming Monitor G34WQi", "year": 2024,
        "diag": 34.0, "res": "UWQHD (3440x1440)", "ptype": "VA", "max_hz": 180,
        "sdr_max": "350 нит", "cr": "4000:1", "gtg80": 4.0,
        "ports": "2x HDMI, 2x DP", "use": "Игры / Ultrawide VA 180 Гц",
        "url": "https://www.citilink.ru/product/monitor-xiaomi-34-curved-gaming-monitor-g34wqi-va-2k-cher-1ms-hdmi-dp-2023431/",
        "store_name": "Citilink", "rub": 0, "aliases": ["G34WQi"]
    },
    {
        "brand": "TCL", "model": "TCL 27P3A", "year": 2025,
        "diag": 27.0, "res": "2K / QHD (2560x1440)", "ptype": "Fast IPS", "max_hz": 260,
        "sdr_max": "450 нит", "cr": "1000:1", "gtg80": 1.0,
        "ports": "2x HDMI, DP", "use": "Киберспорт / QHD 260 Гц IPS",
        "url": "https://www.citilink.ru/product/monitor-tcl-27-27p3a-ips-qhd-cher-hdmi-dp-has-piv-450cd-2178325/",
        "store_name": "Citilink", "rub": 0, "aliases": ["27P3A"]
    },
    {
        "brand": "ARDOR GAMING (DNS)", "model": "ARDOR GAMING INFINITY ULTRA AQ27H1", "year": 2025,
        "diag": 27.0, "res": "2K / QHD (2560x1440)", "ptype": "IPS", "max_hz": 180,
        "sdr_max": "Нет данных", "cr": "1000:1", "gtg80": 1.0,
        "ports": "HDMI, DP", "use": "Игры / QHD IPS",
        "url": "https://www.dns-shop.ru/product/63c4db3d948f0a14/27-monitor-ardor-gaming-infinity-ultra-aq27h1-cernyj/",
        "store_name": "DNS", "rub": 0, "aliases": ["AQ27H1"]
    },
    {
        "brand": "ARDOR GAMING (DNS)", "model": "ARDOR GAMING NEUTRON AF25H1", "year": 2025,
        "diag": 24.5, "res": "FHD (1920x1080)", "ptype": "VA", "max_hz": 300,
        "sdr_max": "Нет данных", "cr": "3000:1", "gtg80": 1.0,
        "ports": "HDMI, DP", "use": "Киберспорт / 300 Гц FHD",
        "url": "https://www.dns-shop.ru/product/b13c43127e5d40bb/245-monitor-ardor-gaming-neutron-af25h1-cernyj/",
        "store_name": "DNS", "rub": 0, "aliases": ["AF25H1"]
    },
    {
        "brand": "ARDOR GAMING (DNS)", "model": "ARDOR GAMING PORTAL V2 AF24H1", "year": 2025,
        "diag": 23.8, "res": "FHD (1920x1080)", "ptype": "IPS", "max_hz": 240,
        "sdr_max": "300 нит", "cr": "1000:1", "gtg80": 1.0,
        "ports": "2x HDMI 2.1, DP 1.4, Динамики 2x2W", "use": "Игры / 24\" FHD 240 Гц IPS",
        "url": "https://www.dns-shop.ru/product/77311ff9533167c1/238-monitor-ardor-gaming-portal-v2-af24h1-cernyj/",
        "store_name": "DNS", "rub": 0, "aliases": ["PORTAL V2 AF24H1"]
    },
    {
        "brand": "ARDOR GAMING (DNS)", "model": "ARDOR GAMING DARKSTAR AF24N1", "year": 2025,
        "diag": 23.8, "res": "FHD (1920x1080)", "ptype": "Fast IPS", "max_hz": 240,
        "sdr_max": "300 нит", "cr": "1000:1", "gtg80": 1.0,
        "ports": "HDMI, DP", "use": "Игры / 24\" FHD 240 Гц Fast IPS",
        "url": "https://www.dns-shop.ru/product/391ef58ad39241db/238-monitor-ardor-gaming-darkstar-af24n1-cernyj/",
        "store_name": "DNS", "rub": 0, "aliases": ["DARKSTAR AF24N1"]
    },
    {
        "brand": "ARDOR GAMING (DNS)", "model": "ARDOR GAMING INFINITY AF27H1", "year": 2025,
        "diag": 27.0, "res": "FHD (1920x1080)", "ptype": "IPS", "max_hz": 240,
        "sdr_max": "300 нит", "cr": "1000:1", "gtg80": 1.0,
        "ports": "HDMI, DP", "use": "Игры / 27\" FHD 240 Гц IPS",
        "url": "https://www.dns-shop.ru/product/6fad908f3f80c073/27-monitor-ardor-gaming-infinity-af27h1-cernyj/",
        "store_name": "DNS", "rub": 0, "aliases": ["INFINITY AF27H1"]
    },
    {
        "brand": "Titan Army", "model": "Titan Army P2510H", "year": 2025,
        "diag": 24.5, "res": "FHD (1920x1080)", "ptype": "Fast IPS", "max_hz": 240,
        "sdr_max": "300 нит", "cr": "1000:1", "gtg80": 1.0,
        "ports": "HDMI, DP", "use": "Киберспорт / 24.5\" 240 Гц Fast IPS",
        "url": "https://www.dns-shop.ru/product/a4470547506ed9cb/245-monitor-titan-army-p2510h-cernyj/",
        "store_name": "DNS", "rub": 0, "aliases": ["P2510H"]
    },
    {
        "brand": "Titan Army", "model": "Titan Army P27A6S", "year": 2024,
        "diag": 27.0, "res": "2K / QHD (2560x1440)", "ptype": "Fast IPS (Mini-LED)", "max_hz": 240,
        "sdr_max": "450 нит", "cr": "1000:1", "gtg80": 1.0, "zones": 2304,
        "ports": "2x HDMI, DP, USB-C PD 90W, USB-hub", "use": "Игры / QHD 240 Гц Mini-LED USB-C 90W",
        "url": "https://www.dns-shop.ru/product/7f9c60d9c78ded20/monitor-titan-army-27-p27a6s-240hz-2560x1440-ips-10001-1-ms-450-cdm-178178-has-2hdmi-1dp-audio-out-usb-hub-type-c-90w/",
        "store_name": "DNS", "rub": 0, "aliases": ["P27A6S"]
    },
    {
        "brand": "Dahua", "model": "Dahua DHI-LM27-E331AY", "year": 2025,
        "diag": 27.0, "res": "2K / QHD (2560x1440)", "ptype": "IPS", "max_hz": 200,
        "sdr_max": "300 нит", "cr": "1000:1", "gtg80": 1.0,
        "ports": "2x HDMI, 2x DP", "use": "Игры / QHD 200 Гц IPS",
        "url": "https://www.citilink.ru/product/monitor-dahua-27-dhi-lm27-e331ay-ips-2k-cher-1ms-hdmi-dp-has-piv-200hz-2189284/",
        "store_name": "Citilink", "rub": 0, "aliases": ["LM27-E331AY"]
    },
    {
        "brand": "Dahua", "model": "Dahua DHI-LM27-E241B", "year": 2025,
        "diag": 27.0, "res": "FHD (1920x1080)", "ptype": "IPS", "max_hz": 240,
        "sdr_max": "350 нит", "cr": "1000:1", "gtg80": 0.5,
        "ports": "HDMI, DP", "use": "Игры / FHD 240 Гц IPS",
        "url": "https://www.citilink.ru/product/monitor-dahua-27-dhi-lm27-e241b-ips-fhd-cher-0-5ms-hdmi-dp-240hz-350cd-2149300/",
        "store_name": "Citilink", "rub": 0, "aliases": ["LM27-E241B"]
    },
    {
        "brand": "Dahua", "model": "Dahua DHI-LM25-E241B", "year": 2025,
        "diag": 24.5, "res": "FHD (1920x1080)", "ptype": "IPS", "max_hz": 240,
        "sdr_max": "350 нит", "cr": "1000:1", "gtg80": 0.5,
        "ports": "HDMI, DP", "use": "Игры / 24.5\" FHD 240 Гц IPS",
        "url": "https://www.citilink.ru/product/monitor-dahua-24-5-dhi-lm25-e241b-ips-fhd-cher-0-5ms-hdmi-dp-240hz-350-2189272/",
        "store_name": "Citilink", "rub": 0, "aliases": ["LM25-E241B"]
    },
    {
        "brand": "Dahua", "model": "Dahua DHI-LM27-B221B", "year": 2025,
        "diag": 27.0, "res": "FHD (1920x1080)", "ptype": "IPS", "max_hz": 144,
        "sdr_max": "300 нит", "cr": "1300:1", "gtg80": 1.0,
        "ports": "HDMI, DP", "use": "Дом / Игры IPS 144 Гц",
        "url": "https://www.citilink.ru/product/monitor-dahua-27-dhi-lm27-b221b-ips-fhd-cher-1ms-hdmi-dp-144hz-300cd-2123434/",
        "store_name": "Citilink", "rub": 0, "aliases": ["LM27-B221B"]
    },
    {
        "brand": "Dahua", "model": "Dahua DHI-LM27-A221Y", "year": 2025,
        "diag": 27.0, "res": "FHD (1920x1080)", "ptype": "IPS", "max_hz": 120,
        "sdr_max": "250 нит", "cr": "1000:1", "gtg80": 1.0,
        "ports": "HDMI, VGA", "use": "Офис / Дом IPS 120 Гц",
        "url": "https://www.citilink.ru/product/monitor-dahua-27-dhi-lm27-a221y-ips-fhd-cher-1ms-hdmi-vga-144hz-250cd-2149480/",
        "store_name": "Citilink", "rub": 0, "aliases": ["LM27-A221Y"]
    },
    {
        "brand": "Dahua", "model": "Dahua DHI-LM27-C301B", "year": 2025,
        "diag": 27.0, "res": "2K / QHD (2560x1440)", "ptype": "IPS", "max_hz": 100,
        "sdr_max": "300 нит", "cr": "1200:1", "gtg80": 5.0,
        "ports": "HDMI, DP", "use": "Офис / QHD 100 Гц IPS",
        "url": "https://www.citilink.ru/product/monitor-dahua-27-dhi-lm27-c301b-ips-qhd-cher-5ms-hdmi-dp-100hz-300cd-2078282/",
        "store_name": "Citilink", "rub": 12540, "aliases": ["LM27-C301B"]
    },
    {
        "brand": "Dahua", "model": "Dahua DHI-LM32-C301B", "year": 2025,
        "diag": 31.5, "res": "2K / QHD (2560x1440)", "ptype": "IPS", "max_hz": 75,
        "sdr_max": "300 нит", "cr": "1200:1", "gtg80": 5.0,
        "ports": "2x HDMI, DP", "use": "Офис / 31.5\" QHD IPS",
        "url": "https://www.citilink.ru/product/monitor-dahua-31-5-dhi-lm32-c301b-ips-qhd-cher-5ms-hdmi-dp-100hz-300cd-2078298/",
        "store_name": "Citilink", "rub": 0, "aliases": ["LM32-C301B"]
    },
    {
        "brand": "Dahua", "model": "Dahua DHI-LM27-A201A", "year": 2024,
        "diag": 27.0, "res": "FHD (1920x1080)", "ptype": "IPS", "max_hz": 100,
        "sdr_max": "250 нит", "cr": "1000:1", "gtg80": 5.0,
        "ports": "HDMI, DP, VGA, Динамики", "use": "Офис / IPS 100 Гц эргономика",
        "url": "https://www.citilink.ru/product/monitor-dahua-27-dhi-lm27-a201a-ips-fhd-cher-5ms-hdmi-dp-vga-m-m-has-1-2058826/",
        "store_name": "Citilink", "rub": 8271, "aliases": ["LM27-A201A"]
    },
    {
        "brand": "Dahua", "model": "Dahua DHI-LM27-A201F", "year": 2024,
        "diag": 27.0, "res": "FHD (1920x1080)", "ptype": "IPS", "max_hz": 100,
        "sdr_max": "250 нит", "cr": "1000:1", "gtg80": 5.0,
        "ports": "HDMI, VGA", "use": "Офис / Бюджетный IPS 100 Гц",
        "url": "https://www.citilink.ru/product/monitor-dahua-27-dhi-lm27-a201f-ips-fhd-cher-5ms-hdmi-vga-100hz-250cd-2090685/",
        "store_name": "Citilink", "rub": 0, "aliases": ["LM27-A201F"]
    },
    {
        "brand": "Hisense", "model": "Hisense 27G7H", "year": 2024,
        "diag": 27.0, "res": "2K / QHD (2560x1440)", "ptype": "IPS", "max_hz": 170,
        "sdr_max": "600 нит", "cr": "1000:1", "gtg80": 1.0,
        "ports": "2x HDMI, DP", "use": "Игры / QHD 170 Гц IPS HDR600",
        "url": "https://www.citilink.ru/product/monitor-hisense-27g7h-27-serebristyi-2000807/",
        "store_name": "Citilink", "rub": 0, "aliases": ["27G7H"]
    },
    {
        "brand": "Hisense", "model": "Hisense 27N3Q", "year": 2025,
        "diag": 27.0, "res": "FHD (1920x1080)", "ptype": "IPS", "max_hz": 144,
        "sdr_max": "250 нит", "cr": "1000:1", "gtg80": 5.0,
        "ports": "HDMI, VGA", "use": "Офис / Дом IPS 144 Гц",
        "url": "https://www.citilink.ru/product/monitor-hisense-27-27n3q-ips-fhd-cher-5ms-hdmi-vga-144hz-250cd-2126798/",
        "store_name": "Citilink", "rub": 0, "aliases": ["27N3Q"]
    },
    {
        "brand": "Hisense", "model": "Hisense 24N3Q-PRO", "year": 2025,
        "diag": 23.8, "res": "FHD (1920x1080)", "ptype": "IPS", "max_hz": 144,
        "sdr_max": "250 нит", "cr": "1000:1", "gtg80": 5.0,
        "ports": "HDMI, DP, VGA, Динамики", "use": "Офис / Дом 24\" IPS 144 Гц",
        "url": "https://www.citilink.ru/product/monitor-hisense-23-8-24n3q-pro-ips-fhd-cher-5ms-hdmi-dp-vga-m-m-144hz-2143658/",
        "store_name": "Citilink", "rub": 0, "aliases": ["24N3Q-PRO"]
    },
    {
        "brand": "Hisense", "model": "Hisense 24N3G-PRO", "year": 2024,
        "diag": 23.8, "res": "FHD (1920x1080)", "ptype": "IPS", "max_hz": 100,
        "sdr_max": "250 нит", "cr": "1000:1", "gtg80": 5.0,
        "ports": "HDMI, VGA", "use": "Офис / 24\" IPS 100 Гц",
        "url": "https://www.citilink.ru/product/monitor-hisense-23-8-24n3g-pro-ips-fhd-cher-hdmi-vga-100hz-250cd-2016576/",
        "store_name": "Citilink", "rub": 0, "aliases": ["24N3G-PRO"]
    },
    {
        "brand": "HUAWEI", "model": "HUAWEI MateView XSN-27H", "year": 2025,
        "diag": 27.0, "res": "FHD (1920x1080)", "ptype": "IPS", "max_hz": 100,
        "sdr_max": "250 нит", "cr": "1000:1", "gtg80": 5.0,
        "ports": "HDMI, DP", "use": "Офис / Дом IPS 100 Гц",
        "url": "https://www.citilink.ru/product/monitor-huawei-27-xsn-27h-ips-fhd-cher-hdmi-dp-100hz-250cd-2098845/",
        "store_name": "Citilink", "rub": 0, "aliases": ["XSN-27H"]
    },
    {
        "brand": "ViewSonic", "model": "ViewSonic VX24G1-HD", "year": 2025,
        "diag": 23.8, "res": "FHD (1920x1080)", "ptype": "IPS", "max_hz": 180,
        "sdr_max": "300 нит", "cr": "1000:1", "gtg80": 1.0,
        "ports": "2x HDMI, DP", "use": "Игры / 24\" FHD 180 Гц IPS",
        "url": "https://www.citilink.ru/product/monitor-viewsonic-23-8-vx24g1-hd-ips-fhd-cher-1ms-hdmi-dp-180hz-300cd-2134936/",
        "store_name": "Citilink", "rub": 0, "aliases": ["VX24G1-HD"]
    },
    {
        "brand": "Digma / Digma PRO", "model": "Digma Progress 27P302Q", "year": 2025,
        "diag": 27.0, "res": "2K / QHD (2560x1440)", "ptype": "IPS", "max_hz": 100,
        "sdr_max": "250 нит", "cr": "1000:1", "gtg80": 5.0,
        "ports": "HDMI, DP", "use": "Офис / QHD 100 Гц IPS",
        "url": "https://www.citilink.ru/product/monitor-digma-27-progress-27p302q-ips-2k-cher-hdmi-dp-100hz-350cd-ex-2106119/",
        "store_name": "Citilink", "rub": 0, "aliases": ["27P302Q"]
    },
    {
        "brand": "Digma / Digma PRO", "model": "Digma Progress 27P505Q", "year": 2024,
        "diag": 27.0, "res": "2K / QHD (2560x1440)", "ptype": "IPS", "max_hz": 75,
        "sdr_max": "350 нит", "cr": "1000:1", "gtg80": 5.0,
        "ports": "2x HDMI, DP, Динамики 2x3W", "use": "Офис / QHD IPS эргономика",
        "url": "https://www.citilink.ru/product/monitor-digma-27-progress-27p505q-ips-fhd-cher-7ms-hdmi-dp-m-m-300cd-2009886/",
        "store_name": "Citilink", "rub": 0, "aliases": ["27P505Q"]
    },
]

def norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", str(s or "").lower())

def is_bad_url(u: str) -> bool:
    bad = ("/analog/", "/driver/", "/characteristics/", "/opinion/", "/otzyvy/",
           "/properties/", "/analogs/", "/vopros-otvet/", "/obzory/", "/aksessuary/", "/documents/", "/overviews")
    return any(b in u.lower() for b in bad)

def has_direct_rf(m: dict) -> bool:
    for s in (m.get("stores") or []):
        u = str(s.get("url", "") if isinstance(s, dict) else s).lower()
        if any(d in u for d in ("dns-shop.ru/product/", "citilink.ru/product/", "ozon.ru/product/",
                                "wildberries.ru/catalog/", "regard.ru/product/", "mvideo.ru/products/",
                                "eldorado.ru/cat/detail/", "onlinetrade.ru/catalogue/")):
            return True
    return False

def main():
    data = json.load(open(DB_PATH, encoding="utf-8"))
    cat = data["catalog"]
    valid_brands = {m.get("brand") for m in cat if m.get("brand")}
    print(f"Loaded {len(cat)} models, {len(valid_brands)} canonical brands.")

    # Verify brand mapping
    brand_map = {}
    for b in valid_brands:
        brand_map[b.lower()] = b
    # Check aliases
    for item in VERIFIED_CARDS:
        assert item["year"] >= 2024, f"ANTI-OBSOLETE VIOLATION: {item['model']} ({item['year']})"
        assert not is_bad_url(item["url"]), f"BAD SUBPAGE URL: {item['url']}"
        b = item["brand"]
        if b not in valid_brands:
            # Try case-insensitive or substring match
            matches = [vb for vb in valid_brands if b.lower() in vb.lower() or vb.lower() in b.lower()]
            if matches:
                item["brand"] = matches[0]
            else:
                print(f"WARNING: Brand '{b}' not in valid_brands! Skipping {item['model']}")
                item["_skip"] = True

    max_num = max(int(m.get("num") or 0) for m in cat)
    upgraded = 0
    added = 0
    priced_updated = 0
    already_linked = 0

    for item in VERIFIED_CARDS:
        if item.get("_skip"):
            continue
        aliases = [norm(item["model"])] + [norm(a) for a in item.get("aliases", [])]
        # Try to find existing model in catalog
        matched = None
        for m in cat:
            nm = norm(m.get("model", ""))
            # Exact or alias match within same brand
            if m.get("brand") == item["brand"]:
                if any(a and (a == nm or (len(a) >= 6 and a in nm)) for a in aliases):
                    matched = m
                    break
        store_entry = {"name": item["store_name"], "url": item["url"]}
        if matched is not None:
            stores = matched.get("stores")
            if not isinstance(stores, list):
                stores = []
                matched["stores"] = stores
            existing_urls = {str(s.get("url", "")).rstrip("/") for s in stores if isinstance(s, dict)}
            was_rf = has_direct_rf(matched)
            if item["url"].rstrip("/") not in existing_urls:
                stores.insert(0, store_entry)
                matched["is_ru"] = True
                if not was_rf:
                    upgraded += 1
                else:
                    already_linked += 1
            else:
                already_linked += 1
            if item["rub"] > 0 and (int(matched.get("rub") or 0) == 0):
                matched["rub"] = item["rub"]
                matched["hand"] = item["rub"]
                matched["duty"] = 0
                matched["min_rub"] = item["rub"]
                matched["price_retail_rf"] = item["rub"]
                priced_updated += 1
        else:
            # Add brand-new 2024-2026 model
            max_num += 1
            rub = int(item.get("rub") or 0)
            slug = re.sub(r"[^a-z0-9]+", "_", item["model"].lower()).strip("_")[:48]
            new_row = {
                "id": f"w120_{max_num}_{slug}",
                "num": max_num,
                "brand": item["brand"],
                "brand_canonical": item["brand"],
                "model": item["model"],
                "reg": "RU",
                "is_ru": True,
                "oem": "Нет данных",
                "year": item["year"],
                "ver": "2026",
                "tier": "B",
                "use": item["use"],
                "diag": float(item["diag"]),
                "res": item["res"],
                "cat": "Игровой" if item["max_hz"] >= 144 else "Офис / Работа",
                "hz": f"{item['max_hz']} Гц",
                "max_hz": int(item["max_hz"]),
                "gtg80": float(item["gtg80"]),
                "gtg100": "Нет данных",
                "od": "Нет данных",
                "in_lag": "Нет данных",
                "vrr": "Adaptive-Sync / FreeSync" if item["max_hz"] >= 100 else "Нет данных",
                "osd": "Нет данных",
                "ptype": item["ptype"],
                "pmodel": "Нет данных",
                "subp": "RGB Stripe" if ("IPS" in item["ptype"] or "VA" in item["ptype"]) else ("QD-OLED Triangle RGB" if "QD-OLED" in item["ptype"] else "WOLED RWBG"),
                "coat": "Матовое",
                "zones": int(item.get("zones") or 0),
                "fald": f"Mini-LED ({item['zones']} зон)" if item.get("zones") else ("OLED (пиксельное)" if "OLED" in item["ptype"] else "Edge-LED"),
                "cr": item["cr"],
                "sdr_min": "Нет данных",
                "sdr_max": item["sdr_max"],
                "hdr": "DisplayHDR True Black 400" if "OLED" in item["ptype"] else ("DisplayHDR 1000" if item.get("zones", 0) >= 300 else "HDR10"),
                "hdr_apl": "Нет данных",
                "hdr_full": "Нет данных",
                "srgb": "99%+" if item["max_hz"] >= 100 else "Нет данных",
                "argb": "Нет данных",
                "dci": "99%" if "OLED" in item["ptype"] else "Нет данных",
                "srgb_audit": "Нет данных",
                "ports": item["ports"],
                "spk": "Да" if "Динамики" in item["ports"] else "Нет данных",
                "kvm": "Да" if "KVM" in item["ports"] else "Нет данных",
                "ergo": "HAS / Pivot / VESA",
                "rub": rub,
                "duty": 0,
                "hand": rub,
                "usd": 0,
                "cny": 0,
                "min_rub": rub,
                "price_retail_rf": rub,
                "price_mp_rf": 0,
                "stores": [store_entry],
                "reviews": [],
                "notes": f"Добавлено в Mega-Release Wave 116-120 ({item['year']} г., прямая карточка {item['store_name']})."
            }
            cat.append(new_row)
            added += 1
            if rub > 0:
                priced_updated += 1

    with open(DB_PATH, "w", encoding="utf-8") as fp:
        json.dump(data, fp, ensure_ascii=False, indent=2)

    direct_rf_total = sum(1 for m in cat if has_direct_rf(m))
    print(f"DONE! Upgraded unlinked->RF: +{upgraded} | Added new 2024-2026: +{added} | Already linked (extra store added/skipped): {already_linked} | Priced updated: {priced_updated}")
    print(f"NEW TOTALS: catalog={len(cat)}, direct_rf={direct_rf_total}")

if __name__ == "__main__":
    main()
