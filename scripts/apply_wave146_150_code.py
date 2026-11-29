#!/usr/bin/env python3
"""Apply Wave 146-150 code updates across HTML, build_database.py, telegram_bot.py, sw.js, and pre_deploy_check.py."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def patch_html():
    p = ROOT / "monitor_full_database.html"
    txt = p.read_text(encoding="utf-8")

    # 1. Inject buildPanelRiskAndFaldHtml(r) right after buildConsoleMacCompatHtml(r) in #mdlDetail
    if "buildPanelRiskAndFaldHtml(r)" not in txt:
        anchor = "(typeof buildConsoleMacCompatHtml === 'function' ? buildConsoleMacCompatHtml(r) : '') +"
        assert anchor in txt, "buildConsoleMacCompatHtml anchor not found"
        txt = txt.replace(
            anchor,
            anchor + " (typeof buildPanelRiskAndFaldHtml === 'function' ? buildPanelRiskAndFaldHtml(r) : '') +",
        )

    # 2. Add 1-click "+ Сравнить" button (data-cmp-sim-id) inside buildSimilar2025PlusHtml
    old_sim_btn = 'const btns = pool.map(x => `<button type="button" data-open-sim-id="${x.id}" class="px-2 py-1 rounded-md border border-slate-300 dark:border-slate-600 bg-white dark:bg-slate-900 hover:border-blue-500 text-left text-[11px] transition"><div class="font-semibold text-slate-900 dark:text-slate-100">${x.model}</div><div class="text-[10px] text-slate-500 dark:text-slate-400">${x.year} • ${x.hz} • ${x.ptype}</div></button>`).join("");'
    new_sim_btn = 'const btns = pool.map(x => `<div class="flex items-center justify-between gap-1.5 px-2 py-1 rounded-md border border-slate-300 dark:border-slate-600 bg-white dark:bg-slate-900 text-[11px]"><button type="button" data-open-sim-id="${x.id}" class="text-left flex-1 hover:text-blue-600 dark:hover:text-sky-400 transition"><div class="font-semibold text-slate-900 dark:text-slate-100">${x.model}</div><div class="text-[10px] text-slate-500 dark:text-slate-400">${x.year} • ${x.hz} • ${x.ptype}</div></button><button type="button" data-cmp-sim-id="${x.id}" class="shrink-0 px-1.5 py-0.5 rounded border border-slate-300 dark:border-slate-600 hover:border-blue-500 text-[10px] font-semibold text-slate-700 dark:text-slate-200 transition" title="Добавить в сравнение">+ Сравнить</button></div>`).join("");'
    assert old_sim_btn in txt, "buildSimilar2025PlusHtml btns template not found"
    txt = txt.replace(old_sim_btn, new_sim_btn, 1)

    # 3. Wire selCatAspectW150 into renderCatalog filtering
    if "selCatAspectW150" not in txt:
        anchor_var = 'const w140OledGen = (document.getElementById("selCatOledGenW140") || {}).value || "all";'
        assert anchor_var in txt, "w140OledGen var anchor not found"
        txt = txt.replace(
            anchor_var,
            anchor_var + '\n const w150Aspect = (document.getElementById("selCatAspectW150") || {}).value || "all";',
            1,
        )
        anchor_flt = 'if (w140OledGen === "tandem_woled" && !/tandem/i.test(String(r.ptype || "") + " " + String(r.panel_gen || "") + " " + String(r.pmodel || ""))) return false;'
        assert anchor_flt in txt, "w140OledGen filter anchor not found"
        extra_flt = """if (w150Aspect !== "all") {
   const asp = String(r.aspect || "") + " " + String(r.res || "") + " " + String(r.cat || "");
   if (w150Aspect === "16:9" && /21:9|32:9|3440|5120x1440|5120x2160|ultrawide/i.test(asp)) return false;
   if (w150Aspect === "21:9" && !/21:9|3440|5120x2160|uwqhd|ultrawide 21/i.test(asp)) return false;
   if (w150Aspect === "32:9" && !/32:9|5120x1440|3840x1080|7680x2160|dqhd/i.test(asp)) return false;
 }"""
        txt = txt.replace(anchor_flt, anchor_flt + "\n " + extra_flt, 1)

    # 4. Add Wave 150 JS module: buildPanelRiskAndFaldHtml, selCatAspectW150 + hash sync, and data-cmp-sim-id click handler
    if "WINUI3_W150_RISK_AND_ASPECT" not in txt:
        w150_js = """
/* WINUI3_W150_RISK_AND_ASPECT */
function buildPanelRiskAndFaldHtml(r) {
  try {
    if (!r) return "";
    const pt = String(r.ptype || "").toLowerCase();
    const pg = String(r.panel_gen || "").toLowerCase();
    const zones = typeof r.zones === "number" ? r.zones : (parseInt(String(r.zones || "0").replace(/\D/g, ""), 10) || 0);
    let title = "Особенности матрицы и эксплуатации";
    let badge = "";
    let note = "";
    if (pt.includes("oled")) {
      title = "Риск выгорания и обслуживание OLED";
      if (pt.includes("tandem") || pg.includes("tandem") || pg.includes("gen 4") || pg.includes("5th-gen")) {
        badge = "Пониженный риск (Tandem / Gen 4–5)";
        note = "Новое поколение OLED с повышенным ресурсом и охлаждением; всё же рекомендуется скрывать панель задач и запускать Pixel Refresh.";
      } else {
        badge = "Умеренный риск при длительной статике";
        note = "Для офиса и кода включите автоскрытие панели задач, тёмную тему и режим Uniform Brightness; для игр и кино риск минимален.";
      }
    } else if (pt.includes("mini-led") || pt.includes("miniled") || zones >= 300) {
      title = "Оценка ореолов FALD (Blooming)";
      if (pt.includes("va") && zones >= 1000) {
        badge = `Минимальные ореолы (${zones} зон VA/HVA)`;
        note = "Высокий нативный контраст VA + плотная сетка FALD почти полностью скрывают ореолы в тёмных сценах HDR.";
      } else if (zones >= 1000) {
        badge = `Низкие/умеренные ореолы (${zones} зон IPS)`;
        note = "Отличная яркость и отсутствие тёмных шлейфов VA; лёгкий ореол заметен только на мелких белых субтитрах в полной темноте.";
      } else {
        badge = `Заметные ореолы (${zones || "300+"} зон FALD)`;
        note = "Хороший прирост HDR-контраста, но на рабочем столе лучше переводить Local Dimming в Low/Off.";
      }
    } else {
      badge = "Нет риска выгорания • Без FALD";
      note = "Классическая ЖК-подсветка: идеальна для 8–12 часов статики и текста, без ореолов FALD и без обслуживания пикселей.";
    }
    return `<div id="divPanelRiskFaldCard" class="mb-2.5 p-3 rounded-xl border border-slate-200 dark:border-slate-700 bg-slate-50/80 dark:bg-slate-800/60 text-xs">
      <div class="flex flex-wrap items-center justify-between gap-2 mb-1">
        <span class="font-bold text-slate-900 dark:text-slate-100">${title}</span>
        <span class="px-2 py-0.5 rounded border border-slate-300 dark:border-slate-600 bg-white dark:bg-slate-900 text-[10px] font-semibold text-slate-700 dark:text-slate-200">${badge}</span>
      </div>
      <div class="text-[11px] text-slate-600 dark:text-slate-300">${note}</div>
    </div>`;
  } catch (e) { return ""; }
}
window.buildPanelRiskAndFaldHtml = buildPanelRiskAndFaldHtml;

(function() {
  function mountW150Aspect() {
    const bar = document.getElementById("barQuickPresetsW135");
    if (!bar || document.getElementById("selCatAspectW150")) return;
    const sel = document.createElement("select");
    sel.id = "selCatAspectW150";
    sel.setAttribute("aria-label", "Соотношение сторон");
    sel.className = "px-2 py-1 rounded-md border border-slate-300 dark:border-slate-600 bg-white dark:bg-slate-800 text-slate-800 dark:text-slate-200 text-[11px] font-medium";
    sel.innerHTML = '<option value="all">Формат: все</option><option value="16:9">16:9 (Стандарт)</option><option value="21:9">21:9 (Ultrawide)</option><option value="32:9">32:9 (SuperWide)</option>';
    sel.addEventListener("change", () => {
      if (typeof renderCatalog === "function") renderCatalog();
      try {
        const params = new URLSearchParams(window.location.hash.replace(/^#/, ""));
        if (sel.value && sel.value !== "all") params.set("aspect", sel.value); else params.delete("aspect");
        const s = params.toString();
        history.replaceState(null, "", s ? "#" + s : window.location.pathname + window.location.search);
      } catch (e) {}
    });
    bar.appendChild(sel);
    try {
      const params = new URLSearchParams(window.location.hash.replace(/^#/, ""));
      if (params.get("aspect") && sel.value !== params.get("aspect")) {
        sel.value = params.get("aspect");
        if (typeof renderCatalog === "function") renderCatalog();
      }
    } catch (e) {}
    const rst = document.getElementById("btnResetFilters");
    if (rst) rst.addEventListener("click", () => { sel.value = "all"; });
  }

  document.addEventListener("click", ev => {
    const btn = ev.target && ev.target.closest ? ev.target.closest("[data-cmp-sim-id]") : null;
    if (!btn || typeof compareIds === "undefined") return;
    const id = Number(btn.getAttribute("data-cmp-sim-id"));
    if (!id) return;
    if (!compareIds.has(id) && compareIds.size < 4) compareIds.add(id);
    btn.textContent = "В сравнении";
    if (typeof updateCompareBadge === "function") updateCompareBadge();
    if (typeof renderCompare === "function") renderCompare();
  });

  setTimeout(mountW150Aspect, 60);
})();
"""
        idx_end = txt.rfind("</script>")
        assert idx_end != -1, "closing </script> not found"
        txt = txt[:idx_end] + w150_js + "\n" + txt[idx_end:]

    p.write_text(txt, encoding="utf-8")
    print("OK: patched monitor_full_database.html (Panel Risk/FALD card, +Compare similar btn, Aspect select + #aspect hash)")


def patch_build_database():
    p = ROOT / "build_database.py"
    txt = p.read_text(encoding="utf-8")

    # 1. Add api/v1/white_monitors.json
    if '"white_monitors": "api/v1/white_monitors.json"' not in txt:
        txt = txt.replace(
            '"glossy_oled": "api/v1/glossy_oled.json",',
            '"glossy_oled": "api/v1/glossy_oled.json",\n            "white_monitors": "api/v1/white_monitors.json",',
            1,
        )
        txt = txt.replace(
            'dump_j("glossy_oled.json", glossy_oled_rows)',
            'dump_j("glossy_oled.json", glossy_oled_rows)\n    white_rows = [m for m in (master.get("catalog") or []) if int(m.get("year") or 0) >= 2024 and re.search(r"(white|ice|белы|серебр|-w\\b|qrfw|urxw|sa-w|wp-w|s2725qc)", (str(m.get("model") or "") + " " + str(m.get("comm") or "")), re.I)]\n    dump_j("white_monitors.json", white_rows)',
            1,
        )

    # 2. Expand SEO cluster 27 -> 30 pages (oled-120hz-budget, 4k-miniled, ultrawide-oled)
    if '"oled-120hz-budget"' not in txt:
        extra_seo = """        (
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
"""
        anchor = '        (\n            "tests",'
        assert anchor in txt, "tests SEO anchor not found in build_database.py"
        txt = txt.replace(anchor, extra_seo + anchor, 1)

    p.write_text(txt, encoding="utf-8")
    print("OK: patched build_database.py (30 SEO pages + api/v1/white_monitors.json)")


def patch_bot():
    p = ROOT / "bot" / "telegram_bot.py"
    txt = p.read_text(encoding="utf-8")

    if "async def cmd_ultrawide_oled(" not in txt:
        extra_cmds = """

async def cmd_ultrawide_oled(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    \"\"\"Show top 34-49 inch Ultrawide OLED monitors.\"\"\"
    pool = [r for r in CATALOG if "oled" in str(r.get("ptype") or "").lower() and float(r.get("diag") or 0) >= 34]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("Ультраширокие OLED-мониторы не найдены.")
        return
    lines = ["Топ ультрашироких OLED-мониторов 34″–49″:"]
    for i, m in enumerate(top, 1):
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}, Тир {m.get('tier')})")
    await update.message.reply_text("\\n".join(lines))


async def cmd_miniled_4k(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    \"\"\"Show top 4K Mini-LED monitors.\"\"\"
    pool = [
        r for r in CATALOG
        if "3840" in str(r.get("res") or "")
        and "oled" not in str(r.get("ptype") or "").lower()
        and ("mini-led" in str(r.get("ptype") or "").lower() or (isinstance(r.get("zones"), (int, float)) and r["zones"] >= 300))
    ]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("4K Mini-LED мониторы не найдены.")
        return
    lines = ["Топ 4K Mini-LED мониторов с FALD:"]
    for i, m in enumerate(top, 1):
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}, {m.get('ptype')}, Тир {m.get('tier')})")
    await update.message.reply_text("\\n".join(lines))
"""
        anchor = '    app.add_handler(CommandHandler("white", cmd_white))'
        assert anchor in txt, "cmd_white anchor not found in bot/telegram_bot.py"
        txt = txt.replace("def main()", extra_cmds + "\n\ndef main()", 1)
        txt = txt.replace(
            anchor,
            anchor + '\n    app.add_handler(CommandHandler("ultrawide_oled", cmd_ultrawide_oled))\n    app.add_handler(CommandHandler("miniled_4k", cmd_miniled_4k))',
            1,
        )

    p.write_text(txt, encoding="utf-8")
    print("OK: patched bot/telegram_bot.py (/ultrawide_oled, /miniled_4k)")


def patch_sw():
    p = ROOT / "sw.js"
    txt = p.read_text(encoding="utf-8")
    txt = re.sub(
        r'const\s+CACHE_NAME\s*=\s*"monitor-db-cache-[^"]+";',
        'const CACHE_NAME = "monitor-db-cache-2026-11-30z150";',
        txt,
        count=1,
    )
    p.write_text(txt, encoding="utf-8")
    print("OK: bumped sw.js to z150")


def patch_pre_deploy():
    p = ROOT / "scripts" / "pre_deploy_check.py"
    txt = p.read_text(encoding="utf-8")

    txt = txt.replace("assert len(_seo_files) == 27,", "assert len(_seo_files) == 30,")
    txt = txt.replace("Expected 27 SEO pages", "Expected 30 SEO pages")
    txt = txt.replace("assert len(_sm_locs) == 28,", "assert len(_sm_locs) == 31,")
    txt = txt.replace("Expected 28 sitemap.xml URLs", "Expected 31 sitemap.xml URLs")
    txt = txt.replace("monitor-db-cache-2026-11-30z145", "monitor-db-cache-2026-11-30z150")
    txt = txt.replace("sw.js not bumped to z145", "sw.js not bumped to z150")

    w150_gate = """
    # Mega-Release Wave 146-150 Jubilee checks: api/v1/white_monitors.json, 30 SEO pages, 31 sitemap URLs, Panel Risk/FALD card, Aspect select, +Compare similar btn, /ultrawide_oled & /miniled_4k, sw.js z150
    with open("api/v1/white_monitors.json", "r", encoding="utf-8") as _f_wm:
        _dwm = json.load(_f_wm)
    assert isinstance(_dwm, list) and len(_dwm) >= 40, f"api/v1/white_monitors.json too small: {len(_dwm)}"
    for _tok150 in ("buildPanelRiskAndFaldHtml", "selCatAspectW150", "data-cmp-sim-id", "WINUI3_W150_RISK_AND_ASPECT"):
        assert _tok150 in (_aj + _ae), f"split JS missing Wave 150 token {_tok150}"
    _bot_txt150 = open("bot/telegram_bot.py", encoding="utf-8").read()
    assert "cmd_ultrawide_oled" in _bot_txt150 and "cmd_miniled_4k" in _bot_txt150, "bot/telegram_bot.py missing /ultrawide_oled or /miniled_4k"
    print(f"OK: Verified Mega-Release Wave 146-150 (white_monitors={len(_dwm)}, 30 SEO pages, 31 sitemap URLs, Panel Risk/FALD, Aspect filter, +Compare similar, /ultrawide_oled & /miniled_4k, sw.js z150)")
"""
    if "Wave 146-150 Jubilee checks" not in txt:
        anchor = '    print("\\nALL PRE-DEPLOY CHECKS PASSED!'
        assert anchor in txt, "pre_deploy_check.py final print anchor not found"
        txt = txt.replace(anchor, w150_gate + "\n" + anchor, 1)

    p.write_text(txt, encoding="utf-8")
    print("OK: patched scripts/pre_deploy_check.py")


if __name__ == "__main__":
    patch_html()
    patch_build_database()
    patch_bot()
    patch_sw()
    patch_pre_deploy()
