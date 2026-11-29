#!/usr/bin/env python3
"""Apply Wave 191-195 code updates across:
- monitor_full_database.html:
  1. Guaranteed #divModalDirectLinksW195 card in #mdlDetail (BOTH Lite and Full modes) showing ALL verified direct store links & review link whenever present.
  2. #chkCatDirectRfOnlyW195 filter with live #spnDirectRfCountW195 counter.
  3. Store count badge ("N магаз.") in modal links card and catalog rows.
  4. Wave 195 footer release label.
- build_database.py (api/v1/direct_rf.json + 57 SEO pages / 58 sitemap URLs)
- bot/telegram_bot.py (/rf_oled, /rf_miniled)
- sw.js (monitor-db-cache-2026-11-30z195)
- scripts/pre_deploy_check.py (Wave 191-195 CI gate)
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def patch_html():
    p = ROOT / "monitor_full_database.html"
    txt = p.read_text(encoding="utf-8")

    # 1. Add #chkCatDirectRfOnlyW195 right after #chkCatHasKvmW190 label
    if 'id="chkCatDirectRfOnlyW195"' not in txt:
        anchor_kvm = '<input type="checkbox" id="chkCatHasKvmW190" class="accent-blue-600" /> Есть KVM\n </label>'
        assert anchor_kvm in txt, "chkCatHasKvmW190 label anchor not found"
        rf_chk = (
            '\n <label class="inline-flex items-center gap-1.5 font-semibold text-slate-800 dark:text-slate-200 bg-slate-100 dark:bg-slate-800 border border-slate-300 dark:border-slate-600 px-2.5 py-1 rounded-lg cursor-pointer text-xs" title="Показать только модели с проверенными прямыми ссылками магазинов РФ (DNS, Ситилинк, Регард, Ozon, WB)">\n'
            ' <input type="checkbox" id="chkCatDirectRfOnlyW195" class="accent-blue-600" /> Прямая ссылка РФ (<span id="spnDirectRfCountW195">0</span>)\n'
            ' </label>'
        )
        txt = txt.replace(anchor_kvm, anchor_kvm + rf_chk, 1)

    # 2. Wire onlyDirectRfW195 in renderCatalog()
    if "onlyDirectRfW195" not in txt:
        anchor_var = 'const onlyHasKvmW190 = (document.getElementById("chkCatHasKvmW190") || {}).checked || false;'
        assert anchor_var in txt, "onlyHasKvmW190 var anchor not found"
        txt = txt.replace(
            anchor_var,
            anchor_var + '\n const onlyDirectRfW195 = (document.getElementById("chkCatDirectRfOnlyW195") || {}).checked || false;',
            1,
        )
        anchor_flt = 'if (onlyHasKvmW190 && !r.has_kvm) return false;'
        assert anchor_flt in txt, "onlyHasKvmW190 filter anchor not found"
        txt = txt.replace(
            anchor_flt,
            anchor_flt + '\n if (onlyDirectRfW195 && !(Array.isArray(r.stores) && r.stores.length > 0)) return false;',
            1,
        )

    # 3. Inject buildModalDirectLinksCardW195(r) into BOTH Lite and Full modes of #mdlDetail
    if "buildModalDirectLinksCardW195(r)" not in txt:
        # Lite mode: right after buildLiteBuyerSummaryCardHtml(r)
        lite_anchor = "buildLiteBuyerSummaryCardHtml(r) + (typeof buildVsMyMonitorHtmlW160 === 'function' ? buildVsMyMonitorHtmlW160(r) : '')"
        assert lite_anchor in txt, "Lite mode mdlBody anchor not found"
        txt = txt.replace(
            lite_anchor,
            "buildLiteBuyerSummaryCardHtml(r) + (typeof buildModalDirectLinksCardW195 === 'function' ? buildModalDirectLinksCardW195(r) : '') + (typeof buildVsMyMonitorHtmlW160 === 'function' ? buildVsMyMonitorHtmlW160(r) : '')",
            1,
        )
        # Full mode: right after <div id="mdlSecPassport"></div>` +
        full_anchor = '`</div><div id="mdlSecPassport"></div>` +'
        assert full_anchor in txt, "Full mode mdlSecPassport anchor not found"
        txt = txt.replace(
            full_anchor,
            full_anchor + "\n (typeof buildModalDirectLinksCardW195 === 'function' ? buildModalDirectLinksCardW195(r) : '') +",
            1,
        )

    # 4. Update footer release label Wave 190 -> Wave 195
    txt = txt.replace("Релиз: <strong>Wave 190</strong>", "Релиз: <strong>Wave 195</strong>")

    # 5. Add Wave 195 JS module: buildModalDirectLinksCardW195 + live RF count + filter listeners
    if "WINUI3_W195_DIRECT_LINKS_CARD_AND_FILTER" not in txt:
        w195_js = """
/* WINUI3_W195_DIRECT_LINKS_CARD_AND_FILTER */
function buildModalDirectLinksCardW195(r) {
  try {
    if (!r) return "";
    const stores = Array.isArray(r.stores)
      ? r.stores.filter(s => s && typeof s.url === "string" && /^https?:\\/\\//i.test(s.url.trim()))
      : [];
    const revUrl = (typeof r.rev_url === "string" && /^https?:\\/\\//i.test(r.rev_url.trim())) ? r.rev_url.trim() : "";
    if (!stores.length && !revUrl) return "";

    const storeBtns = stores.map(s => {
      const safeName = String(s.name || "Магазин").replace(/</g, "&lt;");
      const safeUrl = String(s.url || "").trim().replace(/"/g, "&quot;");
      return `<a href="${safeUrl}" target="_blank" rel="noopener noreferrer" class="winui-store-btn inline-flex items-center gap-1 px-2.5 py-1 rounded-md text-xs font-semibold border border-slate-300 dark:border-slate-600 bg-white dark:bg-slate-800 text-slate-800 dark:text-slate-100 hover:border-blue-500 transition" title="${safeUrl}">${safeName} ↗</a>`;
    }).join("");

    const revBtn = revUrl
      ? `<a href="${revUrl.replace(/"/g, "&quot;")}" target="_blank" rel="noopener noreferrer" class="inline-flex items-center gap-1 px-2.5 py-1 rounded-md text-xs font-semibold border border-emerald-300 dark:border-emerald-700 bg-emerald-50 dark:bg-emerald-950/40 text-emerald-800 dark:text-emerald-300 hover:underline transition">Обзор: ${(String(r.rev_auth || "Открыть")).replace(/</g, "&lt;")} ↗</a>`
      : "";

    const cntBadge = stores.length > 0
      ? `<span class="px-1.5 py-0.5 rounded bg-slate-200/80 dark:bg-slate-700 text-[10px] font-semibold text-slate-700 dark:text-slate-200">${stores.length} магаз.</span>`
      : "";

    return `<div id="divModalDirectLinksW195" class="mb-2.5 p-3 rounded-xl border border-slate-200 dark:border-slate-700 bg-slate-50/90 dark:bg-slate-800/70">
      <div class="flex flex-wrap items-center justify-between gap-2 mb-2">
        <span class="text-xs font-bold text-slate-900 dark:text-slate-100">Прямые проверенные ссылки на модель</span>
        ${cntBadge}
      </div>
      <div class="flex flex-wrap items-center gap-1.5">${storeBtns}${revBtn}</div>
    </div>`;
  } catch (e) {
    return "";
  }
}

(function() {
  function initW195DirectRfControls() {
    try {
      const spn = document.getElementById("spnDirectRfCountW195");
      if (spn && typeof DB !== "undefined" && Array.isArray(DB.catalog)) {
        const cnt = DB.catalog.filter(m => Array.isArray(m.stores) && m.stores.length > 0).length;
        spn.textContent = cnt.toLocaleString("ru-RU");
      }
      const chk = document.getElementById("chkCatDirectRfOnlyW195");
      if (chk && !chk.dataset.w195Bound) {
        chk.dataset.w195Bound = "1";
        chk.addEventListener("change", () => {
          if (typeof renderCatalog === "function") renderCatalog();
        });
      }
      const rst = document.getElementById("btnResetFilters");
      if (rst && !rst.dataset.w195Bound) {
        rst.dataset.w195Bound = "1";
        rst.addEventListener("click", () => {
          const c = document.getElementById("chkCatDirectRfOnlyW195");
          if (c) c.checked = false;
        });
      }
    } catch (e) {}
  }

  setTimeout(initW195DirectRfControls, 280);
})();
"""
        idx_end = txt.rfind("</script>")
        assert idx_end != -1, "closing </script> not found"
        txt = txt[:idx_end] + w195_js + "\n" + txt[idx_end:]

    p.write_text(txt, encoding="utf-8")
    print("OK: patched monitor_full_database.html (#divModalDirectLinksW195 in Lite+Full, #chkCatDirectRfOnlyW195, Wave 195 footer)")


def patch_build_database():
    p = ROOT / "build_database.py"
    txt = p.read_text(encoding="utf-8")

    # 1. Add api/v1/direct_rf.json
    if '"direct_rf": "api/v1/direct_rf.json"' not in txt:
        txt = txt.replace(
            '"color_pro": "api/v1/color_pro.json",',
            '"color_pro": "api/v1/color_pro.json",\n            "direct_rf": "api/v1/direct_rf.json",',
            1,
        )
        txt = txt.replace(
            'dump_j("color_pro.json", color_pro_rows)',
            'dump_j("color_pro.json", color_pro_rows)\n    direct_rf_rows = [m for m in (master.get("catalog") or []) if isinstance(m.get("stores"), list) and len(m.get("stores")) > 0]\n    dump_j("direct_rf.json", direct_rf_rows)',
            1,
        )

    # 2. Expand SEO cluster 54 -> 57 pages (direct-rf-oled, direct-rf-miniled, direct-rf-4k)
    if '"direct-rf-oled"' not in txt:
        extra_seo = """        (
            "direct-rf-oled",
            "OLED-мониторы с прямыми проверенными карточками в РФ (2026)",
            "Топ-25 актуальных OLED, QD-OLED и WOLED мониторов, для которых в базе закреплены прямые карточки магазинов РФ (DNS, Ситилинк, Регард, Ozon).",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if "oled" in str(r.get("ptype") or "").lower() and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-miniled",
            "Mini-LED мониторы с прямыми проверенными карточками в РФ (2026)",
            "Топ-25 Mini-LED мониторов с локальным затемнением FALD и HDR 1000–1400 нит с прямыми ссылками на карточки магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if "mini-led" in str(r.get("ptype") or "").lower() and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-4k",
            "4K-мониторы с прямыми проверенными карточками в РФ (2026)",
            "Топ-25 4K UHD (3840×2160) мониторов 2024–2026 для игр, консолей и работы с прямыми проверенными карточками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if "3840" in str(r.get("res") or "") and int(r.get("year") or 0) >= 2024 and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
"""
        anchor = '        (\n            "tests",'
        assert anchor in txt, "tests SEO anchor not found in build_database.py"
        txt = txt.replace(anchor, extra_seo + anchor, 1)

    p.write_text(txt, encoding="utf-8")
    print("OK: patched build_database.py (57 SEO pages + api/v1/direct_rf.json)")


def patch_bot():
    p = ROOT / "bot" / "telegram_bot.py"
    txt = p.read_text(encoding="utf-8")

    if "async def cmd_rf_oled(" not in txt:
        extra_cmds = """

async def cmd_rf_oled(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    \"\"\"Show top OLED monitors with verified direct RF store links.\"\"\"
    pool = [
        r for r in CATALOG
        if "oled" in str(r.get("ptype") or "").lower()
        and isinstance(r.get("stores"), list)
        and len(r.get("stores")) > 0
    ]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("OLED-мониторы с прямыми ссылками РФ не найдены.")
        return
    lines = ["Топ OLED-мониторов с прямыми карточками РФ:"]
    for i, m in enumerate(top, 1):
        st = m["stores"][0]
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}) — {st.get('name')}: {st.get('url')}")
    await update.message.reply_text("\\n".join(lines))


async def cmd_rf_miniled(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    \"\"\"Show top Mini-LED monitors with verified direct RF store links.\"\"\"
    pool = [
        r for r in CATALOG
        if "mini-led" in str(r.get("ptype") or "").lower()
        and isinstance(r.get("stores"), list)
        and len(r.get("stores")) > 0
    ]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("Mini-LED мониторы с прямыми ссылками РФ не найдены.")
        return
    lines = ["Топ Mini-LED мониторов с прямыми карточками РФ:"]
    for i, m in enumerate(top, 1):
        st = m["stores"][0]
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}) — {st.get('name')}: {st.get('url')}")
    await update.message.reply_text("\\n".join(lines))
"""
        anchor = '    app.add_handler(CommandHandler("esports24", cmd_esports24))'
        assert anchor in txt, "cmd_esports24 anchor not found in bot/telegram_bot.py"
        txt = txt.replace("def main()", extra_cmds + "\n\ndef main()", 1)
        txt = txt.replace(
            anchor,
            anchor + '\n    app.add_handler(CommandHandler("rf_oled", cmd_rf_oled))\n    app.add_handler(CommandHandler("rf_miniled", cmd_rf_miniled))',
            1,
        )

    p.write_text(txt, encoding="utf-8")
    print("OK: patched bot/telegram_bot.py (/rf_oled, /rf_miniled)")


def patch_sw():
    p = ROOT / "sw.js"
    txt = p.read_text(encoding="utf-8")
    txt = re.sub(
        r'const\s+CACHE_NAME\s*=\s*"monitor-db-cache-[^"]+";',
        'const CACHE_NAME = "monitor-db-cache-2026-11-30z195";',
        txt,
        count=1,
    )
    p.write_text(txt, encoding="utf-8")
    print("OK: bumped sw.js to z195")


def patch_pre_deploy():
    p = ROOT / "scripts" / "pre_deploy_check.py"
    txt = p.read_text(encoding="utf-8")

    txt = txt.replace("assert len(_seo_files) == 54,", "assert len(_seo_files) == 57,")
    txt = txt.replace("Expected 54 SEO pages", "Expected 57 SEO pages")
    txt = txt.replace("assert len(_sm_locs) == 55,", "assert len(_sm_locs) == 58,")
    txt = txt.replace("Expected 55 sitemap.xml URLs", "Expected 58 sitemap.xml URLs")
    txt = txt.replace("monitor-db-cache-2026-11-30z190", "monitor-db-cache-2026-11-30z195")
    txt = txt.replace("sw.js not bumped to z190", "sw.js not bumped to z195")

    w195_gate = """
    # Mega-Release Wave 191-195 checks: api/v1/direct_rf.json, 57 SEO pages, 58 sitemap URLs, Guaranteed modal direct links card (#divModalDirectLinksW195), Direct-RF-only filter + live counter, /rf_oled & /rf_miniled, sw.js z195
    with open("api/v1/direct_rf.json", "r", encoding="utf-8") as _f_drf:
        _ddrf = json.load(_f_drf)
    assert isinstance(_ddrf, list) and len(_ddrf) >= 1250, f"api/v1/direct_rf.json too small: {len(_ddrf)}"
    for _tok195 in ("WINUI3_W195_DIRECT_LINKS_CARD_AND_FILTER", "buildModalDirectLinksCardW195", "divModalDirectLinksW195", "chkCatDirectRfOnlyW195", "spnDirectRfCountW195"):
        assert _tok195 in (_aj + _ae), f"split JS missing Wave 195 token {_tok195}"
    _bot_txt195 = open("bot/telegram_bot.py", encoding="utf-8").read()
    assert "cmd_rf_oled" in _bot_txt195 and "cmd_rf_miniled" in _bot_txt195, "bot/telegram_bot.py missing /rf_oled or /rf_miniled"
    print(f"OK: Verified Mega-Release Wave 191-195 (direct_rf={len(_ddrf)}, 57 SEO pages, 58 sitemap URLs, Modal direct links card, Direct-RF filter+count, /rf_oled & /rf_miniled, sw.js z195)")
"""
    if "Wave 191-195 checks" not in txt:
        anchor = '    print("\\nALL PRE-DEPLOY CHECKS PASSED!'
        assert anchor in txt, "pre_deploy_check.py final print anchor not found"
        txt = txt.replace(anchor, w195_gate + "\n" + anchor, 1)

    p.write_text(txt, encoding="utf-8")
    print("OK: patched scripts/pre_deploy_check.py")


if __name__ == "__main__":
    patch_html()
    patch_build_database()
    patch_bot()
    patch_sw()
    patch_pre_deploy()
