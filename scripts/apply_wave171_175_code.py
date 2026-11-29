#!/usr/bin/env python3
"""Apply Wave 171-175 code updates across:
- monitor_full_database.html (ArrowLeft/ArrowRight modal nav, RTINGS/TFTCentral catalog pill badge, btnCompareWithMyMonitorW175, footer Wave 175)
- ../tapocket_github_io_root/index.html (#divRootSeoLinksW175 minimalist single-line SEO quick-links strip)
- build_database.py (api/v1/reviewed_pro.json + 45 SEO pages / 46 sitemap URLs)
- bot/telegram_bot.py (/reviewed, /daisy)
- sw.js (monitor-db-cache-2026-11-30z175)
- scripts/pre_deploy_check.py (Wave 171-175 CI gate)
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ROOT_SHOWCASE = ROOT.parent / "tapocket_github_io_root" / "index.html"


def patch_html():
    p = ROOT / "monitor_full_database.html"
    txt = p.read_text(encoding="utf-8")

    # 1. Add btnCompareWithMyMonitorW175 inside divVsMyMonitorCardW160 right before btnClearMyMonitorW165
    if 'id="btnCompareWithMyMonitorW175"' not in txt:
        anchor_clr = '<button type="button" id="btnClearMyMonitorW165"'
        assert anchor_clr in txt, "btnClearMyMonitorW165 anchor not found"
        cmp_btn = (
            '<div class="flex items-center gap-1.5">'
            '<button type="button" id="btnCompareWithMyMonitorW175" data-my-id="${mine.id}" data-cur-id="${r.id}" '
            'class="px-2 py-0.5 rounded bg-blue-600 hover:bg-blue-700 text-white text-[10px] font-semibold transition" '
            'title="Открыть прямое сравнение этой модели с вашим текущим монитором">Сравнить с моим</button>'
        )
        txt = txt.replace(anchor_clr, cmp_btn + anchor_clr, 1)
        # Close the wrapper </div> right after Сбросить мой монитор</button>
        close_anchor = 'Сбросить мой монитор</button>'
        assert close_anchor in txt, "close anchor for btnClearMyMonitorW165 not found"
        txt = txt.replace(close_anchor, close_anchor + '</div>', 1)

    # 2. Add compact monochrome RTINGS / TFTCentral pill badge in #tblCatalogBody rows (both Lite and Full modes)
    if "winui-rev-pill-w175" not in txt:
        rev_pill_expr = (
            '${r.rev_url ? `<span class="winui-rev-pill-w175 inline-block ml-1 px-1.5 py-0.5 rounded border border-slate-300 dark:border-slate-600 bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-200 text-[9px] font-semibold align-middle" title="Есть инструментальный обзор: ${r.rev_auth || "Обзор"}">${/rtings/i.test(String(r.rev_url || "") + " " + String(r.rev_auth || "")) ? "RTINGS" : (/tftcentral/i.test(String(r.rev_url || "") + " " + String(r.rev_auth || "")) ? "TFTCentral" : "Обзор")}</span>` : ""}'
        )
        # Patch occurrences of .mdl-open-btn inside renderCatalog (both Lite and Full row templates)
        pat_btn = re.compile(
            r'(<button[^>]*data-mdl-id="\$\{r\.id\}"[^>]*class="mdl-open-btn[^"]*"[^>]*>\$\{r\.brand\}[^<]*</button>)'
        )
        matches = pat_btn.findall(txt)
        assert len(matches) >= 1, "mdl-open-btn in tblCatalogBody not found"
        txt = pat_btn.sub(lambda m: m.group(1) + rev_pill_expr, txt)

    # 3. Update footer release label Wave 170 -> Wave 175
    txt = txt.replace("Релиз: <strong>Wave 170</strong>", "Релиз: <strong>Wave 175</strong>")

    # 4. Add Wave 175 JS module: ArrowLeft / ArrowRight modal navigation + btnCompareWithMyMonitorW175 click handler
    if "WINUI3_W175_NAV_BADGES_AND_COMPARE" not in txt:
        w175_js = """
/* WINUI3_W175_NAV_BADGES_AND_COMPARE */
(function() {
  window._w175CurrentMdlId = 0;

  document.addEventListener("click", ev => {
    const t = ev.target && ev.target.closest ? ev.target : null;
    if (!t) return;

    const openBtn = t.closest(".mdl-open-btn[data-mdl-id]");
    if (openBtn) {
      const id = Number(openBtn.dataset.mdlId || 0);
      if (id) window._w175CurrentMdlId = id;
    }

    const cmpBtn = t.closest("#btnCompareWithMyMonitorW175");
    if (cmpBtn && typeof compareIds !== "undefined") {
      const myId = Number(cmpBtn.dataset.myId || 0);
      const curId = Number(cmpBtn.dataset.curId || 0);
      if (myId && curId) {
        compareIds.clear();
        compareIds.add(myId);
        compareIds.add(curId);
        const mdl = document.getElementById("mdlDetail");
        if (mdl) {
          mdl.classList.add("hidden");
          mdl.classList.remove("flex");
        }
        if (typeof switchTab === "function") switchTab("compare");
        if (typeof renderCompare === "function") renderCompare();
      }
    }
  }, true);

  document.addEventListener("keydown", ev => {
    if (ev.key !== "ArrowLeft" && ev.key !== "ArrowRight") return;
    const tag = (document.activeElement && document.activeElement.tagName || "").toUpperCase();
    if (tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT") return;
    const mdl = document.getElementById("mdlDetail");
    if (!mdl || mdl.classList.contains("hidden")) return;

    const btns = Array.from(document.querySelectorAll("#tblCatalogBody .mdl-open-btn[data-mdl-id]"));
    if (btns.length < 2) return;

    let curId = Number(window._w175CurrentMdlId || 0);
    if (!curId) {
      const myBtn = document.getElementById("btnSetMyMonitorW160");
      if (myBtn && myBtn.dataset && myBtn.dataset.mdlId) curId = Number(myBtn.dataset.mdlId);
    }
    const idx = btns.findIndex(b => Number(b.dataset.mdlId || 0) === curId);
    if (idx === -1) return;

    const nextIdx = ev.key === "ArrowRight" ? idx + 1 : idx - 1;
    if (nextIdx < 0 || nextIdx >= btns.length) return;

    ev.preventDefault();
    const targetBtn = btns[nextIdx];
    window._w175CurrentMdlId = Number(targetBtn.dataset.mdlId || 0);
    targetBtn.click();
  });
})();
"""
        idx_end = txt.rfind("</script>")
        assert idx_end != -1, "closing </script> not found"
        txt = txt[:idx_end] + w175_js + "\n" + txt[idx_end:]

    p.write_text(txt, encoding="utf-8")
    print("OK: patched monitor_full_database.html (ArrowLeft/ArrowRight nav, RTINGS/TFTCentral pill, Compare with mine, Wave 175 footer)")


def patch_root_showcase():
    if not ROOT_SHOWCASE.exists():
        print("WARN: tapocket_github_io_root/index.html not found")
        return
    txt = ROOT_SHOWCASE.read_text(encoding="utf-8")
    if 'id="divRootSeoLinksW175"' not in txt:
        strip = (
            '    <div id="divRootSeoLinksW175" style="margin:18px 0 6px;padding:10px 14px;border:1px solid var(--border,rgba(148,163,184,.25));border-radius:10px;display:flex;flex-wrap:wrap;align-items:center;gap:8px 14px;font-size:13px;">\n'
            '      <span style="opacity:.75;font-weight:600;">Быстрые подборки:</span>\n'
            '      <a href="./monitor_full_database/seo/oled/" style="color:inherit;text-decoration:none;font-weight:600;">OLED 2024–2026</a>\n'
            '      <span style="opacity:.35;">•</span>\n'
            '      <a href="./monitor_full_database/seo/miniled/" style="color:inherit;text-decoration:none;font-weight:600;">Mini-LED HDR</a>\n'
            '      <span style="opacity:.35;">•</span>\n'
            '      <a href="./monitor_full_database/seo/5k-5k2k/" style="color:inherit;text-decoration:none;font-weight:600;">5K / 5K2K</a>\n'
            '      <span style="opacity:.35;">•</span>\n'
            '      <a href="./monitor_full_database/seo/tests/" style="color:inherit;text-decoration:none;font-weight:600;">26 HiDPI-тестов</a>\n'
            '    </div>\n\n'
        )
        anchor = "    <footer>"
        assert anchor in txt, "<footer> anchor not found in root showcase"
        txt = txt.replace(anchor, strip + anchor, 1)
        ROOT_SHOWCASE.write_text(txt, encoding="utf-8")
    sz = len(ROOT_SHOWCASE.read_bytes())
    cards = ROOT_SHOWCASE.read_text(encoding="utf-8").count('class="card"')
    assert sz < 25000, f"Root showcase too large: {sz}"
    assert cards <= 3, f"Root showcase cards > 3: {cards}"
    print(f"OK: patched tapocket_github_io_root/index.html (#divRootSeoLinksW175, size={sz}B, cards={cards})")


def patch_build_database():
    p = ROOT / "build_database.py"
    txt = p.read_text(encoding="utf-8")

    # 1. Add api/v1/reviewed_pro.json
    if '"reviewed_pro": "api/v1/reviewed_pro.json"' not in txt:
        txt = txt.replace(
            '"eye_care": "api/v1/eye_care.json",',
            '"eye_care": "api/v1/eye_care.json",\n            "reviewed_pro": "api/v1/reviewed_pro.json",',
            1,
        )
        txt = txt.replace(
            'dump_j("eye_care.json", eye_care_rows)',
            'dump_j("eye_care.json", eye_care_rows)\n    reviewed_pro_rows = [m for m in (master.get("catalog") or []) if str(m.get("rev_url") or "").strip().startswith("http")]\n    dump_j("reviewed_pro.json", reviewed_pro_rows)',
            1,
        )

    # 2. Expand SEO cluster 42 -> 45 pages (daisy-chain-usb-c, 34-ultrawide-1440p, hdr1000-monitors)
    if '"daisy-chain-usb-c"' not in txt:
        extra_seo = """        (
            "daisy-chain-usb-c",
            "Лучшие мониторы с USB-C 90W+ / Thunderbolt и Daisy Chain (2026)",
            "Топ-25 мониторов 2024–2026 с подключением по одному кабелю USB-C 90W+/Thunderbolt и поддержкой последовательного подключения Daisy Chain / MST.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if int(r.get("year") or 0) >= 2024 and re.search(r"(daisy|mst|dp out|thunderbolt|usb-c.*(90|96|100|140)\\s*w)", str(r.get("ports") or "") + " " + str(r.get("comm") or ""), re.I)], key=sort_key)[:25],
        ),
        (
            "34-ultrawide-1440p",
            "Лучшие 34-дюймовые Ultrawide мониторы 3440×1440 (2026)",
            "Подборка 34″ изогнутых и плоских мониторов 21:9 (QD-OLED, IPS и быстрый VA) с разрешением 3440×1440 для игр, монтажа и многозадачности.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if 33.5 <= float(r.get("diag") or 0) <= 35.0 and "3440" in str(r.get("res") or "")], key=sort_key)[:25],
        ),
        (
            "hdr1000-monitors",
            "Лучшие мониторы с настоящим HDR 1000+ нит (Mini-LED и OLED, 2026)",
            "Топ-25 мониторов 2024–2026 с подтверждённой пиковой яркостью от 1000 кд/м² (DisplayHDR 1000 / 1400 и топовые OLED) для яркого HDR-контента.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if int(r.get("year") or 0) >= 2024 and (isinstance(r.get("hdr"), (int, float)) and r["hdr"] >= 1000)], key=sort_key)[:25],
        ),
"""
        anchor = '        (\n            "tests",'
        assert anchor in txt, "tests SEO anchor not found in build_database.py"
        txt = txt.replace(anchor, extra_seo + anchor, 1)

    p.write_text(txt, encoding="utf-8")
    print("OK: patched build_database.py (45 SEO pages + api/v1/reviewed_pro.json)")


def patch_bot():
    p = ROOT / "bot" / "telegram_bot.py"
    txt = p.read_text(encoding="utf-8")

    if "async def cmd_reviewed(" not in txt:
        extra_cmds = """

async def cmd_reviewed(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    \"\"\"Show top monitors with direct RTINGS / TFTCentral instrumental reviews.\"\"\"
    pool = [
        r for r in CATALOG
        if str(r.get("rev_url") or "").strip().startswith("http")
    ]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("Мониторы с прямыми инструментальными обзорами не найдены.")
        return
    lines = ["Топ мониторов с прямыми инструментальными обзорами (RTINGS / TFTCentral):"]
    for i, m in enumerate(top, 1):
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}, {m.get('rev_auth') or 'Обзор'}) — {m.get('rev_url')}")
    await update.message.reply_text("\\n".join(lines))


async def cmd_daisy(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    \"\"\"Show top 2024-2026 monitors with USB-C 90W+ / Thunderbolt / Daisy Chain.\"\"\"
    pool = [
        r for r in CATALOG
        if int(r.get("year") or 0) >= 2024
        and re.search(r"(daisy|mst|dp out|thunderbolt|usb-c.*(90|96|100|140)\\s*w)", str(r.get("ports") or "") + " " + str(r.get("comm") or ""), re.I)
    ]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("Мониторы с USB-C 90W+ / Daisy Chain не найдены.")
        return
    lines = ["Топ мониторов 2024–2026 с USB-C 90W+ / Thunderbolt и Daisy Chain:"]
    for i, m in enumerate(top, 1):
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}, Тир {m.get('tier')})")
    await update.message.reply_text("\\n".join(lines))
"""
        anchor = '    app.add_handler(CommandHandler("pivot", cmd_pivot))'
        assert anchor in txt, "cmd_pivot anchor not found in bot/telegram_bot.py"
        txt = txt.replace("def main()", extra_cmds + "\n\ndef main()", 1)
        txt = txt.replace(
            anchor,
            anchor + '\n    app.add_handler(CommandHandler("reviewed", cmd_reviewed))\n    app.add_handler(CommandHandler("daisy", cmd_daisy))',
            1,
        )

    p.write_text(txt, encoding="utf-8")
    print("OK: patched bot/telegram_bot.py (/reviewed, /daisy)")


def patch_sw():
    p = ROOT / "sw.js"
    txt = p.read_text(encoding="utf-8")
    txt = re.sub(
        r'const\s+CACHE_NAME\s*=\s*"monitor-db-cache-[^"]+";',
        'const CACHE_NAME = "monitor-db-cache-2026-11-30z175";',
        txt,
        count=1,
    )
    p.write_text(txt, encoding="utf-8")
    print("OK: bumped sw.js to z175")


def patch_pre_deploy():
    p = ROOT / "scripts" / "pre_deploy_check.py"
    txt = p.read_text(encoding="utf-8")

    txt = txt.replace("assert len(_seo_files) == 42,", "assert len(_seo_files) == 45,")
    txt = txt.replace("Expected 42 SEO pages", "Expected 45 SEO pages")
    txt = txt.replace("assert len(_sm_locs) == 43,", "assert len(_sm_locs) == 46,")
    txt = txt.replace("Expected 43 sitemap.xml URLs", "Expected 46 sitemap.xml URLs")
    txt = txt.replace("monitor-db-cache-2026-11-30z170", "monitor-db-cache-2026-11-30z175")
    txt = txt.replace("sw.js not bumped to z170", "sw.js not bumped to z175")

    w175_gate = """
    # Mega-Release Wave 171-175 checks: api/v1/reviewed_pro.json, 45 SEO pages, 46 sitemap URLs, ArrowLeft/ArrowRight modal nav, RTINGS/TFTCentral pill, Compare with mine, root SEO quick-links, /reviewed & /daisy, sw.js z175
    with open("api/v1/reviewed_pro.json", "r", encoding="utf-8") as _f_rp:
        _drp = json.load(_f_rp)
    assert isinstance(_drp, list) and len(_drp) >= 100, f"api/v1/reviewed_pro.json too small: {len(_drp)}"
    for _tok175 in ("WINUI3_W175_NAV_BADGES_AND_COMPARE", "btnCompareWithMyMonitorW175", "winui-rev-pill-w175"):
        assert _tok175 in (_aj + _ae), f"split JS missing Wave 175 token {_tok175}"
    _bot_txt175 = open("bot/telegram_bot.py", encoding="utf-8").read()
    assert "cmd_reviewed" in _bot_txt175 and "cmd_daisy" in _bot_txt175, "bot/telegram_bot.py missing /reviewed or /daisy"
    _root_sc = os.path.join("..", "tapocket_github_io_root", "index.html")
    if os.path.exists(_root_sc):
        _rtxt175 = open(_root_sc, encoding="utf-8").read()
        assert "divRootSeoLinksW175" in _rtxt175, "root showcase missing #divRootSeoLinksW175"
        assert _rtxt175.count('class="card"') <= 3, "root showcase exceeded 3 cards"
        assert len(_rtxt175.encode("utf-8")) < 25000, "root showcase exceeded 25KB"
    print(f"OK: Verified Mega-Release Wave 171-175 (reviewed_pro={len(_drp)}, 45 SEO pages, 46 sitemap URLs, Arrow nav, RTINGS pill, Compare-with-mine, root SEO strip, /reviewed & /daisy, sw.js z175)")
"""
    if "Wave 171-175 checks" not in txt:
        anchor = '    print("\\nALL PRE-DEPLOY CHECKS PASSED!'
        assert anchor in txt, "pre_deploy_check.py final print anchor not found"
        txt = txt.replace(anchor, w175_gate + "\n" + anchor, 1)

    p.write_text(txt, encoding="utf-8")
    print("OK: patched scripts/pre_deploy_check.py")


if __name__ == "__main__":
    patch_html()
    patch_root_showcase()
    patch_build_database()
    patch_bot()
    patch_sw()
    patch_pre_deploy()
