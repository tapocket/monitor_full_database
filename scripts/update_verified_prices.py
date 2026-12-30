#!/usr/bin/env python3
"""Update and apply verified RF retail prices with check dates & price history (prev/min/max).

Modes:
  1. --apply (default, offline-safe):
     Applies prices from data/verified_prices.json to database_master.json
     (sets price_verified_rub, price_checked_at, price_store, price_prev_rub
      on matched models that have direct RF store links).
  2. --fetch-live [--limit 150] [--delay 1.2]:
     Fetches current prices from direct canonical RF store product pages
     (Citilink, Regard, DNS, OnlineTrade) using JSON-LD offers.price / meta itemprop="price",
     tracks prev_price_rub / min_price_rub / max_price_rub in data/verified_prices.json
     with today's date (YYYY-MM-DD), and applies them.
  3. --rebuild:
     Runs coverage_report.py, build_database.py --recalc --verify, prepare_pages_site.py
     after updating prices.
"""
import argparse
import datetime as dt
import json
import re
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "database_master.json"
PRICES_PATH = ROOT / "data" / "verified_prices.json"

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"


def extract_price_from_html(html: str) -> int:
    """Extract verified integer RUB price from JSON-LD or microdata."""
    for m in re.finditer(r'<script[^>]*type=["\']application/ld\+json["\'][^>]*>(.*?)</script>', html, re.S | re.I):
        raw = m.group(1).strip()
        try:
            obj = json.loads(raw)
        except Exception:
            continue
        stack = obj if isinstance(obj, list) else [obj]
        while stack:
            cur = stack.pop()
            if isinstance(cur, dict):
                offers = cur.get("offers")
                if isinstance(offers, dict):
                    p = offers.get("price") or offers.get("lowPrice")
                    if p is not None:
                        val = int(float(str(p).replace(" ", "").replace(",", ".")))
                        if 3000 <= val <= 1500000:
                            return val
                elif isinstance(offers, list):
                    stack.extend(offers)
                if cur.get("@type") in ("Offer", "AggregateOffer"):
                    p = cur.get("price") or cur.get("lowPrice")
                    if p is not None:
                        val = int(float(str(p).replace(" ", "").replace(",", ".")))
                        if 3000 <= val <= 1500000:
                            return val
                if "@graph" in cur and isinstance(cur["@graph"], list):
                    stack.extend(cur["@graph"])
    m_meta = re.search(r'<meta[^>]+itemprop=["\']price["\'][^>]+content=["\']([\d\s.,]+)["\']', html, re.I)
    if m_meta:
        try:
            val = int(float(m_meta.group(1).replace(" ", "").replace(",", ".")))
            if 3000 <= val <= 1500000:
                return val
        except Exception:
            pass
    return 0


def fetch_live_prices(limit: int = 150, delay: float = 1.2, only_stale_days: int = 0) -> int:
    db = json.loads(DB_PATH.read_text(encoding="utf-8"))
    reg = json.loads(PRICES_PATH.read_text(encoding="utf-8")) if PRICES_PATH.exists() else {"updated_at": "", "prices": []}
    by_model = {str(x.get("model") or "").strip().lower(): x for x in reg.get("prices", []) if isinstance(x, dict)}
    today = dt.date.today().isoformat()

    candidates = [
        m for m in db["catalog"]
        if isinstance(m.get("stores"), list) and len(m["stores"]) > 0
    ]
    if only_stale_days and only_stale_days > 0:
        cutoff = (dt.date.today() - dt.timedelta(days=only_stale_days)).isoformat()
        before_cnt = len(candidates)
        candidates = [
            m for m in candidates
            if (by_model.get(str(m.get("model") or "").strip().lower(), {}).get("checked_at", "") or "") < cutoff
        ]
        print(f"Stale filter active (--only-stale-days {only_stale_days}, cutoff < {cutoff}): {len(candidates)} / {before_cnt} candidates")
    candidates.sort(key=lambda m: (
        by_model.get(str(m.get("model") or "").strip().lower(), {}).get("checked_at", ""),
        -int(m.get("year") or 0),
    ))

    updated = 0
    checked = 0
    for m in candidates:
        if checked >= limit:
            break
        stores = [s for s in m["stores"] if isinstance(s, dict) and s.get("url")]
        stores.sort(key=lambda s: 0 if "citilink.ru" in s["url"] else (1 if "regard.ru" in s["url"] else (2 if "onlinetrade.ru" in s["url"] else 3)))
        for st in stores[:2]:
            url = st["url"]
            checked += 1
            try:
                req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "ru-RU,ru;q=0.9"})
                with urllib.request.urlopen(req, timeout=12) as resp:
                    body = resp.read().decode("utf-8", errors="ignore")
                price = extract_price_from_html(body)
                if price > 0:
                    key = str(m["model"]).strip().lower()
                    old = by_model.get(key) or {}
                    old_price = int(old.get("price_rub") or 0)
                    prev_price = int(old.get("prev_price_rub") or 0)
                    if old_price > 0 and old_price != price:
                        prev_price = old_price
                    min_price = min(p for p in [int(old.get("min_price_rub") or 0), old_price, price] if p > 0)
                    max_price = max(p for p in [int(old.get("max_price_rub") or 0), old_price, price] if p > 0)
                    by_model[key] = {
                        "model": m["model"],
                        "price_rub": price,
                        "prev_price_rub": prev_price,
                        "min_price_rub": min_price,
                        "max_price_rub": max_price,
                        "store": st.get("name") or "РФ розница",
                        "checked_at": today,
                        "url": url,
                    }
                    updated += 1
                    delta_str = ""
                    if prev_price > 0 and prev_price != price:
                        delta_str = f" [{'↓' if price < prev_price else '↑'} was {prev_price:,}]"
                    print(f"[OK] {m['model']}: {price:,} RUB ({st.get('name')}, {today}){delta_str}")
                    break
            except Exception as e:
                print(f"[SKIP] {m['model']} ({st.get('name')}): {e}")
            time.sleep(delay)

    reg["updated_at"] = today
    reg["prices"] = sorted(by_model.values(), key=lambda x: str(x.get("model") or "").lower())
    PRICES_PATH.write_text(json.dumps(reg, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Live price fetch done: updated={updated} / checked={checked}, total stored={len(reg['prices'])}")
    return updated


def apply_verified_prices() -> int:
    db = json.loads(DB_PATH.read_text(encoding="utf-8"))
    if not PRICES_PATH.exists():
        print("No data/verified_prices.json found, skipping.")
        return 0
    reg = json.loads(PRICES_PATH.read_text(encoding="utf-8"))
    by_model = {}
    for entry in reg.get("prices", []):
        if not isinstance(entry, dict):
            continue
        pr = int(entry.get("price_rub") or 0)
        if pr <= 0:
            continue
        k = str(entry.get("model") or "").strip().lower()
        if k:
            by_model[k] = entry

    applied = 0
    for m in db["catalog"]:
        has_stores = isinstance(m.get("stores"), list) and len(m["stores"]) > 0
        k = str(m.get("model") or "").strip().lower()
        hit = by_model.get(k) if has_stores else None
        if hit:
            m["price_verified_rub"] = int(hit["price_rub"])
            m["price_checked_at"] = str(hit.get("checked_at") or reg.get("updated_at") or "")
            m["price_store"] = str(hit.get("store") or (m["stores"][0].get("name") if has_stores else ""))
            m["price_prev_rub"] = int(hit.get("prev_price_rub") or 0)
            m["price_min_rub"] = int(hit.get("min_price_rub") or hit["price_rub"])
            m["price_max_rub"] = int(hit.get("max_price_rub") or hit["price_rub"])
            applied += 1
        else:
            m["price_verified_rub"] = 0
            m["price_checked_at"] = ""
            m["price_store"] = ""
            m["price_prev_rub"] = 0
            m["price_min_rub"] = 0
            m["price_max_rub"] = 0

    DB_PATH.write_text(json.dumps(db, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"OK: applied {applied} verified RF prices (with check dates & prev_rub) to database_master.json")
    return applied


def main():
    ap = argparse.ArgumentParser(description="Update and apply verified RF monitor prices with check dates & price delta.")
    ap.add_argument("--fetch-live", action="store_true", help="Fetch live prices from direct RF store pages (requires internet)")
    ap.add_argument("--apply", action="store_true", help="Apply data/verified_prices.json to database_master.json")
    ap.add_argument("--limit", type=int, default=150, help="Max store pages to check in --fetch-live mode")
    ap.add_argument("--delay", type=float, default=1.2, help="Delay between requests in seconds")
    ap.add_argument("--only-stale-days", nargs="?", const=14, type=int, default=0, help="Prioritize/filter only models unchecked or checked more than N days ago (default N=14 when flag is given)")
    ap.add_argument("--rebuild", action="store_true", help="Rebuild portal & artifacts after applying prices")
    args = ap.parse_args()

    if args.fetch_live:
        fetch_live_prices(limit=args.limit, delay=args.delay, only_stale_days=args.only_stale_days)
    apply_verified_prices()

    if args.rebuild:
        for cmd in [
            [sys.executable, "scripts/coverage_report.py"],
            [sys.executable, "build_database.py", "--recalc", "--verify"],
            [sys.executable, "scripts/prepare_pages_site.py"],
        ]:
            subprocess.run(cmd, cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
