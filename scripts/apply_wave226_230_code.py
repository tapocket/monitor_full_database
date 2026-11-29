#!/usr/bin/env python3
"""Apply Wave 226-230 code updates across:
- monitor_full_database.html:
  1. Add "С 2+ магазинами РФ" filter checkbox (#chkCatMultiStoreW230 + #spnMultiStoreCntW230) in Catalog.
  2. Add "Копировать ссылки Топ-10" button (#btnCopyFinderStoresW230) in Finder.
  3. Annotate store dropdown (#selCatStoreW205) and brand filter options with live direct-RF counts.
  4. Update footer release label Wave 225 -> Wave 230 + marker WINUI3_W230_MULTISTORE_FINDER_BRAND_RF.
- build_database.py:
  1. api/v1/direct_rf_4k.json.
  2. Expand SEO cluster 75 -> 78 pages (direct-rf-matte-oled, direct-rf-curved, direct-rf-ps5-pro; 79 sitemap URLs).
- bot/telegram_bot.py (/rf_ps5, /rf_curved).
- sw.js (monitor-db-cache-2026-11-30z230).
- scripts/pre_deploy_check.py (Wave 226-230 CI gate).
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def patch_html():
    p = ROOT / "monitor_full_database.html"
    txt = p.read_text(encoding="utf-8")

    # 1. Add #chkCatMultiStoreW230 checkbox right after #selCatStoreW205
    if "chkCatMultiStoreW230" not in txt:
        sel_end = '</select>'
        pos_sel = txt.find('id="selCatStoreW205"')
        assert pos_sel != -1, "selCatStoreW205 not found"
        pos_end = txt.find(sel_end, pos_sel)
        assert pos_end != -1, "selCatStoreW205 closing select not found"
        ins = pos_end + len(sel_end)
        chk_html = (
            '\n <label class="inline-flex items-center gap-1.5 font-semibold text-slate-800 dark:text-slate-200 bg-slate-100 dark:bg-slate-800 border border-slate-300 dark:border-slate-600 px-2.5 py-1 rounded-lg cursor-pointer text-xs" title="Показать только модели с 2 и более проверенными прямыми карточками магазинов РФ">'
            '<input type="checkbox" id="chkCatMultiStoreW230" class="accent-blue-600" /> 2+ магазина РФ (<span id="spnMultiStoreCntW230">0</span>)'
            '</label>'
        )
        txt = txt[:ins] + chk_html + txt[ins:]

    # Wire #chkCatMultiStoreW230 into renderCatalog filter
    if "onlyMultiStoreW230" not in txt:
        var_anchor = 'const storeFilterW205 = (document.getElementById("selCatStoreW205") || {}).value || "all";'
        assert var_anchor in txt, "storeFilterW205 var anchor not found"
        txt = txt.replace(
            var_anchor,
            var_anchor + '\n const onlyMultiStoreW230 = (document.getElementById("chkCatMultiStoreW230") || {}).checked || false;',
            1,
        )
        pred_anchor = 'if (onlyDirectRfW195 && !(Array.isArray(r.stores) && r.stores.length)) return false;'
        if pred_anchor not in txt:
            m = re.search(r'if\s*\(\s*onlyDirectRfW195[^\n]+return false;', txt)
            assert m, "onlyDirectRfW195 filter predicate not found"
            pred_anchor = m.group(0)
        txt = txt.replace(
            pred_anchor,
            pred_anchor + '\n if (onlyMultiStoreW230 && !(Array.isArray(r.stores) && r.stores.length >= 2)) return false;',
            1,
        )

    # 2. Add #btnCopyFinderStoresW230 button right after #btnExportFinderCsv
    if "btnCopyFinderStoresW230" not in txt:
        fnd_csv_anchor = 'Скачать CSV</button>'
        assert fnd_csv_anchor in txt, "btnExportFinderCsv closing button not found"
        fnd_copy_btn = (
            fnd_csv_anchor
            + '\n <button type="button" id="btnCopyFinderStoresW230" class="text-blue-700 dark:text-blue-300 hover:underline font-bold mr-2" title="Скопировать в буфер прямые ссылки РФ для Топ-10 моделей текущей подборки">Копировать ссылки Топ-10</button>'
        )
        txt = txt.replace(fnd_csv_anchor, fnd_copy_btn, 1)

    # 3. Add JS handlers for #chkCatMultiStoreW230, #btnCopyFinderStoresW230, live store/brand direct-RF counts
    if "WINUI3_W230_MULTISTORE_FINDER_BRAND_RF" not in txt:
        hook_anchor = 'setTimeout(initW205StoreFilter, 320);'
        assert hook_anchor in txt, "initW205StoreFilter timeout anchor not found"
        w230_js = """
  /* WINUI3_W230_MULTISTORE_FINDER_BRAND_RF */
  function initW230Enhancements() {
    try {
      if (typeof DB !== "undefined" && Array.isArray(DB.catalog)) {
        const multiCnt = DB.catalog.filter(m => Array.isArray(m.stores) && m.stores.length >= 2).length;
        const spn = document.getElementById("spnMultiStoreCntW230");
        if (spn) spn.textContent = multiCnt;
        const selSt = document.getElementById("selCatStoreW205");
        if (selSt && !selSt.dataset.w230Cnt) {
          selSt.dataset.w230Cnt = "1";
          Array.from(selSt.options).forEach(opt => {
            if (opt.value && opt.value !== "all") {
              const c = DB.catalog.filter(m => (m.stores || []).some(s => String(s.url || "").toLowerCase().includes(opt.value))).length;
              if (c > 0 && !opt.textContent.includes("(")) opt.textContent = `${opt.textContent} (${c})`;
            }
          });
        }
        const brandCounts = {};
        DB.catalog.forEach(m => {
          if (Array.isArray(m.stores) && m.stores.length) {
            const b = String(m.brand || "");
            if (b) brandCounts[b] = (brandCounts[b] || 0) + 1;
          }
        });
        document.querySelectorAll('#selCatBrandW165 option, #fltCatBrand option').forEach(opt => {
          const b = opt.value;
          if (b && b !== "all" && brandCounts[b] && !opt.textContent.includes("РФ:")) {
            opt.textContent = `${opt.textContent} [РФ: ${brandCounts[b]}]`;
          }
        });
      }
      const chkM = document.getElementById("chkCatMultiStoreW230");
      if (chkM && !chkM.dataset.w230Bound) {
        chkM.dataset.w230Bound = "1";
        chkM.addEventListener("change", () => { if (typeof renderCatalog === "function") renderCatalog(); });
      }
      const rst = document.getElementById("btnResetFilters");
      if (rst && !rst.dataset.w230Reset) {
        rst.dataset.w230Reset = "1";
        rst.addEventListener("click", () => {
          const c = document.getElementById("chkCatMultiStoreW230");
          if (c) c.checked = false;
        });
      }
    } catch (e) {}
  }
  document.addEventListener("click", ev => {
    const btn = ev.target && ev.target.closest ? ev.target.closest("#btnCopyFinderStoresW230") : null;
    if (!btn) return;
    try {
      const pool = Array.isArray(window.__lastFinderFiltered) ? window.__lastFinderFiltered : [];
      const lines = [];
      pool.filter(m => Array.isArray(m.stores) && m.stores.length).slice(0, 10).forEach(m => {
        const sts = m.stores.filter(s => s && s.url);
        if (sts.length) lines.push(`${m.model}: ` + sts.map(s => `${s.name || "РФ"} — ${s.url}`).join(" | "));
      });
      if (!lines.length) {
        if (typeof showToast === "function") showToast("В текущей подборке нет моделей с прямыми ссылками РФ");
        return;
      }
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(lines.join("\\n")).then(() => {
          if (typeof showToast === "function") showToast(`Скопированы прямые ссылки для Топ-${lines.length} моделей подборки`);
        });
      }
    } catch (e) {}
  });
  setTimeout(initW230Enhancements, 360);
"""
        txt = txt.replace(hook_anchor, hook_anchor + w230_js, 1)

    # 4. Update footer release label Wave 225 -> Wave 230
    txt = txt.replace("Релиз: <strong>Wave 225</strong>", "Релиз: <strong>Wave 230</strong>")

    p.write_text(txt, encoding="utf-8")
    print("OK: patched monitor_full_database.html (Multi-store 2+ filter, Finder Top-10 links copy, Store/Brand RF counts, Wave 230)")


def patch_build_database():
    p = ROOT / "build_database.py"
    txt = p.read_text(encoding="utf-8")

    # 1. Add api/v1/direct_rf_4k.json
    if '"direct_rf_4k": "api/v1/direct_rf_4k.json"' not in txt:
        txt = txt.replace(
            '"direct_rf_240hz": "api/v1/direct_rf_240hz.json",',
            '"direct_rf_240hz": "api/v1/direct_rf_240hz.json",\n            "direct_rf_4k": "api/v1/direct_rf_4k.json",',
            1,
        )
        txt = txt.replace(
            'dump_j("direct_rf_240hz.json", direct_rf_240hz_rows)',
            'dump_j("direct_rf_240hz.json", direct_rf_240hz_rows)\n    direct_rf_4k_rows = [m for m in direct_rf_rows if "3840" in str(m.get("res") or "") or "4k" in str(m.get("res") or "").lower()]\n    dump_j("direct_rf_4k.json", direct_rf_4k_rows)',
            1,
        )

    # 2. Expand SEO cluster 75 -> 78 pages (direct-rf-matte-oled, direct-rf-curved, direct-rf-ps5-pro)
    if '"direct-rf-matte-oled"' not in txt:
        extra_seo = """        (
            "direct-rf-matte-oled",
            "Матовые OLED-мониторы (Anti-Glare) с прямыми карточками РФ (2026)",
            "Топ-25 матовых QD-OLED и WOLED мониторов для ярких комнат без бликов с проверенными прямыми ссылками РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if "oled" in str(r.get("ptype") or "").lower() and any(k in str(r.get("coat") or "").lower() for k in ("мат", "matte", "anti-glare")) and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-curved",
            "Изогнутые мониторы (Curved 800R–1800R) с прямыми карточками РФ (2026)",
            "Топ-25 изогнутых мониторов OLED, Mini-LED и VA (27″–49″) с проверенными прямыми ссылками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if any(k in (str(r.get("ptype") or "") + " " + str(r.get("comm") or "") + " " + str(r.get("model") or "")).lower() for k in ("curved", "изогнут", "1000r", "1500r", "1800r", "800r")) and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-ps5-pro",
            "Мониторы для PS5 Pro / Xbox (HDMI 2.1, 120+ Гц) с прямыми карточками РФ (2026)",
            "Топ-25 консольных мониторов с HDMI 2.1, VRR и 120–240 Гц с проверенными прямыми ссылками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if "hdmi 2.1" in str(r.get("ports") or "").lower() and int(r.get("max_hz") or 0) >= 120 and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
"""
        anchor = '        (\n            "tests",'
        assert anchor in txt, "tests SEO anchor not found in build_database.py"
        txt = txt.replace(anchor, extra_seo + anchor, 1)

    p.write_text(txt, encoding="utf-8")
    print("OK: patched build_database.py (78 SEO pages + api/v1/direct_rf_4k.json)")


def patch_bot():
    p = ROOT / "bot" / "telegram_bot.py"
    txt = p.read_text(encoding="utf-8")

    if "async def cmd_rf_ps5(" not in txt:
        extra_cmds = """

async def cmd_rf_ps5(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    \"\"\"Show top PS5 Pro / HDMI 2.1 monitors with verified direct RF store links.\"\"\"
    pool = [
        r for r in CATALOG
        if "hdmi 2.1" in str(r.get("ports") or "").lower()
        and int(r.get("max_hz") or 0) >= 120
        and isinstance(r.get("stores"), list)
        and len(r.get("stores")) > 0
    ]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("Мониторы с HDMI 2.1 для PS5 Pro и прямыми ссылками РФ не найдены.")
        return
    lines = ["Топ мониторов для PS5 Pro (HDMI 2.1, 120+ Гц) с прямыми карточками РФ:"]
    for i, m in enumerate(top, 1):
        st = m["stores"][0]
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}) — {st.get('name')}: {st.get('url')}")
    await update.message.reply_text("\\n".join(lines))


async def cmd_rf_curved(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    \"\"\"Show top curved monitors with verified direct RF store links.\"\"\"
    pool = [
        r for r in CATALOG
        if any(k in (str(r.get("ptype") or "") + " " + str(r.get("comm") or "") + " " + str(r.get("model") or "")).lower() for k in ("curved", "изогнут", "1000r", "1500r", "1800r", "800r"))
        and isinstance(r.get("stores"), list)
        and len(r.get("stores")) > 0
    ]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("Изогнутые мониторы с прямыми ссылками РФ не найдены.")
        return
    lines = ["Топ изогнутых мониторов (Curved) с прямыми карточками РФ:"]
    for i, m in enumerate(top, 1):
        st = m["stores"][0]
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}) — {st.get('name')}: {st.get('url')}")
    await update.message.reply_text("\\n".join(lines))
"""
        anchor = '    app.add_handler(CommandHandler("rf_tandem", cmd_rf_tandem))'
        assert anchor in txt, "cmd_rf_tandem anchor not found in bot/telegram_bot.py"
        txt = txt.replace("def main()", extra_cmds + "\n\ndef main()", 1)
        txt = txt.replace(
            anchor,
            anchor + '\n    app.add_handler(CommandHandler("rf_ps5", cmd_rf_ps5))\n    app.add_handler(CommandHandler("rf_curved", cmd_rf_curved))',
            1,
        )

    p.write_text(txt, encoding="utf-8")
    print("OK: patched bot/telegram_bot.py (/rf_ps5, /rf_curved)")


def patch_sw():
    p = ROOT / "sw.js"
    txt = p.read_text(encoding="utf-8")
    txt = re.sub(
        r'const\s+CACHE_NAME\s*=\s*"monitor-db-cache-[^"]+";',
        'const CACHE_NAME = "monitor-db-cache-2026-11-30z230";',
        txt,
        count=1,
    )
    p.write_text(txt, encoding="utf-8")
    print("OK: bumped sw.js to z230")


def patch_pre_deploy():
    p = ROOT / "scripts" / "pre_deploy_check.py"
    txt = p.read_text(encoding="utf-8")

    txt = txt.replace("assert len(_seo_files) == 75,", "assert len(_seo_files) == 78,")
    txt = txt.replace("Expected 75 SEO pages", "Expected 78 SEO pages")
    txt = txt.replace("assert len(_sm_locs) == 76,", "assert len(_sm_locs) == 79,")
    txt = txt.replace("Expected 76 sitemap.xml URLs", "Expected 79 sitemap.xml URLs")
    txt = txt.replace("monitor-db-cache-2026-11-30z225", "monitor-db-cache-2026-11-30z230")
    txt = txt.replace("sw.js not bumped to z225", "sw.js not bumped to z230")

    w230_gate = """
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
"""
    if "Wave 226-230 checks" not in txt:
        anchor = '    print("\\nALL PRE-DEPLOY CHECKS PASSED!'
        assert anchor in txt, "pre_deploy_check.py final print anchor not found"
        txt = txt.replace(anchor, w230_gate + "\n" + anchor, 1)

    p.write_text(txt, encoding="utf-8")
    print("OK: patched scripts/pre_deploy_check.py")


if __name__ == "__main__":
    patch_html()
    patch_build_database()
    patch_bot()
    patch_sw()
    patch_pre_deploy()
