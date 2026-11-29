#!/usr/bin/env python3
"""Apply Wave 211-215 code updates across:
- monitor_full_database.html:
  1. Finder toggle #chkFinderDirectRfOnlyW215 ("Только с прямыми ссылками РФ") wired to Finder filtering.
  2. Direct clickable store link pills inside Compare headers (.cmp-store-links-w215) + Favorites quick summary bar (#divFavQuickLinksW215).
  3. Store-domain coverage breakdown (DNS / Ситилинк / др. РФ) in footer stats strip + Wave 215 release label.
- build_database.py:
  1. api/v1/direct_rf_usbc.json.
  2. Expand SEO cluster 66 -> 69 pages (direct-rf-34-ultrawide, direct-rf-5k, direct-rf-hdr1000; 70 sitemap URLs).
- bot/telegram_bot.py (/rf_hdr1000, /rf_34uw).
- sw.js (monitor-db-cache-2026-11-30z215).
- scripts/pre_deploy_check.py (Wave 211-215 CI gate).
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def patch_html():
    p = ROOT / "monitor_full_database.html"
    txt = p.read_text(encoding="utf-8")

    # 1. Add #chkFinderDirectRfOnlyW215 toggle in Finder controls
    if "chkFinderDirectRfOnlyW215" not in txt:
        fnd_ctrl_anchor = '<button type="button" id="btnExportFinderCsv"'
        assert fnd_ctrl_anchor in txt, "btnExportFinderCsv anchor not found"
        fnd_toggle = (
            '<label class="inline-flex items-center gap-1 font-semibold text-slate-700 dark:text-slate-200 bg-slate-100 dark:bg-slate-800 border border-slate-300 dark:border-slate-600 px-2 py-1 rounded-lg cursor-pointer mr-2" title="Скрыть в Подборе модели без прямых карточек магазинов РФ">'
            '<input type="checkbox" id="chkFinderDirectRfOnlyW215" class="accent-blue-600" /> Только с прямыми ссылками РФ'
            '</label>\n '
        )
        txt = txt.replace(fnd_ctrl_anchor, fnd_toggle + fnd_ctrl_anchor, 1)

    # Wire #chkFinderDirectRfOnlyW215 into Finder filtering
    if "onlyDirectRfW215" not in txt:
        filter_anchor = 'if (onlyRu && !r.is_ru) return false;'
        assert filter_anchor in txt, "Finder onlyRu filter anchor not found"
        filter_inject = (
            'const onlyDirectRfW215 = Boolean(document.getElementById("chkFinderDirectRfOnlyW215") && document.getElementById("chkFinderDirectRfOnlyW215").checked);\n'
            ' if (onlyDirectRfW215 && !(Array.isArray(r.stores) && r.stores.length)) return false;\n '
        )
        txt = txt.replace(filter_anchor, filter_inject + filter_anchor, 1)

    # 2. Add direct clickable store link pills inside Compare headers (.cmp-store-links-w215)
    if "cmp-store-links-w215" not in txt:
        cmp_anchor = 'th.appendChild(b);'
        assert cmp_anchor in txt, "cmp-store-cnt-w200 appendChild anchor not found"
        cmp_pills = (
            'th.appendChild(b);\n'
            '          const pills = document.createElement("div");\n'
            '          pills.className = "cmp-store-links-w215 flex flex-wrap gap-1 mt-1";\n'
            '          pills.innerHTML = it.stores.slice(0, 3).map(s => `<a href="${String(s.url || "").replace(/"/g, "&quot;")}" target="_blank" rel="noopener noreferrer" class="winui-store-btn px-1.5 py-0.5 rounded border border-slate-300 dark:border-slate-600 bg-slate-50 dark:bg-slate-800 text-[10px] font-semibold text-blue-700 dark:text-blue-300 hover:underline">${String(s.name || "Магазин").replace(/</g, "&lt;")}</a>`).join("");\n'
            '          th.appendChild(pills);'
        )
        txt = txt.replace(cmp_anchor, cmp_pills, 1)

    # 3. Add store-domain breakdown in footer stats + Wave 215 release label + Favorites quick store summary & Finder toggle listener
    if "WINUI3_W215_FINDER_COMPARE_DOMAIN_STATS" not in txt:
        old_footer = (
            'strip.innerHTML = `<span>Статистика базы: <strong>${total.toLocaleString("ru-RU")}</strong> моделей</span>'
            '<span>• OLED: <strong>${oled}</strong></span><span>• Mini-LED: <strong>${mini}</strong></span>'
            '<span>• Прямые карточки РФ: <strong>${direct.toLocaleString("ru-RU")}</strong></span>'
            '<span>• Релиз: <strong>Wave 210</strong></span>`;'
        )
        assert old_footer in txt, "Wave 210 footer stats anchor not found"
        new_footer = (
            '/* WINUI3_W215_FINDER_COMPARE_DOMAIN_STATS */\n'
            '        const dnsCnt = DB.catalog.filter(m => (m.stores || []).some(s => /dns-shop\\.ru/i.test(String(s.url || "")))).length;\n'
            '        const citiCnt = DB.catalog.filter(m => (m.stores || []).some(s => /citilink\\.ru/i.test(String(s.url || "")))).length;\n'
            '        const otherRfCnt = DB.catalog.filter(m => (m.stores || []).some(s => s && s.url && !/dns-shop\\.ru|citilink\\.ru/i.test(String(s.url)))).length;\n'
            '        strip.innerHTML = `<span>Статистика базы: <strong>${total.toLocaleString("ru-RU")}</strong> моделей</span>'
            '<span>• OLED: <strong>${oled}</strong></span><span>• Mini-LED: <strong>${mini}</strong></span>'
            '<span>• Прямые карточки РФ: <strong>${direct.toLocaleString("ru-RU")}</strong> (DNS: ${dnsCnt}, Ситилинк: ${citiCnt}${otherRfCnt ? ", др.: " + otherRfCnt : ""})</span>'
            '<span>• Релиз: <strong>Wave 215</strong></span>`;'
        )
        txt = txt.replace(old_footer, new_footer, 1)

        # Wire #chkFinderDirectRfOnlyW215 change event and Favorites quick store summary bar
        listener_anchor = 'document.addEventListener("click", ev => {'
        assert listener_anchor in txt, "document click listener anchor not found"
        w215_init = """
  /* Wave 215: Finder Direct-RF toggle + Favorites quick direct store links bar */
  document.addEventListener("change", ev => {
    const t = ev.target;
    if (!t) return;
    if (t.id === "chkFinderDirectRfOnlyW215") {
      const sel = document.getElementById("fndLimitSel");
      if (sel) sel.dispatchEvent(new Event("change", { bubbles: true }));
    }
    if (t.id === "chkCatFavoritesOnlyW185") {
      setTimeout(renderFavQuickSummaryW215, 40);
    }
  });
  function renderFavQuickSummaryW215() {
    try {
      const chk = document.getElementById("chkCatFavoritesOnlyW185");
      let bar = document.getElementById("divFavQuickLinksW215");
      if (!chk || !chk.checked || typeof DB === "undefined" || !Array.isArray(DB.catalog)) {
        if (bar) bar.remove();
        return;
      }
      const rawFavs = JSON.parse(localStorage.getItem("monitor_db_favs_v1") || "[]");
      const favIds = new Set(Array.isArray(rawFavs) ? rawFavs.map(Number) : []);
      const favItems = DB.catalog.filter(m => favIds.has(Number(m.id)));
      if (!favItems.length) { if (bar) bar.remove(); return; }
      if (!bar) {
        bar = document.createElement("div");
        bar.id = "divFavQuickLinksW215";
        bar.className = "mt-2 p-2.5 rounded-xl border border-slate-200 dark:border-slate-700 bg-slate-50/80 dark:bg-slate-800/60 text-xs space-y-1.5";
        const host = chk.closest("div");
        if (host && host.parentNode) host.parentNode.insertBefore(bar, host.nextSibling);
      }
      bar.innerHTML = `<div class="font-bold text-slate-800 dark:text-slate-100">Быстрые ссылки по избранному (${favItems.length}):</div>` +
        `<div class="flex flex-wrap gap-2">` +
        favItems.slice(0, 12).map(m => {
          const links = (Array.isArray(m.stores) && m.stores.length)
            ? m.stores.slice(0, 3).map(s => `<a href="${String(s.url || "").replace(/"/g, "&quot;")}" target="_blank" rel="noopener noreferrer" class="winui-store-btn px-1.5 py-0.5 rounded border border-slate-300 dark:border-slate-600 bg-white dark:bg-slate-900 text-[10px] font-semibold text-blue-700 dark:text-blue-300 hover:underline">${String(s.name || "Магазин").replace(/</g, "&lt;")}</a>`).join(" ")
            : `<span class="text-[10px] text-slate-400">нет прямой ссылки</span>`;
          return `<span class="inline-flex items-center gap-1.5 px-2 py-1 rounded-lg bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700"><strong class="text-slate-800 dark:text-slate-100">${String(m.model || "").replace(/</g, "&lt;")}</strong> ${links}</span>`;
        }).join("") + `</div>`;
    } catch (e) {}
  }
"""
        txt = txt.replace(listener_anchor, w215_init + "\n  " + listener_anchor, 1)

    p.write_text(txt, encoding="utf-8")
    print("OK: patched monitor_full_database.html (Finder Direct-RF toggle, Compare store pills, Favorites quick links, footer domain breakdown, Wave 215)")


def patch_build_database():
    p = ROOT / "build_database.py"
    txt = p.read_text(encoding="utf-8")

    # 1. Add api/v1/direct_rf_usbc.json
    if '"direct_rf_usbc": "api/v1/direct_rf_usbc.json"' not in txt:
        txt = txt.replace(
            '"direct_rf_miniled": "api/v1/direct_rf_miniled.json",',
            '"direct_rf_miniled": "api/v1/direct_rf_miniled.json",\n            "direct_rf_usbc": "api/v1/direct_rf_usbc.json",',
            1,
        )
        txt = txt.replace(
            'dump_j("direct_rf_miniled.json", direct_rf_miniled_rows)',
            'dump_j("direct_rf_miniled.json", direct_rf_miniled_rows)\n    direct_rf_usbc_rows = [m for m in direct_rf_rows if "usb-c" in str(m.get("ports") or "").lower() or "type-c" in str(m.get("ports") or "").lower()]\n    dump_j("direct_rf_usbc.json", direct_rf_usbc_rows)',
            1,
        )

    # 2. Expand SEO cluster 66 -> 69 pages (direct-rf-34-ultrawide, direct-rf-5k, direct-rf-hdr1000)
    if '"direct-rf-34-ultrawide"' not in txt:
        extra_seo = """        (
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
            sorted([r for r in cat if (lambda m_h: int(m_h.group(0)) >= 1000 if m_h else False)(re.search(r"\\d+", str(r.get("hdr") or ""))) and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
"""
        anchor = '        (\n            "tests",'
        assert anchor in txt, "tests SEO anchor not found in build_database.py"
        txt = txt.replace(anchor, extra_seo + anchor, 1)

    p.write_text(txt, encoding="utf-8")
    print("OK: patched build_database.py (69 SEO pages + api/v1/direct_rf_usbc.json)")


def patch_bot():
    p = ROOT / "bot" / "telegram_bot.py"
    txt = p.read_text(encoding="utf-8")

    if "async def cmd_rf_hdr1000(" not in txt:
        extra_cmds = """

async def cmd_rf_hdr1000(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    \"\"\"Show top HDR1000+ monitors with verified direct RF store links.\"\"\"
    def _hdr_val(r):
        m_h = re.search(r"\\d+", str(r.get("hdr") or ""))
        return int(m_h.group(0)) if m_h else 0
    pool = [
        r for r in CATALOG
        if _hdr_val(r) >= 1000
        and isinstance(r.get("stores"), list)
        and len(r.get("stores")) > 0
    ]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -_hdr_val(x)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("Мониторы HDR1000+ с прямыми ссылками РФ не найдены.")
        return
    lines = ["Топ мониторов HDR1000+ (1000+ нит) с прямыми карточками РФ:"]
    for i, m in enumerate(top, 1):
        st = m["stores"][0]
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, HDR {m.get('hdr')}) — {st.get('name')}: {st.get('url')}")
    await update.message.reply_text("\\n".join(lines))


async def cmd_rf_34uw(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    \"\"\"Show top 34-inch Ultrawide monitors with verified direct RF store links.\"\"\"
    pool = [
        r for r in CATALOG
        if 33.5 <= float(r.get("diag") or 0) <= 35.0
        and ("3440" in str(r.get("res") or "") or "21:9" in str(r.get("aspect") or ""))
        and isinstance(r.get("stores"), list)
        and len(r.get("stores")) > 0
    ]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("34″ Ultrawide мониторы с прямыми ссылками РФ не найдены.")
        return
    lines = ["Топ 34″ Ultrawide (3440×1440) мониторов с прямыми карточками РФ:"]
    for i, m in enumerate(top, 1):
        st = m["stores"][0]
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}) — {st.get('name')}: {st.get('url')}")
    await update.message.reply_text("\\n".join(lines))
"""
        anchor = '    app.add_handler(CommandHandler("rf_240hz", cmd_rf_240hz))'
        assert anchor in txt, "cmd_rf_240hz anchor not found in bot/telegram_bot.py"
        txt = txt.replace("def main()", extra_cmds + "\n\ndef main()", 1)
        txt = txt.replace(
            anchor,
            anchor + '\n    app.add_handler(CommandHandler("rf_hdr1000", cmd_rf_hdr1000))\n    app.add_handler(CommandHandler("rf_34uw", cmd_rf_34uw))',
            1,
        )

    p.write_text(txt, encoding="utf-8")
    print("OK: patched bot/telegram_bot.py (/rf_hdr1000, /rf_34uw)")


def patch_sw():
    p = ROOT / "sw.js"
    txt = p.read_text(encoding="utf-8")
    txt = re.sub(
        r'const\s+CACHE_NAME\s*=\s*"monitor-db-cache-[^"]+";',
        'const CACHE_NAME = "monitor-db-cache-2026-11-30z215";',
        txt,
        count=1,
    )
    p.write_text(txt, encoding="utf-8")
    print("OK: bumped sw.js to z215")


def patch_pre_deploy():
    p = ROOT / "scripts" / "pre_deploy_check.py"
    txt = p.read_text(encoding="utf-8")

    txt = txt.replace("assert len(_seo_files) == 66,", "assert len(_seo_files) == 69,")
    txt = txt.replace("Expected 66 SEO pages", "Expected 69 SEO pages")
    txt = txt.replace("assert len(_sm_locs) == 67,", "assert len(_sm_locs) == 70,")
    txt = txt.replace("Expected 67 sitemap.xml URLs", "Expected 70 sitemap.xml URLs")
    txt = txt.replace("monitor-db-cache-2026-11-30z210", "monitor-db-cache-2026-11-30z215")
    txt = txt.replace("sw.js not bumped to z210", "sw.js not bumped to z215")

    w215_gate = """
    # Mega-Release Wave 211-215 checks: api/v1/direct_rf_usbc.json, 69 SEO pages, 70 sitemap URLs, Finder Direct-RF toggle, Compare store pills, /rf_hdr1000 & /rf_34uw, sw.js z215
    with open("api/v1/direct_rf_usbc.json", "r", encoding="utf-8") as _f_drfu:
        _ddrfu = json.load(_f_drfu)
    assert isinstance(_ddrfu, list) and len(_ddrfu) >= 150, f"api/v1/direct_rf_usbc.json too small: {len(_ddrfu)}"
    assert "WINUI3_W215_FINDER_COMPARE_DOMAIN_STATS" in (_aj + _ae), "split JS missing Wave 215 marker"
    assert "chkFinderDirectRfOnlyW215" in _idx_html, "index.html missing chkFinderDirectRfOnlyW215"
    _bot_txt215 = open("bot/telegram_bot.py", encoding="utf-8").read()
    assert "cmd_rf_hdr1000" in _bot_txt215 and "cmd_rf_34uw" in _bot_txt215, "bot/telegram_bot.py missing /rf_hdr1000 or /rf_34uw"
    print(f"OK: Verified Mega-Release Wave 211-215 (direct_rf_usbc={len(_ddrfu)}, 69 SEO pages, 70 sitemap URLs, Finder Direct-RF toggle, Compare store pills, /rf_hdr1000 & /rf_34uw, sw.js z215)")
"""
    if "Wave 211-215 checks" not in txt:
        anchor = '    print("\\nALL PRE-DEPLOY CHECKS PASSED!'
        assert anchor in txt, "pre_deploy_check.py final print anchor not found"
        txt = txt.replace(anchor, w215_gate + "\n" + anchor, 1)

    p.write_text(txt, encoding="utf-8")
    print("OK: patched scripts/pre_deploy_check.py")


if __name__ == "__main__":
    patch_html()
    patch_build_database()
    patch_bot()
    patch_sw()
    patch_pre_deploy()
