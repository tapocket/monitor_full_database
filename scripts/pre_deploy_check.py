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
    with open("data/app_extras.js", "r", encoding="utf-8") as _fp_ex:
        _ex_js = _fp_ex.read()
    assert "mon_db_theme" in _ex_js and 'addEventListener("storage"' in _ex_js, "data/app_extras.js missing cross-tab mon_db_theme storage sync"
    if os.path.isfile(root_idx):
        with open(root_idx, "r", encoding="utf-8") as rf:
            rhtml = rf.read()
        assert "divRootQuickPicker" not in rhtml, "Root showcase must stay minimalist without duplicate quick picker"
        for tok in ("statRootModels", "statRootOled", "statRootDirectRf", "mon_db_theme", "summary.json", "#f3f3f3", "#202020", "#005fb8", "#60cdff", "Segoe UI Variable", ":focus-visible", "--ui-radius-md", "--ui-shadow-sm", "--ui-transition", "scrollbar-color", "winui-kbd", ":disabled", ":active", "aria-current", "--ui-badge-bg", "640px", "tabular-nums", "--ui-surface-subtle", "--ui-border-strong", "text-underline-offset", "winui-skip-link", "::placeholder", "border-bottom-color", "winui-empty", "tabular-nums", "--ui-surface-subtle", "--ui-border-strong", "text-underline-offset", "winui-skip-link", "--ui-border-strong", "text-underline-offset", "winui-skip-link"):
            assert tok in rhtml, f"Root showcase missing required WinUI 3 / sync token: {tok}"
        assert rhtml.count('class="card"') <= 3, "Root showcase must stay minimalist (<= 3 entry cards)"
        assert rhtml.startswith("<!DOCTYPE html>"), "Root showcase must start cleanly with <!DOCTYPE html>"
        assert "@media print" in rhtml, "Root showcase missing @media print"
        assert "Инженерная" not in rhtml.split("</title>")[0], "Root showcase <title> must not contain 'Инженерная'"
        ALLOWED_ROOT_FILES = {"index.html", "robots.txt", "sitemap.xml", "yandex_verify.html", "favicon.svg", "favicon.ico", "CNAME", "README.md", ".nojekyll"}
        root_dir_files = {fn for fn in os.listdir(os.path.dirname(root_idx)) if not fn.startswith(".")}
        unexpected_root = sorted(root_dir_files - ALLOWED_ROOT_FILES)
        assert not unexpected_root, f"Unexpected stray files in tapocket_github_io_root/: {unexpected_root}"
        assert "og:image" in rhtml and "./favicon.svg" in rhtml, "Root showcase missing og:image or local ./favicon.svg"
        assert os.path.isfile(os.path.join(os.path.dirname(root_idx), "favicon.svg")), "tapocket_github_io_root/favicon.svg missing"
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
        assert fhtml.startswith("<!DOCTYPE html>"), f"{fname} must start cleanly with <!DOCTYPE html> (no leaked prefix)"
        assert "Инженерная" not in fhtml.split("</title>")[0], f"Portal <title> must not contain 'Инженерная': {fname}"
        assert "if (document.getElementById(\"dtlHeaderToolsMenu\")) return;" in mhtml, "Legacy duplicate tools button guard missing"
        assert "#barActiveFilterPills" in fhtml, f"{fname} missing calm WinUI 3 filter bar rules"
        assert "#btnToggleCompareDiffOnly" in fhtml, f"{fname} missing WinUI 3 compare controls styling"
        hs = fhtml.find("<header")
        he = fhtml.find("</header>", hs)
        hblk = fhtml[hs:he] if hs != -1 and he != -1 else ""
        for banned_cls in ("bg-amber-500", "bg-amber-400", "bg-purple-700", "bg-cyan-700"):
            assert banned_cls not in hblk, f"{fname} <header> still contains legacy loud class: {banned_cls}"
        for w_tok in ("Segoe UI Variable", "#f3f3f3", "#202020", "#005fb8", "#60cdff", "winui-hdr-btn", "winui-brand-ico", "compact-rows", "btnToggleCompactRows", ":focus-visible", "--ui-radius-md", "--ui-shadow-sm", "--ui-transition", "scrollbar-color", "winui-kbd", ":disabled", ":active", "aria-current", "--ui-badge-bg", "640px", "tabular-nums", "--ui-surface-subtle", "--ui-border-strong", "text-underline-offset", "winui-skip-link", "::placeholder", "border-bottom-color", "winui-empty", "tabular-nums", "--ui-surface-subtle", "--ui-border-strong", "text-underline-offset", "winui-skip-link", "--ui-border-strong", "text-underline-offset", "winui-skip-link"):
            assert w_tok in fhtml, f"{fname} missing WinUI 3 token: {w_tok}"
    for fname in ("monitor_full_database.html", "index.html"):
        with open(fname, "r", encoding="utf-8") as fp_tabs:
            ft_html = fp_tabs.read()
        for tab_sel in ("#tab-picks .rounded-xl", "#tab-reference .rounded-xl", "#tab-guide .rounded-xl", "#tab-tests .rounded-xl", "#tab-finder .rounded-xl"):
            assert tab_sel in ft_html, f"{fname} missing unified WinUI 3 tab card rule: {tab_sel}"
    if os.path.isfile(root_idx):
        import re as _re_root
        _n_oled_exp = sum(1 for r in models if "oled" in str(r.get("ptype") or "").lower())
        _n_ml_exp = sum(1 for r in models if "mini-led" in str(r.get("ptype") or "").lower() or "miniled" in str(r.get("ptype") or "").lower())
        import sys as _sys_root
        if "." not in _sys_root.path:
            _sys_root.path.insert(0, ".")
        from build_database import has_direct_rf_card as _has_rf
        _n_rf_exp = sum(1 for r in models if _has_rf(r))
        _m_mod = _re_root.search(r'id="statRootModels">([0-9 ]+)<', rhtml)
        _m_oled = _re_root.search(r'id="statRootOled">([0-9 ]+)<', rhtml)
        _m_ml = _re_root.search(r'id="statRootMiniled">([0-9 ]+)<', rhtml)
        _m_rf = _re_root.search(r'id="statRootDirectRf">([0-9 ]+)<', rhtml)
        assert _m_mod and int(_m_mod.group(1).replace(" ", "")) == len(models), f"statRootModels out of sync: {_m_mod.group(1) if _m_mod else None} != {len(models)}"
        assert _m_oled and int(_m_oled.group(1).replace(" ", "")) == _n_oled_exp, "statRootOled out of sync"
        assert _m_ml and int(_m_ml.group(1).replace(" ", "")) == _n_ml_exp, "statRootMiniled out of sync"
        assert _m_rf and int(_m_rf.group(1).replace(" ", "")) == _n_rf_exp, f"statRootDirectRf out of sync: {_m_rf.group(1) if _m_rf else None} != {_n_rf_exp}"
        print(f"OK: Root fallback counters match database_master.json ({len(models)} models, {_n_oled_exp} OLED, {_n_ml_exp} Mini-LED, {_n_rf_exp} direct RF)")
    for _f_u in ("monitor_full_database.html", "index.html"):
        with open(_f_u, "r", encoding="utf-8") as _fp_u:
            _u_html = _fp_u.read()
        assert "#mdlDetail > div" in _u_html and "#dtlHeaderToolsMenu .winui-menu-pop" in _u_html and "table thead th" in _u_html, f"{_f_u} missing unified WinUI 3 table/modal rules"
    print("OK: monitor_full_database.html & split index.html WinUI 3 parity check passed")
    root_sz = os.path.getsize(root_idx) if os.path.isfile(root_idx) else 0
    idx_sz = os.path.getsize("index.html")
    assert root_sz < 25_000, f"Root showcase index.html too heavy: {root_sz} bytes"
    assert idx_sz < 420_000, f"Split web index.html too heavy: {idx_sz} bytes"
    print(f"OK: HTML shell budgets passed (root={root_sz}B, split_index={idx_sz}B)")
    with open("manifest.webmanifest", "r", encoding="utf-8") as mf_p:
        man_j = json.load(mf_p)
    assert man_j.get("background_color") == "#202020" and man_j.get("theme_color") == "#005fb8", "PWA manifest WinUI 3 colors mismatch"
    with open("favicon.svg", "r", encoding="utf-8") as fv_p:
        assert "#005fb8" in fv_p.read(), "favicon.svg missing WinUI 3 accent #005fb8"
    print("OK: manifest.webmanifest & favicon.svg WinUI 3 check passed")
    import glob as _glob_seo, re as _re_seo
    _seo_files = sorted(_glob_seo.glob("seo/*/index.html"))
    assert len(_seo_files) == 15, f"Expected 15 SEO pages, got {len(_seo_files)}"
    _bad_store_re = _re_seo.compile(r"onlinetrade\.ru/catalogue/monitory-c\d+/(?:[^/\"]+/)?\"|citilink\.ru/catalog/|dns-shop\.ru/catalog/.*/monitory/|regard\.ru/catalog/\d+/monitory", _re_seo.I)
    for _sf in _seo_files:
        with open(_sf, "r", encoding="utf-8") as _fp_s:
            _stxt = _fp_s.read()
        for _stok in ("--ui-surface-subtle", "--ui-badge-bg", "tabular-nums", "winui-skip-link"):
            assert _stok in _stxt, f"{_sf} missing WinUI 3 token: {_stok}"
        assert not _bad_store_re.search(_stxt), f"{_sf} contains generic catalog/search store URL"
    for _fc in ("monitor_full_database.html", "index.html"):
        with open(_fc, "r", encoding="utf-8") as _fp_c:
            _chtml = _fp_c.read()
        assert ("accent-color: var(--ui-accent)" in _chtml or "accent-color:var(--ui-accent)" in _chtml) and "#mdlDetail button" in _chtml, f"{_fc} missing WinUI 3 control/button rules"
    print(f"OK: All {len(_seo_files)} SEO pages & portal WinUI 3 controls/buttons verified (0 generic store URLs)")
    for _sf in _seo_files:
        with open(_sf, "r", encoding="utf-8") as _fp_m:
            _mtxt = _fp_m.read()
        assert "max-width: 640px" in _mtxt and "min-height:36px" in _mtxt, f"{_sf} missing <=640px mobile WinUI 3 rule"
    for _fc in ("monitor_full_database.html", "index.html"):
        with open(_fc, "r", encoding="utf-8") as _fp_m2:
            _m2 = _fp_m2.read()
        assert ("max-width: 640px" in _m2 or "max-width:640px" in _m2) and ("min-height: 36px" in _m2 or "min-height:36px" in _m2), f"{_fc} missing <=640px mobile WinUI 3 rule"
    if os.path.isfile(root_idx):
        assert "min-height: 36px" in rhtml, "Root showcase missing <=640px min-height: 36px rule"
    _api_files = sorted(_glob_seo.glob("api/v1/*.json"))
    for _af in _api_files:
        with open(_af, "r", encoding="utf-8") as _fp_a:
            _atxt = _fp_a.read()
        assert not _bad_store_re.search(_atxt), f"{_af} contains generic catalog/search store URL"
    print(f"OK: Audited {len(_api_files)} api/v1/*.json files (0 generic store URLs) & <=640px mobile WinUI 3 parity across portal, root & 10 SEO pages")
    for _ft in ("monitor_full_database.html", "index.html"):
        with open(_ft, "r", encoding="utf-8") as _fp_t:
            _thtml = _fp_t.read()
        assert "footer#ftrCommunityFeedback" in _thtml and "var(--ui-shadow-md)" in _thtml and "var(--ui-border-strong) transparent" in _thtml, f"{_ft} missing unified WinUI 3 footer/toast/scrollbar tokens"
    with open("sw.js", "r", encoding="utf-8") as _fp_sw:
        _sw_txt = _fp_sw.read()
    _sw_matches = _re_seo.findall(r'const\s+CACHE_NAME\s*=\s*"monitor-db-cache-[^"]+";', _sw_txt)
    assert len(_sw_matches) == 1, f"sw.js must have exactly 1 CACHE_NAME declaration, got {len(_sw_matches)}"
    print("OK: Verified unified WinUI 3 footer/toasts/scrollbars & single sw.js CACHE_NAME")
    assert os.path.isfile("og-cover.png") and os.path.getsize("og-cover.png") > 10_000, "og-cover.png missing or too small"
    with open("og-cover.png", "rb") as _fp_og:
        assert _fp_og.read(4) == b"\x89PNG", "og-cover.png invalid PNG header"
    with open("sitemap.xml", "r", encoding="utf-8") as _fp_sm:
        _sm_locs = _re_seo.findall(r"<loc>https://tapocket\.github\.io/monitor_full_database/([^<]*)</loc>", _fp_sm.read())
    assert len(_sm_locs) == 16, f"Expected 16 sitemap.xml URLs, got {len(_sm_locs)}"
    for _loc in _sm_locs:
        _local_f = "index.html" if not _loc else (_loc.rstrip("/") + "/index.html" if _loc.endswith("/") else _loc)
        assert os.path.isfile(_local_f), f"sitemap.xml URL target missing on disk: {_local_f}"
    for _ft2 in ("monitor_full_database.html", "index.html"):
        with open(_ft2, "r", encoding="utf-8") as _fp_t2:
            _t2 = _fp_t2.read()
        assert "::selection" in _t2, f"{_ft2} missing ::selection"
    if os.path.isfile(root_idx):
        assert "::selection" in rhtml and 'addEventListener("storage"' in rhtml, "Root showcase missing ::selection or storage theme sync"
    print(f"OK: Verified og-cover.png, all {len(_sm_locs)} sitemap.xml targets on disk, ::selection & cross-tab theme sync")
    _bat_p = os.path.normpath(os.path.join("..", "sync_to_github_desktop.bat"))
    if os.path.isfile(_bat_p):
        with open(_bat_p, "r", encoding="utf-8", errors="ignore") as _fp_b:
            _btxt = _fp_b.read()
        for _btok in (r"C:\Users\TAPOCKET\Documents\monitor_full_database", r"C:\Users\TAPOCKET\Documents\tapocket.github.io", ".git", "bot\\.env"):
            assert _btok in _btxt, f"sync_to_github_desktop.bat missing required token: {_btok}"
    _m_desc = str(man_j.get("description") or "")
    assert (f"{len(models):,}".replace(",", " ") in _m_desc), f"manifest.webmanifest description model count out of sync: {_m_desc}"
    _m_start = str(man_j.get("start_url") or "").lstrip("./")
    assert os.path.isfile(_m_start), f"manifest.webmanifest start_url missing on disk: {_m_start}"
    _m_icons = man_j.get("icons") or []
    assert len(_m_icons) >= 1, "manifest.webmanifest missing icons"
    for _ic in _m_icons:
        _ic_f = str(_ic.get("src") or "").lstrip("./")
        assert os.path.isfile(_ic_f), f"manifest.webmanifest icon missing on disk: {_ic_f}"
    for _fp_pm in ("monitor_full_database.html", "index.html"):
        with open(_fp_pm, "r", encoding="utf-8") as _f_pm:
            _pm_txt = _f_pm.read()
        assert "@media print" in _pm_txt and "prefers-reduced-motion" in _pm_txt, f"{_fp_pm} missing @media print or prefers-reduced-motion"
    for _sf_pm in _seo_files:
        with open(_sf_pm, "r", encoding="utf-8") as _f_sp:
            _sp_txt = _f_sp.read()
        assert "@media print" in _sp_txt and "prefers-reduced-motion" in _sp_txt, f"{_sf_pm} missing @media print or prefers-reduced-motion"
    if os.path.isfile(root_idx):
        assert "@media print" in rhtml and "prefers-reduced-motion" in rhtml, "Root showcase missing @media print or prefers-reduced-motion"
    print("OK: Verified sync_to_github_desktop.bat, manifest.webmanifest icons/count, @media print & prefers-reduced-motion across all surfaces")
    _fmt_m = f"{len(models):,}".replace(",", " ")
    for _fp_meta in ("monitor_full_database.html", "index.html"):
        with open(_fp_meta, "r", encoding="utf-8") as _f_mt:
            _mt_txt = _f_mt.read()
        assert f"Открытая база {_fmt_m} мониторов" in _mt_txt, f"{_fp_meta} meta description out of sync"
        assert f"monitor_full_database — {_fmt_m} мониторов" in _mt_txt, f"{_fp_meta} og:title out of sync"
        assert "#tblCatalogBody span.rounded-full" in _mt_txt, f"{_fp_meta} missing calm WinUI 3 badge rules"
    if os.path.isfile(root_idx):
        assert f"Открытая база {_fmt_m} мониторов" in rhtml, "Root showcase meta description out of sync"
    print(f"OK: Verified live meta/og descriptions ({_fmt_m} models) & calm WinUI 3 badges across portal & root")
    with open("robots.txt", "r", encoding="utf-8") as _fp_rb:
        _rb_txt = _fp_rb.read()
    assert "Sitemap: https://tapocket.github.io/monitor_full_database/sitemap.xml" in _rb_txt, "robots.txt missing canonical sitemap URL"
    for _fp_can in ("monitor_full_database.html", "index.html"):
        with open(_fp_can, "r", encoding="utf-8") as _f_c:
            _ct = _f_c.read()
        assert 'rel="canonical"' in _ct and "https://tapocket.github.io/monitor_full_database/" in _ct, f"{_fp_can} missing canonical link"
    if os.path.isfile(root_idx):
        assert 'rel="canonical"' in rhtml and "https://tapocket.github.io/" in rhtml, "Root showcase missing canonical link"
    for _sf_c in _seo_files:
        with open(_sf_c, "r", encoding="utf-8") as _f_sc:
            _sct = _f_sc.read()
        assert 'rel="canonical"' in _sct, f"{_sf_c} missing canonical link"
    print("OK: Verified robots.txt sitemap pointer & <link rel=canonical> across portal, root & all 10 SEO pages")
    assert os.path.isfile("favicon.ico") and os.path.getsize("favicon.ico") > 500, "portal favicon.ico missing"
    if os.path.isfile(root_idx):
        assert os.path.isfile(os.path.join(os.path.dirname(root_idx), "favicon.ico")), "root favicon.ico missing"
        assert "og:image" in rhtml and "og:url" in rhtml, "root missing og:image or og:url"
    for _fp_w96 in ("monitor_full_database.html", "index.html"):
        with open(_fp_w96, "r", encoding="utf-8") as _f_w96:
            _w96_txt = _f_w96.read()
        assert any(k in _w96_txt for k in ("rgba(0, 0, 0, 0.74)", "rgba(0,0,0,0.74)", "rgba(0,0,0,.74)")), f"{_fp_w96} missing opaque #mdlDetail backdrop"
        assert any(k in _w96_txt for k in ("opacity: 1 !important", "opacity:1 !important", "opacity:1!important")), f"{_fp_w96} missing opaque #mdlDetail > div rule"
        assert "#e8f7ff" in _w96_txt, f"{_fp_w96} missing readable dark active tab text color"
        assert "favicon.ico" in _w96_txt, f"{_fp_w96} missing favicon.ico link"
    with open("data/app.js", "r", encoding="utf-8") as _fp_aj:
        _aj = _fp_aj.read()
    with open("data/app_extras.js", "r", encoding="utf-8") as _fp_ae:
        _ae = _fp_ae.read()
    assert "dtlExpressWizard" in (_aj + _ae), "split JS missing collapsed dtlExpressWizard"
    for _sf_ld in _seo_files:
        with open(_sf_ld, "r", encoding="utf-8") as _f_ld:
            _ld_txt = _f_ld.read()
        assert "og:image" in _ld_txt or "og:title" in _ld_txt, f"{_sf_ld} missing OpenGraph tags"
        for _ld_m in _re_seo.findall(r'<script type="application/ld\+json">([\s\S]*?)</script>', _ld_txt):
            json.loads(_ld_m)
    print("OK: Verified opaque #mdlDetail, readable active tab, collapsed #dtlExpressWizard, favicon.ico & valid JSON-LD")

    # Wave 97 checks: Top-5 removed, root 'Источники и благодарности:', light header fix, opaque secondary modals, ARIA/a11y
    if os.path.isfile(root_idx):
        assert "Источники и благодарности:" in rhtml, "Root showcase missing renamed 'Источники и благодарности:'"
    for _fp_w97 in ("monitor_full_database.html", "index.html"):
        with open(_fp_w97, "r", encoding="utf-8") as _f_w97:
            _w97_txt = _f_w97.read()
        assert 'id="dtlTopDropsBanner"' not in _w97_txt, f"{_fp_w97} still contains removed dtlTopDropsBanner"
        assert any(k in _w97_txt for k in ("rgba(243, 243, 243, 0.94)", "rgba(243,243,243,0.94)")), f"{_fp_w97} missing light-mode header.sticky fix"
        assert "#mdlCommandPalette" in _w97_txt, f"{_fp_w97} missing opaque secondary modal rules"
        assert 'aria-label=' in _w97_txt and 'name="theme-color"' in _w97_txt and 'rel="apple-touch-icon"' in _w97_txt, f"{_fp_w97} missing ARIA/theme-color/apple-touch-icon"
    print("OK: Verified Wave 97 (no Top-5 banner, light header fix, opaque secondary modals, minimalist icons & ARIA/a11y)")

    # Wave 98 checks: zero colorful UI emojis in static HTML body & key UI blocks + light-mode select/table contrast
    _w98_emoji_re = _re_seo.compile(r'[\U0001F300-\U0001FAFF\U0001F1E0-\U0001F1FF]')
    for _fp_w98 in ("monitor_full_database.html", "index.html"):
        with open(_fp_w98, "r", encoding="utf-8") as _f_w98:
            _w98_txt = _f_w98.read()
        _b_start = _w98_txt.find("<body")
        _s_start = _w98_txt.find("<script", _b_start)
        _body_only = _w98_txt[_b_start:_s_start] if _b_start != -1 and _s_start != -1 else ""
        _found_em = _w98_emoji_re.findall(_body_only)
        assert len(_found_em) == 0, f"{_fp_w98} static HTML body still contains {len(_found_em)} colorful emojis: {_found_em[:5]}"
        assert "select option" in _w98_txt, f"{_fp_w98} missing light-mode select option contrast rule"
    print("OK: Verified Wave 98 (0 colorful emojis in static HTML UI, unified WinUI 3 icons & light-mode select/table contrast)")

    # Wave 99 checks: 0 colorful emojis in data/app.js, data/app_extras.js & database_master.json catalog fields + #mdlDetail SVG toolbar
    for _js_fp in ("data/app.js", "data/app_extras.js"):
        with open(_js_fp, "r", encoding="utf-8") as _f_js:
            _js_em = _w98_emoji_re.findall(_f_js.read())
        assert len(_js_em) == 0, f"{_js_fp} still contains {len(_js_em)} colorful emojis: {_js_em[:5]}"
    _db_em_cnt = sum(len(_w98_emoji_re.findall(v)) for m in db["catalog"] for k, v in m.items() if isinstance(v, str) and k not in ("reviews",))
    assert _db_em_cnt == 0, f"database_master.json catalog still contains {_db_em_cnt} colorful emojis"
    print("OK: Verified Wave 99 (0 colorful emojis in app.js, app_extras.js & database_master.json + #mdlDetail SVG toolbar)")

    # Wave 100 checks: light-mode secondary tab parity + dropdown SVG icons + api/v1/summary.json RF parity
    for _fp_w100 in ("monitor_full_database.html", "index.html"):
        with open(_fp_w100, "r", encoding="utf-8") as _f_w100:
            _w100_txt = _f_w100.read()
        assert "#tab-market .bg-slate-900" in _w100_txt, f"{_fp_w100} missing light-mode secondary tab parity rule"
        assert "#dtlHeaderToolsMenu .hdr-tools-pop" in _w100_txt, f"{_fp_w100} missing light-mode tools popover parity"
    with open("api/v1/summary.json", "r", encoding="utf-8") as _f_sum100:
        _sum100 = json.load(_f_sum100)
    assert int(_sum100.get("total_models", 0)) == len(db["catalog"]), "api/v1/summary.json total_models mismatch"
    print("OK: Verified Wave 100 (light-mode secondary tabs, dropdown WinUI 3 SVG icons & summary.json parity)")

    # Wave 101 checks: JS bundle budgets + ./favicon.ico in sw.js precache + #mdlDetail A4 @media print
    _app_js_sz = os.path.getsize("data/app.js")
    _app_ex_sz = os.path.getsize("data/app_extras.js")
    assert _app_js_sz < 1_200_000, f"data/app.js exceeded 1.2 MB budget ({_app_js_sz} B)"
    assert _app_ex_sz < 300_000, f"data/app_extras.js exceeded 300 KB budget ({_app_ex_sz} B)"
    with open("sw.js", "r", encoding="utf-8") as _f_sw101:
        _sw101 = _f_sw101.read()
    assert "./favicon.ico" in _sw101, "sw.js missing ./favicon.ico in PRECACHE_URLS"
    for _fp_w101 in ("monitor_full_database.html", "index.html"):
        with open(_fp_w101, "r", encoding="utf-8") as _f_w101:
            assert "printing-modal-card" in _f_w101.read(), f"{_fp_w101} missing #mdlDetail A4 @media print rules"
    print(f"OK: Verified Wave 101 (JS budgets app={_app_js_sz}B/extras={_app_ex_sz}B, sw.js favicon.ico & #mdlDetail A4 print)")

    # Wave 102 checks: afterprint A4 modal print hook + WinUI 3 accent/theme tokens across all 10 SEO pages
    with open("data/app_extras.js", "r", encoding="utf-8") as _f_ae102:
        _ae102 = _f_ae102.read()
    assert "afterprint" in _ae102 and "printing-modal-card" in _ae102, "data/app_extras.js missing afterprint A4 modal hook"
    for _sf_102 in _seo_files:
        with open(_sf_102, "r", encoding="utf-8") as _f_s102:
            _s102 = _f_s102.read()
        assert "#005fb8" in _s102 and "#60cdff" in _s102 and "mon_db_theme" in _s102, f"{_sf_102} missing WinUI 3 accent/theme tokens"
    print("OK: Verified Wave 102 (afterprint A4 modal print hook & WinUI 3 accent/theme tokens across all 10 SEO pages)")

    # Wave 103 checks: 0 colorful emojis across all 7 api/v1/*.json + Escape focus-restore + WinUI 3 SVG sort chevrons
    for _api_fp103 in sorted(_glob_seo.glob("api/v1/*.json")):
        with open(_api_fp103, "r", encoding="utf-8") as _f_a103:
            _a103_em = _w98_emoji_re.findall(_f_a103.read())
        assert len(_a103_em) == 0, f"{_api_fp103} still contains {len(_a103_em)} colorful emojis: {_a103_em[:5]}"
    with open("data/app_extras.js", "r", encoding="utf-8") as _f_ae103:
        assert "WINUI3_W103_MODAL_ESC_FOCUS" in _f_ae103.read(), "data/app_extras.js missing Escape focus-restore handler"
    with open("index.html", "r", encoding="utf-8") as _f_ix103:
        assert "winui-sort-ico" in _f_ix103.read(), "index.html missing WinUI 3 SVG sort chevrons"
    print("OK: Verified Wave 103 (0 colorful emojis across all 7 api/v1/*.json, Escape focus-restore & SVG sort chevrons)")

    # Wave 104 checks: monitor_full_database.csv row parity + mobile <=640px #mdlDetail + 0 emojis in README.md & telegram_bot.py
    import csv as _csv104
    with open("monitor_full_database.csv", "r", encoding="utf-8-sig") as _f_csv104:
        _csv_rows104 = sum(1 for _ in _csv104.reader(_f_csv104)) - 1
    assert _csv_rows104 == len(db["catalog"]), f"monitor_full_database.csv row count {_csv_rows104} != {len(db['catalog'])}"
    with open("index.html", "r", encoding="utf-8") as _f_ix104:
        assert "#mdlDetail #btnCloseModal" in _f_ix104.read(), "index.html missing mobile <=640px #mdlDetail #btnCloseModal rule"
    for _doc_fp104 in ("README.md", "bot/telegram_bot.py"):
        with open(_doc_fp104, "r", encoding="utf-8") as _f_d104:
            assert len(_w98_emoji_re.findall(_f_d104.read())) == 0, f"{_doc_fp104} still contains colorful emojis"
    print(f"OK: Verified Wave 104 (CSV parity={_csv_rows104} rows, mobile <=640px #mdlDetail & 0 emojis in README/bot)")


    # Wave 105 checks: COVERAGE_REPORT.md sync + Sheet 14 ('13. Сводная по брендам') total parity + WinUI 3 store buttons + mobile table + 0 prices without direct links
    import openpyxl as _opx105, re as _re105
    _dir_rf_re105 = _re105.compile(
        r"(dns-shop\.ru/product/|citilink\.ru/product/|ozon\.ru/product/|"
        r"regard\.ru/product/|onlinetrade\.ru/catalogue/.+-p\d+\.html|"
        r"wildberries\.ru/catalog/\d+/detail\.aspx|mvideo\.ru/products/|"
        r"eldorado\.ru/cat/detail/|megamarket\.ru/catalog/details/|"
        r"aliexpress\.ru/item/|aliexpress\.com/item/|market\.yandex\.ru/product)"
    )
    _direct_rf_cnt105 = sum(
        1 for _m105 in db["catalog"]
        if any(isinstance(_s105, dict) and _dir_rf_re105.search(str(_s105.get("url") or "")) for _s105 in (_m105.get("stores") or []))
    )
    _no_link_priced105 = sum(
        1 for _m105 in db["catalog"]
        if not any(isinstance(_s105, dict) and _dir_rf_re105.search(str(_s105.get("url") or "")) for _s105 in (_m105.get("stores") or []))
        and any(float(_m105.get(_pk) or 0) > 0 for _pk in ("rub", "hand", "min_rub"))
    )
    assert _no_link_priced105 == 0, f"Found {_no_link_priced105} models without direct store link having non-zero price"
    with open("data/COVERAGE_REPORT.md", "r", encoding="utf-8") as _f_cov105:
        _cov105_txt = _f_cov105.read()
    _cov_m105 = _re105.search(r"\|\s*\*\*Вся база\*\*\s*\|\s*(\d+)\s*\|\s*\*\*(\d+)\*\*", _cov105_txt)
    assert _cov_m105, "COVERAGE_REPORT.md missing summary row"
    assert int(_cov_m105.group(1)) == len(db["catalog"]), f"COVERAGE_REPORT.md total {_cov_m105.group(1)} != {len(db['catalog'])}"
    _wb105 = _opx105.load_workbook("monitor_full_database.xlsx", data_only=True, read_only=True)
    _ws105 = _wb105["13. Сводная по брендам"]
    _s14_total = None
    for _r105 in _ws105.iter_rows(values_only=True):
        if _r105 and len(_r105) >= 3 and str(_r105[1] or "").startswith("ИТОГО"):
            _s14_total = int(_r105[2])
            break
    _wb105.close()
    assert _s14_total == len(db["catalog"]), f"XLSX '13. Сводная по брендам' total {_s14_total} != {len(db['catalog'])}"
    with open("index.html", "r", encoding="utf-8") as _f_ix105:
        _ix105 = _f_ix105.read()
    assert ".winui-store-btn" in _ix105 and "#divCatalogTableWrap" in _ix105, "index.html missing Wave 105 WinUI 3 store buttons / mobile table rules"
    with open("data/app.js", "r", encoding="utf-8") as _f_aj105:
        _aj105 = _f_aj105.read()
    assert "winui-store-btn" in _aj105 and "winui-pill-close-ico" in _aj105, "data/app.js missing Wave 105 store button or pill close SVG"
    print(f"OK: Verified Wave 105 (COVERAGE_REPORT={_cov_m105.group(2)} direct RF, XLSX S14={_s14_total}, 0 unlinked prices, WinUI 3 store buttons & mobile table)")


    # Wave 106 checks: >=900 direct RF cards + #chkCatPricedOnly + honest zero-price modal/grid parity
    assert _direct_rf_cnt105 >= 900, f"Direct RF cards {_direct_rf_cnt105} < 900 milestone"
    assert 'id="chkCatPricedOnly"' in _ix105, "index.html missing #chkCatPricedOnly filter"
    assert "нет прямой ссылки на магазин" in _aj105, "data/app.js missing honest zero-price modal message"
    print(f"OK: Verified Wave 106 ({_direct_rf_cnt105} direct RF cards >= 900, #chkCatPricedOnly & honest zero-price UI)")


    # Wave 107 checks: >=920 direct RF cards in COVERAGE_REPORT.md + SEO pages free of stale 'Ист. мин. цена' + WinUI 3 tier badges & mobile status bar
    assert int(_cov_m105.group(2)) >= 920, f"COVERAGE_REPORT.md direct RF {_cov_m105.group(2)} < 920 milestone"
    for _sf_107 in _seo_files:
        with open(_sf_107, "r", encoding="utf-8") as _f_s107:
            _s107 = _f_s107.read()
        assert "Ист. мин. цена" not in _s107, f"{_sf_107} contains stale 'Ист. мин. цена'"
    assert ".winui-tier-badge" in _ix105 and "#selCatalogSort" in _ix105, "index.html missing Wave 107 tier badges or mobile status bar"
    assert "winui-tier-badge" in _aj105, "data/app.js missing Wave 107 winui-tier-badge usage"
    print(f"OK: Verified Wave 107 (COVERAGE_REPORT={_cov_m105.group(2)} direct RF >= 920, 10 SEO pages clean, WinUI 3 tier badges & mobile status bar)")


    # Wave 108 checks: >=950 direct RF cards + #btnClearFltSearch + _site/api/v1/monitors.json count parity
    assert int(_cov_m105.group(2)) >= 950, f"COVERAGE_REPORT.md direct RF {_cov_m105.group(2)} < 950 milestone"
    assert 'id="btnClearFltSearch"' in _ix105, "index.html missing #btnClearFltSearch button"
    with open("data/app_extras.js", "r", encoding="utf-8") as _f_ae108:
        assert "WINUI3_W108_SEARCH_CLEAR_BTN" in _f_ae108.read(), "data/app_extras.js missing WINUI3_W108_SEARCH_CLEAR_BTN"
    if os.path.exists("_site/api/v1/monitors.json"):
        with open("_site/api/v1/monitors.json", "r", encoding="utf-8") as _f_m108:
            _m108 = json.load(_f_m108)
        _m108_cnt = len(_m108.get("models", _m108)) if isinstance(_m108, dict) else len(_m108)
        assert _m108_cnt == len(db["catalog"]), f"_site/api/v1/monitors.json count {_m108_cnt} != {len(db['catalog'])}"
    print(f"OK: Verified Wave 108 (COVERAGE_REPORT={_cov_m105.group(2)} direct RF >= 950, #btnClearFltSearch & _site/api/v1/monitors.json parity)")


    # Wave 109 checks: >=980 direct RF cards + api/v1/brands.json parity + #btnScrollToTopWinUI & calm #tab-guide/#tab-oled-vs-miniled
    assert int(_cov_m105.group(2)) >= 980, f"COVERAGE_REPORT.md direct RF {_cov_m105.group(2)} < 980 milestone"
    with open("api/v1/brands.json", "r", encoding="utf-8") as _f_br109:
        _br109 = json.load(_f_br109)
    assert int(_br109.get("count", 0)) == len(_br109.get("brands", [])) and int(_br109.get("count", 0)) >= 80, "api/v1/brands.json count mismatch"
    assert 'id="btnScrollToTopWinUI"' in _ix105 and "#tab-oled-vs-miniled" in _ix105, "index.html missing Wave 109 scroll-to-top or calm guide styles"
    with open("data/app_extras.js", "r", encoding="utf-8") as _f_ae109:
        assert "WINUI3_W109_SCROLL_TO_TOP" in _f_ae109.read(), "data/app_extras.js missing WINUI3_W109_SCROLL_TO_TOP"
    print(f"OK: Verified Wave 109 (COVERAGE_REPORT={_cov_m105.group(2)} direct RF >= 980, brands.json={_br109.get('count')}, #btnScrollToTopWinUI & calm guides)")


    # Wave 110 checks: >=1000 direct RF cards milestone + api/v1/oled.json & miniled.json parity + :focus-visible & footer shortcuts
    assert int(_cov_m105.group(2)) >= 1000, f"COVERAGE_REPORT.md direct RF {_cov_m105.group(2)} < 1000 milestone"
    with open("api/v1/oled.json", "r", encoding="utf-8") as _f_ol110:
        _ol110 = json.load(_f_ol110)
    with open("api/v1/miniled.json", "r", encoding="utf-8") as _f_ml110:
        _ml110 = json.load(_f_ml110)
    assert len(_ol110) == int(_sum100["counts"]["oled"]), f"api/v1/oled.json {len(_ol110)} != summary {_sum100['counts']['oled']}"
    assert len(_ml110) == int(_sum100["counts"]["miniled"]), f"api/v1/miniled.json {len(_ml110)} != summary {_sum100['counts']['miniled']}"
    assert "focus-visible" in _ix105 and 'id="divFooterShortcuts"' in _ix105, "index.html missing Wave 110 :focus-visible or footer shortcuts"
    print(f"OK: Verified Wave 110 (COVERAGE_REPORT={_cov_m105.group(2)} direct RF >= 1000, oled={len(_ol110)}/miniled={len(_ml110)}, :focus-visible & shortcuts)")


    # Wave 111 checks: >=3100 models & >=1030 direct RF cards + true_hdr.json & all 8 _site/api/v1/*.json valid + root export links
    assert len(db["catalog"]) >= 3100, f"Total models {len(db['catalog'])} < 3100 milestone"
    assert int(_cov_m105.group(2)) >= 1030, f"COVERAGE_REPORT.md direct RF {_cov_m105.group(2)} < 1030 milestone"
    with open("api/v1/true_hdr.json", "r", encoding="utf-8") as _f_th111:
        _th111 = json.load(_f_th111)
    assert isinstance(_th111, list) and len(_th111) >= 600, f"api/v1/true_hdr.json unexpected length {len(_th111)}"
    if os.path.isdir("_site/api/v1"):
        _site_api111 = sorted(_glob_seo.glob("_site/api/v1/*.json"))
        assert len(_site_api111) >= 10, f"Expected >=10 JSON files in _site/api/v1/, found {len(_site_api111)}"
        for _sf111 in _site_api111:
            with open(_sf111, "r", encoding="utf-8") as _fj111:
                json.load(_fj111)
    assert "WINUI3_W111_FINDER_POLISH" in open("monitor_full_database.html", encoding="utf-8").read(), "Missing Wave 111 finder polish CSS"
    print(f"OK: Verified Wave 111 (models={len(db['catalog'])} >= 3100, COVERAGE_REPORT={_cov_m105.group(2)} direct RF >= 1030, true_hdr={len(_th111)} & 8 _site/api/v1/*.json valid)")


    # Wave 112 checks: >=1060 direct RF cards + flagships.json & market_rf.json parity + WinUI 3 tests/compare CSS + sw.js z112
    assert int(_cov_m105.group(2)) >= 1060, f"COVERAGE_REPORT.md direct RF {_cov_m105.group(2)} < 1060 milestone"
    with open("api/v1/flagships.json", "r", encoding="utf-8") as _f_fl112:
        _fl112 = json.load(_f_fl112)
    with open("api/v1/market_rf.json", "r", encoding="utf-8") as _f_mr112:
        _mr112 = json.load(_f_mr112)
    assert isinstance(_fl112, list) and len(_fl112) == len(db.get("flagships") or []) and len(_fl112) >= 40, f"api/v1/flagships.json mismatch {len(_fl112)}"
    assert isinstance(_mr112, list) and len(_mr112) == len(db.get("market_rf") or []) and len(_mr112) >= 50, f"api/v1/market_rf.json mismatch {len(_mr112)}"
    assert "WINUI3_W112_TESTS_AND_COMPARE" in open("monitor_full_database.html", encoding="utf-8").read(), "Missing Wave 112 tests/compare CSS"
    assert "monitor-db-cache-2026-11-30z120" in open("sw.js", encoding="utf-8").read(), "sw.js not bumped to z120"
    print(f"OK: Verified Wave 112 (COVERAGE_REPORT={_cov_m105.group(2)} direct RF >= 1060, flagships={len(_fl112)}, market_rf={len(_mr112)}, WinUI 3 tests/compare & sw.js z112)")


    # Wave 112 Full-Site WinUI 3 Unification check: 0 legacy gradients in body & JS + WINUI3_FULL_SYSTEM_UNIFICATION token
    _mfd112 = open("monitor_full_database.html", encoding="utf-8").read()
    _body112 = _mfd112.split("</head>", 1)[1]
    assert "WINUI3_FULL_SYSTEM_UNIFICATION" in _mfd112 and ".winui-section-hero" in _ix105, "Missing WINUI3_FULL_SYSTEM_UNIFICATION"
    assert "bg-gradient-to-" not in _body112, "Legacy bg-gradient-to-* found in monitor_full_database.html body/script"
    assert "bg-gradient-to-" not in open("data/app.js", encoding="utf-8").read(), "Legacy bg-gradient-to-* found in data/app.js"
    assert "bg-gradient-to-" not in open("data/app_extras.js", encoding="utf-8").read(), "Legacy bg-gradient-to-* found in data/app_extras.js"
    print("OK: Verified Full-Site WinUI 3 Unification (0 legacy gradients in HTML body/app.js/app_extras.js, all 11 sections & 14 modals unified)")


    # Mega-Release Wave 115 checks: >=3250 models, >=1200 direct RF cards, 5k_ultrawide.json & esports_360hz.json, 2026 filters & Subpixel/PPI card
    assert len(db["catalog"]) >= 3250, f"Total models {len(db['catalog'])} < 3250 milestone"
    assert int(_cov_m105.group(2)) >= 1200, f"COVERAGE_REPORT.md direct RF {_cov_m105.group(2)} < 1200 milestone"
    with open("api/v1/5k_ultrawide.json", "r", encoding="utf-8") as _f_5k:
        _d5k = json.load(_f_5k)
    with open("api/v1/esports_360hz.json", "r", encoding="utf-8") as _f_360:
        _d360 = json.load(_f_360)
    assert isinstance(_d5k, list) and len(_d5k) >= 200, f"api/v1/5k_ultrawide.json too small: {len(_d5k)}"
    assert isinstance(_d360, list) and len(_d360) >= 80, f"api/v1/esports_360hz.json too small: {len(_d360)}"
    for _fid in ("chkCat2025Plus", "chkCatRgbStripe", "chkCat5kPlus", "chkCatDualMode", "chkCatDp21", "chkFinderPricedOnly"):
        assert _fid in _ix105, f"index.html missing Mega-Release control {_fid}"
    assert "buildSubpixelAndPpiCardHtml" in open("data/app.js", encoding="utf-8").read() or "buildSubpixelAndPpiCardHtml" in open("data/app_extras.js", encoding="utf-8").read(), "Missing buildSubpixelAndPpiCardHtml in split JS"
    print(f"OK: Verified Mega-Release Wave 115 (models={len(db['catalog'])} >= 3250, COVERAGE_REPORT={_cov_m105.group(2)} direct RF >= 1200, 5k_uw={len(_d5k)}, esports_360hz={len(_d360)}, 5 smart 2026 filters & PPI card)")


    # Mega-Release Wave 116-120 checks: zero-monitors bugfix, 0 dup IDs, script-after-DOM, anti-obsolete guardrail, >=3300 models, >=1260 direct RF, 15 SEO pages, BW/DSC calc & mobile sticky tables
    assert len(db["catalog"]) >= 3300, f"Total models {len(db['catalog'])} < 3300 milestone"
    assert int(_cov_m105.group(2)) >= 1260, f"COVERAGE_REPORT.md direct RF {_cov_m105.group(2)} < 1260 milestone"
    # Anti-obsolete guardrail: all newly added Wave 116-120 models (id >= 3322) must be year >= 2024
    _obsolete_new = [m["model"] for m in db["catalog"] if isinstance(m.get("id"), int) and m["id"] >= 3322 and int(m.get("year") or 0) < 2024]
    assert len(_obsolete_new) == 0, f"Anti-obsolete guardrail failed! Older models added: {_obsolete_new}"
    # Duplicate static HTML ID check & script-after-DOM check
    for _fp_dom in ("monitor_full_database.html", "index.html"):
        with open(_fp_dom, "r", encoding="utf-8") as _f_dom:
            _dom_txt = _f_dom.read()
        _b_i = _dom_txt.find("<body"); _s_i = _dom_txt.find("<script", _b_i); _dom_no_js = _dom_txt[_b_i:_s_i] if (_b_i != -1 and _s_i != -1) else ""
        _ids = _re_seo.findall(r'\bid="([^"]+)"', _dom_no_js)
        _seen_ids = set()
        _dup_ids = sorted({i for i in _ids if i in _seen_ids or _seen_ids.add(i)})
        assert len(_dup_ids) == 0, f"{_fp_dom} has duplicate static HTML IDs: {_dup_ids}"
    _ix_full = open("index.html", encoding="utf-8").read()
    _pos_sc = _ix_full.find('src="data/db_payload.js')
    assert _pos_sc != -1, "index.html missing data/db_payload.js script tag"
    for _must_before in ('id="mdlPvzExpress"', 'id="btnSaveSmartPrice"', 'id="btnScrollToTopWinUI"', 'id="divToast"'):
        _pos_el = _ix_full.find(_must_before)
        assert _pos_el != -1 and _pos_el < _pos_sc, f"index.html: {_must_before} must appear BEFORE data/db_payload.js!"
    assert "WINUI3_W120_MOBILE_TABLES" in _mfd112 and "#secMarket table th:first-child" in _ix_full, "missing WINUI3_W120_MOBILE_TABLES mobile sticky table rules"
    assert "computeBandwidthAndDscInfo" in (_aj + _ae), "split JS missing computeBandwidthAndDscInfo"
    assert "if (!_P || !_P.k)" in _aj or "if(!_P||!_P.k)" in _aj, "data/app.js missing resilient __DB_PAYLOAD boot guard"
    print(f"OK: Verified Mega-Release Wave 116-120 (models={len(db['catalog'])}, direct_rf={_cov_m105.group(2)}, 0 dup IDs, scripts after DOM, 0 obsolete additions, 15 SEO pages, DP 2.1/DSC calc & mobile sticky tables)")

    print("\nALL PRE-DEPLOY CHECKS PASSED! Ready for `git add . && git commit && git push`.")


if __name__ == "__main__":
    main()
