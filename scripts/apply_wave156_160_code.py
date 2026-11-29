#!/usr/bin/env python3
"""Apply Wave 156-160 code updates across HTML, build_database.py, telegram_bot.py, sw.js, and pre_deploy_check.py."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def patch_html():
    p = ROOT / "monitor_full_database.html"
    txt = p.read_text(encoding="utf-8")

    # 1. Add btnSetMyMonitorW160 right before btnCopyForumSpecW140 in #mdlQuickNav
    if 'id="btnSetMyMonitorW160"' not in txt:
        anchor_nav = '<button type="button" id="btnCopyForumSpecW140"'
        assert anchor_nav in txt, "btnCopyForumSpecW140 anchor not found"
        my_btn = '<button type="button" id="btnSetMyMonitorW160" class="px-2 py-0.5 rounded bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 hover:border-blue-500 transition" title="Сохранить как мой текущий монитор для сравнения апгрейда">Мой монитор</button>` +\n `'
        txt = txt.replace(anchor_nav, my_btn + anchor_nav, 1)

    # 2. Inject buildVsMyMonitorHtmlW160(r) right after buildLiteBuyerSummaryCardHtml(r) in #mdlDetail
    if "buildVsMyMonitorHtmlW160(r)" not in txt:
        anchor_vs = "buildLiteBuyerSummaryCardHtml(r) +"
        assert anchor_vs in txt, "buildLiteBuyerSummaryCardHtml anchor not found"
        txt = txt.replace(
            anchor_vs,
            anchor_vs + " (typeof buildVsMyMonitorHtmlW160 === 'function' ? buildVsMyMonitorHtmlW160(r) : '') +",
        )

    # 3. Add btnClearCompareW160 right after btnExportCompareCsvW145
    if 'id="btnClearCompareW160"' not in txt:
        pat_csv = re.compile(r'(<button[^>]*id="btnExportCompareCsvW145"[^>]*>[^<]*</button>)')
        m_c = pat_csv.search(txt)
        assert m_c, "btnExportCompareCsvW145 not found"
        clr_btn = '<button type="button" id="btnClearCompareW160" class="px-2.5 py-1 rounded-md text-xs font-semibold border border-slate-300 dark:border-slate-600 bg-white dark:bg-slate-800 text-slate-700 dark:text-slate-300 hover:border-rose-500 transition" title="Очистить список сравнения">Очистить</button>'
        txt = txt[: m_c.end()] + clr_btn + txt[m_c.end() :]

    # 4. Add btnResetFinderW160 right after chkFinderDirectRfOnly label
    if 'id="btnResetFinderW160"' not in txt:
        pat_rf = re.compile(r'(<label[^>]*>\s*<input[^>]*id="chkFinderDirectRfOnly"[^>]*>[^<]*</label>)')
        m_rf = pat_rf.search(txt)
        assert m_rf, "chkFinderDirectRfOnly label not found"
        rst_btn = '\n      <button type="button" id="btnResetFinderW160" class="ml-3 px-2.5 py-1 rounded-md text-xs font-semibold border border-slate-300 dark:border-slate-600 bg-white dark:bg-slate-800 text-slate-700 dark:text-slate-200 hover:border-blue-500 transition">Сбросить подбор</button>'
        txt = txt[: m_rf.end()] + rst_btn + txt[m_rf.end() :]

    # 5. Add Wave 160 JS module: buildVsMyMonitorHtmlW160 + delegated handlers for My Monitor, Clear Compare & Reset Finder
    if "WINUI3_W160_MY_MONITOR_AND_RESETS" not in txt:
        w160_js = """
/* WINUI3_W160_MY_MONITOR_AND_RESETS */
const MY_MON_KEY_W160 = "monitor_db_my_current_v1";

function buildVsMyMonitorHtmlW160(r) {
  try {
    if (!r || typeof localStorage === "undefined" || typeof DB === "undefined" || !Array.isArray(DB.catalog)) return "";
    const myId = Number(localStorage.getItem(MY_MON_KEY_W160) || 0);
    if (!myId) return "";
    if (myId === r.id) {
      return `<div id="divVsMyMonitorCardW160" class="mb-2.5 p-2.5 rounded-xl border border-blue-300 dark:border-sky-700 bg-blue-50/70 dark:bg-sky-950/30 text-xs font-semibold text-blue-900 dark:text-sky-200">Отмечен как ваш текущий монитор — откройте любую другую модель, чтобы увидеть прирост при апгрейде.</div>`;
    }
    const mine = DB.catalog.find(x => x.id === myId);
    if (!mine) return "";
    const gNew = typeof computePhysicalSizeAndRetina === "function" ? computePhysicalSizeAndRetina(r) : null;
    const gOld = typeof computePhysicalSizeAndRetina === "function" ? computePhysicalSizeAndRetina(mine) : null;
    const dPpi = (gNew && gOld) ? (gNew.ppi - gOld.ppi) : 0;
    const hzNew = Number(r.max_hz) || parseInt(String(r.hz || "60"), 10) || 60;
    const hzOld = Number(mine.max_hz) || parseInt(String(mine.hz || "60"), 10) || 60;
    const dHz = hzNew - hzOld;
    const hdrNew = Number(r.hdr) || 0;
    const hdrOld = Number(mine.hdr) || 0;
    const dHdr = hdrNew - hdrOld;
    const fmt = (v, unit) => v > 0 ? `+${v} ${unit}` : (v < 0 ? `${v} ${unit}` : `без изменений (${unit})`);
    return `<div id="divVsMyMonitorCardW160" class="mb-2.5 p-3 rounded-xl border border-slate-200 dark:border-slate-700 bg-slate-50/80 dark:bg-slate-800/60 text-xs">
      <div class="font-bold text-slate-900 dark:text-slate-100 mb-1">Апгрейд vs ваш монитор (${mine.model})</div>
      <div class="flex flex-wrap gap-3 text-[11px] text-slate-700 dark:text-slate-300">
        <span>Чёткость: <strong>${fmt(dPpi, "PPI")}</strong></span>
        <span>Частота: <strong>${fmt(dHz, "Гц")}</strong></span>
        <span>Пик HDR: <strong>${fmt(dHdr, "нит")}</strong></span>
        <span>Матрица: <strong>${mine.ptype} → ${r.ptype}</strong></span>
      </div>
    </div>`;
  } catch (e) { return ""; }
}
window.buildVsMyMonitorHtmlW160 = buildVsMyMonitorHtmlW160;

(function() {
  document.addEventListener("click", ev => {
    const t = ev.target && ev.target.closest ? ev.target : null;
    if (!t) return;
    const setBtn = t.closest("#btnSetMyMonitorW160");
    if (setBtn && typeof currentModalModelId !== "undefined" && currentModalModelId) {
      try {
        localStorage.setItem(MY_MON_KEY_W160, String(currentModalModelId));
        setBtn.textContent = "Запомнен";
        if (typeof openModelModal === "function") openModelModal(currentModalModelId);
      } catch (e) {}
      return;
    }
    if (t.closest("#btnClearCompareW160") && typeof compareIds !== "undefined") {
      compareIds.clear();
      if (typeof updateCompareBadge === "function") updateCompareBadge();
      if (typeof renderCompare === "function") renderCompare();
      return;
    }
    if (t.closest("#btnResetFinderW160")) {
      const tab = document.getElementById("tab-finder");
      if (tab) {
        tab.querySelectorAll("select").forEach(s => { s.selectedIndex = 0; });
        tab.querySelectorAll("input[type='checkbox']").forEach(c => { c.checked = false; });
        tab.querySelectorAll("input[type='number'], input[type='text']").forEach(i => { i.value = ""; });
      }
      if (typeof renderFinder === "function") renderFinder();
    }
  });
})();
"""
        idx_end = txt.rfind("</script>")
        assert idx_end != -1, "closing </script> not found"
        txt = txt[:idx_end] + w160_js + "\n" + txt[idx_end:]

    p.write_text(txt, encoding="utf-8")
    print("OK: patched monitor_full_database.html (My Monitor comparison, Clear Compare, Reset Finder)")


def patch_build_database():
    p = ROOT / "build_database.py"
    txt = p.read_text(encoding="utf-8")

    # 1. Add api/v1/portable.json
    if '"portable": "api/v1/portable.json"' not in txt:
        txt = txt.replace(
            '"ps5_pro": "api/v1/ps5_pro.json",',
            '"ps5_pro": "api/v1/ps5_pro.json",\n            "portable": "api/v1/portable.json",',
            1,
        )
        txt = txt.replace(
            'dump_j("ps5_pro.json", ps5_rows)',
            'dump_j("ps5_pro.json", ps5_rows)\n    portable_rows = [m for m in (master.get("catalog") or []) if 10.0 <= float(m.get("diag") or 0) <= 18.5]\n    dump_j("portable.json", portable_rows)',
            1,
        )

    # 2. Expand SEO cluster 33 -> 36 pages (27-4k-oled, 32-4k-oled, kvm-work-monitors)
    if '"27-4k-oled"' not in txt:
        extra_seo = """        (
            "27-4k-oled",
            "Лучшие 27″ 4K OLED мониторы 2026 (166 PPI, сверхчёткий текст)",
            "Топ-25 компактных 26.5″–27″ 4K (3840×2160) QD-OLED и Tandem WOLED мониторов с плотностью 166 PPI для идеальной резкости и HDR.",
            f"{base_url}/#oled=1&diag=27&res=4K",
            sorted([r for r in cat if "oled" in str(r.get("ptype") or "").lower() and 26.0 <= float(r.get("diag") or 0) <= 27.5 and "3840" in str(r.get("res") or "")], key=sort_key)[:25],
        ),
        (
            "32-4k-oled",
            "Лучшие 32″ 4K 240 Гц OLED мониторы 2026 (QD-OLED и Tandem WOLED)",
            "Топ-25 флагманских 31.5″–32″ 4K OLED мониторов 240 Гц (PG32UCDM3, PG32UCWM, FO32U2P, 322URX, 32GX870B) с обзорами RTINGS и TFTCentral.",
            f"{base_url}/#oled=1&diag=32&res=4K",
            sorted([r for r in cat if "oled" in str(r.get("ptype") or "").lower() and 31.0 <= float(r.get("diag") or 0) <= 32.5 and "3840" in str(r.get("res") or "")], key=sort_key)[:25],
        ),
        (
            "kvm-work-monitors",
            "Лучшие мониторы со встроенным KVM-переключателем (2026)",
            "Подборка рабочих и игровых мониторов с аппаратным KVM для управления двумя компьютерами (ПК + MacBook) одной клавиатурой и мышью.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if bool(r.get("has_kvm"))], key=sort_key)[:25],
        ),
"""
        anchor = '        (\n            "tests",'
        assert anchor in txt, "tests SEO anchor not found in build_database.py"
        txt = txt.replace(anchor, extra_seo + anchor, 1)

    p.write_text(txt, encoding="utf-8")
    print("OK: patched build_database.py (36 SEO pages + api/v1/portable.json)")


def patch_bot():
    p = ROOT / "bot" / "telegram_bot.py"
    txt = p.read_text(encoding="utf-8")

    if "async def cmd_portable(" not in txt:
        extra_cmds = """

async def cmd_portable(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    \"\"\"Show top portable 13-18 inch OLED/IPS monitors.\"\"\"
    pool = [r for r in CATALOG if 10.0 <= float(r.get("diag") or 0) <= 18.5]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("Портативные мониторы не найдены.")
        return
    lines = ["Топ портативных мониторов 13″–18″ (USB-C):"]
    for i, m in enumerate(top, 1):
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}, {m.get('ptype')}, Тир {m.get('tier')})")
    await update.message.reply_text("\\n".join(lines))


async def cmd_oled27_4k(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    \"\"\"Show top 27-inch 4K OLED (166 PPI) monitors.\"\"\"
    pool = [
        r for r in CATALOG
        if "oled" in str(r.get("ptype") or "").lower()
        and 26.0 <= float(r.get("diag") or 0) <= 27.5
        and "3840" in str(r.get("res") or "")
    ]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("27″ 4K OLED мониторы не найдены.")
        return
    lines = ["Топ 27″ 4K OLED мониторов (166 PPI):"]
    for i, m in enumerate(top, 1):
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″, {m.get('hz')}, {m.get('ptype')}, Тир {m.get('tier')})")
    await update.message.reply_text("\\n".join(lines))
"""
        anchor = '    app.add_handler(CommandHandler("similar", cmd_similar))'
        assert anchor in txt, "cmd_similar anchor not found in bot/telegram_bot.py"
        txt = txt.replace("def main()", extra_cmds + "\n\ndef main()", 1)
        txt = txt.replace(
            anchor,
            anchor + '\n    app.add_handler(CommandHandler("portable", cmd_portable))\n    app.add_handler(CommandHandler("oled27_4k", cmd_oled27_4k))',
            1,
        )

    p.write_text(txt, encoding="utf-8")
    print("OK: patched bot/telegram_bot.py (/portable, /oled27_4k)")


def patch_sw():
    p = ROOT / "sw.js"
    txt = p.read_text(encoding="utf-8")
    txt = re.sub(
        r'const\s+CACHE_NAME\s*=\s*"monitor-db-cache-[^"]+";',
        'const CACHE_NAME = "monitor-db-cache-2026-11-30z160";',
        txt,
        count=1,
    )
    p.write_text(txt, encoding="utf-8")
    print("OK: bumped sw.js to z160")


def patch_pre_deploy():
    p = ROOT / "scripts" / "pre_deploy_check.py"
    txt = p.read_text(encoding="utf-8")

    txt = txt.replace("assert len(_seo_files) == 33,", "assert len(_seo_files) == 36,")
    txt = txt.replace("Expected 33 SEO pages", "Expected 36 SEO pages")
    txt = txt.replace("assert len(_sm_locs) == 34,", "assert len(_sm_locs) == 37,")
    txt = txt.replace("Expected 34 sitemap.xml URLs", "Expected 37 sitemap.xml URLs")
    txt = txt.replace("monitor-db-cache-2026-11-30z155", "monitor-db-cache-2026-11-30z160")
    txt = txt.replace("sw.js not bumped to z155", "sw.js not bumped to z160")

    w160_gate = """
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
"""
    if "Wave 156-160 checks" not in txt:
        anchor = '    print("\\nALL PRE-DEPLOY CHECKS PASSED!'
        assert anchor in txt, "pre_deploy_check.py final print anchor not found"
        txt = txt.replace(anchor, w160_gate + "\n" + anchor, 1)

    p.write_text(txt, encoding="utf-8")
    print("OK: patched scripts/pre_deploy_check.py")


if __name__ == "__main__":
    patch_html()
    patch_build_database()
    patch_bot()
    patch_sw()
    patch_pre_deploy()
