#!/usr/bin/env python3
"""Apply Wave 136-140 code updates across HTML, build_database.py, telegram_bot.py, sw.js, and pre_deploy_check.py."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def patch_html():
    p = ROOT / "monitor_full_database.html"
    txt = p.read_text(encoding="utf-8")

    # 1. Remove zero-price line from buildModelShareMarkdown so forum/Telegram copy is clean
    txt = txt.replace(
        '`• Цена: ${price}`,\n',
        '',
    )

    # 2. Add btnCopyForumSpecW140 right inside #mdlQuickNav
    if 'id="btnCopyForumSpecW140"' not in txt:
        nav_anchor = '`<button type="button" data-mdl-jump="dtlModalLazyEngineering" class="px-2 py-0.5 rounded bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 hover:border-blue-500 transition">Аналитика</button>` +'
        assert nav_anchor in txt, "mdlQuickNav anchor not found"
        btn_html = (
            nav_anchor
            + '\n `<button type="button" id="btnCopyForumSpecW140" class="ml-auto px-2 py-0.5 rounded bg-blue-600 hover:bg-blue-700 text-white border border-blue-600 transition" title="Скопировать характеристики в формате Markdown для форума или Telegram">Копировать для форума / TG</button>` +'
        )
        txt = txt.replace(nav_anchor, btn_html, 1)

    # 3. Wire selCatCoatingW140 & selCatOledGenW140 into renderCatalog filtering
    if "selCatCoatingW140" not in txt:
        anchor_var = 'const onlyActive2024Plus = (document.getElementById("chkCatActive2024Plus") || {}).checked || false;'
        assert anchor_var in txt, "onlyActive2024Plus var anchor not found"
        txt = txt.replace(
            anchor_var,
            anchor_var
            + '\n const w140Coat = (document.getElementById("selCatCoatingW140") || {}).value || "all";\n const w140OledGen = (document.getElementById("selCatOledGenW140") || {}).value || "all";',
            1,
        )
        anchor_flt = "if (onlyActive2024Plus && Number(r.year || 0) < 2024) return false;"
        assert anchor_flt in txt, "onlyActive2024Plus filter anchor not found"
        extra_flt = """if (w140Coat === "glossy" && !/gloss|глян|semi-gloss|trueblack|blackshield/i.test(String(r.coat || ""))) return false;
 if (w140Coat === "matte" && !/mat|мат|aglr|glare free/i.test(String(r.coat || ""))) return false;
 if (w140OledGen === "qdoled_gen34" && !/qd-oled/i.test(String(r.ptype || "") + " " + String(r.panel_gen || ""))) return false;
 if (w140OledGen === "tandem_woled" && !/tandem/i.test(String(r.ptype || "") + " " + String(r.panel_gen || "") + " " + String(r.pmodel || ""))) return false;"""
        txt = txt.replace(anchor_flt, anchor_flt + "\n " + extra_flt, 1)

    # 4. Add Wave 140 JS module: Coating & OLED Gen selects, mobile collapsible presets CSS, and delegated btnCopyForumSpecW140 handler
    if "WINUI3_W140_FILTERS_AND_FORUM_COPY" not in txt:
        w140_js = """
/* WINUI3_W140_FILTERS_AND_FORUM_COPY */
(function() {
  function mountW140Controls() {
    const bar = document.getElementById("barQuickPresetsW135");
    if (!bar || document.getElementById("selCatCoatingW140")) return;

    const selCoat = document.createElement("select");
    selCoat.id = "selCatCoatingW140";
    selCoat.setAttribute("aria-label", "Тип покрытия экрана");
    selCoat.className = "px-2 py-1 rounded-md border border-slate-300 dark:border-slate-600 bg-white dark:bg-slate-800 text-slate-800 dark:text-slate-200 text-[11px] font-medium";
    selCoat.innerHTML = '<option value="all">Покрытие: любое</option><option value="glossy">Глянец / Semi-Glossy</option><option value="matte">Матовый AGLR</option>';

    const selGen = document.createElement("select");
    selGen.id = "selCatOledGenW140";
    selGen.setAttribute("aria-label", "Поколение OLED");
    selGen.className = "px-2 py-1 rounded-md border border-slate-300 dark:border-slate-600 bg-white dark:bg-slate-800 text-slate-800 dark:text-slate-200 text-[11px] font-medium";
    selGen.innerHTML = '<option value="all">Поколение OLED: все</option><option value="qdoled_gen34">QD-OLED Gen 3/4</option><option value="tandem_woled">Tandem WOLED</option>';

    [selCoat, selGen].forEach(el => {
      el.addEventListener("change", () => { if (typeof renderCatalog === "function") renderCatalog(); });
      bar.appendChild(el);
    });

    const rst = document.getElementById("btnResetFilters");
    if (rst) {
      rst.addEventListener("click", () => {
        selCoat.value = "all";
        selGen.value = "all";
      });
    }

    // Mobile collapsible toggle for <= 640px
    if (!document.getElementById("w140MobilePresetsCss")) {
      const st = document.createElement("style");
      st.id = "w140MobilePresetsCss";
      st.textContent = "@media (max-width: 640px) { #barQuickPresetsW135.w140-mob-collapsed > :not(#btnTogglePresetsMobW140) { display: none !important; } } @media (min-width: 641px) { #btnTogglePresetsMobW140 { display: none !important; } }";
      document.head.appendChild(st);
    }
    if (!document.getElementById("btnTogglePresetsMobW140")) {
      const mb = document.createElement("button");
      mb.type = "button";
      mb.id = "btnTogglePresetsMobW140";
      mb.className = "px-2.5 py-1 rounded-md border border-slate-300 dark:border-slate-600 bg-slate-100 dark:bg-slate-800 text-slate-800 dark:text-slate-200 font-semibold";
      mb.textContent = "Пресеты и покрытие ▾";
      mb.addEventListener("click", () => bar.classList.toggle("w140-mob-collapsed"));
      bar.insertBefore(mb, bar.firstChild);
      if (window.innerWidth <= 640) bar.classList.add("w140-mob-collapsed");
    }
  }

  document.addEventListener("click", ev => {
    const btn = ev.target && ev.target.closest ? ev.target.closest("#btnCopyForumSpecW140") : null;
    if (!btn) return;
    const m = (typeof DB !== "undefined" && Array.isArray(DB.catalog)) ? DB.catalog.find(x => x.id === currentModalModelId) : null;
    if (!m || typeof window.buildModelShareMarkdown !== "function") return;
    const text = window.buildModelShareMarkdown(m);
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(() => {
        const prev = btn.textContent;
        btn.textContent = "Скопировано";
        setTimeout(() => { btn.textContent = prev; }, 1600);
      }).catch(() => {});
    }
  });

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", () => setTimeout(mountW140Controls, 20));
  else setTimeout(mountW140Controls, 20);
})();
"""
        idx_end = txt.rfind("</script>")
        assert idx_end != -1, "closing </script> not found"
        txt = txt[:idx_end] + w140_js + "\n" + txt[idx_end:]

    p.write_text(txt, encoding="utf-8")
    print("OK: patched monitor_full_database.html (Coating/OLED Gen selects, Forum/TG copy btn, mobile presets toggle)")


def patch_build_database():
    p = ROOT / "build_database.py"
    txt = p.read_text(encoding="utf-8")

    # 1. Add api/v1/tandem_oled.json
    if '"tandem_oled": "api/v1/tandem_oled.json"' not in txt:
        txt = txt.replace(
            '"dp21": "api/v1/dp21.json",',
            '"dp21": "api/v1/dp21.json",\n            "tandem_oled": "api/v1/tandem_oled.json",',
            1,
        )
        txt = txt.replace(
            'dump_j("dp21.json", dp21_rows)',
            'dump_j("dp21.json", dp21_rows)\n    tandem_rows = [m for m in (master.get("catalog") or []) if "tandem" in (str(m.get("ptype") or "") + " " + str(m.get("panel_gen") or "") + " " + str(m.get("pmodel") or "")).lower()]\n    dump_j("tandem_oled.json", tandem_rows)',
            1,
        )

    # 2. Expand SEO cluster 21 -> 24 pages (glossy-oled, curved-ultrawide, esports-24inch)
    if '"glossy-oled"' not in txt:
        extra_seo = """        (
            "glossy-oled",
            "Лучшие глянцевые OLED и QD-OLED мониторы 2026 (TrueBlack / Semi-Glossy)",
            "Топ-25 глянцевых и полуглянцевых OLED мониторов 2025–2026 с максимальной чистотой изображения и глубоким чёрным без кристаллического эффекта.",
            f"{base_url}/#oled=1",
            sorted([r for r in cat if "oled" in str(r.get("ptype") or "").lower() and re.search(r"(gloss|глян|semi-gloss|trueblack|blackshield)", str(r.get("coat") or ""), re.I)], key=sort_key)[:25],
        ),
        (
            "curved-ultrawide",
            "Лучшие изогнутые ультраширокие мониторы 34″–49″ (2026)",
            "Подборка изогнутых мониторов 34″, 39″, 45″ и 49″ (800R–1800R, OLED и Fast VA) для максимального погружения в игры и многозадачности.",
            f"{base_url}/#diag=34",
            sorted([r for r in cat if float(r.get("diag") or 0) >= 34 and re.search(r"(curved|изогн|800r|1000r|1500r|1700r|1800r|cu34|c34|g9|39gx|45gx)", (str(r.get("model") or "") + " " + str(r.get("comm") or "") + " " + str(r.get("pmodel") or "")), re.I)], key=sort_key)[:25],
        ),
        (
            "esports-24inch",
            "Лучшие киберспортивные мониторы 24–25″ (240–1000 Гц) 2026",
            "Топ-25 компактных турнирных мониторов 24–25 дюймов с частотой 240–1000 Гц (Fast IPS, Fast TN, Tandem WOLED) для CS2, Valorant и Apex Legends.",
            f"{base_url}/#hz=240",
            sorted([r for r in cat if 23.5 <= float(r.get("diag") or 0) <= 25.5 and int(r.get("max_hz") or 0) >= 240], key=sort_key)[:25],
        ),
"""
        anchor = '        (\n            "tests",'
        assert anchor in txt, "tests SEO anchor not found in build_database.py"
        txt = txt.replace(anchor, extra_seo + anchor, 1)

    p.write_text(txt, encoding="utf-8")
    print("OK: patched build_database.py (24 SEO pages + api/v1/tandem_oled.json)")


def patch_bot():
    p = ROOT / "bot" / "telegram_bot.py"
    txt = p.read_text(encoding="utf-8")

    if "async def cmd_tandem(" not in txt:
        extra_cmds = """

async def cmd_tandem(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    \"\"\"Show top 4th-Gen Tandem WOLED / Penta Tandem OLED monitors.\"\"\"
    pool = [r for r in CATALOG if "tandem" in (str(r.get("ptype") or "") + " " + str(r.get("panel_gen") or "") + " " + str(r.get("pmodel") or "")).lower()]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("Мониторы Tandem OLED пока не найдены.")
        return
    lines = ["Топ мониторов Tandem OLED 2025–2026:"]
    for i, m in enumerate(top, 1):
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}, Тир {m.get('tier')})")
    await update.message.reply_text("\\n".join(lines))


async def cmd_mac(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    \"\"\"Show top 4K/5K/6K HiDPI monitors with USB-C Power Delivery for MacBook.\"\"\"
    pool = [
        r for r in CATALOG
        if any(k in str(r.get("res") or "") for k in ("3840", "5120", "6016"))
        and re.search(r"(90\\s*w|96\\s*w|98\\s*w|100\\s*w|140\\s*w|thunderbolt\\s*4|pd\\s*9|pd\\s*100)", str(r.get("ports") or ""), re.I)
    ]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("HiDPI-мониторы для MacBook не найдены.")
        return
    lines = ["Топ 4K/5K/6K мониторов для MacBook (USB-C PD 90W+ / Thunderbolt):"]
    for i, m in enumerate(top, 1):
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}, {m.get('ptype')}, Тир {m.get('tier')})")
    await update.message.reply_text("\\n".join(lines))
"""
        anchor = '    app.add_handler(CommandHandler("usbc", cmd_usbc))'
        assert anchor in txt, "cmd_usbc anchor not found in bot/telegram_bot.py"
        txt = txt.replace("def main()", extra_cmds + "\n\ndef main()", 1)
        txt = txt.replace(
            anchor,
            anchor + '\n    app.add_handler(CommandHandler("tandem", cmd_tandem))\n    app.add_handler(CommandHandler("mac", cmd_mac))',
            1,
        )

    p.write_text(txt, encoding="utf-8")
    print("OK: patched bot/telegram_bot.py (/tandem, /mac)")


def patch_sw():
    p = ROOT / "sw.js"
    txt = p.read_text(encoding="utf-8")
    txt = re.sub(
        r'const\s+CACHE_NAME\s*=\s*"monitor-db-cache-[^"]+";',
        'const CACHE_NAME = "monitor-db-cache-2026-11-30z140";',
        txt,
        count=1,
    )
    p.write_text(txt, encoding="utf-8")
    print("OK: bumped sw.js to z140")


def patch_pre_deploy():
    p = ROOT / "scripts" / "pre_deploy_check.py"
    txt = p.read_text(encoding="utf-8")

    txt = txt.replace("assert len(_seo_files) == 21,", "assert len(_seo_files) == 24,")
    txt = txt.replace("Expected 21 SEO pages", "Expected 24 SEO pages")
    txt = txt.replace("assert len(_sm_locs) == 22,", "assert len(_sm_locs) == 25,")
    txt = txt.replace("Expected 22 sitemap.xml URLs", "Expected 25 sitemap.xml URLs")
    txt = txt.replace("monitor-db-cache-2026-11-30z135", "monitor-db-cache-2026-11-30z140")
    txt = txt.replace("sw.js not bumped to z135", "sw.js not bumped to z140")

    w140_gate = """
    # Mega-Release Wave 136-140 checks: api/v1/tandem_oled.json, 24 SEO pages, 25 sitemap URLs, Coating/OLED Gen filters, Forum/TG copy btn, /tandem & /mac in bot, sw.js z140
    _obs140 = [m["model"] for m in db["catalog"] if isinstance(m.get("id"), int) and m["id"] >= 3408 and int(m.get("year") or 0) < 2024]
    assert len(_obs140) == 0, f"Wave 136-140 anti-obsolete guardrail failed: {_obs140}"
    with open("api/v1/tandem_oled.json", "r", encoding="utf-8") as _f_to:
        _dto = json.load(_f_to)
    assert isinstance(_dto, list) and len(_dto) >= 15, f"api/v1/tandem_oled.json too small: {len(_dto)}"
    for _tok140 in ("selCatCoatingW140", "selCatOledGenW140", "btnCopyForumSpecW140", "WINUI3_W140_FILTERS_AND_FORUM_COPY"):
        assert _tok140 in (_aj + _ae), f"split JS missing Wave 140 token {_tok140}"
    _bot_txt140 = open("bot/telegram_bot.py", encoding="utf-8").read()
    assert "cmd_tandem" in _bot_txt140 and "cmd_mac" in _bot_txt140, "bot/telegram_bot.py missing /tandem or /mac"
    print(f"OK: Verified Mega-Release Wave 136-140 (tandem_oled={len(_dto)}, 24 SEO pages, 25 sitemap URLs, Coating/OLED Gen filters, Forum/TG copy, /tandem & /mac, sw.js z140)")
"""
    if "Wave 136-140 checks" not in txt:
        anchor = '    print("\\nALL PRE-DEPLOY CHECKS PASSED!'
        assert anchor in txt, "pre_deploy_check.py final print anchor not found"
        txt = txt.replace(anchor, w140_gate + "\n" + anchor, 1)

    p.write_text(txt, encoding="utf-8")
    print("OK: patched scripts/pre_deploy_check.py")


if __name__ == "__main__":
    patch_html()
    patch_build_database()
    patch_bot()
    patch_sw()
    patch_pre_deploy()
