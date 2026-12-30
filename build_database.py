#!/usr/bin/env python3
"""Unified Single-Source-of-Truth (SSOT) Builder & Validator for monitor_full_database.

Reads canonical data from `database_master.json` (plus optional base templates for
XLSX styles and HTML shell) and deterministically builds & verifies:
  1. monitor_full_database.csv  (30 columns: 28 original + canonical brand & subbrand)
  2. monitor_full_database.xlsx (18 sheets, 65 columns on catalog sheets, clean numeric
                                 types, live formulas on summary & brand sheets)
  3. monitor_full_database.html (dictionary-compressed DB payload ~70% smaller,
                                 embedded offline CSS fallback, restored UI buttons)

Usage:
  python3 build_database.py --master database_master.json --outdir . [--verify] [--recalc]
"""

import argparse
import copy
import csv
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.parse
from collections import Counter
import openpyxl
from openpyxl.utils import get_column_letter

# Canonical brand normalization map (preserves raw brand, adds canonical brand + subbrand)
BRAND_NORMALIZATION_RULES = {
    "ARDOR GAMING": ("Ardor Gaming", ""),
    "ARDOR GAMING (DNS)": ("Ardor Gaming", "DNS"),
    "ASRock (Phantom Gaming)": ("ASRock", "Phantom Gaming"),
    "Bloody (A4Tech)": ("A4Tech", "Bloody"),
    "Dell (Alienware)": ("Dell", "Alienware"),
    "DEXP (DNS)": ("DEXP", "DNS"),
    "Dough (Spectrum Black)": ("Dough", "Spectrum Black"),
    "HP (OMEN)": ("HP", "OMEN"),
    "Lenovo (Legion / Lecoo)": ("Lenovo", "Legion / Lecoo"),
    "Philips (Evnia)": ("Philips", "Evnia"),
    "RedMagic (Nubia)": ("Nubia", "RedMagic"),
    "XPG (ADATA)": ("ADATA", "XPG"),
}


def normalize_brand(raw_brand: str) -> tuple[str, str]:
    """Return (canonical_brand, subbrand) without discarding the raw brand string."""
    b = str(raw_brand or "").strip()
    if b in BRAND_NORMALIZATION_RULES:
        return BRAND_NORMALIZATION_RULES[b]
    return (b, "")


def unwrap_google_url(val):
    if not isinstance(val, str) or "google.com/url?q=" not in val:
        return val
    return re.sub(
        r"https?://(?:www\.)?google\.com/url\?q=([^&\s]+)(?:&[^\s|;]*)?",
        lambda m: urllib.parse.unquote(m.group(1)),
        val,
    )


def parse_clean_number(val):
    """Convert pure numeric strings like '480' or '24.5' to int/float; keep mixed text intact."""
    if isinstance(val, (int, float)) or val is None:
        return val
    if isinstance(val, str):
        s = val.strip()
        if re.fullmatch(r"-?\d+", s):
            return int(s)
        if re.fullmatch(r"-?\d+\.\d+", s):
            return float(s)
    return val


def build_csv(master: dict, out_csv: str) -> None:
    """Build monitor_full_database.csv (all 28 original columns + 2 normalized brand columns)."""
    headers = [
        "ID", "Бренд", "Модель", "Регион / Позиционирование", "Год", "Тир (Рейтинг)",
        "Диагональ (″)", "Разрешение", "Макс. частота (Гц)", "Тип матрицы",
        "Инженерная модель панели (LCM)", "Субпиксельная структура", "Покрытие экрана",
        "Зоны FALD / Mini-LED", "Контрастность (:1)", "Яркость SDR (нит)",
        "Пиковая яркость HDR (нит)", "Охват sRGB (%)", "Охват DCI-P3 (%)",
        "Отклик GtG 80% (мс)", "Отклик GtG 100% (мс)", "Видеоинтерфейсы и порты",
        "Цена (₽)", "Пошлина РФ (₽)", "Итого на руки (₽)", "Цена ($)",
        "Прямая ссылка ДНС", "Ссылка на обзор / источник",
        "Бренд (Канонический)", "Суббренд / Линейка",
    ]
    with open(out_csv, "w", encoding="utf-8-sig", newline="") as fp:
        writer = csv.writer(fp)
        writer.writerow(headers)
        for item in master["catalog"]:
            dns_url = ""
            stores = item.get("stores", [])
            if isinstance(stores, list):
                for s in stores:
                    u = s.get("u", "") if isinstance(s, dict) else ""
                    if "dns-shop.ru/product/" in u:
                        dns_url = unwrap_google_url(u)
                        break
            elif isinstance(stores, str):
                m = re.search(r"https?://(?:www\.)?dns-shop\.ru/product/[^\s|;]+", unwrap_google_url(stores))
                if m:
                    dns_url = m.group(0)

            canon, sub = normalize_brand(item.get("brand", ""))
            writer.writerow([
                item.get("id", ""),
                item.get("brand", ""),
                item.get("model", ""),
                item.get("reg", ""),
                item.get("year", ""),
                item.get("tier", ""),
                item.get("diag", ""),
                item.get("res", ""),
                item.get("max_hz", ""),
                item.get("ptype", ""),
                item.get("pmodel", ""),
                item.get("subp", ""),
                item.get("coat", ""),
                item.get("zones", 0),
                item.get("cr", 0),
                item.get("sdr_max", 0),
                item.get("hdr", 0),
                item.get("srgb", 0),
                item.get("dci", 0),
                item.get("gtg80", 0),
                item.get("gtg100", 0),
                item.get("ports", ""),
                item.get("rub", 0),
                item.get("duty", 0),
                item.get("hand", 0),
                item.get("usd", 0),
                dns_url,
                unwrap_google_url(item.get("rev_url", "")),
                canon,
                sub,
            ])
    print(f"[CSV] Wrote {len(master['catalog'])} rows (30 cols) -> {out_csv}")


def copy_cell_style(src_cell, dst_cell):
    if src_cell.has_style:
        dst_cell.font = copy.copy(src_cell.font)
        dst_cell.fill = copy.copy(src_cell.fill)
        dst_cell.border = copy.copy(src_cell.border)
        dst_cell.alignment = copy.copy(src_cell.alignment)
        dst_cell.number_format = src_cell.number_format


def upgrade_xlsx(master: dict, template_xlsx: str, out_xlsx: str) -> None:
    """Upgrade monitor_full_database.xlsx: clean numeric types + 3 helper cols (65 cols) + live formulas."""
    wb = openpyxl.load_workbook(template_xlsx, data_only=False)
    catalog = master["catalog"]

    # Map model name (lowercased) & brand to item for fast lookup of max_hz, brand_canonical, subbrand
    by_bm = {}
    by_m = {}
    for it in catalog:
        b = str(it.get("brand", "")).strip().lower()
        m = str(it.get("model", "")).strip().lower()
        by_bm[(b, m)] = it
        by_m[m] = it

    def lookup_item(brand_val, model_val):
        b = str(brand_val or "").strip().lower()
        m = str(model_val or "").strip().lower()
        if (b, m) in by_bm:
            return by_bm[(b, m)]
        if m in by_m:
            return by_m[m]
        # Strip trailing [...] or (...) tags for XLSX variants
        m_clean = re.sub(r"\s*\[.*?\]\s*$", "", m).strip()
        if (b, m_clean) in by_bm:
            return by_bm[(b, m_clean)]
        if m_clean in by_m:
            return by_m[m_clean]
        m_clean2 = re.sub(r"\s*\(.*?\)\s*$", "", m_clean).strip()
        if (b, m_clean2) in by_bm:
            return by_bm[(b, m_clean2)]
        return None

    def extract_max_hz_fallback(hz_val):
        if isinstance(hz_val, (int, float)):
            return int(hz_val) if float(hz_val).is_integer() else float(hz_val)
        nums = re.findall(r"\d+(?:\.\d+)?", str(hz_val or ""))
        if nums:
            vals = [float(x) for x in nums if float(x) <= 2000]
            if vals:
                mx = max(vals)
                return int(mx) if mx.is_integer() else mx
        return 60

    numeric_cols_62 = [4, 9, 12, 13, 14, 29, 32, 33, 34, 35, 41, 42, 43, 57, 58, 59]
    catalog_sheets = [
        "1. Общая база мониторов",
        "2. Проверенные замерами",
        "3. Мониторы Full HD (1080p)",
        "4. Мониторы 2K QHD (1440p)",
        "5. Мониторы 4K UHD (2160p)",
        "6. Мониторы 5K, 6K и 8K",
        "7. Ультраширокие (21-9 и 32-9)",
    ]

    for sname in catalog_sheets:
        ws = wb[sname]
        has_total = (sname != "1. Общая база мониторов")
        last_data = ws.max_row - 1 if has_total else ws.max_row

        # Add headers for Cols 63 (BK), 64 (BL), 65 (BM)
        new_headers = {
            63: "Макс. частота (Гц, число для сортировки)",
            64: "Бренд (Канонический)",
            65: "Суббренд / Линейка",
        }
        for col_idx, title in new_headers.items():
            ws.cell(4, col_idx).value = title
            copy_cell_style(ws.cell(4, 12 if col_idx == 63 else 1), ws.cell(4, col_idx))
            ws.column_dimensions[get_column_letter(col_idx)].width = 20 if col_idx != 63 else 16

        # Block header in row 3 for BK..BM
        ws.cell(3, 63).value = "БЛОК 7: НОРМАЛИЗОВАННЫЕ ПОЛЯ ДЛЯ СОРТИРОВКИ И СВОДНЫХ"
        copy_cell_style(ws.cell(3, 1), ws.cell(3, 63))
        try:
            ws.merge_cells(start_row=3, start_column=63, end_row=3, end_column=65)
        except Exception:
            pass

        # Clean numeric types & populate Cols 63..65
        for r in range(5, last_data + 1):
            for nc in numeric_cols_62:
                v = ws.cell(r, nc).value
                cleaned = parse_clean_number(v)
                if cleaned is not v:
                    ws.cell(r, nc).value = cleaned

            b_val = ws.cell(r, 1).value
            m_val = ws.cell(r, 2).value
            it = lookup_item(b_val, m_val)
            if it and it.get("brand") and ws.cell(r, 1).value != it.get("brand"):
                ws.cell(r, 1).value = it.get("brand")
                b_val = it.get("brand")
            max_hz = it.get("max_hz") if it and isinstance(it.get("max_hz"), (int, float)) else extract_max_hz_fallback(ws.cell(r, 12).value)
            canon, sub = normalize_brand(b_val)

            ws.cell(r, 63).value = max_hz
            ws.cell(r, 64).value = canon
            ws.cell(r, 65).value = sub
            copy_cell_style(ws.cell(r, 9), ws.cell(r, 63))
            ws.cell(r, 63).number_format = "0"
            copy_cell_style(ws.cell(r, 1), ws.cell(r, 64))
            copy_cell_style(ws.cell(r, 1), ws.cell(r, 65))

        # Update summary row on Sheets 2..7 to also average clean numeric BK (Col 63)
        if has_total:
            tr = ws.max_row
            ws.cell(tr, 12).value = f"=ROUND(AVERAGE(BK5:BK{last_data}), 0)"
            ws.cell(tr, 63).value = f"=ROUND(AVERAGE(BK5:BK{last_data}), 0)"
            copy_cell_style(ws.cell(tr, 12), ws.cell(tr, 63))
            ws.cell(tr, 63).number_format = "0"
            ws["A1"] = str(ws["A1"].value).replace("62 СТОЛБЦА", "69 СТОЛБЦОВ")

        ws.freeze_panes = "C5"

    # Update Sheet 0 & Sheet 1 A1 column counts (65 cols)
    # APPEND_NEW_MODELS_TO_WS1: sync newly added catalog models into Sheet 1 ("1. Общая база мониторов")
    ws1_sync = wb["1. Общая база мониторов"]
    existing_count = max(0, ws1_sync.max_row - 4)
    template_r = ws1_sync.max_row
    for item in master["catalog"][existing_count:]:
        m_name = str(item.get("model") or "").strip()
        new_r = ws1_sync.max_row + 1
        col_vals = {
            1: item.get("brand", ""),
            2: m_name,
            3: item.get("reg", "Глобал"),
            4: item.get("oem", "—"),
            5: item.get("year", 2026),
            7: item.get("tier", ""),
            8: item.get("use", ""),
            9: item.get("diag", 27),
            10: item.get("res", ""),
            11: item.get("cat", ""),
            12: item.get("hz", ""),
            13: item.get("gtg80", ""),
            18: item.get("ptype", ""),
            19: item.get("pmodel", ""),
            20: item.get("subp", ""),
            21: item.get("coat", ""),
            22: item.get("zones", ""),
            24: item.get("cr", ""),
            26: item.get("sdr_max", ""),
            27: item.get("hdr", ""),
            30: item.get("srgb", ""),
            31: item.get("argb", ""),
            32: item.get("dci", ""),
            36: item.get("ports", ""),
            52: item.get("rub", 0),
            53: item.get("duty", 0),
            54: item.get("hand", 0),
            59: item.get("rev_url", ""),
            62: item.get("notes", ""),
            63: item.get("max_hz", 0),
            64: normalize_brand(item.get("brand", ""))[0],
            65: normalize_brand(item.get("brand", ""))[1],
        }
        for c_i in range(1, 66):
            copy_cell_style(ws1_sync.cell(template_r, c_i), ws1_sync.cell(new_r, c_i))
            if c_i in col_vals:
                ws1_sync.cell(new_r, c_i).value = col_vals[c_i]

    # Update all Sheet 13 count/sum formulas to cover new LAST_S1
    ws13_sync = wb["13. Сводная по брендам"]
    new_last_s1 = ws1_sync.max_row
    for r_i in range(5, ws13_sync.max_row + 1):
        for c_i in range(1, ws13_sync.max_column + 1):
            v = ws13_sync.cell(r_i, c_i).value
            if isinstance(v, str) and v.startswith("="):
                ws13_sync.cell(r_i, c_i).value = re.sub(r"(\$[A-Z]+\$5:\$[A-Z]+\$)\d+", rf"\g<1>{new_last_s1}", v)

    ws0 = wb["0. ИНФА и Гайд по таблице"]
    ws0["A1"] = '="ИНФО И ПУТЕВОДИТЕЛЬ ПО ИНЖЕНЕРНОЙ БАЗЕ МОНИТОРОВ monitor_full_database (" & COUNTA(\'13. Сводная по брендам\'!A5:A500) & " БРЕНДОВ • " & COUNTA(\'1. Общая база мониторов\'!B5:B5000) & " МОДЕЛЕЙ • 69 СТОЛБЦОВ • 18 ВКЛАДОК)"'
    ws0["A2"] = "Источники и благодарности: Таблица «МАНИТОРЫ» (автор Гоша) https://docs.google.com/spreadsheets/d/1wTcNBG28l6VL7BXuO_vIlj0ncRNvrCEExy-iGrNFARU/edit?gid=830910660#gid=830910660 | YouTube-канал «Джун» https://www.youtube.com/@djunn/videos | TFTCentral https://tftcentral.co.uk/category/reviews | RTINGS https://www.rtings.com/monitor | DisplaySpecifications https://www.displayspecifications.com/ | Blur Busters TestUFO https://testufo.com/ghosting | VESA DisplayPort https://vesa.org/displayport-developer/certified-components/"

    ws1 = wb["1. Общая база мониторов"]
    ws1["A1"] = '="ПОЛНАЯ ИНЖЕНЕРНАЯ БАЗА МОНИТОРОВ monitor_full_database (" & COUNTA(\'13. Сводная по брендам\'!A5:A500) & " БРЕНДОВ — " & COUNTA(B5:B5000) & " МОДЕЛЕЙ — 69 СТОЛБЦОВ)"'

    # Update Sheet 13 to average pure numeric BK (Col 63) for Avg Hz (Col 21 / U)
    ws13 = wb["13. Сводная по брендам"]
    S1 = "'1. Общая база мониторов'"
    LAST_S1 = ws1.max_row
    s13_last = ws13.max_row - 1
    for r in range(5, s13_last + 1):
        ws13.cell(r, 21).value = f"=IFERROR(ROUND(AVERAGEIF({S1}!$A$5:$A${LAST_S1}, B{r}, {S1}!$BK$5:$BK${LAST_S1}), 0), 0)"
    ws13.cell(ws13.max_row, 21).value = f"=ROUND(AVERAGE({S1}!$BK$5:$BK${LAST_S1}), 0)"
    ws13["A1"] = f'="СВОДНАЯ АНАЛИТИКА БАЗЫ МОНИТОРОВ ПО " & COUNTA(B5:B{s13_last}) & " БРЕНДАМ (" & SUM(C5:C{s13_last}) & " МОДЕЛЕЙ — 69 СТОЛБЦОВ)"'

    wb.save(out_xlsx)
    wb.close()
    print(f"[XLSX] Upgraded 18 sheets (65 cols, clean numeric types) -> {out_xlsx}")


def generate_offline_tailwind_css(html_text: str) -> str:
    """Compile all Tailwind 3.4 utility classes actually used in HTML/JS into a single zero-CDN CSS block."""
    # Full Tailwind 3.4 color palette
    PALETTE = {
        "white": "#ffffff", "black": "#000000", "transparent": "transparent", "current": "currentColor",
        "slate-50": "#f8fafc", "slate-100": "#f1f5f9", "slate-200": "#e2e8f0", "slate-300": "#cbd5e1", "slate-400": "#94a3b8", "slate-500": "#64748b", "slate-600": "#475569", "slate-700": "#334155", "slate-800": "#1e293b", "slate-900": "#0f172a", "slate-950": "#020617",
        "gray-50": "#f9fafb", "gray-100": "#f3f4f6", "gray-200": "#e5e7eb", "gray-300": "#d1d5db", "gray-400": "#9ca3af", "gray-500": "#6b7280", "gray-600": "#4b5563", "gray-700": "#374151", "gray-800": "#1f2937", "gray-900": "#111827", "gray-950": "#030712",
        "zinc-50": "#fafafa", "zinc-100": "#f4f4f5", "zinc-200": "#e4e4e7", "zinc-300": "#d4d4d8", "zinc-400": "#a1a1aa", "zinc-500": "#71717a", "zinc-600": "#52525b", "zinc-700": "#3f3f46", "zinc-800": "#27272a", "zinc-900": "#18181b", "zinc-950": "#09090b",
        "neutral-50": "#fafafa", "neutral-100": "#f5f5f5", "neutral-200": "#e5e5e5", "neutral-300": "#d4d4d4", "neutral-400": "#a3a3a3", "neutral-500": "#737373", "neutral-600": "#525252", "neutral-700": "#404040", "neutral-800": "#262626", "neutral-900": "#171717", "neutral-950": "#0a0a0a",
        "red-50": "#fef2f2", "red-100": "#fee2e2", "red-200": "#fecaca", "red-300": "#fca5a5", "red-400": "#f87171", "red-500": "#ef4444", "red-600": "#dc2626", "red-700": "#b91c1c", "red-800": "#991b1b", "red-900": "#7f1d1d", "red-950": "#450a0a",
        "orange-50": "#fff7ed", "orange-100": "#ffedd5", "orange-200": "#fed7aa", "orange-300": "#fdba74", "orange-400": "#fb923c", "orange-500": "#f97316", "orange-600": "#ea580c", "orange-700": "#c2410c", "orange-800": "#9a3412", "orange-900": "#7c2d12", "orange-950": "#431407",
        "amber-50": "#fffbeb", "amber-100": "#fef3c7", "amber-200": "#fde68a", "amber-300": "#fcd34d", "amber-400": "#fbbf24", "amber-500": "#f59e0b", "amber-600": "#d97706", "amber-700": "#b45309", "amber-800": "#92400e", "amber-900": "#78350f", "amber-950": "#451a03",
        "yellow-50": "#fefce8", "yellow-100": "#fef9c3", "yellow-200": "#fef08a", "yellow-300": "#fde047", "yellow-400": "#facc15", "yellow-500": "#eab308", "yellow-600": "#ca8a04", "yellow-700": "#a16207", "yellow-800": "#854d0e", "yellow-900": "#713f12", "yellow-950": "#422006",
        "lime-50": "#f7fee7", "lime-100": "#ecfccb", "lime-200": "#d9f99d", "lime-300": "#bef264", "lime-400": "#a3e635", "lime-500": "#84cc16", "lime-600": "#65a30d", "lime-700": "#4d7c0f", "lime-800": "#3f6212", "lime-900": "#365314", "lime-950": "#1a2e05",
        "green-50": "#f0fdf4", "green-100": "#dcfce7", "green-200": "#bbf7d0", "green-300": "#86efac", "green-400": "#4ade80", "green-500": "#22c55e", "green-600": "#16a34a", "green-700": "#15803d", "green-800": "#166534", "green-900": "#14532d", "green-950": "#052e16",
        "emerald-50": "#ecfdf5", "emerald-100": "#d1fae5", "emerald-200": "#a7f3d0", "emerald-300": "#6ee7b7", "emerald-400": "#34d399", "emerald-500": "#10b981", "emerald-600": "#059669", "emerald-700": "#047857", "emerald-800": "#065f46", "emerald-900": "#064e3b", "emerald-950": "#022c22",
        "teal-50": "#f0fdfa", "teal-100": "#ccfbf1", "teal-200": "#99f6e4", "teal-300": "#5eead4", "teal-400": "#2dd4bf", "teal-500": "#14b8a6", "teal-600": "#0d9488", "teal-700": "#0f766e", "teal-800": "#115e59", "teal-900": "#134e4a", "teal-950": "#042f2e",
        "cyan-50": "#ecfeff", "cyan-100": "#cffafe", "cyan-200": "#a5f3fc", "cyan-300": "#67e8f9", "cyan-400": "#22d3ee", "cyan-500": "#06b6d4", "cyan-600": "#0891b2", "cyan-700": "#0e7490", "cyan-800": "#155e75", "cyan-900": "#164e63", "cyan-950": "#083344",
        "sky-50": "#f0f9ff", "sky-100": "#e0f2fe", "sky-200": "#bae6fd", "sky-300": "#7dd3fc", "sky-400": "#38bdf8", "sky-500": "#0ea5e9", "sky-600": "#0284c7", "sky-700": "#0369a1", "sky-800": "#075985", "sky-900": "#0c4a6e", "sky-950": "#082f49",
        "blue-50": "#eff6ff", "blue-100": "#dbeafe", "blue-200": "#bfdbfe", "blue-300": "#93c5fd", "blue-400": "#60a5fa", "blue-500": "#3b82f6", "blue-600": "#2563eb", "blue-700": "#1d4ed8", "blue-800": "#1e40af", "blue-900": "#1e3a8a", "blue-950": "#172554",
        "indigo-50": "#eef2ff", "indigo-100": "#e0e7ff", "indigo-200": "#c7d2fe", "indigo-300": "#a5b4fc", "indigo-400": "#818cf8", "indigo-500": "#6366f1", "indigo-600": "#4f46e5", "indigo-700": "#4338ca", "indigo-800": "#3730a3", "indigo-900": "#312e81", "indigo-950": "#1e1b4b",
        "violet-50": "#f5f3ff", "violet-100": "#ede9fe", "violet-200": "#ddd6fe", "violet-300": "#c4b5fd", "violet-400": "#a78bfa", "violet-500": "#8b5cf6", "violet-600": "#7c3aed", "violet-700": "#6d28d9", "violet-800": "#5b21b6", "violet-900": "#4c1d95", "violet-950": "#2e1065",
        "purple-50": "#faf5ff", "purple-100": "#f3e8ff", "purple-200": "#e9d5ff", "purple-300": "#d8b4fe", "purple-400": "#c084fc", "purple-500": "#a855f7", "purple-600": "#9333ea", "purple-700": "#7e22ce", "purple-800": "#6b21a8", "purple-900": "#581c87", "purple-950": "#3b0764",
        "fuchsia-50": "#fdf4ff", "fuchsia-100": "#fae8ff", "fuchsia-200": "#f5d0fe", "fuchsia-300": "#f0abfc", "fuchsia-400": "#e879f9", "fuchsia-500": "#d946ef", "fuchsia-600": "#c026d3", "fuchsia-700": "#a21caf", "fuchsia-800": "#86198f", "fuchsia-900": "#701a75", "fuchsia-950": "#4a044e",
        "pink-50": "#fdf2f8", "pink-100": "#fce7f3", "pink-200": "#fbcfe8", "pink-300": "#f9a8d4", "pink-400": "#f472b6", "pink-500": "#ec4899", "pink-600": "#db2777", "pink-700": "#be185d", "pink-800": "#9d174d", "pink-900": "#831843", "pink-950": "#500724",
        "rose-50": "#fff1f2", "rose-100": "#ffe4e6", "rose-200": "#fecdd3", "rose-300": "#fda4af", "rose-400": "#fb7185", "rose-500": "#f43f5e", "rose-600": "#e11d48", "rose-700": "#be123c", "rose-800": "#9f1239", "rose-900": "#881337", "rose-950": "#4c0519",
    }

    def hex_to_rgba(hx: str, alpha_str: str) -> str:
        if hx in ("transparent", "currentColor"):
            return hx
        h = hx.lstrip("#")
        if len(h) == 3:
            h = "".join(c * 2 for c in h)
        r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
        a = int(alpha_str) / 100.0
        return f"rgba({r},{g},{b},{a:g})"

    def resolve_color(tok: str) -> str | None:
        if tok.startswith("[") and tok.endswith("]"):
            return tok[1:-1]
        if "/" in tok:
            base, alpha = tok.rsplit("/", 1)
            if base in PALETTE and alpha.isdigit():
                return hex_to_rgba(PALETTE[base], alpha)
        return PALETTE.get(tok)

    def resolve_spacing(val: str) -> str | None:
        if val == "px": return "1px"
        if val == "auto": return "auto"
        if val == "full": return "100%"
        if val == "screen": return "100vw"
        if val == "fit": return "fit-content"
        if val == "max": return "max-content"
        if val == "min": return "min-content"
        if val.startswith("[") and val.endswith("]"):
            return val[1:-1].replace("_", " ")
        if "/" in val:
            a, b = val.split("/", 1)
            if a.isdigit() and b.isdigit() and int(b) > 0:
                return f"{int(a)/int(b)*100:.6g}%"
        try:
            f = float(val)
            return "0px" if f == 0 else f"{f * 0.25:g}rem"
        except ValueError:
            return None

    STATIC = {
        "block": "display:block", "inline-block": "display:inline-block", "inline": "display:inline",
        "flex": "display:flex", "inline-flex": "display:inline-flex", "grid": "display:grid",
        "inline-grid": "display:inline-grid", "table": "display:table", "hidden": "display:none",
        "static": "position:static", "fixed": "position:fixed", "absolute": "position:absolute",
        "relative": "position:relative", "sticky": "position:sticky",
        "inset-0": "inset:0px", "inset-x-0": "left:0px;right:0px", "inset-y-0": "top:0px;bottom:0px",
        "flex-row": "flex-direction:row", "flex-col": "flex-direction:column",
        "flex-wrap": "flex-wrap:wrap", "flex-nowrap": "flex-wrap:nowrap",
        "flex-1": "flex:1 1 0%", "flex-auto": "flex:1 1 auto", "flex-none": "flex:none",
        "flex-shrink-0": "flex-shrink:0", "shrink-0": "flex-shrink:0", "grow": "flex-grow:1",
        "items-start": "align-items:flex-start", "items-end": "align-items:flex-end",
        "items-center": "align-items:center", "items-baseline": "align-items:baseline", "items-stretch": "align-items:stretch",
        "justify-start": "justify-content:flex-start", "justify-end": "justify-content:flex-end",
        "justify-center": "justify-content:center", "justify-between": "justify-content:space-between", "justify-around": "justify-content:space-around",
        "self-start": "align-self:flex-start", "self-center": "align-self:center", "self-end": "align-self:flex-end",
        "align-middle": "vertical-align:middle", "align-top": "vertical-align:top", "align-bottom": "vertical-align:bottom",
        "text-left": "text-align:left", "text-center": "text-align:center", "text-right": "text-align:right",
        "font-normal": "font-weight:400", "font-medium": "font-weight:500", "font-semibold": "font-weight:600",
        "font-bold": "font-weight:700", "font-extrabold": "font-weight:800", "font-black": "font-weight:900",
        "font-mono": "font-family:ui-monospace,SFMono-Regular,Menlo,Monaco,Consolas,monospace",
        "italic": "font-style:italic", "not-italic": "font-style:normal",
        "uppercase": "text-transform:uppercase", "lowercase": "text-transform:lowercase", "capitalize": "text-transform:capitalize",
        "underline": "text-decoration-line:underline", "line-through": "text-decoration-line:line-through", "no-underline": "text-decoration-line:none",
        "whitespace-nowrap": "white-space:nowrap", "whitespace-pre-wrap": "white-space:pre-wrap", "whitespace-normal": "white-space:normal",
        "break-words": "overflow-wrap:break-word", "break-all": "word-break:break-all",
        "truncate": "overflow:hidden;text-overflow:ellipsis;white-space:nowrap",
        "tabular-nums": "font-variant-numeric:tabular-nums",
        "leading-none": "line-height:1", "leading-tight": "line-height:1.25", "leading-snug": "line-height:1.375",
        "leading-normal": "line-height:1.5", "leading-relaxed": "line-height:1.625",
        "tracking-tight": "letter-spacing:-0.025em", "tracking-wide": "letter-spacing:0.025em", "tracking-wider": "letter-spacing:0.05em",
        "text-xs": "font-size:0.75rem;line-height:1rem", "text-sm": "font-size:0.875rem;line-height:1.25rem",
        "text-base": "font-size:1rem;line-height:1.5rem", "text-lg": "font-size:1.125rem;line-height:1.75rem",
        "text-xl": "font-size:1.25rem;line-height:1.75rem", "text-2xl": "font-size:1.5rem;line-height:2rem",
        "text-3xl": "font-size:1.875rem;line-height:2.25rem",
        "rounded-none": "border-radius:0px", "rounded-sm": "border-radius:0.125rem", "rounded": "border-radius:0.25rem",
        "rounded-md": "border-radius:0.375rem", "rounded-lg": "border-radius:0.5rem", "rounded-xl": "border-radius:0.75rem",
        "rounded-2xl": "border-radius:1rem", "rounded-3xl": "border-radius:1.5rem", "rounded-full": "border-radius:9999px",
        "rounded-t": "border-top-left-radius:0.25rem;border-top-right-radius:0.25rem",
        "rounded-t-lg": "border-top-left-radius:0.5rem;border-top-right-radius:0.5rem",
        "rounded-t-xl": "border-top-left-radius:0.75rem;border-top-right-radius:0.75rem",
        "rounded-b-lg": "border-bottom-left-radius:0.5rem;border-bottom-right-radius:0.5rem",
        "rounded-b-xl": "border-bottom-left-radius:0.75rem;border-bottom-right-radius:0.75rem",
        "border": "border-width:1px;border-style:solid", "border-0": "border-width:0px",
        "border-2": "border-width:2px;border-style:solid", "border-4": "border-width:4px;border-style:solid",
        "border-t": "border-top-width:1px;border-top-style:solid", "border-b": "border-bottom-width:1px;border-bottom-style:solid",
        "border-l": "border-left-width:1px;border-left-style:solid", "border-r": "border-right-width:1px;border-right-style:solid",
        "border-b-2": "border-bottom-width:2px;border-bottom-style:solid", "border-l-4": "border-left-width:4px;border-left-style:solid",
        "border-dashed": "border-style:dashed", "border-dotted": "border-style:dotted", "border-collapse": "border-collapse:collapse",
        "shadow-sm": "box-shadow:0 1px 2px 0 rgba(0,0,0,0.05)",
        "shadow": "box-shadow:0 1px 3px 0 rgba(0,0,0,0.1),0 1px 2px -1px rgba(0,0,0,0.1)",
        "shadow-md": "box-shadow:0 4px 6px -1px rgba(0,0,0,0.1),0 2px 4px -2px rgba(0,0,0,0.1)",
        "shadow-lg": "box-shadow:0 10px 15px -3px rgba(0,0,0,0.1),0 4px 6px -4px rgba(0,0,0,0.1)",
        "shadow-xl": "box-shadow:0 20px 25px -5px rgba(0,0,0,0.1),0 8px 10px -6px rgba(0,0,0,0.1)",
        "shadow-2xl": "box-shadow:0 25px 50px -12px rgba(0,0,0,0.25)", "shadow-none": "box-shadow:none",
        "overflow-hidden": "overflow:hidden", "overflow-auto": "overflow:auto", "overflow-x-auto": "overflow-x:auto",
        "overflow-y-auto": "overflow-y:auto", "overflow-y-scroll": "overflow-y:scroll", "overflow-visible": "overflow:visible",
        "cursor-pointer": "cursor:pointer", "cursor-default": "cursor:default", "cursor-not-allowed": "cursor:not-allowed",
        "select-none": "user-select:none", "select-all": "user-select:all", "pointer-events-none": "pointer-events:none",
        "transition": "transition-property:color,background-color,border-color,opacity,box-shadow,transform;transition-duration:150ms",
        "transition-all": "transition-property:all;transition-duration:150ms",
        "transition-colors": "transition-property:color,background-color,border-color;transition-duration:150ms",
        "backdrop-blur-sm": "backdrop-filter:blur(4px)", "backdrop-blur": "backdrop-filter:blur(8px)",
        "backdrop-blur-md": "backdrop-filter:blur(12px)", "backdrop-blur-lg": "backdrop-filter:blur(16px)",
        "bg-gradient-to-r": "background-image:linear-gradient(to right,var(--tw-gradient-from,transparent),var(--tw-gradient-to,transparent))",
        "bg-gradient-to-br": "background-image:linear-gradient(to bottom right,var(--tw-gradient-from,transparent),var(--tw-gradient-to,transparent))",
        "bg-gradient-to-b": "background-image:linear-gradient(to bottom,var(--tw-gradient-from,transparent),var(--tw-gradient-to,transparent))",
        "list-disc": "list-style-type:disc", "list-decimal": "list-style-type:decimal", "list-inside": "list-style-position:inside",
        "outline-none": "outline:2px solid transparent;outline-offset:2px",
        "ring-1": "box-shadow:0 0 0 1px var(--tw-ring-color,rgba(59,130,246,0.5))",
        "ring-2": "box-shadow:0 0 0 2px var(--tw-ring-color,rgba(59,130,246,0.5))",
        "object-contain": "object-fit:contain", "object-cover": "object-fit:cover",
        "sr-only": "position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border-width:0",
    }

    MAX_W = {
        "xs": "20rem", "sm": "24rem", "md": "28rem", "lg": "32rem", "xl": "36rem",
        "2xl": "42rem", "3xl": "48rem", "4xl": "56rem", "5xl": "64rem", "6xl": "72rem",
        "7xl": "80rem", "full": "100%", "none": "none", "screen-xl": "1280px", "screen-2xl": "1536px",
    }

    def compile_utility(util: str) -> tuple[str, str] | None:
        """Returns (extra_selector_suffix, css_declarations) or None."""
        if util in STATIC:
            return ("", STATIC[util])
        if util.startswith("space-y-"):
            v = resolve_spacing(util[8:])
            if v: return (" > :not([hidden]) ~ :not([hidden])", f"margin-top:{v}")
        if util.startswith("space-x-"):
            v = resolve_spacing(util[8:])
            if v: return (" > :not([hidden]) ~ :not([hidden])", f"margin-left:{v}")
        if util.startswith("divide-y"):
            return (" > :not([hidden]) ~ :not([hidden])", "border-top-width:1px;border-top-style:solid")
        if util.startswith("divide-"):
            c = resolve_color(util[7:])
            if c: return (" > :not([hidden]) ~ :not([hidden])", f"border-color:{c}")
        if util.startswith("bg-"):
            c = resolve_color(util[3:])
            if c: return ("", f"background-color:{c}")
        if util.startswith("text-"):
            rest = util[5:]
            if rest.startswith("[") and rest.endswith("]"):
                val = rest[1:-1]
                if val.startswith("#") or val.startswith("rgb"):
                    return ("", f"color:{val}")
                return ("", f"font-size:{val}")
            c = resolve_color(rest)
            if c: return ("", f"color:{c}")
        if util.startswith("border-"):
            c = resolve_color(util[7:])
            if c: return ("", f"border-color:{c}")
        if util.startswith("accent-"):
            c = resolve_color(util[7:])
            if c: return ("", f"accent-color:{c}")
        if util.startswith("ring-"):
            c = resolve_color(util[5:])
            if c: return ("", f"--tw-ring-color:{c}")
        if util.startswith("from-"):
            c = resolve_color(util[5:])
            if c: return ("", f"--tw-gradient-from:{c}")
        if util.startswith("to-"):
            c = resolve_color(util[3:])
            if c: return ("", f"--tw-gradient-to:{c}")
        if util.startswith("fill-"):
            c = resolve_color(util[5:])
            if c: return ("", f"fill:{c}")
        if util.startswith("stroke-"):
            c = resolve_color(util[7:])
            if c: return ("", f"stroke:{c}")

        # Spacing & sizing
        for pref, props in [
            ("px-", ["padding-left", "padding-right"]), ("py-", ["padding-top", "padding-bottom"]),
            ("pt-", ["padding-top"]), ("pr-", ["padding-right"]), ("pb-", ["padding-bottom"]), ("pl-", ["padding-left"]), ("p-", ["padding"]),
            ("mx-", ["margin-left", "margin-right"]), ("my-", ["margin-top", "margin-bottom"]),
            ("mt-", ["margin-top"]), ("mr-", ["margin-right"]), ("mb-", ["margin-bottom"]), ("ml-", ["margin-left"]), ("m-", ["margin"]),
            ("-mt-", ["margin-top"]), ("-mb-", ["margin-bottom"]), ("-ml-", ["margin-left"]), ("-mr-", ["margin-right"]),
            ("gap-x-", ["column-gap"]), ("gap-y-", ["row-gap"]), ("gap-", ["gap"]),
            ("top-", ["top"]), ("bottom-", ["bottom"]), ("left-", ["left"]), ("right-", ["right"]),
            ("min-w-", ["min-width"]), ("min-h-", ["min-height"]), ("max-h-", ["max-height"]),
            ("w-", ["width"]), ("h-", ["height"]),
        ]:
            if util.startswith(pref):
                raw_v = util[len(pref):]
                v = resolve_spacing(raw_v)
                if v:
                    if pref.startswith("-") and v != "0px":
                        v = "-" + v
                    if pref == "h-" and raw_v == "screen": v = "100vh"
                    if pref == "min-h-" and raw_v == "screen": v = "100vh"
                    if pref == "max-h-" and raw_v == "screen": v = "100vh"
                    return ("", ";".join(f"{p}:{v}" for p in props))

        if util.startswith("max-w-"):
            rest = util[6:]
            if rest in MAX_W: return ("", f"max-width:{MAX_W[rest]}")
            v = resolve_spacing(rest)
            if v: return ("", f"max-width:{v}")
        if util.startswith("grid-cols-"):
            n = util[10:]
            if n.isdigit(): return ("", f"grid-template-columns:repeat({n},minmax(0,1fr))")
        if util.startswith("col-span-"):
            n = util[9:]
            if n == "full": return ("", "grid-column:1 / -1")
            if n.isdigit(): return ("", f"grid-column:span {n} / span {n}")
        if util.startswith("z-"):
            z = util[2:]
            if z.isdigit() or (z.startswith("[") and z.endswith("]")):
                return ("", f"z-index:{z.strip('[]')}")
        if util.startswith("opacity-"):
            o = util[8:]
            if o.isdigit(): return ("", f"opacity:{int(o)/100:g}")
        if util.startswith("line-clamp-"):
            n = util[11:]
            if n.isdigit(): return ("", f"overflow:hidden;display:-webkit-box;-webkit-box-orient:vertical;-webkit-line-clamp:{n}")
        return None

    # Scan class tokens in HTML/JS (excluding compressed _P JSON)
    scan_txt = re.sub(r'<style[^>]*>.*?</style>', '', html_text, flags=re.S)
    p_idx = scan_txt.find("const _P = ")
    if p_idx != -1:
        p_end = scan_txt.find(";\n  const _K", p_idx)
        if p_end != -1:
            scan_txt = scan_txt[:p_idx] + scan_txt[p_end:]

    tokens = set()
    for m in re.finditer(r'class=["\']([^"\'${}]+)["\']', scan_txt):
        for tok in m.group(1).split():
            if tok and not tok.startswith(("${", "{")):
                tokens.add(tok)

    def esc_cls(c: str) -> str:
        return re.sub(r'([^a-zA-Z0-9_-])', r'\\\1', c)

    base_rules = [
        "*,::before,::after{box-sizing:border-box;border-width:0;border-style:solid;border-color:#e2e8f0}",
        "html{line-height:1.5;-webkit-text-size-adjust:100%;font-family:'Segoe UI Variable','Segoe UI',system-ui,-apple-system,sans-serif}",
        "body{margin:0;line-height:inherit}",
        "button,input,select,textarea{font-family:inherit;font-size:100%;color:inherit;margin:0}",
        "button{background-color:transparent;background-image:none;cursor:pointer}",
        "table{text-indent:0;border-color:inherit;border-collapse:collapse}",
        "a{color:inherit;text-decoration:inherit}",
    ]
    dark_rules = []
    media_rules = {"sm": [], "md": [], "lg": [], "xl": []}
    BP = {"sm": "640px", "md": "768px", "lg": "1024px", "xl": "1280px"}

    for tok in sorted(tokens):
        parts = tok.split(":")
        util = parts[-1]
        variants = parts[:-1]
        compiled = compile_utility(util)
        if not compiled:
            continue
        extra_suf, decls = compiled
        sel = "." + esc_cls(tok) + extra_suf
        is_dark = "dark" in variants
        is_hover = "hover" in variants
        is_focus = "focus" in variants
        bp = next((v for v in variants if v in BP), None)
        if is_hover: sel += ":hover"
        if is_focus: sel += ":focus"
        if is_dark: sel = "html.dark " + sel
        rule = f"{sel}{{{decls}}}"
        if bp:
            media_rules[bp].append(rule)
        elif is_dark:
            dark_rules.append(rule)
        else:
            base_rules.append(rule)

    out = ["/* Local Compiled Tailwind 3.4 Utility CSS (Zero-CDN, Instant Render) */"]
    out.extend(base_rules)
    out.extend(dark_rules)
    for bp_k in ("sm", "md", "lg", "xl"):
        if media_rules[bp_k]:
            out.append(f"@media(min-width:{BP[bp_k]}){{" + "".join(media_rules[bp_k]) + "}")
    return "\n".join(out)



def load_price_history_map(catalog: list, history_dir: str = "data/price_history") -> dict:
    """Load real recorded price history snapshots from data/price_history/*.jsonl matched to catalog IDs."""
    import glob as _glob
    if not os.path.isdir(history_dir):
        return {}
    by_norm = {}
    for m in catalog:
        nm = str(m.get("model") or "").strip().lower()
        if nm:
            by_norm[nm] = m["id"]
    out = {}
    for fp in sorted(_glob.glob(os.path.join(history_dir, "*.jsonl"))):
        try:
            with open(fp, "r", encoding="utf-8") as fh:
                for ln in fh:
                    ln = ln.strip()
                    if not ln: continue
                    rec = json.loads(ln)
                    mm = str(rec.get("model_match") or "").strip().lower()
                    mid = rec.get("cat_id") or by_norm.get(mm)
                    if not mid and mm:
                        for k_nm, k_id in by_norm.items():
                            if mm in k_nm or k_nm in mm:
                                mid = k_id
                                break
                    if not mid: continue
                    pt = {
                        "d": str(rec.get("date") or ""),
                        "r": int(rec.get("retail_rf_rub") or 0),
                        "m": int(rec.get("mp_rf_rub") or 0),
                        "s": str(rec.get("store") or "")[:40],
                    }
                    out.setdefault(str(mid), []).append(pt)
        except Exception:
            continue
    return out



def load_affiliates_config(path: str = "config/affiliates.json") -> dict:
    if not os.path.exists(path):
        return {"enabled": False}
    try:
        with open(path, "r", encoding="utf-8") as fp:
            return json.load(fp)
    except Exception:
        return {"enabled": False}


def apply_affiliate_url(url: str, cfg: dict) -> str:
    if not url or not cfg or not cfg.get("enabled"):
        return url
    import urllib.parse as _up
    u_low = url.lower()
    ym = cfg.get("yandex_market") or {}
    if "market.yandex.ru" in u_low and ym.get("clid"):
        parts = _up.urlsplit(url)
        qs = dict(_up.parse_qsl(parts.query, keep_blank_values=True))
        qs["clid"] = str(ym["clid"])
        if ym.get("vid"):
            qs["vid"] = str(ym["vid"])
        if ym.get("erid"):
            qs["erid"] = str(ym["erid"])
        return _up.urlunsplit((parts.scheme, parts.netloc, parts.path, _up.urlencode(qs), parts.fragment))
    adm = cfg.get("admitad_deeplinks") or {}
    for dom, prefix in adm.items():
        if prefix and dom.lower() in u_low:
            sep = "" if prefix.endswith("=") else ("&ulp=" if "?" in prefix else "?ulp=")
            return f"{prefix}{sep}{_up.quote(url, safe='')}"
    return url


def apply_affiliates_to_copy(master: dict) -> dict:
    cfg = load_affiliates_config()
    if not cfg.get("enabled"):
        return master
    import copy as _copy
    out = _copy.deepcopy(master)
    for arr_name in ("catalog", "market_rf", "flagships"):
        for item in out.get(arr_name, []):
            for st in (item.get("stores") or []):
                if isinstance(st, dict) and st.get("url"):
                    st["url"] = apply_affiliate_url(st["url"], cfg)
    return out




def minify_css_safe(css: str) -> str:
    """Safe zero-risk CSS minifier: strips /* comments */ and redundant whitespace."""
    css = re.sub(r"/\*(?!\s*Local Compiled Tailwind)[\s\S]*?\*/", "", css)
    css = re.sub(r"\s+", " ", css)
    css = re.sub(r"\s*([{}:;,])\s*", r"\1", css)
    css = css.replace(";}", "}")
    return css.strip()


def minify_js_safe(js_code: str) -> str:
    """Safe line-level JS minifier (strips full-line comments & leading spaces without touching string literals/regex)."""
    out_lines = []
    for ln in js_code.splitlines():
        s = ln.strip()
        if not s or s.startswith("//"):
            continue
        out_lines.append(s)
    return "\n".join(out_lines) + "\n"


def compress_db_for_html(master: dict) -> str:
    """Sparse column-defaults + deep string dictionary + compact store URL encoding (100% lossless sync unpack)."""
    db_obj = {
        "catalog": master["catalog"],
        "market_rf": master["market_rf"],
        "excluded_market": master["excluded_market"],
        "flagships": master["flagships"],
        "ref_sheets": master["ref_sheets"],
        "excluded_flagships": master["excluded_flagships"],
    }
    catalog = db_obj["catalog"]
    if not catalog:
        return "const DB = " + json.dumps(db_obj, ensure_ascii=False, separators=(",", ":")) + ";"

    all_keys = list(catalog[0].keys())
    for row in catalog:
        for k in row.keys():
            if k not in all_keys:
                all_keys.append(k)

    # 1. Most frequent value per column becomes default (omitted from sparse rows)
    col_defaults = []
    for k in all_keys:
        vals = Counter(json.dumps(row.get(k, "__U__"), ensure_ascii=False, separators=(",", ":")) for row in catalog)
        top_val_json, _ = vals.most_common(1)[0]
        col_defaults.append(json.loads(top_val_json))

    # 2. Compact URL prefix table for stores
    url_prefixes = [
        "https://www.dns-shop.ru/product/",
        "https://www.dns-shop.ru/search/?q=",
        "https://www.citilink.ru/product/",
        "https://www.regard.ru/product/",
        "https://www.regard.ru/catalog?search=",
        "https://www.onlinetrade.ru/catalogue/",
        "https://www.onlinetrade.ru/sitesearch.html?query=",
        "https://www.ozon.ru/product/",
        "https://www.ozon.ru/search/?text=",
        "https://market.yandex.ru/card/",
        "https://market.yandex.ru/search?text=",
        "https://aliexpress.ru/item/",
    ]

    # 3. Count repeated strings (>=3 chars) across non-default values (including store names)
    str_freq = Counter()
    def count_strs(v):
        if isinstance(v, str) and len(v) >= 3:
            str_freq[v] += 1
        elif isinstance(v, list):
            for x in v:
                count_strs(x)
        elif isinstance(v, dict):
            for x in v.values():
                count_strs(x)

    for row in catalog:
        for ci, k in enumerate(all_keys):
            v = row.get(k, "__U__")
            if type(v) is not type(col_defaults[ci]) or v != col_defaults[ci]:
                if k == "stores" and isinstance(v, list):
                    for st in v:
                        if isinstance(st, dict) and isinstance(st.get("name"), str):
                            str_freq[st["name"]] += 1
                else:
                    count_strs(v)

    dict_strings = [s for s, c in str_freq.most_common() if c >= 2 and (len(s) * c > len(s) + 4 * c + 4)]
    str_to_idx = {s: idx for idx, s in enumerate(dict_strings)}

    def enc_val(v):
        if isinstance(v, str) and v in str_to_idx:
            return [str_to_idx[v]]
        if isinstance(v, list):
            return [enc_val(x) for x in v]
        if isinstance(v, dict):
            return {dk: enc_val(dv) for dk, dv in v.items()}
        return v

    def enc_stores(st_list):
        out = []
        for st in st_list:
            if isinstance(st, dict) and set(st.keys()) <= {"name", "url"}:
                nm = st.get("name", "")
                nm_enc = str_to_idx[nm] if nm in str_to_idx else nm
                u = st.get("url", "")
                p_idx = -1
                for pi, pref in enumerate(url_prefixes):
                    if u.startswith(pref):
                        p_idx = pi
                        u = u[len(pref):]
                        break
                out.append([nm_enc, p_idx, u])
            else:
                out.append(st)
        return out

    stores_col = all_keys.index("stores") if "stores" in all_keys else -1
    sparse_rows = []
    for row in catalog:
        sr = []
        for ci, k in enumerate(all_keys):
            v = row.get(k, "__U__")
            if type(v) is not type(col_defaults[ci]) or v != col_defaults[ci]:
                sr.append(ci)
                if ci == stores_col and isinstance(v, list):
                    sr.append(enc_stores(v))
                else:
                    sr.append(enc_val(v))
        sparse_rows.append(sr)

    rest_obj = {k: v for k, v in db_obj.items() if k != "catalog"}
    rest_obj["price_history"] = load_price_history_map(catalog)
    if os.path.exists("data/icc_profiles.json"):
        with open("data/icc_profiles.json", "r", encoding="utf-8") as _f_icc:
            rest_obj["icc_profiles"] = json.load(_f_icc)
    # 4. Lossless phrase-fragment dictionary (_F) for long repeated Russian/spec phrases inside strings
    frag_freq = Counter()
    def scan_frags(v):
        if isinstance(v, str) and len(v) >= 24 and "\x02" not in v:
            for part in re.split(r"(?:\s•\s|\s\|\s|;\s|\.\s|\s—\s)", v):
                p = part.strip()
                if len(p) >= 20:
                    frag_freq[p] += 1
        elif isinstance(v, list):
            for x in v:
                scan_frags(x)
        elif isinstance(v, dict):
            for x in v.values():
                scan_frags(x)

    scan_frags(dict_strings)
    scan_frags(sparse_rows)
    extra_url_frags = [
        "https://www.rtings.com/monitor/reviews/",
        "https://tftcentral.co.uk/reviews/",
        "https://www.youtube.com/watch?v=",
        "https://youtu.be/",
        "https://www.displayspecifications.com/en/model/",
        "https://www.techpowerup.com/review/",
        "https://www.notebookcheck.net/",
    ]
    frag_dict = [
        s for s, c in frag_freq.most_common(1200)
        if c >= 3 and (len(s) * c > len(s) + 6 * c + 8)
    ]
    for uf in extra_url_frags:
        if uf not in frag_dict:
            frag_dict.append(uf)
    frag_dict.sort(key=len, reverse=True)
    if frag_dict:
        frag_to_tok = {s: f"\x02{i}\x03" for i, s in enumerate(frag_dict)}
        frag_re = re.compile("|".join(re.escape(s) for s in frag_dict))
        def compress_frags(v):
            if isinstance(v, str) and len(v) >= 20 and "\x02" not in v:
                return frag_re.sub(lambda m: frag_to_tok[m.group(0)], v)
            if isinstance(v, list):
                return [compress_frags(x) for x in v]
            if isinstance(v, dict):
                return {dk: compress_frags(dv) for dk, dv in v.items()}
            return v
        dict_strings = [compress_frags(s) for s in dict_strings]
        sparse_rows = compress_frags(sparse_rows)

    payload = {
        "k": all_keys,
        "df": col_defaults,
        "d": dict_strings,
        "f": frag_dict,
        "up": url_prefixes,
        "sc": stores_col,
        "r": sparse_rows,
        "o": rest_obj,
    }
    payload_json = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))

    unpack_js = (
        "const DB = (() => {\n"
        f"  const _P = {payload_json};\n"
        "  const _K = _P.k, _DF = _P.df, _F = _P.f || [], _UP = _P.up, _SC = _P.sc, _kl = _K.length;\n"
        "  const _unf = s => (typeof s === 'string' && s.indexOf('\\x02') !== -1) ? s.replace(/\\x02(\\d+)\\x03/g, (_, i) => _F[+i]) : s;\n"
        "  const _D = _P.d.map(_unf);\n"
        "  const _dec = v => {\n"
        "    if (typeof v === 'string') return _unf(v);\n"
        "    if (Array.isArray(v)) {\n"
        "      if (v.length === 1 && typeof v[0] === 'number') return _D[v[0]];\n"
        "      return v.map(_dec);\n"
        "    }\n"
        "    if (v && typeof v === 'object') {\n"
        "      const o = {}; for (const kk in v) o[kk] = _dec(v[kk]); return o;\n"
        "    }\n"
        "    return v;\n"
        "  };\n"
        "  const _decSt = arr => arr.map(s => Array.isArray(s) ? { name: typeof s[0] === 'number' ? _D[s[0]] : s[0], url: (s[1] >= 0 ? _UP[s[1]] : '') + s[2] } : s);\n"
        "  const _cat = _P.r.map(sr => {\n"
        "    const obj = {};\n"
        "    for (let i = 0; i < _kl; i++) {\n"
        "      const dv = _DF[i];\n"
        "      if (dv === '__U__') continue;\n"
        "      obj[_K[i]] = Array.isArray(dv) ? dv.slice() : (dv && typeof dv === 'object' ? Object.assign({}, dv) : dv);\n"
        "    }\n"
        "    for (let j = 0; j < sr.length; j += 2) {\n"
        "      const ci = sr[j], v = sr[j + 1];\n"
        "      if (v === '__U__') { delete obj[_K[ci]]; continue; }\n"
        "      obj[_K[ci]] = (ci === _SC && Array.isArray(v)) ? _decSt(v) : _dec(v);\n"
        "    }\n"
        "    return obj;\n"
        "  });\n"
        "  return Object.assign({ catalog: _cat }, _P.o);\n"
        "})();"
    )
    return unpack_js


def build_html(master: dict, template_html: str, out_html: str) -> None:
    """Build optimized, offline-ready monitor_full_database.html with restored UI controls."""
    with open(template_html, "r", encoding="utf-8") as fp:
        html = fp.read()

    # 1. Replace either raw `const DB = {...};` OR compressed `const DB = (() => {...})();`
    compressed_db_js = compress_db_for_html(master)
    s_comp = html.find("const DB = (() => {")
    if s_comp != -1:
        end_marker = "return Object.assign({ catalog: _cat }, _P.o);\n})();"
        e_comp = html.find(end_marker, s_comp)
        if e_comp == -1:
            raise RuntimeError("Could not locate end of compressed DB block in template HTML")
        html = html[:s_comp] + compressed_db_js + html[e_comp + len(end_marker):]
    else:
        m = re.search(r"const DB\s*=\s*\{[\s\S]*?\};\s*\n", html)
        if not m:
            raise RuntimeError("Could not locate `const DB = ...` in template HTML")
        html = html[:m.start()] + compressed_db_js + "\n" + html[m.end():]

    # 2. Compile 100% local zero-CDN Tailwind utility CSS and remove external Tailwind CDN & Google Fonts
    html = re.sub(r'\s*<script[^>]+cdn\.tailwindcss\.com[^>]*></script>\s*', '\n', html)
    html = re.sub(r'\s*<link[^>]+fonts\.googleapis\.com[^>]*>\s*', '\n', html)
    offline_css = generate_offline_tailwind_css(html)
    fallback_tag = f'  <style id="offline-tailwind-fallback">\n{offline_css}\n  </style>\n'
    if 'id="offline-tailwind-fallback"' in html:
        html = re.sub(r'<style id="offline-tailwind-fallback">[\s\S]*?</style>', fallback_tag.strip(), html, count=1)
    else:
        html = html.replace("<head>", "<head>\n" + fallback_tag, 1)

    # 3. Restore missing UI controls whose JS handlers already exist:
    # 3a. #btnExportUserProfileJson right next to #inpImportUserProfileJson
    if 'id="btnExportUserProfileJson"' not in html:
        imp_anchor = '<label class="bg-teal-700 hover:bg-teal-600'
        idx_imp = html.find(imp_anchor)
        if idx_imp != -1:
            exp_btn = '<button type="button" id="btnExportUserProfileJson" class="bg-emerald-700 hover:bg-emerald-600 text-white font-bold px-3 py-1.5 rounded-lg transition">💾 Сохранить в .json</button>\n            '
            html = html[:idx_imp] + exp_btn + html[idx_imp:]

    # 3b. #btnShareUrl right next to #btnResetFilters
    if 'id="btnShareUrl"' not in html:
        rst_anchor = '<button id="btnResetFilters"'
        idx_rst = html.find(rst_anchor)
        if idx_rst != -1:
            share_btn = '<button type="button" id="btnShareUrl" class="text-indigo-600 hover:underline font-bold" title="Скопировать ссылку на текущую выборку и фильтры">🔗 Ссылка на выборку</button>\n            '
            html = html[:idx_rst] + share_btn + html[idx_rst:]

    # 3c. #btnExportCompareCard inside the Compare tab
    if 'id="btnExportCompareCard"' not in html:
        cmp_anchor = 'id="btnClearCompare"'
        idx_cmp = html.find(cmp_anchor)
        if idx_cmp != -1:
            tag_start = html.rfind("<button", 0, idx_cmp)
            if tag_start != -1:
                cmp_btn = '<button type="button" id="btnExportCompareCard" class="bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-bold px-3 py-1.5 rounded-lg transition" title="Экспортировать карточку сравнения в автономный HTML / PDF">📄 Экспорт карточки (.html)</button>\n          '
                html = html[:tag_start] + cmp_btn + html[tag_start:]

    # 3d. Ensure #divToast exists and btnResetCat is fixed
    html = html.replace('getElementById("btnResetCat")', 'getElementById("btnResetFilters")')
    if 'id="divToast"' not in html:
        toast_html = '\n  <div id="divToast" class="hidden fixed bottom-5 right-5 z-[9999] bg-slate-900 text-white text-sm font-medium px-4 py-2.5 rounded-xl shadow-xl border border-slate-700 transition-all"></div>\n'
        idx_body = html.rfind("</body>")
        html = html[:idx_body] + toast_html + html[idx_body:]

    with open(out_html, "w", encoding="utf-8") as fp:
        fp.write(html)
    print(f"[HTML] Built optimized offline-ready portal ({os.path.getsize(out_html):,} bytes) -> {out_html}")

    # 5. Also emit fast split web build: index.html (~1.2 MB) + data/db_payload.js (independently cached)
    out_dir = os.path.dirname(out_html) or "."
    data_dir = os.path.join(out_dir, "data")
    os.makedirs(data_dir, exist_ok=True)
    p_start = html.find("  const _P = ")
    p_end = html.find(";\n  const _K = _P.k", p_start)
    if p_start != -1 and p_end != -1:
        payload_rhs = html[p_start + len("  const _P = "):p_end]
        payload_js_path = os.path.join(data_dir, "db_payload.js")
        with open(payload_js_path, "w", encoding="utf-8") as fp_js:
            fp_js.write("window.__DB_PAYLOAD=" + payload_rhs + ";\n")
        _boot_guard_js = (
            "\n  if (!_P || !_P.k) {"
            " var _tbErr = document.getElementById(\"tblCatalogBody\");"
            " if (_tbErr) _tbErr.innerHTML = '<tr><td colspan=\"9\" class=\"p-6 text-center text-sm\"><div class=\"font-semibold mb-2\">Не удалось загрузить базу мониторов (устаревший кэш браузера или неполная загрузка data/db_payload.js).</div><button type=\"button\" onclick=\"location.reload(true)\" class=\"winui-store-btn px-4 py-2 rounded-lg font-semibold\">Перезагрузить страницу</button></td></tr>';"
            " return; }"
        )
        split_html = html[:p_start] + "  const _P = window.__DB_PAYLOAD;" + _boot_guard_js + html[p_end:]
        sc_pos = split_html.rfind("<script>", 0, p_start)
        sc_end = split_html.find("</script>", sc_pos) if sc_pos != -1 else -1
        if sc_pos != -1 and sc_end != -1:
            import hashlib as _hl
            raw_js = split_html[sc_pos + len("<script>"):sc_end]
            ext_marker = "// === EXPRESS 3-MINUTE PVZ WIZARD"
            ext_pos = raw_js.find(ext_marker)
            if ext_pos != -1:
                core_js = minify_js_safe(raw_js[:ext_pos])
                extras_js = minify_js_safe(raw_js[ext_pos:])
            else:
                core_js = minify_js_safe(raw_js)
                extras_js = ""
            app_js_path = os.path.join(data_dir, "app.js")
            with open(app_js_path, "w", encoding="utf-8") as fp_app:
                fp_app.write(core_js)
            _db_v = _hl.sha256(open(payload_js_path, "rb").read()).hexdigest()[:8]
            _app_v = _hl.sha256(core_js.encode("utf-8")).hexdigest()[:8]
            tags = f'<script src="data/db_payload.js?v={_db_v}"></script>\n<script src="data/app.js?v={_app_v}"></script>'
            ext_info = ""
            if extras_js:
                ext_js_path = os.path.join(data_dir, "app_extras.js")
                with open(ext_js_path, "w", encoding="utf-8") as fp_ext:
                    fp_ext.write(extras_js)
                _ext_v = _hl.sha256(extras_js.encode("utf-8")).hexdigest()[:8]
                tags += f'\n<script src="data/app_extras.js?v={_ext_v}"></script>'
                ext_info = f" + data/app_extras.js ({os.path.getsize(ext_js_path):,} bytes)"
            # Safely minify <style> blocks in split index.html only (keep template readable)
            split_prefix = re.sub(
                r"(<style[^>]*>)([\s\S]*?)(</style>)",
                lambda m: m.group(1) + minify_css_safe(m.group(2)) + m.group(3),
                split_html[:sc_pos],
                flags=re.I,
            )
            split_tail = split_html[sc_end + len("</script>"):]
            body_close_idx = split_tail.rfind("</body>")
            if body_close_idx != -1:
                split_html = split_prefix + split_tail[:body_close_idx] + "\n" + tags + "\n" + split_tail[body_close_idx:]
            else:
                split_html = split_prefix + split_tail + "\n" + tags
            index_html_path = os.path.join(out_dir, "index.html")
            with open(index_html_path, "w", encoding="utf-8") as fp_idx:
                fp_idx.write(split_html)
            print(f"[WEB]  Built ultra-fast split portal: {index_html_path} ({os.path.getsize(index_html_path):,} bytes) + data/app.js ({os.path.getsize(app_js_path):,} bytes){ext_info} + data/db_payload.js ({os.path.getsize(payload_js_path):,} bytes)")


def recalculate_xlsx_libreoffice(xlsx_path: str) -> None:
    lo_prof = tempfile.mkdtemp(prefix="lo_build_", dir="/tmp")
    recalc_dir = tempfile.mkdtemp(prefix="lo_out_", dir="/tmp")
    env = os.environ.copy()
    env["HOME"] = "/tmp"
    env["TMPDIR"] = "/tmp"
    subprocess.run(
        [
            "libreoffice", "--headless",
            f"-env:UserInstallation=file://{lo_prof}",
            "--convert-to", "xlsx",
            "--outdir", recalc_dir,
            xlsx_path,
        ],
        env=env,
        check=True,
        capture_output=True,
        text=True,
        timeout=120,
    )
    shutil.move(os.path.join(recalc_dir, os.path.basename(xlsx_path)), xlsx_path)
    print(f"[XLSX] LibreOffice formula recalculation succeeded -> {xlsx_path}")


def verify_outputs(master: dict, out_csv: str, out_xlsx: str, out_html: str) -> None:
    expected_n = len(master["catalog"])
    # 1. Verify CSV
    with open(out_csv, "r", encoding="utf-8-sig", newline="") as fp:
        rows = list(csv.DictReader(fp))
    assert len(rows) == expected_n, f"CSV row mismatch: {len(rows)} vs {expected_n}"
    for r in rows:
        assert int(float(r["Цена (₽)"])) + int(float(r["Пошлина РФ (₽)"])) == int(float(r["Итого на руки (₽)"]))
    print(f"[VERIFY] CSV OK: {len(rows)} rows, 30 cols, 100% price+duty parity")

    # 2. Verify XLSX formulas & parity
    wb_v = openpyxl.load_workbook(out_xlsx, data_only=True)
    ws1 = wb_v["1. Общая база мониторов"]
    assert ws1.max_row - 4 == expected_n, f"XLSX Sheet 1 rows: {ws1.max_row - 4} vs {expected_n}"
    ws13 = wb_v["13. Сводная по брендам"]
    s13_total = ws13.cell(ws13.max_row, 3).value
    assert s13_total == expected_n, f"XLSX Sheet 13 sum: {s13_total} vs {expected_n}"
    err_cnt = 0
    for sn in wb_v.sheetnames:
        ws = wb_v[sn]
        for r in range(1, ws.max_row + 1):
            for c in range(1, ws.max_column + 1):
                v = ws.cell(r, c).value
                if isinstance(v, str) and any(e in v for e in ("#REF!", "#DIV/0!", "#VALUE!", "#NAME?", "#N/A", "#NUM!", "Err:")):
                    err_cnt += 1
    assert err_cnt == 0, f"XLSX has {err_cnt} formula errors!"
    wb_v.close()
    print(f"[VERIFY] XLSX OK: {expected_n} models, Sheet 13 SUM={s13_total}, 0 formula errors across 18 sheets")

    # 3. Verify HTML JS syntax & lossless DB unpack via Node
    with open(out_html, "r", encoding="utf-8") as fp:
        html_txt = fp.read()
    m_sc = re.search(r"<script(?![^>]*(?:src|ld\+json))[^>]*>([\s\S]*?)</script>", html_txt, flags=re.I)
    assert m_sc, "Main script block not found in HTML"
    tmp_js = "/tmp/verify_built_main.js"
    with open(tmp_js, "w", encoding="utf-8") as fp:
        fp.write(m_sc.group(1))
    nc = subprocess.run(["node", "--check", tmp_js], capture_output=True, text=True)
    assert nc.returncode == 0, f"HTML JS syntax error:\n{nc.stderr}"
    # Verify unpack produces exact expected_n items and intact fields
    m_db = re.search(r"(const DB = \(\(\) => \{[\s\S]*?\}\)\(\);)", m_sc.group(1))
    assert m_db, "Compressed DB unpacker not found"
    unpack_test = m_db.group(1) + f"\nif (DB.catalog.length !== {expected_n}) process.exit(2);\nconsole.log('UNPACK_OK', DB.catalog.length, DB.catalog[0].model, DB.catalog[{expected_n - 1}].model);\n"
    tmp_unpack = os.path.join(tempfile.gettempdir(), "verify_db_unpack.js")
    with open(tmp_unpack, "w", encoding="utf-8") as fp_u:
        fp_u.write(unpack_test)
    ut = subprocess.run(["node", tmp_unpack], capture_output=True, text=True)
    assert ut.returncode == 0, f"DB unpack failed: {ut.stderr}"
    print(f"[VERIFY] HTML OK: node --check=0, {ut.stdout.strip()}")




def build_static_api(master: dict, outdir: str) -> None:
    """Generate lightweight static JSON API slices under api/v1/ for external integrations."""
    api_dir = os.path.join(outdir, "api", "v1")
    os.makedirs(api_dir, exist_ok=True)
    cat = master.get("catalog", [])

    def compact(m: dict) -> dict:
        return {
            "id": m.get("id"),
            "brand": m.get("brand"),
            "model": m.get("model"),
            "tier": m.get("tier"),
            "year": m.get("year"),
            "diag": m.get("diag"),
            "res": m.get("res"),
            "hz": m.get("hz"),
            "max_hz": m.get("max_hz"),
            "ptype": m.get("ptype"),
            "panel_gen": m.get("panel_gen"),
            "coat": m.get("coat"),
            "zones": m.get("zones"),
            "hdr": m.get("hdr"),
            "hand": m.get("hand"),
            "price_retail_rf": m.get("price_retail_rf"),
            "is_ru": bool(m.get("is_ru")),
            "rev_url": m.get("rev_url") or "",
            "stores": m.get("stores") or [],
        }

    oled_rows = [compact(m) for m in cat if "oled" in (str(m.get("ptype", "")) + " " + str(m.get("model", ""))).lower()]
    miniled_rows = [compact(m) for m in cat if "mini-led" in str(m.get("ptype", "")).lower() or "miniled" in str(m.get("ptype", "")).lower()]
    true_hdr_rows = [compact(m) for m in cat if "oled" in str(m.get("ptype", "")).lower() or (isinstance(m.get("zones"), (int, float)) and m["zones"] >= 300)]
    brands = sorted({m.get("brand_canonical") or m.get("brand") or "" for m in cat if m.get("brand")})

    summary = {
        "name": "monitor_full_database",
        "updated": master.get("meta", {}).get("updated", ""),
        "total_models": len(cat),
        "total_brands": len(brands),
        "counts": {
            "oled": len(oled_rows),
            "miniled": len(miniled_rows),
            "lcd": len(cat) - len(oled_rows) - len(miniled_rows),
            "market_rf": len(master.get("market_rf", [])),
            "flagships": len(master.get("flagships", [])),
            "direct_rf_cards": sum(1 for r in cat if has_direct_rf_card(r)),
            "true_hdr": len(true_hdr_rows),
        },
        "rates": master.get("meta", {}).get("rates", {}),
        "endpoints": {
            "summary": "api/v1/summary.json",
            "oled": "api/v1/oled.json",
            "miniled": "api/v1/miniled.json",
            "true_hdr": "api/v1/true_hdr.json",
            "market_rf": "api/v1/market_rf.json",
            "flagships": "api/v1/flagships.json",
            "brands": "api/v1/brands.json",
            "monitors": "api/v1/monitors.json",
            "5k_ultrawide": "api/v1/5k_ultrawide.json",
            "esports_360hz": "api/v1/esports_360hz.json",
            "new_2025_2026": "api/v1/new_2025_2026.json",
            "usb_c_pd": "api/v1/usb_c_pd.json",
            "dp21": "api/v1/dp21.json",
            "tandem_oled": "api/v1/tandem_oled.json",
            "glossy_oled": "api/v1/glossy_oled.json",
            "white_monitors": "api/v1/white_monitors.json",
            "ps5_pro": "api/v1/ps5_pro.json",
            "portable": "api/v1/portable.json",
            "kvm": "api/v1/kvm.json",
            "eye_care": "api/v1/eye_care.json",
            "reviewed_pro": "api/v1/reviewed_pro.json",
            "dual_mode": "api/v1/dual_mode.json",
            "matte_oled": "api/v1/matte_oled.json",
            "color_pro": "api/v1/color_pro.json",
            "direct_rf": "api/v1/direct_rf.json",
            "direct_rf_2025_2026": "api/v1/direct_rf_2025_2026.json",
            "direct_rf_oled": "api/v1/direct_rf_oled.json",
            "direct_rf_miniled": "api/v1/direct_rf_miniled.json",
            "direct_rf_usbc": "api/v1/direct_rf_usbc.json",
            "direct_rf_kvm": "api/v1/direct_rf_kvm.json",
            "direct_rf_240hz": "api/v1/direct_rf_240hz.json",
            "direct_rf_4k": "api/v1/direct_rf_4k.json",
            "direct_rf_qhd": "api/v1/direct_rf_qhd.json",
            "direct_rf_reviewed": "api/v1/direct_rf_reviewed.json",
            "direct_rf_speakers": "api/v1/direct_rf_speakers.json",
            "direct_rf_ultrawide": "api/v1/direct_rf_ultrawide.json",
            "direct_rf_pivot": "api/v1/direct_rf_pivot.json",
            "verified_prices": "api/v1/verified_prices.json",
            "price_drops": "api/v1/price_drops.json",
        },
    }

    def dump_j(fn: str, obj) -> None:
        with open(os.path.join(api_dir, fn), "w", encoding="utf-8") as fp:
            json.dump(obj, fp, ensure_ascii=False, separators=(",", ":"))

    dump_j("summary.json", summary)
    dump_j("oled.json", oled_rows)
    dump_j("miniled.json", miniled_rows)
    dump_j("true_hdr.json", true_hdr_rows)
    dump_j("market_rf.json", master.get("market_rf", []))
    dump_j("flagships.json", master.get("flagships", []))
    dump_j("brands.json", {"count": len(brands), "brands": brands})
    fivek_uw_rows = [m for m in (master.get("catalog") or []) if any(k in str(m.get("res","")).lower() for k in ("5k", "6k", "8k", "5120", "6016", "3440"))]
    esports_360_rows = [m for m in (master.get("catalog") or []) if int(m.get("max_hz") or m.get("hz") or 0) >= 360]
    dump_j("5k_ultrawide.json", fivek_uw_rows)
    dump_j("esports_360hz.json", esports_360_rows)
    new_25_26_rows = [m for m in (master.get("catalog") or []) if int(m.get("year") or 0) >= 2025]
    usbc_pd_rows = [m for m in (master.get("catalog") or []) if re.search(r"(usb-c|type-c|thunderbolt).{0,25}(pd|w|вт|заряд)|pd\s*\d{2,3}", str(m.get("ports") or ""), re.I)]
    dump_j("new_2025_2026.json", new_25_26_rows)
    dump_j("usb_c_pd.json", usbc_pd_rows)
    dp21_rows = [m for m in (master.get("catalog") or []) if re.search(r"(dp\s*2\.1|displayport\s*2\.1|uhbr)", str(m.get("ports") or ""), re.I)]
    dump_j("dp21.json", dp21_rows)
    tandem_rows = [m for m in (master.get("catalog") or []) if "tandem" in (str(m.get("ptype") or "") + " " + str(m.get("panel_gen") or "") + " " + str(m.get("pmodel") or "")).lower()]
    dump_j("tandem_oled.json", tandem_rows)
    glossy_oled_rows = [m for m in (master.get("catalog") or []) if "oled" in str(m.get("ptype") or "").lower() and re.search(r"(gloss|глян|semi-gloss|trueblack|blackshield)", str(m.get("coat") or ""), re.I)]
    dump_j("glossy_oled.json", glossy_oled_rows)
    white_rows = [m for m in (master.get("catalog") or []) if int(m.get("year") or 0) >= 2024 and re.search(r"(white|ice|белы|серебр|-w\b|qrfw|urxw|sa-w|wp-w|s2725qc)", (str(m.get("model") or "") + " " + str(m.get("comm") or "")), re.I)]
    dump_j("white_monitors.json", white_rows)
    ps5_rows = [m for m in (master.get("catalog") or []) if "3840" in str(m.get("res") or "") and "hdmi 2.1" in str(m.get("ports") or "").lower() and int(m.get("max_hz") or 0) >= 120]
    dump_j("ps5_pro.json", ps5_rows)
    portable_rows = [m for m in (master.get("catalog") or []) if 10.0 <= float(m.get("diag") or 0) <= 18.5]
    dump_j("portable.json", portable_rows)
    kvm_rows = [m for m in (master.get("catalog") or []) if bool(m.get("has_kvm"))]
    dump_j("kvm.json", kvm_rows)
    eye_care_rows = [m for m in (master.get("catalog") or []) if int(m.get("year") or 0) >= 2024 and "ips" in str(m.get("ptype") or "").lower() and ((isinstance(m.get("cr"), (int, float)) and m["cr"] >= 1500) or "1500" in str(m.get("cr") or "") or "2000" in str(m.get("cr") or "") or "3000" in str(m.get("cr") or ""))]
    dump_j("eye_care.json", eye_care_rows)
    reviewed_pro_rows = [m for m in (master.get("catalog") or []) if str(m.get("rev_url") or "").strip().startswith("http")]
    dump_j("reviewed_pro.json", reviewed_pro_rows)
    dual_mode_rows = [m for m in (master.get("catalog") or []) if re.search(r"(dual[\s-]?mode|480\s*гц.*4k|4k.*480|320\s*гц.*4k|4k.*320|fhd\s*480|fhd\s*320|360\s*гц.*4k|240/480|160/320)", " ".join(str(m.get(k) or "") for k in ("hz","comm","ver","panel_gen","oem","use")), re.I)]
    dump_j("dual_mode.json", dual_mode_rows)
    matte_oled_rows = [m for m in (master.get("catalog") or []) if "oled" in str(m.get("ptype") or "").lower() and re.search(r"(мат|mat|aglr|glare free)", str(m.get("coat") or ""), re.I)]
    dump_j("matte_oled.json", matte_oled_rows)
    color_pro_rows = [m for m in (master.get("catalog") or []) if int(m.get("year") or 0) >= 2024 and (re.search(r"(9[89]|100)", str(m.get("dci") or "")) or re.search(r"(9[89]|100)", str(m.get("argb") or "")) or "proart" in str(m.get("model") or "").lower() or "ultrasharp" in str(m.get("model") or "").lower() or "фото" in str(m.get("use") or "").lower())]
    dump_j("color_pro.json", color_pro_rows)
    direct_rf_rows = [m for m in (master.get("catalog") or []) if isinstance(m.get("stores"), list) and len(m.get("stores")) > 0]
    dump_j("direct_rf.json", direct_rf_rows)
    direct_rf_25_26_rows = [m for m in direct_rf_rows if int(m.get("year") or 0) >= 2025]
    dump_j("direct_rf_2025_2026.json", direct_rf_25_26_rows)
    direct_rf_oled_rows = [m for m in direct_rf_rows if "oled" in str(m.get("ptype") or "").lower()]
    dump_j("direct_rf_oled.json", direct_rf_oled_rows)
    direct_rf_miniled_rows = [m for m in direct_rf_rows if "mini-led" in str(m.get("ptype") or "").lower() or (isinstance(m.get("zones"), (int, float)) and m["zones"] >= 300 and "oled" not in str(m.get("ptype") or "").lower())]
    dump_j("direct_rf_miniled.json", direct_rf_miniled_rows)
    direct_rf_usbc_rows = [m for m in direct_rf_rows if "usb-c" in str(m.get("ports") or "").lower() or "type-c" in str(m.get("ports") or "").lower()]
    dump_j("direct_rf_usbc.json", direct_rf_usbc_rows)
    direct_rf_kvm_rows = [m for m in direct_rf_rows if bool(m.get("has_kvm"))]
    dump_j("direct_rf_kvm.json", direct_rf_kvm_rows)
    direct_rf_240hz_rows = [m for m in direct_rf_rows if int(m.get("max_hz") or 0) >= 240]
    dump_j("direct_rf_240hz.json", direct_rf_240hz_rows)
    direct_rf_4k_rows = [m for m in direct_rf_rows if "3840" in str(m.get("res") or "") or "4k" in str(m.get("res") or "").lower()]
    dump_j("direct_rf_4k.json", direct_rf_4k_rows)
    direct_rf_qhd_rows = [m for m in direct_rf_rows if "2560x1440" in str(m.get("res") or "").lower() or "qhd" in str(m.get("res") or "").lower()]
    dump_j("direct_rf_qhd.json", direct_rf_qhd_rows)
    direct_rf_reviewed_rows = [m for m in direct_rf_rows if bool(m.get("rev_url"))]
    dump_j("direct_rf_reviewed.json", direct_rf_reviewed_rows)
    direct_rf_speakers_rows = [m for m in direct_rf_rows if bool(m.get("has_spk"))]
    dump_j("direct_rf_speakers.json", direct_rf_speakers_rows)
    direct_rf_ultrawide_rows = [m for m in direct_rf_rows if any(x in str(m.get("res") or "").lower() for x in ("3440", "3840x1600", "5120x1440", "5120x2160", "2560x1080"))]
    dump_j("direct_rf_ultrawide.json", direct_rf_ultrawide_rows)
    direct_rf_pivot_rows = [m for m in direct_rf_rows if re.search(r"pivot|портрет|поворот\s*на\s*90", str(m.get("ergo") or ""), re.I)]
    dump_j("direct_rf_pivot.json", direct_rf_pivot_rows)
    verified_price_rows = [
        {
            "id": m.get("id"),
            "brand": m.get("brand"),
            "model": m.get("model"),
            "year": m.get("year"),
            "price_verified_rub": int(m.get("price_verified_rub") or 0),
            "price_prev_rub": int(m.get("price_prev_rub") or 0),
            "price_checked_at": m.get("price_checked_at") or "",
            "price_store": m.get("price_store") or "",
            "stores": m.get("stores") or [],
        }
        for m in cat
        if int(m.get("price_verified_rub") or 0) > 0 and isinstance(m.get("stores"), list) and len(m.get("stores")) > 0
    ]
    verified_price_rows.sort(key=lambda x: x["price_verified_rub"])
    dump_j("verified_prices.json", {
        "updated_at": summary.get("generated_at") or "",
        "count": len(verified_price_rows),
        "items": verified_price_rows,
    })
    price_drop_rows = [
        {
            **row,
            "drop_rub": int(row["price_prev_rub"]) - int(row["price_verified_rub"]),
        }
        for row in verified_price_rows
        if int(row.get("price_prev_rub") or 0) > 0 and int(row.get("price_verified_rub") or 0) < int(row.get("price_prev_rub") or 0)
    ]
    price_drop_rows.sort(key=lambda x: -x["drop_rub"])
    dump_j("price_drops.json", {
        "updated_at": summary.get("generated_at") or "",
        "count": len(price_drop_rows),
        "items": price_drop_rows,
    })
    print(f"[API]  Built static JSON API in {api_dir} (summary, oled={len(oled_rows)}, miniled={len(miniled_rows)}, market_rf, flagships, brands)")





DIRECT_RF_STORE_RE = re.compile(
    r"(dns-shop\.ru/product/|citilink\.ru/product/|ozon\.ru/product/|"
    r"market\.yandex\.ru/(product|card)/|wildberries\.ru/catalog/\d+/detail|"
    r"regard\.ru/product/|onlinetrade\.ru/catalogue/.+-p\d+\.html|"
    r"mvideo\.ru/products/|eldorado\.ru/cat/detail/)",
    re.I,
)


def has_direct_rf_card(r: dict) -> bool:
    return any(
        isinstance(s, dict) and DIRECT_RF_STORE_RE.search(str(s.get("url") or ""))
        for s in (r.get("stores") or [])
    )


def build_og_cover_png(master: dict, out_dir: str) -> None:
    """Auto-regenerate minimalist WinUI 3 og-cover.png (1200x630) with live counts if Pillow is installed."""
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        return
    cat = master.get("catalog") or []
    n_models = f"{len(cat):,}".replace(",", " ")
    n_brands = len({r.get("brand_canonical") or r.get("brand") for r in cat if r.get("brand")})
    n_oled = sum(1 for r in cat if "oled" in str(r.get("ptype") or "").lower())
    n_mled = sum(1 for r in cat if "mini-led" in str(r.get("ptype") or "").lower() or "miniled" in str(r.get("ptype") or "").lower())
    n_direct = sum(1 for r in cat if has_direct_rf_card(r))

    def load_f(sz, bold=False):
        for p in (
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        ):
            if os.path.isfile(p):
                return ImageFont.truetype(p, sz)
        return ImageFont.load_default()

    W, H = 1200, 630
    img = Image.new("RGB", (W, H), "#202020")
    dr = ImageDraw.Draw(img)
    for x in range(0, W, 60): dr.line([(x, 0), (x, H)], fill="#262626", width=1)
    for y in range(0, H, 60): dr.line([(0, y), (W, y)], fill="#262626", width=1)
    dr.rounded_rectangle([56, 56, W - 56, H - 56], radius=18, fill="#2c2c2c", outline="#3d3d3d", width=2)
    dr.rounded_rectangle([96, 98, 495, 138], radius=10, fill="#252525", outline="#60cdff", width=2)
    dr.text((118, 108), "OPEN ZERO-CDN WINUI 3 PORTAL • 2026", font=load_f(16, True), fill="#60cdff")
    dr.text((96, 166), "monitor_full_database", font=load_f(56, True), fill="#f3f3f3")
    dr.text((96, 244), "База мониторов: замеры, цены РФ, 7 разделов и 26 HiDPI-тестов", font=load_f(23, False), fill="#a6a6a6")
    kpis = [
        (n_models, f"Моделей ({n_brands} брендов)"),
        (str(n_oled), "OLED / QD-OLED"),
        (str(n_mled), "Mini-LED FALD"),
        (f"{n_direct}+", "Прямых карточек РФ"),
        ("26", "HiDPI-тестов"),
    ]
    kx = 96
    for val, lbl in kpis:
        dr.rounded_rectangle([kx, 326, kx + 190, 444], radius=14, fill="#252525", outline="#3d3d3d", width=2)
        dr.text((kx + 20, 344), val, font=load_f(36, True), fill="#60cdff")
        dr.text((kx + 20, 396), lbl, font=load_f(15, False), fill="#d0d0d0")
        kx += 204
    dr.text((96, 504), "tapocket.github.io/monitor_full_database/", font=load_f(22, True), fill="#e2e8f0")
    dr.text((96, 536), "Таблица «МАНИТОРЫ» (автор Гоша) • YouTube-канал «Джун» • TFTCentral • RTINGS", font=load_f(15, False), fill="#64748b")
    img.save(os.path.join(out_dir, "og-cover.png"), "PNG", optimize=True)
    print(f"[OG]   Updated og-cover.png ({n_models} models, {n_oled} OLED, {n_direct}+ direct RF cards)")


def sync_readme_stats(master: dict, out_dir: str) -> None:
    """Keep README.md model/brand/OLED/Mini-LED counters synced with database_master.json."""
    rm_path = os.path.join(out_dir, "README.md")
    if not os.path.isfile(rm_path):
        return
    cat = master.get("catalog") or []
    n_models = len(cat)
    n_brands = len({r.get("brand_canonical") or r.get("brand") for r in cat if r.get("brand")})
    n_oled = sum(1 for r in cat if "oled" in str(r.get("ptype") or "").lower())
    n_mled = sum(1 for r in cat if "mini-led" in str(r.get("ptype") or "").lower() or "miniled" in str(r.get("ptype") or "").lower())
    n_fmt = f"{n_models:,}".replace(",", " ")
    n_url = n_fmt.replace(" ", "%20")
    with open(rm_path, "r", encoding="utf-8") as fp:
        rm = fp.read()
    rm = re.sub(r"Моделей-\d+(?:%20\d+)?-005fb8", f"Моделей-{n_url}-005fb8", rm)
    rm = re.sub(r"Брендов-\d+-0f7b0f", f"Брендов-{n_brands}-0f7b0f", rm)
    rm = re.sub(r"\*\*\d[\d\s]*моделей\*\*", f"**{n_fmt} моделей**", rm)
    rm = re.sub(r"\*\*\d+\s*брендов\*\*", f"**{n_brands} брендов**", rm)
    rm = re.sub(r"\d+\s+OLED,\s+\d+\s+Mini-LED", f"{n_oled} OLED, {n_mled} Mini-LED", rm)
    with open(rm_path, "w", encoding="utf-8") as fp:
        fp.write(rm)
    print(f"[README] Synced counters: {n_models} models, {n_brands} brands, {n_oled} OLED, {n_mled} Mini-LED")
    root_idx_path = os.path.normpath(os.path.join(out_dir, "..", "tapocket_github_io_root", "index.html"))
    if os.path.isfile(root_idx_path):
        with open(root_idx_path, "r", encoding="utf-8") as rf:
            rtxt = rf.read()
        n_cat = n_models
        n_oled = n_oled
        n_ml = n_mled
        fmt_n = f"{n_cat:,}".replace(",", " ")
        rtxt_new = re.sub(r"Открытая база [0-9 ]+ мониторов \(\d+ брендов\)", f"Открытая база {fmt_n} мониторов ({n_brands} брендов)", rtxt)
        rtxt_new = re.sub(r"Открытая база [0-9 ]+ мониторов", f"Открытая база {fmt_n} мониторов", rtxt_new)
        rtxt_new = re.sub(r"[0-9]+ OLED, [0-9]+ Mini-LED", f"{n_oled} OLED, {n_ml} Mini-LED", rtxt_new)
        rtxt_new = re.sub(r'(<div class="stat-num" id="statRootModels">)[0-9 ]+(</div>)', rf"\g<1>{fmt_n}\g<2>", rtxt_new)
        n_direct_rf = sum(1 for r in cat if has_direct_rf_card(r))
        rtxt_new = re.sub(r'(<div class="stat-num" id="statRootOled">)[0-9 ]+(</div>)', rf"\g<1>{n_oled}\g<2>", rtxt_new)
        rtxt_new = re.sub(r'(<div class="stat-num" id="statRootMiniled">)[0-9 ]+(</div>)', rf"\g<1>{n_ml}\g<2>", rtxt_new)
        rtxt_new = re.sub(r'(<div class="stat-num" id="statRootDirectRf">)[0-9 +]+(</div>)', rf"\g<1>{n_direct_rf}\g<2>", rtxt_new)
        rtxt_new = re.sub(r'Моделей \(\d+ брендов\)', f"Моделей ({n_brands} брендов)", rtxt_new)
        if rtxt_new != rtxt:
            with open(root_idx_path, "w", encoding="utf-8") as rf:
                rf.write(rtxt_new)
        print(f"[ROOT] Synced tapocket_github_io_root/index.html ({fmt_n} models, {n_oled} OLED, {n_ml} Mini-LED, {n_direct_rf} direct RF)")
    man_path = os.path.join(out_dir, "manifest.webmanifest")
    if os.path.isfile(man_path):
        with open(man_path, "r", encoding="utf-8") as mf:
            man_data = json.load(mf)
        man_data["description"] = f"Автономный каталог {n_fmt} мониторов, калькуляторы, сравнение и офлайн Тест-Лаборатория для ПВЗ."
        man_data["icons"] = [{"src": "./favicon.svg", "sizes": "any", "type": "image/svg+xml"}]
        with open(man_path, "w", encoding="utf-8") as mf:
            json.dump(man_data, mf, ensure_ascii=False, indent=2)
        print(f"[MANIFEST] Synced manifest.webmanifest ({n_fmt} models + favicon.svg icon)")
    for _hf in ("monitor_full_database.html", "index.html"):
        _hp = os.path.join(out_dir, _hf)
        if os.path.isfile(_hp):
            with open(_hp, "r", encoding="utf-8") as _f_h:
                _ht = _f_h.read()
            _ht2 = re.sub(r"Открытая база [0-9 ]+ мониторов \(\d+ брендов\)", f"Открытая база {n_fmt} мониторов ({n_brands} брендов)", _ht)
            _ht2 = re.sub(r'(<meta property="og:title" content="monitor_full_database — )[0-9 ]+ мониторов, \d+ брендов(")', rf"\g<1>{n_fmt} мониторов, {n_brands} брендов\g<2>", _ht2)
            _ht2 = re.sub(r"Zero-CDN WinUI 3 портал: \d+ OLED, \d+ Mini-LED", f"Zero-CDN WinUI 3 портал: {n_oled} OLED, {n_mled} Mini-LED", _ht2)
            if _ht2 != _ht:
                with open(_hp, "w", encoding="utf-8") as _f_h:
                    _f_h.write(_ht2)
    print(f"[META] Synced meta/og tags in portal HTML ({n_fmt} models, {n_brands} brands, {n_oled} OLED, {n_mled} Mini-LED)")


def build_seo_landing_pages(master: dict, out_dir: str) -> None:
    """Generate 5 lightweight Zero-CDN WinUI 3 SEO landing pages (/seo/...) and refresh sitemap.xml."""
    import datetime, html as _html
    base_url = "https://tapocket.github.io/monitor_full_database"
    cat = master.get("catalog") or []
    tier_rank = {"S+": 0, "S": 1, "A+": 2, "A": 3, "B": 4}

    def sort_key(r):
        t = tier_rank.get(str(r.get("tier") or "").split()[0], 9)
        has_direct = 0 if has_direct_rf_card(r) else 1
        return (t, has_direct, -int(r.get("year") or 0))

    pages = [
        (
            "oled",
            "Лучшие OLED и QD-OLED мониторы 2026 — цены РФ и замеры",
            "Топ OLED, QD-OLED и Tandem WOLED мониторов 2026 года с ценами РФ с учётом пошлины, замерами яркости HDR и прямыми ссылками на магазины.",
            f"{base_url}/#oled=1",
            sorted([r for r in cat if "oled" in str(r.get("ptype") or "").lower()], key=sort_key)[:25],
        ),
        (
            "miniled",
            "Лучшие Mini-LED мониторы 2026 с зонами FALD — цены РФ",
            "Рейтинг лучших Mini-LED мониторов с локальным затемнением (336–9216 зон FALD), высокой пиковой яркостью HDR и актуальными ценами в России.",
            f"{base_url}/#miniled=1",
            sorted([r for r in cat if (r.get("zones") if isinstance(r.get("zones"), (int, float)) else 0) >= 300 and "oled" not in str(r.get("ptype") or "").lower()], key=sort_key)[:25],
        ),
        (
            "budget-25k",
            "Лучшие мониторы до 25 000 ₽ в России (2026)",
            "Проверенные бюджетные игровые и рабочие мониторы с итоговой ценой на руки до 25 000 ₽: IPS, VA, 180–300 Гц и прямые ссылки РФ.",
            f"{base_url}/#max=25000",
            sorted([r for r in cat if int(r.get("year") or 0) >= 2024 and "oled" not in str(r.get("ptype") or "").lower() and has_direct_rf_card(r) and str(r.get("tier") or "").split()[0] in ("A", "B")], key=sort_key)[:25],
        ),
        (
            "4k-240hz",
            "Лучшие 4K 240 Гц мониторы 2026 для ПК и PS5 Pro",
            "Каталог флагманских 4K (3840×2160) мониторов с частотой 240 Гц+, HDMI 2.1, DisplayPort 2.1 и реальными замерами отклика.",
            f"{base_url}/#res=4K",
            sorted([r for r in cat if "3840" in str(r.get("res") or "") and int((re.search(r"(\d{2,3})", str(r.get("hz") or "0").split("/")[0]) or [0, 0])[1]) >= 240], key=sort_key)[:25],
        ),
        (
            "ultrawide",
            "Лучшие ультраширокие мониторы 34″–49″ (21:9 и 32:9) 2026",
            "Топ изогнутых и плоских UltraWide мониторов 34–49 дюймов (UWQHD 3440×1440, 5K2K, DQHD) с OLED и Mini-LED, цены РФ и замеры.",
            f"{base_url}/#diag=34",
            sorted([r for r in cat if float(r.get("diag") or 0) >= 34], key=sort_key)[:25],
        ),
        (
            "ps5-pro",
            "Лучшие мониторы для PS5 / PS5 Pro и Xbox Series X (HDMI 2.1, 4K 120 Гц+)",
            "Проверенные 4K и QHD мониторы с полноценным HDMI 2.1 (48 Гбит/с), поддержкой VRR и HDR для консолей PlayStation 5 Pro и Xbox Series X.",
            f"{base_url}/#res=4K",
            sorted([r for r in cat if "hdmi 2.1" in str(r.get("ports") or "").lower()], key=sort_key)[:25],
        ),
        (
            "macbook-hidpi",
            "Лучшие 4K и 5K HiDPI мониторы для MacBook (USB-C Power Delivery)",
            "Мониторы с высокой плотностью пикселей (4K/5K 140–218 PPI), точной цветопередачей и зарядкой MacBook по одному кабелю USB-C PD.",
            f"{base_url}/#res=4K",
            sorted([r for r in cat if ("3840" in str(r.get("res") or "") or "5120" in str(r.get("res") or "")) and ("usb-c" in str(r.get("ports") or "").lower() or "thunderbolt" in str(r.get("ports") or "").lower())], key=sort_key)[:25],
        ),
        (
            "27-qhd",
            "Лучшие игровые мониторы 27″ QHD (2560×1440) 180–360 Гц (2026)",
            "Оптимальные 27-дюймовые 2K мониторы для игр и работы: Fast IPS, Mini-LED и OLED с высокой герцовкой и проверенными ценами в России.",
            f"{base_url}/#diag=27&res=QHD",
            sorted([r for r in cat if 26.5 <= float(r.get("diag") or 0) <= 27.5 and "2560" in str(r.get("res") or "")], key=sort_key)[:25],
        ),
        (
            "true-hdr",
            "Лучшие мониторы с настоящим HDR (OLED и Mini-LED FALD) 2026 — цены РФ",
            "Топ-25 мониторов с реальным аппаратным HDR (OLED с попиксельным затемнением и Mini-LED от 300 зон FALD), без псевдо-HDR400, с ценами РФ и прямыми ссылками.",
            f"{base_url}/#hdr=1&rf=1",
            sorted(
                [
                    r for r in cat
                    if (
                        "oled" in str(r.get("ptype") or "").lower()
                        or (isinstance(r.get("zones"), (int, float)) and r["zones"] >= 300)
                    )
                   
                ],
                key=sort_key,
            )[:25],
        ),
        (
            "5k-5k2k",
            "Лучшие 5K, 5K2K и 6K мониторы 2026 — цены РФ и PPI",
            "Топ-25 мониторов сверхвысокого разрешения 5K (5120×2880), 5K2K (5120×2160) и 6K для macOS, дизайна и ультраширокого гейминга с ценами РФ.",
            f"{base_url}/#res=5K",
            sorted([r for r in cat if ("5120" in str(r.get("res") or "") or "6016" in str(r.get("res") or "") or "6144" in str(r.get("res") or ""))], key=sort_key)[:25],
        ),
        (
            "rgb-stripe-oled",
            "Лучшие RGB-Stripe OLED мониторы 2026 — чёткий текст без ореолов",
            "Мониторы Tandem OLED и QD-OLED нового поколения 2025–2026 с субпиксельной структурой RGB-Stripe / высокой плотностью PPI для чистых шрифтов и HDR.",
            f"{base_url}/#oled=1",
            sorted([r for r in cat if "oled" in str(r.get("ptype") or "").lower() and ("rgb-stripe" in str(r.get("ptype") or "").lower() or "rgb stripe" in str(r.get("ptype") or "").lower() or "tandem" in str(r.get("ptype") or "").lower() or "3840" in str(r.get("res") or ""))], key=sort_key)[:25],
        ),
        (
            "esports-360hz",
            "Лучшие киберспортивные мониторы 360–540 Гц (2026) — цены РФ",
            "Топ-25 сверхбыстрых киберспортивных мониторов 360 Гц, 480 Гц, 500 Гц и 540 Гц (QD-OLED, WOLED, Fast TN) с минимальным откликом GtG и ценами РФ.",
            f"{base_url}/#hz=360",
            sorted([r for r in cat if int(r.get("max_hz") or 0) >= 360], key=sort_key)[:25],
        ),
        (
            "dual-mode",
            "Лучшие Dual-Mode мониторы (4K + FHD 320–480 Гц) 2026",
            "Универсальные двухрежимные мониторы Dual-Mode: чёткий 4K 160–240 Гц для работы и сюжетных игр + мгновенное переключение в FHD 320–480 Гц для шутеров.",
            f"{base_url}/#res=4K",
            sorted([r for r in cat if ("/" in str(r.get("hz") or "") or "dual" in str(r.get("model") or "").lower() or "dual-mode" in str(r.get("comm") or "").lower())], key=sort_key)[:25],
        ),
        (
            "usbc-90w-macbook",
            "Лучшие мониторы с USB-C Power Delivery 90–100W для ноутбука и MacBook",
            "Подборка мониторов с зарядкой ноутбука по одному кабелю USB-C PD 90–100W / Thunderbolt 4 и встроенным KVM-переключателем, цены РФ.",
            f"{base_url}/#rf=1",
            sorted([r for r in cat if re.search(r"(90\s*w|96\s*w|98\s*w|100\s*w|140\s*w|thunderbolt\s*4|pd\s*9|pd\s*100)", str(r.get("ports") or ""), re.I)], key=sort_key)[:25],
        ),
        (
            "dp21-no-dsc",
            "Лучшие мониторы с DisplayPort 2.1 UHBR20 (без сжатия DSC) 2026",
            "Мониторы с полноценным DisplayPort 2.1 (UHBR20 80 Гбит/с / UHBR13.5) для вывода 4K 240 Гц и QHD 360–500 Гц без сжатия DSC.",
            f"{base_url}/#nodsc=1",
            sorted([r for r in cat if re.search(r"(dp\s*2\.1|displayport\s*2\.1|uhbr)", str(r.get("ports") or ""), re.I)], key=sort_key)[:25],
        ),
        (
            "qhd-240hz",
            "Лучшие игровые мониторы QHD (2560×1440) 240–360 Гц 2026",
            "Топ-25 игровых 2K мониторов с частотой 240–360 Гц (QD-OLED, Tandem WOLED, Fast IPS, Mini-LED) и прямыми карточками магазинов РФ.",
            f"{base_url}/#res=QHD&hz=240",
            sorted([r for r in cat if "2560" in str(r.get("res") or "") and int(r.get("max_hz") or 0) >= 240], key=sort_key)[:25],
        ),
        (
            "usbc-kvm",
            "Лучшие мониторы с USB-C Power Delivery и KVM-переключателем 2026",
            "Рабочие и универсальные мониторы с зарядкой ноутбука по USB-C PD и встроенным KVM для переключения периферии между ПК и ноутбуком.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if bool(r.get("has_kvm")) and ("usb-c" in str(r.get("ports") or "").lower() or "thunderbolt" in str(r.get("ports") or "").lower())], key=sort_key)[:25],
        ),
        (
            "tandem-woled",
            "Лучшие Tandem WOLED мониторы 4-го поколения 2026 (Primary RGB)",
            "Топ-25 мониторов 2025–2026 на новейших панелях 4th-Gen Primary RGB Tandem WOLED с повышенной яркостью SDR/HDR и высокой долговечностью.",
            f"{base_url}/#oled=1",
            sorted([r for r in cat if "tandem" in (str(r.get("ptype") or "") + " " + str(r.get("panel_gen") or "") + " " + str(r.get("pmodel") or "")).lower()], key=sort_key)[:25],
        ),
        (
            "mini-led-ips",
            "Лучшие Fast IPS Mini-LED мониторы 2026 (без VA Black Smearing)",
            "Подборка быстрых IPS Mini-LED мониторов с локальным затемнением от 300 до 2304 зон FALD для игр и работы с чётким текстом и без тёмных шлейфов VA.",
            f"{base_url}/#miniled=1",
            sorted([r for r in cat if "ips" in str(r.get("ptype") or "").lower() and ("mini-led" in str(r.get("ptype") or "").lower() or (isinstance(r.get("zones"), (int, float)) and r["zones"] >= 300))], key=sort_key)[:25],
        ),
        (
            "4k-office-work",
            "Лучшие 4K мониторы для работы, кода и офиса (2026)",
            "Топ-25 чётких 27″–32″ 4K IPS мониторов (140–163 PPI) с RGB-Stripe, точной цветопередачей sRGB и удобной эргономикой для программирования и дизайна.",
            f"{base_url}/#res=4K",
            sorted([r for r in cat if "3840" in str(r.get("res") or "") and "ips" in str(r.get("ptype") or "").lower() and int(r.get("year") or 0) >= 2024], key=sort_key)[:25],
        ),
        (
            "glossy-oled",
            "Лучшие глянцевые OLED и QD-OLED мониторы 2026 (TrueBlack / Semi-Glossy)",
            "Топ-25 глянцевых и полуглянцевых OLED мониторов 2025–2026 с максимальной чистотой изображения и глубоким чёрным без кристаллического эффекта.",
            f"{base_url}/#oled=1",
            sorted([r for r in cat if "oled" in str(r.get("ptype") or "").lower() and re.search(r"(gloss|глян|semi-gloss|trueblack|blackshield)", str(r.get("coat") or ""), re.I)], key=sort_key)[:25],
        ),
        (
            "curved-ultrawide",
            "Лучшие изогнутые ультраширокие мониторы 34″–49″ (2026)",
            "Подборка изогнутых мониторов 34″, 39″, 45″ и 49″ (800R–1800R, OLED и Fast VA) для максимального погружения в игры и многозадачности.",
            f"{base_url}/#diag=34",
            sorted([r for r in cat if float(r.get("diag") or 0) >= 34 and re.search(r"(curved|изогн|800r|1000r|1500r|1700r|1800r|cu34|c34|g9|39gx|45gx)", (str(r.get("model") or "") + " " + str(r.get("comm") or "") + " " + str(r.get("pmodel") or "")), re.I)], key=sort_key)[:25],
        ),
        (
            "esports-24inch",
            "Лучшие киберспортивные мониторы 24–25″ (240–1000 Гц) 2026",
            "Топ-25 компактных турнирных мониторов 24–25 дюймов с частотой 240–1000 Гц (Fast IPS, Fast TN, Tandem WOLED) для CS2, Valorant и Apex Legends.",
            f"{base_url}/#hz=240",
            sorted([r for r in cat if 23.5 <= float(r.get("diag") or 0) <= 25.5 and int(r.get("max_hz") or 0) >= 240], key=sort_key)[:25],
        ),
        (
            "qd-oled-gen4",
            "Лучшие QD-OLED мониторы 3-го и 4-го поколения 2026 (240–500 Гц)",
            "Топ-25 QD-OLED мониторов Samsung Display Gen 3/4 (27″ 4K 166 PPI, 32″ 4K 240 Гц, 27″ QHD 360–500 Гц) с прямыми карточками и обзорами.",
            f"{base_url}/#oledgen=qdoled_gen34",
            sorted([r for r in cat if "qd-oled" in str(r.get("ptype") or "").lower() and int(r.get("year") or 0) >= 2024], key=sort_key)[:25],
        ),
        (
            "mini-led-va",
            "Лучшие Fast VA и HVA Mini-LED мониторы 2026 (контраст 4000:1 + FALD)",
            "Подборка Mini-LED мониторов на быстрых VA/HVA матрицах с высоким нативным контрастом и минимальными ореолами в тёмных сценах HDR.",
            f"{base_url}/#miniled=1",
            sorted([r for r in cat if "va" in str(r.get("ptype") or "").lower() and ("mini-led" in str(r.get("ptype") or "").lower() or (isinstance(r.get("zones"), (int, float)) and r["zones"] >= 300))], key=sort_key)[:25],
        ),
        (
            "white-monitors",
            "Лучшие белые мониторы 2024–2026 (OLED, Mini-LED, IPS для белых сетапов)",
            "Топ-25 белых и серебристых игровых и рабочих мониторов 2024–2026 годов (4K, QHD, Ultrawide) с прямыми карточками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if int(r.get("year") or 0) >= 2024 and re.search(r"(white|ice|белы|серебр|-w\b|qrfw|urxw|sa-w|wp-w|s2725qc)", (str(r.get("model") or "") + " " + str(r.get("comm") or "")), re.I)], key=sort_key)[:25],
        ),
        (
            "oled-120hz-budget",
            "Лучшие доступные OLED мониторы 120–240 Гц (2025–2026)",
            "Подборка самых доступных QD-OLED и WOLED мониторов 2025–2026 годов (120–240 Гц, включая Innocn C27Q1, MSI MAG 272QP, GIGABYTE GO27Q24) с прямыми карточками.",
            f"{base_url}/#oled=1",
            sorted([r for r in cat if "oled" in str(r.get("ptype") or "").lower() and int(r.get("year") or 0) >= 2025 and int(r.get("max_hz") or 240) <= 240], key=sort_key)[:25],
        ),
        (
            "4k-miniled",
            "Лучшие 4K Mini-LED мониторы 2026 (1152–2304 зоны FALD)",
            "Топ-25 4K (3840×2160) Mini-LED мониторов с локальным затемнением от 576 до 2304 зон FALD для яркого HDR, работы с текстом и консолей PS5 Pro.",
            f"{base_url}/#miniled=1&res=4K",
            sorted([r for r in cat if "3840" in str(r.get("res") or "") and "oled" not in str(r.get("ptype") or "").lower() and ("mini-led" in str(r.get("ptype") or "").lower() or (isinstance(r.get("zones"), (int, float)) and r["zones"] >= 300))], key=sort_key)[:25],
        ),
        (
            "ultrawide-oled",
            "Лучшие ультраширокие OLED мониторы 34″–49″ (2026)",
            "Топ-25 изогнутых Ultrawide OLED и 5th-Gen QD-OLED мониторов 34″, 39″, 45″ и 49″ (UWQHD 360 Гц, 5K2K, DQHD 240 Гц) с независимыми обзорами.",
            f"{base_url}/#oled=1&aspect=21:9",
            sorted([r for r in cat if "oled" in str(r.get("ptype") or "").lower() and float(r.get("diag") or 0) >= 34], key=sort_key)[:25],
        ),
        (
            "5th-gen-qdoled",
            "Лучшие мониторы 5th-Gen QD-OLED с RGB-Stripe 2026 (чёткий текст)",
            "Новейшие QD-OLED мониторы 5-го поколения 2026 года с классической субпиксельной структурой RGB-Stripe без цветовой бахромы шрифтов.",
            f"{base_url}/#oledgen=qdoled_gen34",
            sorted([r for r in cat if re.search(r"(5th-gen|gen\s*5|rgb[- ]stripe.*qd-oled|qd-oled.*rgb[- ]stripe|pg34wcdn|omen oled 34|341cqr|aw3426dw)", (str(r.get("model") or "") + " " + str(r.get("panel_gen") or "") + " " + str(r.get("subp") or "")), re.I)], key=sort_key)[:25],
        ),
        (
            "ps5-pro-oled",
            "Лучшие OLED мониторы для PS5 Pro и Xbox Series X (4K 120 Гц, HDMI 2.1, VRR)",
            "Топ-25 4K OLED и QD-OLED мониторов с полноценным HDMI 2.1 (48 Гбит/с), мгновенным откликом 0.03 мс и поддержкой VRR для консолей.",
            f"{base_url}/#oled=1&res=4K",
            sorted([r for r in cat if "oled" in str(r.get("ptype") or "").lower() and "3840" in str(r.get("res") or "") and "hdmi 2.1" in str(r.get("ports") or "").lower()], key=sort_key)[:25],
        ),
        (
            "portable-monitors",
            "Лучшие портативные мониторы 13″–18″ (OLED и IPS, USB-C) 2026",
            "Подборка компактных портативных мониторов для ноутбуков, командировок и консолей с подключением одним кабелем USB-C.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if 10.0 <= float(r.get("diag") or 0) <= 18.5], key=sort_key)[:25],
        ),
        (
            "27-4k-oled",
            "Лучшие 27″ 4K OLED мониторы 2026 (166 PPI, сверхчёткий текст)",
            "Топ-25 компактных 26.5″–27″ 4K (3840×2160) QD-OLED и Tandem WOLED мониторов с плотностью 166 PPI для идеальной резкости и HDR.",
            f"{base_url}/#oled=1&diag=27&res=4K",
            sorted([r for r in cat if "oled" in str(r.get("ptype") or "").lower() and 26.0 <= float(r.get("diag") or 0) <= 27.5 and "3840" in str(r.get("res") or "")], key=sort_key)[:25],
        ),
        (
            "32-4k-oled",
            "Лучшие 32″ 4K 240 Гц OLED мониторы 2026 (QD-OLED и Tandem WOLED)",
            "Топ-25 флагманских 31.5″–32″ 4K OLED мониторов 240 Гц (PG32UCDM3, PG32UCWM, FO32U2P, 322URX, 32GX870B) с обзорами RTINGS и TFTCentral.",
            f"{base_url}/#oled=1&diag=32&res=4K",
            sorted([r for r in cat if "oled" in str(r.get("ptype") or "").lower() and 31.0 <= float(r.get("diag") or 0) <= 32.5 and "3840" in str(r.get("res") or "")], key=sort_key)[:25],
        ),
        (
            "kvm-work-monitors",
            "Лучшие мониторы со встроенным KVM-переключателем (2026)",
            "Подборка рабочих и игровых мониторов с аппаратным KVM для управления двумя компьютерами (ПК + MacBook) одной клавиатурой и мышью.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if bool(r.get("has_kvm"))], key=sort_key)[:25],
        ),
        (
            "27-qhd-oled",
            "Лучшие 27″ QHD OLED мониторы 2026 (240–540 Гц QD-OLED и Tandem WOLED)",
            "Топ-25 игровых 26.5″–27″ QHD (2560×1440) OLED мониторов 240–540 Гц с мгновенным откликом 0.03 мс и прямыми карточками магазинов.",
            f"{base_url}/#oled=1&diag=27&res=QHD",
            sorted([r for r in cat if "oled" in str(r.get("ptype") or "").lower() and 26.0 <= float(r.get("diag") or 0) <= 27.5 and "2560" in str(r.get("res") or "")], key=sort_key)[:25],
        ),
        (
            "4k-144hz-ips",
            "Лучшие 4K 144–160 Гц Fast IPS мониторы 2026 для работы и игр",
            "Топ-25 универсальных 27″–32″ 4K Fast IPS мониторов 144–160 Гц с RGB-Stripe для чёткого текста, без риска выгорания OLED.",
            f"{base_url}/#res=4K&active24=1",
            sorted([r for r in cat if "3840" in str(r.get("res") or "") and "ips" in str(r.get("ptype") or "").lower() and 144 <= int(r.get("max_hz") or 0) <= 240], key=sort_key)[:25],
        ),
        (
            "eye-care-flicker-free",
            "Лучшие мониторы для глаз и работы с текстом 2026 (1500:1+ IPS, RGB-Stripe)",
            "Подборка комфортных для зрения мониторов 2024–2026 на IPS Black / IPS 1500:1+ с классической структурой RGB-Stripe и без ШИМ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if int(r.get("year") or 0) >= 2024 and "ips" in str(r.get("ptype") or "").lower() and (int(r.get("cr") or 0) >= 1500 if isinstance(r.get("cr"), (int, float)) else "1500" in str(r.get("cr") or "") or "2000" in str(r.get("cr") or ""))], key=sort_key)[:25],
        ),
        (
            "ips-black-2000",
            "Лучшие мониторы IPS Black 2000:1–3000:1 для работы и фото (2026)",
            "Топ-25 мониторов на матрицах IPS Black с удвоенной контрастностью 2000:1–3000:1, чётким RGB-Stripe текстом и глубоким чёрным без OLED-выгорания.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if "ips" in str(r.get("ptype") or "").lower() and ("ips black" in (str(r.get("ptype") or "") + " " + str(r.get("pmodel") or "") + " " + str(r.get("panel_gen") or "")).lower() or (isinstance(r.get("cr"), (int, float)) and r["cr"] >= 2000) or "2000:1" in str(r.get("cr") or "") or "3000:1" in str(r.get("cr") or ""))], key=sort_key)[:25],
        ),
        (
            "speakers-monitors",
            "Лучшие мониторы со встроенными динамиками 2024–2026",
            "Подборка игровых и рабочих мониторов со встроенной акустикой (от базовых 2×2 Вт до мощных 2×6 Вт и Spatial Audio) с прямыми карточками РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if bool(r.get("has_spk")) and int(r.get("year") or 0) >= 2024], key=sort_key)[:25],
        ),
        (
            "pivot-vertical",
            "Лучшие мониторы с портретным режимом Pivot 90° для кода и текстов (2026)",
            "Топ-25 мониторов 2024–2026 с эргономичной подставкой, регулировкой высоты и поворотом в вертикальный режим Pivot 90° для программирования.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if re.search(r"(pivot|портрет|поворот на 90|90°)", str(r.get("ergo") or ""), re.I) and int(r.get("year") or 0) >= 2024], key=sort_key)[:25],
        ),
        (
            "daisy-chain-usb-c",
            "Лучшие мониторы с USB-C 90W+ / Thunderbolt и Daisy Chain (2026)",
            "Топ-25 мониторов 2024–2026 с подключением по одному кабелю USB-C 90W+/Thunderbolt и поддержкой последовательного подключения Daisy Chain / MST.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if int(r.get("year") or 0) >= 2024 and re.search(r"(daisy|mst|dp out|thunderbolt|usb-c.*(90|96|100|140)\s*w)", str(r.get("ports") or "") + " " + str(r.get("comm") or ""), re.I)], key=sort_key)[:25],
        ),
        (
            "34-ultrawide-1440p",
            "Лучшие 34-дюймовые Ultrawide мониторы 3440×1440 (2026)",
            "Подборка 34″ изогнутых и плоских мониторов 21:9 (QD-OLED, IPS и быстрый VA) с разрешением 3440×1440 для игр, монтажа и многозадачности.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if 33.5 <= float(r.get("diag") or 0) <= 35.0 and "3440" in str(r.get("res") or "")], key=sort_key)[:25],
        ),
        (
            "hdr1000-monitors",
            "Лучшие мониторы с настоящим HDR 1000+ нит (Mini-LED и OLED, 2026)",
            "Топ-25 мониторов 2024–2026 с подтверждённой пиковой яркостью от 1000 кд/м² (DisplayHDR 1000 / 1400 и топовые OLED) для яркого HDR-контента.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if int(r.get("year") or 0) >= 2024 and (isinstance(r.get("hdr"), (int, float)) and r["hdr"] >= 1000)], key=sort_key)[:25],
        ),
        (
            "27-qhd-240hz",
            "Лучшие 27-дюймовые QHD мониторы 240–360 Гц (2026)",
            "Топ-25 быстрых 27″ 2560×1440 мониторов (QD-OLED, WOLED, Fast IPS и Mini-LED) с частотой от 240 до 360+ Гц для динамичных игр и киберспорта.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if 26.0 <= float(r.get("diag") or 0) <= 27.5 and "2560" in str(r.get("res") or "") and int(r.get("max_hz") or 0) >= 240], key=sort_key)[:25],
        ),
        (
            "dual-mode-4k-fhd",
            "Лучшие Dual-Mode мониторы 4K 240 Гц / Full HD 480 Гц (2026)",
            "Подборка двухрежимных мониторов с мгновенным переключением между 4K для графики/сюжетных игр и 320–480 Гц Full HD для киберспорта.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if re.search(r"(dual[\s-]?mode|480\s*гц.*4k|4k.*480|320\s*гц.*4k|4k.*320|fhd\s*480|fhd\s*320|360\s*гц.*4k|240/480|160/320)", " ".join(str(r.get(k) or "") for k in ("hz","comm","ver","panel_gen","oem","use")), re.I)], key=sort_key)[:25],
        ),
        (
            "27-4k-hidpi",
            "Лучшие 27-дюймовые 4K HiDPI мониторы (163 PPI) для текста и кода (2026)",
            "Топ-25 компактных 27″ 3840×2160 мониторов с эталонной плотностью 163 PPI (IPS Black, Fast IPS и 4K QD-OLED) для максимально чёткого текста и работы с графикой.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if 26.5 <= float(r.get("diag") or 0) <= 27.5 and "3840" in str(r.get("res") or "") and int(r.get("year") or 0) >= 2024], key=sort_key)[:25],
        ),
        (
            "32-4k-144hz-ips",
            "Лучшие 32-дюймовые 4K IPS мониторы 144–160 Гц (2026)",
            "Топ-25 универсальных 32″ 4K UHD IPS мониторов с частотой 144–160 Гц, чётким текстом RGB Stripe (140 PPI) и без риска выгорания.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if 31.0 <= float(r.get("diag") or 0) <= 32.5 and "3840" in str(r.get("res") or "") and "ips" in str(r.get("ptype") or "").lower() and int(r.get("max_hz") or 0) >= 144], key=sort_key)[:25],
        ),
        (
            "ultrawide-38-49",
            "Лучшие сверхширокие мониторы 38–49 дюймов (21:9 и 32:9, 2026)",
            "Подборка крупноформатных Ultrawide и Super-Ultrawide мониторов от 38″ до 49″ (QD-OLED, WOLED, IPS и Mini-LED) для работы с таймлайнами и симрейсинга.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if float(r.get("diag") or 0) >= 37.5 and ("3840" in str(r.get("res") or "") or "5120" in str(r.get("res") or "") or "3440" in str(r.get("res") or "") or "7680" in str(r.get("res") or ""))], key=sort_key)[:25],
        ),
        (
            "matte-oled",
            "Лучшие OLED-мониторы с матовым антибликовым покрытием (2026)",
            "Топ-25 матовых OLED-мониторов (WOLED и Samsung Glare Free QD-OLED), которые не бликуют днём и сохраняют глубокий чёрный при ярком освещении.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if "oled" in str(r.get("ptype") or "").lower() and re.search(r"(мат|mat|aglr|glare free)", str(r.get("coat") or ""), re.I)], key=sort_key)[:25],
        ),
        (
            "24-25-esports-240hz",
            "Лучшие киберспортивные мониторы 24–25 дюймов (240–540 Гц, 2026)",
            "Топ-25 компактных турнирных мониторов 24″–25″ с частотой 240–540 Гц (Fast TN DyAc, Fast IPS и OLED) для минимального времени отклика.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if 23.5 <= float(r.get("diag") or 0) <= 25.5 and int(r.get("max_hz") or 0) >= 240], key=sort_key)[:25],
        ),
        (
            "color-accurate-pro",
            "Лучшие мониторы для фото, дизайна и цветокоррекции (98–100% DCI-P3, 2026)",
            "Подборка профессиональных 4K/5K/6K и OLED мониторов 2024–2026 с охватом 98–100% DCI-P3 / Adobe RGB и заводской калибровкой.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if int(r.get("year") or 0) >= 2024 and (re.search(r"(9[89]|100)", str(r.get("dci") or "")) or re.search(r"(9[89]|100)", str(r.get("argb") or "")) or "proart" in str(r.get("model") or "").lower() or "ultrasharp" in str(r.get("model") or "").lower() or "фото" in str(r.get("use") or "").lower())], key=sort_key)[:25],
        ),
        (
            "usb-c-65w-laptop",
            "Лучшие мониторы для ноутбука с зарядкой USB-C 65W–140W (2026)",
            "Топ-25 мониторов 2024–2026 с подключением ноутбука по одному кабелю USB-C / Thunderbolt (Power Delivery 65–140 Вт + USB-хаб).",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if int(r.get("year") or 0) >= 2024 and re.search(r"(65\s*w|65\s*вт|90\s*w|96\s*w|100\s*w|140\s*w|thunderbolt)", str(r.get("ports") or "") + " " + str(r.get("comm") or ""), re.I)], key=sort_key)[:25],
        ),
        (
            "direct-rf-oled",
            "OLED-мониторы с прямыми проверенными карточками в РФ (2026)",
            "Топ-25 актуальных OLED, QD-OLED и WOLED мониторов, для которых в базе закреплены прямые карточки магазинов РФ (DNS, Ситилинк, Регард, Ozon).",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if "oled" in str(r.get("ptype") or "").lower() and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-miniled",
            "Mini-LED мониторы с прямыми проверенными карточками в РФ (2026)",
            "Топ-25 Mini-LED мониторов с локальным затемнением FALD и HDR 1000–1400 нит с прямыми ссылками на карточки магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if "mini-led" in str(r.get("ptype") or "").lower() and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-4k",
            "4K-мониторы с прямыми проверенными карточками в РФ (2026)",
            "Топ-25 4K UHD (3840×2160) мониторов 2024–2026 для игр, консолей и работы с прямыми проверенными карточками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if "3840" in str(r.get("res") or "") and int(r.get("year") or 0) >= 2024 and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-qhd",
            "QHD-мониторы (2560×1440) с прямыми проверенными карточками в РФ (2026)",
            "Топ-25 актуальных QHD 2K мониторов (QD-OLED, WOLED, Fast IPS и Mini-LED) с прямыми ссылками на карточки магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if "2560" in str(r.get("res") or "") and int(r.get("year") or 0) >= 2024 and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-ultrawide",
            "Ultrawide мониторы (21:9 и 32:9) с прямыми карточками в РФ (2026)",
            "Топ-25 сверхшироких мониторов 34″–49″ (3440×1440, 5120×1440, 5120×2160) с проверенными прямыми карточками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if ("3440" in str(r.get("res") or "") or "5120" in str(r.get("res") or "")) and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-usbc",
            "Мониторы с USB-C / Thunderbolt и прямыми карточками в РФ (2026)",
            "Топ-25 рабочих и универсальных мониторов 2024–2026 с подключением по USB-C / Thunderbolt и прямыми ссылками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if int(r.get("year") or 0) >= 2024 and re.search(r"(usb-c|type-c|thunderbolt)", str(r.get("ports") or ""), re.I) and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-240hz",
            "Мониторы 240–540 Гц с прямыми проверенными карточками в РФ (2026)",
            "Топ-25 высокогерцовых игровых мониторов (OLED, Fast IPS, Fast TN) от 240 Гц с прямыми ссылками на карточки магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if int(r.get("max_hz") or 0) >= 240 and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-ips-black",
            "Мониторы IPS Black (2000:1–3000:1) с прямыми карточками в РФ (2026)",
            "Подборка рабочих и дизайнерских мониторов IPS Black (Dell UltraSharp, LG, HP) с повышенным контрастом и прямыми ссылками РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if "ips" in str(r.get("ptype") or "").lower() and ("ips black" in (str(r.get("ptype") or "") + " " + str(r.get("pmodel") or "") + " " + str(r.get("panel_gen") or "")).lower() or (isinstance(r.get("cr"), (int, float)) and r["cr"] >= 2000)) and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-kvm",
            "Мониторы со встроенным KVM-переключателем и прямыми карточками РФ (2026)",
            "Топ-25 мониторов с аппаратным KVM-хабом для переключения между ПК и ноутбуком и проверенными прямыми карточками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if bool(r.get("has_kvm")) and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-32-4k",
            "32-дюймовые 4K-мониторы с прямыми проверенными карточками в РФ (2026)",
            "Топ-25 32″ 4K UHD мониторов (QD-OLED, WOLED, Mini-LED, IPS Black) с прямыми ссылками на карточки магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if 31.0 <= float(r.get("diag") or 0) <= 32.5 and "3840" in str(r.get("res") or "") and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-27-qhd",
            "27-дюймовые QHD-мониторы с прямыми проверенными карточками в РФ (2026)",
            "Топ-25 популярных 27″ 2560×1440 мониторов (QD-OLED, WOLED, Mini-LED, Fast IPS) с прямыми карточками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if 26.0 <= float(r.get("diag") or 0) <= 27.5 and "2560" in str(r.get("res") or "") and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-speakers",
            "Мониторы со встроенными динамиками и прямыми карточками РФ (2026)",
            "Подборка игровых и рабочих мониторов 2024–2026 со встроенной акустикой и проверенными прямыми ссылками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if bool(r.get("has_spk")) and int(r.get("year") or 0) >= 2024 and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-34-ultrawide",
            "34-дюймовые Ultrawide 21:9 мониторы с прямыми карточками РФ (2026)",
            "Топ-25 ультрашироких 34″ (3440×1440) мониторов OLED, Mini-LED, IPS и VA с проверенными прямыми ссылками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if 33.5 <= float(r.get("diag") or 0) <= 35.0 and ("3440" in str(r.get("res") or "") or "21:9" in str(r.get("aspect") or "")) and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-5k",
            "5K и 5K2K мониторы с прямыми проверенными карточками РФ (2026)",
            "Подборка мониторов сверхвысокого разрешения 5120×2880, 5120×2160 и 5120×1440 с прямыми ссылками на карточки магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if ("5120" in str(r.get("res") or "") or "5k" in str(r.get("res") or "").lower()) and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-hdr1000",
            "HDR1000+ мониторы (1000+ нит) с прямыми карточками РФ (2026)",
            "Топ-25 ярких мониторов OLED и Mini-LED с пиковой яркостью от 1000 нит и проверенными прямыми ссылками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if (lambda m_h: int(m_h.group(0)) >= 1000 if m_h else False)(re.search(r"\d+", str(r.get("hdr") or ""))) and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-white",
            "Белые мониторы с прямыми проверенными карточками РФ (2026)",
            "Подборка белых и серебристых игровых и рабочих мониторов с проверенными прямыми ссылками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if any(w in (str(r.get("model") or "") + " " + str(r.get("comm") or "")).lower() for w in ("white", "бел", "-w", "ice", "snow")) and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-glossy-oled",
            "Глянцевые OLED-мониторы (Glossy / Semi-Gloss) с прямыми карточками РФ (2026)",
            "Топ-25 глянцевых QD-OLED и WOLED мониторов с максимальной чёткостью и прямыми ссылками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if "oled" in str(r.get("ptype") or "").lower() and any(g in str(r.get("coat") or "").lower() for g in ("глянц", "glossy", "semi-gloss")) and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-esports-360hz",
            "Киберспортивные мониторы 360–540 Гц с прямыми карточками РФ (2026)",
            "Топ-25 сверхбыстрых мониторов 360 Гц, 480 Гц и 540 Гц (QD-OLED, WOLED, Fast IPS, TN) с прямыми карточками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if int(r.get("max_hz") or 0) >= 360 and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-dp21",
            "Мониторы с DisplayPort 2.1 и прямыми проверенными карточками РФ (2026)",
            "Топ-25 мониторов с интерфейсом DisplayPort 2.1 (UHBR13.5 / UHBR20) без DSC и прямыми ссылками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if ("dp 2.1" in str(r.get("ports") or "").lower() or "displayport 2.1" in str(r.get("ports") or "").lower()) and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-tandem-oled",
            "Tandem OLED мониторы (4-го поколения) с прямыми карточками РФ (2026)",
            "Подборка новейших мониторов Primary RGB Tandem WOLED и 5-Layer Tandem QD-OLED с прямыми ссылками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if "tandem" in (str(r.get("ptype") or "") + " " + str(r.get("panel_gen") or "") + " " + str(r.get("pmodel") or "")).lower() and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-dual-mode",
            "Dual-Mode мониторы (4K / FHD 320–480 Гц) с прямыми карточками РФ (2026)",
            "Подборка двухрежимных мониторов (Dual-Mode 4K + FHD 320–480 Гц) с проверенными прямыми ссылками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if ("dual-mode" in (str(r.get("res") or "") + " " + str(r.get("comm") or "") + " " + str(r.get("ptype") or "")).lower() or "dual mode" in str(r.get("comm") or "").lower()) and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-matte-oled",
            "Матовые OLED-мониторы (Anti-Glare) с прямыми карточками РФ (2026)",
            "Топ-25 матовых QD-OLED и WOLED мониторов для ярких комнат без бликов с проверенными прямыми ссылками РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if "oled" in str(r.get("ptype") or "").lower() and any(k in str(r.get("coat") or "").lower() for k in ("мат", "matte", "anti-glare")) and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-curved",
            "Изогнутые мониторы (Curved 800R–1800R) с прямыми карточками РФ (2026)",
            "Топ-25 изогнутых мониторов OLED, Mini-LED и VA (27″–49″) с проверенными прямыми ссылками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if any(k in (str(r.get("ptype") or "") + " " + str(r.get("comm") or "") + " " + str(r.get("model") or "")).lower() for k in ("curved", "изогнут", "1000r", "1500r", "1800r", "800r")) and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-ps5-pro",
            "Мониторы для PS5 Pro / Xbox (HDMI 2.1, 120+ Гц) с прямыми карточками РФ (2026)",
            "Топ-25 консольных мониторов с HDMI 2.1, VRR и 120–240 Гц с проверенными прямыми ссылками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if "hdmi 2.1" in str(r.get("ports") or "").lower() and int(r.get("max_hz") or 0) >= 120 and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-portable",
            "Портативные мониторы (USB-C, 13″–18″) с прямыми карточками РФ (2026)",
            "Подборка портативных мониторов для ноутбуков и консолей с проверенными прямыми ссылками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if (float(r.get("diag") or 99) <= 18.5 or "портатив" in str(r.get("use") or "").lower() or "portable" in str(r.get("model") or "").lower()) and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-color-pro",
            "Профессиональные мониторы для цветокоррекции и дизайна с прямыми карточками РФ (2026)",
            "Топ-25 мониторов ProArt, UltraSharp, BenQ PD/SW и студийных OLED/IPS с прямыми ссылками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if any(k in (str(r.get("use") or "") + " " + str(r.get("model") or "") + " " + str(r.get("comm") or "")).lower() for k in ("proart", "ultrasharp", "color", "цветокор", "дизайн", "фото", "pd27", "pd32", "sw27")) and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-eye-care",
            "Мониторы для глаз и работы с текстом (Eye-Care / Flicker-Free) с прямыми карточками РФ (2026)",
            "Топ-25 комфортных мониторов для долгой работы, чтения и программирования с проверенными прямыми ссылками РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if any(k in (str(r.get("comm") or "") + " " + str(r.get("use") or "") + " " + str(r.get("model") or "")).lower() for k in ("eye-care", "flicker", "комфорт", "глаз", "офис", "текст", "код", "e-ink")) and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-24-fhd",
            "24-дюймовые Full HD мониторы (100–360 Гц) с прямыми карточками РФ (2026)",
            "Топ-25 популярных 23.8″–24.5″ FHD мониторов для дома, офиса и киберспорта с проверенными прямыми ссылками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if 23.0 <= float(r.get("diag") or 0) <= 25.0 and "1920" in str(r.get("res") or "") and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-27-4k",
            "27-дюймовые 4K UHD мониторы (HiDPI 163 PPI) с прямыми карточками РФ (2026)",
            "Топ-25 сверхчётких 27″ 4K мониторов (QD-OLED, Mini-LED, IPS Black) для текста, Mac и игр с прямыми карточками РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if 26.0 <= float(r.get("diag") or 0) <= 28.5 and "3840" in str(r.get("res") or "") and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-32-qhd",
            "32-дюймовые QHD мониторы (2560×1440) с прямыми карточками РФ (2026)",
            "Топ-25 крупных 31.5″–32″ QHD мониторов для игр и работы с проверенными прямыми ссылками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if 31.0 <= float(r.get("diag") or 0) <= 32.5 and "2560" in str(r.get("res") or "") and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-miniled-4k",
            "4K Mini-LED мониторы (HDR 1000+ и локальное затемнение) с прямыми карточками РФ (2026)",
            "Топ-25 ярких 4K UHD Mini-LED мониторов для HDR-игр, фильмов и монтажа с проверенными прямыми ссылками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if ("mini" in str(r.get("ptype") or "").lower() or "mini" in str(r.get("panel") or "").lower() or bool(r.get("has_ld"))) and "3840" in str(r.get("res") or "") and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-oled-27",
            "27-дюймовые OLED мониторы (QD-OLED и WOLED 240–500 Гц) с прямыми карточками РФ (2026)",
            "Топ-25 26.5″–27″ OLED мониторов QHD и 4K с мгновенным откликом 0.03 мс и проверенными прямыми ссылками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if "oled" in (str(r.get("ptype") or "") + " " + str(r.get("panel") or "")).lower() and 26.0 <= float(r.get("diag") or 0) <= 28.0 and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-oled-32",
            "32-дюймовые 4K OLED мониторы (QD-OLED и WOLED 165–240 Гц) с прямыми карточками РФ (2026)",
            "Топ-25 флагманских 31.5″–32″ OLED мониторов для игр, консолей и графики с проверенными прямыми ссылками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if "oled" in (str(r.get("ptype") or "") + " " + str(r.get("panel") or "")).lower() and 31.0 <= float(r.get("diag") or 0) <= 32.5 and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-ultrawide-34",
            "Ультраширокие мониторы 21:9 и 32:9 (34″–49″) с прямыми карточками РФ (2026)",
            "Топ-25 ультрашироких мониторов UWQHD и DQHD для многозадачности, монтажа и игр с проверенными прямыми ссылками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if any(x in str(r.get("res") or "").lower() for x in ("3440", "3840x1600", "5120x1440", "5120x2160", "2560x1080")) and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-180hz-qhd",
            "Игровые QHD мониторы 180–500 Гц (2560×1440) с прямыми карточками РФ (2026)",
            "Топ-25 быстрых QHD мониторов от 180 Гц (IPS, Mini-LED, OLED) с проверенными прямыми ссылками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if "2560" in str(r.get("res") or "") and int(r.get("max_hz") or 0) >= 180 and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-usbc-90w",
            "Мониторы с USB-C Power Delivery 90–140 Вт и прямыми карточками РФ (2026)",
            "Топ-25 мониторов с мощной зарядкой ноутбука по одному кабелю USB-C (90W–140W) и проверенными прямыми ссылками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if re.search(r'(?:90|95|96|98|100|120|140)\s*w', str(r.get("ports") or ""), re.I) and re.search(r'usb-c|type-c|thunderbolt', str(r.get("ports") or ""), re.I) and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-pivot-ergo",
            "Эргономичные мониторы с Pivot (портретный поворот 90°) и прямыми карточками РФ (2026)",
            "Топ-25 мониторов с регулировкой высоты и портретным режимом Pivot для кода, документов и работы с проверенными ссылками РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if re.search(r"pivot|портрет|поворот\s*на\s*90", str(r.get("ergo") or ""), re.I) and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-100hz-office",
            "Офисные и домашние мониторы 100–144 Гц с защитой зрения и прямыми карточками РФ (2026)",
            "Топ-25 плавных 100–144 Гц мониторов для комфортной работы с текстом и дома с проверенными прямыми ссылками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if 100 <= int(r.get("max_hz") or 0) <= 144 and re.search(r"офис|дом|работа|eye-care", str(r.get("use") or ""), re.I) and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-360hz-esports",
            "Киберспортивные мониторы 360–610 Гц с прямыми карточками РФ (2026)",
            "Топ-25 сверхбыстрых киберспортивных мониторов 360 Гц, 480 Гц, 500 Гц и 610 Гц с проверенными прямыми ссылками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if int(r.get("max_hz") or 0) >= 360 and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-macbook-hidpi",
            "HiDPI мониторы 4K / 5K с USB-C для MacBook и прямыми карточками РФ (2026)",
            "Топ-25 чётких 4K и 5K мониторов с подключением и зарядкой по USB-C для macOS с проверенными прямыми ссылками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if ("3840" in str(r.get("res") or "") or "5120" in str(r.get("res") or "")) and re.search(r"usb-c|type-c|thunderbolt", str(r.get("ports") or ""), re.I) and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-240hz-oled",
            "OLED мониторы 240–500 Гц (QD-OLED и WOLED) с прямыми карточками РФ (2026)",
            "Топ-25 высокогерцовых OLED мониторов от 240 Гц с откликом 0.03 мс и проверенными прямыми ссылками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if "oled" in (str(r.get("ptype") or "") + " " + str(r.get("panel") or "")).lower() and int(r.get("max_hz") or 0) >= 240 and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-budget-fhd",
            "Доступные Full HD мониторы 100–200 Гц (24″–27″) с прямыми карточками РФ (2026)",
            "Топ-25 популярных FHD IPS/VA мониторов 100–200 Гц для дома, учёбы и игр с проверенными прямыми ссылками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if "1920" in str(r.get("res") or "") and 100 <= int(r.get("max_hz") or 0) <= 200 and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-32-4k-ips",
            "Мониторы 32″ 4K IPS с прямыми карточками магазинов РФ (2026)",
            "Топ-25 31.5–32″ 4K UHD IPS мониторов для работы, цвета и универсальных игр с проверенными прямыми ссылками РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if 31.0 <= float(r.get("diag_num") or 0) <= 32.5 and "3840" in str(r.get("res") or "") and "ips" in str(r.get("panel") or "").lower() and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-27-qhd-ips",
            "Мониторы 27″ QHD IPS 144–240 Гц с прямыми карточками РФ (2026)",
            "Топ-25 золотого стандарта 27″ 2560×1440 Fast IPS / IPS 144–240 Гц с проверенными прямыми ссылками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if 26.5 <= float(r.get("diag_num") or 0) <= 27.5 and "2560" in str(r.get("res") or "") and "ips" in str(r.get("panel") or "").lower() and 144 <= int(r.get("max_hz") or 0) <= 240 and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-white-setup",
            "Белые и серебристые мониторы с прямыми карточками РФ (2026)",
            "Топ-25 мониторов в белом или серебристом корпусе для светлых рабочих и игровых сетапов с проверенными ссылками РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if any(w in (str(r.get("model") or "") + " " + str(r.get("ergo") or "") + " " + str(r.get("comm") or "") + " " + str(r.get("use") or "")).lower() for w in ("white", "белый", "белом", "бел.", "silver", "серебр")) and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-34-oled-uw",
            "Широкоформатные 34″ OLED мониторы (3440×1440) с прямыми карточками РФ (2026)",
            "Топ-25 сверхшироких 34″ UWQHD QD-OLED и WOLED мониторов 21:9 с проверенными прямыми ссылками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if 33.5 <= float(r.get("diag_num") or 0) <= 35.0 and "oled" in (str(r.get("panel") or "") + " " + str(r.get("ptype") or "")).lower() and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-240hz-ips",
            "Игровые IPS мониторы 240 Гц+ с прямыми карточками РФ (2026)",
            "Топ-25 быстрых Fast IPS / IPS мониторов с частотой 240 Гц и выше для киберспорта и динамичных игр с прямыми ссылками РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if "ips" in str(r.get("panel") or "").lower() and "oled" not in str(r.get("panel") or "").lower() and int(r.get("max_hz") or 0) >= 240 and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-miniled-qhd",
            "Mini-LED QHD мониторы (27″–32″) с прямыми карточками РФ (2026)",
            "Топ-25 QHD мониторов с локальным затемнением Mini-LED для HDR-игр и фильмов с проверенными прямыми ссылками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if "2560" in str(r.get("res") or "") and any(k in (str(r.get("panel") or "") + " " + str(r.get("ptype") or "") + " " + str(r.get("use") or "")).lower() for k in ("mini-led", "miniled", "mini led", "fald")) and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-49-dqhd",
            "Сверхширокие 49″ DQHD мониторы (5120×1440) с прямыми карточками РФ (2026)",
            "Топ-25 мониторов формата 32:9 (49″ 5120×1440) OLED и VA для симуляторов, работы и игр с проверенными ссылками РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if float(r.get("diag_num") or 0) >= 48.0 and "5120" in str(r.get("res") or "") and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-4k-120hz-plus",
            "Игровые 4K мониторы 120 Гц+ с прямыми карточками РФ (2026)",
            "Топ-25 4K UHD (3840×2160) мониторов с частотой 120 Гц и выше для ПК и консолей с проверенными прямыми ссылками РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if "3840" in str(r.get("res") or "") and int(r.get("max_hz") or 0) >= 120 and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-usbc-kvm",
            "Мониторы с USB-C и KVM для работы и двух ПК с прямыми карточками РФ (2026)",
            "Топ-25 рабочих и универсальных мониторов с USB-C и встроенным KVM-переключателем с проверенными прямыми ссылками РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if "usb-c" in (str(r.get("ports") or "") + " " + str(r.get("comm") or "") + " " + str(r.get("use") or "")).lower() and "kvm" in (str(r.get("ports") or "") + " " + str(r.get("comm") or "") + " " + str(r.get("use") or "")).lower() and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-27-4k-60hz",
            "Мониторы 27″ 4K 60 Гц для работы, текста и MacBook с прямыми карточками РФ (2026)",
            "Топ-25 чётких 27″ 4K UHD (163 PPI) мониторов 60 Гц для офиса, кода и работы с цветом с проверенными ссылками РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if 26.5 <= float(r.get("diag_num") or 0) <= 27.5 and "3840" in str(r.get("res") or "") and int(r.get("max_hz") or 0) <= 75 and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-oled-glossy",
            "Глянцевые OLED мониторы (Glossy QD-OLED / WOLED) с прямыми карточками РФ (2026)",
            "Топ-25 OLED мониторов с глянцевым покрытием для максимальной контрастности и глубины чёрного с проверенными ссылками РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if "oled" in (str(r.get("panel") or "") + " " + str(r.get("ptype") or "")).lower() and any(w in (str(r.get("coat") or "") + " " + str(r.get("panel") or "") + " " + str(r.get("use") or "")).lower() for w in ("glossy", "глянц", "semi-gloss")) and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-va-curved-180hz",
            "Изогнутые VA мониторы 165–240 Гц с прямыми карточками РФ (2026)",
            "Топ-25 контрастных изогнутых VA мониторов 165–240 Гц для тёмных комнат и погружения в игры с проверенными ссылками РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if "va" in str(r.get("panel") or "").lower() and "изогн" in (str(r.get("ergo") or "") + " " + str(r.get("use") or "") + " " + str(r.get("panel") or "")).lower() and int(r.get("max_hz") or 0) >= 165 and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-24-fhd-ips",
            "Мониторы 24″ Full HD IPS с прямыми карточками РФ (2026)",
            "Топ-25 популярных 23.8–24.5″ FHD IPS мониторов для игр, офиса и учёбы с проверенными прямыми ссылками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if 23.5 <= float(r.get("diag_num") or 0) <= 25.0 and "1920" in str(r.get("res") or "") and "ips" in str(r.get("panel") or "").lower() and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-32-qhd-165hz",
            "Мониторы 32″ QHD 165–240 Гц с прямыми карточками РФ (2026)",
            "Топ-25 крупных 31.5–32″ QHD (2560×1440) игровых мониторов 165–240 Гц с проверенными прямыми ссылками РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if 31.0 <= float(r.get("diag_num") or 0) <= 32.5 and "2560" in str(r.get("res") or "") and int(r.get("max_hz") or 0) >= 165 and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-hdr1000-miniled",
            "Mini-LED мониторы с яркостью HDR 1000+ нит и прямыми карточками РФ (2026)",
            "Топ-25 Mini-LED мониторов с пиковой яркостью 1000+ нит для настоящего HDR с проверенными прямыми ссылками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if any(k in (str(r.get("panel") or "") + " " + str(r.get("ptype") or "") + " " + str(r.get("use") or "")).lower() for k in ("mini-led", "miniled", "mini led", "fald")) and int((re.search(r"\d+", str(r.get("hdr") or "")) or [0])[0]) >= 1000 and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-27-oled-240hz",
            "27″ OLED мониторы 240+ Гц с прямыми карточками РФ (2026)",
            "Топ-25 игровых 26.5–27″ OLED / QD-OLED мониторов с частотой 240 Гц и выше и проверенными прямыми ссылками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if 26.0 <= float(str(r.get("diag_num") if r.get("diag_num") is not None else (r.get("diag") or 0)).replace(",", ".") or 0) <= 27.6 and "oled" in str(r.get("ptype") or "").lower() and int(r.get("max_hz") or 0) >= 240 and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-34-va-165hz",
            "34″ ультраширокие VA мониторы 165+ Гц с прямыми карточками РФ (2026)",
            "Топ-25 ультрашироких 34″ VA мониторов с частотой 165 Гц и выше и проверенными прямыми ссылками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if 33.5 <= float(str(r.get("diag_num") if r.get("diag_num") is not None else (r.get("diag") or 0)).replace(",", ".") or 0) <= 35.0 and "va" in str(r.get("ptype") or "").lower() and int(r.get("max_hz") or 0) >= 165 and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-usb-c-65w",
            "Мониторы с USB-C Power Delivery 65 Вт+ и прямыми карточками РФ (2026)",
            "Топ-25 мониторов с USB-C и зарядкой ноутбука 65–100 Вт+ (PD) с проверенными прямыми ссылками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if any(k in (str(r.get("ports") or "") + " " + str(r.get("use") or "") + " " + str(r.get("extra") or "")).lower() for k in ("65w", "65 вт", "90w", "90 вт", "96w", "96 вт", "100w", "pd 65", "pd 90")) and "usb-c" in (str(r.get("ports") or "") + " " + str(r.get("use") or "") + " " + str(r.get("extra") or "")).lower() and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "tests",
            "Онлайн-тест монитора на битые пиксели, засветы, UFO и HDR (26 HiDPI-стендов)",
            "Бесплатный офлайн-набор из 26 HiDPI-тестов для проверки монитора в ПВЗ и дома: битые пиксели, IPS Glow, 9-зонный тинт, UFO Ghosting, VRR Flicker и резкость 1:1.",
            f"{base_url}/#tab=tests",
            [],
        ),
    ]

    seo_root = os.path.join(out_dir, "seo")
    os.makedirs(seo_root, exist_ok=True)
    today = datetime.date.today().isoformat()
    sitemap_urls = [(f"{base_url}/", "1.0")]

    seo_nav_links = " • ".join(
        f"<a href='{base_url}/seo/{sl}/'>{_html.escape(sl)}</a>" for sl, *_ in pages
    )
    for slug, title, desc, cta_url, items in pages:
        pdir = os.path.join(seo_root, slug)
        os.makedirs(pdir, exist_ok=True)
        canon = f"{base_url}/seo/{slug}/"
        sitemap_urls.append((canon, "0.85"))
        if items:
            trs = []
            for idx, r in enumerate(items, 1):
                nm = _html.escape(f"{r.get('brand', '')} {r.get('model', '')}".strip())
                spec = _html.escape(f"{r.get('diag', '')}″ • {r.get('res', '')} • {r.get('hz', '')} Гц")
                pan = _html.escape(str(r.get("ptype") or ""))
                _vpr = int(r.get("price_verified_rub") or 0)
                _vpdt = str(r.get("price_checked_at") or "")
                _vpdt_fmt = ".".join(_vpdt.split("-")[::-1]) if len(_vpdt) == 10 and "-" in _vpdt else _vpdt
                _vpst = _html.escape(str(r.get("price_store") or "РФ"))
                pr = (f"{_vpr:,}".replace(",", " ") + f" ₽ ({_vpst}{(' • ' + _vpdt_fmt) if _vpdt_fmt else ''})") if _vpr > 0 else ((f"{int(r.get('hand') or 0):,}".replace(",", " ") + " ₽") if int(r.get('hand') or 0) > 0 else "Уточняется")
                tier = _html.escape(str(r.get("tier") or ""))
                mdl_link = f"{base_url}/#model={r.get('id')}"
                direct_btns = []
                for s in (r.get("stores") or []):
                    if isinstance(s, dict) and any(p in str(s.get("url", "")) for p in ("/product/", "/card/", "/catalogue/")):
                        snm = _html.escape(str(s.get("name") or "Магазин").replace("🛒 ", ""))
                        surl = _html.escape(str(s.get("url") or ""))
                        direct_btns.append(f"<a href='{surl}' target='_blank' rel='noopener' style='display:inline-block;padding:2px 7px;border-radius:6px;border:1px solid var(--ui-border);margin:1px 3px 1px 0;font-size:12px;'>{snm}</a>")
                rev_u = str(r.get("rev_url") or "").strip()
                if rev_u.startswith("http"):
                    direct_btns.append(f"<a href='{_html.escape(rev_u)}' target='_blank' rel='noopener' style='display:inline-block;padding:2px 7px;border-radius:6px;border:1px solid var(--ui-border);margin:1px 3px 1px 0;font-size:12px;'>Обзор</a>")
                st_cell = "".join(direct_btns[:4]) if direct_btns else f"<a href='{mdl_link}' style='font-size:12px;'>Паспорт →</a>"
                trs.append(
                    f"<tr><td>{idx}</td><td><a href='{mdl_link}'><strong>{nm}</strong></a></td>"
                    f"<td>{tier}</td><td>{spec}</td><td>{pan}</td><td><strong>{pr}</strong></td><td>{st_cell}</td></tr>"
                )
            rows_html = (
                "<div class='tbl-wrap'><table><thead><tr><th>#</th><th>Модель</th><th>Тир</th>"
                "<th>Экран</th><th>Матрица</th><th>Цена</th><th>Магазины РФ</th></tr></thead><tbody>"
                + "".join(trs) + "</tbody></table></div>"
            )
        else:
            rows_html = (
                "<div class='grid'>"
                "<div class='card'><h3>1. Приёмка в ПВЗ (1–5)</h3><p>Битые пиксели, 5% серый OLED, IPS Glow vs Bleed, 9-зонный тинт 6500K, сетка A1–H6 и тест звука L/R.</p></div>"
                "<div class='card'><h3>2. Отклик, Гц и VRR (6–14)</h3><p>UFO Ghosting / Overdrive, сравнение 60–240+ Гц, VRR Flicker, BFI/DyAc строб, инверсия пикселей и DSC-секундомер.</p></div>"
                "<div class='card'><h3>3. OLED, HDR и цвет (15–20)</h3><p>FALD Blooming, 1–15% Grey Banding, реальный HDR (APL 2–100%), 10-битные градиенты и Wide-Gamut P3 / sRGB Clamp.</p></div>"
                "<div class='card'><h3>4. Резкость и шрифты (21–26)</h3><p>Сетка 1:1 и Звезда Сименса, микроскоп субпикселей, Chroma 4:4:4, чтение кода IDE/Excel и экранная линейка.</p></div>"
                "</div>"
            )

        ld_items = [
            {
                "@type": "ListItem",
                "position": idx,
                "name": f"{r.get('brand', '')} {r.get('model', '')}".strip(),
                "url": f"{base_url}/#model={r.get('id')}",
            }
            for idx, r in enumerate(items[:15], 1)
        ]
        ld_json_str = json.dumps(
            {
                "@context": "https://schema.org",
                "@type": "ItemList" if ld_items else "WebPage",
                "name": title,
                "url": canon,
                "description": desc,
                **({"numberOfItems": len(ld_items), "itemListElement": ld_items} if ld_items else {}),
            },
            ensure_ascii=False,
            separators=(",", ":"),
        )
        page_html = f"""<!DOCTYPE html>
<html lang="ru">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <meta name="theme-color" content="#f3f3f3" />
  <title>{_html.escape(title)} | monitor_full_database</title>
  <meta name="description" content="{_html.escape(desc)}" />
  <meta name="yandex-distribution-verification" content="xkr6xrfzbxub7md6" />
  <link rel="canonical" href="{canon}" />
  <meta property="og:type" content="website" />
  <meta property="og:title" content="{_html.escape(title)} | monitor_full_database" />
  <meta property="og:description" content="{_html.escape(desc)}" />
  <meta property="og:url" content="{canon}" />
  <meta property="og:image" content="{base_url}/og-cover.png" />
  <script type="application/ld+json">{ld_json_str}</script>
  <link rel="icon" type="image/svg+xml" href="{base_url}/favicon.svg?v=3" />
  <link rel="icon" type="image/x-icon" sizes="32x32" href="{base_url}/favicon.ico?v=3" />
  <link rel="shortcut icon" href="{base_url}/favicon.ico?v=3" />
  <style>:root{{color-scheme:light;--ui-bg:#f3f3f3;--ui-card:#ffffff;--ui-text:#1b1b1b;--ui-muted:#5d5d5d;--ui-border:rgba(0,0,0,.08);--ui-border-strong:rgba(0,0,0,.16);--ui-accent:#005fb8;--ui-header:rgba(243,243,243,.90);--ui-radius-sm:4px;--ui-radius-md:6px;--ui-radius-lg:8px;--ui-shadow-sm:0 2px 4px rgba(0,0,0,.04);--ui-shadow-md:0 8px 16px rgba(0,0,0,.14);--ui-transition:120ms ease;--ui-badge-bg:rgba(0,0,0,.045);--ui-badge-text:var(--ui-text);--ui-surface-subtle:rgba(0,0,0,.025)}}table,td,th{{font-variant-numeric:tabular-nums}}tbody tr:hover{{background:var(--ui-surface-subtle)}}h1,h2,h3{{letter-spacing:-0.01em;line-height:1.3}}a{{text-underline-offset:3px}}.winui-skip-link{{position:fixed;left:12px;top:-60px;z-index:9999;padding:8px 14px;border-radius:var(--ui-radius-md);background:var(--ui-accent);color:#fff;font-size:13px;font-weight:600;text-decoration:none}}.winui-skip-link:focus{{top:12px}}html{{scrollbar-width:thin;scrollbar-color:var(--ui-border-strong) transparent}}footer a{{color:var(--ui-accent)}}footer a:hover{{text-decoration:underline}}body.dark{{--ui-border-strong:rgba(255,255,255,.18);--ui-surface-subtle:rgba(255,255,255,.03);--ui-badge-bg:rgba(255,255,255,.06);--ui-badge-text:var(--ui-text);scrollbar-color:rgba(255,255,255,.22) transparent;--ui-shadow-sm:0 2px 6px rgba(0,0,0,.24);--ui-shadow-md:0 8px 20px rgba(0,0,0,.42)}}button:disabled{{opacity:.45;cursor:not-allowed}}button:active:not(:disabled){{transform:scale(.98)}}@media(prefers-reduced-motion:reduce){{button:active:not(:disabled){{transform:none}}}}footer{{margin-top:28px;padding-top:16px;border-top:1px solid var(--ui-border);font-size:12.5px;line-height:1.55;color:var(--ui-muted)}}@media(max-width:640px){{.seo-bar{{padding:0 12px}}main{{padding:16px 12px 32px}}}}body.dark{{color-scheme:dark;--ui-bg:#202020;--ui-card:#2c2c2c;--ui-text:#f3f3f3;--ui-muted:#a6a6a6;--ui-border:rgba(255,255,255,.09);--ui-accent:#60cdff;--ui-header:rgba(32,32,32,.90)}}::selection{{background:rgba(0,95,184,.22)}}body.dark ::selection{{background:rgba(96,205,255,.26)}}*{{box-sizing:border-box}}*:focus-visible{{outline:2px solid var(--ui-accent);outline-offset:2px}}body{{margin:0;accent-color:var(--ui-accent);font-family:'Segoe UI Variable','Segoe UI',system-ui,-apple-system,sans-serif;background:var(--ui-bg);color:var(--ui-text);line-height:1.5;transition:background .15s,color .15s}}.seo-bar{{position:sticky;top:0;z-index:20;min-height:56px;background:var(--ui-header);backdrop-filter:blur(18px);border-bottom:1px solid var(--ui-border);padding:8px 20px;display:flex;align-items:center;justify-content:space-between;gap:12px}}.seo-bar a{{font-weight:700;color:var(--ui-text);text-decoration:none;font-size:15px}}.seo-theme-btn{{background:var(--ui-card);color:var(--ui-text);border:1px solid var(--ui-border);border-radius:6px;padding:5px 10px;font-size:12px;font-weight:600;cursor:pointer}}.wrap{{max-width:1120px;margin:0 auto;padding:24px 20px 44px}}a{{color:var(--ui-accent);text-decoration:none}}a:hover{{text-decoration:underline}}.hero{{background:var(--ui-card);border:1px solid var(--ui-border);border-radius:12px;padding:24px;margin-bottom:18px;box-shadow:0 2px 8px rgba(0,0,0,.04)}}h1{{margin:0 0 8px;font-size:24px;line-height:1.25}}p{{margin:0 0 14px;color:var(--ui-muted);font-size:14px}}.cta{{display:inline-block;background:var(--ui-accent);color:#fff;padding:9px 16px;border-radius:6px;font-weight:600;font-size:13px}}body.dark .cta{{color:#1b1b1b}}.tbl-wrap{{background:var(--ui-card);border:1px solid var(--ui-border);border-radius:12px;overflow-x:auto}}table{{width:100%;border-collapse:collapse;font-size:13px}}th,td{{padding:10px 12px;border-bottom:1px solid var(--ui-border);text-align:left}}th{{background:var(--ui-surface-subtle);font-size:12px;color:var(--ui-muted);font-variant-numeric:tabular-nums}}.badge{{background:var(--ui-badge-bg);color:var(--ui-badge-text);border:1px solid var(--ui-border);border-radius:var(--ui-radius-sm);padding:2px 7px;font-size:11px;font-weight:600}}.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:12px}}.card{{background:var(--ui-card);border:1px solid var(--ui-border);border-radius:10px;padding:16px}}.card h3{{margin:0 0 6px;font-size:15px}}footer{{margin-top:24px;font-size:12px;color:var(--ui-muted);border-top:1px solid var(--ui-border);padding-top:14px}}.seo-bar{{position:sticky;top:0;z-index:40;background:var(--ui-header);backdrop-filter:blur(20px) saturate(160%);-webkit-backdrop-filter:blur(20px) saturate(160%);border-bottom:1px solid var(--ui-border)}}@media (max-width: 640px){{.wrap{{padding:16px 12px 36px}}.btn,.cta,button{{min-height:36px}}}}@media print{{.seo-bar,.cta,nav{{display:none!important}}body{{background:#fff!important;color:#000!important}}}}</style>
</head>
<body>
  <a class="winui-skip-link" href="#mainContent">Перейти к содержимому</a>
  <header class="seo-bar">
    <a href="https://tapocket.github.io/" style="display:inline-flex;align-items:center;gap:9px;"><span style="width:26px;height:26px;border-radius:6px;background:var(--ui-accent);color:#fff;display:inline-flex;align-items:center;justify-content:center;"><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="12" rx="2"/><path d="M8 20h8M12 16v4"/></svg></span><span>monitor_full_database</span></a>
    <div style="display:flex;align-items:center;gap:12px;">
      <a href="{cta_url}" style="font-size:13px;color:var(--ui-accent);font-weight:600;">Открыть интерактивный портал →</a>
      <button id="seoThemeBtn" class="seo-theme-btn" type="button" aria-label="Переключить тему">🌙 Тема</button>
    </div>
  </header>
  <main class="wrap">
    <section class="hero">
      <h1>{_html.escape(title)}</h1>
      <p>{_html.escape(desc)}</p>
      <a class="cta" href="{cta_url}">Открыть полную интерактивную выборку →</a>
    </section>
    {rows_html}
    <nav style="margin-top:24px;font-size:12.5px;color:var(--ui-muted);"><strong>Другие подборки:</strong> {seo_nav_links}</nav>
    <footer>
      Источники: <a href="https://docs.google.com/spreadsheets/d/1wTcNBG28l6VL7BXuO_vIlj0ncRNvrCEExy-iGrNFARU/edit?gid=830910660#gid=830910660" target="_blank" rel="noopener">Таблица «МАНИТОРЫ» (автор Гоша)</a> •
      <a href="https://www.youtube.com/@djunn/videos" target="_blank" rel="noopener">YouTube-канал «Джун»</a> •
      <a href="https://tftcentral.co.uk/category/reviews" target="_blank" rel="noopener">TFTCentral</a> •
      <a href="https://www.rtings.com/monitor" target="_blank" rel="noopener">RTINGS</a> •
      <a href="https://www.displayspecifications.com/" target="_blank" rel="noopener">DisplaySpecifications</a> •
      <a href="https://testufo.com/ghosting" target="_blank" rel="noopener">Blur Busters TestUFO</a> •
      <a href="https://vesa.org/displayport-developer/certified-components/" target="_blank" rel="noopener">VESA DisplayPort</a>
    </footer>
  </main>
  <script>
  (function(){{
    var b=document.getElementById('seoThemeBtn');
    function apply(dark){{
      document.body.classList.toggle('dark',dark);
      if(b) b.textContent=dark?'☀️ Светлая':'🌙 Тёмная';var mt=document.querySelector('meta[name="theme-color"]');if(mt)mt.setAttribute('content',dark?'#202020':'#f3f3f3');
    }}
    var saved='';
    try{{saved=localStorage.getItem('mon_db_theme')||'';}}catch(e){{}}
    var isDark=saved==='dark'||(!saved&&window.matchMedia&&window.matchMedia('(prefers-color-scheme: dark)').matches);
    apply(isDark);
    if(b) b.addEventListener('click',function(){{
      var next=!document.body.classList.contains('dark');
      apply(next);
      try{{localStorage.setItem('mon_db_theme',next?'dark':'light');}}catch(e){{}}
    }});
    window.addEventListener('storage',function(ev){{if(ev.key==='mon_db_theme')apply(ev.newValue==='dark');}});
  }})();
  </script>
</body>
</html>
"""
        with open(os.path.join(pdir, "index.html"), "w", encoding="utf-8") as fp_s:
            fp_s.write(page_html)

    sm_lines = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u, prio in sitemap_urls:
        sm_lines.append(f"  <url><loc>{u}</loc><lastmod>{today}</lastmod><changefreq>daily</changefreq><priority>{prio}</priority></url>")
    sm_lines.append("</urlset>")
    with open(os.path.join(out_dir, "sitemap.xml"), "w", encoding="utf-8") as fp_sm:
        fp_sm.write("\n".join(sm_lines))
    print(f"[SEO]  Built {len(pages)} static SEO pages in {seo_root}/ & updated sitemap.xml ({len(sitemap_urls)} URLs)")


def main():
    parser = argparse.ArgumentParser(description="Build monitor_full_database from Single Source of Truth")
    parser.add_argument("--master", default="database_master.json", help="Path to database_master.json")
    parser.add_argument("--template-xlsx", default="monitor_full_database.xlsx", help="Template XLSX with styles & ref sheets")
    parser.add_argument("--template-html", default="monitor_full_database.html", help="Template HTML portal shell")
    parser.add_argument("--outdir", default=".", help="Output directory")
    parser.add_argument("--recalc", action="store_true", help="Recalculate XLSX via headless LibreOffice")
    parser.add_argument("--verify", action="store_true", help="Run automated integrity checks")
    args = parser.parse_args()

    os.makedirs(args.outdir, exist_ok=True)
    with open(args.master, "r", encoding="utf-8") as fp:
        master = json.load(fp)

    out_csv = os.path.join(args.outdir, "monitor_full_database.csv")
    out_xlsx = os.path.join(args.outdir, "monitor_full_database.xlsx")
    out_html = os.path.join(args.outdir, "monitor_full_database.html")

    build_csv(master, out_csv)
    upgrade_xlsx(master, args.template_xlsx, out_xlsx)
    portal_master = apply_affiliates_to_copy(master)
    build_html(portal_master, args.template_html, out_html)
    build_static_api(portal_master, args.outdir)
    build_seo_landing_pages(portal_master, args.outdir)
    sync_readme_stats(portal_master, args.outdir)
    build_og_cover_png(portal_master, args.outdir)

    if args.recalc:
        recalculate_xlsx_libreoffice(out_xlsx)
    if args.verify:
        verify_outputs(master, out_csv, out_xlsx, out_html)
    print("[DONE] All targets built cleanly.")


if __name__ == "__main__":
    main()
