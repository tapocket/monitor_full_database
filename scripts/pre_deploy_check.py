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
        assert os.path.getsize(sp) < 60_000, f"SEO page too heavy (>60KB): {sp}"
        assert "Инженерная" not in s_html.split("</title>")[0], f"SEO <title> must not contain 'Инженерная': {sp}"
        for tok in ("#f3f3f3", "#202020", "mon_db_theme", "Segoe UI Variable", "aria-label", "@media print", "--ui-bg", "--ui-accent", "color-scheme", "storage"):
            assert tok in s_html, f"SEO page missing WinUI 3 / a11y token {tok}: {sp}"
    assert os.path.isfile("sitemap.xml"), "Missing sitemap.xml"
    with open("sitemap.xml", "r", encoding="utf-8") as sf:
        sm = sf.read()
    assert sm.count("<loc>") >= 11, f"Expected >= 11 URLs in sitemap.xml, got {sm.count('<loc>')}"
    print(f"OK: {len(req_api)} API files, {len(seo_pages)} SEO pages, {sm.count('<loc>')} sitemap URLs")
    with open("database_master.json", "r", encoding="utf-8") as dbf:
        models = json.load(dbf).get("catalog") or []
    with open("api/v1/summary.json", "r", encoding="utf-8") as smf:
        api_total = json.load(smf).get("total_models")
    with open("README.md", "r", encoding="utf-8") as rmf:
        rm_txt = rmf.read()
    with open("data/COVERAGE_REPORT.md", "r", encoding="utf-8") as cmf:
        cov_txt = cmf.read()
    assert api_total == len(models), f"summary.json total_models={api_total} != master={len(models)}"
    assert (f"{len(models):,}".replace(",", " ") in rm_txt) or (str(len(models)) in rm_txt), "README.md model count out of sync"
    assert str(len(models)) in cov_txt, "data/COVERAGE_REPORT.md model count out of sync"
    print(f"OK: README.md, api/v1/summary.json & COVERAGE_REPORT.md synced ({len(models)} models)")

    print("\n==> 7. Root showcase WinUI 3 & live sync check (tapocket_github_io_root/index.html)")
    root_idx = os.path.normpath(os.path.join("..", "tapocket_github_io_root", "index.html"))
    if os.path.isfile(root_idx):
        with open(root_idx, "r", encoding="utf-8") as rf:
            rhtml = rf.read()
        assert "divRootQuickPicker" not in rhtml, "Root showcase must stay minimalist without duplicate quick picker"
        for tok in ("statRootModels", "statRootOled", "statRootDirectRf", "mon_db_theme", "summary.json", "#f3f3f3", "#202020", "#005fb8", "#60cdff", "Segoe UI Variable", ":focus-visible", "--ui-radius-md", "--ui-shadow-sm", "--ui-transition", "scrollbar-color", "winui-kbd", ":disabled", ":active", "aria-current", "--ui-badge-bg", "640px", "tabular-nums", "--ui-surface-subtle", "--ui-border-strong", "text-underline-offset", "winui-skip-link", "::placeholder", "border-bottom-color", "winui-empty", "tabular-nums", "--ui-surface-subtle", "--ui-border-strong", "text-underline-offset", "winui-skip-link", "--ui-border-strong", "text-underline-offset", "winui-skip-link"):
            assert tok in rhtml, f"Root showcase missing required WinUI 3 / sync token: {tok}"
        assert rhtml.count('class="card"') <= 3, "Root showcase must stay minimalist (<= 3 entry cards)"
        assert "Инженерная" not in rhtml.split("</title>")[0], "Root showcase <title> must not contain 'Инженерная'"
        ALLOWED_ROOT_FILES = {"index.html", "robots.txt", "sitemap.xml", "yandex_verify.html", "favicon.svg", "CNAME", "README.md", ".nojekyll"}
        root_dir_files = {fn for fn in os.listdir(os.path.dirname(root_idx)) if not fn.startswith(".")}
        unexpected_root = sorted(root_dir_files - ALLOWED_ROOT_FILES)
        assert not unexpected_root, f"Unexpected stray files in tapocket_github_io_root/: {unexpected_root}"
        print("OK: tapocket_github_io_root/index.html passed WinUI 3, live counter & clean directory check")
    else:
        print("SKIP: tapocket_github_io_root/index.html not present in standalone repo checkout")

    with open("monitor_full_database.html", "r", encoding="utf-8") as mf:
        mhtml = mf.read()
    h_start = mhtml.find("<header")
    h_end = mhtml.find("</header>", h_start)
    hdr_block = mhtml[h_start:h_end] if h_start != -1 and h_end != -1 else ""
    for banned_cls in ("bg-amber-500", "bg-amber-400", "bg-purple-700", "bg-cyan-700"):
        assert banned_cls not in hdr_block, f"Portal <header> still contains legacy loud class: {banned_cls}"
    for fname in ("monitor_full_database.html", "index.html"):
        with open(fname, "r", encoding="utf-8") as mf2:
            fhtml = mf2.read()
        assert "Инженерная" not in fhtml.split("</title>")[0], f"Portal <title> must not contain 'Инженерная': {fname}"
        hs = fhtml.find("<header")
        he = fhtml.find("</header>", hs)
        hblk = fhtml[hs:he] if hs != -1 and he != -1 else ""
        for banned_cls in ("bg-amber-500", "bg-amber-400", "bg-purple-700", "bg-cyan-700"):
            assert banned_cls not in hblk, f"{fname} <header> still contains legacy loud class: {banned_cls}"
        for w_tok in ("Segoe UI Variable", "#f3f3f3", "#202020", "#005fb8", "#60cdff", "winui-hdr-btn", "winui-brand-ico", "compact-rows", "btnToggleCompactRows", ":focus-visible", "--ui-radius-md", "--ui-shadow-sm", "--ui-transition", "scrollbar-color", "winui-kbd", ":disabled", ":active", "aria-current", "--ui-badge-bg", "640px", "tabular-nums", "--ui-surface-subtle", "--ui-border-strong", "text-underline-offset", "winui-skip-link", "::placeholder", "border-bottom-color", "winui-empty", "tabular-nums", "--ui-surface-subtle", "--ui-border-strong", "text-underline-offset", "winui-skip-link", "--ui-border-strong", "text-underline-offset", "winui-skip-link"):
            assert w_tok in fhtml, f"{fname} missing WinUI 3 token: {w_tok}"
    print("OK: monitor_full_database.html & split index.html WinUI 3 parity check passed")
    root_sz = os.path.getsize(root_idx) if os.path.isfile(root_idx) else 0
    idx_sz = os.path.getsize("index.html")
    assert root_sz < 25_000, f"Root showcase index.html too heavy: {root_sz} bytes"
    assert idx_sz < 400_000, f"Split web index.html too heavy: {idx_sz} bytes"
    print(f"OK: HTML shell budgets passed (root={root_sz}B, split_index={idx_sz}B)")
    with open("manifest.webmanifest", "r", encoding="utf-8") as mf_p:
        man_j = json.load(mf_p)
    assert man_j.get("background_color") == "#202020" and man_j.get("theme_color") == "#005fb8", "PWA manifest WinUI 3 colors mismatch"
    with open("favicon.svg", "r", encoding="utf-8") as fv_p:
        assert "#005fb8" in fv_p.read(), "favicon.svg missing WinUI 3 accent #005fb8"
    print("OK: manifest.webmanifest & favicon.svg WinUI 3 check passed")

    print("\nALL PRE-DEPLOY CHECKS PASSED! Ready for `git add . && git commit && git push`.")


if __name__ == "__main__":
    main()
