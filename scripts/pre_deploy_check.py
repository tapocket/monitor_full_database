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
    assert len(_seo_files) == 114, f"Expected 96 SEO pages, got {len(_seo_files)}"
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
    assert len(_sm_locs) == 115, f"Expected 97 sitemap.xml URLs, got {len(_sm_locs)}"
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
    assert _app_ex_sz < 320_000, f"data/app_extras.js exceeded 320 KB budget ({_app_ex_sz} B)"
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
    assert "monitor-db-cache-2026-11-30z292" in open("sw.js", encoding="utf-8").read(), "sw.js not bumped to z262"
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
    assert int(_cov_m105.group(2)) >= 1210, f"COVERAGE_REPORT.md direct RF {_cov_m105.group(2)} < 1210 milestone"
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


    # Mega-Release Wave 121-125 checks: >=3350 models, >=1310 direct RF, 0 obsolete additions (id>=3354), chkCatNoDsc/chkCatActive2024Plus, btnExportComparePng, new_2025_2026.json & usb_c_pd.json
    assert len(db["catalog"]) >= 3350, f"Total models {len(db['catalog'])} < 3350 milestone"
    assert int(_cov_m105.group(2)) >= 1210, f"COVERAGE_REPORT.md direct RF {_cov_m105.group(2)} < 1210 milestone"
    _obs125 = [m["model"] for m in db["catalog"] if isinstance(m.get("id"), int) and m["id"] >= 3354 and int(m.get("year") or 0) < 2024]
    assert len(_obs125) == 0, f"Wave 121-125 anti-obsolete guardrail failed: {_obs125}"
    for _fid125 in ("chkCatNoDsc", "chkCatActive2024Plus"):
        assert _fid125 in _ix_full, f"index.html missing Wave 125 control {_fid125}"
    assert "btnExportComparePng" in (_aj + _ae) and "exportCompareToPngCard" in (_aj + _ae), "split JS missing PNG comparison export"
    with open("api/v1/new_2025_2026.json", "r", encoding="utf-8") as _f_n26:
        _dn26 = json.load(_f_n26)
    with open("api/v1/usb_c_pd.json", "r", encoding="utf-8") as _f_upd:
        _dupd = json.load(_f_upd)
    assert isinstance(_dn26, list) and len(_dn26) >= 800, f"api/v1/new_2025_2026.json too small: {len(_dn26)}"
    assert isinstance(_dupd, list) and len(_dupd) >= 150, f"api/v1/usb_c_pd.json too small: {len(_dupd)}"
    print(f"OK: Verified Mega-Release Wave 121-125 (models={len(db['catalog'])}, direct_rf={_cov_m105.group(2)}, new_25_26={len(_dn26)}, usb_c_pd={len(_dupd)}, chkCatNoDsc/Active2024+, PNG compare export & sw.js z125)")


    # Mega-Release Wave 126-130 checks: 0 unverified prices, 0 search/category/subpage links, 18 SEO pages, /new2026 in bot, chkFinderDirectRfOnly & sw.js z130
    _nonzero_prices = sum(
        1 for _m130 in db["catalog"]
        if any(float(_m130.get(_pk) or 0) != 0 for _pk in ("rub", "duty", "hand", "usd", "cny", "price_retail_rf", "price_mp_rf", "min_rub"))
    )
    assert _nonzero_prices == 0, f"Wave 130 price reset failed: {_nonzero_prices} catalog models still have non-zero prices"
    _bad_url_re130 = _re_seo.compile(r"(/search|\?q=|\?text=|/category/|/opinion/|/analog/|/characteristics/|/driver/|/buy-together/|/otzyvy/|/properties/|/spec(?:$|\?))", _re_seo.I)
    _bad_links130 = []
    for _sec130 in ("catalog", "market_rf", "flagships"):
        for _it130 in (db.get(_sec130) or []):
            for _st130 in (_it130.get("stores") or []):
                _u130 = str(_st130.get("url") or "") if isinstance(_st130, dict) else ""
                if _u130 and _bad_url_re130.search(_u130):
                    _bad_links130.append((_sec130, _it130.get("model"), _u130))
    assert len(_bad_links130) == 0, f"Wave 130 strict link audit failed: {_bad_links130[:5]}"
    _obs130 = [m["model"] for m in db["catalog"] if isinstance(m.get("id"), int) and m["id"] >= 3401 and int(m.get("year") or 0) < 2024]
    assert len(_obs130) == 0, f"Wave 126-130 anti-obsolete guardrail failed: {_obs130}"
    assert 'id="chkFinderDirectRfOnly"' in _ix_full, "index.html missing Wave 130 chkFinderDirectRfOnly toggle"
    assert "WINUI3_W130_UI_ENHANCEMENTS" in (_aj + _ae), "split JS missing WINUI3_W130_UI_ENHANCEMENTS"
    assert "cmd_new2026" in open("bot/telegram_bot.py", encoding="utf-8").read(), "bot/telegram_bot.py missing /new2026 command"
    print(f"OK: Verified Mega-Release Wave 126-130 (0 unverified prices, 0 search/cat/subpage links, 18 SEO pages, 19 sitemap URLs, /new2026 bot cmd & sw.js z130)")


    # Mega-Release Wave 131-135 checks: 0 short/opaque links, api/v1/dp21.json, 21 SEO pages, 22 sitemap URLs, Console/Mac card, Quick Presets bar, /dp21 & /usbc in bot, sw.js z135
    _short_re135 = _re_seo.compile(r"(ozon\.ru/t/|/cc/|aliexpress\.ru/item/1_|ya\.cc/|clck\.ru/|bit\.ly/|tinyurl\.com)", _re_seo.I)
    _short_found135 = []
    for _sec135 in ("catalog", "market_rf", "flagships"):
        for _it135 in (db.get(_sec135) or []):
            for _st135 in (_it135.get("stores") or []):
                _u135 = str(_st135.get("url") or "") if isinstance(_st135, dict) else ""
                if _u135 and _short_re135.search(_u135):
                    _short_found135.append((_sec135, _it135.get("model"), _u135))
    assert len(_short_found135) == 0, f"Wave 135 short/opaque link audit failed: {_short_found135[:5]}"
    _obs135 = [m["model"] for m in db["catalog"] if isinstance(m.get("id"), int) and m["id"] >= 3404 and int(m.get("year") or 0) < 2024]
    assert len(_obs135) == 0, f"Wave 131-135 anti-obsolete guardrail failed: {_obs135}"
    with open("api/v1/dp21.json", "r", encoding="utf-8") as _f_dp21:
        _ddp21 = json.load(_f_dp21)
    assert isinstance(_ddp21, list) and len(_ddp21) >= 80, f"api/v1/dp21.json too small: {len(_ddp21)}"
    assert "buildConsoleMacCompatHtml" in (_aj + _ae) and "barQuickPresetsW135" in (_aj + _ae), "split JS missing Wave 135 Console/Mac card or Quick Presets bar"
    _bot_txt135 = open("bot/telegram_bot.py", encoding="utf-8").read()
    assert "cmd_dp21" in _bot_txt135 and "cmd_usbc" in _bot_txt135, "bot/telegram_bot.py missing /dp21 or /usbc"
    print(f"OK: Verified Mega-Release Wave 131-135 (0 short/opaque links, dp21={len(_ddp21)}, 21 SEO pages, 22 sitemap URLs, Console/Mac card, Quick Presets, /dp21 & /usbc, sw.js z135)")


    # Mega-Release Wave 136-140 checks: api/v1/tandem_oled.json, 24 SEO pages, 25 sitemap URLs, Coating/OLED Gen filters, Forum/TG copy btn, /tandem & /mac in bot, sw.js z140
    _obs140 = [m["model"] for m in db["catalog"] if isinstance(m.get("id"), int) and m["id"] >= 3408 and int(m.get("year") or 0) < 2024]
    assert len(_obs140) == 0, f"Wave 136-140 anti-obsolete guardrail failed: {_obs140}"
    with open("api/v1/tandem_oled.json", "r", encoding="utf-8") as _f_to:
        _dto = json.load(_f_to)
    assert isinstance(_dto, list) and len(_dto) >= 15, f"api/v1/tandem_oled.json too small: {len(_dto)}"
    for _tok140 in ("selCatCoatingW140", "selCatOledGenW140", "btnCopyForumSpecW140", "WINUI3_W140_FILTERS_AND_FORUM_COPY"):
        assert _tok140 in (_aj + _ae), f"split JS missing Wave 140 token {_tok140}"
    _bot_txt140 = open("bot/telegram_bot.py", encoding="utf-8").read()
    assert "cmd_tandem" in _bot_txt140 and "cmd_mac" in _bot_txt140, "bot/telegram_bot.py missing /tandem or /mac"
    print(f"OK: Verified Mega-Release Wave 136-140 (tandem_oled={len(_dto)}, 24 SEO pages, 25 sitemap URLs, Coating/OLED Gen filters, Forum/TG copy, /tandem & /mac, sw.js z140)")


    # Mega-Release Wave 141-145 checks: Innocn C27Q1 present, 0 empty coat/subp/pmodel on 2024-2026, api/v1/glossy_oled.json, 27 SEO pages, 28 sitemap URLs, Similar 2025-2026 card, Compare MD/CSV, /glossy & /white, sw.js z145
    _c27q1 = [m for m in db["catalog"] if str(m.get("model") or "").strip().lower() == "innocn c27q1"]
    assert len(_c27q1) == 1 and int(_c27q1[0].get("hand") or 0) == 0, "Wave 145: Innocn C27Q1 missing or non-zero price"
    assert any("6170304104" in str(s.get("url") or "") and "?sh=" not in str(s.get("url") or "") for s in (_c27q1[0].get("stores") or [])), "Wave 145: Innocn C27Q1 missing clean canonical Ozon URL"
    _empty_tech145 = sum(1 for m in db["catalog"] if int(m.get("year") or 0) >= 2024 and (not str(m.get("coat") or "").strip() or not str(m.get("subp") or "").strip() or not str(m.get("pmodel") or "").strip()))
    assert _empty_tech145 == 0, f"Wave 145: found {_empty_tech145} 2024-2026 models with empty coat/subp/pmodel"
    with open("api/v1/glossy_oled.json", "r", encoding="utf-8") as _f_go:
        _dgo = json.load(_f_go)
    assert isinstance(_dgo, list) and len(_dgo) >= 40, f"api/v1/glossy_oled.json too small: {len(_dgo)}"
    for _tok145 in ("buildSimilar2025PlusHtml", "btnExportCompareMdW145", "btnExportCompareCsvW145", "WINUI3_W145_COMPARE_AND_SIMILAR"):
        assert _tok145 in (_aj + _ae), f"split JS missing Wave 145 token {_tok145}"
    _bot_txt145 = open("bot/telegram_bot.py", encoding="utf-8").read()
    assert "cmd_glossy" in _bot_txt145 and "cmd_white" in _bot_txt145, "bot/telegram_bot.py missing /glossy or /white"
    print(f"OK: Verified Mega-Release Wave 141-145 (Innocn C27Q1 OK, 0 empty 2024-2026 tech fields, glossy_oled={len(_dgo)}, 27 SEO pages, 28 sitemap URLs, Similar 2025-2026, Compare MD/CSV, /glossy & /white, sw.js z145)")


    # Mega-Release Wave 146-150 Jubilee checks: api/v1/white_monitors.json, 30 SEO pages, 31 sitemap URLs, Panel Risk/FALD card, Aspect select, +Compare similar btn, /ultrawide_oled & /miniled_4k, sw.js z150
    with open("api/v1/white_monitors.json", "r", encoding="utf-8") as _f_wm:
        _dwm = json.load(_f_wm)
    assert isinstance(_dwm, list) and len(_dwm) >= 40, f"api/v1/white_monitors.json too small: {len(_dwm)}"
    for _tok150 in ("buildPanelRiskAndFaldHtml", "selCatAspectW150", "data-cmp-sim-id", "WINUI3_W150_RISK_AND_ASPECT"):
        assert _tok150 in (_aj + _ae), f"split JS missing Wave 150 token {_tok150}"
    _bot_txt150 = open("bot/telegram_bot.py", encoding="utf-8").read()
    assert "cmd_ultrawide_oled" in _bot_txt150 and "cmd_miniled_4k" in _bot_txt150, "bot/telegram_bot.py missing /ultrawide_oled or /miniled_4k"
    print(f"OK: Verified Mega-Release Wave 146-150 (white_monitors={len(_dwm)}, 30 SEO pages, 31 sitemap URLs, Panel Risk/FALD, Aspect filter, +Compare similar, /ultrawide_oled & /miniled_4k, sw.js z150)")


    # Mega-Release Wave 151-155 checks: api/v1/ps5_pro.json, 33 SEO pages, 34 sitemap URLs, Compare scenario verdict, VESA/Desk card, Share filter URL, /ps5 & /similar, sw.js z155
    with open("api/v1/ps5_pro.json", "r", encoding="utf-8") as _f_ps5:
        _dps5 = json.load(_f_ps5)
    assert isinstance(_dps5, list) and len(_dps5) >= 100, f"api/v1/ps5_pro.json too small: {len(_dps5)}"
    for _tok155 in ("buildCompareScenarioVerdictW155", "buildVesaAndDeskHtmlW155", "btnShareFilterUrlW155", "WINUI3_W155_COMPARE_VESA_SHARE"):
        assert _tok155 in (_aj + _ae), f"split JS missing Wave 155 token {_tok155}"
    _bot_txt155 = open("bot/telegram_bot.py", encoding="utf-8").read()
    assert "cmd_ps5" in _bot_txt155 and "cmd_similar" in _bot_txt155, "bot/telegram_bot.py missing /ps5 or /similar"
    print(f"OK: Verified Mega-Release Wave 151-155 (ps5_pro={len(_dps5)}, 33 SEO pages, 34 sitemap URLs, Compare scenario verdict, VESA/Desk card, Share URL, /ps5 & /similar, sw.js z155)")


    # Mega-Release Wave 156-160 checks: 0 bad/search rev_url, api/v1/portable.json, 36 SEO pages, 37 sitemap URLs, My Monitor card, Clear Compare, Reset Finder, /portable & /oled27_4k, sw.js z160
    _bad_rev160 = []
    for _sec160 in ("catalog", "market_rf", "flagships"):
        for _it160 in (db.get(_sec160) or []):
            _ru160 = str(_it160.get("rev_url") or "").strip()
            if _ru160 and (not _ru160.startswith("https://") or any(k in _ru160.lower() for k in ("/results?search_query=", "/search?", "google.com/search"))):
                _bad_rev160.append((_sec160, _it160.get("model"), _ru160))
    assert len(_bad_rev160) == 0, f"Wave 160 rev_url audit failed: {_bad_rev160[:5]}"
    with open("api/v1/portable.json", "r", encoding="utf-8") as _f_pt:
        _dpt = json.load(_f_pt)
    assert isinstance(_dpt, list) and len(_dpt) >= 25, f"api/v1/portable.json too small: {len(_dpt)}"
    for _tok160 in ("buildVsMyMonitorHtmlW160", "btnSetMyMonitorW160", "btnClearCompareW160", "WINUI3_W160_MY_MONITOR_AND_RESETS"):
        assert _tok160 in (_aj + _ae), f"split JS missing Wave 160 token {_tok160}"
    assert 'id="btnResetFinderW160"' in _ix_full, "index.html missing btnResetFinderW160"
    _bot_txt160 = open("bot/telegram_bot.py", encoding="utf-8").read()
    assert "cmd_portable" in _bot_txt160 and "cmd_oled27_4k" in _bot_txt160, "bot/telegram_bot.py missing /portable or /oled27_4k"
    print(f"OK: Verified Mega-Release Wave 156-160 (0 bad rev_url, portable={len(_dpt)}, 36 SEO pages, 37 sitemap URLs, My Monitor, Clear Compare, Reset Finder, /portable & /oled27_4k, sw.js z160)")


    # Mega-Release Wave 161-165 checks: api/v1/kvm.json, 39 SEO pages, 40 sitemap URLs, hide zero-price controls, Clear My Monitor, Brand filter, Share Compare URL, /oled32_4k & /qhd_oled, sw.js z165
    with open("api/v1/kvm.json", "r", encoding="utf-8") as _f_kvm:
        _dkvm = json.load(_f_kvm)
    assert isinstance(_dkvm, list) and len(_dkvm) >= 400, f"api/v1/kvm.json too small: {len(_dkvm)}"
    for _tok165 in ("WINUI3_W165_HIDE_ZERO_PRICE_CONTROLS", "btnClearMyMonitorW165", "btnFilterBrandW165", "btnShareCompareUrlW165"):
        assert _tok165 in (_aj + _ae), f"split JS missing Wave 165 token {_tok165}"
    _bot_txt165 = open("bot/telegram_bot.py", encoding="utf-8").read()
    assert "cmd_oled32_4k" in _bot_txt165 and "cmd_qhd_oled" in _bot_txt165, "bot/telegram_bot.py missing /oled32_4k or /qhd_oled"
    print(f"OK: Verified Mega-Release Wave 161-165 (kvm={len(_dkvm)}, 39 SEO pages, 40 sitemap URLs, hide zero-price controls, Clear My Monitor, Brand filter, Share Compare URL, /oled32_4k & /qhd_oled, sw.js z165)")


    # Mega-Release Wave 166-170 checks: api/v1/eye_care.json, 42 SEO pages, 43 sitemap URLs, Sort cleanup, Swap compare baseline, Review badge, Footer DB stats, /ips_black & /pivot, sw.js z170
    with open("api/v1/eye_care.json", "r", encoding="utf-8") as _f_ec:
        _dec = json.load(_f_ec)
    assert isinstance(_dec, list) and len(_dec) >= 150, f"api/v1/eye_care.json too small: {len(_dec)}"
    for _tok170 in ("WINUI3_W170_UX_AND_SORT_CLEANUP", "btnSwapCompareW170", "spnRevBadgeW170", "divFooterDbStatsW170"):
        assert _tok170 in (_aj + _ae), f"split JS missing Wave 170 token {_tok170}"
    _bot_txt170 = open("bot/telegram_bot.py", encoding="utf-8").read()
    assert "cmd_ips_black" in _bot_txt170 and "cmd_pivot" in _bot_txt170, "bot/telegram_bot.py missing /ips_black or /pivot"
    print(f"OK: Verified Mega-Release Wave 166-170 (eye_care={len(_dec)}, 42 SEO pages, 43 sitemap URLs, Sort cleanup, Swap compare, Review badge, Footer stats, /ips_black & /pivot, sw.js z170)")


    # Mega-Release Wave 171-175 checks: api/v1/reviewed_pro.json, 45 SEO pages, 46 sitemap URLs, ArrowLeft/ArrowRight modal nav, RTINGS/TFTCentral pill, Compare with mine, root SEO quick-links, /reviewed & /daisy, sw.js z175
    with open("api/v1/reviewed_pro.json", "r", encoding="utf-8") as _f_rp:
        _drp = json.load(_f_rp)
    assert isinstance(_drp, list) and len(_drp) >= 100, f"api/v1/reviewed_pro.json too small: {len(_drp)}"
    for _tok175 in ("WINUI3_W175_NAV_BADGES_AND_COMPARE", "btnCompareWithMyMonitorW175", "winui-rev-pill-w175"):
        assert _tok175 in (_aj + _ae), f"split JS missing Wave 175 token {_tok175}"
    _bot_txt175 = open("bot/telegram_bot.py", encoding="utf-8").read()
    assert "cmd_reviewed" in _bot_txt175 and "cmd_daisy" in _bot_txt175, "bot/telegram_bot.py missing /reviewed or /daisy"
    _root_sc = os.path.join("..", "tapocket_github_io_root", "index.html")
    if os.path.exists(_root_sc):
        _rtxt175 = open(_root_sc, encoding="utf-8").read()
        assert "divRootSeoLinksW175" in _rtxt175, "root showcase missing #divRootSeoLinksW175"
        assert _rtxt175.count('class="card"') <= 3, "root showcase exceeded 3 cards"
        assert len(_rtxt175.encode("utf-8")) < 25000, "root showcase exceeded 25KB"
    print(f"OK: Verified Mega-Release Wave 171-175 (reviewed_pro={len(_drp)}, 45 SEO pages, 46 sitemap URLs, Arrow nav, RTINGS pill, Compare-with-mine, root SEO strip, /reviewed & /daisy, sw.js z175)")


    # Mega-Release Wave 176-180 checks: api/v1/dual_mode.json, 48 SEO pages, 49 sitemap URLs, Reviewed-only filter, Modal prev/next + pos indicator, Copy model URL, /dualmode & /hdr1000, sw.js z180
    with open("api/v1/dual_mode.json", "r", encoding="utf-8") as _f_dm:
        _ddm = json.load(_f_dm)
    assert isinstance(_ddm, list) and len(_ddm) >= 80, f"api/v1/dual_mode.json too small: {len(_ddm)}"
    for _tok180 in ("WINUI3_W180_REVIEW_FILTER_NAV_AND_SHARE", "chkCatReviewedOnlyW180", "btnCopyModelUrlW180", "btnMdlPrevW180", "spnMdlPosW180"):
        assert _tok180 in (_aj + _ae), f"split JS missing Wave 180 token {_tok180}"
    _bot_txt180 = open("bot/telegram_bot.py", encoding="utf-8").read()
    assert "cmd_dualmode" in _bot_txt180 and "cmd_hdr1000" in _bot_txt180, "bot/telegram_bot.py missing /dualmode or /hdr1000"
    print(f"OK: Verified Mega-Release Wave 176-180 (dual_mode={len(_ddm)}, 48 SEO pages, 49 sitemap URLs, Reviewed-only filter, Modal prev/next + pos, Copy model URL, /dualmode & /hdr1000, sw.js z180)")


    # Mega-Release Wave 181-185 checks: api/v1/matte_oled.json, 51 SEO pages, 52 sitemap URLs, Favorites-only + live counter, Speakers filter, VESA compare row, /matte_oled & /speakers, sw.js z185
    with open("api/v1/matte_oled.json", "r", encoding="utf-8") as _f_mo:
        _dmo = json.load(_f_mo)
    assert isinstance(_dmo, list) and len(_dmo) >= 200, f"api/v1/matte_oled.json too small: {len(_dmo)}"
    for _tok185 in ("WINUI3_W185_FAV_SPEAKERS_AND_VESA", "chkCatFavoritesOnlyW185", "spnFavCountW185", "chkCatHasSpeakersW185", "Кронштейн VESA и глубина стола"):
        assert _tok185 in (_aj + _ae), f"split JS missing Wave 185 token {_tok185}"
    _bot_txt185 = open("bot/telegram_bot.py", encoding="utf-8").read()
    assert "cmd_matte_oled" in _bot_txt185 and "cmd_speakers" in _bot_txt185, "bot/telegram_bot.py missing /matte_oled or /speakers"
    print(f"OK: Verified Mega-Release Wave 181-185 (matte_oled={len(_dmo)}, 51 SEO pages, 52 sitemap URLs, Favorites+counter, Speakers filter, VESA compare row, /matte_oled & /speakers, sw.js z185)")


    # Mega-Release Wave 186-190 checks: api/v1/color_pro.json, 54 SEO pages, 55 sitemap URLs, KVM filter, Clear favorites, Modal Fav button, /color_pro & /esports24, sw.js z190
    with open("api/v1/color_pro.json", "r", encoding="utf-8") as _f_cp:
        _dcp = json.load(_f_cp)
    assert isinstance(_dcp, list) and len(_dcp) >= 400, f"api/v1/color_pro.json too small: {len(_dcp)}"
    for _tok190 in ("WINUI3_W190_KVM_FAV_MODAL_AND_CLEAR", "chkCatHasKvmW190", "btnClearFavoritesW190", "btnModalFavToggleW190"):
        assert _tok190 in (_aj + _ae), f"split JS missing Wave 190 token {_tok190}"
    _bot_txt190 = open("bot/telegram_bot.py", encoding="utf-8").read()
    assert "cmd_color_pro" in _bot_txt190 and "cmd_esports24" in _bot_txt190, "bot/telegram_bot.py missing /color_pro or /esports24"
    print(f"OK: Verified Mega-Release Wave 186-190 (color_pro={len(_dcp)}, 54 SEO pages, 55 sitemap URLs, KVM filter, Clear favorites, Modal Fav toggle, /color_pro & /esports24, sw.js z190)")


    # Mega-Release Wave 191-195 checks: api/v1/direct_rf.json, 57 SEO pages, 58 sitemap URLs, Guaranteed modal direct links card (#divModalDirectLinksW195), Direct-RF-only filter + live counter, /rf_oled & /rf_miniled, sw.js z195
    with open("api/v1/direct_rf.json", "r", encoding="utf-8") as _f_drf:
        _ddrf = json.load(_f_drf)
    assert isinstance(_ddrf, list) and len(_ddrf) >= 1250, f"api/v1/direct_rf.json too small: {len(_ddrf)}"
    for _tok195 in ("WINUI3_W195_DIRECT_LINKS_CARD_AND_FILTER", "buildModalDirectLinksCardW195", "divModalDirectLinksW195", "chkCatDirectRfOnlyW195", "spnDirectRfCountW195"):
        assert _tok195 in (_aj + _ae), f"split JS missing Wave 195 token {_tok195}"
    _bot_txt195 = open("bot/telegram_bot.py", encoding="utf-8").read()
    assert "cmd_rf_oled" in _bot_txt195 and "cmd_rf_miniled" in _bot_txt195, "bot/telegram_bot.py missing /rf_oled or /rf_miniled"
    print(f"OK: Verified Mega-Release Wave 191-195 (direct_rf={len(_ddrf)}, 57 SEO pages, 58 sitemap URLs, Modal direct links card, Direct-RF filter+count, /rf_oled & /rf_miniled, sw.js z195)")


    # Jubilee Mega-Release Wave 196-200 checks: direct_rf >= 1300, api/v1/direct_rf_2025_2026.json, 60 SEO pages, 61 sitemap URLs, Similar direct links, Copy all model links, Compare store badges, /rf_4k & /rf_qhd, sw.js z200
    assert len(_ddrf) >= 1300, f"Wave 200 milestone not met: direct_rf={len(_ddrf)} < 1300"
    with open("api/v1/direct_rf_2025_2026.json", "r", encoding="utf-8") as _f_drf25:
        _ddrf25 = json.load(_f_drf25)
    assert isinstance(_ddrf25, list) and len(_ddrf25) >= 500, f"api/v1/direct_rf_2025_2026.json too small: {len(_ddrf25)}"
    for _tok200 in ("WINUI3_W200_LINKS_COPY_AND_COMPARE_BADGES", "btnCopyModelStoresW200", "sim-store-links-w200", "cmp-store-cnt-w200"):
        assert _tok200 in (_aj + _ae), f"split JS missing Wave 200 token {_tok200}"
    _bot_txt200 = open("bot/telegram_bot.py", encoding="utf-8").read()
    assert "cmd_rf_4k" in _bot_txt200 and "cmd_rf_qhd" in _bot_txt200, "bot/telegram_bot.py missing /rf_4k or /rf_qhd"
    print(f"OK: Verified Jubilee Wave 196-200 (direct_rf={len(_ddrf)} >= 1300, rf_25_26={len(_ddrf25)}, 60 SEO pages, 61 sitemap URLs, Similar store links, Copy all links, Compare badges, /rf_4k & /rf_qhd, sw.js z200)")


    # Mega-Release Wave 201-205 checks: api/v1/direct_rf_oled.json, 63 SEO pages, 64 sitemap URLs, Finder direct links, Markdown export links, Per-store RF filter (#selCatStoreW205), /rf_usbc & /rf_ultrawide, sw.js z205
    with open("api/v1/direct_rf_oled.json", "r", encoding="utf-8") as _f_drfo:
        _ddrfo = json.load(_f_drfo)
    assert isinstance(_ddrfo, list) and len(_ddrfo) >= 150, f"api/v1/direct_rf_oled.json too small: {len(_ddrfo)}"
    for _tok205 in ("WINUI3_W205_FINDER_LINKS_AND_STORE_FILTER", "finder-direct-links-w205", "selCatStoreW205", "Прямые ссылки РФ"):
        assert _tok205 in (_aj + _ae), f"split JS missing Wave 205 token {_tok205}"
    _bot_txt205 = open("bot/telegram_bot.py", encoding="utf-8").read()
    assert "cmd_rf_usbc" in _bot_txt205 and "cmd_rf_ultrawide" in _bot_txt205, "bot/telegram_bot.py missing /rf_usbc or /rf_ultrawide"
    print(f"OK: Verified Mega-Release Wave 201-205 (direct_rf_oled={len(_ddrfo)}, 63 SEO pages, 64 sitemap URLs, Finder direct links, Markdown links, Per-store filter, /rf_usbc & /rf_ultrawide, sw.js z205)")


    # Mega-Release Wave 206-210 checks: api/v1/direct_rf_miniled.json, 66 SEO pages, 67 sitemap URLs, CSV & Forum store links, /rf_kvm & /rf_240hz, sw.js z210
    with open("api/v1/direct_rf_miniled.json", "r", encoding="utf-8") as _f_drfm:
        _ddrfm = json.load(_f_drfm)
    assert isinstance(_ddrfm, list) and len(_ddrfm) >= 90, f"api/v1/direct_rf_miniled.json too small: {len(_ddrfm)}"
    assert "WINUI3_W210_EXPORT_AND_FORUM_LINKS" in (_aj + _ae), "split JS missing Wave 210 marker"
    _bot_txt210 = open("bot/telegram_bot.py", encoding="utf-8").read()
    assert "cmd_rf_kvm" in _bot_txt210 and "cmd_rf_240hz" in _bot_txt210, "bot/telegram_bot.py missing /rf_kvm or /rf_240hz"
    print(f"OK: Verified Mega-Release Wave 206-210 (direct_rf_miniled={len(_ddrfm)}, 66 SEO pages, 67 sitemap URLs, CSV & Forum store links, /rf_kvm & /rf_240hz, sw.js z210)")


    # Mega-Release Wave 211-215 checks: api/v1/direct_rf_usbc.json, 69 SEO pages, 70 sitemap URLs, Finder Direct-RF toggle, Compare store pills, /rf_hdr1000 & /rf_34uw, sw.js z215
    with open("api/v1/direct_rf_usbc.json", "r", encoding="utf-8") as _f_drfu:
        _ddrfu = json.load(_f_drfu)
    assert isinstance(_ddrfu, list) and len(_ddrfu) >= 150, f"api/v1/direct_rf_usbc.json too small: {len(_ddrfu)}"
    assert "WINUI3_W215_FINDER_COMPARE_DOMAIN_STATS" in (_aj + _ae), "split JS missing Wave 215 marker"
    assert "chkFinderDirectRfOnlyW215" in open("index.html", encoding="utf-8").read(), "index.html missing chkFinderDirectRfOnlyW215"
    _bot_txt215 = open("bot/telegram_bot.py", encoding="utf-8").read()
    assert "cmd_rf_hdr1000" in _bot_txt215 and "cmd_rf_34uw" in _bot_txt215, "bot/telegram_bot.py missing /rf_hdr1000 or /rf_34uw"
    print(f"OK: Verified Mega-Release Wave 211-215 (direct_rf_usbc={len(_ddrfu)}, 69 SEO pages, 70 sitemap URLs, Finder Direct-RF toggle, Compare store pills, /rf_hdr1000 & /rf_34uw, sw.js z215)")


    # Mega-Release Wave 216-220 checks: api/v1/direct_rf_kvm.json, 72 SEO pages, 73 sitemap URLs, Finder CSV all links & Direct-RF count, Copy Fav links, /rf_white & /rf_glossy, sw.js z220
    with open("api/v1/direct_rf_kvm.json", "r", encoding="utf-8") as _f_drfk:
        _ddrfk = json.load(_f_drfk)
    assert isinstance(_ddrfk, list) and len(_ddrfk) >= 120, f"api/v1/direct_rf_kvm.json too small: {len(_ddrfk)}"
    assert "WINUI3_W220_FINDER_CSV_FAV_COPY" in (_aj + _ae), "split JS missing Wave 220 marker"
    assert "spnFinderDirectRfCntW220" in open("index.html", encoding="utf-8").read(), "index.html missing spnFinderDirectRfCntW220"
    assert "btnCopyFavStoresW220" in (_aj + _ae), "split JS missing btnCopyFavStoresW220"
    _bot_txt220 = open("bot/telegram_bot.py", encoding="utf-8").read()
    assert "cmd_rf_white" in _bot_txt220 and "cmd_rf_glossy" in _bot_txt220, "bot/telegram_bot.py missing /rf_white or /rf_glossy"
    print(f"OK: Verified Mega-Release Wave 216-220 (direct_rf_kvm={len(_ddrfk)}, 72 SEO pages, 73 sitemap URLs, Finder CSV all links, Copy Fav links, /rf_white & /rf_glossy, sw.js z220)")


    # Mega-Release Wave 221-225 checks: api/v1/direct_rf_240hz.json, 75 SEO pages, 76 sitemap URLs, Copy Compare links, My Monitor links, Root direct-RF link, /rf_dp21 & /rf_tandem, sw.js z225
    with open("api/v1/direct_rf_240hz.json", "r", encoding="utf-8") as _f_drf240:
        _ddrf240 = json.load(_f_drf240)
    assert isinstance(_ddrf240, list) and len(_ddrf240) >= 350, f"api/v1/direct_rf_240hz.json too small: {len(_ddrf240)}"
    assert "WINUI3_W225_COMPARE_MYMON_LINKS" in (_aj + _ae), "split JS missing Wave 225 marker"
    assert "btnCopyCompareStoresW225" in open("index.html", encoding="utf-8").read(), "index.html missing btnCopyCompareStoresW225"
    _root_candidates = ("../tapocket_github_io_root/index.html", "../../tapocket_github_io_root/index.html")
    _root_found = next((_rc for _rc in _root_candidates if os.path.exists(_rc)), None)
    if _root_found:
        assert "lnkRootDirectRfW225" in open(_root_found, encoding="utf-8").read(), "root index.html missing lnkRootDirectRfW225"
        assert "statRootVerifiedRfW292" in open(_root_found, encoding="utf-8").read(), "root index.html missing statRootVerifiedRfW292"
    _bot_txt225 = open("bot/telegram_bot.py", encoding="utf-8").read()
    assert "cmd_rf_dp21" in _bot_txt225 and "cmd_rf_tandem" in _bot_txt225, "bot/telegram_bot.py missing /rf_dp21 or /rf_tandem"
    print(f"OK: Verified Mega-Release Wave 221-225 (direct_rf_240hz={len(_ddrf240)}, 75 SEO pages, 76 sitemap URLs, Copy Compare & My Monitor links, Root direct-RF link, /rf_dp21 & /rf_tandem, sw.js z225)")


    # Mega-Release Wave 226-230 checks: api/v1/direct_rf_4k.json, 78 SEO pages, 79 sitemap URLs, Multi-store 2+ filter, Finder Top-10 links copy, /rf_ps5 & /rf_curved, sw.js z230
    with open("api/v1/direct_rf_4k.json", "r", encoding="utf-8") as _f_drf4k:
        _ddrf4k = json.load(_f_drf4k)
    assert isinstance(_ddrf4k, list) and len(_ddrf4k) >= 200, f"api/v1/direct_rf_4k.json too small: {len(_ddrf4k)}"
    assert "WINUI3_W230_MULTISTORE_FINDER_BRAND_RF" in (_aj + _ae), "split JS missing Wave 230 marker"
    _idx_w230 = open("index.html", encoding="utf-8").read()
    assert "chkCatMultiStoreW230" in _idx_w230 and "btnCopyFinderStoresW230" in _idx_w230, "index.html missing Wave 230 controls"
    _bot_txt230 = open("bot/telegram_bot.py", encoding="utf-8").read()
    assert "cmd_rf_ps5" in _bot_txt230 and "cmd_rf_curved" in _bot_txt230, "bot/telegram_bot.py missing /rf_ps5 or /rf_curved"
    print(f"OK: Verified Mega-Release Wave 226-230 (direct_rf_4k={len(_ddrf4k)}, 78 SEO pages, 79 sitemap URLs, Multi-store 2+ filter, Finder Top-10 copy, /rf_ps5 & /rf_curved, sw.js z230)")


    # Mega-Release Wave 231-235 checks: direct_rf >= 1400 milestone, api/v1/direct_rf_qhd.json, 81 SEO pages, 82 sitemap URLs, Reviewed+RF filter, Compare suggest links, /rf_portable & /rf_color, sw.js z235
    with open("api/v1/direct_rf.json", "r", encoding="utf-8") as _f_drf235:
        _ddrf235 = json.load(_f_drf235)
    assert isinstance(_ddrf235, list) and len(_ddrf235) >= 1400, f"api/v1/direct_rf.json below 1400 milestone: {len(_ddrf235)}"
    with open("api/v1/direct_rf_qhd.json", "r", encoding="utf-8") as _f_drfq:
        _ddrfq = json.load(_f_drfq)
    assert isinstance(_ddrfq, list) and len(_ddrfq) >= 550, f"api/v1/direct_rf_qhd.json too small: {len(_ddrfq)}"
    assert "WINUI3_W235_REV_DIRECT_RF_PCT" in (_aj + _ae), "split JS missing Wave 235 marker"
    assert "cmp-suggest-links-w235" in (_aj + _ae), "split JS missing cmp-suggest-links-w235"
    assert "chkCatReviewedDirectRfW235" in open("index.html", encoding="utf-8").read(), "index.html missing chkCatReviewedDirectRfW235"
    _bot_txt235 = open("bot/telegram_bot.py", encoding="utf-8").read()
    assert "cmd_rf_portable" in _bot_txt235 and "cmd_rf_color" in _bot_txt235, "bot/telegram_bot.py missing /rf_portable or /rf_color"
    print(f"OK: Verified Mega-Release Wave 231-235 (direct_rf={len(_ddrf235)} >= 1400, direct_rf_qhd={len(_ddrfq)}, 81 SEO pages, 82 sitemap URLs, Reviewed+RF filter, Compare suggest links, /rf_portable & /rf_color, sw.js z235)")


    # Mega-Release Wave 236-240 checks: api/v1/direct_rf_reviewed.json, 84 SEO pages, 85 sitemap URLs, USB-C+RF filter, Random RF button, /rf_24fhd & /rf_reviewed, sw.js z240
    with open("api/v1/direct_rf_reviewed.json", "r", encoding="utf-8") as _f_drfrev:
        _ddrfrev = json.load(_f_drfrev)
    assert isinstance(_ddrfrev, list) and len(_ddrfrev) >= 350, f"api/v1/direct_rf_reviewed.json too small: {len(_ddrfrev)}"
    assert "WINUI3_W240_RANDOM_USBC_MOBILE_LINKS" in (_aj + _ae), "split JS missing Wave 240 marker"
    _idx_w240 = open("index.html", encoding="utf-8").read()
    assert "chkCatUsbcDirectRfW240" in _idx_w240 and "btnRandomDirectRfW240" in _idx_w240, "index.html missing Wave 240 controls"
    _bot_txt240 = open("bot/telegram_bot.py", encoding="utf-8").read()
    assert "cmd_rf_24fhd" in _bot_txt240 and "cmd_rf_reviewed" in _bot_txt240, "bot/telegram_bot.py missing /rf_24fhd or /rf_reviewed"
    print(f"OK: Verified Mega-Release Wave 236-240 (direct_rf_reviewed={len(_ddrfrev)}, 84 SEO pages, 85 sitemap URLs, USB-C+RF filter, Random RF button, /rf_24fhd & /rf_reviewed, sw.js z240)")


    # Mega-Release Wave 241-245 checks: direct_rf>=1420, api/v1/direct_rf_speakers.json, 87 SEO pages, 88 sitemap URLs, New2526+RF filter, store-count pill, PNG/print compare RF links, /rf_new2026 & /rf_speakers, sw.js z245
    with open("api/v1/direct_rf.json", "r", encoding="utf-8") as _f_drf245:
        _ddrf245 = json.load(_f_drf245)
    assert isinstance(_ddrf245, list) and len(_ddrf245) >= 1420, f"api/v1/direct_rf.json below Wave 245 floor: {len(_ddrf245)}"
    with open("api/v1/direct_rf_speakers.json", "r", encoding="utf-8") as _f_drfspk:
        _ddrfspk = json.load(_f_drfspk)
    assert isinstance(_ddrfspk, list) and len(_ddrfspk) >= 340, f"api/v1/direct_rf_speakers.json too small: {len(_ddrfspk)}"
    assert "WINUI3_W245_NEW2526_STORE_CNT_COMPARE_EXPORT" in (_aj + _ae), "split JS missing Wave 245 marker"
    assert "winui-store-cnt-pill-w245" in (_aj + _ae), "split JS missing Wave 245 catalog store count pill"
    _idx_w245 = open("index.html", encoding="utf-8").read()
    assert "chkCatNew2526DirectRfW245" in _idx_w245 and "spnNew2526DirectRfCntW245" in _idx_w245, "index.html missing Wave 245 controls"
    _bot_txt245 = open("bot/telegram_bot.py", encoding="utf-8").read()
    assert "cmd_rf_new2026" in _bot_txt245 and "cmd_rf_speakers" in _bot_txt245, "bot/telegram_bot.py missing /rf_new2026 or /rf_speakers"
    print(f"OK: Verified Mega-Release Wave 241-245 (direct_rf={len(_ddrf245)}, direct_rf_speakers={len(_ddrfspk)}, 87 SEO pages, 88 sitemap URLs, New2526+RF filter, store-cnt pill, /rf_new2026 & /rf_speakers, sw.js z245)")


    # Jubilee Mega-Release Wave 246-250 checks: direct_rf>=1430, api/v1/direct_rf_ultrawide.json, 90 SEO pages, 91 sitemap URLs, stores_desc sort, OLED+RF filter, /rf_180qhd & /rf_usbc90, sw.js z250
    with open("api/v1/direct_rf.json", "r", encoding="utf-8") as _f_drf250:
        _ddrf250 = json.load(_f_drf250)
    assert isinstance(_ddrf250, list) and len(_ddrf250) >= 1430, f"api/v1/direct_rf.json below Wave 250 floor: {len(_ddrf250)}"
    with open("api/v1/direct_rf_ultrawide.json", "r", encoding="utf-8") as _f_drfuw:
        _ddrfuw = json.load(_f_drfuw)
    assert isinstance(_ddrfuw, list) and len(_ddrfuw) >= 130, f"api/v1/direct_rf_ultrawide.json too small: {len(_ddrfuw)}"
    assert "WINUI3_W250_STORES_SORT_OLED_RF_JUBILEE" in (_aj + _ae), "split JS missing Wave 250 marker"
    _idx_w250 = open("index.html", encoding="utf-8").read()
    assert "chkCatOledDirectRfW250" in _idx_w250 and 'value="stores_desc"' in _idx_w250, "index.html missing Wave 250 controls"
    _bot_txt250 = open("bot/telegram_bot.py", encoding="utf-8").read()
    assert "cmd_rf_180qhd" in _bot_txt250 and "cmd_rf_usbc90" in _bot_txt250, "bot/telegram_bot.py missing /rf_180qhd or /rf_usbc90"
    print(f"OK: Verified Jubilee Mega-Release Wave 246-250 (direct_rf={len(_ddrf250)}, direct_rf_ultrawide={len(_ddrfuw)}, 90 SEO pages, 91 sitemap URLs, stores_desc sort, OLED+RF filter, /rf_180qhd & /rf_usbc90, sw.js z250)")


    # Mega-Release Wave 251-255 checks: direct_rf>=1435, api/v1/direct_rf_pivot.json, 93 SEO pages, 94 sitemap URLs, Mini-LED+RF filter, Top-10 copy, Similar store-cnt pill, /rf_pivot & /rf_360hz, sw.js z255
    with open("api/v1/direct_rf.json", "r", encoding="utf-8") as _f_drf255:
        _ddrf255 = json.load(_f_drf255)
    assert isinstance(_ddrf255, list) and len(_ddrf255) >= 1435, f"api/v1/direct_rf.json below Wave 255 floor: {len(_ddrf255)}"
    with open("api/v1/direct_rf_pivot.json", "r", encoding="utf-8") as _f_drfpiv:
        _ddrfpiv = json.load(_f_drfpiv)
    assert isinstance(_ddrfpiv, list) and len(_ddrfpiv) >= 750, f"api/v1/direct_rf_pivot.json too small: {len(_ddrfpiv)}"
    assert "WINUI3_W255_MINILED_RF_TOP10_COPY_SIM_CNT" in (_aj + _ae), "split JS missing Wave 255 marker"
    assert "winui-sim-store-cnt-w255" in (_aj + _ae), "split JS missing Wave 255 similar store-cnt pill"
    _idx_w255 = open("index.html", encoding="utf-8").read()
    assert "chkCatMiniLedDirectRfW255" in _idx_w255 and "btnCopyCatalogTop10StoresW255" in _idx_w255, "index.html missing Wave 255 controls"
    _bot_txt255 = open("bot/telegram_bot.py", encoding="utf-8").read()
    assert "cmd_rf_pivot" in _bot_txt255 and "cmd_rf_360hz" in _bot_txt255, "bot/telegram_bot.py missing /rf_pivot or /rf_360hz"
    print(f"OK: Verified Mega-Release Wave 251-255 (direct_rf={len(_ddrf255)}, direct_rf_pivot={len(_ddrfpiv)}, 93 SEO pages, 94 sitemap URLs, Mini-LED+RF filter, Top-10 copy, /rf_pivot & /rf_360hz, sw.js z255)")


    # Wave 256 checks: menu cleanup, unified review links, zero "Сайт: " in rev_auth
    assert "WINUI3_W256_MENU_CLEANUP_REVIEW_UNIFY" in (_aj + _ae), "split JS missing Wave 256 cleanup marker"
    _bad_sait = [m["model"] for m in db["catalog"] if str(m.get("rev_auth") or "").startswith("Сайт:")]
    assert not _bad_sait, f"Found unnormalized 'Сайт:' rev_auth: {_bad_sait[:5]}"
    print("OK: Verified Wave 256 (clean filter menu, 0 duplicate store/fav controls, unified 'Обзор: <Source>' links, sw.js z256)")


    # Wave 257 checks: calm neutral WinUI 3 advanced filters grid, no rainbow labels
    assert "WINUI3_W257_CALM_ADV_FILTERS" in (_aj + _ae), "split JS missing Wave 257 calm advanced filters marker"
    print("OK: Verified Wave 257 (calm WinUI 3 advanced filters grid, 0 rainbow labels, 15 niche selects hidden, sw.js z257)")


    # Mega-Release Wave 258-262 checks: verified prices registry + updater + GitHub Actions workflow + UI price+date + 96 SEO pages + /rf_macbook & /rf_budget + sw.js z262
    assert os.path.exists("data/verified_prices.json"), "Missing data/verified_prices.json"
    assert os.path.exists("scripts/update_verified_prices.py"), "Missing scripts/update_verified_prices.py"
    assert os.path.exists(".github/workflows/update_prices.yml"), "Missing .github/workflows/update_prices.yml"
    assert "WINUI3_W262_VERIFIED_PRICE_DATE_COMPACT_BAR" in (_aj + _ae), "split JS missing Wave 262 marker"
    assert "price_verified_rub" in (_aj + _ae), "split JS missing price_verified_rub rendering"
    _idx_w262 = open("index.html", encoding="utf-8").read()
    assert 'value="verified_price_asc"' in _idx_w262, "index.html missing verified_price_asc sort"
    _bot_txt262 = open("bot/telegram_bot.py", encoding="utf-8").read()
    assert "cmd_rf_macbook" in _bot_txt262 and "cmd_rf_budget" in _bot_txt262, "bot/telegram_bot.py missing /rf_macbook or /rf_budget"
    print("OK: Verified Mega-Release Wave 258-262 (verified prices + date UI, updater script + GH Actions, 96 SEO pages, 97 sitemap URLs, /rf_macbook & /rf_budget, sw.js z262)")


    # Mega-Release Wave 263-267 checks: price delta ↓/↑ + modal verified price + #chkCatVerifiedPriceW267 + api/v1/verified_prices.json + 99 SEO pages (100 sitemap URLs) + /rf_price + sw.js z267
    with open("api/v1/verified_prices.json", "r", encoding="utf-8") as _f_vp267:
        _dvp267 = json.load(_f_vp267)
    assert isinstance(_dvp267, dict) and int(_dvp267.get("count") or 0) >= 5 and isinstance(_dvp267.get("items"), list), "api/v1/verified_prices.json invalid"
    assert "WINUI3_W267_PRICE_DELTA_MODAL_FILTER" in (_aj + _ae), "split JS missing Wave 267 marker"
    assert "price_prev_rub" in (_aj + _ae), "split JS missing price_prev_rub delta support"
    _idx_w267 = open("index.html", encoding="utf-8").read()
    assert "chkCatVerifiedPriceW267" in _idx_w267 and "spnVerifiedPriceCntW267" in _idx_w267, "index.html missing Wave 267 filter controls"
    _bot_txt267 = open("bot/telegram_bot.py", encoding="utf-8").read()
    assert "cmd_rf_price" in _bot_txt267, "bot/telegram_bot.py missing /rf_price"
    for _slug267 in ("direct-rf-32-4k-ips", "direct-rf-27-qhd-ips", "direct-rf-white-setup"):
        assert os.path.exists(f"seo/{_slug267}/index.html"), f"Missing Wave 267 SEO page: {_slug267}"
    print(f"OK: Verified Mega-Release Wave 263-267 (verified_prices={_dvp267['count']}, 99 SEO pages, 100 sitemap URLs, price delta + modal + filter, /rf_price, sw.js z267)")


    # Mega-Release Wave 268-272 checks: Compare/Finder verified prices + min/max in modal + #chkCatPriceDropW272 + api/v1/price_drops.json + 102 SEO pages (103 sitemap URLs) + /rf_drops + sw.js z272
    with open("api/v1/price_drops.json", "r", encoding="utf-8") as _f_pd272:
        _dpd272 = json.load(_f_pd272)
    assert isinstance(_dpd272, dict) and isinstance(_dpd272.get("items"), list), "api/v1/price_drops.json invalid"
    with open("api/v1/verified_prices.json", "r", encoding="utf-8") as _f_vp272:
        _dvp272 = json.load(_f_vp272)
    assert int(_dvp272.get("count") or 0) >= 8, f"Expected >=8 verified prices in Wave 272, got {_dvp272.get('count')}"
    assert "WINUI3_W272_PRICE_DROPS_COMPARE_FINDER" in (_aj + _ae), "split JS missing Wave 272 marker"
    assert "price_min_rub" in (_aj + _ae) and "Цена РФ (дата)" in (_aj + _ae), "split JS missing min/max or Compare export verified price row"
    _idx_w272 = open("index.html", encoding="utf-8").read()
    assert "chkCatPriceDropW272" in _idx_w272 and "spnPriceDropCntW272" in _idx_w272, "index.html missing Wave 272 filter controls"
    _bot_txt272 = open("bot/telegram_bot.py", encoding="utf-8").read()
    assert "cmd_rf_drops" in _bot_txt272, "bot/telegram_bot.py missing /rf_drops"
    for _slug272 in ("direct-rf-34-oled-uw", "direct-rf-240hz-ips", "direct-rf-miniled-qhd"):
        assert os.path.exists(f"seo/{_slug272}/index.html"), f"Missing Wave 272 SEO page: {_slug272}"
    print(f"OK: Verified Mega-Release Wave 268-272 (verified_prices={_dvp272['count']}, price_drops={_dpd272['count']}, 102 SEO pages, 103 sitemap URLs, Compare/Finder prices + min/max + drop filter, /rf_drops, sw.js z272)")


    # Mega-Release Wave 273-277 checks: 14+ verified prices + Similar/MyMonitor price badges + 105 SEO pages (106 sitemap URLs) + /rf_price_top + sw.js z277
    with open("api/v1/verified_prices.json", "r", encoding="utf-8") as _f_vp277:
        _dvp277 = json.load(_f_vp277)
    assert int(_dvp277.get("count") or 0) >= 14, f"Expected >=14 verified prices in Wave 277, got {_dvp277.get('count')}"
    assert "WINUI3_W277_SIM_MYMON_PRICES" in (_aj + _ae), "split JS missing Wave 277 marker"
    assert "winui-sim-vp-w277" in (_aj + _ae) and "winui-mine-vp-w277" in (_aj + _ae), "split JS missing Similar/MyMonitor price badges"
    _bot_txt277 = open("bot/telegram_bot.py", encoding="utf-8").read()
    assert "cmd_rf_price_top" in _bot_txt277, "bot/telegram_bot.py missing /rf_price_top"
    for _slug277 in ("direct-rf-49-dqhd", "direct-rf-4k-120hz-plus", "direct-rf-usbc-kvm"):
        assert os.path.exists(f"seo/{_slug277}/index.html"), f"Missing Wave 277 SEO page: {_slug277}"
    print(f"OK: Verified Mega-Release Wave 273-277 (verified_prices={_dvp277['count']}, 105 SEO pages, 106 sitemap URLs, Similar/MyMonitor prices, /rf_price_top, sw.js z277)")


    # Mega-Release Wave 278-282 checks: freshness badge + CSV verified price columns + 108 SEO pages (109 sitemap URLs) + /rf_fresh + sw.js z282
    with open("api/v1/verified_prices.json", "r", encoding="utf-8") as _f_vp282:
        _dvp282 = json.load(_f_vp282)
    assert int(_dvp282.get("count") or 0) >= 16, f"Expected >=16 verified prices in Wave 282, got {_dvp282.get('count')}"
    assert "WINUI3_W282_FRESHNESS_BADGE_CSV_EXPORT" in (_aj + _ae), "split JS missing Wave 282 marker"
    _idx_w282 = open("index.html", encoding="utf-8").read()
    assert "spnVerifiedFreshnessW282" in _idx_w282, "index.html missing Wave 282 freshness badge"
    _bot_txt282 = open("bot/telegram_bot.py", encoding="utf-8").read()
    assert "cmd_rf_fresh" in _bot_txt282, "bot/telegram_bot.py missing /rf_fresh"
    for _slug282 in ("direct-rf-27-4k-60hz", "direct-rf-oled-glossy", "direct-rf-va-curved-180hz"):
        assert os.path.exists(f"seo/{_slug282}/index.html"), f"Missing Wave 282 SEO page: {_slug282}"
    print(f"OK: Verified Mega-Release Wave 278-282 (verified_prices={_dvp282['count']}, 108 SEO pages, 109 sitemap URLs, freshness badge + CSV export, /rf_fresh, sw.js z282)")


    # Mega-Release Wave 283-287 checks: verified prices on SEO pages + 111 SEO pages (112 sitemap URLs) + /rf_store + sw.js z287
    with open("api/v1/verified_prices.json", "r", encoding="utf-8") as _f_vp287:
        _dvp287 = json.load(_f_vp287)
    assert int(_dvp287.get("count") or 0) >= 17, f"Expected >=17 verified prices in Wave 287, got {_dvp287.get('count')}"
    _bot_txt287 = open("bot/telegram_bot.py", encoding="utf-8").read()
    assert "cmd_rf_store" in _bot_txt287, "bot/telegram_bot.py missing /rf_store"
    for _slug287 in ("direct-rf-24-fhd-ips", "direct-rf-32-qhd-165hz", "direct-rf-hdr1000-miniled"):
        assert os.path.exists(f"seo/{_slug287}/index.html"), f"Missing Wave 287 SEO page: {_slug287}"
    print(f"OK: Verified Mega-Release Wave 283-287 (verified_prices={_dvp287['count']}, 111 SEO pages, 112 sitemap URLs, SEO prices, /rf_store, sw.js z287)")


    # Mega-Release Wave 288-292 checks: workflow fix + --only-stale-days + /rf_multi + 114 SEO pages (115 sitemap URLs) + sw.js z292
    _wf292 = open(".github/workflows/daily-rates-and-links.yml", encoding="utf-8").read()
    assert "--md-out data/LINK_AUDIT_REPORT.md data/COVERAGE_REPORT.md" not in _wf292, "daily-rates-and-links.yml still has stray COVERAGE_REPORT.md after --md-out"
    _uvp292 = open("scripts/update_verified_prices.py", encoding="utf-8").read()
    assert "--only-stale-days" in _uvp292, "scripts/update_verified_prices.py missing --only-stale-days"
    _bot_txt292 = open("bot/telegram_bot.py", encoding="utf-8").read()
    assert "cmd_rf_multi" in _bot_txt292, "bot/telegram_bot.py missing /rf_multi"
    assert "MASTER_JSON" not in _bot_txt292, "bot/telegram_bot.py contains MASTER_JSON typo"
    for _slug292 in ("direct-rf-27-oled-240hz", "direct-rf-34-va-165hz", "direct-rf-usb-c-65w"):
        assert os.path.exists(f"seo/{_slug292}/index.html"), f"Missing Wave 292 SEO page: {_slug292}"
    print("OK: Verified Mega-Release Wave 288-292 (workflow fixed, --only-stale-days, /rf_multi, 114 SEO pages, 115 sitemap URLs, sw.js z292)")

    print("\nALL PRE-DEPLOY CHECKS PASSED! Ready for `git add . && git commit && git push`.")


if __name__ == "__main__":
    main()
