#!/usr/bin/env python3
"""Apply Wave 201-205 code updates across:
- monitor_full_database.html:
  1. Guaranteed direct store & review links on every Finder card (finder-direct-links-w205).
  2. Direct clickable store links row in Markdown comparison export (exportCompareToMarkdownW145).
  3. Per-store RF filter dropdown (#selCatStoreW205: DNS / Ситилинк / Регард / Ozon / WB).
  4. Wave 205 footer release label.
- build_database.py (api/v1/direct_rf_oled.json + 63 SEO pages / 64 sitemap URLs)
- bot/telegram_bot.py (/rf_usbc, /rf_ultrawide)
- sw.js (monitor-db-cache-2026-11-30z205)
- scripts/pre_deploy_check.py (Wave 201-205 CI gate)
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def patch_html():
    p = ROOT / "monitor_full_database.html"
    txt = p.read_text(encoding="utf-8")

    # 1. Add #selCatStoreW205 dropdown right after #chkCatDirectRfOnlyW195 label
    if 'id="selCatStoreW205"' not in txt:
        anchor_rf = '<input type="checkbox" id="chkCatDirectRfOnlyW195" class="accent-blue-600" /> Прямая ссылка РФ (<span id="spnDirectRfCountW195">0</span>)\n </label>'
        assert anchor_rf in txt, "chkCatDirectRfOnlyW195 label anchor not found"
        store_sel = (
            '\n <select id="selCatStoreW205" class="px-2 py-1 rounded-lg border border-slate-300 dark:border-slate-600 bg-white dark:bg-slate-800 text-slate-800 dark:text-slate-100 text-xs font-semibold" title="Фильтр по конкретному магазину РФ с прямой карточкой">'
            '<option value="all">Магазин: Все</option>'
            '<option value="dns-shop.ru">DNS</option>'
            '<option value="citilink.ru">Ситилинк</option>'
            '<option value="regard.ru">Регард</option>'
            '<option value="ozon.ru">Ozon</option>'
            '<option value="wildberries.ru">Wildberries</option>'
            '</select>'
        )
        txt = txt.replace(anchor_rf, anchor_rf + store_sel, 1)

    # 2. Wire storeFilterW205 in renderCatalog()
    if "storeFilterW205" not in txt:
        anchor_var = 'const onlyDirectRfW195 = (document.getElementById("chkCatDirectRfOnlyW195") || {}).checked || false;'
        assert anchor_var in txt, "onlyDirectRfW195 var anchor not found"
        txt = txt.replace(
            anchor_var,
            anchor_var + '\n const storeFilterW205 = (document.getElementById("selCatStoreW205") || {}).value || "all";',
            1,
        )
        anchor_flt = 'if (onlyDirectRfW195 && !(Array.isArray(r.stores) && r.stores.length > 0)) return false;'
        assert anchor_flt in txt, "onlyDirectRfW195 filter anchor not found"
        txt = txt.replace(
            anchor_flt,
            anchor_flt + '\n if (storeFilterW205 !== "all" && !(Array.isArray(r.stores) && r.stores.some(s => s && String(s.url || "").toLowerCase().includes(storeFilterW205)))) return false;',
            1,
        )

    # 3. Guarantee direct store links on every Finder card (#divFinderResults)
    if "finder-direct-links-w205" not in txt:
        fnd_anchor = '<div class="text-amber-900 mt-0.5 text-[11px] font-medium">HDR APL: ${r.hdr_apl}</div>'
        assert fnd_anchor in txt, "divFinderResults HDR APL anchor not found"
        fnd_links = (
            '\n ${(Array.isArray(r.stores) && r.stores.length) ? `<div class="finder-direct-links-w205 flex flex-wrap gap-1 mt-1.5">${r.stores.slice(0, 4).map(s => `<a href="${String(s.url || "").replace(/"/g, "&quot;")}" target="_blank" rel="noopener noreferrer" class="winui-store-btn px-2 py-0.5 rounded border border-slate-300 dark:border-slate-600 bg-slate-50 dark:bg-slate-800 text-[10px] font-semibold text-blue-700 dark:text-sky-300 hover:underline">${String(s.name || "Магазин").replace(/</g, "&lt;")} ↗</a>`).join("")}</div>` : ""}'
        )
        txt = txt.replace(fnd_anchor, fnd_anchor + fnd_links, 1)

    # 4. Include clickable direct store links row in Markdown comparison export
    if '["Прямые ссылки РФ",' not in txt:
        md_anchor = '["Порты", ...items.map(m => `${m.ports || "—"}`)],'
        assert md_anchor in txt, "exportCompareToMarkdownW145 ports anchor not found"
        md_links = (
            '\n      ["Прямые ссылки РФ", ...items.map(m => (Array.isArray(m.stores) && m.stores.length) ? m.stores.map(s => `[${s.name || "Магазин"}](${s.url})`).join(", ") : "—")],'
        )
        txt = txt.replace(md_anchor, md_anchor + md_links, 1)

    # 5. Update footer release label Wave 200 -> Wave 205
    txt = txt.replace("Релиз: <strong>Wave 200</strong>", "Релиз: <strong>Wave 205</strong>")

    # 6. Add Wave 205 JS module: store filter listener & reset
    if "WINUI3_W205_FINDER_LINKS_AND_STORE_FILTER" not in txt:
        w205_js = """
/* WINUI3_W205_FINDER_LINKS_AND_STORE_FILTER */
(function() {
  function initW205StoreFilter() {
    const sel = document.getElementById("selCatStoreW205");
    if (sel && !sel.dataset.w205Bound) {
      sel.dataset.w205Bound = "1";
      sel.addEventListener("change", () => {
        if (typeof renderCatalog === "function") renderCatalog();
      });
    }
    const rst = document.getElementById("btnResetFilters");
    if (rst && !rst.dataset.w205Bound) {
      rst.dataset.w205Bound = "1";
      rst.addEventListener("click", () => {
        const s = document.getElementById("selCatStoreW205");
        if (s) s.value = "all";
      });
    }
  }
  setTimeout(initW205StoreFilter, 320);
})();
"""
        idx_end = txt.rfind("</script>")
        assert idx_end != -1, "closing </script> not found"
        txt = txt[:idx_end] + w205_js + "\n" + txt[idx_end:]

    p.write_text(txt, encoding="utf-8")
    print("OK: patched monitor_full_database.html (finder-direct-links-w205, Markdown export links, #selCatStoreW205, Wave 205 footer)")


def patch_build_database():
    p = ROOT / "build_database.py"
    txt = p.read_text(encoding="utf-8")

    # 1. Add api/v1/direct_rf_oled.json
    if '"direct_rf_oled": "api/v1/direct_rf_oled.json"' not in txt:
        txt = txt.replace(
            '"direct_rf_2025_2026": "api/v1/direct_rf_2025_2026.json",',
            '"direct_rf_2025_2026": "api/v1/direct_rf_2025_2026.json",\n            "direct_rf_oled": "api/v1/direct_rf_oled.json",',
            1,
        )
        txt = txt.replace(
            'dump_j("direct_rf_2025_2026.json", direct_rf_25_26_rows)',
            'dump_j("direct_rf_2025_2026.json", direct_rf_25_26_rows)\n    direct_rf_oled_rows = [m for m in direct_rf_rows if "oled" in str(m.get("ptype") or "").lower()]\n    dump_j("direct_rf_oled.json", direct_rf_oled_rows)',
            1,
        )

    # 2. Expand SEO cluster 60 -> 63 pages (direct-rf-240hz, direct-rf-ips-black, direct-rf-kvm)
    if '"direct-rf-240hz"' not in txt:
        extra_seo = """        (
            "direct-rf-240hz",
            "Мониторы 240–540 Гц с прямыми проверенными карточками в РФ (2026)",
            "Топ-25 высокогерцовых игровых мониторов (OLED, Fast IPS, Fast TN) от 240 Гц с прямыми ссылками на карточки магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if int(r.get("max_hz") or 0) >= 240 and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-ips-black",
            "Мониторы IPS Black (2000:1–3000:1) с прямыми карточками в РФ (2026)",
            "Подборка рабочих и дизайнерских мониторов IPS Black (Dell UltraSharp, LG, HP) с повышенным контрастом и прямыми ссылками РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if "ips" in str(r.get("ptype") or "").lower() and ("ips black" in (str(r.get("ptype") or "") + " " + str(r.get("pmodel") or "") + " " + str(r.get("panel_gen") or "")).lower() or (isinstance(r.get("cr"), (int, float)) and r["cr"] >= 2000)) and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-kvm",
            "Мониторы со встроенным KVM-переключателем и прямыми карточками РФ (2026)",
            "Топ-25 мониторов с аппаратным KVM-хабом для переключения между ПК и ноутбуком и проверенными прямыми карточками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if bool(r.get("has_kvm")) and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
"""
        anchor = '        (\n            "tests",'
        assert anchor in txt, "tests SEO anchor not found in build_database.py"
        txt = txt.replace(anchor, extra_seo + anchor, 1)

    p.write_text(txt, encoding="utf-8")
    print("OK: patched build_database.py (63 SEO pages + api/v1/direct_rf_oled.json)")


def patch_bot():
    p = ROOT / "bot" / "telegram_bot.py"
    txt = p.read_text(encoding="utf-8")

    if "async def cmd_rf_usbc(" not in txt:
        extra_cmds = """

async def cmd_rf_usbc(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    \"\"\"Show top USB-C / Thunderbolt monitors with verified direct RF store links.\"\"\"
    pool = [
        r for r in CATALOG
        if int(r.get("year") or 0) >= 2024
        and re.search(r"(usb-c|type-c|thunderbolt)", str(r.get("ports") or ""), re.I)
        and isinstance(r.get("stores"), list)
        and len(r.get("stores")) > 0
    ]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("USB-C мониторы с прямыми ссылками РФ не найдены.")
        return
    lines = ["Топ мониторов с USB-C / Thunderbolt и прямыми карточками РФ:"]
    for i, m in enumerate(top, 1):
        st = m["stores"][0]
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}) — {st.get('name')}: {st.get('url')}")
    await update.message.reply_text("\\n".join(lines))


async def cmd_rf_ultrawide(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    \"\"\"Show top Ultrawide (21:9 / 32:9) monitors with verified direct RF store links.\"\"\"
    pool = [
        r for r in CATALOG
        if ("3440" in str(r.get("res") or "") or "5120" in str(r.get("res") or ""))
        and isinstance(r.get("stores"), list)
        and len(r.get("stores")) > 0
    ]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("Ultrawide-мониторы с прямыми ссылками РФ не найдены.")
        return
    lines = ["Топ Ultrawide-мониторов с прямыми карточками РФ:"]
    for i, m in enumerate(top, 1):
        st = m["stores"][0]
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}) — {st.get('name')}: {st.get('url')}")
    await update.message.reply_text("\\n".join(lines))
"""
        anchor = '    app.add_handler(CommandHandler("rf_qhd", cmd_rf_qhd))'
        assert anchor in txt, "cmd_rf_qhd anchor not found in bot/telegram_bot.py"
        txt = txt.replace("def main()", extra_cmds + "\n\ndef main()", 1)
        txt = txt.replace(
            anchor,
            anchor + '\n    app.add_handler(CommandHandler("rf_usbc", cmd_rf_usbc))\n    app.add_handler(CommandHandler("rf_ultrawide", cmd_rf_ultrawide))',
            1,
        )

    p.write_text(txt, encoding="utf-8")
    print("OK: patched bot/telegram_bot.py (/rf_usbc, /rf_ultrawide)")


def patch_sw():
    p = ROOT / "sw.js"
    txt = p.read_text(encoding="utf-8")
    txt = re.sub(
        r'const\s+CACHE_NAME\s*=\s*"monitor-db-cache-[^"]+";',
        'const CACHE_NAME = "monitor-db-cache-2026-11-30z205";',
        txt,
        count=1,
    )
    p.write_text(txt, encoding="utf-8")
    print("OK: bumped sw.js to z205")


def patch_pre_deploy():
    p = ROOT / "scripts" / "pre_deploy_check.py"
    txt = p.read_text(encoding="utf-8")

    txt = txt.replace("assert len(_seo_files) == 60,", "assert len(_seo_files) == 63,")
    txt = txt.replace("Expected 60 SEO pages", "Expected 63 SEO pages")
    txt = txt.replace("assert len(_sm_locs) == 61,", "assert len(_sm_locs) == 64,")
    txt = txt.replace("Expected 61 sitemap.xml URLs", "Expected 64 sitemap.xml URLs")
    txt = txt.replace("monitor-db-cache-2026-11-30z200", "monitor-db-cache-2026-11-30z205")
    txt = txt.replace("sw.js not bumped to z200", "sw.js not bumped to z205")

    w205_gate = """
    # Mega-Release Wave 201-205 checks: api/v1/direct_rf_oled.json, 63 SEO pages, 64 sitemap URLs, Finder direct links, Markdown export links, Per-store RF filter (#selCatStoreW205), /rf_usbc & /rf_ultrawide, sw.js z205
    with open("api/v1/direct_rf_oled.json", "r", encoding="utf-8") as _f_drfo:
        _ddrfo = json.load(_f_drfo)
    assert isinstance(_ddrfo, list) and len(_ddrfo) >= 150, f"api/v1/direct_rf_oled.json too small: {len(_ddrfo)}"
    for _tok205 in ("WINUI3_W205_FINDER_LINKS_AND_STORE_FILTER", "finder-direct-links-w205", "selCatStoreW205", "Прямые ссылки РФ"):
        assert _tok205 in (_aj + _ae), f"split JS missing Wave 205 token {_tok205}"
    _bot_txt205 = open("bot/telegram_bot.py", encoding="utf-8").read()
    assert "cmd_rf_usbc" in _bot_txt205 and "cmd_rf_ultrawide" in _bot_txt205, "bot/telegram_bot.py missing /rf_usbc or /rf_ultrawide"
    print(f"OK: Verified Mega-Release Wave 201-205 (direct_rf_oled={len(_ddrfo)}, 63 SEO pages, 64 sitemap URLs, Finder direct links, Markdown links, Per-store filter, /rf_usbc & /rf_ultrawide, sw.js z205)")
"""
    if "Wave 201-205 checks" not in txt:
        anchor = '    print("\\nALL PRE-DEPLOY CHECKS PASSED!'
        assert anchor in txt, "pre_deploy_check.py final print anchor not found"
        txt = txt.replace(anchor, w205_gate + "\n" + anchor, 1)

    p.write_text(txt, encoding="utf-8")
    print("OK: patched scripts/pre_deploy_check.py")


if __name__ == "__main__":
    patch_html()
    patch_build_database()
    patch_bot()
    patch_sw()
    patch_pre_deploy()
