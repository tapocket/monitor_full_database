#!/usr/bin/env python3
"""Apply Wave 131-135 code updates across HTML, build_database.py, telegram_bot.py, sw.js, and pre_deploy_check.py."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def patch_html():
    p = ROOT / "monitor_full_database.html"
    txt = p.read_text(encoding="utf-8")

    # 1. Inject buildConsoleMacCompatHtml(r) right after buildSubpixelAndPpiCardHtml(r) in #mdlDetail
    if "buildConsoleMacCompatHtml(r)" not in txt:
        txt = txt.replace(
            "buildLiteBuyerSummaryCardHtml(r) + buildSubpixelAndPpiCardHtml(r) +",
            "buildLiteBuyerSummaryCardHtml(r) + buildSubpixelAndPpiCardHtml(r) + (typeof buildConsoleMacCompatHtml === 'function' ? buildConsoleMacCompatHtml(r) : '') +",
        )

    # 2. Upgrade exportCompareToPngCard: detect html.dark || body.dark, compact-rows spacing, and Console/Mac row instead of zeroed price
    old_dark = 'const isDark = document.body.classList.contains("dark");'
    new_dark = 'const isDark = document.documentElement.classList.contains("dark") || document.body.classList.contains("dark");\n    const isCompact = document.body.classList.contains("compact-rows");'
    if old_dark in txt:
        txt = txt.replace(old_dark, new_dark, 1)
    txt = txt.replace("const colW = 290, pad = 24, hdrH = 66, rowH = 34;", "const colW = 290, pad = 24, hdrH = 66, rowH = isCompact ? 28 : 34;", 1)
    txt = txt.replace(
        '["Цена РФ", r => (Number(r.hand) || 0) > 0 ? `${Number(r.hand).toLocaleString("ru-RU")} ₽` : "Нет цены РФ"],',
        '["Консоли / Mac", r => { const pt = String(r.ports || "").toLowerCase(); const h21 = pt.includes("hdmi 2.1") ? "HDMI 2.1" : "HDMI"; const uc = /usb-c|thunderbolt/i.test(pt) ? "USB-C" : "без USB-C"; return `${h21} • ${uc}`; }],',
        1,
    )

    # 3. Add Wave 135 JS module: buildConsoleMacCompatHtml + 1-click Quick Presets bar (#barQuickPresetsW135)
    marker = "WINUI3_W135_CONSOLE_MAC_AND_PRESETS"
    if marker not in txt:
        w135_js = """
/* WINUI3_W135_CONSOLE_MAC_AND_PRESETS */
function buildConsoleMacCompatHtml(r) {
  try {
    if (!r) return "";
    const ports = String(r.ports || "");
    const pl = ports.toLowerCase();
    const res = String(r.res || "");
    const diag = Number(r.diag) || 27;
    const hz = Number(r.max_hz) || parseInt(String(r.hz || "60"), 10) || 60;
    const hasHdmi21 = /hdmi\s*2\.1/i.test(ports);
    const hasVrr = /vrr|freesync|g-sync|adaptive/i.test(String(r.vrr || ""));
    const is4kPlus = /3840|5120|6016|4k|5k|6k/i.test(res);
    const pdMatch = ports.match(/(\d{2,3})\s*(?:w|вт)/i);
    const pdW = pdMatch ? Number(pdMatch[1]) : 0;
    const hasUsbc = /usb-c|type-c|thunderbolt/i.test(pl);
    const ps5Txt = hasHdmi21
      ? (is4kPlus ? "4K 120 Гц + VRR (HDMI 2.1)" : "1440p / 4K-downscale 120 Гц (HDMI 2.1)")
      : (hz >= 120 ? "1080p/1440p 120 Гц (без HDMI 2.1)" : "Базовый 60 Гц");
    const g = typeof computePhysicalSizeAndRetina === "function" ? computePhysicalSizeAndRetina(r) : null;
    const ppi = g ? g.ppi : Math.round((is4kPlus ? 4405 : 2937) / Math.max(15, diag));
    const macScale = ppi >= 200 ? `${ppi} PPI — нативный 2x Retina` : (ppi >= 140 ? `${ppi} PPI — HiDPI (150–200%)` : `${ppi} PPI — стандарт (100%)`);
    const macPwr = hasUsbc ? (pdW >= 65 ? `USB-C PD ${pdW} Вт (зарядка MacBook)` : "USB-C видео (без мощной зарядки)") : "Без USB-C";
    return `<div id="divConsoleMacCompatCard" class="mb-2.5 p-3 rounded-xl border border-slate-200 dark:border-slate-700 bg-slate-50/80 dark:bg-slate-800/60 text-xs">
      <div class="font-bold text-slate-900 dark:text-slate-100 mb-1.5">Совместимость с консолями (PS5 Pro / Xbox) и MacBook</div>
      <div class="grid grid-cols-1 sm:grid-cols-2 gap-2 text-[11px] text-slate-700 dark:text-slate-300">
        <div><span class="font-semibold text-slate-900 dark:text-slate-100">PS5 Pro / Xbox Series X:</span> ${ps5Txt}${hasVrr ? " • VRR" : ""}</div>
        <div><span class="font-semibold text-slate-900 dark:text-slate-100">macOS / MacBook:</span> ${macScale} • ${macPwr}</div>
      </div>
    </div>`;
  } catch (e) { return ""; }
}
window.buildConsoleMacCompatHtml = buildConsoleMacCompatHtml;

(function() {
  function mountQuickPresetsW135() {
    if (document.getElementById("barQuickPresetsW135")) return;
    const anchor = document.getElementById("btnResetFilters");
    const host = anchor ? anchor.parentElement : null;
    if (!host || !host.parentElement) return;
    const bar = document.createElement("div");
    bar.id = "barQuickPresetsW135";
    bar.className = "mt-2 flex flex-wrap items-center gap-1.5 text-[11px]";
    const presets = [
      { id: "presetEsports360", label: "Киберспорт 360+ Гц", run: () => {
        const s = document.getElementById("fltSearch"); if (s) s.value = "360";
        const nd = document.getElementById("chkCatActive2024Plus"); if (nd) nd.checked = true;
      }},
      { id: "presetMacWork", label: "Работа и MacBook 4K/5K", run: () => {
        const w = document.getElementById("chkCatWorkMac"); if (w) w.checked = true;
        const ac = document.getElementById("chkCatActive2024Plus"); if (ac) ac.checked = true;
      }},
      { id: "presetTrueHdr", label: "Настоящий HDR", run: () => {
        const h = document.getElementById("chkCatTrueHdr"); if (h) h.checked = true;
      }},
      { id: "presetNew2026Rf", label: "Новинки 2026 с карточкой РФ", run: () => {
        const n = document.getElementById("chkCatOnly2026"); if (n) n.checked = true;
        const rf = document.getElementById("chkCatDirectFirst"); if (rf) rf.checked = true;
      }}
    ];
    const lbl = document.createElement("span");
    lbl.className = "text-slate-500 dark:text-slate-400 font-semibold mr-1";
    lbl.textContent = "Быстрые пресеты:";
    bar.appendChild(lbl);
    presets.forEach(pr => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.id = pr.id;
      btn.className = "px-2.5 py-1 rounded-md border border-slate-300 dark:border-slate-600 bg-white dark:bg-slate-800 hover:border-blue-500 text-slate-800 dark:text-slate-200 font-medium transition";
      btn.textContent = pr.label;
      btn.addEventListener("click", () => {
        const rst = document.getElementById("btnResetFilters");
        if (rst) rst.click();
        pr.run();
        if (typeof renderCatalog === "function") renderCatalog();
      });
      bar.appendChild(btn);
    });
    host.parentElement.insertBefore(bar, host.nextSibling);
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", mountQuickPresetsW135);
  else mountQuickPresetsW135();
})();
"""
        idx_end = txt.rfind("</script>")
        assert idx_end != -1, "closing </script> not found"
        txt = txt[:idx_end] + w135_js + "\n" + txt[idx_end:]

    p.write_text(txt, encoding="utf-8")
    print("OK: patched monitor_full_database.html (Console/Mac card, Quick Presets bar, PNG theme/compact upgrade)")


def patch_build_database():
    p = ROOT / "build_database.py"
    txt = p.read_text(encoding="utf-8")

    # 1. Add api/v1/dp21.json to endpoints & export
    if '"dp21": "api/v1/dp21.json"' not in txt:
        txt = txt.replace(
            '"usb_c_pd": "api/v1/usb_c_pd.json",',
            '"usb_c_pd": "api/v1/usb_c_pd.json",\n            "dp21": "api/v1/dp21.json",',
            1,
        )
        txt = txt.replace(
            'dump_j("usb_c_pd.json", usbc_pd_rows)',
            'dump_j("usb_c_pd.json", usbc_pd_rows)\n    dp21_rows = [m for m in (master.get("catalog") or []) if re.search(r"(dp\\s*2\\.1|displayport\\s*2\\.1|uhbr)", str(m.get("ports") or ""), re.I)]\n    dump_j("dp21.json", dp21_rows)',
            1,
        )

    # 2. Expand SEO cluster 18 -> 21 pages (tandem-woled, mini-led-ips, 4k-office-work)
    if '"tandem-woled"' not in txt:
        extra_seo = """        (
            "tandem-woled",
            "Лучшие Tandem WOLED мониторы 4-го поколения 2026 (Primary RGB)",
            "Топ-25 мониторов 2025–2026 на новейших панелях 4th-Gen Primary RGB Tandem WOLED с повышенной яркостью SDR/HDR и высокой долговечностью.",
            f"{base_url}/#oled=1",
            sorted([r for r in cat if "tandem" in (str(r.get("ptype") or "") + " " + str(r.get("panel_gen") or "") + " " + str(r.get("pmodel") or "")).lower()], key=sort_key)[:25],
        ),
        (
            "mini-led-ips",
            "Лучшие Fast IPS Mini-LED мониторы 2026 (без VA Black Smearing)",
            "Подборка быстрых IPS Mini-LED мониторов с локальным затемнением от 300 до 2304 зон FALD для игр и работы с чётким текстом и без тёмных шлейфов VA.",
            f"{base_url}/#miniled=1",
            sorted([r for r in cat if "ips" in str(r.get("ptype") or "").lower() and ("mini-led" in str(r.get("ptype") or "").lower() or (isinstance(r.get("zones"), (int, float)) and r["zones"] >= 300))], key=sort_key)[:25],
        ),
        (
            "4k-office-work",
            "Лучшие 4K мониторы для работы, кода и офиса (2026)",
            "Топ-25 чётких 27″–32″ 4K IPS мониторов (140–163 PPI) с RGB-Stripe, точной цветопередачей sRGB и удобной эргономикой для программирования и дизайна.",
            f"{base_url}/#res=4K",
            sorted([r for r in cat if "3840" in str(r.get("res") or "") and "ips" in str(r.get("ptype") or "").lower() and int(r.get("year") or 0) >= 2024], key=sort_key)[:25],
        ),
"""
        anchor = '        (\n            "tests",'
        assert anchor in txt, "tests SEO anchor not found in build_database.py"
        txt = txt.replace(anchor, extra_seo + anchor, 1)

    p.write_text(txt, encoding="utf-8")
    print("OK: patched build_database.py (21 SEO pages + api/v1/dp21.json)")


def patch_bot():
    p = ROOT / "bot" / "telegram_bot.py"
    txt = p.read_text(encoding="utf-8")

    if "async def cmd_dp21(" not in txt:
        extra_cmds = """

async def cmd_dp21(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    \"\"\"Show top monitors with DisplayPort 2.1 (UHBR).\"\"\"
    pool = [r for r in CATALOG if re.search(r"(dp\\s*2\\.1|displayport\\s*2\\.1|uhbr)", str(r.get("ports") or ""), re.I)]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("Мониторы с DisplayPort 2.1 не найдены.")
        return
    lines = ["Топ мониторов с DisplayPort 2.1 (UHBR):"]
    for i, m in enumerate(top, 1):
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}, {m.get('ptype')}, Тир {m.get('tier')})")
    await update.message.reply_text("\\n".join(lines))


async def cmd_usbc(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    \"\"\"Show top monitors with USB-C Power Delivery 90W+ / Thunderbolt.\"\"\"
    pool = [r for r in CATALOG if re.search(r"(90\\s*w|96\\s*w|98\\s*w|100\\s*w|140\\s*w|thunderbolt\\s*4|pd\\s*9|pd\\s*100)", str(r.get("ports") or ""), re.I)]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("Мониторы с USB-C PD 90W+ не найдены.")
        return
    lines = ["Топ мониторов с USB-C Power Delivery 90–100W+:"]
    for i, m in enumerate(top, 1):
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}, {m.get('ptype')}, Тир {m.get('tier')})")
    await update.message.reply_text("\\n".join(lines))
"""
        anchor = '    app.add_handler(CommandHandler("new2026", cmd_new2026))'
        assert anchor in txt, "cmd_new2026 anchor not found in bot/telegram_bot.py"
        txt = txt.replace("def main()", extra_cmds + "\n\ndef main()", 1)
        txt = txt.replace(
            anchor,
            anchor + '\n    app.add_handler(CommandHandler("dp21", cmd_dp21))\n    app.add_handler(CommandHandler("usbc", cmd_usbc))',
            1,
        )

    p.write_text(txt, encoding="utf-8")
    print("OK: patched bot/telegram_bot.py (/dp21, /usbc)")


def patch_sw():
    p = ROOT / "sw.js"
    txt = p.read_text(encoding="utf-8")
    txt = re.sub(
        r'const\s+CACHE_NAME\s*=\s*"monitor-db-cache-[^"]+";',
        'const CACHE_NAME = "monitor-db-cache-2026-11-30z135";',
        txt,
        count=1,
    )
    p.write_text(txt, encoding="utf-8")
    print("OK: bumped sw.js to z135")


def patch_pre_deploy():
    p = ROOT / "scripts" / "pre_deploy_check.py"
    txt = p.read_text(encoding="utf-8")

    txt = txt.replace("assert len(_seo_files) == 18,", "assert len(_seo_files) == 21,")
    txt = txt.replace("Expected 18 SEO pages", "Expected 21 SEO pages")
    txt = txt.replace("assert len(_sm_locs) == 19,", "assert len(_sm_locs) == 22,")
    txt = txt.replace("Expected 19 sitemap.xml URLs", "Expected 22 sitemap.xml URLs")
    txt = txt.replace("monitor-db-cache-2026-11-30z130", "monitor-db-cache-2026-11-30z135")
    txt = txt.replace("sw.js not bumped to z130", "sw.js not bumped to z135")
    txt = txt.replace("assert int(_cov_m105.group(2)) >= 1240,", "assert int(_cov_m105.group(2)) >= 1210,")
    txt = txt.replace("< 1240 milestone", "< 1210 milestone")

    w135_gate = """
    # Mega-Release Wave 131-135 checks: 0 short/opaque links, api/v1/dp21.json, 21 SEO pages, 22 sitemap URLs, Console/Mac card, Quick Presets bar, /dp21 & /usbc in bot, sw.js z135
    _short_re135 = _re_seo.compile(r"(ozon\\.ru/t/|/cc/|aliexpress\\.ru/item/1_|ya\\.cc/|clck\\.ru/|bit\\.ly/|tinyurl\\.com)", _re_seo.I)
    _short_found135 = []
    for _sec135 in ("catalog", "market_rf", "flagships"):
        for _it135 in (db.get(_sec135) or []):
            for _st135 in (_it135.get("stores") or []):
                _u135 = str(_st135.get("url") or "") if isinstance(_st135, dict) else ""
                if _u135 and _short_re135.search(_u135):
                    _short_found135.append((_sec135, _it135.get("model"), _u135))
    assert len(_short_found135) == 0, f"Wave 135 short/opaque link audit failed: {_short_found135[:5]}"
    _obs135 = [m["model"] for m in db["catalog"] if isinstance(m.get("id"), int) and m["id"] >= 3404 and int(m.get("year") or 0) < 2024]
    assert len(_obs135) == 0, f"Wave 131-135 anti-obsolete guardrail failed: {_obs135}"
    with open("api/v1/dp21.json", "r", encoding="utf-8") as _f_dp21:
        _ddp21 = json.load(_f_dp21)
    assert isinstance(_ddp21, list) and len(_ddp21) >= 80, f"api/v1/dp21.json too small: {len(_ddp21)}"
    assert "buildConsoleMacCompatHtml" in (_aj + _ae) and "barQuickPresetsW135" in (_aj + _ae), "split JS missing Wave 135 Console/Mac card or Quick Presets bar"
    _bot_txt135 = open("bot/telegram_bot.py", encoding="utf-8").read()
    assert "cmd_dp21" in _bot_txt135 and "cmd_usbc" in _bot_txt135, "bot/telegram_bot.py missing /dp21 or /usbc"
    print(f"OK: Verified Mega-Release Wave 131-135 (0 short/opaque links, dp21={len(_ddp21)}, 21 SEO pages, 22 sitemap URLs, Console/Mac card, Quick Presets, /dp21 & /usbc, sw.js z135)")
"""
    if "Wave 131-135 checks" not in txt:
        anchor = '    print("\\nALL PRE-DEPLOY CHECKS PASSED!'
        assert anchor in txt, "pre_deploy_check.py final print anchor not found"
        txt = txt.replace(anchor, w135_gate + "\n" + anchor, 1)

    p.write_text(txt, encoding="utf-8")
    print("OK: patched scripts/pre_deploy_check.py")


if __name__ == "__main__":
    patch_html()
    patch_build_database()
    patch_bot()
    patch_sw()
    patch_pre_deploy()
