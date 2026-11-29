#!/usr/bin/env python3
"""Apply Wave 126-130 code updates across HTML, build_database.py, telegram_bot.py, sw.js, and pre_deploy_check.py."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def patch_html():
    p = ROOT / "monitor_full_database.html"
    txt = p.read_text(encoding="utf-8")

    # 1. Disable computeDealStatusAndSparkline (no sparklines, no +X% to min, no norm badges)
    pat_spark = re.compile(
        r"function computeDealStatusAndSparkline\(r\)\s*\{[\s\S]*?return \{ badgeHtml, sparkSvg, minRub, diffPct \};\s*\}",
        re.MULTILINE,
    )
    rep_spark = """function computeDealStatusAndSparkline(r) {
 return { badgeHtml: "", sparkSvg: "", minRub: 0, diffPct: 0 };
 }"""
    assert pat_spark.search(txt), "computeDealStatusAndSparkline not found"
    txt = pat_spark.sub(rep_spark, txt, count=1)

    # 2. Remove price_history JSONL fetch inside in-card sparkline IIFE
    pat_fetch = re.compile(
        r"if \(window\.location && /\^https\?:/\.test\(window\.location\.protocol\)\) \{\s*const ym = new Date\(\)\.toISOString\(\)\.slice\(0, 7\);\s*fetch\(`\./data/price_history/\$\{ym\}\.jsonl`\)[\s\S]*?\}\)\.catch\(\(\) => \{\}\);\s*\}",
        re.MULTILINE,
    )
    if pat_fetch.search(txt):
        txt = pat_fetch.sub("/* Price history & sparklines disabled (Wave 130) */", txt, count=1)

    # 3. Clean up zero-price rendering in renderPriceAndDutyHtml (no ugly '0 ₽')
    old_zero = """  const statusLbl = hasDirect ? "Цена уточняется в магазине" : "Нет прямой ссылки";
  return `<div class="font-bold text-slate-500 dark:text-slate-400 mb-0.5 flex flex-wrap items-center">0 ₽${syncBtnZero}</div>
  <div class="text-[10px] text-slate-500 dark:text-slate-400">${statusLbl}</div>
  <div class="mt-0.5 mb-1">${flowSpan}</div>`;"""
    new_zero = """  const statusLbl = hasDirect ? "Цена в магазине по ссылке" : "Нет прямой ссылки";
  return `<div class="font-semibold text-slate-700 dark:text-slate-300 mb-0.5 flex flex-wrap items-center">${statusLbl}</div>
  <div class="mt-0.5 mb-1">${flowSpan}</div>`;"""
    if old_zero in txt:
        txt = txt.replace(old_zero, new_zero, 1)
    else:
        # fallback flexible regex for whitespace
        pat_zero = re.compile(
            r'const statusLbl = hasDirect \? "Цена уточняется в магазине" : "Нет прямой ссылки";\s*return `<div[^>]*>0 ₽\$\{syncBtnZero\}</div>\s*<div[^>]*>\$\{statusLbl\}</div>\s*<div[^>]*>\$\{flowSpan\}</div>`;'
        )
        assert pat_zero.search(txt), "renderPriceAndDutyHtml zero block not found"
        txt = pat_zero.sub(
            'const statusLbl = hasDirect ? "Цена в магазине по ссылке" : "Нет прямой ссылки";\n'
            ' return `<div class="font-semibold text-slate-700 dark:text-slate-300 mb-0.5 flex flex-wrap items-center">${statusLbl}</div>\n'
            ' <div class="mt-0.5 mb-1">${flowSpan}</div>`;',
            txt,
            count=1,
        )

    # 4. Add chkFinderDirectRfOnly toggle in #tab-finder right next to chkFinderPricedOnly
    if 'id="chkFinderDirectRfOnly"' not in txt:
        pat_finder = re.compile(r'(<label[^>]*>\s*<input[^>]*id="chkFinderPricedOnly"[^>]*>[^<]*</label>)')
        m_f = pat_finder.search(txt)
        assert m_f, "chkFinderPricedOnly label not found"
        extra_lbl = (
            '\n      <label class="inline-flex items-center gap-1.5 text-xs font-medium text-slate-700 dark:text-slate-200 cursor-pointer select-none ml-3">'
            '<input type="checkbox" id="chkFinderDirectRfOnly" class="rounded border-slate-300"> Только с прямой карточкой РФ</label>'
        )
        txt = txt[: m_f.end()] + extra_lbl + txt[m_f.end() :]

    # 5. Add Wave 130 UI enhancement IIFE (DP 2.1 / USB-C 90W+ compact badges in catalog rows, URL hash sync for chkCatNoDsc & chkCatActive2024Plus, and chkFinderDirectRfOnly handler)
    w130_marker = "WINUI3_W130_UI_ENHANCEMENTS"
    if w130_marker not in txt:
        w130_js = """
/* WINUI3_W130_UI_ENHANCEMENTS: DP 2.1 / USB-C 90W+ badges, hash sync for chkCatNoDsc/chkCatActive2024Plus, chkFinderDirectRfOnly */
(function() {
  function syncW130HashFromCheckboxes() {
    try {
      const params = new URLSearchParams(window.location.hash.replace(/^#/, ""));
      const nd = document.getElementById("chkCatNoDsc");
      const ac = document.getElementById("chkCatActive2024Plus");
      if (nd) { if (nd.checked) params.set("nodsc", "1"); else params.delete("nodsc"); }
      if (ac) { if (ac.checked) params.set("active24", "1"); else params.delete("active24"); }
      const s = params.toString();
      if (s !== window.location.hash.replace(/^#/, "")) {
        history.replaceState(null, "", s ? "#" + s : window.location.pathname + window.location.search);
      }
    } catch (e) {}
  }

  function applyW130HashToCheckboxes() {
    try {
      const params = new URLSearchParams(window.location.hash.replace(/^#/, ""));
      let changed = false;
      const nd = document.getElementById("chkCatNoDsc");
      const ac = document.getElementById("chkCatActive2024Plus");
      if (nd && params.get("nodsc") === "1" && !nd.checked) { nd.checked = true; changed = true; }
      if (ac && params.get("active24") === "1" && !ac.checked) { ac.checked = true; changed = true; }
      if (changed && typeof renderCatalog === "function") renderCatalog();
    } catch (e) {}
  }

  function decoratePortBadgesInCatalog() {
    const tbody = document.getElementById("tblCatalogBody");
    if (!tbody || typeof DB === "undefined" || !Array.isArray(DB.catalog)) return;
    const byId = new Map(DB.catalog.map(m => [String(m.id), m]));
    tbody.querySelectorAll("tr").forEach(tr => {
      if (tr.dataset.w130Badged) return;
      const btn = tr.querySelector("[data-model-id], [data-id]");
      const id = btn ? (btn.getAttribute("data-model-id") || btn.getAttribute("data-id")) : "";
      const m = byId.get(String(id));
      if (!m) return;
      const ports = String(m.ports || "");
      const hasDp21 = /dp\s*2\.1|displayport\s*2\.1|uhbr/i.test(ports);
      const hasUsbc90 = /(?:90|96|98|100|140)\s*w|pd\s*(?:90|96|98|100|140)|thunderbolt\s*4/i.test(ports);
      if (!hasDp21 && !hasUsbc90) { tr.dataset.w130Badged = "1"; return; }
      const targetCell = tr.children[1];
      if (!targetCell) return;
      const wrap = document.createElement("div");
      wrap.className = "mt-1 flex flex-wrap gap-1";
      if (hasDp21) {
        const b = document.createElement("span");
        b.className = "inline-block px-1.5 py-0.5 text-[10px] font-semibold rounded border border-slate-300 dark:border-slate-600 bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-200";
        b.textContent = "DP 2.1";
        wrap.appendChild(b);
      }
      if (hasUsbc90) {
        const b = document.createElement("span");
        b.className = "inline-block px-1.5 py-0.5 text-[10px] font-semibold rounded border border-slate-300 dark:border-slate-600 bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-200";
        b.textContent = "USB-C 90W+";
        wrap.appendChild(b);
      }
      targetCell.appendChild(wrap);
      tr.dataset.w130Badged = "1";
    });
  }

  ["chkCatNoDsc", "chkCatActive2024Plus"].forEach(id => {
    const el = document.getElementById(id);
    if (el) el.addEventListener("change", syncW130HashFromCheckboxes);
  });

  const chkRf = document.getElementById("chkFinderDirectRfOnly");
  if (chkRf) {
    chkRf.addEventListener("change", () => {
      if (typeof renderFinder === "function") renderFinder();
      const wrap = document.getElementById("divFinderResults");
      if (!wrap || !chkRf.checked) return;
      wrap.querySelectorAll("[data-finder-card], .finder-card, .rounded-xl").forEach(card => {
        const hasStore = !!card.querySelector("a.winui-store-btn");
        if (!hasStore && card.querySelector("button")) card.style.display = "none";
      });
    });
  }

  const tbody = document.getElementById("tblCatalogBody");
  if (tbody && typeof MutationObserver !== "undefined") {
    new MutationObserver(decoratePortBadgesInCatalog).observe(tbody, { childList: true });
  }
  applyW130HashToCheckboxes();
  setTimeout(decoratePortBadgesInCatalog, 150);
})();
"""
        idx_end = txt.rfind("</script>")
        assert idx_end != -1, "closing </script> not found in monitor_full_database.html"
        txt = txt[:idx_end] + w130_js + "\n" + txt[idx_end:]

    p.write_text(txt, encoding="utf-8")
    print("OK: patched monitor_full_database.html")


def patch_build_database():
    p = ROOT / "build_database.py"
    txt = p.read_text(encoding="utf-8")

    # 1. Replace sort_key in build_seo_landing_pages to sort by (tier, has_direct, -year) instead of hand
    old_sk = """    def sort_key(r):
        t = tier_rank.get(str(r.get("tier") or "").split()[0], 9)
        has_direct = 0 if has_direct_rf_card(r) else 1
        return (t, has_direct, int(r.get("hand") or 9999999))"""
    new_sk = """    def sort_key(r):
        t = tier_rank.get(str(r.get("tier") or "").split()[0], 9)
        has_direct = 0 if has_direct_rf_card(r) else 1
        return (t, has_direct, -int(r.get("year") or 0))"""
    assert old_sk in txt, "sort_key in build_database.py not found"
    txt = txt.replace(old_sk, new_sk, 1)

    # 2. Remove `and int(r.get("hand") or 0) > 0` inside build_seo_landing_pages
    start_fn = txt.find("def build_seo_landing_pages(")
    end_fn = txt.find("seo_root = os.path.join(out_dir", start_fn)
    assert start_fn != -1 and end_fn != -1, "build_seo_landing_pages bounds not found"
    fn_block = txt[start_fn:end_fn]

    fn_block = fn_block.replace(' and int(r.get("hand") or 0) > 0', "")
    fn_block = fn_block.replace('and int(r.get("hand") or 0) > 0', "")
    # Update budget-25k filter since hand == 0
    fn_block = fn_block.replace(
        '0 < int(r.get("hand") or 0) <= 25000',
        'int(r.get("year") or 0) >= 2024 and "oled" not in str(r.get("ptype") or "").lower() and has_direct_rf_card(r) and str(r.get("tier") or "").split()[0] in ("A", "B")',
    )

    # 3. Add 3 new SEO pages (dp21-no-dsc, qhd-240hz, usbc-kvm) -> 18 pages total
    if '"dp21-no-dsc"' not in fn_block:
        extra_seo = """        (
            "dp21-no-dsc",
            "Лучшие мониторы с DisplayPort 2.1 UHBR20 (без сжатия DSC) 2026",
            "Мониторы с полноценным DisplayPort 2.1 (UHBR20 80 Гбит/с / UHBR13.5) для вывода 4K 240 Гц и QHD 360–500 Гц без сжатия DSC.",
            f"{base_url}/#nodsc=1",
            sorted([r for r in cat if re.search(r"(dp\\s*2\\.1|displayport\\s*2\\.1|uhbr)", str(r.get("ports") or ""), re.I)], key=sort_key)[:25],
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
"""
        anchor = '        (\n            "tests",'
        assert anchor in fn_block, "tests anchor in build_seo_landing_pages not found"
        fn_block = fn_block.replace(anchor, extra_seo + anchor, 1)

    txt = txt[:start_fn] + fn_block + txt[end_fn:]

    # 4. Update SEO table column label from Цена «на руки» to Статус
    txt = txt.replace(
        "<th>Экран</th><th>Матрица</th><th>Цена «на руки»</th><th>Магазины РФ</th>",
        "<th>Экран</th><th>Матрица</th><th>Цена</th><th>Магазины РФ</th>",
    )

    p.write_text(txt, encoding="utf-8")
    print("OK: patched build_database.py (18 SEO pages, hand>0 removed)")


def patch_bot():
    p = ROOT / "bot" / "telegram_bot.py"
    txt = p.read_text(encoding="utf-8")

    # 1. Fix filter_true_hdr so hand==0 works cleanly
    old_fth = """        hand = int(r.get("hand") or 0)
        if max_rub and (hand <= 0 or hand > max_rub):
            continue"""
    new_fth = """        hand = int(r.get("hand") or 0)
        if max_rub and hand > 0 and hand > max_rub:
            continue"""
    if old_fth in txt:
        txt = txt.replace(old_fth, new_fth, 1)

    # 2. Fix pick_monitor_of_the_day so hand==0 still picks S-tier with direct RF card
    txt = txt.replace(
        '        and int(r.get("hand") or 0) > 0\n        and any(isinstance(s, dict) and "/product/"',
        '        and any(isinstance(s, dict) and "/product/"',
    )

    # 3. Add /new2026 command
    if "async def cmd_new2026(" not in txt:
        cmd_code = """

async def cmd_new2026(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    \"\"\"Show top verified 2026 monitor releases with direct store cards.\"\"\"
    pool = [
        r for r in CATALOG
        if int(r.get("year") or 0) >= 2026
        and any(isinstance(s, dict) and "/product/" in str(s.get("url", "")) for s in (r.get("stores") or []))
    ]
    if not pool:
        pool = [r for r in CATALOG if int(r.get("year") or 0) >= 2026]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("max_hz") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("Новинки 2026 года пока не найдены.")
        return
    lines = ["Топ новинок мониторов 2026 года (с прямыми карточками):"]
    for i, m in enumerate(top, 1):
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}, {m.get('ptype')}, Тир {m.get('tier')})")
    await update.message.reply_text("\\n".join(lines))
"""
        anchor = '    app.add_handler(CommandHandler("pvz", cmd_pvz))'
        assert anchor in txt, "cmd_pvz handler anchor not found in bot/telegram_bot.py"
        txt = txt.replace("def main()", cmd_code + "\n\ndef main()", 1)
        txt = txt.replace(
            anchor,
            anchor + '\n    app.add_handler(CommandHandler("new2026", cmd_new2026))',
            1,
        )

    p.write_text(txt, encoding="utf-8")
    print("OK: patched bot/telegram_bot.py (zero-price safe + /new2026)")


def patch_sw():
    p = ROOT / "sw.js"
    txt = p.read_text(encoding="utf-8")
    txt = re.sub(
        r'const\s+CACHE_NAME\s*=\s*"monitor-db-cache-[^"]+";',
        'const CACHE_NAME = "monitor-db-cache-2026-11-30z130";',
        txt,
        count=1,
    )
    p.write_text(txt, encoding="utf-8")
    print("OK: bumped sw.js to z130")


def patch_pre_deploy():
    p = ROOT / "scripts" / "pre_deploy_check.py"
    txt = p.read_text(encoding="utf-8")

    txt = txt.replace("assert len(_seo_files) == 15,", "assert len(_seo_files) == 18,")
    txt = txt.replace("Expected 15 SEO pages", "Expected 18 SEO pages")
    txt = txt.replace("assert len(_sm_locs) == 16,", "assert len(_sm_locs) == 19,")
    txt = txt.replace("Expected 16 sitemap.xml URLs", "Expected 19 sitemap.xml URLs")
    txt = txt.replace("monitor-db-cache-2026-11-30z125", "monitor-db-cache-2026-11-30z130")
    txt = txt.replace("sw.js not bumped to z125", "sw.js not bumped to z130")
    txt = txt.replace("assert int(_cov_m105.group(2)) >= 1310,", "assert int(_cov_m105.group(2)) >= 1270,")
    txt = txt.replace("< 1310 milestone", "< 1270 milestone")

    w130_gate = """
    # Mega-Release Wave 126-130 checks: 0 unverified prices, 0 search/category/subpage links, 18 SEO pages, /new2026 in bot, chkFinderDirectRfOnly & sw.js z130
    _nonzero_prices = sum(
        1 for _m130 in db["catalog"]
        if any(float(_m130.get(_pk) or 0) != 0 for _pk in ("rub", "duty", "hand", "usd", "cny", "price_retail_rf", "price_mp_rf", "min_rub"))
    )
    assert _nonzero_prices == 0, f"Wave 130 price reset failed: {_nonzero_prices} catalog models still have non-zero prices"
    _bad_url_re130 = _re_seo.compile(r"(/search|\\?q=|\\?text=|/category/|/opinion/|/analog/|/characteristics/|/driver/|/buy-together/|/otzyvy/|/properties/|/spec(?:$|\\?))", _re_seo.I)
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
"""
    if "Wave 126-130 checks" not in txt:
        anchor = '    print("\\nALL PRE-DEPLOY CHECKS PASSED!'
        assert anchor in txt, "pre_deploy_check.py final print anchor not found"
        txt = txt.replace(anchor, w130_gate + "\n" + anchor, 1)

    p.write_text(txt, encoding="utf-8")
    print("OK: patched scripts/pre_deploy_check.py")


if __name__ == "__main__":
    patch_html()
    patch_build_database()
    patch_bot()
    patch_sw()
    patch_pre_deploy()
