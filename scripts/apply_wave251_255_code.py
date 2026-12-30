#!/usr/bin/env python3
"""Apply Wave 251-255 code updates across:
- monitor_full_database.html:
  1. Add "Mini-LED + РФ" filter checkbox (#chkCatMiniLedDirectRfW255 + #spnMiniLedDirectRfCntW255) in Catalog.
  2. Add "Топ-10 ссылок" copy button (#btnCopyCatalogTop10StoresW255) exporting top-10 filtered catalog models with direct RF links.
  3. Add direct RF store count pill (.winui-sim-store-cnt-w255) inside Similar 2025-2026 cards (buildSimilar2025PlusHtml).
  4. Update footer release label Wave 250 -> Wave 255 + marker WINUI3_W255_MINILED_RF_TOP10_COPY_SIM_CNT.
- build_database.py:
  1. api/v1/direct_rf_pivot.json.
  2. Expand SEO cluster 90 -> 93 pages (direct-rf-pivot-ergo, direct-rf-100hz-office, direct-rf-360hz-esports; 94 sitemap URLs).
- bot/telegram_bot.py (/rf_pivot, /rf_360hz).
- sw.js (monitor-db-cache-2026-11-30z255).
- scripts/pre_deploy_check.py (Wave 251-255 CI gate).
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def patch_html():
    p = ROOT / "monitor_full_database.html"
    txt = p.read_text(encoding="utf-8")

    # 1. Add #chkCatMiniLedDirectRfW255 & #btnCopyCatalogTop10StoresW255 right after #chkCatOledDirectRfW250 label
    if "chkCatMiniLedDirectRfW255" not in txt:
        lbl_anchor = 'OLED + РФ (<span id="spnOledDirectRfCntW250">0</span>)</label>'
        assert lbl_anchor in txt, "chkCatOledDirectRfW250 closing label not found"
        ctrl_w255 = (
            lbl_anchor
            + '\n <label class="inline-flex items-center gap-1.5 font-semibold text-slate-800 dark:text-slate-200 bg-slate-100 dark:bg-slate-800 border border-slate-300 dark:border-slate-600 px-2.5 py-1 rounded-lg cursor-pointer text-xs" title="Показать только Mini-LED / FALD 300+ зон мониторы с прямыми карточками магазинов РФ">'
            '<input type="checkbox" id="chkCatMiniLedDirectRfW255" class="accent-blue-600" /> Mini-LED + РФ (<span id="spnMiniLedDirectRfCntW255">0</span>)'
            '</label>'
            + '\n <button type="button" id="btnCopyCatalogTop10StoresW255" class="px-2.5 py-1 rounded-lg border border-slate-300 dark:border-slate-600 bg-white dark:bg-slate-800 text-xs font-semibold text-slate-800 dark:text-slate-100 hover:border-blue-500 transition" title="Скопировать первые 10 отфильтрованных моделей каталога с прямыми ссылками РФ">Топ-10 ссылок</button>'
        )
        txt = txt.replace(lbl_anchor, ctrl_w255, 1)

    # Wire #chkCatMiniLedDirectRfW255 into renderCatalog filter
    if "onlyMiniLedDirectRfW255" not in txt:
        var_anchor = 'const onlyOledDirectRfW250 = (document.getElementById("chkCatOledDirectRfW250") || {}).checked || false;'
        assert var_anchor in txt, "onlyOledDirectRfW250 var anchor not found"
        txt = txt.replace(
            var_anchor,
            var_anchor + '\n const onlyMiniLedDirectRfW255 = (document.getElementById("chkCatMiniLedDirectRfW255") || {}).checked || false;',
            1,
        )
        pred_anchor = 'if (onlyOledDirectRfW250 && !(/oled/i.test(String(r.ptype || "") + " " + String(r.panel || "")) && Array.isArray(r.stores) && r.stores.length > 0)) return false;'
        assert pred_anchor in txt, "onlyOledDirectRfW250 predicate anchor not found"
        txt = txt.replace(
            pred_anchor,
            pred_anchor + '\n if (onlyMiniLedDirectRfW255 && !((/mini-led/i.test(String(r.ptype || "")) || (Number(r.zones || 0) >= 300 && !/oled/i.test(String(r.ptype || "")))) && Array.isArray(r.stores) && r.stores.length > 0)) return false;',
            1,
        )

    # 2. Add direct RF store count pill inside Similar 2025-2026 cards
    if "winui-sim-store-cnt-w255" not in txt:
        sim_anchor = '<div class="font-semibold text-slate-900 dark:text-slate-100">${x.model}</div>'
        assert sim_anchor in txt, "Similar 2025-2026 card title anchor not found"
        sim_pill = (
            '<div class="font-semibold text-slate-900 dark:text-slate-100">${x.model}'
            '${Array.isArray(x.stores) && x.stores.length ? `<span class="winui-sim-store-cnt-w255 inline-block ml-1 px-1 py-0.5 rounded border border-blue-200 dark:border-blue-800 bg-blue-50 dark:bg-blue-950/60 text-blue-700 dark:text-blue-300 text-[9px] font-semibold">${x.stores.length} маг.</span>` : ""}'
            '</div>'
        )
        txt = txt.replace(sim_anchor, sim_pill, 1)

    # 3. Add JS handlers for #chkCatMiniLedDirectRfW255 & #btnCopyCatalogTop10StoresW255
    if "WINUI3_W255_MINILED_RF_TOP10_COPY_SIM_CNT" not in txt:
        hook_anchor = 'setTimeout(initW250Enhancements, 440);'
        assert hook_anchor in txt, "initW250Enhancements timeout anchor not found"
        w255_js = """
  /* WINUI3_W255_MINILED_RF_TOP10_COPY_SIM_CNT */
  function initW255Enhancements() {
    try {
      if (typeof DB !== "undefined" && Array.isArray(DB.catalog)) {
        const mlRfCnt = DB.catalog.filter(m => (/mini-led/i.test(String(m.ptype || "")) || (Number(m.zones || 0) >= 300 && !/oled/i.test(String(m.ptype || "")))) && Array.isArray(m.stores) && m.stores.length > 0).length;
        const spn = document.getElementById("spnMiniLedDirectRfCntW255");
        if (spn) spn.textContent = mlRfCnt;
      }
      const chk = document.getElementById("chkCatMiniLedDirectRfW255");
      if (chk && !chk.dataset.w255Bound) {
        chk.dataset.w255Bound = "1";
        chk.addEventListener("change", () => { if (typeof renderCatalog === "function") renderCatalog(); });
      }
      const rst = document.getElementById("btnResetFilters");
      if (rst && !rst.dataset.w255Reset) {
        rst.dataset.w255Reset = "1";
        rst.addEventListener("click", () => {
          const c = document.getElementById("chkCatMiniLedDirectRfW255");
          if (c) c.checked = false;
        });
      }
    } catch (e) {}
  }
  document.addEventListener("click", ev => {
    const btn = ev.target && ev.target.closest ? ev.target.closest("#btnCopyCatalogTop10StoresW255") : null;
    if (!btn) return;
    const src = Array.isArray(window._lastFilteredCatalog) ? window._lastFilteredCatalog : (typeof DB !== "undefined" && Array.isArray(DB.catalog) ? DB.catalog : []);
    const top10 = src.filter(m => Array.isArray(m.stores) && m.stores.length > 0).slice(0, 10);
    if (!top10.length) return;
    const lines = ["Топ-10 моделей каталога с прямыми карточками РФ:"];
    top10.forEach((m, idx) => {
      const links = m.stores.map(s => `${s.name}: ${s.url}`).join(" | ");
      lines.push(`${idx + 1}. ${m.model} (${m.diag}" ${m.res}, ${m.hz}) — ${links}`);
    });
    const out = lines.join("\\n");
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(out).then(() => {
        const orig = btn.textContent;
        btn.textContent = "Скопировано (" + top10.length + ")";
        setTimeout(() => { btn.textContent = orig; }, 1600);
      }).catch(() => {});
    }
  });
  setTimeout(initW255Enhancements, 460);
"""
        txt = txt.replace(hook_anchor, hook_anchor + w255_js, 1)

    # 4. Update footer release label Wave 250 -> Wave 255
    txt = txt.replace("Релиз: <strong>Wave 250</strong>", "Релиз: <strong>Wave 255</strong>")

    p.write_text(txt, encoding="utf-8")
    print("OK: patched monitor_full_database.html (Mini-LED+RF filter, Top-10 copy button, Similar store-cnt pill, Wave 255)")


def patch_build_database():
    p = ROOT / "build_database.py"
    txt = p.read_text(encoding="utf-8")

    # 1. Add api/v1/direct_rf_pivot.json
    if '"direct_rf_pivot": "api/v1/direct_rf_pivot.json"' not in txt:
        txt = txt.replace(
            '"direct_rf_ultrawide": "api/v1/direct_rf_ultrawide.json",',
            '"direct_rf_ultrawide": "api/v1/direct_rf_ultrawide.json",\n            "direct_rf_pivot": "api/v1/direct_rf_pivot.json",',
            1,
        )
        txt = txt.replace(
            'dump_j("direct_rf_ultrawide.json", direct_rf_ultrawide_rows)',
            'dump_j("direct_rf_ultrawide.json", direct_rf_ultrawide_rows)\n    direct_rf_pivot_rows = [m for m in direct_rf_rows if re.search(r"pivot|портрет|поворот\\s*на\\s*90", str(m.get("ergo") or ""), re.I)]\n    dump_j("direct_rf_pivot.json", direct_rf_pivot_rows)',
            1,
        )

    # 2. Expand SEO cluster 90 -> 93 pages (direct-rf-pivot-ergo, direct-rf-100hz-office, direct-rf-360hz-esports)
    if '"direct-rf-pivot-ergo"' not in txt:
        extra_seo = """        (
            "direct-rf-pivot-ergo",
            "Эргономичные мониторы с Pivot (портретный поворот 90°) и прямыми карточками РФ (2026)",
            "Топ-25 мониторов с регулировкой высоты и портретным режимом Pivot для кода, документов и работы с проверенными ссылками РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if re.search(r"pivot|портрет|поворот\\s*на\\s*90", str(r.get("ergo") or ""), re.I) and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-100hz-office",
            "Офисные и домашние мониторы 100–144 Гц с защитой зрения и прямыми карточками РФ (2026)",
            "Топ-25 плавных 100–144 Гц мониторов для комфортной работы с текстом и дома с проверенными прямыми ссылками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if 100 <= int(r.get("max_hz") or 0) <= 144 and re.search(r"офис|дом|работа|eye-care", str(r.get("use") or ""), re.I) and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-360hz-esports",
            "Киберспортивные мониторы 360–610 Гц с прямыми карточками РФ (2026)",
            "Топ-25 сверхбыстрых киберспортивных мониторов 360 Гц, 480 Гц, 500 Гц и 610 Гц с проверенными прямыми ссылками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if int(r.get("max_hz") or 0) >= 360 and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
"""
        anchor = '        (\n            "tests",'
        assert anchor in txt, "tests SEO anchor not found in build_database.py"
        txt = txt.replace(anchor, extra_seo + anchor, 1)

    p.write_text(txt, encoding="utf-8")
    print("OK: patched build_database.py (93 SEO pages + api/v1/direct_rf_pivot.json)")


def patch_bot():
    p = ROOT / "bot" / "telegram_bot.py"
    txt = p.read_text(encoding="utf-8")

    if "async def cmd_rf_pivot(" not in txt:
        extra_cmds = """

async def cmd_rf_pivot(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    \"\"\"Show top Pivot/ergonomic monitors with verified direct RF store links.\"\"\"
    pool = [
        r for r in CATALOG
        if re.search(r"pivot|портрет|поворот\\s*на\\s*90", str(r.get("ergo") or ""), re.I)
        and isinstance(r.get("stores"), list)
        and len(r.get("stores")) > 0
    ]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("Мониторы с Pivot и прямыми ссылками РФ не найдены.")
        return
    lines = ["Топ эргономичных мониторов с Pivot и прямыми карточками РФ:"]
    for i, m in enumerate(top, 1):
        st = m["stores"][0]
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}) — {st.get('name')}: {st.get('url')}")
    await update.message.reply_text("\\n".join(lines))


async def cmd_rf_360hz(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    \"\"\"Show top 360Hz+ esports monitors with verified direct RF store links.\"\"\"
    pool = [
        r for r in CATALOG
        if int(r.get("max_hz") or 0) >= 360
        and isinstance(r.get("stores"), list)
        and len(r.get("stores")) > 0
    ]
    pool.sort(key=lambda x: (-int(x.get("max_hz") or 0), TIER_RANK.get(str(x.get("tier") or "").split()[0], 9)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("Киберспортивные 360+ Гц мониторы с прямыми ссылками РФ не найдены.")
        return
    lines = ["Топ киберспортивных 360–610 Гц мониторов с прямыми карточками РФ:"]
    for i, m in enumerate(top, 1):
        st = m["stores"][0]
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}) — {st.get('name')}: {st.get('url')}")
    await update.message.reply_text("\\n".join(lines))
"""
        anchor = '    app.add_handler(CommandHandler("rf_usbc90", cmd_rf_usbc90))'
        assert anchor in txt, "cmd_rf_usbc90 anchor not found in bot/telegram_bot.py"
        txt = txt.replace("def main()", extra_cmds + "\n\ndef main()", 1)
        txt = txt.replace(
            anchor,
            anchor + '\n    app.add_handler(CommandHandler("rf_pivot", cmd_rf_pivot))\n    app.add_handler(CommandHandler("rf_360hz", cmd_rf_360hz))',
            1,
        )

    p.write_text(txt, encoding="utf-8")
    print("OK: patched bot/telegram_bot.py (/rf_pivot, /rf_360hz)")


def patch_sw():
    p = ROOT / "sw.js"
    txt = p.read_text(encoding="utf-8")
    txt = re.sub(
        r'const\s+CACHE_NAME\s*=\s*"monitor-db-cache-[^"]+";',
        'const CACHE_NAME = "monitor-db-cache-2026-11-30z255";',
        txt,
        count=1,
    )
    p.write_text(txt, encoding="utf-8")
    print("OK: bumped sw.js to z255")


def patch_pre_deploy():
    p = ROOT / "scripts" / "pre_deploy_check.py"
    txt = p.read_text(encoding="utf-8")

    txt = txt.replace("assert len(_seo_files) == 90,", "assert len(_seo_files) == 93,")
    txt = txt.replace("Expected 90 SEO pages", "Expected 93 SEO pages")
    txt = txt.replace("assert len(_sm_locs) == 91,", "assert len(_sm_locs) == 94,")
    txt = txt.replace("Expected 91 sitemap.xml URLs", "Expected 94 sitemap.xml URLs")
    txt = txt.replace("monitor-db-cache-2026-11-30z250", "monitor-db-cache-2026-11-30z255")
    txt = txt.replace("sw.js not bumped to z250", "sw.js not bumped to z255")

    w255_gate = """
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
"""
    if "Wave 251-255 checks" not in txt:
        anchor = '    print("\\nALL PRE-DEPLOY CHECKS PASSED!'
        assert anchor in txt, "pre_deploy_check.py final print anchor not found"
        txt = txt.replace(anchor, w255_gate + "\n" + anchor, 1)

    p.write_text(txt, encoding="utf-8")
    print("OK: patched scripts/pre_deploy_check.py")


if __name__ == "__main__":
    patch_html()
    patch_build_database()
    patch_bot()
    patch_sw()
    patch_pre_deploy()
