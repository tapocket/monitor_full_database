#!/usr/bin/env python3
"""Apply Wave 151-155 code updates across DB fix, HTML, build_database.py, telegram_bot.py, sw.js, and pre_deploy_check.py."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def fix_341cqr_link():
    dbp = ROOT / "database_master.json"
    db = json.load(open(dbp, "r", encoding="utf-8"))
    fixed = 0
    for m in db["catalog"]:
        mn = (m.get("model") or "").lower()
        if "optix mpg341cqr" in mn and "oled" not in mn:
            before = len(m.get("stores") or [])
            m["stores"] = [s for s in (m.get("stores") or []) if "341cqr-qd-oled-x36" not in str(s.get("url") or "").lower()]
            if len(m["stores"]) != before:
                fixed += 1
    if fixed:
        with open(dbp, "w", encoding="utf-8") as f:
            json.dump(db, f, ensure_ascii=False, indent=2)
    print(f"OK: cleaned mismatched 341CQR link on old Optix model (fixed={fixed})")


def patch_html():
    p = ROOT / "monitor_full_database.html"
    txt = p.read_text(encoding="utf-8")

    # 1. Replace stale zero-price "Цена: ... (0 ₽)" in divCompareQuickWinners with scenario verdict
    old_price_span = '<span>Цена: <strong>${bestPrice.model}</strong> (${(Number(bestPrice.hand)||0).toLocaleString("ru-RU")} ₽)</span>'
    new_verdict_span = '${typeof buildCompareScenarioVerdictW155 === "function" ? buildCompareScenarioVerdictW155(items) : ""}'
    assert old_price_span in txt, "divCompareQuickWinners price span not found"
    txt = txt.replace(old_price_span, new_verdict_span, 1)

    # 2. Inject buildVesaAndDeskHtmlW155(r) right after buildPanelRiskAndFaldHtml(r) in #mdlDetail
    if "buildVesaAndDeskHtmlW155(r)" not in txt:
        anchor = "(typeof buildPanelRiskAndFaldHtml === 'function' ? buildPanelRiskAndFaldHtml(r) : '') +"
        assert anchor in txt, "buildPanelRiskAndFaldHtml anchor not found"
        txt = txt.replace(
            anchor,
            anchor + " (typeof buildVesaAndDeskHtmlW155 === 'function' ? buildVesaAndDeskHtmlW155(r) : '') +",
        )

    # 3. Add Wave 155 JS module: buildCompareScenarioVerdictW155, buildVesaAndDeskHtmlW155, active filter counter & Share Selection URL button
    if "WINUI3_W155_COMPARE_VESA_SHARE" not in txt:
        w155_js = """
/* WINUI3_W155_COMPARE_VESA_SHARE */
function buildCompareScenarioVerdictW155(items) {
  try {
    if (!Array.isArray(items) || items.length < 2) return "";
    const gameScore = m => (Number(m.max_hz) || parseInt(String(m.hz || "60"), 10) || 60) + (/oled/i.test(String(m.ptype || "")) ? 220 : 0) - (parseFloat(String(m.gtg80 || "4")) || 4) * 15;
    const workScore = m => (/5120|6016|3840|4k|5k|6k/i.test(String(m.res || "")) ? 200 : 100) + (/rgb stripe/i.test(String(m.subp || "")) ? 80 : 0) + (/usb-c|thunderbolt/i.test(String(m.ports || "")) ? 60 : 0) + (m.has_kvm ? 40 : 0);
    const hdrScore = m => (/oled/i.test(String(m.ptype || "")) ? 1200 : (Number(m.zones) >= 300 ? Math.min(1100, Number(m.zones) / 2) : 100)) + (Number(m.hdr) || 0) * 0.4;
    const bestGame = items.reduce((a, b) => gameScore(b) > gameScore(a) ? b : a, items[0]);
    const bestWork = items.reduce((a, b) => workScore(b) > workScore(a) ? b : a, items[0]);
    const bestHdr = items.reduce((a, b) => hdrScore(b) > hdrScore(a) ? b : a, items[0]);
    return `<span>Игры: <strong>${bestGame.model}</strong></span> <span>• Работа: <strong>${bestWork.model}</strong></span> <span>• HDR: <strong>${bestHdr.model}</strong></span>`;
  } catch (e) { return ""; }
}
window.buildCompareScenarioVerdictW155 = buildCompareScenarioVerdictW155;

function buildVesaAndDeskHtmlW155(r) {
  try {
    if (!r) return "";
    const diag = Number(r.diag) || 27;
    const asp = String(r.aspect || "") + " " + String(r.res || "");
    const isSuperWide = /32:9|5120x1440|dqhd/i.test(asp) || diag >= 45;
    const isUltraWide = /21:9|3440|5120x2160|uwqhd/i.test(asp);
    const minDesk = diag <= 18.5 ? 45 : (diag <= 25.5 ? 60 : (diag <= 28.5 ? 65 : (isSuperWide ? 85 : (isUltraWide || diag >= 31.5 ? 75 : 70))));
    const ergo = String(r.ergo || "");
    const vesaMatch = ergo.match(/vesa\s*\d+\s*[xх×]\s*\d+/i);
    const vesaTxt = /без vesa|отсутствует/i.test(ergo) ? "Без крепления VESA (портативный / собственный стенд)" : (vesaMatch ? vesaMatch[0].toUpperCase() + " — подходит стандартный газлифт-кронштейн" : "VESA 100×100 (уточнить наличие адаптера в комплекте)");
    const armLoad = diag >= 34 ? "усиленный кронштейн от 9–12 кг" : (diag >= 27 ? "стандартный газлифт 4–9 кг" : "лёгкий кронштейн от 2–5 кг");
    return `<div id="divVesaDeskCardW155" class="mb-2.5 p-3 rounded-xl border border-slate-200 dark:border-slate-700 bg-slate-50/80 dark:bg-slate-800/60 text-xs">
      <div class="font-bold text-slate-900 dark:text-slate-100 mb-1">Кронштейн VESA и рекомендуемая глубина стола</div>
      <div class="grid grid-cols-1 sm:grid-cols-2 gap-2 text-[11px] text-slate-700 dark:text-slate-300">
        <div><span class="font-semibold text-slate-900 dark:text-slate-100">Глубина стола:</span> от <strong>${minDesk} см</strong> (комфортно ${minDesk + 10} см)</div>
        <div><span class="font-semibold text-slate-900 dark:text-slate-100">Крепление:</span> ${vesaTxt} (${armLoad})</div>
      </div>
    </div>`;
  } catch (e) { return ""; }
}
window.buildVesaAndDeskHtmlW155 = buildVesaAndDeskHtmlW155;

(function() {
  function mountW155ShareAndCount() {
    const bar = document.getElementById("barQuickPresetsW135");
    if (!bar || document.getElementById("btnShareFilterUrlW155")) return;
    const badge = document.createElement("span");
    badge.id = "spnActiveFilterCountW155";
    badge.className = "ml-auto px-2 py-0.5 rounded bg-slate-100 dark:bg-slate-800 border border-slate-300 dark:border-slate-600 text-[10px] font-semibold text-slate-700 dark:text-slate-200";
    badge.textContent = "Фильтры: 0";

    const btn = document.createElement("button");
    btn.type = "button";
    btn.id = "btnShareFilterUrlW155";
    btn.className = "px-2.5 py-1 rounded-md border border-slate-300 dark:border-slate-600 bg-white dark:bg-slate-800 hover:border-blue-500 text-slate-800 dark:text-slate-200 font-semibold transition";
    btn.textContent = "Поделиться подборкой";
    btn.addEventListener("click", () => {
      const url = window.location.href;
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(url).then(() => {
          btn.textContent = "Ссылка скопирована";
          setTimeout(() => { btn.textContent = "Поделиться подборкой"; }, 1600);
        }).catch(() => {});
      }
    });

    bar.appendChild(badge);
    bar.appendChild(btn);

    function refreshCount() {
      let c = 0;
      const s = document.getElementById("fltSearch");
      if (s && s.value.trim()) c++;
      ["chkCatOnly2026","chkCatTrueHdr","chkCatNoDsc","chkCatActive2024Plus","chkCatWorkMac","chkCatDirectFirst","chkCatRgbStripe","chkCat5kPlus","chkCatDualMode","chkCatDp21"].forEach(id => {
        const el = document.getElementById(id);
        if (el && el.checked) c++;
      });
      ["selCatCoatingW140","selCatOledGenW140","selCatAspectW150"].forEach(id => {
        const el = document.getElementById(id);
        if (el && el.value && el.value !== "all") c++;
      });
      badge.textContent = `Фильтры: ${c}`;
    }
    document.addEventListener("change", refreshCount);
    document.addEventListener("input", ev => { if (ev.target && ev.target.id === "fltSearch") refreshCount(); });
    const rst = document.getElementById("btnResetFilters");
    if (rst) rst.addEventListener("click", () => setTimeout(refreshCount, 30));
    refreshCount();
  }
  setTimeout(mountW155ShareAndCount, 120);
})();
"""
        idx_end = txt.rfind("</script>")
        assert idx_end != -1, "closing </script> not found"
        txt = txt[:idx_end] + w155_js + "\n" + txt[idx_end:]

    p.write_text(txt, encoding="utf-8")
    print("OK: patched monitor_full_database.html (Compare scenario verdict, VESA/Desk card, Active filter count & Share URL)")


def patch_build_database():
    p = ROOT / "build_database.py"
    txt = p.read_text(encoding="utf-8")

    # 1. Add api/v1/ps5_pro.json
    if '"ps5_pro": "api/v1/ps5_pro.json"' not in txt:
        txt = txt.replace(
            '"white_monitors": "api/v1/white_monitors.json",',
            '"white_monitors": "api/v1/white_monitors.json",\n            "ps5_pro": "api/v1/ps5_pro.json",',
            1,
        )
        txt = txt.replace(
            'dump_j("white_monitors.json", white_rows)',
            'dump_j("white_monitors.json", white_rows)\n    ps5_rows = [m for m in (master.get("catalog") or []) if "3840" in str(m.get("res") or "") and "hdmi 2.1" in str(m.get("ports") or "").lower() and int(m.get("max_hz") or 0) >= 120]\n    dump_j("ps5_pro.json", ps5_rows)',
            1,
        )

    # 2. Expand SEO cluster 30 -> 33 pages (5th-gen-qdoled, ps5-pro-oled, portable-monitors)
    if '"5th-gen-qdoled"' not in txt:
        extra_seo = """        (
            "5th-gen-qdoled",
            "Лучшие мониторы 5th-Gen QD-OLED с RGB-Stripe 2026 (чёткий текст)",
            "Новейшие QD-OLED мониторы 5-го поколения 2026 года с классической субпиксельной структурой RGB-Stripe без цветовой бахромы шрифтов.",
            f"{base_url}/#oledgen=qdoled_gen34",
            sorted([r for r in cat if re.search(r"(5th-gen|gen\\s*5|rgb[- ]stripe.*qd-oled|qd-oled.*rgb[- ]stripe|pg34wcdn|omen oled 34|341cqr|aw3426dw)", (str(r.get("model") or "") + " " + str(r.get("panel_gen") or "") + " " + str(r.get("subp") or "")), re.I)], key=sort_key)[:25],
        ),
        (
            "ps5-pro-oled",
            "Лучшие OLED мониторы для PS5 Pro и Xbox Series X (4K 120 Гц, HDMI 2.1, VRR)",
            "Топ-25 4K OLED и QD-OLED мониторов с полноценным HDMI 2.1 (48 Гбит/с), мгновенным откликом 0.03 мс и поддержкой VRR для консолей.",
            f"{base_url}/#oled=1&res=4K",
            sorted([r for r in cat if "oled" in str(r.get("ptype") or "").lower() and "3840" in str(r.get("res") or "") and "hdmi 2.1" in str(r.get("ports") or "").lower()], key=sort_key)[:25],
        ),
        (
            "portable-monitors",
            "Лучшие портативные мониторы 13″–18″ (OLED и IPS, USB-C) 2026",
            "Подборка компактных портативных мониторов для ноутбуков, командировок и консолей с подключением одним кабелем USB-C.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if 10.0 <= float(r.get("diag") or 0) <= 18.5], key=sort_key)[:25],
        ),
"""
        anchor = '        (\n            "tests",'
        assert anchor in txt, "tests SEO anchor not found in build_database.py"
        txt = txt.replace(anchor, extra_seo + anchor, 1)

    p.write_text(txt, encoding="utf-8")
    print("OK: patched build_database.py (33 SEO pages + api/v1/ps5_pro.json)")


def patch_bot():
    p = ROOT / "bot" / "telegram_bot.py"
    txt = p.read_text(encoding="utf-8")

    if "async def cmd_ps5(" not in txt:
        extra_cmds = """

async def cmd_ps5(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    \"\"\"Show top 4K 120Hz+ HDMI 2.1 VRR monitors for PS5 Pro / Xbox Series X.\"\"\"
    pool = [
        r for r in CATALOG
        if "3840" in str(r.get("res") or "")
        and "hdmi 2.1" in str(r.get("ports") or "").lower()
        and int(r.get("max_hz") or 0) >= 120
    ]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("Мониторы для PS5 Pro не найдены.")
        return
    lines = ["Топ 4K HDMI 2.1 мониторов для PS5 Pro / Xbox Series X:"]
    for i, m in enumerate(top, 1):
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″, {m.get('hz')}, {m.get('ptype')}, Тир {m.get('tier')})")
    await update.message.reply_text("\\n".join(lines))


async def cmd_similar(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    \"\"\"Find similar 2025-2026 monitors by model name query.\"\"\"
    q = " ".join(context.args).strip().lower() if getattr(context, "args", None) else ""
    if not q:
        await update.message.reply_text("Использование: /similar <название модели>, например: /similar PG32UCDM")
        return
    base = next((r for r in CATALOG if q in str(r.get("model") or "").lower()), None)
    if not base:
        await update.message.reply_text(f"Модель по запросу '{q}' не найдена.")
        return
    b_diag = float(base.get("diag") or 27)
    b_oled = "oled" in str(base.get("ptype") or "").lower()
    pool = [
        r for r in CATALOG
        if r.get("id") != base.get("id")
        and int(r.get("year") or 0) >= 2025
        and abs(float(r.get("diag") or 0) - b_diag) <= 1.5
        and (("oled" in str(r.get("ptype") or "").lower()) == b_oled)
    ]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:6]
    if not top:
        await update.message.reply_text(f"Похожие модели 2025–2026 для {base.get('model')} не найдены.")
        return
    lines = [f"Похожие модели 2025–2026 для {base.get('model')}:"]
    for i, m in enumerate(top, 1):
        lines.append(f"{i}. {m.get('model')} ({m.get('year')}, {m.get('diag')}″ {m.get('res')}, {m.get('hz')}, {m.get('ptype')})")
    await update.message.reply_text("\\n".join(lines))
"""
        anchor = '    app.add_handler(CommandHandler("miniled_4k", cmd_miniled_4k))'
        assert anchor in txt, "cmd_miniled_4k anchor not found in bot/telegram_bot.py"
        txt = txt.replace("def main()", extra_cmds + "\n\ndef main()", 1)
        txt = txt.replace(
            anchor,
            anchor + '\n    app.add_handler(CommandHandler("ps5", cmd_ps5))\n    app.add_handler(CommandHandler("similar", cmd_similar))',
            1,
        )

    p.write_text(txt, encoding="utf-8")
    print("OK: patched bot/telegram_bot.py (/ps5, /similar)")


def patch_sw():
    p = ROOT / "sw.js"
    txt = p.read_text(encoding="utf-8")
    txt = re.sub(
        r'const\s+CACHE_NAME\s*=\s*"monitor-db-cache-[^"]+";',
        'const CACHE_NAME = "monitor-db-cache-2026-11-30z155";',
        txt,
        count=1,
    )
    p.write_text(txt, encoding="utf-8")
    print("OK: bumped sw.js to z155")


def patch_pre_deploy():
    p = ROOT / "scripts" / "pre_deploy_check.py"
    txt = p.read_text(encoding="utf-8")

    txt = txt.replace("assert len(_seo_files) == 30,", "assert len(_seo_files) == 33,")
    txt = txt.replace("Expected 30 SEO pages", "Expected 33 SEO pages")
    txt = txt.replace("assert len(_sm_locs) == 31,", "assert len(_sm_locs) == 34,")
    txt = txt.replace("Expected 31 sitemap.xml URLs", "Expected 34 sitemap.xml URLs")
    txt = txt.replace("monitor-db-cache-2026-11-30z150", "monitor-db-cache-2026-11-30z155")
    txt = txt.replace("sw.js not bumped to z150", "sw.js not bumped to z155")

    w155_gate = """
    # Mega-Release Wave 151-155 checks: api/v1/ps5_pro.json, 33 SEO pages, 34 sitemap URLs, Compare scenario verdict, VESA/Desk card, Share filter URL, /ps5 & /similar, sw.js z155
    with open("api/v1/ps5_pro.json", "r", encoding="utf-8") as _f_ps5:
        _dps5 = json.load(_f_ps5)
    assert isinstance(_dps5, list) and len(_dps5) >= 100, f"api/v1/ps5_pro.json too small: {len(_dps5)}"
    for _tok155 in ("buildCompareScenarioVerdictW155", "buildVesaAndDeskHtmlW155", "btnShareFilterUrlW155", "WINUI3_W155_COMPARE_VESA_SHARE"):
        assert _tok155 in (_aj + _ae), f"split JS missing Wave 155 token {_tok155}"
    _bot_txt155 = open("bot/telegram_bot.py", encoding="utf-8").read()
    assert "cmd_ps5" in _bot_txt155 and "cmd_similar" in _bot_txt155, "bot/telegram_bot.py missing /ps5 or /similar"
    print(f"OK: Verified Mega-Release Wave 151-155 (ps5_pro={len(_dps5)}, 33 SEO pages, 34 sitemap URLs, Compare scenario verdict, VESA/Desk card, Share URL, /ps5 & /similar, sw.js z155)")
"""
    if "Wave 151-155 checks" not in txt:
        anchor = '    print("\\nALL PRE-DEPLOY CHECKS PASSED!'
        assert anchor in txt, "pre_deploy_check.py final print anchor not found"
        txt = txt.replace(anchor, w155_gate + "\n" + anchor, 1)

    p.write_text(txt, encoding="utf-8")
    print("OK: patched scripts/pre_deploy_check.py")


if __name__ == "__main__":
    fix_341cqr_link()
    patch_html()
    patch_build_database()
    patch_bot()
    patch_sw()
    patch_pre_deploy()
