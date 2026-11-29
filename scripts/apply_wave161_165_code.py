#!/usr/bin/env python3
"""Apply Wave 161-165 code updates across HTML, build_database.py, telegram_bot.py, sw.js, and pre_deploy_check.py."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def patch_html():
    p = ROOT / "monitor_full_database.html"
    txt = p.read_text(encoding="utf-8")

    # 1. Add btnFilterBrandW165 right after btnSetMyMonitorW160 in #mdlQuickNav
    if 'id="btnFilterBrandW165"' not in txt:
        anchor_nav = '<button type="button" id="btnCopyForumSpecW140"'
        assert anchor_nav in txt, "btnCopyForumSpecW140 anchor not found"
        br_btn = '<button type="button" id="btnFilterBrandW165" class="px-2 py-0.5 rounded bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 hover:border-blue-500 transition" title="Показать в каталоге все модели этого бренда">Все модели бренда</button>` +\n `'
        txt = txt.replace(anchor_nav, br_btn + anchor_nav, 1)

    # 2. Add btnClearMyMonitorW165 inside buildVsMyMonitorHtmlW160
    if 'id="btnClearMyMonitorW165"' not in txt:
        old_vs_hdr = '<div class="font-bold text-slate-900 dark:text-slate-100 mb-1">Апгрейд vs ваш монитор (${mine.model})</div>'
        new_vs_hdr = '<div class="flex items-center justify-between gap-2 mb-1"><span class="font-bold text-slate-900 dark:text-slate-100">Апгрейд vs ваш монитор (${mine.model})</span><button type="button" id="btnClearMyMonitorW165" class="px-1.5 py-0.5 rounded border border-slate-300 dark:border-slate-600 text-[10px] font-semibold text-slate-600 dark:text-slate-300 hover:border-rose-500 transition">Сбросить мой монитор</button></div>'
        assert old_vs_hdr in txt, "divVsMyMonitorCardW160 header not found"
        txt = txt.replace(old_vs_hdr, new_vs_hdr, 1)

    # 3. Add btnShareCompareUrlW165 right before btnClearCompareW160
    if 'id="btnShareCompareUrlW165"' not in txt:
        anchor_clr = '<button type="button" id="btnClearCompareW160"'
        assert anchor_clr in txt, "btnClearCompareW160 anchor not found"
        sh_btn = '<button type="button" id="btnShareCompareUrlW165" class="px-2.5 py-1 rounded-md text-xs font-semibold border border-slate-300 dark:border-slate-600 bg-white dark:bg-slate-800 text-slate-800 dark:text-slate-100 hover:border-blue-500 transition" title="Скопировать прямую ссылку на это сравнение">Ссылка</button>'
        txt = txt.replace(anchor_clr, sh_btn + anchor_clr, 1)

    # 4. Add Wave 165 JS module: hide obsolete zero-price controls when all prices are 0 + delegated handlers for Clear My Monitor, Brand Filter & Share Compare URL
    if "WINUI3_W165_HIDE_ZERO_PRICE_CONTROLS" not in txt:
        w165_js = """
/* WINUI3_W165_HIDE_ZERO_PRICE_CONTROLS */
(function() {
  function hideObsoleteZeroPriceControlsW165() {
    try {
      if (typeof DB === "undefined" || !Array.isArray(DB.catalog)) return;
      const anyPriced = DB.catalog.some(m => Number(m.hand || 0) > 0 || Number(m.rub || 0) > 0);
      if (anyPriced) return;
      if (!document.getElementById("cssHideZeroPriceW165")) {
        const st = document.createElement("style");
        st.id = "cssHideZeroPriceW165";
        st.textContent = "label:has(#chkCatPricedOnly), label:has(#chkCatOnlyPriced), label:has(#chkFinderPricedOnly) { display: none !important; }";
        document.head.appendChild(st);
      }
      ["chkCatPricedOnly", "chkCatOnlyPriced", "chkFinderPricedOnly"].forEach(id => {
        const el = document.getElementById(id);
        const lbl = el && el.closest ? el.closest("label") : null;
        if (lbl) lbl.style.display = "none";
      });
      const bSel = document.getElementById("fltBudget");
      if (bSel && bSel.parentElement) bSel.parentElement.style.display = "none";
    } catch (e) {}
  }

  document.addEventListener("click", ev => {
    const t = ev.target && ev.target.closest ? ev.target : null;
    if (!t) return;
    if (t.closest("#btnClearMyMonitorW165")) {
      try { localStorage.removeItem("monitor_db_my_current_v1"); } catch (e) {}
      if (typeof currentModalModelId !== "undefined" && currentModalModelId && typeof openModelModal === "function") {
        openModelModal(currentModalModelId);
      }
      return;
    }
    if (t.closest("#btnFilterBrandW165") && typeof currentModalModelId !== "undefined" && currentModalModelId && typeof DB !== "undefined") {
      const m = DB.catalog.find(x => x.id === currentModalModelId);
      if (!m) return;
      const closeBtn = document.getElementById("btnCloseModal");
      if (closeBtn) closeBtn.click();
      const rst = document.getElementById("btnResetFilters");
      if (rst) rst.click();
      const s = document.getElementById("fltSearch");
      if (s) s.value = String(m.brand || "").split("(")[0].trim();
      if (typeof switchTab === "function") switchTab("catalog");
      if (typeof renderCatalog === "function") renderCatalog();
      return;
    }
    const shBtn = t.closest("#btnShareCompareUrlW165");
    if (shBtn && typeof compareIds !== "undefined" && compareIds.size > 0) {
      const ids = Array.from(compareIds).slice(0, 4).join(",");
      const url = `https://tapocket.github.io/monitor_full_database/#compare=${ids}`;
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(url).then(() => {
          const prev = shBtn.textContent;
          shBtn.textContent = "Скопировано";
          setTimeout(() => { shBtn.textContent = prev; }, 1600);
        }).catch(() => {});
      }
    }
  });

  setTimeout(hideObsoleteZeroPriceControlsW165, 90);
})();
"""
        idx_end = txt.rfind("</script>")
        assert idx_end != -1, "closing </script> not found"
        txt = txt[:idx_end] + w165_js + "\n" + txt[idx_end:]

    p.write_text(txt, encoding="utf-8")
    print("OK: patched monitor_full_database.html (hide zero-price controls, Clear My Monitor, Brand filter, Share Compare URL)")


def patch_build_database():
    p = ROOT / "build_database.py"
    txt = p.read_text(encoding="utf-8")

    # 1. Add api/v1/kvm.json
    if '"kvm": "api/v1/kvm.json"' not in txt:
        txt = txt.replace(
            '"portable": "api/v1/portable.json",',
            '"portable": "api/v1/portable.json",\n            "kvm": "api/v1/kvm.json",',
            1,
        )
        txt = txt.replace(
            'dump_j("portable.json", portable_rows)',
            'dump_j("portable.json", portable_rows)\n    kvm_rows = [m for m in (master.get("catalog") or []) if bool(m.get("has_kvm"))]\n    dump_j("kvm.json", kvm_rows)',
            1,
        )

    # 2. Expand SEO cluster 36 -> 39 pages (27-qhd-oled, 4k-144hz-ips, eye-care-flicker-free)
    if '"27-qhd-oled"' not in txt:
        extra_seo = """        (
            "27-qhd-oled",
            "Лучшие 27″ QHD OLED мониторы 2026 (240–540 Гц QD-OLED и Tandem WOLED)",
            "Топ-25 игровых 26.5″–27″ QHD (2560×1440) OLED мониторов 240–540 Гц с мгновенным откликом 0.03 мс и прямыми карточками магазинов.",
            f"{base_url}/#oled=1&diag=27&res=QHD",
            sorted([r for r in cat if "oled" in str(r.get("ptype") or "").lower() and 26.0 <= float(r.get("diag") or 0) <= 27.5 and "2560" in str(r.get("res") or "")], key=sort_key)[:25],
        ),
        (
            "4k-144hz-ips",
            "Лучшие 4K 144–160 Гц Fast IPS мониторы 2026 для работы и игр",
            "Топ-25 универсальных 27″–32″ 4K Fast IPS мониторов 144–160 Гц с RGB-Stripe для чёткого текста, без риска выгорания OLED.",
            f"{base_url}/#res=4K&active24=1",
            sorted([r for r in cat if "3840" in str(r.get("res") or "") and "ips" in str(r.get("ptype") or "").lower() and 144 <= int(r.get("max_hz") or 0) <= 240], key=sort_key)[:25],
        ),
        (
            "eye-care-flicker-free",
            "Лучшие мониторы для глаз и работы с текстом 2026 (1500:1+ IPS, RGB-Stripe)",
            "Подборка комфортных для зрения мониторов 2024–2026 на IPS Black / IPS 1500:1+ с классической структурой RGB-Stripe и без ШИМ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if int(r.get("year") or 0) >= 2024 and "ips" in str(r.get("ptype") or "").lower() and (int(r.get("cr") or 0) >= 1500 if isinstance(r.get("cr"), (int, float)) else "1500" in str(r.get("cr") or "") or "2000" in str(r.get("cr") or ""))], key=sort_key)[:25],
        ),
"""
        anchor = '        (\n            "tests",'
        assert anchor in txt, "tests SEO anchor not found in build_database.py"
        txt = txt.replace(anchor, extra_seo + anchor, 1)

    p.write_text(txt, encoding="utf-8")
    print("OK: patched build_database.py (39 SEO pages + api/v1/kvm.json)")


def patch_bot():
    p = ROOT / "bot" / "telegram_bot.py"
    txt = p.read_text(encoding="utf-8")

    if "async def cmd_oled32_4k(" not in txt:
        extra_cmds = """

async def cmd_oled32_4k(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    \"\"\"Show top 32-inch 4K OLED monitors.\"\"\"
    pool = [
        r for r in CATALOG
        if "oled" in str(r.get("ptype") or "").lower()
        and 31.0 <= float(r.get("diag") or 0) <= 32.5
        and "3840" in str(r.get("res") or "")
    ]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("32″ 4K OLED мониторы не найдены.")
        return
    lines = ["Топ 32″ 4K OLED мониторов (QD-OLED и Tandem WOLED):"]
    for i, m in enumerate(top, 1):
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″, {m.get('hz')}, {m.get('ptype')}, Тир {m.get('tier')})")
    await update.message.reply_text("\\n".join(lines))


async def cmd_qhd_oled(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    \"\"\"Show top 27-inch QHD OLED monitors.\"\"\"
    pool = [
        r for r in CATALOG
        if "oled" in str(r.get("ptype") or "").lower()
        and 26.0 <= float(r.get("diag") or 0) <= 27.5
        and "2560" in str(r.get("res") or "")
    ]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("27″ QHD OLED мониторы не найдены.")
        return
    lines = ["Топ 27″ QHD OLED мониторов (240–540 Гц):"]
    for i, m in enumerate(top, 1):
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″, {m.get('hz')}, {m.get('ptype')}, Тир {m.get('tier')})")
    await update.message.reply_text("\\n".join(lines))
"""
        anchor = '    app.add_handler(CommandHandler("oled27_4k", cmd_oled27_4k))'
        assert anchor in txt, "cmd_oled27_4k anchor not found in bot/telegram_bot.py"
        txt = txt.replace("def main()", extra_cmds + "\n\ndef main()", 1)
        txt = txt.replace(
            anchor,
            anchor + '\n    app.add_handler(CommandHandler("oled32_4k", cmd_oled32_4k))\n    app.add_handler(CommandHandler("qhd_oled", cmd_qhd_oled))',
            1,
        )

    p.write_text(txt, encoding="utf-8")
    print("OK: patched bot/telegram_bot.py (/oled32_4k, /qhd_oled)")


def patch_sw():
    p = ROOT / "sw.js"
    txt = p.read_text(encoding="utf-8")
    txt = re.sub(
        r'const\s+CACHE_NAME\s*=\s*"monitor-db-cache-[^"]+";',
        'const CACHE_NAME = "monitor-db-cache-2026-11-30z165";',
        txt,
        count=1,
    )
    p.write_text(txt, encoding="utf-8")
    print("OK: bumped sw.js to z165")


def patch_pre_deploy():
    p = ROOT / "scripts" / "pre_deploy_check.py"
    txt = p.read_text(encoding="utf-8")

    txt = txt.replace("assert len(_seo_files) == 36,", "assert len(_seo_files) == 39,")
    txt = txt.replace("Expected 36 SEO pages", "Expected 39 SEO pages")
    txt = txt.replace("assert len(_sm_locs) == 37,", "assert len(_sm_locs) == 40,")
    txt = txt.replace("Expected 37 sitemap.xml URLs", "Expected 40 sitemap.xml URLs")
    txt = txt.replace("monitor-db-cache-2026-11-30z160", "monitor-db-cache-2026-11-30z165")
    txt = txt.replace("sw.js not bumped to z160", "sw.js not bumped to z165")

    w165_gate = """
    # Mega-Release Wave 161-165 checks: api/v1/kvm.json, 39 SEO pages, 40 sitemap URLs, hide zero-price controls, Clear My Monitor, Brand filter, Share Compare URL, /oled32_4k & /qhd_oled, sw.js z165
    with open("api/v1/kvm.json", "r", encoding="utf-8") as _f_kvm:
        _dkvm = json.load(_f_kvm)
    assert isinstance(_dkvm, list) and len(_dkvm) >= 400, f"api/v1/kvm.json too small: {len(_dkvm)}"
    for _tok165 in ("WINUI3_W165_HIDE_ZERO_PRICE_CONTROLS", "btnClearMyMonitorW165", "btnFilterBrandW165", "btnShareCompareUrlW165"):
        assert _tok165 in (_aj + _ae), f"split JS missing Wave 165 token {_tok165}"
    _bot_txt165 = open("bot/telegram_bot.py", encoding="utf-8").read()
    assert "cmd_oled32_4k" in _bot_txt165 and "cmd_qhd_oled" in _bot_txt165, "bot/telegram_bot.py missing /oled32_4k or /qhd_oled"
    print(f"OK: Verified Mega-Release Wave 161-165 (kvm={len(_dkvm)}, 39 SEO pages, 40 sitemap URLs, hide zero-price controls, Clear My Monitor, Brand filter, Share Compare URL, /oled32_4k & /qhd_oled, sw.js z165)")
"""
    if "Wave 161-165 checks" not in txt:
        anchor = '    print("\\nALL PRE-DEPLOY CHECKS PASSED!'
        assert anchor in txt, "pre_deploy_check.py final print anchor not found"
        txt = txt.replace(anchor, w165_gate + "\n" + anchor, 1)

    p.write_text(txt, encoding="utf-8")
    print("OK: patched scripts/pre_deploy_check.py")


if __name__ == "__main__":
    patch_html()
    patch_build_database()
    patch_bot()
    patch_sw()
    patch_pre_deploy()
