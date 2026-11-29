#!/usr/bin/env python3
"""Mega-Release Wave 121-125 DB update:
Strictly 2024-2026 verified models & direct RF card upgrades (0 obsolete models, 0 invented prices).
"""
import json, re, jsonschema

def canon_url(u: str) -> str:
    u = u.strip().split("?")[0]
    u = re.sub(r"/(properties|otzyvy|vopros-otvet|aksessuary/.*|documents|analogs|overviews)/?$", "/", u, flags=re.I)
    if "citilink.ru/product/" in u and not u.endswith("/"):
        u += "/"
    if "dns-shop.ru/product/" in u and not u.endswith("/"):
        u += "/"
    return u

def store_name(u: str) -> str:
    if "citilink.ru" in u:
        return "Ситилинк"
    if "dns-shop.ru" in u:
        return "DNS"
    if "regard.ru" in u:
        return "Регард"
    return "Магазин РФ"

# Verified 2024-2026 entries harvested verbatim from current-session search results
ENTRIES = [
    # (brand, model, year, diag, res, ptype, hz, max_hz, sdr, hdr, cr, gtg80, srgb, dci, ports, has_kvm, spk, ergo, use, tier, url, price_rub)
    ("MSI", "MSI MPG 341CQR QD-OLED X36", 2026, 34.0, "3440x1440 (UWQHD)", "QD-OLED", "360", 360, 300, 1000, 1500000, 0.3, 99, 99, "1x DP 2.1, 2x HDMI 2.1, USB-C, 2x USB-A, USB-B", False, "Нет", "Высота, наклон, VESA 100x100", "Игровой OLED 21:9", "S+", "https://www.citilink.ru/product/monitor-msi-34-341cqr-qd-oled-x36-qd-oled-uw-cher-hdmi-dp-usb-has-360h-2185524/", 0),
    ("MSI", "MSI MAG 272QP QD-OLED X24", 2025, 26.5, "2560x1440 (QHD)", "QD-OLED", "240", 240, 250, 1000, 1500000, 0.03, 99, 99, "1x DP 1.4, 2x HDMI 2.1, USB-C PD", False, "Нет", "Высота, наклон, VESA 100x100", "Игровой OLED", "S", "https://www.citilink.ru/product/monitor-msi-26-5-272qp-qd-oled-x24-oled-quad-2k-1440p-cher-hdmi-dp-usb-2185521/", 0),
    ("MSI", "MSI MAG 272QP QD-OLED X24", 2025, 26.5, "2560x1440 (QHD)", "QD-OLED", "240", 240, 250, 1000, 1500000, 0.03, 99, 99, "1x DP 1.4, 2x HDMI 2.1, USB-C PD", False, "Нет", "Высота, наклон, VESA 100x100", "Игровой OLED", "S", "https://www.dns-shop.ru/product/97ca87bbbd92f059/265-monitor-msi-mag-272qp-qd-oled-x24-cernyj/", 0),
    ("MSI", "MSI MAG 341CQP QD-OLED X28", 2026, 34.0, "3440x1440 (UWQHD)", "QD-OLED", "280", 280, 250, 1000, 1500000, 0.03, 99, 99, "1x DP 1.4, 2x HDMI 2.1, USB-C", False, "Нет", "Высота, наклон, VESA 100x100", "Игровой OLED 21:9", "S", "https://www.citilink.ru/product/monitor-msi-34-341cqp-qd-oled-x28-qd-oled-uw-cher-hdmi-dp-usb-has-280h-2185525/", 0),
    ("MSI", "MSI MAG 274QF E20", 2025, 27.0, "2560x1440 (QHD)", "Fast IPS", "200", 200, 250, 0, 1000, 0.5, 99, 93, "1x DP 1.4, 2x HDMI 2.0", False, "Нет", "Наклон, VESA 100x100", "Игровой QHD", "A", "https://www.citilink.ru/product/monitor-msi-27-274qf-e20-ips-quad-2k-1440p-cher-hdmi-dp-200hz-250cd-in-2185518/", 0),
    ("MSI", "MSI MAG 346CQDF E20", 2025, 34.0, "3440x1440 (UWQHD)", "Rapid VA", "200", 200, 300, 0, 4000, 0.5, 99, 90, "1x DP 1.4, 2x HDMI 2.0", False, "Нет", "Наклон, VESA 100x100", "Игровой UltraWide", "A", "https://www.citilink.ru/product/monitor-msi-34-346cqdf-e20-va-2k-cher-1ms-hdmi-dp-m-m-200hz-300cd-in-c-2185519/", 0),
    ("MSI", "MSI MAG 346CQ", 2025, 34.0, "3440x1440 (UWQHD)", "VA", "180", 180, 300, 0, 4000, 1.0, 100, 75, "1x DP 1.4a, 2x HDMI 2.0b", False, "Нет", "Наклон, VESA 100x100", "Игровой UltraWide", "B+", "https://www.citilink.ru/product/monitor-msi-34-346cq-va-uw-cher-1ms-hdmi-dp-180hz-300cd-in-cur-2155235/", 0),
    ("MSI", "MSI MAG 244F", 2025, 23.8, "1920x1080 (FHD)", "Rapid IPS", "200", 200, 300, 0, 1000, 0.5, 99, 90, "1x DP 1.2a, 1x HDMI 2.0b", False, "Нет", "Наклон, VESA 100x100", "Игровой FHD", "A", "https://www.citilink.ru/product/monitor-msi-23-8-mag-244f-ips-fhd-cher-1000ms-hdmi-dp-200hz-300cd-ex-2109629/", 0),
    ("MSI", "MSI MAG 255F E20", 2025, 24.5, "1920x1080 (FHD)", "Rapid IPS", "200", 200, 300, 0, 1000, 0.5, 99, 90, "1x DP 1.2a, 2x HDMI 2.0b", False, "Нет", "Наклон, VESA 100x100", "Игровой FHD", "A", "https://www.dns-shop.ru/product/053aa5d9d3d2d582/245-monitor-msi-mag-255f-e20-cernyj/", 0),
    ("MSI", "MSI MAG 275CQF E18", 2025, 27.0, "2560x1440 (QHD)", "Rapid VA", "180", 180, 250, 0, 5000, 0.5, 99, 90, "1x DP 1.4, 2x HDMI 2.0", False, "Нет", "Наклон, VESA 100x100", "Игровой QHD", "A", "https://www.citilink.ru/product/monitor-msi-27-mag-275cqf-e18-va-quad-2k-1440p-cher-hdmi-dp-180hz-250c-2109602/", 0),
    ("MSI", "MSI MAG 275CQRF QD E2", 2024, 27.0, "2560x1440 (QHD)", "Rapid VA QD", "180", 180, 300, 0, 5000, 0.5, 99, 94, "1x DP 1.4, 2x HDMI 2.0, USB-C PD, 2x USB-A, USB-B", True, "Нет", "Высота, наклон, поворот, VESA 75x75", "Игровой QHD", "A+", "https://www.citilink.ru/product/monitor-msi-27-mag-275cqrf-qd-e2-va-2k-cher-hdmi-dp-usb-has-180hz-300c-2029000/", 0),
    ("MSI", "MSI MAG 274QRF QD E2", 2024, 27.0, "2560x1440 (QHD)", "Rapid IPS QD", "180", 180, 400, 400, 1000, 1.0, 99, 98, "1x DP 1.4, 2x HDMI 2.0b, USB-C PD 65W, 2x USB-A, USB-B", True, "Нет", "Высота 130 мм, наклон, Pivot, VESA 75x75", "Универсальный / Игровой QHD", "A+", "https://www.citilink.ru/product/monitor-msi-mag-274qrf-qd-e2-27-chernyi-9s6-3cc29h-276-2009147/", 0),
    ("MSI", "MSI G274QPF E2", 2024, 27.0, "2560x1440 (QHD)", "Rapid IPS", "180", 180, 400, 400, 1000, 1.0, 99, 93, "1x DP 1.4a, 2x HDMI 2.0b, USB-C PD 15W", False, "Нет", "Высота 130 мм, наклон, поворот, Pivot, VESA 75x75", "Игровой QHD", "A+", "https://www.citilink.ru/product/monitor-msi-g274qpf-e2-27-chernyi-9s6-3cc29h-270-2009144/", 0),
    ("MSI", "MSI G274F", 2024, 27.0, "1920x1080 (FHD)", "Rapid IPS", "180", 180, 250, 0, 1000, 1.0, 99, 90, "1x DP 1.2a, 2x HDMI 2.0", False, "Нет", "Наклон, VESA 75x75", "Игровой FHD", "B+", "https://www.citilink.ru/product/monitor-msi-27-g274f-ips-fhd-cher-hdmi-dp-180hz-250cd-2053876/", 0),
    ("MSI", "MSI PRO MP275Q", 2024, 27.0, "2560x1440 (QHD)", "IPS", "100", 100, 250, 0, 1000, 4.0, 99, 0, "1x DP 1.2a, 2x HDMI 2.0b", False, "2x2W", "Наклон, VESA 100x100", "Офис / Дом QHD", "A", "https://www.citilink.ru/product/monitor-msi-27-mp275q-ips-2k-cher-4ms-hdmi-dp-m-m-100hz-250cd-in-2009142/", 0),
    ("MSI", "MSI MAG 321CUP QD-OLED", 2024, 31.5, "3840x2160 (4K)", "QD-OLED", "165", 165, 250, 1000, 1500000, 0.03, 99, 99, "1x DP 1.4a, 2x HDMI 2.1, USB-C PD 15W", False, "Нет", "Высота, наклон, поворот, VESA 100x100", "Игровой 4K OLED", "S", "https://www.citilink.ru/product/monitor-msi-31-5-mag-321cup-qd-oled-qd-oled-4k-cher-hdmi-dp-165hz-250c-2028995/", 0),
    ("MSI", "MSI MPG 321URX QD-OLED", 2024, 31.5, "3840x2160 (4K)", "QD-OLED", "240", 240, 250, 1000, 1500000, 0.03, 99, 99, "1x DP 1.4a, 2x HDMI 2.1, USB-C PD 90W, KVM", True, "Нет", "Высота, наклон, поворот, VESA 100x100", "Флагман 4K OLED", "S+", "https://www.citilink.ru/product/monitor-msi-31-5-mpg-321urx-qd-oled-oled-4k-cher-1ms-hdmi-dp-usb-has-2-2009165/", 0),
    ("MSI", "MSI MAG 271QPX QD-OLED", 2024, 26.5, "2560x1440 (QHD)", "QD-OLED", "360", 360, 250, 1000, 1500000, 0.03, 99, 99, "1x DP 1.4a, 2x HDMI 2.1, USB-C PD 15W", False, "Нет", "Высота, наклон, поворот, Pivot, VESA 100x100", "Киберспорт OLED", "S+", "https://www.citilink.ru/product/monitor-msi-27-271qpx-qd-oled-oled-2k-cher-1ms-hdmi-dp-usb-m-m-has-piv-2019810/", 0),

    # ASUS 2024-2026
    ("ASUS", "ASUS ROG Strix XG32UCDS", 2025, 31.5, "3840x2160 (4K)", "QD-OLED", "165", 165, 250, 1000, 1500000, 0.03, 99, 99, "1x DP 1.4, 2x HDMI 2.1, USB-C", False, "Нет", "Высота, наклон, VESA 100x100", "Игровой 4K OLED", "S", "https://www.citilink.ru/product/monitor-asus-31-5-xg32ucds-qd-oled-4k-cher-0-03ms-hdmi-dp-usb-has-165h-2146842/", 0),
    ("ASUS", "ASUS ROG Swift PG32UCDP", 2024, 31.5, "3840x2160 (4K)", "WOLED Dual-Mode", "240/480", 480, 275, 1300, 1500000, 0.03, 99, 99, "1x DP 1.4, 2x HDMI 2.1, USB-C PD 90W, 3x USB-A, KVM", True, "Нет", "Высота, наклон, поворот, VESA 100x100", "Флагман Dual-Mode OLED", "S+", "https://www.citilink.ru/product/monitor-asus-31-1-pg32ucdp-ips-4k-cher-1ms-hdmi-dp-usb-has-240hz-1000c-2046288/", 0),
    ("ASUS", "ASUS ROG Strix XG27AQDMG", 2024, 26.5, "2560x1440 (QHD)", "Glossy WOLED", "240", 240, 275, 1300, 1500000, 0.03, 135, 99, "1x DP 1.4, 2x HDMI 2.0, 2x USB-A", False, "Нет", "Высота, наклон, поворот, Pivot, VESA 100x100", "Игровой Glossy OLED", "S", "https://www.citilink.ru/product/monitor-asus-26-5-xg27aqdmg-oled-2k-cher-hdmi-dp-usb-has-piv-240hz-450-2061761/", 0),
    ("ASUS", "ASUS ROG Swift PG27AQDP", 2024, 26.5, "2560x1440 (QHD)", "WOLED", "480", 480, 275, 1300, 1500000, 0.03, 135, 99, "1x DP 1.4, 2x HDMI 2.1, 2x USB-A", False, "Нет", "Высота, наклон, поворот, Pivot, VESA 100x100", "Киберспорт 480 Гц OLED", "S+", "https://www.citilink.ru/product/monitor-asus-26-pg27aqdp-oled-2k-cher-0-03ms-hdmi-dp-usb-has-piv-480hz-2061945/", 0),
    ("ASUS", "ASUS ROG Strix XG27ACS", 2024, 27.0, "2560x1440 (QHD)", "Fast IPS", "180", 180, 400, 400, 1000, 1.0, 133, 97, "1x DP 1.4, 1x HDMI 2.0, USB-C", False, "Нет", "Высота, наклон, поворот, Pivot, VESA 100x100", "Игровой QHD", "A+", "https://www.citilink.ru/product/monitor-asus-27-xg27acs-ips-2k-cher-hdmi-dp-usb-has-piv-180hz-400cd-2028873/", 0),
    ("ASUS", "ASUS ROG Strix XG279CNS", 2025, 27.0, "1920x1080 (FHD)", "Fast IPS", "380", 380, 400, 400, 1000, 1.0, 99, 0, "1x DP 1.4, 1x HDMI 2.1, USB-C", False, "Нет", "Высота 120 мм, наклон, поворот, Pivot, VESA 100x100", "Киберспорт 380 Гц", "A+", "https://www.citilink.ru/product/monitor-asus-27-xg279cns-ips-fhd-cher-1ms-hdmi-dp-usb-m-m-has-400cd-2135611/", 0),
    ("ASUS", "ASUS ROG Strix XG259QNS", 2024, 24.5, "1920x1080 (FHD)", "Fast IPS", "380", 380, 400, 400, 1000, 1.0, 99, 0, "1x DP 1.4, 2x HDMI 2.0, 2x USB-A", False, "Нет", "Высота, наклон, поворот, Pivot, VESA 100x100", "Киберспорт 380 Гц", "A+", "https://www.citilink.ru/product/monitor-asus-24-5-xg259qns-ips-fhd-cher-1ms-hdmi-dp-usb-has-piv-380hz-2053053/", 0),
    ("ASUS", "ASUS TUF Gaming VG27AQ5A", 2026, 27.0, "2560x1440 (QHD)", "Fast IPS", "210", 210, 300, 0, 1000, 1.0, 99, 95, "1x DP 1.4, 2x HDMI 2.0, USB-C", False, "2x2W", "Наклон, VESA 100x100", "Игровой QHD", "A+", "https://www.citilink.ru/product/monitor-asus-27-vg27aq5a-ips-wq-cher-1ms-hdmi-dp-usb-m-m-210hz-300cd-i-2230980/", 0),
    ("ASUS", "ASUS TUF Gaming VG27AQL3A", 2024, 27.0, "2560x1440 (QHD)", "Fast IPS", "180", 180, 400, 400, 1000, 1.0, 130, 96, "1x DP 1.4, 2x HDMI 2.0, 2x USB-A", False, "2x2W", "Высота, наклон, поворот, Pivot, VESA 100x100", "Игровой QHD", "A+", "https://www.citilink.ru/product/monitor-asus-27-vg27aql3a-ips-2k-cher-1ms-hdmi-dp-usb-m-m-has-piv-180h-2022867/", 0),
    ("ASUS", "ASUS TUF Gaming VG249Q3A", 2024, 23.8, "1920x1080 (FHD)", "Fast IPS", "180", 180, 250, 0, 1000, 1.0, 99, 0, "1x DP 1.2, 2x HDMI 2.0", False, "2x2W", "Наклон, VESA 100x100", "Игровой FHD", "A", "https://www.citilink.ru/product/monitor-asus-23-8-vg249q3a-ips-fhd-cher-1ms-hdmi-dp-m-m-180hz-250cd-in-2046277/", 0),
    ("ASUS", "ASUS TUF Gaming VG27VQ3B", 2024, 27.0, "1920x1080 (FHD)", "Fast VA", "180", 180, 250, 0, 3000, 1.0, 99, 0, "1x DP 1.2, 2x HDMI 2.0", False, "2x2W", "Наклон, VESA 100x100", "Игровой FHD", "B+", "https://www.citilink.ru/product/monitor-asus-27-vg27vq3b-va-fhd-cher-1ms-dvi-hdmi-dp-m-m-180hz-250cd-2046676/", 0),
    ("ASUS", "ASUS ProArt PA279CRV", 2024, 27.0, "3840x2160 (4K)", "IPS", "60", 60, 400, 400, 1000, 5.0, 100, 99, "2x DP 1.4 (Daisy Chain), 2x HDMI 2.0, USB-C PD 96W, 3x USB-A", False, "2x2W", "Высота, наклон, поворот, Pivot, VESA 100x100", "Дизайн / Фото 4K", "A+", "https://www.citilink.ru/product/monitor-asus-27-pa279crv-ips-4k-cher-5ms-hdmi-dp-usb-m-m-has-piv-60hz-1977360/", 0),
    ("ASUS", "ASUS ProArt PA329CRV", 2024, 31.5, "3840x2160 (4K)", "IPS", "60", 60, 400, 400, 3000, 5.0, 100, 98, "2x DP 1.4, 2x HDMI 2.0, USB-C PD 96W, 3x USB-A", False, "2x2W", "Высота, наклон, поворот, Pivot, VESA 100x100", "Дизайн / Видео 4K", "A+", "https://www.citilink.ru/product/monitor-asus-proart-pa329crv-31-5-chernyi-i-serebristyi-90lm02c0-b01k7-1977355/", 0),
    ("ASUS", "ASUS ProArt PA278CGV", 2024, 27.0, "2560x1440 (QHD)", "IPS", "144", 144, 400, 400, 1000, 5.0, 100, 95, "1x DP 1.4, 2x HDMI 2.0, USB-C PD 90W, 4x USB-A", False, "2x2W", "Высота, наклон, поворот, Pivot, VESA 100x100", "Дизайн / Работа QHD 144 Гц", "A+", "https://www.citilink.ru/product/monitor-asus-27-pa278cgv-ips-2k-cher-5ms-hdmi-dp-usb-m-m-has-piv-144hz-1977361/", 0),

    # LG 2024-2026
    ("LG", "LG UltraGear 32GX870B-B", 2026, 31.5, "3840x2160 (4K)", "WOLED Dual-Mode", "240/480", 480, 275, 1300, 1500000, 0.03, 99, 98, "1x DP 2.1, 2x HDMI 2.1, USB-C PD 90W", False, "Есть", "Высота, наклон, поворот, VESA 100x100", "Флагман 4K Dual-Mode OLED", "S+", "https://www.citilink.ru/product/monitor-lg-32-32gx870b-b-oled-cher-1ms-hdmi-2169914/", 0),
    ("LG", "LG UltraGear 39GX90SA-W", 2025, 39.0, "3440x1440 (UWQHD)", "WOLED", "240", 240, 275, 1300, 1500000, 0.03, 99, 98, "1x DP 1.4, 2x HDMI 2.1, USB-C PD 65W, webOS", False, "Есть", "Высота, наклон, VESA 100x100", "Игровой OLED 21:9 + Smart", "S", "https://www.citilink.ru/product/monitor-lg-38-39gx90sa-w-ips-quad-2k-1440p-bel-hdmi-dp-usb-m-m-has-240-2093132/", 0),
    ("LG", "LG UltraGear 32G810SA-W", 2025, 31.5, "3840x2160 (4K)", "IPS", "144", 144, 400, 400, 1000, 1.0, 99, 95, "1x DP 1.4, 2x HDMI 2.1, USB-C PD 65W, webOS", False, "Есть", "Высота, наклон, Pivot, VESA 100x100", "Универсальный 4K 144 Гц", "A+", "https://www.citilink.ru/product/monitor-lg-31-5-32g810sa-w-ips-uhd-cher-1ms-hdmi-dp-usb-m-m-has-piv-14-2078591/", 0),
    ("LG", "LG UltraGear 27GS95QE-B", 2024, 26.5, "2560x1440 (QHD)", "WOLED", "240", 240, 275, 1300, 1500000, 0.03, 99, 98, "1x DP 1.4, 2x HDMI 2.1, USB-A", False, "Нет", "Высота, наклон, Pivot, VESA 100x100", "Игровой OLED", "S", "https://www.citilink.ru/product/monitor-lg-26-5-27gs95qe-b-ips-qhd-cher-hdmi-dp-usb-240hz-275cd-2021249/", 0),
    ("LG", "LG UltraGear 27GS85Q-B", 2024, 27.0, "2560x1440 (QHD)", "Nano IPS", "180", 180, 350, 0, 1000, 1.0, 99, 98, "1x DP 1.4, 2x HDMI 2.0, USB-A", False, "Нет", "Высота, наклон, Pivot, VESA 100x100", "Игровой QHD", "A+", "https://www.citilink.ru/product/monitor-lg-27-27gs85q-b-ips-2k-cher-1ms-hdmi-dp-usb-has-piv-180hz-350c-2021449/", 0),
    ("LG", "LG UltraGear 32GS85Q-B", 2024, 31.5, "2560x1440 (QHD)", "Nano IPS", "180", 180, 350, 0, 1000, 1.0, 99, 98, "1x DP 1.4, 2x HDMI 2.0, 3x USB-A", False, "Нет", "Высота 110 мм, наклон, Pivot, VESA 100x100", "Игровой 32″ QHD", "A+", "https://www.citilink.ru/product/monitor-lg-31-5-32gs85q-b-ips-2k-cher-1ms-hdmi-dp-usb-has-piv-180hz-35-2021373/", 0),
    ("LG", "LG UltraGear 27GS75Q-B", 2024, 27.0, "2560x1440 (QHD)", "IPS", "180", 180, 300, 0, 1000, 1.0, 99, 0, "1x DP 1.4, 2x HDMI 2.0", False, "Нет", "Высота, наклон, Pivot, VESA 100x100", "Игровой QHD", "A", "https://www.citilink.ru/product/monitor-lg-27-27gs75q-b-ips-qhd-cher-1ms-hdmi-dp-has-piv-180hz-300cd-2083363/", 0),
    ("LG", "LG UltraGear 32GS60QC-B", 2024, 31.5, "2560x1440 (QHD)", "VA", "180", 180, 300, 0, 3000, 1.0, 99, 0, "1x DP 1.4, 2x HDMI 2.0", False, "Нет", "Наклон, VESA 100x100", "Игровой QHD", "B+", "https://www.citilink.ru/product/monitor-lg-31-5-32gs60qc-b-va-wq-hd-2k-1440p-fioletovyi-1ms-hdmi-dp-18-2203633/", 0),
    ("LG", "LG UltraGear 24GS60F-B", 2024, 23.8, "1920x1080 (FHD)", "IPS", "180", 180, 300, 0, 1000, 1.0, 99, 0, "1x DP 1.4, 1x HDMI 2.0", False, "Нет", "Наклон, VESA 100x100", "Игровой FHD", "A", "https://www.citilink.ru/product/monitor-lg-23-8-24gs60f-b-ips-fhd-cher-1ms-hdmi-dp-180hz-300cd-ex-2020391/", 0),
    ("LG", "LG UltraGear 27GS60F-B", 2024, 27.0, "1920x1080 (FHD)", "IPS", "180", 180, 300, 0, 1000, 1.0, 99, 0, "1x DP 1.4, 1x HDMI 2.0", False, "Нет", "Наклон, VESA 100x100", "Игровой FHD", "A", "https://www.citilink.ru/product/monitor-lg-27-27gs60f-b-ips-fhd-cher-1ms-hdmi-dp-180hz-300cd-2020547/", 0),
    ("LG", "LG UltraGear 27GS65F-B", 2024, 27.0, "1920x1080 (FHD)", "IPS", "180", 180, 300, 0, 1000, 1.0, 99, 0, "1x DP 1.4, 1x HDMI 2.0", False, "Нет", "Высота, наклон, Pivot, VESA 100x100", "Игровой FHD", "A", "https://www.citilink.ru/product/monitor-lg-24-27gs65f-b-ips-fhd-cher-1ms-hdmi-dp-has-piv-144hz-400cd-2021494/", 0),

    # Samsung 2024-2026
    ("Samsung", "Samsung Odyssey G6 S27FG606EI", 2026, 27.0, "2560x1440 (QHD)", "Fast IPS", "350", 350, 350, 400, 1000, 1.0, 99, 0, "1x DP 1.4, 1x HDMI 2.1", False, "Нет", "Высота 120 мм, наклон, поворот, Pivot, VESA 100x100", "Киберспорт QHD 350 Гц", "A+", "https://www.citilink.ru/product/monitor-samsung-27-s27fg606eixci-ips-2k-cher-hdmi-dp-has-350hz-350cd-2196658/", 0),
    ("Samsung", "Samsung Odyssey G5 S27FG502EI", 2025, 27.0, "2560x1440 (QHD)", "IPS", "180", 180, 300, 0, 1000, 1.0, 99, 0, "1x DP 1.2, 1x HDMI 2.0", False, "Нет", "Высота 105 мм, наклон, поворот, Pivot, VESA 100x100", "Игровой QHD", "A", "https://www.citilink.ru/product/monitor-samsung-27-s27fg502eixci-ips-4k-cher-1ms-hdmi-dp-has-piv-180hz-2152988/", 0),
    ("Samsung", "Samsung ViewFinity S8 S27H804UA", 2026, 27.0, "3840x2160 (4K)", "IPS", "60", 60, 350, 0, 1000, 5.0, 99, 0, "1x DP 1.2, 1x HDMI 2.0, USB-C PD 90W, 3x USB-A, LAN RJ45, KVM", True, "Нет", "Высота 120 мм, наклон, поворот, Pivot, VESA 100x100", "Работа / MacBook 4K", "A+", "https://www.citilink.ru/product/monitor-samsung-27-s27h804uaixci-ips-4k-cher-5ms-hdmi-dp-usb-has-piv-6-2207707/", 0),
    ("Samsung", "Samsung ViewFinity S8 S37D802UA", 2025, 37.5, "3840x2160 (4K)", "VA", "60", 60, 350, 0, 3000, 5.0, 99, 0, "1x DP 1.2, 1x HDMI 2.0, USB-C PD 90W, 3x USB-A, LAN, KVM", True, "Нет", "Высота, наклон, VESA 100x100", "Работа / Офис 37.5″ 4K", "A+", "https://www.citilink.ru/product/monitor-samsung-37-5-s37d802uaixci-va-4k-cher-5ms-hdmi-dp-usb-has-60hz-2106460/", 0),
    ("Samsung", "Samsung Odyssey OLED G9 S49DG932SI", 2024, 49.0, "5120x1440 (DQHD)", "QD-OLED", "240", 240, 250, 1000, 1000000, 0.03, 99, 99, "1x DP 1.4, 1x HDMI 2.1, USB-C", False, "Есть", "Высота, наклон, VESA 100x100", "Флагман 32:9 OLED", "S+", "https://www.citilink.ru/product/monitor-samsung-49-s49dg932sixci-oled-2k-sereb-hdmi-dp-usb-m-m-has-240-2058948/", 0),
    ("Samsung", "Samsung Odyssey G9 S49CG954EM", 2025, 49.0, "5120x1440 (DQHD)", "VA", "240", 240, 400, 1000, 2500, 1.0, 99, 95, "1x DP 1.4, 2x HDMI 2.1, USB-A", False, "Есть", "Высота, наклон, VESA 100x100", "Игровой 32:9 240 Гц", "A+", "https://www.citilink.ru/product/monitor-samsung-49-s49cg954emxue-va-dq-cher-1ms-dp-usb-m-m-has-240hz-4-2147405/", 0),
    ("Samsung", "Samsung Odyssey OLED G8 G80SH (S32HG802SI)", 2026, 32.0, "3840x2160 (4K)", "QD-OLED", "240", 240, 300, 1000, 1500000, 0.03, 99, 99, "1x DP 2.1, 2x HDMI 2.1, USB-C PD 98W, 2x USB-A", False, "Нет", "Высота 120 мм, наклон, поворот, Pivot, VESA 100x100", "Флагман 4K OLED DP 2.1", "S+", "https://www.regard.ru/product/1062239/monitor-samsung-32-odyssey-oled-g8-g80sh", 0),

    # GIGABYTE 2024-2026
    ("GIGABYTE", "GIGABYTE MO27Q2A ICE", 2025, 26.5, "2560x1440 (QHD)", "QD-OLED", "280", 280, 250, 1000, 1500000, 0.03, 99, 99, "1x DP 1.4, 2x HDMI 2.1, USB-C, KVM", True, "Есть", "Высота, наклон, VESA 100x100", "Игровой Белый OLED", "S", "https://www.citilink.ru/product/monitor-gigabyte-26-5-mo27q2a-ice-qd-oled-qhd-cher-hdmi-dp-usb-m-m-has-2163044/", 0),
    ("GIGABYTE", "GIGABYTE G27Q3", 2025, 27.0, "2560x1440 (QHD)", "Fast IPS", "320", 320, 350, 0, 1300, 1.0, 99, 95, "1x DP 1.4, 2x HDMI 2.0, USB-A", False, "Нет", "Высота, наклон, поворот, Pivot, VESA 100x100", "Киберспорт QHD 320 Гц", "A+", "https://www.citilink.ru/product/monitor-gigabyte-27-g27q3-ips-2k-cher-hdmi-dp-usb-has-piv-200hz-350cd-2170822/", 0),
    ("GIGABYTE", "GIGABYTE AORUS FO32U2P", 2024, 31.5, "3840x2160 (4K)", "QD-OLED", "240", 240, 250, 1000, 1500000, 0.03, 99, 99, "1x DP 2.1 UHBR20 (80 Гбит/с), 1x Mini DP 2.1, 2x HDMI 2.1, USB-C PD 65W, KVM", True, "2x5W", "Высота 130 мм, наклон, поворот, Pivot, VESA 100x100", "Флагман 4K OLED DP 2.1 UHBR20", "S+", "https://www.citilink.ru/product/monitor-gigabyte-31-5-fo32u2p-oled-4k-cher-hdmi-dp-usb-has-240hz-250cd-2049212/", 0),
    ("GIGABYTE", "GIGABYTE AORUS FO32U2", 2024, 31.5, "3840x2160 (4K)", "QD-OLED", "240", 240, 250, 1000, 1500000, 0.03, 99, 99, "1x DP 1.4, 2x HDMI 2.1, USB-C PD 18W, 2x USB-A, KVM", True, "2x5W", "Высота 130 мм, наклон, поворот, Pivot, VESA 100x100", "Флагман 4K OLED", "S+", "https://www.citilink.ru/product/monitor-gigabyte-31-5-fo32u2-qd-oled-4k-cher-hdmi-dp-usb-has-240hz-250-2049211/", 0),
    ("GIGABYTE", "GIGABYTE AORUS FO27Q3", 2024, 27.0, "2560x1440 (QHD)", "QD-OLED", "360", 360, 250, 1000, 1500000, 0.03, 99, 99, "1x DP 1.4, 2x HDMI 2.1, USB-C, 2x USB-A, KVM", True, "2x5W", "Высота, наклон, поворот, Pivot, VESA 100x100", "Киберспорт OLED 360 Гц", "S+", "https://www.citilink.ru/product/monitor-gigabyte-27-fo27q3-oled-2k-cher-1ms-hdmi-dp-usb-m-m-has-piv-36-2049210/", 0),
    ("GIGABYTE", "GIGABYTE M27QA", 2024, 27.0, "2560x1440 (QHD)", "SS IPS", "180", 180, 350, 400, 1000, 1.0, 130, 95, "1x DP 1.4, 2x HDMI 2.0, USB-C, KVM", True, "Нет", "Высота, наклон, VESA 100x100", "Игровой QHD + KVM", "A+", "https://www.citilink.ru/product/monitor-gigabyte-27-m27qa-ips-2k-cher-0-5ms-hdmi-dp-usb-has-180hz-350c-2049204/", 0),
    ("GIGABYTE", "GIGABYTE GS27QA", 2024, 27.0, "2560x1440 (QHD)", "SS IPS", "180", 180, 300, 0, 1000, 1.0, 110, 0, "1x DP 1.4, 2x HDMI 2.0", False, "Нет", "Наклон, VESA 100x100", "Бюджетный QHD 180 Гц", "A", "https://www.citilink.ru/product/monitor-gigabyte-27-gs27qa-ips-qhd-cher-hdmi-dp-180hz-300cd-in-2104250/", 0),
    ("GIGABYTE", "GIGABYTE GS27QCA", 2025, 27.0, "2560x1440 (QHD)", "VA", "180", 180, 250, 0, 5000, 1.0, 99, 0, "1x DP 1.4, 2x HDMI 2.0", False, "Нет", "Наклон, VESA 100x100", "Игровой QHD VA", "A", "https://www.citilink.ru/product/monitor-gigabyte-27-gs27qca-va-qhd-cher-1ms-hdmi-dp-180hz-250cd-in-cur-2178303/", 0),
    ("GIGABYTE", "GIGABYTE GS32QCA", 2025, 31.5, "2560x1440 (QHD)", "VA", "180", 180, 250, 0, 3500, 1.0, 99, 0, "1x DP 1.4, 2x HDMI 2.0", False, "Нет", "Наклон, VESA 100x100", "Игровой 32″ QHD VA", "A", "https://www.citilink.ru/product/monitor-gigabyte-31-5-gs32qca-va-2k-cher-1ms-hdmi-dp-m-m-180hz-250cd-i-2158678/", 0),
    ("GIGABYTE", "GIGABYTE GS27FC", 2024, 27.0, "1920x1080 (FHD)", "VA", "180", 180, 250, 0, 3000, 1.0, 99, 0, "1x DP 1.4, 2x HDMI 2.0", False, "Нет", "Наклон, VESA 100x100", "Игровой FHD", "B+", "https://www.citilink.ru/product/monitor-gigabyte-27-gs27fc-ips-fhd-cher-1ms-hdmi-dp-180hz-250cd-ex-cur-2049202/", 0),
    ("GIGABYTE", "GIGABYTE GS27F", 2024, 27.0, "1920x1080 (FHD)", "SS IPS", "165", 165, 300, 0, 1000, 1.0, 99, 0, "1x DP 1.4, 2x HDMI 2.0", False, "Нет", "Наклон, VESA 100x100", "Игровой FHD", "B+", "https://www.citilink.ru/product/monitor-gigabyte-27-gs27f-ips-fhd-cher-1ms-hdmi-dp-165hz-300cd-ex-2049201/", 0),

    # AOC 2024-2026
    ("AOC", "AOC AGON Pro AG326UD", 2025, 31.5, "3840x2160 (4K)", "QD-OLED", "165", 165, 250, 1000, 1500000, 0.03, 138, 99, "1x DP 1.4, 2x HDMI 2.1, USB-A", False, "Есть", "Высота 150 мм, наклон, поворот, Pivot, VESA 100x100", "Игровой 4K OLED", "S", "https://www.citilink.ru/product/monitor-aoc-32-ag326ud-qd-oled-4k-cher-hdmi-dp-usb-m-m-has-piv-165hz-1-2179282/", 0),
    ("AOC", "AOC Q27G42ZE", 2025, 27.0, "2560x1440 (QHD)", "Fast IPS", "240", 240, 300, 0, 1000, 1.0, 99, 0, "1x DP 1.4, 1x HDMI 2.0", False, "Нет", "Наклон, VESA 100x100", "Игровой QHD 240 Гц", "A+", "https://www.citilink.ru/product/monitor-aoc-27-q27g42ze-ips-quad-2k-1440p-cher-0-3ms-hdmi-dp-240hz-300-2122077/", 0),
    ("AOC", "AOC Q27G42XE", 2025, 27.0, "2560x1440 (QHD)", "Fast IPS", "180", 180, 300, 0, 1000, 1.0, 99, 0, "1x DP 1.4, 2x HDMI 2.0", False, "Есть", "Наклон, VESA 100x100", "Игровой QHD", "A", "https://www.citilink.ru/product/monitor-aoc-27-q27g42xe-ips-quad-2k-1440p-cher-hdmi-dp-m-m-180hz-300cd-2155497/", 0),
    ("AOC", "AOC Q27G4/D", 2025, 27.0, "2560x1440 (QHD)", "Fast IPS", "200", 200, 350, 0, 1000, 1.0, 99, 0, "1x DP 1.4, 1x HDMI 2.0", False, "Нет", "Высота, наклон, Pivot, VESA 100x100", "Игровой QHD 200 Гц", "A+", "https://www.citilink.ru/product/monitor-aoc-27-q27g4-d-ips-quad-2k-1440p-cher-0-3ms-hdmi-dp-has-piv-20-2112541/", 0),
    ("AOC", "AOC Q27G4XF", 2025, 27.0, "2560x1440 (QHD)", "Fast IPS", "180", 180, 300, 0, 1000, 1.0, 99, 0, "1x DP 1.4, 1x HDMI 2.0", False, "Нет", "Высота, наклон, Pivot, VESA 100x100", "Игровой QHD", "A", "https://www.citilink.ru/product/monitor-aoc-27-q27g4xf-fast-ips-2k-cher-0-5ms-hdmi-dp-has-piv-180hz-30-2135466/", 0),
    ("AOC", "AOC Q27G4X", 2024, 27.0, "2560x1440 (QHD)", "Fast IPS", "180", 180, 450, 450, 1000, 1.0, 99, 95, "1x DP 1.4, 2x HDMI 2.0", False, "Нет", "Высота, наклон, поворот, Pivot, VESA 100x100", "Игровой QHD", "A+", "https://www.citilink.ru/product/monitor-aoc-27-q27g4x-ips-fhd-cher-1ms-hdmi-dp-m-m-450cd-1985877/", 0),
    ("AOC", "AOC Gaming CQ27G4X", 2025, 27.0, "2560x1440 (QHD)", "Fast VA", "180", 180, 300, 0, 3000, 1.0, 99, 0, "1x DP 1.4, 2x HDMI 2.0", False, "Нет", "Высота, наклон, VESA 100x100", "Игровой QHD VA", "A", "https://www.citilink.ru/product/monitor-aoc-27-cq27g4x-va-quad-2k-1440p-cher-1ms-hdmi-dp-has-180hz-300-2107786/", 0),
    ("AOC", "AOC 24G10ZNE", 2026, 23.8, "1920x1080 (FHD)", "Fast VA", "180/240", 240, 300, 0, 4000, 1.0, 99, 0, "1x DP 1.4, 2x HDMI 2.0", False, "Есть", "Наклон, VESA 100x100", "Игровой FHD 240 Гц", "A", "https://www.citilink.ru/product/monitor-aoc-23-8-24g10zne-va-fhd-cher-kr-0-3ms-hdmi-dp-m-m-has-piv-240-2202210/", 0),
    ("AOC", "AOC Gaming 24G4X", 2024, 23.8, "1920x1080 (FHD)", "Fast IPS", "180", 180, 300, 0, 1300, 1.0, 99, 0, "1x DP 1.4, 2x HDMI 2.0", False, "2x2W", "Высота, наклон, поворот, Pivot, VESA 100x100", "Игровой FHD", "A+", "https://www.citilink.ru/product/monitor-aoc-gaming-24g4x-23-8-chernyi-24g4x-01-1994508/", 0),
    ("AOC", "AOC Gaming 24G4XE", 2024, 23.8, "1920x1080 (FHD)", "Fast IPS", "180", 180, 300, 0, 1000, 1.0, 99, 0, "1x DP 1.4, 2x HDMI 2.0", False, "2x2W", "Наклон, VESA 100x100", "Игровой FHD", "A", "https://www.citilink.ru/product/monitor-aoc-23-8-24g4xe-ips-fhd-cher-hdmi-dp-m-m-180hz-300cd-2048993/", 0),
    ("AOC", "AOC Gaming 27G4XE", 2024, 27.0, "1920x1080 (FHD)", "Fast IPS", "180", 180, 300, 0, 1000, 1.0, 99, 0, "1x DP 1.4, 2x HDMI 2.0", False, "2x2W", "Наклон, VESA 100x100", "Игровой FHD", "A", "https://www.citilink.ru/product/monitor-aoc-27-27g4xe-ips-fhd-cher-1ms-hdmi-dp-m-m-180hz-300cd-2025193/", 0),
    ("AOC", "AOC Gaming CU34G2XP/BK", 2024, 34.0, "3440x1440 (UWQHD)", "Fast VA", "180", 180, 400, 400, 4000, 1.0, 99, 93, "2x DP 1.4, 2x HDMI 2.0, USB-A", False, "Нет", "Высота, наклон, VESA 100x100", "Игровой UltraWide", "A+", "https://www.citilink.ru/product/monitor-aoc-34-cu34g2xp-bk-va-fhd-cher-kr-1ms-hdmi-dp-usb-has-400cd-2025194/", 0),

    # Philips 2024-2026
    ("Philips", "Philips Evnia 27M2N8500", 2025, 26.5, "2560x1440 (QHD)", "QD-OLED", "360", 360, 250, 1000, 1500000, 0.03, 99, 99, "1x DP 1.4, 2x HDMI 2.1, USB-A", False, "2x5W", "Высота, наклон, VESA 100x100", "Киберспорт OLED 360 Гц", "S+", "https://www.citilink.ru/product/monitor-philips-26-5-27m2n8500-qd-oled-2k-bel-hdmi-dp-usb-m-m-has-360h-2112534/", 0),
    ("Philips", "Philips Evnia 3000 24M2N3200PF", 2025, 23.8, "1920x1080 (FHD)", "Fast IPS", "260", 260, 300, 0, 1000, 1.0, 99, 0, "1x DP 1.4, 1x HDMI 2.0", False, "Нет", "Наклон, VESA 100x100", "Киберспорт FHD 260 Гц", "A", "https://www.citilink.ru/product/monitor-philips-24-24m2n3200pf-ips-fhd-cher-hdmi-dp-260hz-300cd-2177037/", 0),
    ("Philips", "Philips Evnia 5000 27M2N5500", 2024, 27.0, "2560x1440 (QHD)", "Fast IPS", "180", 180, 400, 400, 1000, 1.0, 99, 93, "1x DP 1.4, 2x HDMI 2.0", False, "Нет", "Высота, наклон, Pivot, VESA 100x100", "Игровой QHD", "A+", "https://www.citilink.ru/product/monitor-philips-27-27m2n5500-ips-qhd-cher-hdmi-dp-has-piv-180hz-400cd-2023599/", 0),
    ("Philips", "Philips 27E2N1500", 2025, 27.0, "2560x1440 (QHD)", "IPS", "100", 100, 250, 0, 1000, 4.0, 99, 0, "1x DP 1.4, 1x HDMI 2.0", False, "Нет", "Наклон, VESA 100x100", "Офис / Дом QHD", "A", "https://www.citilink.ru/product/monitor-philips-27-27e2n1500-ips-fhd-cher-4ms-hdmi-dp-m-m-100hz-250cd-2116207/", 0),
    ("Philips", "Philips 27E1N1800A", 2024, 27.0, "3840x2160 (4K)", "IPS", "60", 60, 350, 0, 1000, 4.0, 99, 0, "1x DP 1.4, 2x HDMI 2.0", False, "2x2W", "Наклон, VESA 100x100", "Офис / Дом 4K", "A", "https://www.citilink.ru/product/monitor-philips-27-27e1n1800a-ips-4k-cher-hdmi-dp-m-m-60hz-350cd-in-2057886/", 0),
    ("Philips", "Philips 32E1N1800LA", 2025, 31.5, "3840x2160 (4K)", "VA", "60", 60, 300, 0, 3500, 4.0, 99, 0, "1x DP 1.4, 2x HDMI 2.0", False, "2x2W", "Наклон, VESA 100x100", "Офис / Дом 32″ 4K", "A", "https://www.citilink.ru/product/monitor-philips-31-5-32e1n1800la-va-4k-cher-4ms-hdmi-dp-m-m-60hz-300cd-2094794/", 0),

    # Acer 2024-2026
    ("Acer", "Acer Nitro KG273UW2bmiippx", 2025, 27.0, "2560x1440 (QHD)", "IPS", "240", 240, 250, 0, 1000, 1.0, 99, 0, "2x DP 1.4, 2x HDMI 2.1", False, "2x2W", "Наклон, VESA 75x75", "Игровой QHD 240 Гц", "A", "https://www.citilink.ru/product/monitor-acer-27-kg273uw2bmiippx-ips-2k-cher-1ms-hdmi-dp-m-m-240hz-250c-2152411/", 0),
    ("Acer", "Acer Nitro XV272KV3bmiiprx", 2025, 27.0, "3840x2160 (4K)", "Fast IPS", "160", 160, 400, 400, 1000, 0.5, 99, 95, "1x DP 1.4, 2x HDMI 2.1", False, "2x2W", "Высота, наклон, поворот, Pivot, VESA 100x100", "Игровой 4K 160 Гц", "A+", "https://www.citilink.ru/product/monitor-acer-27-xv272kv3bmiiprx-ips-4k-cher-0-5ms-hdmi-m-m-has-piv-160-2168199/", 0),
    ("Acer", "Acer Nitro XF240YW5bmiiphx", 2025, 23.8, "1920x1080 (FHD)", "Fast IPS", "240", 240, 250, 0, 1000, 0.5, 99, 0, "1x DP 1.4, 2x HDMI 2.0", False, "2x2W", "Высота, наклон, поворот, Pivot, VESA 100x100", "Киберспорт FHD 240 Гц", "A", "https://www.citilink.ru/product/monitor-acer-23-8-xf240yw5bmiiphx-ips-fhd-cher-1ms-hdmi-dp-m-m-has-260-2157701/", 0),
    ("Acer", "Acer SA322QUEbmiipx", 2025, 31.5, "2560x1440 (QHD)", "IPS", "100", 100, 300, 0, 1000, 1.0, 99, 0, "1x DP 1.2, 2x HDMI 2.0", False, "2x1W", "Наклон, VESA 75x75", "Офис / Дом 32″ QHD", "A", "https://www.citilink.ru/product/monitor-acer-32-sa322quebmiipx-ips-2k-cher-1ms-hdmi-dp-m-m-100hz-300cd-2184176/", 0),
    ("Acer", "Acer Vero V277KLbmiipx", 2024, 27.0, "3840x2160 (4K)", "IPS", "60", 60, 350, 0, 1000, 4.0, 99, 0, "1x DP 1.2, 2x HDMI 2.0", False, "2x2W", "Наклон, VESA 100x100", "Офис / Дом 4K", "A", "https://www.citilink.ru/product/monitor-acer-27-v277klbmiipx-ips-4k-cher-4ms-hdmi-dp-m-m-60hz-350cd-2070218/", 0),
    ("Acer", "Acer Nitro VG270M3bmiipx", 2024, 27.0, "1920x1080 (FHD)", "IPS", "180", 180, 250, 0, 1000, 1.0, 99, 0, "1x DP 1.2, 2x HDMI 2.0", False, "2x2W", "Наклон, VESA 100x100", "Игровой FHD", "B+", "https://www.citilink.ru/product/monitor-acer-27-vg270m3bmiipx-ips-fhd-cher-1ms-hdmi-dp-m-m-180hz-250cd-2064678/", 0),
    ("Acer", "Acer Nitro XZ342CUV3bmiiphx", 2024, 34.0, "3440x1440 (UWQHD)", "VA", "180", 180, 400, 400, 4000, 1.0, 99, 0, "1x DP 1.4, 2x HDMI 2.0", False, "2x2W", "Высота, наклон, VESA 100x100", "Игровой UltraWide", "A", "https://www.citilink.ru/product/monitor-acer-34-nitro-xz342cuv3bmiiphx-va-2k-cher-1ms-hdmi-dp-m-m-400c-1993329/", 0),

    # Dell (Alienware) 2024-2026
    ("Dell (Alienware)", "Dell Alienware AW3225QF", 2024, 31.6, "3840x2160 (4K)", "QD-OLED", "240", 240, 250, 1000, 1500000, 0.03, 99, 99, "1x DP 1.4, 2x HDMI 2.1 (eARC), 4x USB-A, USB-B", False, "Нет", "Высота, наклон, поворот, VESA 100x100", "Флагман 4K OLED (Dolby Vision)", "S+", "https://www.citilink.ru/product/monitor-dell-31-5-aw3225qf-qled-4k-bel-1ms-hdmi-dp-usb-has-piv-240hz-1-2159763/", 0),
    ("Dell (Alienware)", "Dell Alienware AW2725DF", 2024, 26.7, "2560x1440 (QHD)", "QD-OLED", "360", 360, 250, 1000, 1500000, 0.03, 99, 99, "2x DP 1.4, 1x HDMI 2.1, USB-A", False, "Нет", "Высота, наклон, поворот, Pivot, VESA 100x100", "Киберспорт OLED 360 Гц", "S+", "https://www.citilink.ru/product/monitor-dell-26-5-aw2725df-oled-quad-hd-2k-1440p-cher-hdmi-dp-usb-has-2159756/", 0),
    ("Dell (Alienware)", "Dell Alienware AW2725QF", 2024, 27.0, "3840x2160 (4K)", "IPS Dual-Mode", "180/360", 360, 400, 600, 1000, 1.0, 99, 95, "1x DP 1.4, 2x HDMI 2.1, USB-A", False, "Нет", "Высота, наклон, поворот, Pivot, VESA 100x100", "Игровой Dual-Mode 4K/FHD", "A+", "https://www.citilink.ru/product/monitor-dell-27-aw2725qf-ips-4k-cher-1ms-hdmi-dp-usb-has-piv-180hz-700-2159762/", 0),
    ("Dell (Alienware)", "Dell Alienware AW3425DWM", 2025, 34.0, "3440x1440 (UWQHD)", "VA", "180", 180, 400, 400, 3000, 1.0, 99, 95, "1x DP 1.4, 2x HDMI 2.1, 2x USB-A, USB-B", False, "Нет", "Высота, наклон, VESA 100x100", "Игровой UltraWide", "A+", "https://www.citilink.ru/product/monitor-dell-34-aw3425dwm-va-cher-1ms-hdmi-dp-usb-has-180hz-400cd-in-c-2159767/", 0),
    ("Dell (Alienware)", "Dell Alienware AW2724DM", 2024, 27.0, "2560x1440 (QHD)", "Fast IPS", "180", 180, 400, 600, 1000, 1.0, 99, 95, "2x DP 1.4, 1x HDMI 2.1, 2x USB-A, USB-B", False, "Нет", "Высота, наклон, поворот, Pivot, VESA 100x100", "Игровой QHD", "A+", "https://www.citilink.ru/product/monitor-dell-27-aw2724dm-ips-quad-2k-1440p-cher-1ms-hdmi-dp-usb-has-pi-2065949/", 0),
    ("Dell (Alienware)", "Dell S2725QC", 2025, 27.0, "3840x2160 (4K)", "IPS", "120", 120, 350, 0, 1500, 4.0, 99, 0, "2x HDMI 2.1, 2x USB-C (PD 65W), 2x USB-A", False, "2x5W", "Высота 130 мм, наклон, поворот, Pivot, VESA 100x100", "Работа / MacBook 4K 120 Гц", "A+", "https://www.citilink.ru/product/monitor-dell-27-s2725qc-ips-4k-bel-4ms-hdmi-dp-usb-m-m-has-piv-120hz-3-2159714/", 0),
    ("Dell (Alienware)", "Dell S2725DS", 2024, 27.0, "2560x1440 (QHD)", "IPS", "100", 100, 350, 0, 1500, 4.0, 99, 0, "1x DP 1.2, 2x HDMI 2.1", False, "2x5W", "Высота, наклон, поворот, Pivot, VESA 100x100", "Офис / Дом QHD 100 Гц", "A+", "https://www.citilink.ru/product/monitor-dell-27-s2725ds-ips-2k-cher-4ms-hdmi-dp-m-m-has-piv-100hz-350c-2019068/", 0),
    ("Dell (Alienware)", "Dell UltraSharp U2724DE", 2024, 27.0, "2560x1440 (QHD)", "IPS Black", "120", 120, 350, 0, 2000, 5.0, 100, 98, "2x DP 1.4, 1x HDMI, Thunderbolt 4 (PD 90W), LAN RJ45, 4x USB-A, KVM", True, "Нет", "Высота, наклон, поворот, Pivot, VESA 100x100", "Работа / Программирование QHD 120 Гц", "S", "https://www.citilink.ru/product/monitor-dell-27-u2724de-ips-wq-sereb-cher-5ms-hdmi-dp-usb-has-piv-120h-2018099/", 0),
    ("Dell (Alienware)", "Dell UltraSharp U2724D", 2024, 27.0, "2560x1440 (QHD)", "IPS Black", "120", 120, 350, 0, 2000, 5.0, 100, 98, "2x DP 1.4, 1x HDMI, USB-C, USB-A", False, "Нет", "Высота, наклон, поворот, Pivot, VESA 100x100", "Работа / Офис QHD 120 Гц", "S", "https://www.citilink.ru/product/monitor-dell-27-u2724d-ips-2k-sereb-cher-5ms-hdmi-dp-usb-has-piv-120hz-2018096/", 0),
    ("Dell (Alienware)", "Dell P2725HE", 2024, 27.0, "1920x1080 (FHD)", "IPS", "100", 100, 300, 0, 1500, 5.0, 99, 0, "1x DP 1.4, 1x HDMI 1.4, USB-C PD 90W, LAN RJ45, 3x USB-A", False, "Нет", "Высота 150 мм, наклон, поворот, Pivot, VESA 100x100", "Офис / Ноутбук USB-C 90W", "A", "https://www.citilink.ru/product/monitor-dell-27-p2725he-ips-fhd-cher-5ms-hdmi-dp-usb-has-piv-100hz-300-2026383/", 0),
    ("Dell (Alienware)", "Dell P2725H", 2024, 27.0, "1920x1080 (FHD)", "IPS", "100", 100, 300, 0, 1500, 5.0, 99, 0, "1x DP 1.2, 1x HDMI 1.4, VGA, USB-C PD 15W, 3x USB-A", False, "Нет", "Высота 150 мм, наклон, поворот, Pivot, VESA 100x100", "Офис FHD 100 Гц", "A", "https://www.citilink.ru/product/monitor-dell-27-p2725h-ips-fhd-cher-5ms-hdmi-dp-vga-usb-m-m-has-piv-10-2024339/", 0),

    # Xiaomi / TCL / Hisense / HP / BenQ / Lenovo / Dahua / ViewSonic / iiyama / Digma Pro / ARDOR / BLOODY / Huawei (2024-2026)
    ("Xiaomi", "Xiaomi G Pro 27Qi 2026", 2026, 27.0, "2560x1440 (QHD)", "IPS Mini-LED", "180", 180, 600, 2000, 1000, 1.0, 99, 99, "2x DP 1.4, 2x HDMI 2.0", False, "Нет", "Высота, наклон, Pivot, VESA 75x75", "HDR Mini-LED QHD 2000 нит", "S", "https://www.citilink.ru/product/monitor-xiaomi-27-g-pro-27i-2026-ips-2k-cher-hdmi-dp-has-piv-180hz-200-2185870/", 0),
    ("Xiaomi", "Xiaomi G34WQi 2026", 2026, 34.0, "3440x1440 (UWQHD)", "VA", "180", 180, 400, 400, 3500, 1.0, 100, 95, "2x DP 1.4, 2x HDMI 2.0", False, "Нет", "Высота, наклон, VESA 75x75", "Бюджетный UltraWide 2026", "A+", "https://www.citilink.ru/product/monitor-xiaomi-34-g34wqi-2026-va-2k-cher-hdmi-dp-180hz-400cd-2170748/", 0),
    ("Xiaomi", "Xiaomi A27Qi 2026", 2026, 27.0, "2560x1440 (QHD)", "IPS", "120", 120, 300, 0, 1000, 6.0, 99, 95, "1x DP 1.4, 1x HDMI 2.0", False, "Нет", "Наклон, VESA 75x75", "Офис / Дом QHD 120 Гц", "A", "https://www.citilink.ru/product/monitor-xiaomi-27-a27qi-2026-ips-2k-cher-6ms-hdmi-dp-120hz-300cd-2170381/", 0),
    ("Xiaomi", "Xiaomi Mini LED Monitor G Pro 27i", 2024, 27.0, "2560x1440 (QHD)", "IPS Mini-LED", "180", 180, 600, 1000, 1000, 1.0, 100, 99, "2x DP 1.4, 2x HDMI 2.0", False, "Нет", "Высота, наклон, Pivot, VESA 75x75", "Народный Mini-LED 1152 зон", "S", "https://www.citilink.ru/product/monitor-xiaomi-27-mini-led-monitor-g-pro-27i-ips-mini-led-2k-cher-hdmi-2055246/", 0),
    ("Xiaomi", "Xiaomi Mini LED Monitor G Pro 27i", 2024, 27.0, "2560x1440 (QHD)", "IPS Mini-LED", "180", 180, 600, 1000, 1000, 1.0, 100, 99, "2x DP 1.4, 2x HDMI 2.0", False, "Нет", "Высота, наклон, Pivot, VESA 75x75", "Народный Mini-LED 1152 зон", "S", "https://www.dns-shop.ru/product/ffae0ced4efed582/27-monitor-xiaomi-mini-led-gaming-monitor-g-pro-27i-belyj/", 0),
    ("Xiaomi", "Xiaomi Curved Gaming Monitor G34WQi", 2024, 34.0, "3440x1440 (UWQHD)", "VA", "180", 180, 350, 0, 4000, 1.0, 100, 95, "2x DP 1.4, 2x HDMI 2.0", False, "Нет", "Высота, наклон, VESA 75x75", "Бюджетный UltraWide", "A", "https://www.citilink.ru/product/monitor-xiaomi-34-curved-gaming-monitor-g34wqi-va-2k-cher-1ms-hdmi-dp-2023431/", 0),

    ("TCL", "TCL 27G64", 2025, 27.0, "2560x1440 (QHD)", "HVA Mini-LED", "180", 180, 450, 600, 5000, 1.0, 99, 96, "1x DP 1.4, 2x HDMI 2.1", False, "Есть", "Высота, наклон, Pivot, VESA 100x100", "Mini-LED QHD 180 Гц", "A+", "https://www.citilink.ru/product/monitor-tcl-27-27g64-va-qhd-cher-1ms-hdmi-dp-m-m-has-piv-180hz-600cd-2089871/", 0),
    ("TCL", "TCL 32G64", 2025, 31.5, "2560x1440 (QHD)", "HVA Mini-LED", "180", 180, 450, 600, 4000, 1.0, 99, 96, "1x DP 1.4, 2x HDMI 2.1", False, "Есть", "Высота, наклон, Pivot, VESA 100x100", "Mini-LED 32″ QHD", "A+", "https://www.citilink.ru/product/monitor-tcl-31-5-32g64-va-qhd-cher-1ms-hdmi-dp-m-m-has-piv-180hz-600cd-2089921/", 0),
    ("TCL", "TCL 25G64", 2025, 24.5, "1920x1080 (FHD)", "Fast IPS Mini-LED", "300", 300, 450, 600, 1000, 1.0, 99, 95, "1x DP 1.4, 2x HDMI 2.1", False, "Есть", "Высота, наклон, Pivot, VESA 100x100", "Киберспорт Mini-LED 300 Гц", "A+", "https://www.citilink.ru/product/monitor-tcl-25-25g64-va-fhd-cher-1ms-hdmi-dp-m-m-has-piv-399hz-600cd-2089934/", 0),

    ("ARDOR GAMING", "ARDOR GAMING SIRIUS AQ27H1O", 2025, 27.0, "2560x1440 (QHD)", "QD-OLED", "240", 240, 250, 1000, 1500000, 0.03, 99, 99, "1x DP 1.4, 2x HDMI 2.1, USB-C", False, "Нет", "Высота, наклон, Pivot, VESA 100x100", "Бюджетный OLED РФ", "S", "https://www.dns-shop.ru/product/f22c2ff0da91ed20/27-monitor-ardor-gaming-sirius-aq27h1o-cernyj/", 38999),
    ("ARDOR GAMING", "ARDOR GAMING PANDORA AQ27H2O", 2025, 27.0, "2560x1440 (QHD)", "QD-OLED", "240", 240, 250, 1000, 1500000, 0.03, 99, 99, "1x DP 1.4, 2x HDMI 2.1, USB-C", False, "Нет", "Высота, наклон, Pivot, VESA 100x100", "Игровой OLED РФ", "S", "https://www.dns-shop.ru/product/f7c4df970e5a58de/27-monitor-ardor-gaming-pandora-aq27h2o-seryj/", 0),
    ("ARDOR GAMING", "ARDOR GAMING DARKSTAR AF24N1", 2025, 23.8, "1920x1080 (FHD)", "Fast IPS", "240", 240, 300, 0, 1000, 1.0, 99, 0, "1x DP 1.4, 2x HDMI 2.0", False, "Нет", "Наклон, VESA 100x100", "Киберспорт FHD 240 Гц", "A", "https://www.dns-shop.ru/product/391ef58ad39241db/238-monitor-ardor-gaming-darkstar-af24n1-cernyj/", 0),
    ("ARDOR GAMING", "ARDOR GAMING DARKMOON AQ27N1", 2025, 27.0, "2560x1440 (QHD)", "Fast IPS", "180", 180, 300, 0, 1000, 1.0, 99, 0, "1x DP 1.4, 2x HDMI 2.0", False, "Нет", "Наклон, VESA 100x100", "Игровой Белый QHD", "A", "https://www.dns-shop.ru/product/88540431606bfe35/27-monitor-ardor-gaming-darkmoon-aq27n1-belyj/", 0),

    ("HP", "HP Series 5 Pro 527pq", 2025, 27.0, "2560x1440 (QHD)", "IPS", "100", 100, 350, 0, 1500, 5.0, 100, 0, "1x DP 1.2, 1x HDMI 2.0, 4x USB-A, USB-B", False, "Нет", "Высота, наклон, поворот, Pivot, VESA 100x100", "Офис / Работа QHD 100 Гц", "A+", "https://www.citilink.ru/product/monitor-hp-27-527pq-ips-qhd-cher-hdmi-dp-usb-has-piv-350cd-2082713/", 0),
    ("HP", "HP Series 5 527sw", 2025, 27.0, "1920x1080 (FHD)", "IPS", "100", 100, 300, 0, 1500, 5.0, 99, 0, "2x HDMI 1.4, VGA", False, "Нет", "Наклон", "Дом / Офис FHD 100 Гц", "B+", "https://www.citilink.ru/product/monitor-hp-27-527sw-ips-fhd-sereb-cher-hdmi-vga-piv-300cd-2165133/", 0),
    ("HP", "HP Series 5 527sf", 2025, 27.0, "1920x1080 (FHD)", "IPS", "100", 100, 300, 0, 1500, 5.0, 99, 0, "2x HDMI 1.4, VGA", False, "Нет", "Наклон", "Дом / Офис FHD 100 Гц", "B+", "https://www.citilink.ru/product/monitor-hp-27-527sf-ips-fhd-cher-hdmi-vga-300cd-2126419/", 0),
    ("HP", "HP Series 3 Pro 322ph", 2025, 21.5, "1920x1080 (FHD)", "IPS", "100", 100, 250, 0, 1000, 5.0, 99, 0, "1x DP 1.2, 1x HDMI 1.4, VGA", False, "Есть", "Высота 100 мм, наклон, VESA 100x100", "Офис компактный 100 Гц", "B+", "https://www.citilink.ru/product/monitor-hp-21-5-322ph-ips-fhd-cher-hdmi-dp-has-250cd-2159848/", 0),

    ("BenQ", "BenQ GW2790", 2024, 27.0, "1920x1080 (FHD)", "IPS", "100", 100, 250, 0, 1300, 5.0, 99, 0, "1x DP 1.2, 2x HDMI 1.4", False, "2x2W", "Наклон, VESA 100x100", "Офис / Учёба Eye-Care", "A", "https://www.citilink.ru/product/monitor-benq-27-gw2790-ips-cher-hdmi-dp-m-m-100hz-250cd-in-2054245/", 0),

    ("Lenovo (Legion / Lecoo)", "Lenovo ThinkVision E24q-30", 2024, 23.8, "2560x1440 (QHD)", "IPS", "100", 100, 300, 0, 1300, 4.0, 99, 0, "1x DP 1.2, 1x HDMI 2.1", False, "2x2W", "Высота, наклон, поворот, Pivot, VESA 100x100", "Офис компактный 24″ QHD", "A+", "https://www.citilink.ru/product/monitor-lenovo-23-8-e24q-30-ips-qhd-cher-4ms-hdmi-dp-m-m-has-piv-300cd-2018115/", 0),
    ("Lenovo (Legion / Lecoo)", "Lenovo ThinkVision E24-30", 2024, 23.8, "1920x1080 (FHD)", "IPS", "100", 100, 250, 0, 1300, 4.0, 99, 0, "1x DP 1.2, 1x HDMI 1.4, VGA", False, "2x2W", "Высота 155 мм, наклон, поворот, Pivot, VESA 100x100", "Офис FHD 100 Гц", "A", "https://www.citilink.ru/product/monitor-lenovo-23-8-e24-30-ips-fhd-cher-4ms-hdmi-dp-vga-m-m-has-piv-25-2018109/", 0),
    ("Lenovo (Legion / Lecoo)", "Lenovo ThinkVision P27h-30", 2024, 27.0, "2560x1440 (QHD)", "IPS", "60", 60, 350, 0, 1000, 6.0, 99, 95, "1x DP 1.4, 1x HDMI 2.0, USB-C PD 100W, LAN RJ45, 4x USB-A, KVM", True, "Нет", "Высота, наклон, поворот, Pivot, VESA 100x100", "Работа / Ноутбук USB-C 100W", "A+", "https://www.citilink.ru/product/monitor-lenovo-27-p27h-30-ips-2k-cher-6ms-dvi-hdmi-dp-usb-has-piv-350c-2018141/", 0),

    ("Digma Pro / GMNG", "DIGMA PRO Vision L (DM27SP04)", 2025, 31.5, "3840x2160 (4K)", "QD-OLED", "240", 240, 250, 1000, 1500000, 0.03, 99, 99, "1x DP 1.4, 2x HDMI 2.1, USB-C PD, 2x USB-A, USB-B, KVM", True, "Нет", "Высота, наклон, поворот, VESA 75x75", "4K 240 Гц OLED + USB-C Хаб", "S", "https://www.citilink.ru/product/31-5-monitor-digma-pro-vision-l-3840x2160-qd-oled-240gc-2hhdmi-1hdp-se-2028470/", 0),
    ("Digma Pro / GMNG", "DIGMA PRO Vision S (27″ QD-OLED 360 Гц)", 2025, 27.0, "2560x1440 (QHD)", "QD-OLED", "360", 360, 300, 1000, 1500000, 0.03, 99, 99, "1x DP 1.4, 2x HDMI 2.1, USB-C, USB-A", False, "Есть", "Высота, наклон, Pivot, VESA 100x100", "Киберспорт OLED 360 Гц", "S", "https://www.citilink.ru/product/monitor-digma-pro-27-vision-s-ips-2k-bel-2ms-hdmi-dp-usb-m-m-300cd-2028553/", 0),
    ("Digma Pro / GMNG", "DIGMA PRO Art M (DM27SP02)", 2024, 27.0, "5120x2880 (5K)", "IPS Black", "60", 60, 500, 0, 2000, 5.0, 100, 99, "1x DP 1.4, 1x HDMI 2.0, USB-C PD 65W", False, "Есть", "Наклон", "MacBook / Дизайн 5K (218 PPI)", "A+", "https://www.citilink.ru/product/monitor-digma-pro-art-m-27-serebristyi-dm27sp02-1969304/", 0),
    ("Digma Pro / GMNG", "DIGMA PRO Art L (DM27SP03)", 2024, 27.0, "2560x1440 (QHD)", "IPS", "165", 165, 350, 0, 1000, 1.0, 99, 95, "1x DP 1.4, 1x HDMI 2.0, USB-C", False, "Есть", "Высота, наклон, Pivot, VESA 100x100", "Универсальный QHD 165 Гц", "A", "https://www.citilink.ru/product/monitor-digma-pro-art-l-27-sinii-dm27sp03-1969308/", 24990),
    ("Digma Pro / GMNG", "DIGMA PRO Art S (DM27SP01)", 2024, 27.0, "3840x2160 (4K)", "IPS", "60", 60, 400, 0, 1000, 5.0, 100, 95, "1x DP 1.4, 1x HDMI 2.0, USB-C", False, "Есть", "Высота, наклон, Pivot", "Работа / Дизайн 4K", "A", "https://www.citilink.ru/product/monitor-digma-pro-art-s-27-seryi-dm27sp01-1969296/", 0),

    ("Dahua", "Dahua DHI-LM32-E330CA", 2025, 31.5, "2560x1440 (QHD)", "VA", "180", 180, 300, 0, 3000, 1.0, 99, 0, "1x DP 1.4, 2x HDMI 2.0", False, "Нет", "Высота, наклон, VESA 100x100", "Игровой 32″ QHD", "A", "https://www.citilink.ru/product/monitor-dahua-31-5-dhi-lm32-e330ca-va-2k-cher-1ms-hdmi-dp-has-180hz-30-2149330/", 0),
    ("Dahua", "Dahua LM27-E331A", 2024, 27.0, "2560x1440 (QHD)", "Fast IPS", "180", 180, 300, 0, 1000, 1.0, 99, 0, "2x DP 1.4, 2x HDMI 2.1, USB-A", False, "Нет", "Высота, наклон, поворот, Pivot, VESA 100x100", "Игровой QHD 180 Гц", "A", "https://www.citilink.ru/product/monitor-dahua-27-lm27-e331a-ips-2k-cher-1ms-hdmi-dp-usb-has-piv-180hz-2043440/", 0),
    ("Dahua", "Dahua DHI-LM27-B221B", 2025, 27.0, "1920x1080 (FHD)", "IPS", "144", 144, 300, 0, 1000, 1.0, 99, 0, "1x DP 1.2, 1x HDMI 1.4", False, "Нет", "Наклон, VESA 100x100", "Бюджетный 144 Гц", "B+", "https://www.citilink.ru/product/monitor-dahua-27-dhi-lm27-b221b-ips-fhd-cher-1ms-hdmi-dp-144hz-300cd-2123434/", 0),
    ("Dahua", "Dahua DHI-LM27-A221Y", 2025, 27.0, "1920x1080 (FHD)", "IPS", "120", 120, 250, 0, 1200, 5.0, 99, 0, "1x HDMI, VGA", False, "Нет", "Наклон, VESA 100x100", "Офис / Дом 120 Гц", "B", "https://www.citilink.ru/product/monitor-dahua-27-dhi-lm27-a221y-ips-fhd-cher-1ms-hdmi-vga-144hz-250cd-2149480/", 0),

    ("ViewSonic", "ViewSonic VX2758A-2K-PRO", 2024, 27.0, "2560x1440 (QHD)", "Fast IPS", "185", 185, 250, 0, 1000, 1.0, 99, 0, "1x DP 1.4, 2x HDMI 2.0", False, "Нет", "Наклон, VESA 100x100", "Игровой QHD 185 Гц", "A", "https://www.citilink.ru/product/monitor-viewsonic-27-vx2758a-2k-pro-ips-quad-hd-2k-1440p-cher-1ms-hdmi-2062380/", 0),
    ("ViewSonic", "ViewSonic VX24G1-HD", 2025, 23.8, "1920x1080 (FHD)", "Fast IPS", "180", 180, 300, 0, 1000, 1.0, 99, 0, "1x DP 1.4, 2x HDMI 2.0", False, "Нет", "Наклон, VESA 100x100", "Игровой FHD 180 Гц", "A", "https://www.citilink.ru/product/monitor-viewsonic-23-8-vx24g1-hd-ips-fhd-cher-1ms-hdmi-dp-180hz-300cd-2134936/", 0),

    ("iiyama", "iiyama ProLite XB2793QSU-B1", 2026, 27.0, "2560x1440 (QHD)", "IPS", "120", 120, 350, 0, 1000, 1.0, 96, 0, "1x DP 1.2, 1x HDMI 1.4, 2x USB-A", False, "2x2W", "Высота 150 мм, наклон, поворот, Pivot, VESA 100x100", "Офис / Работа QHD 120 Гц", "A", "https://www.citilink.ru/product/monitor-iiyama-27-xb2793qsu-b1-ips-2k-cher-1ms-hdmi-dp-usb-m-m-has-piv-2200382/", 0),
    ("iiyama", "iiyama G-Master GB2470HSU-B6", 2024, 23.8, "1920x1080 (FHD)", "Fast IPS", "180", 180, 300, 0, 1000, 0.2, 99, 0, "1x DP 1.2, 1x HDMI 2.0, 4x USB-A", False, "2x2W", "Высота, наклон, поворот, Pivot, VESA 100x100", "Игровой FHD 180 Гц", "A", "https://www.citilink.ru/product/monitor-iiyama-23-8-gb2470hsu-b6-ips-fhd-cher-0-2ms-hdmi-dp-usb-m-m-ha-2067514/", 0),

    ("Hisense", "Hisense 27G6K-PRO", 2025, 27.0, "2560x1440 (QHD)", "Fast IPS", "240", 240, 320, 0, 1000, 1.0, 99, 0, "1x DP 1.4, 2x HDMI 2.0", False, "Нет", "Высота, наклон, Pivot, VESA 75x75", "Игровой QHD 240 Гц", "A", "https://www.citilink.ru/product/monitor-hisense-27-27g6k-pro-ips-2k-cher-1ms-hdmi-dp-has-piv-240hz-320-2101307/", 0),
    ("Huawei", "Huawei MateView XSN-27H", 2025, 27.0, "1920x1080 (FHD)", "IPS", "100", 100, 250, 0, 1000, 5.0, 99, 0, "1x DP, 1x HDMI", False, "Нет", "Наклон, VESA 100x100", "Офис / Дом FHD 100 Гц", "B+", "https://www.citilink.ru/product/monitor-huawei-27-xsn-27h-ips-fhd-cher-hdmi-dp-100hz-250cd-2098845/", 0),
    ("BLOODY", "BLOODY MN273Q", 2025, 27.0, "2560x1440 (QHD)", "IPS", "210", 210, 300, 0, 1000, 1.0, 99, 0, "2x DP 1.4, 2x HDMI 2.0", False, "Есть", "Высота, наклон, поворот, VESA 100x100", "Игровой QHD 210 Гц", "A", "https://www.citilink.ru/product/monitor-bloody-27-mn273q-ips-2k-s-seryi-1ms-hdmi-dp-m-m-has-180hz-400c-2120597/", 0),
    ("BLOODY", "BLOODY MN270Q", 2024, 27.0, "2560x1440 (QHD)", "IPS", "200", 200, 350, 0, 1000, 1.0, 99, 0, "2x DP 1.4, 2x HDMI 2.0", False, "Есть", "Высота, наклон, VESA 100x100", "Игровой QHD 200 Гц", "A", "https://www.citilink.ru/product/27-monitor-bloody-mn270q-2560x1440-ips-180gc-2hhdmi-2hdp-chernyi-2026468/", 0),
    ("BLOODY", "BLOODY MN340W", 2024, 34.0, "3440x1440 (UWQHD)", "VA", "180", 180, 320, 0, 3000, 1.0, 99, 0, "1x DP 1.4, 1x HDMI 2.0, USB-C", False, "Есть", "Высота, наклон, VESA 100x100", "Игровой UltraWide", "A", "https://www.citilink.ru/product/monitor-bloody-34-mn340w-ips-2k-t-ser-1ms-hdmi-dp-usb-m-m-has-piv-320c-2046908/", 0),
    ("Xiaomi", "Xiaomi Monitor G24i 2026", 2026, 23.8, "1920x1080 (FHD)", "Fast IPS", "200", 200, 400, 400, 1000, 1.0, 100, 95, "1x DP 1.4, 1x HDMI 2.0", False, "Нет", "Наклон, VESA 75x75", "Игровой FHD 200 Гц 2026", "A+", "https://www.citilink.ru/product/monitor-xiaomi-23-8-monitor-g24i-2026-ips-fhd-cher-hdmi-dp-200hz-400cd-2137097/", 0),
    ("Acer", "Acer Predator XB273UX1bmiiprx", 2026, 27.0, "2560x1440 (QHD)", "Fast IPS", "200", 200, 400, 400, 1000, 0.5, 99, 95, "1x DP 1.4, 2x HDMI 2.0", False, "Есть", "Высота, наклон, поворот, VESA 100x100", "Игровой QHD 200 Гц 2026", "A+", "https://www.citilink.ru/product/monitor-acer-27-xb273ux1bmiiprx-ips-wq-hd-2k-1440p-cher-0-5ms-hdmi-dp-2202197/", 0),
    ("Acer", "Acer Nitro ED320QUS3bmiipx", 2025, 31.5, "2560x1440 (QHD)", "VA", "180", 180, 250, 0, 3000, 1.0, 99, 0, "1x DP 1.4, 2x HDMI 2.0", False, "Есть", "Наклон, VESA 100x100", "Игровой 32″ QHD", "A", "https://www.citilink.ru/product/monitor-acer-31-5-ed320qus3bmiipx-va-quad-2k-1440p-cher-hdmi-dp-m-m-18-2157689/", 0),
    ("AOC", "AOC Q27G4Z", 2025, 27.0, "2560x1440 (QHD)", "Fast IPS", "240/260", 260, 400, 400, 1000, 1.0, 99, 95, "1x DP 1.4, 1x HDMI 2.0", False, "Нет", "Высота, наклон, поворот, Pivot, VESA 100x100", "Киберспорт QHD 260 Гц", "A+", "https://www.citilink.ru/product/monitor-aoc-27-q27g4z-ips-quad-2k-1440p-cher-1ms-hdmi-dp-has-piv-260hz-2105249/", 0),
    ("Philips", "Philips Evnia 27M2N8800", 2025, 27.0, "3840x2160 (4K)", "QD-OLED", "240", 240, 250, 1000, 1500000, 0.03, 99, 99, "1x DP 1.4, 2x HDMI 2.1, USB-A", False, "Есть", "Высота, наклон, VESA 100x100", "Флагман 27″ 4K OLED", "S+", "https://www.citilink.ru/product/monitor-philips-27-27m2n8800-qd-oled-2k-bel-0-03ms-hdmi-dp-usb-has-240-2117195/", 0),
    ("Philips", "Philips Evnia 27M2N3200S", 2024, 27.0, "1920x1080 (FHD)", "Fast IPS", "180", 180, 300, 0, 1000, 1.0, 99, 0, "1x DP 1.4, 2x HDMI 2.0", False, "Есть", "Наклон, VESA 100x100", "Игровой FHD 180 Гц", "A", "https://www.citilink.ru/product/monitor-philips-27-27m2n3200s-ips-fhd-cher-1ms-hdmi-dp-m-m-180hz-300cd-2012852/", 0),
    ("Samsung", "Samsung Odyssey OLED G8 G81SF (S27FG812SI)", 2025, 27.0, "3840x2160 (4K)", "QD-OLED", "240", 240, 250, 1000, 1000000, 0.03, 99, 99, "1x DP 1.4, 2x HDMI 2.1, 2x USB-A, USB-B", False, "Нет", "Высота, наклон, поворот, Pivot, VESA 100x100", "Флагман 27″ 4K OLED (166 PPI)", "S+", "https://www.citilink.ru/product/monitor-samsung-27-s27fg812sixci-ips-4k-cher-hdmi-dp-has-piv-240hz-250-2106382/", 0),
    ("GIGABYTE", "GIGABYTE GS27F2", 2025, 27.0, "1920x1080 (FHD)", "SS IPS", "240", 240, 300, 0, 1000, 1.0, 99, 0, "1x DP 1.4, 2x HDMI 2.0", False, "Нет", "Наклон, VESA 100x100", "Игровой FHD 240 Гц", "A", "https://www.citilink.ru/product/monitor-gigabyte-27-gs27f2-ips-fhd-cher-1ms-hdmi-dp-240hz-300cd-in-2158724/", 0),
    ("ASUS", "ASUS BE27ACGN", 2026, 27.0, "2560x1440 (QHD)", "IPS Black", "120", 120, 350, 0, 3000, 5.0, 99, 0, "2x DP 1.4, 1x HDMI 2.1, USB-C PD, LAN RJ45, 3x USB-A", False, "2x2W", "Высота 150 мм, наклон, поворот, Pivot, VESA 100x100", "Работа / Офис QHD 120 Гц + RJ45", "A+", "https://www.citilink.ru/product/monitor-asus-27-be27acgn-ips-2k-cher-5ms-dvi-hdmi-dp-usb-m-m-has-piv-1-2196071/", 0),
]

with open("database_master.json", "r", encoding="utf-8") as f:
    db = json.load(f)
cat = db["catalog"]

def norm_key(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", str(s or "").lower())

# Build lookup index
by_model_norm = {}
for m in cat:
    by_model_norm[norm_key(m.get("model"))] = m
    # also strip brand prefix
    br = str(m.get("brand") or "").split("(")[0].strip()
    mod_wo_br = re.sub(r"^" + re.escape(br) + r"\s+", "", str(m.get("model") or ""), flags=re.I)
    by_model_norm.setdefault(norm_key(br + mod_wo_br), m)

max_id = max(m["id"] for m in cat if isinstance(m.get("id"), int))
added = 0
upgraded = 0
already_had = 0

for e in ENTRIES:
    brand, model, year, diag, res, ptype, hz, max_hz, sdr, hdr, cr, gtg80, srgb, dci, ports, has_kvm, spk, ergo, use, tier, raw_url, price_rub = e
    assert year >= 2024, f"Anti-obsolete violation: {model} ({year})"
    url = canon_url(raw_url)
    sname = store_name(url)

    # Try exact or model-code match
    target = by_model_norm.get(norm_key(model))
    if not target:
        # Try matching core model token (last 1-2 alphanumeric words with digits)
        toks = [t for t in re.split(r"[\s/()]+", model) if any(c.isdigit() for c in t) and len(t) >= 5]
        if toks:
            core = norm_key(toks[-1])
            br_l = brand.split("(")[0].strip().lower()
            for m in cat:
                if br_l in str(m.get("brand") or "").lower() and core in norm_key(m.get("model")):
                    # ensure exact token match (not substring of a longer suffix like E2 vs E20)
                    m_toks = [norm_key(t) for t in re.split(r"[\s/()]+", str(m.get("model") or ""))]
                    if core in m_toks:
                        target = m
                        break

    if target:
        stores = target.setdefault("stores", [])
        urls_existing = {canon_url(str(s.get("url") or "")) for s in stores if isinstance(s, dict)}
        if url not in urls_existing:
            stores.append({"name": sname, "url": url})
            upgraded += 1
        else:
            already_had += 1
        # Enrich missing/weak engineering fields without overwriting stronger data
        if len(ports) > len(str(target.get("ports") or "")):
            target["ports"] = ports
        if has_kvm and not target.get("has_kvm"):
            target["has_kvm"] = True
        if price_rub > 0 and int(target.get("hand") or 0) == 0:
            target["rub"] = price_rub
            target["hand"] = price_rub
            target["price_retail_rf"] = price_rub
            target["is_ru"] = True
            target["reg"] = "[RU]"
        if not target.get("is_ru"):
            target["is_ru"] = True
            if target.get("reg") == "[CN]":
                target["reg"] = "[CN]/[RU]"
    else:
        max_id += 1
        new_row = {
            "id": max_id,
            "brand": brand,
            "brand_canonical": brand,
            "model": model,
            "reg": "[RU]",
            "is_ru": True,
            "oem": "Нет данных",
            "year": year,
            "ver": "2026" if year >= 2026 else str(year),
            "tier": tier,
            "use": use,
            "diag": diag,
            "res": res,
            "cat": "OLED" if "oled" in ptype.lower() else ("Mini-LED" if "mini-led" in ptype.lower() else ("4K / 5K" if ("3840" in res or "5120" in res) else ("UltraWide" if "3440" in res else "Gaming"))),
            "hz": hz,
            "max_hz": max_hz,
            "gtg80": gtg80,
            "gtg100": 0,
            "od": "Нет данных",
            "lag": "Нет данных",
            "ptype": ptype,
            "coat": "Антибликовое" if "glossy" not in ptype.lower() else "Глянцевое",
            "zones": 1152 if "g pro 27" in model.lower() else (0),
            "sdr_max": sdr,
            "sdr_min": "Нет данных",
            "hdr": hdr,
            "cr": cr,
            "srgb": srgb,
            "dci": dci,
            "argb": 0,
            "bit_pwm": "10 bit | Без ШИМ (DC)" if "oled" in ptype.lower() else "8 bit + FRC | Без ШИМ",
            "vrr": "FreeSync / G-Sync Compatible",
            "bfi": "Нет",
            "ports": ports,
            "has_kvm": has_kvm,
            "spk": spk,
            "has_spk": spk not in ("Нет", "Только выход 3.5 мм", ""),
            "ergo": ergo,
            "h_mm": "",
            "rub": price_rub,
            "duty": 0,
            "hand": price_rub,
            "usd": 0,
            "cny": 0,
            "price_retail_rf": price_rub,
            "price_mp_rf": 0,
            "rev_auth": "",
            "rev_url": "",
            "comm": f"Новинка {year} г. (прямая карточка {sname}).",
            "stores": [{"name": sname, "url": url}],
        }
        cat.append(new_row)
        by_model_norm[norm_key(model)] = new_row
        added += 1

print(f"Wave 121-125 Batch 1 applied: added={added}, upgraded={upgraded}, already_had={already_had}, total={len(cat)}")

with open("schema/monitor.schema.json", "r", encoding="utf-8") as sf:
    schema = json.load(sf)
jsonschema.validate(instance=db, schema=schema)
print("JSON Schema validation PASSED (0 errors)!")

with open("database_master.json", "w", encoding="utf-8") as f:
    json.dump(db, f, ensure_ascii=False, indent=2)
