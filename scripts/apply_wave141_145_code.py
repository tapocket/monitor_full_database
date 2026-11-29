#!/usr/bin/env python3
"""Apply Wave 141-145 code updates across HTML, build_database.py, telegram_bot.py, sw.js, and pre_deploy_check.py."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def patch_html():
    p = ROOT / "monitor_full_database.html"
    txt = p.read_text(encoding="utf-8")

    # 1. Inject buildSimilar2025PlusHtml(r) in #mdlDetail right after buildConsoleMacCompatHtml(r)
    if "buildSimilar2025PlusHtml(r)" not in txt:
        anchor_sim = "(typeof buildConsoleMacCompatHtml === 'function' ? buildConsoleMacCompatHtml(r) : '') +"
        assert anchor_sim in txt, "buildConsoleMacCompatHtml anchor not found"
        txt = txt.replace(
            anchor_sim,
            anchor_sim + " (typeof buildSimilar2025PlusHtml === 'function' ? buildSimilar2025PlusHtml(r) : '') +",
        )

    # 2. Add btnExportCompareMdW145 & btnExportCompareCsvW145 right after btnExportComparePng
    if 'id="btnExportCompareMdW145"' not in txt:
        pat_png = re.compile(r'(<button[^>]*id="btnExportComparePng"[^>]*>[^<]*</button>)')
        m_p = pat_png.search(txt)
        assert m_p, "btnExportComparePng button not found"
        extra_btns = (
            '<button type="button" id="btnExportCompareMdW145" class="px-2.5 py-1 rounded-md text-xs font-semibold border border-slate-300 dark:border-slate-600 bg-white dark:bg-slate-800 text-slate-800 dark:text-slate-100 hover:border-blue-500 transition" title="Скопировать сравнение Markdown-таблицей">Markdown</button>'
            '<button type="button" id="btnExportCompareCsvW145" class="px-2.5 py-1 rounded-md text-xs font-semibold border border-slate-300 dark:border-slate-600 bg-white dark:bg-slate-800 text-slate-800 dark:text-slate-100 hover:border-blue-500 transition" title="Скачать сравнение в CSV">CSV</button>'
        )
        txt = txt[: m_p.end()] + extra_btns + txt[m_p.end() :]

    # 3. Add Wave 145 JS module: buildSimilar2025PlusHtml, Markdown/CSV compare export, and URL hash sync for coat & oledgen
    if "WINUI3_W145_COMPARE_AND_SIMILAR" not in txt:
        w145_js = """
/* WINUI3_W145_COMPARE_AND_SIMILAR */
function buildSimilar2025PlusHtml(r) {
  try {
    if (!r || typeof DB === "undefined" || !Array.isArray(DB.catalog)) return "";
    const diag = Number(r.diag) || 27;
    const resTag = /3840|4k/i.test(String(r.res || "")) ? "4k" : (/3440|5120|uwqhd/i.test(String(r.res || "")) ? "uw" : (/2560|qhd/i.test(String(r.res || "")) ? "qhd" : "fhd"));
    const isOled = /oled/i.test(String(r.ptype || ""));
    const isMini = /mini-led|miniled/i.test(String(r.ptype || "")) || (Number(r.zones) >= 300 && !isOled);
    const pool = DB.catalog.filter(x => {
      if (!x || x.id === r.id || Number(x.year || 0) < 2025) return false;
      if (Math.abs((Number(x.diag) || 0) - diag) > 1.5) return false;
      const xr = String(x.res || "");
      const xTag = /3840|4k/i.test(xr) ? "4k" : (/3440|5120|uwqhd/i.test(xr) ? "uw" : (/2560|qhd/i.test(xr) ? "qhd" : "fhd"));
      if (xTag !== resTag) return false;
      const xOled = /oled/i.test(String(x.ptype || ""));
      const xMini = /mini-led|miniled/i.test(String(x.ptype || "")) || (Number(x.zones) >= 300 && !xOled);
      if (isOled) return xOled;
      if (isMini) return xMini;
      return !xOled;
    }).slice(0, 4);
    if (!pool.length) return "";
    const btns = pool.map(x => `<button type="button" data-open-sim-id="${x.id}" class="px-2 py-1 rounded-md border border-slate-300 dark:border-slate-600 bg-white dark:bg-slate-900 hover:border-blue-500 text-left text-[11px] transition"><div class="font-semibold text-slate-900 dark:text-slate-100">${x.model}</div><div class="text-[10px] text-slate-500 dark:text-slate-400">${x.year} • ${x.hz} • ${x.ptype}</div></button>`).join("");
    return `<div id="divSimilar2025PlusCard" class="mb-2.5 p-3 rounded-xl border border-slate-200 dark:border-slate-700 bg-slate-50/80 dark:bg-slate-800/60 text-xs"><div class="font-bold text-slate-900 dark:text-slate-100 mb-1.5">Похожие модели 2025–2026 (тот же размер и класс матрицы)</div><div class="grid grid-cols-1 sm:grid-cols-2 gap-1.5">${btns}</div></div>`;
  } catch (e) { return ""; }
}
window.buildSimilar2025PlusHtml = buildSimilar2025PlusHtml;

(function() {
  function getCompareModelsW145() {
    if (typeof compareIds === "undefined" || typeof DB === "undefined") return [];
    return Array.from(compareIds).map(id => DB.catalog.find(x => x.id === id)).filter(Boolean).slice(0, 4);
  }

  function exportCompareToMarkdownW145() {
    const items = getCompareModelsW145();
    if (!items.length) return "";
    const rows = [
      ["Параметр", ...items.map(m => m.model)],
      ["---", ...items.map(() => "---")],
      ["Год / Тир", ...items.map(m => `${m.year || "—"} / ${m.tier || "—"}`)],
      ["Экран", ...items.map(m => `${m.diag}″ ${m.res || ""}`)],
      ["Частота", ...items.map(m => `${m.hz || "—"}`)],
      ["Матрица", ...items.map(m => `${m.ptype || "—"}`)],
      ["Покрытие", ...items.map(m => `${m.coat || "—"}`)],
      ["HDR / Контраст", ...items.map(m => `${m.hdr || "—"} нит / ${m.cr >= 100000 ? "∞:1" : (m.cr || "—") + ":1"}`)],
      ["Порты", ...items.map(m => `${m.ports || "—"}`)],
    ];
    return rows.map(r => "| " + r.join(" | ") + " |").join("\\n");
  }

  function exportCompareToCsvW145() {
    const items = getCompareModelsW145();
    if (!items.length) return;
    const esc = v => '"' + String(v || "").replace(/"/g, '""') + '"';
    const hdr = ["Параметр", ...items.map(m => m.model)];
    const body = [
      ["Год / Тир", ...items.map(m => `${m.year || ""} / ${m.tier || ""}`)],
      ["Экран", ...items.map(m => `${m.diag}" ${m.res || ""}`)],
      ["Частота", ...items.map(m => m.hz || "")],
      ["Матрица", ...items.map(m => m.ptype || "")],
      ["Покрытие", ...items.map(m => m.coat || "")],
      ["HDR", ...items.map(m => m.hdr || "")],
      ["Порты", ...items.map(m => m.ports || "")],
    ];
    const csv = "\\uFEFF" + [hdr, ...body].map(r => r.map(esc).join(",")).join("\\n");
    const blob = new Blob([csv], { type: "text/csv;charset=utf-8;" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "monitor_compare.csv";
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 1500);
  }

  document.addEventListener("click", ev => {
    const t = ev.target && ev.target.closest ? ev.target : null;
    if (!t) return;
    const simBtn = t.closest("[data-open-sim-id]");
    if (simBtn && typeof openModelModal === "function") {
      const id = Number(simBtn.getAttribute("data-open-sim-id"));
      if (id) openModelModal(id);
      return;
    }
    const mdBtn = t.closest("#btnExportCompareMdW145");
    if (mdBtn) {
      const md = exportCompareToMarkdownW145();
      if (md && navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(md).then(() => {
          const prev = mdBtn.textContent;
          mdBtn.textContent = "Скопировано";
          setTimeout(() => { mdBtn.textContent = prev; }, 1600);
        }).catch(() => {});
      }
      return;
    }
    if (t.closest("#btnExportCompareCsvW145")) {
      exportCompareToCsvW145();
    }
  });

  // URL hash sync for selCatCoatingW140 & selCatOledGenW140
  function bindW145HashSync() {
    const selCoat = document.getElementById("selCatCoatingW140");
    const selGen = document.getElementById("selCatOledGenW140");
    if (!selCoat || !selGen) return;
    try {
      const params = new URLSearchParams(window.location.hash.replace(/^#/, ""));
      let changed = false;
      if (params.get("coat") && selCoat.value !== params.get("coat")) { selCoat.value = params.get("coat"); changed = true; }
      if (params.get("oledgen") && selGen.value !== params.get("oledgen")) { selGen.value = params.get("oledgen"); changed = true; }
      if (changed && typeof renderCatalog === "function") renderCatalog();
    } catch (e) {}
    const writeHash = () => {
      try {
        const params = new URLSearchParams(window.location.hash.replace(/^#/, ""));
        if (selCoat.value && selCoat.value !== "all") params.set("coat", selCoat.value); else params.delete("coat");
        if (selGen.value && selGen.value !== "all") params.set("oledgen", selGen.value); else params.delete("oledgen");
        const s = params.toString();
        history.replaceState(null, "", s ? "#" + s : window.location.pathname + window.location.search);
      } catch (e) {}
    };
    selCoat.addEventListener("change", writeHash);
    selGen.addEventListener("change", writeHash);
  }
  setTimeout(bindW145HashSync, 80);
})();
"""
        idx_end = txt.rfind("</script>")
        assert idx_end != -1, "closing </script> not found"
        txt = txt[:idx_end] + w145_js + "\n" + txt[idx_end:]

    p.write_text(txt, encoding="utf-8")
    print("OK: patched monitor_full_database.html (Similar 2025-2026 card, Compare Markdown/CSV export, #coat/#oledgen hash sync)")


def patch_build_database():
    p = ROOT / "build_database.py"
    txt = p.read_text(encoding="utf-8")

    # 1. Add api/v1/glossy_oled.json
    if '"glossy_oled": "api/v1/glossy_oled.json"' not in txt:
        txt = txt.replace(
            '"tandem_oled": "api/v1/tandem_oled.json",',
            '"tandem_oled": "api/v1/tandem_oled.json",\n            "glossy_oled": "api/v1/glossy_oled.json",',
            1,
        )
        txt = txt.replace(
            'dump_j("tandem_oled.json", tandem_rows)',
            'dump_j("tandem_oled.json", tandem_rows)\n    glossy_oled_rows = [m for m in (master.get("catalog") or []) if "oled" in str(m.get("ptype") or "").lower() and re.search(r"(gloss|глян|semi-gloss|trueblack|blackshield)", str(m.get("coat") or ""), re.I)]\n    dump_j("glossy_oled.json", glossy_oled_rows)',
            1,
        )

    # 2. Expand SEO cluster 24 -> 27 pages (qd-oled-gen4, mini-led-va, white-monitors)
    if '"qd-oled-gen4"' not in txt:
        extra_seo = """        (
            "qd-oled-gen4",
            "Лучшие QD-OLED мониторы 3-го и 4-го поколения 2026 (240–500 Гц)",
            "Топ-25 QD-OLED мониторов Samsung Display Gen 3/4 (27″ 4K 166 PPI, 32″ 4K 240 Гц, 27″ QHD 360–500 Гц) с прямыми карточками и обзорами.",
            f"{base_url}/#oledgen=qdoled_gen34",
            sorted([r for r in cat if "qd-oled" in str(r.get("ptype") or "").lower() and int(r.get("year") or 0) >= 2024], key=sort_key)[:25],
        ),
        (
            "mini-led-va",
            "Лучшие Fast VA и HVA Mini-LED мониторы 2026 (контраст 4000:1 + FALD)",
            "Подборка Mini-LED мониторов на быстрых VA/HVA матрицах с высоким нативным контрастом и минимальными ореолами в тёмных сценах HDR.",
            f"{base_url}/#miniled=1",
            sorted([r for r in cat if "va" in str(r.get("ptype") or "").lower() and ("mini-led" in str(r.get("ptype") or "").lower() or (isinstance(r.get("zones"), (int, float)) and r["zones"] >= 300))], key=sort_key)[:25],
        ),
        (
            "white-monitors",
            "Лучшие белые мониторы 2024–2026 (OLED, Mini-LED, IPS для белых сетапов)",
            "Топ-25 белых и серебристых игровых и рабочих мониторов 2024–2026 годов (4K, QHD, Ultrawide) с прямыми карточками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if int(r.get("year") or 0) >= 2024 and re.search(r"(white|ice|белы|серебр|-w\\b|qrfw|urxw|sa-w|wp-w|s2725qc)", (str(r.get("model") or "") + " " + str(r.get("comm") or "")), re.I)], key=sort_key)[:25],
        ),
"""
        anchor = '        (\n            "tests",'
        assert anchor in txt, "tests SEO anchor not found in build_database.py"
        txt = txt.replace(anchor, extra_seo + anchor, 1)

    p.write_text(txt, encoding="utf-8")
    print("OK: patched build_database.py (27 SEO pages + api/v1/glossy_oled.json)")


def patch_bot():
    p = ROOT / "bot" / "telegram_bot.py"
    txt = p.read_text(encoding="utf-8")

    if "async def cmd_glossy(" not in txt:
        extra_cmds = """

async def cmd_glossy(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    \"\"\"Show top glossy / semi-glossy OLED monitors.\"\"\"
    pool = [
        r for r in CATALOG
        if "oled" in str(r.get("ptype") or "").lower()
        and re.search(r"(gloss|глян|semi-gloss|trueblack|blackshield)", str(r.get("coat") or ""), re.I)
    ]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("Глянцевые OLED-мониторы не найдены.")
        return
    lines = ["Топ глянцевых / полуглянцевых OLED-мониторов:"]
    for i, m in enumerate(top, 1):
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}, Тир {m.get('tier')})")
    await update.message.reply_text("\\n".join(lines))


async def cmd_white(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    \"\"\"Show top white/silver monitors 2024-2026.\"\"\"
    pool = [
        r for r in CATALOG
        if int(r.get("year") or 0) >= 2024
        and re.search(r"(white|ice|белы|серебр|-w\\b|qrfw|urxw|sa-w|wp-w|s2725qc)", (str(r.get("model") or "") + " " + str(r.get("comm") or "")), re.I)
    ]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("Белые мониторы 2024–2026 не найдены.")
        return
    lines = ["Топ белых / серебристых мониторов 2024–2026:"]
    for i, m in enumerate(top, 1):
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}, {m.get('ptype')}, Тир {m.get('tier')})")
    await update.message.reply_text("\\n".join(lines))
"""
        anchor = '    app.add_handler(CommandHandler("mac", cmd_mac))'
        assert anchor in txt, "cmd_mac anchor not found in bot/telegram_bot.py"
        txt = txt.replace("def main()", extra_cmds + "\n\ndef main()", 1)
        txt = txt.replace(
            anchor,
            anchor + '\n    app.add_handler(CommandHandler("glossy", cmd_glossy))\n    app.add_handler(CommandHandler("white", cmd_white))',
            1,
        )

    p.write_text(txt, encoding="utf-8")
    print("OK: patched bot/telegram_bot.py (/glossy, /white)")


def patch_sw():
    p = ROOT / "sw.js"
    txt = p.read_text(encoding="utf-8")
    txt = re.sub(
        r'const\s+CACHE_NAME\s*=\s*"monitor-db-cache-[^"]+";',
        'const CACHE_NAME = "monitor-db-cache-2026-11-30z145";',
        txt,
        count=1,
    )
    p.write_text(txt, encoding="utf-8")
    print("OK: bumped sw.js to z145")


def patch_pre_deploy():
    p = ROOT / "scripts" / "pre_deploy_check.py"
    txt = p.read_text(encoding="utf-8")

    txt = txt.replace("assert len(_seo_files) == 24,", "assert len(_seo_files) == 27,")
    txt = txt.replace("Expected 24 SEO pages", "Expected 27 SEO pages")
    txt = txt.replace("assert len(_sm_locs) == 25,", "assert len(_sm_locs) == 28,")
    txt = txt.replace("Expected 25 sitemap.xml URLs", "Expected 28 sitemap.xml URLs")
    txt = txt.replace("monitor-db-cache-2026-11-30z140", "monitor-db-cache-2026-11-30z145")
    txt = txt.replace("sw.js not bumped to z140", "sw.js not bumped to z145")

    w145_gate = """
    # Mega-Release Wave 141-145 checks: Innocn C27Q1 present, 0 empty coat/subp/pmodel on 2024-2026, api/v1/glossy_oled.json, 27 SEO pages, 28 sitemap URLs, Similar 2025-2026 card, Compare MD/CSV, /glossy & /white, sw.js z145
    _c27q1 = [m for m in db["catalog"] if str(m.get("model") or "").strip().lower() == "innocn c27q1"]
    assert len(_c27q1) == 1 and int(_c27q1[0].get("hand") or 0) == 0, "Wave 145: Innocn C27Q1 missing or non-zero price"
    assert any("6170304104" in str(s.get("url") or "") and "?sh=" not in str(s.get("url") or "") for s in (_c27q1[0].get("stores") or [])), "Wave 145: Innocn C27Q1 missing clean canonical Ozon URL"
    _empty_tech145 = sum(1 for m in db["catalog"] if int(m.get("year") or 0) >= 2024 and (not str(m.get("coat") or "").strip() or not str(m.get("subp") or "").strip() or not str(m.get("pmodel") or "").strip()))
    assert _empty_tech145 == 0, f"Wave 145: found {_empty_tech145} 2024-2026 models with empty coat/subp/pmodel"
    with open("api/v1/glossy_oled.json", "r", encoding="utf-8") as _f_go:
        _dgo = json.load(_f_go)
    assert isinstance(_dgo, list) and len(_dgo) >= 40, f"api/v1/glossy_oled.json too small: {len(_dgo)}"
    for _tok145 in ("buildSimilar2025PlusHtml", "btnExportCompareMdW145", "btnExportCompareCsvW145", "WINUI3_W145_COMPARE_AND_SIMILAR"):
        assert _tok145 in (_aj + _ae), f"split JS missing Wave 145 token {_tok145}"
    _bot_txt145 = open("bot/telegram_bot.py", encoding="utf-8").read()
    assert "cmd_glossy" in _bot_txt145 and "cmd_white" in _bot_txt145, "bot/telegram_bot.py missing /glossy or /white"
    print(f"OK: Verified Mega-Release Wave 141-145 (Innocn C27Q1 OK, 0 empty 2024-2026 tech fields, glossy_oled={len(_dgo)}, 27 SEO pages, 28 sitemap URLs, Similar 2025-2026, Compare MD/CSV, /glossy & /white, sw.js z145)")
"""
    if "Wave 141-145 checks" not in txt:
        anchor = '    print("\\nALL PRE-DEPLOY CHECKS PASSED!'
        assert anchor in txt, "pre_deploy_check.py final print anchor not found"
        txt = txt.replace(anchor, w145_gate + "\n" + anchor, 1)

    p.write_text(txt, encoding="utf-8")
    print("OK: patched scripts/pre_deploy_check.py")


if __name__ == "__main__":
    patch_html()
    patch_build_database()
    patch_bot()
    patch_sw()
    patch_pre_deploy()
