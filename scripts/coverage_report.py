#!/usr/bin/env python3
"""Generate data/COVERAGE_REPORT.md auditing direct RF store link coverage."""
import argparse
import datetime
import json
import os
import re
from collections import Counter

DIRECT_RF_RE = re.compile(
    r"(dns-shop\.ru/product/|citilink\.ru/product/|ozon\.ru/product/|"
    r"market\.yandex\.ru/(product|card)/|wildberries\.ru/catalog/\d+/detail|"
    r"regard\.ru/product/|onlinetrade\.ru/catalogue/.+-p\d+\.html|"
    r"mvideo\.ru/products/|eldorado\.ru/cat/detail/)",
    re.I,
)


GENERIC_CATALOG_RE = re.compile(r"(citilink\.ru/catalog/|regard\.ru/catalog/|onlinetrade\.ru/catalogue/(?!.+-p\d+\.html)|dns-shop\.ru/search/)", re.I)


def has_generic_catalog(m: dict) -> bool:
    return any(
        isinstance(s, dict) and GENERIC_CATALOG_RE.search(str(s.get("url") or ""))
        for s in (m.get("stores") or [])
    )


def has_direct_rf(m: dict) -> bool:
    return any(
        isinstance(s, dict) and DIRECT_RF_RE.search(str(s.get("url") or ""))
        for s in (m.get("stores") or [])
    )


def parse_int_first(val) -> int:
    nums = re.findall(r"\d+", str(val or ""))
    return int(nums[0]) if nums else 0


def generate_coverage_report(master_path: str, out_path: str) -> dict:
    with open(master_path, "r", encoding="utf-8") as f:
        db = json.load(f)
    cat = db.get("catalog") or []
    total = len(cat)
    direct = [m for m in cat if has_direct_rf(m)]
    oled = [m for m in cat if "oled" in str(m.get("ptype") or "").lower()]
    oled_direct = [m for m in oled if has_direct_rf(m)]
    miniled = [
        m for m in cat
        if (isinstance(m.get("zones"), (int, float)) and m["zones"] >= 300)
        or "mini-led" in str(m.get("ptype") or "").lower()
        or "miniled" in str(m.get("ptype") or "").lower()
    ]
    miniled_direct = [m for m in miniled if has_direct_rf(m)]

    brand_total = Counter(str(m.get("brand") or "Unknown") for m in cat)
    brand_direct = Counter(str(m.get("brand") or "Unknown") for m in direct)
    generic_cat = [m for m in cat if has_generic_catalog(m)]
    brand_generic = Counter(str(m.get("brand") or "Unknown") for m in generic_cat)

    missing_sa = [
        m for m in cat
        if not has_direct_rf(m) and str(m.get("tier") or "").startswith(("S", "A"))
    ]
    tier_order = {"S+": 0, "S": 1, "A+": 2, "A": 3}
    missing_sa.sort(
        key=lambda m: (
            0 if any(k in str(m.get("ptype") or "").lower() for k in ("oled", "mini-led", "miniled")) else 1,
            tier_order.get(str(m.get("tier") or "").split()[0], 9),
            -parse_int_first(m.get("year")),
            -parse_int_first(m.get("hz")),
        )
    )

    today = datetime.date.today().isoformat()
    pct = (100.0 * len(direct) / total) if total else 0.0
    oled_pct = (100.0 * len(oled_direct) / len(oled)) if oled else 0.0
    ml_pct = (100.0 * len(miniled_direct) / len(miniled)) if miniled else 0.0

    lines = [
        "# Отчёт охвата прямых карточек магазинов РФ (`COVERAGE_REPORT.md`)",
        "",
        f"Дата генерации: **{today}** • Источник: `database_master.json`",
        "",
        "## Сводка по базе",
        "",
        "| Сегмент | Всего моделей | Прямые карточки РФ | Охват |",
        "|---|---:|---:|---:|",
        f"| **Вся база** | {total} | **{len(direct)}** | **{pct:.1f}%** |",
        f"| **OLED** | {len(oled)} | **{len(oled_direct)}** | **{oled_pct:.1f}%** |",
        f"| **Mini-LED** | {len(miniled)} | **{len(miniled_direct)}** | **{ml_pct:.1f}%** |",
        f"| **С общими ссылками каталога** | {total} | **{len(generic_cat)}** | **{(100.0 * len(generic_cat) / total) if total else 0.0:.1f}%** |",
        "",
        "## Топ-15 брендов по объёму и охвату РФ",
        "",
        "| Бренд | Моделей | Прямых карточек РФ | Охват | Общих ссылок каталога |",
        "|---|---:|---:|---:|---:|",
    ]
    for brand, cnt in brand_total.most_common(15):
        dcnt = brand_direct.get(brand, 0)
        bpct = 100.0 * dcnt / cnt if cnt else 0.0
        gcnt = brand_generic.get(brand, 0)
        lines.append(f"| {brand} | {cnt} | {dcnt} | {bpct:.1f}% | {gcnt} |")

    lines.extend([
        "",
        "## Топ-30 приоритетных S/A-Tier моделей без прямой карточки РФ",
        "",
        "| ID | Тир | Бренд | Модель | Диаг. | Разрешение | Гц | Матрица | Год |",
        "|---:|---|---|---|---:|---|---:|---|---:|",
    ])
    for m in missing_sa[:30]:
        tier_short = str(m.get("tier") or "").split()[0]
        lines.append(
            f"| {m.get('id')} | {tier_short} | {m.get('brand', '')} | {m.get('model', '')} | "
            f"{m.get('diag', '')}″ | {m.get('res', '')} | {m.get('hz', '')} | {m.get('ptype', '')} | {m.get('year', '')} |"
        )

    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    return {"total": total, "direct": len(direct), "oled_direct": len(oled_direct), "miniled_direct": len(miniled_direct)}


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate direct RF store link coverage report.")
    parser.add_argument("--master", default="database_master.json")
    parser.add_argument("--out", default="data/COVERAGE_REPORT.md")
    args = parser.parse_args()
    stats = generate_coverage_report(args.master, args.out)
    print(f"Generated {args.out}: {stats['direct']}/{stats['total']} direct RF cards (OLED: {stats['oled_direct']}, Mini-LED: {stats['miniled_direct']})")


if __name__ == "__main__":
    main()
