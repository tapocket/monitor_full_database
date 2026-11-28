#!/usr/bin/env python3
"""Automated hygiene & integrity audit for database_master.json."""
import argparse
import json
import re
import sys

JUNK_RE = re.compile(r"\b(undefined|NaN|\[object Object\])\b")
RES_URL_RE = re.compile(r"(1920x1080|2560x1440|3440x1440|3840x2160|5120x1440|5120x2880)", re.I)
DIAG_URL_RE = re.compile(r"(?:/product/(?:characteristics/)?[a-f0-9]+/(\d{2}(?:5)?)-monitor-|/monitor-[a-z]+-(\d{2})(?:-5)?-)", re.I)


def audit_master(master_path: str) -> list[str]:
    with open(master_path, "r", encoding="utf-8") as f:
        db = json.load(f)
    cat = db.get("catalog") or []
    errors: list[str] = []

    if len(cat) < 2700:
        errors.append(f"Catalog unexpectedly small: {len(cat)}")

    seen_ids = set()
    for m in cat:
        mid = m.get("id")
        if mid in seen_ids:
            errors.append(f"Duplicate id={mid}")
        seen_ids.add(mid)

        # Numeric sanity
        try:
            diag = float(m.get("diag") or 0)
            if diag <= 0 or diag > 120:
                errors.append(f"id={mid}: invalid diag={diag}")
        except (TypeError, ValueError):
            errors.append(f"id={mid}: non-numeric diag={m.get('diag')!r}")

        for price_k in ("rub", "hand", "duty"):
            val = m.get(price_k)
            if isinstance(val, (int, float)) and val < 0:
                errors.append(f"id={mid}: negative {price_k}={val}")

        # Literal junk & duplicated risk text
        for k, v in m.items():
            if isinstance(v, str):
                if JUNK_RE.search(v) or v.strip() in ("None", "null"):
                    errors.append(f"id={mid}: junk string in {k}: {v[:60]!r}")
        risk = str(m.get("risk") or "")
        if "(Итого на руки:" in risk and risk.count("(Итого на руки:") > 1:
            errors.append(f"id={mid}: duplicated '(Итого на руки:' in risk")

        # Stores schema, duplicate URLs & redundant generic /catalog/ alongside direct card
        stores = m.get("stores") or []
        urls = []
        names_with_direct = set()
        for st in stores:
            if not isinstance(st, dict) or not st.get("name") or not st.get("url"):
                errors.append(f"id={mid}: invalid store object {st!r}")
                continue
            u = str(st["url"])
            urls.append(u)
            if any(k in u for k in ("/product/", "/card/", "/detail")):
                names_with_direct.add(str(st["name"]))
        if len(urls) != len(set(urls)):
            errors.append(f"id={mid}: duplicate store URLs")
        for st in stores:
            if isinstance(st, dict):
                u = str(st.get("url") or "")
                nm = str(st.get("name") or "")
                if nm in names_with_direct and ("/catalog/" in u or "/catalogue/" in u) and "-p" not in u:
                    errors.append(f"id={mid}: redundant generic catalog link for {nm} alongside direct card")
                mo_d = DIAG_URL_RE.search(u)
                if mo_d:
                    raw_d = mo_d.group(1) or mo_d.group(2)
                    u_diag = float(raw_d[:2] + "." + raw_d[2:]) if len(raw_d) == 3 else float(raw_d)
                    if 15 <= u_diag <= 65 and abs(u_diag - diag) > 1.5:
                        errors.append(f"id={mid} ({m.get('model')}): diag={diag} mismatches store URL diag={u_diag} ({u})")
                mo_r = RES_URL_RE.search(u)
                if mo_r and mo_r.group(1).lower() not in str(m.get("res") or "").lower():
                    errors.append(f"id={mid} ({m.get('model')}): res={m.get('res')!r} mismatches store URL res={mo_r.group(1)} ({u})")

    CROSS_BRAND_TOKENS = ("samsung", "lg", "asus", "msi", "acer", "gigabyte", "philips", "benq", "dell", "alienware", "xiaomi", "huawei", "hisense", "viewsonic")
    for m in cat:
        mid = m.get("id")
        brand_l = str(m.get("brand") or "").lower()
        model_l = str(m.get("model") or "").lower()
        for st in (m.get("stores") or []):
            if not isinstance(st, dict):
                continue
            u_l = str(st.get("url") or "").lower()
            if "/product/" not in u_l:
                continue
            for tok in CROSS_BRAND_TOKENS:
                if f"-{tok}-" in u_l and tok not in brand_l and tok not in model_l:
                    # Allow Dell <-> Alienware, Xiaomi <-> Redmi
                    if (tok in ("dell", "alienware") and ("dell" in brand_l or "alienware" in brand_l)) or (tok == "xiaomi" and "redmi" in brand_l):
                        continue
                    errors.append(f"id={mid} ({m.get('brand')} {m.get('model')}): cross-brand store URL token '-{tok}-' ({u_l})")

    brands_by_low = {}
    for m in cat:
        b = str(m.get("brand") or "").strip()
        if b:
            brands_by_low.setdefault(b.lower(), set()).add(b)
    for bl, variants in brands_by_low.items():
        if len(variants) > 1:
            errors.append(f"case-duplicate brand '{bl}': {sorted(variants)}")

    return errors


def main() -> None:
    parser = argparse.ArgumentParser(description="Audit database_master.json data quality.")
    parser.add_argument("--master", default="database_master.json")
    args = parser.parse_args()
    errs = audit_master(args.master)
    if errs:
        print(f"DATA QUALITY AUDIT FAILED ({len(errs)} issues):")
        for e in errs[:25]:
            print("  -", e)
        sys.exit(1)
    print("OK: database_master.json passed data quality audit (0 junk, 0 duplicates, 0 schema anomalies)")


if __name__ == "__main__":
    main()
