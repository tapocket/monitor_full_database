#!/usr/bin/env python3
"""Apply Wave 166-170 code updates across HTML, build_database.py, telegram_bot.py, sw.js, and pre_deploy_check.py."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def patch_html():
    p = ROOT / "monitor_full_database.html"
    txt = p.read_text(encoding="utf-8")

    # 1. Add spnRevBadgeW170 right before btnCopyForumSpecW140 in #mdlQuickNav
    if 'id="spnRevBadgeW170"' not in txt:
        anchor_nav = '<button type="button" id="btnCopyForumSpecW140"'
        assert anchor_nav in txt, "btnCopyForumSpecW140 anchor not found"
        rev_badge = '${r.rev_url ? `<a id="spnRevBadgeW170" href="${r.rev_url}" target="_blank" rel="noopener" class="px-2 py-0.5 rounded bg-emerald-50 dark:bg-emerald-950/40 border border-emerald-300 dark:border-emerald-700 text-emerald-800 dark:text-emerald-300 font-semibold hover:underline">Обзор: ${r.rev_auth || "Открыть"}</a>` : `<span id="spnRevBadgeW170" class="px-2 py-0.5 rounded bg-slate-100 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 text-slate-600 dark:text-slate-300">Паспорт specs</span>`}` +\n `'
        txt = txt.replace(anchor_nav, rev_badge + anchor_nav, 1)

    # 2. Add btnSwapCompareW170 right before btnShareCompareUrlW165
    if 'id="btnSwapCompareW170"' not in txt:
        anchor_sh = '<button type="button" id="btnShareCompareUrlW165"'
        assert anchor_sh in txt, "btnShareCompareUrlW165 anchor not found"
        sw_btn = '<button type="button" id="btnSwapCompareW170" class="px-2.5 py-1 rounded-md text-xs font-semibold border border-slate-300 dark:border-slate-600 bg-white dark:bg-slate-800 text-slate-800 dark:text-slate-100 hover:border-blue-500 transition" title="Сдвинуть порядок моделей, чтобы сменить базовый монитор">Сменить базу</button>'
        txt = txt.replace(anchor_sh, sw_btn + anchor_sh, 1)

    # 3. Add Wave 170 JS module: hide price sort options when prices are zeroed + btnSwapCompareW170 handler + footer DB stats strip
    if "WINUI3_W170_UX_AND_SORT_CLEANUP" not in txt:
        w170_js = """
/* WINUI3_W170_UX_AND_SORT_CLEANUP */
(function() {
  function initW170SortAndFooterStats() {
    try {
      if (typeof DB === "undefined" || !Array.isArray(DB.catalog)) return;
      const anyPriced = DB.catalog.some(m => Number(m.hand || 0) > 0 || Number(m.rub || 0) > 0);
      if (!anyPriced) {
        const sel = document.getElementById("selCatalogSort");
        if (sel && sel.options) {
          Array.from(sel.options).forEach(opt => {
            const t = String(opt.textContent || "").toLowerCase();
            const v = String(opt.value || "").toLowerCase();
            if (t.includes("дешев") || t.includes("дорож") || v.includes("price") || v.includes("hand")) {
              opt.hidden = true;
              opt.disabled = true;
            }
          });
        }
      }
      const ftr = document.getElementById("ftrCommunityFeedback");
      if (ftr && !document.getElementById("divFooterDbStatsW170")) {
        const total = DB.catalog.length;
        const oled = DB.catalog.filter(m => /oled/i.test(String(m.ptype || ""))).length;
        const mini = DB.catalog.filter(m => /mini-led|miniled/i.test(String(m.ptype || ""))).length;
        const direct = DB.catalog.filter(m => Array.isArray(m.stores) && m.stores.length > 0).length;
        const strip = document.createElement("div");
        strip.id = "divFooterDbStatsW170";
        strip.className = "mt-2 pt-2 border-t border-slate-200 dark:border-slate-700 text-[11px] text-slate-500 dark:text-slate-400 flex flex-wrap gap-x-3 gap-y-1";
        strip.innerHTML = `<span>Статистика базы: <strong>${total.toLocaleString("ru-RU")}</strong> моделей</span><span>• OLED: <strong>${oled}</strong></span><span>• Mini-LED: <strong>${mini}</strong></span><span>• Прямые карточки РФ: <strong>${direct.toLocaleString("ru-RU")}</strong></span><span>• Релиз: <strong>Wave 170</strong></span>`;
        ftr.appendChild(strip);
      }
    } catch (e) {}
  }

  document.addEventListener("click", ev => {
    const t = ev.target && ev.target.closest ? ev.target : null;
    if (!t) return;
    if (t.closest("#btnSwapCompareW170") && typeof compareIds !== "undefined" && compareIds.size >= 2) {
      const arr = Array.from(compareIds);
      arr.push(arr.shift());
      compareIds.clear();
      arr.forEach(id => compareIds.add(id));
      if (typeof renderCompare === "function") renderCompare();
    }
  });

  setTimeout(initW170SortAndFooterStats, 130);
})();
"""
        idx_end = txt.rfind("</script>")
        assert idx_end != -1, "closing </script> not found"
        txt = txt[:idx_end] + w170_js + "\n" + txt[idx_end:]

    p.write_text(txt, encoding="utf-8")
    print("OK: patched monitor_full_database.html (Sort cleanup, Swap compare baseline, Review badge, Footer DB stats)")


def patch_build_database():
    p = ROOT / "build_database.py"
    txt = p.read_text(encoding="utf-8")

    # 1. Add api/v1/eye_care.json
    if '"eye_care": "api/v1/eye_care.json"' not in txt:
        txt = txt.replace(
            '"kvm": "api/v1/kvm.json",',
            '"kvm": "api/v1/kvm.json",\n            "eye_care": "api/v1/eye_care.json",',
            1,
        )
        txt = txt.replace(
            'dump_j("kvm.json", kvm_rows)',
            'dump_j("kvm.json", kvm_rows)\n    eye_care_rows = [m for m in (master.get("catalog") or []) if int(m.get("year") or 0) >= 2024 and "ips" in str(m.get("ptype") or "").lower() and ((isinstance(m.get("cr"), (int, float)) and m["cr"] >= 1500) or "1500" in str(m.get("cr") or "") or "2000" in str(m.get("cr") or "") or "3000" in str(m.get("cr") or ""))]\n    dump_j("eye_care.json", eye_care_rows)',
            1,
        )

    # 2. Expand SEO cluster 39 -> 42 pages (ips-black-2000, speakers-monitors, pivot-vertical)
    if '"ips-black-2000"' not in txt:
        extra_seo = """        (
            "ips-black-2000",
            "Лучшие мониторы IPS Black 2000:1–3000:1 для работы и фото (2026)",
            "Топ-25 мониторов на матрицах IPS Black с удвоенной контрастностью 2000:1–3000:1, чётким RGB-Stripe текстом и глубоким чёрным без OLED-выгорания.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if "ips" in str(r.get("ptype") or "").lower() and ("ips black" in (str(r.get("ptype") or "") + " " + str(r.get("pmodel") or "") + " " + str(r.get("panel_gen") or "")).lower() or (isinstance(r.get("cr"), (int, float)) and r["cr"] >= 2000) or "2000:1" in str(r.get("cr") or "") or "3000:1" in str(r.get("cr") or ""))], key=sort_key)[:25],
        ),
        (
            "speakers-monitors",
            "Лучшие мониторы со встроенными динамиками 2024–2026",
            "Подборка игровых и рабочих мониторов со встроенной акустикой (от базовых 2×2 Вт до мощных 2×6 Вт и Spatial Audio) с прямыми карточками РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if bool(r.get("has_spk")) and int(r.get("year") or 0) >= 2024], key=sort_key)[:25],
        ),
        (
            "pivot-vertical",
            "Лучшие мониторы с портретным режимом Pivot 90° для кода и текстов (2026)",
            "Топ-25 мониторов 2024–2026 с эргономичной подставкой, регулировкой высоты и поворотом в вертикальный режим Pivot 90° для программирования.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if re.search(r"(pivot|портрет|поворот на 90|90°)", str(r.get("ergo") or ""), re.I) and int(r.get("year") or 0) >= 2024], key=sort_key)[:25],
        ),
"""
        anchor = '        (\n            "tests",'
        assert anchor in txt, "tests SEO anchor not found in build_database.py"
        txt = txt.replace(anchor, extra_seo + anchor, 1)

    p.write_text(txt, encoding="utf-8")
    print("OK: patched build_database.py (42 SEO pages + api/v1/eye_care.json)")


def patch_bot():
    p = ROOT / "bot" / "telegram_bot.py"
    txt = p.read_text(encoding="utf-8")

    if "async def cmd_ips_black(" not in txt:
        extra_cmds = """

async def cmd_ips_black(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    \"\"\"Show top IPS Black 2000:1-3000:1 monitors.\"\"\"
    pool = [
        r for r in CATALOG
        if "ips" in str(r.get("ptype") or "").lower()
        and (
            "ips black" in (str(r.get("ptype") or "") + " " + str(r.get("pmodel") or "") + " " + str(r.get("panel_gen") or "")).lower()
            or (isinstance(r.get("cr"), (int, float)) and r["cr"] >= 2000)
            or "2000:1" in str(r.get("cr") or "")
            or "3000:1" in str(r.get("cr") or "")
        )
    ]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("Мониторы IPS Black не найдены.")
        return
    lines = ["Топ мониторов IPS Black (контраст 2000:1–3000:1):"]
    for i, m in enumerate(top, 1):
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}, Тир {m.get('tier')})")
    await update.message.reply_text("\\n".join(lines))


async def cmd_pivot(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    \"\"\"Show top 2024-2026 monitors with Pivot 90° vertical rotation.\"\"\"
    pool = [
        r for r in CATALOG
        if int(r.get("year") or 0) >= 2024
        and re.search(r"(pivot|портрет|поворот на 90|90°)", str(r.get("ergo") or ""), re.I)
    ]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("Мониторы с Pivot 90° не найдены.")
        return
    lines = ["Топ мониторов 2024–2026 с портретным режимом Pivot 90°:"]
    for i, m in enumerate(top, 1):
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}, {m.get('ptype')}, Тир {m.get('tier')})")
    await update.message.reply_text("\\n".join(lines))
"""
        anchor = '    app.add_handler(CommandHandler("qhd_oled", cmd_qhd_oled))'
        assert anchor in txt, "cmd_qhd_oled anchor not found in bot/telegram_bot.py"
        txt = txt.replace("def main()", extra_cmds + "\n\ndef main()", 1)
        txt = txt.replace(
            anchor,
            anchor + '\n    app.add_handler(CommandHandler("ips_black", cmd_ips_black))\n    app.add_handler(CommandHandler("pivot", cmd_pivot))',
            1,
        )

    p.write_text(txt, encoding="utf-8")
    print("OK: patched bot/telegram_bot.py (/ips_black, /pivot)")


def patch_sw():
    p = ROOT / "sw.js"
    txt = p.read_text(encoding="utf-8")
    txt = re.sub(
        r'const\s+CACHE_NAME\s*=\s*"monitor-db-cache-[^"]+";',
        'const CACHE_NAME = "monitor-db-cache-2026-11-30z170";',
        txt,
        count=1,
    )
    p.write_text(txt, encoding="utf-8")
    print("OK: bumped sw.js to z170")


def patch_pre_deploy():
    p = ROOT / "scripts" / "pre_deploy_check.py"
    txt = p.read_text(encoding="utf-8")

    txt = txt.replace("assert len(_seo_files) == 39,", "assert len(_seo_files) == 42,")
    txt = txt.replace("Expected 39 SEO pages", "Expected 42 SEO pages")
    txt = txt.replace("assert len(_sm_locs) == 40,", "assert len(_sm_locs) == 43,")
    txt = txt.replace("Expected 40 sitemap.xml URLs", "Expected 43 sitemap.xml URLs")
    txt = txt.replace("monitor-db-cache-2026-11-30z165", "monitor-db-cache-2026-11-30z170")
    txt = txt.replace("sw.js not bumped to z165", "sw.js not bumped to z170")

    w170_gate = """
    # Mega-Release Wave 166-170 checks: api/v1/eye_care.json, 42 SEO pages, 43 sitemap URLs, Sort cleanup, Swap compare baseline, Review badge, Footer DB stats, /ips_black & /pivot, sw.js z170
    with open("api/v1/eye_care.json", "r", encoding="utf-8") as _f_ec:
        _dec = json.load(_f_ec)
    assert isinstance(_dec, list) and len(_dec) >= 150, f"api/v1/eye_care.json too small: {len(_dec)}"
    for _tok170 in ("WINUI3_W170_UX_AND_SORT_CLEANUP", "btnSwapCompareW170", "spnRevBadgeW170", "divFooterDbStatsW170"):
        assert _tok170 in (_aj + _ae), f"split JS missing Wave 170 token {_tok170}"
    _bot_txt170 = open("bot/telegram_bot.py", encoding="utf-8").read()
    assert "cmd_ips_black" in _bot_txt170 and "cmd_pivot" in _bot_txt170, "bot/telegram_bot.py missing /ips_black or /pivot"
    print(f"OK: Verified Mega-Release Wave 166-170 (eye_care={len(_dec)}, 42 SEO pages, 43 sitemap URLs, Sort cleanup, Swap compare, Review badge, Footer stats, /ips_black & /pivot, sw.js z170)")
"""
    if "Wave 166-170 checks" not in txt:
        anchor = '    print("\\nALL PRE-DEPLOY CHECKS PASSED!'
        assert anchor in txt, "pre_deploy_check.py final print anchor not found"
        txt = txt.replace(anchor, w170_gate + "\n" + anchor, 1)

    p.write_text(txt, encoding="utf-8")
    print("OK: patched scripts/pre_deploy_check.py")


if __name__ == "__main__":
    patch_html()
    patch_build_database()
    patch_bot()
    patch_sw()
    patch_pre_deploy()
