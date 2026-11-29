#!/usr/bin/env python3
"""Apply Wave 231-235 code updates across:
- monitor_full_database.html:
  1. Add "Обзоры + РФ" filter checkbox (#chkCatReviewedDirectRfW235 + #spnRevDirectRfCntW235) in Catalog.
  2. Add clickable direct RF store links (.cmp-suggest-links-w235) inside divCompareSingleSuggest competitor cards.
  3. Show RF coverage percentage (%) in footer stats strip + Wave 235 release label + marker WINUI3_W235_REV_DIRECT_RF_PCT.
- build_database.py:
  1. api/v1/direct_rf_qhd.json.
  2. Expand SEO cluster 78 -> 81 pages (direct-rf-portable, direct-rf-color-pro, direct-rf-eye-care; 82 sitemap URLs).
- bot/telegram_bot.py (/rf_portable, /rf_color).
- sw.js (monitor-db-cache-2026-11-30z235).
- scripts/pre_deploy_check.py (Wave 231-235 CI gate, including direct_rf >= 1400 milestone).
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def patch_html():
    p = ROOT / "monitor_full_database.html"
    txt = p.read_text(encoding="utf-8")

    # 1. Add #chkCatReviewedDirectRfW235 right after #chkCatMultiStoreW230 label
    if "chkCatReviewedDirectRfW235" not in txt:
        anchor_lbl = '2+ магазина РФ (<span id="spnMultiStoreCntW230">0</span>)</label>'
        assert anchor_lbl in txt, "chkCatMultiStoreW230 closing label not found"
        chk_rev_rf = (
            anchor_lbl
            + '\n <label class="inline-flex items-center gap-1.5 font-semibold text-slate-800 dark:text-slate-200 bg-slate-100 dark:bg-slate-800 border border-slate-300 dark:border-slate-600 px-2.5 py-1 rounded-lg cursor-pointer text-xs" title="Показать только модели с замерами/обзором и прямой карточкой магазина РФ">'
            '<input type="checkbox" id="chkCatReviewedDirectRfW235" class="accent-blue-600" /> Обзоры + РФ (<span id="spnRevDirectRfCntW235">0</span>)'
            '</label>'
        )
        txt = txt.replace(anchor_lbl, chk_rev_rf, 1)

    # Wire #chkCatReviewedDirectRfW235 into renderCatalog filter
    if "onlyRevDirectRfW235" not in txt:
        var_anchor = 'const onlyMultiStoreW230 = (document.getElementById("chkCatMultiStoreW230") || {}).checked || false;'
        assert var_anchor in txt, "onlyMultiStoreW230 var anchor not found"
        txt = txt.replace(
            var_anchor,
            var_anchor + '\n const onlyRevDirectRfW235 = (document.getElementById("chkCatReviewedDirectRfW235") || {}).checked || false;',
            1,
        )
        pred_anchor = 'if (onlyMultiStoreW230 && !(Array.isArray(r.stores) && r.stores.length >= 2)) return false;'
        assert pred_anchor in txt, "onlyMultiStoreW230 predicate anchor not found"
        txt = txt.replace(
            pred_anchor,
            pred_anchor + '\n if (onlyRevDirectRfW235 && !(Boolean(r.rev_url) && Array.isArray(r.stores) && r.stores.length > 0)) return false;',
            1,
        )

    # 2. Add clickable direct RF store links inside divCompareSingleSuggest competitor cards
    if "cmp-suggest-links-w235" not in txt:
        sug_anchor = '<button type="button" class="btn-add-cmp-cand bg-blue-600'
        assert sug_anchor in txt, "btn-add-cmp-cand anchor not found"
        sug_links = (
            '${(Array.isArray(c.stores) && c.stores.length) ? `<div class="cmp-suggest-links-w235 flex flex-wrap gap-1">${c.stores.slice(0, 3).map(s => `<a href="${String(s.url || "").replace(/"/g, "&quot;")}" target="_blank" rel="noopener noreferrer" class="winui-store-btn px-1.5 py-0.5 rounded border border-slate-300 dark:border-slate-600 bg-slate-50 dark:bg-slate-800 text-[10px] font-semibold text-blue-700 dark:text-blue-300 hover:underline">${String(s.name || "Магазин").replace(/</g, "&lt;")}</a>`).join("")}</div>` : ""}\n '
        )
        txt = txt.replace(sug_anchor, sug_links + sug_anchor, 1)

    # 3. Show RF coverage percentage (%) in footer stats strip + Wave 235 label + W235 init
    if "WINUI3_W235_REV_DIRECT_RF_PCT" not in txt:
        old_ftr = '<span>• Прямые карточки РФ: <strong>${direct.toLocaleString("ru-RU")}</strong> (DNS: ${dnsCnt}, Ситилинк: ${citiCnt}${otherRfCnt ? ", др.: " + otherRfCnt : ""})</span><span>• Релиз: <strong>Wave 230</strong></span>'
        assert old_ftr in txt, "Wave 230 footer stats anchor not found"
        new_ftr = (
            '<span>• Прямые карточки РФ: <strong>${direct.toLocaleString("ru-RU")}</strong> (${total ? (direct * 100 / total).toFixed(1) : "0"}% • DNS: ${dnsCnt}, Ситилинк: ${citiCnt}${otherRfCnt ? ", др.: " + otherRfCnt : ""})</span>'
            '<span>• Релиз: <strong>Wave 235</strong></span>'
        )
        txt = txt.replace(old_ftr, new_ftr, 1)

        hook_anchor = 'setTimeout(initW230Enhancements, 360);'
        assert hook_anchor in txt, "initW230Enhancements timeout anchor not found"
        w235_js = """
  /* WINUI3_W235_REV_DIRECT_RF_PCT */
  function initW235Enhancements() {
    try {
      if (typeof DB !== "undefined" && Array.isArray(DB.catalog)) {
        const revRfCnt = DB.catalog.filter(m => Boolean(m.rev_url) && Array.isArray(m.stores) && m.stores.length > 0).length;
        const spn = document.getElementById("spnRevDirectRfCntW235");
        if (spn) spn.textContent = revRfCnt;
      }
      const chk = document.getElementById("chkCatReviewedDirectRfW235");
      if (chk && !chk.dataset.w235Bound) {
        chk.dataset.w235Bound = "1";
        chk.addEventListener("change", () => { if (typeof renderCatalog === "function") renderCatalog(); });
      }
      const rst = document.getElementById("btnResetFilters");
      if (rst && !rst.dataset.w235Reset) {
        rst.dataset.w235Reset = "1";
        rst.addEventListener("click", () => {
          const c = document.getElementById("chkCatReviewedDirectRfW235");
          if (c) c.checked = false;
        });
      }
    } catch (e) {}
  }
  setTimeout(initW235Enhancements, 380);
"""
        txt = txt.replace(hook_anchor, hook_anchor + w235_js, 1)

    p.write_text(txt, encoding="utf-8")
    print("OK: patched monitor_full_database.html (Reviewed+RF filter, Compare suggest links, Footer RF %, Wave 235)")


def patch_build_database():
    p = ROOT / "build_database.py"
    txt = p.read_text(encoding="utf-8")

    # 1. Add api/v1/direct_rf_qhd.json
    if '"direct_rf_qhd": "api/v1/direct_rf_qhd.json"' not in txt:
        txt = txt.replace(
            '"direct_rf_4k": "api/v1/direct_rf_4k.json",',
            '"direct_rf_4k": "api/v1/direct_rf_4k.json",\n            "direct_rf_qhd": "api/v1/direct_rf_qhd.json",',
            1,
        )
        txt = txt.replace(
            'dump_j("direct_rf_4k.json", direct_rf_4k_rows)',
            'dump_j("direct_rf_4k.json", direct_rf_4k_rows)\n    direct_rf_qhd_rows = [m for m in direct_rf_rows if "2560x1440" in str(m.get("res") or "").lower() or "qhd" in str(m.get("res") or "").lower()]\n    dump_j("direct_rf_qhd.json", direct_rf_qhd_rows)',
            1,
        )

    # 2. Expand SEO cluster 78 -> 81 pages (direct-rf-portable, direct-rf-color-pro, direct-rf-eye-care)
    if '"direct-rf-portable"' not in txt:
        extra_seo = """        (
            "direct-rf-portable",
            "Портативные мониторы (USB-C, 13″–18″) с прямыми карточками РФ (2026)",
            "Подборка портативных мониторов для ноутбуков и консолей с проверенными прямыми ссылками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if (float(r.get("diag") or 99) <= 18.5 or "портатив" in str(r.get("use") or "").lower() or "portable" in str(r.get("model") or "").lower()) and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-color-pro",
            "Профессиональные мониторы для цветокоррекции и дизайна с прямыми карточками РФ (2026)",
            "Топ-25 мониторов ProArt, UltraSharp, BenQ PD/SW и студийных OLED/IPS с прямыми ссылками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if any(k in (str(r.get("use") or "") + " " + str(r.get("model") or "") + " " + str(r.get("comm") or "")).lower() for k in ("proart", "ultrasharp", "color", "цветокор", "дизайн", "фото", "pd27", "pd32", "sw27")) and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-eye-care",
            "Мониторы для глаз и работы с текстом (Eye-Care / Flicker-Free) с прямыми карточками РФ (2026)",
            "Топ-25 комфортных мониторов для долгой работы, чтения и программирования с проверенными прямыми ссылками РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if any(k in (str(r.get("comm") or "") + " " + str(r.get("use") or "") + " " + str(r.get("model") or "")).lower() for k in ("eye-care", "flicker", "комфорт", "глаз", "офис", "текст", "код", "e-ink")) and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
"""
        anchor = '        (\n            "tests",'
        assert anchor in txt, "tests SEO anchor not found in build_database.py"
        txt = txt.replace(anchor, extra_seo + anchor, 1)

    p.write_text(txt, encoding="utf-8")
    print("OK: patched build_database.py (81 SEO pages + api/v1/direct_rf_qhd.json)")


def patch_bot():
    p = ROOT / "bot" / "telegram_bot.py"
    txt = p.read_text(encoding="utf-8")

    if "async def cmd_rf_portable(" not in txt:
        extra_cmds = """

async def cmd_rf_portable(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    \"\"\"Show top portable monitors with verified direct RF store links.\"\"\"
    pool = [
        r for r in CATALOG
        if (float(r.get("diag") or 99) <= 18.5 or "портатив" in str(r.get("use") or "").lower() or "portable" in str(r.get("model") or "").lower())
        and isinstance(r.get("stores"), list)
        and len(r.get("stores")) > 0
    ]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("Портативные мониторы с прямыми ссылками РФ не найдены.")
        return
    lines = ["Топ портативных мониторов с прямыми карточками РФ:"]
    for i, m in enumerate(top, 1):
        st = m["stores"][0]
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}) — {st.get('name')}: {st.get('url')}")
    await update.message.reply_text("\\n".join(lines))


async def cmd_rf_color(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    \"\"\"Show top color-accurate creator monitors with verified direct RF store links.\"\"\"
    pool = [
        r for r in CATALOG
        if any(k in (str(r.get("use") or "") + " " + str(r.get("model") or "") + " " + str(r.get("comm") or "")).lower() for k in ("proart", "ultrasharp", "color", "цветокор", "дизайн", "фото", "pd27", "pd32", "sw27"))
        and isinstance(r.get("stores"), list)
        and len(r.get("stores")) > 0
    ]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("Профессиональные мониторы для цвета с прямыми ссылками РФ не найдены.")
        return
    lines = ["Топ мониторов для цветокоррекции и дизайна с прямыми карточками РФ:"]
    for i, m in enumerate(top, 1):
        st = m["stores"][0]
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}) — {st.get('name')}: {st.get('url')}")
    await update.message.reply_text("\\n".join(lines))
"""
        anchor = '    app.add_handler(CommandHandler("rf_curved", cmd_rf_curved))'
        assert anchor in txt, "cmd_rf_curved anchor not found in bot/telegram_bot.py"
        txt = txt.replace("def main()", extra_cmds + "\n\ndef main()", 1)
        txt = txt.replace(
            anchor,
            anchor + '\n    app.add_handler(CommandHandler("rf_portable", cmd_rf_portable))\n    app.add_handler(CommandHandler("rf_color", cmd_rf_color))',
            1,
        )

    p.write_text(txt, encoding="utf-8")
    print("OK: patched bot/telegram_bot.py (/rf_portable, /rf_color)")


def patch_sw():
    p = ROOT / "sw.js"
    txt = p.read_text(encoding="utf-8")
    txt = re.sub(
        r'const\s+CACHE_NAME\s*=\s*"monitor-db-cache-[^"]+";',
        'const CACHE_NAME = "monitor-db-cache-2026-11-30z235";',
        txt,
        count=1,
    )
    p.write_text(txt, encoding="utf-8")
    print("OK: bumped sw.js to z235")


def patch_pre_deploy():
    p = ROOT / "scripts" / "pre_deploy_check.py"
    txt = p.read_text(encoding="utf-8")

    txt = txt.replace("assert len(_seo_files) == 78,", "assert len(_seo_files) == 81,")
    txt = txt.replace("Expected 78 SEO pages", "Expected 81 SEO pages")
    txt = txt.replace("assert len(_sm_locs) == 79,", "assert len(_sm_locs) == 82,")
    txt = txt.replace("Expected 79 sitemap.xml URLs", "Expected 82 sitemap.xml URLs")
    txt = txt.replace("monitor-db-cache-2026-11-30z230", "monitor-db-cache-2026-11-30z235")
    txt = txt.replace("sw.js not bumped to z230", "sw.js not bumped to z235")

    w235_gate = """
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
"""
    if "Wave 231-235 checks" not in txt:
        anchor = '    print("\\nALL PRE-DEPLOY CHECKS PASSED!'
        assert anchor in txt, "pre_deploy_check.py final print anchor not found"
        txt = txt.replace(anchor, w235_gate + "\n" + anchor, 1)

    p.write_text(txt, encoding="utf-8")
    print("OK: patched scripts/pre_deploy_check.py")


if __name__ == "__main__":
    patch_html()
    patch_build_database()
    patch_bot()
    patch_sw()
    patch_pre_deploy()
