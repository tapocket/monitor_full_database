#!/usr/bin/env python3
"""Pre-deploy verification gate for monitor_full_database.
Runs: Python syntax checks -> JSON Schema check (if jsonschema installed) -> Dual-mode Node DOM smoke tests.
"""
import glob
import json
import os
import subprocess
import sys


def run_step(title: str, cmd: list[str]) -> None:
    print(f"\n==> {title}")
    res = subprocess.run(cmd, text=True)
    if res.returncode != 0:
        print(f"FAILED: {title} (exit {res.returncode})")
        sys.exit(res.returncode)


def main() -> None:
    py_files = ["build_database.py", "bot/telegram_bot.py"] + sorted(glob.glob("scripts/*.py"))
    run_step("1. Python syntax check (py_compile)", [sys.executable, "-m", "py_compile"] + py_files)

    print("\n==> 2. database_master.json integrity & stores schema check")
    with open("database_master.json", "r", encoding="utf-8") as f:
        db = json.load(f)
    cat = db.get("catalog") or []
    assert len(cat) >= 2700, f"Unexpected catalog size: {len(cat)}"
    bad_stores = 0
    for m in cat:
        for st in (m.get("stores") or []):
            if not isinstance(st, dict) or "name" not in st or "url" not in st:
                bad_stores += 1
    assert bad_stores == 0, f"Found {bad_stores} non-dict store entries!"
    print(f"OK: {len(cat)} models, 0 invalid store objects")

    run_step("2b. Automated data quality & hygiene audit (audit_data_quality.py)", [sys.executable, "scripts/audit_data_quality.py", "--master", "database_master.json"])

    run_step("3. Node DOM smoke test — standalone offline HTML", ["node", "scripts/smoke_test_portal.js", "monitor_full_database.html"])
    run_step("4. Node DOM smoke test — fast split web index.html + data/db_payload.js", ["node", "scripts/smoke_test_portal.js", "index.html"])

    print("\n==> 5. Offline Telegram bot logic test (no network/token required)")
    bot_check = subprocess.run(
        [sys.executable, "-c", (
            "import sys, types; "
            "tg = types.ModuleType('telegram'); tg.__getattr__ = lambda n: type(n, (), {'DEFAULT_TYPE': object}); "
            "tg_ext = types.ModuleType('telegram.ext'); tg_ext.__getattr__ = lambda n: type(n, (), {'DEFAULT_TYPE': object}); "
            "sys.modules.setdefault('telegram', tg); sys.modules.setdefault('telegram.ext', tg_ext); "
            "sys.path.insert(0, 'bot'); import telegram_bot as tb; "
            "th = tb.filter_true_hdr(max_rub=80000, limit=5); "
            "assert len(th) == 5, f'Expected 5 truehdr, got {len(th)}'; "
            "ppi = tb.compute_ppi_and_distance(th[0]); "
            "assert 'PPI' in ppi, f'Bad PPI: {ppi}'; pk = tb.pick_monitor_of_the_day(); assert pk and pk.get('model'); post = tb.build_channel_post_digest(); assert 'Выбор дня' in post; "
            "print(f'OK: bot offline test passed (truehdr={len(th)}, sample_ppi={ppi})')"
        )],
        text=True
    )
    if bot_check.returncode != 0:
        print("FAILED: 5. Offline Telegram bot logic test")
        sys.exit(bot_check.returncode)

    print("\n==> 6. Static API & SEO integrity check (api/v1/, seo/, sitemap.xml)")
    req_api = ["summary.json", "oled.json", "miniled.json", "true_hdr.json", "market_rf.json", "flagships.json", "brands.json"]
    for fn in req_api:
        p = os.path.join("api", "v1", fn)
        assert os.path.isfile(p) and os.path.getsize(p) > 20, f"Missing or empty API file: {p}"
    seo_pages = sorted(glob.glob(os.path.join("seo", "*", "index.html")))
    assert len(seo_pages) >= 10, f"Expected >= 10 SEO pages, found {len(seo_pages)}"
    for sp in seo_pages:
        with open(sp, "r", encoding="utf-8") as spf:
            s_html = spf.read()
        for tok in ("#f3f3f3", "#202020", "mon_db_theme", "Segoe UI Variable"):
            assert tok in s_html, f"SEO page missing WinUI 3 token {tok}: {sp}"
    assert os.path.isfile("sitemap.xml"), "Missing sitemap.xml"
    with open("sitemap.xml", "r", encoding="utf-8") as sf:
        sm = sf.read()
    assert sm.count("<loc>") >= 11, f"Expected >= 11 URLs in sitemap.xml, got {sm.count('<loc>')}"
    print(f"OK: {len(req_api)} API files, {len(seo_pages)} SEO pages, {sm.count('<loc>')} sitemap URLs")

    print("\n==> 7. Root showcase WinUI 3 & live sync check (tapocket_github_io_root/index.html)")
    root_idx = os.path.normpath(os.path.join("..", "tapocket_github_io_root", "index.html"))
    if os.path.isfile(root_idx):
        with open(root_idx, "r", encoding="utf-8") as rf:
            rhtml = rf.read()
        for tok in ("statRootModels", "statRootOled", "statRootDirectRf", "lnkRootPickerGo", "summary.json", "#f3f3f3", "#202020", "#005fb8", "#60cdff", "Segoe UI Variable"):
            assert tok in rhtml, f"Root showcase missing required WinUI 3 / sync token: {tok}"
        print("OK: tapocket_github_io_root/index.html passed WinUI 3 & live counter sync check")
    else:
        print("SKIP: tapocket_github_io_root/index.html not present in standalone repo checkout")

    print("\nALL PRE-DEPLOY CHECKS PASSED! Ready for `git add . && git commit && git push`.")


if __name__ == "__main__":
    main()
