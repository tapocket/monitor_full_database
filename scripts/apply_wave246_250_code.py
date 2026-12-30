#!/usr/bin/env python3
"""Apply Jubilee Mega-Release Wave 246-250 code updates across:
- monitor_full_database.html:
  1. Add "Магазины РФ (больше ссылок ↓)" option (stores_desc) to #selCatalogSort and sort logic.
  2. Add "OLED + РФ" filter checkbox (#chkCatOledDirectRfW250 + #spnOledDirectRfCntW250) in Catalog.
  3. Update footer release label Wave 245 -> Wave 250 + marker WINUI3_W250_STORES_SORT_OLED_RF_JUBILEE.
- build_database.py:
  1. api/v1/direct_rf_ultrawide.json.
  2. Expand SEO cluster 87 -> 90 pages (direct-rf-ultrawide-34, direct-rf-180hz-qhd, direct-rf-usbc-90w; 91 sitemap URLs).
- bot/telegram_bot.py (/rf_180qhd, /rf_usbc90).
- sw.js (monitor-db-cache-2026-11-30z250).
- scripts/pre_deploy_check.py (Jubilee Wave 246-250 CI gate).
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def patch_html():
    p = ROOT / "monitor_full_database.html"
    txt = p.read_text(encoding="utf-8")

    # 1. Add stores_desc option to #selCatalogSort
    if 'value="stores_desc"' not in txt:
        sort_opt_anchor = '<option value="direct_rf_first">Сначала с прямой карточкой РФ (DNS / Ситилинк / Ozon)</option>'
        assert sort_opt_anchor in txt, "direct_rf_first option anchor not found"
        txt = txt.replace(
            sort_opt_anchor,
            sort_opt_anchor + '\n <option value="stores_desc">Магазины РФ (больше ссылок ↓)</option>',
            1,
        )

    # Wire stores_desc sorting right after _directRfFirst sort
    if '_selSortVal === "stores_desc"' not in txt:
        sort_logic_anchor = 'filtered.sort((a, b) => (_hasDirect(b) ? 1 : 0) - (_hasDirect(a) ? 1 : 0));\n }'
        assert sort_logic_anchor in txt, "directRfFirst sort logic anchor not found"
        txt = txt.replace(
            sort_logic_anchor,
            sort_logic_anchor + '\n if (_selSortVal === "stores_desc") {\n filtered.sort((a, b) => ((Array.isArray(b.stores) ? b.stores.length : 0) - (Array.isArray(a.stores) ? a.stores.length : 0)));\n }',
            1,
        )

    # 2. Add #chkCatOledDirectRfW250 right after #chkCatNew2526DirectRfW245 label
    if "chkCatOledDirectRfW250" not in txt:
        lbl_anchor = 'Новинки 25–26 + РФ (<span id="spnNew2526DirectRfCntW245">0</span>)</label>'
        assert lbl_anchor in txt, "chkCatNew2526DirectRfW245 closing label not found"
        ctrl_w250 = (
            lbl_anchor
            + '\n <label class="inline-flex items-center gap-1.5 font-semibold text-slate-800 dark:text-slate-200 bg-slate-100 dark:bg-slate-800 border border-slate-300 dark:border-slate-600 px-2.5 py-1 rounded-lg cursor-pointer text-xs" title="Показать только OLED / QD-OLED / WOLED мониторы с прямыми карточками магазинов РФ">'
            '<input type="checkbox" id="chkCatOledDirectRfW250" class="accent-blue-600" /> OLED + РФ (<span id="spnOledDirectRfCntW250">0</span>)'
            '</label>'
        )
        txt = txt.replace(lbl_anchor, ctrl_w250, 1)

    # Wire #chkCatOledDirectRfW250 into renderCatalog filter
    if "onlyOledDirectRfW250" not in txt:
        var_anchor = 'const onlyNew2526DirectRfW245 = (document.getElementById("chkCatNew2526DirectRfW245") || {}).checked || false;'
        assert var_anchor in txt, "onlyNew2526DirectRfW245 var anchor not found"
        txt = txt.replace(
            var_anchor,
            var_anchor + '\n const onlyOledDirectRfW250 = (document.getElementById("chkCatOledDirectRfW250") || {}).checked || false;',
            1,
        )
        pred_anchor = 'if (onlyNew2526DirectRfW245 && !(Number(r.year || 0) >= 2025 && Array.isArray(r.stores) && r.stores.length > 0)) return false;'
        assert pred_anchor in txt, "onlyNew2526DirectRfW245 predicate anchor not found"
        txt = txt.replace(
            pred_anchor,
            pred_anchor + '\n if (onlyOledDirectRfW250 && !(/oled/i.test(String(r.ptype || "") + " " + String(r.panel || "")) && Array.isArray(r.stores) && r.stores.length > 0)) return false;',
            1,
        )

    # 3. Add JS initializer for #chkCatOledDirectRfW250
    if "WINUI3_W250_STORES_SORT_OLED_RF_JUBILEE" not in txt:
        hook_anchor = 'setTimeout(initW245Enhancements, 420);'
        assert hook_anchor in txt, "initW245Enhancements timeout anchor not found"
        w250_js = """
  /* WINUI3_W250_STORES_SORT_OLED_RF_JUBILEE */
  function initW250Enhancements() {
    try {
      if (typeof DB !== "undefined" && Array.isArray(DB.catalog)) {
        const oledRfCnt = DB.catalog.filter(m => /oled/i.test(String(m.ptype || "") + " " + String(m.panel || "")) && Array.isArray(m.stores) && m.stores.length > 0).length;
        const spn = document.getElementById("spnOledDirectRfCntW250");
        if (spn) spn.textContent = oledRfCnt;
      }
      const chk = document.getElementById("chkCatOledDirectRfW250");
      if (chk && !chk.dataset.w250Bound) {
        chk.dataset.w250Bound = "1";
        chk.addEventListener("change", () => { if (typeof renderCatalog === "function") renderCatalog(); });
      }
      const rst = document.getElementById("btnResetFilters");
      if (rst && !rst.dataset.w250Reset) {
        rst.dataset.w250Reset = "1";
        rst.addEventListener("click", () => {
          const c = document.getElementById("chkCatOledDirectRfW250");
          if (c) c.checked = false;
        });
      }
    } catch (e) {}
  }
  setTimeout(initW250Enhancements, 440);
"""
        txt = txt.replace(hook_anchor, hook_anchor + w250_js, 1)

    # 4. Update footer release label Wave 245 -> Wave 250
    txt = txt.replace("Релиз: <strong>Wave 245</strong>", "Релиз: <strong>Wave 250</strong>")

    p.write_text(txt, encoding="utf-8")
    print("OK: patched monitor_full_database.html (stores_desc sort, OLED+RF filter, Jubilee Wave 250)")


def patch_build_database():
    p = ROOT / "build_database.py"
    txt = p.read_text(encoding="utf-8")

    # 1. Add api/v1/direct_rf_ultrawide.json
    if '"direct_rf_ultrawide": "api/v1/direct_rf_ultrawide.json"' not in txt:
        txt = txt.replace(
            '"direct_rf_speakers": "api/v1/direct_rf_speakers.json",',
            '"direct_rf_speakers": "api/v1/direct_rf_speakers.json",\n            "direct_rf_ultrawide": "api/v1/direct_rf_ultrawide.json",',
            1,
        )
        txt = txt.replace(
            'dump_j("direct_rf_speakers.json", direct_rf_speakers_rows)',
            'dump_j("direct_rf_speakers.json", direct_rf_speakers_rows)\n    direct_rf_ultrawide_rows = [m for m in direct_rf_rows if any(x in str(m.get("res") or "").lower() for x in ("3440", "3840x1600", "5120x1440", "5120x2160", "2560x1080"))]\n    dump_j("direct_rf_ultrawide.json", direct_rf_ultrawide_rows)',
            1,
        )

    # 2. Expand SEO cluster 87 -> 90 pages (direct-rf-ultrawide-34, direct-rf-180hz-qhd, direct-rf-usbc-90w)
    if '"direct-rf-ultrawide-34"' not in txt:
        extra_seo = """        (
            "direct-rf-ultrawide-34",
            "Ультраширокие мониторы 21:9 и 32:9 (34″–49″) с прямыми карточками РФ (2026)",
            "Топ-25 ультрашироких мониторов UWQHD и DQHD для многозадачности, монтажа и игр с проверенными прямыми ссылками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if any(x in str(r.get("res") or "").lower() for x in ("3440", "3840x1600", "5120x1440", "5120x2160", "2560x1080")) and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-180hz-qhd",
            "Игровые QHD мониторы 180–500 Гц (2560×1440) с прямыми карточками РФ (2026)",
            "Топ-25 быстрых QHD мониторов от 180 Гц (IPS, Mini-LED, OLED) с проверенными прямыми ссылками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if "2560" in str(r.get("res") or "") and int(r.get("max_hz") or 0) >= 180 and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-usbc-90w",
            "Мониторы с USB-C Power Delivery 90–140 Вт и прямыми карточками РФ (2026)",
            "Топ-25 мониторов с мощной зарядкой ноутбука по одному кабелю USB-C (90W–140W) и проверенными прямыми ссылками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if re.search(r'(?:90|95|96|98|100|120|140)\\s*w', str(r.get("ports") or ""), re.I) and re.search(r'usb-c|type-c|thunderbolt', str(r.get("ports") or ""), re.I) and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
"""
        anchor = '        (\n            "tests",'
        assert anchor in txt, "tests SEO anchor not found in build_database.py"
        txt = txt.replace(anchor, extra_seo + anchor, 1)

    p.write_text(txt, encoding="utf-8")
    print("OK: patched build_database.py (90 SEO pages + api/v1/direct_rf_ultrawide.json)")


def patch_bot():
    p = ROOT / "bot" / "telegram_bot.py"
    txt = p.read_text(encoding="utf-8")

    if "async def cmd_rf_180qhd(" not in txt:
        extra_cmds = """

async def cmd_rf_180qhd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    \"\"\"Show top 180Hz+ QHD monitors with verified direct RF store links.\"\"\"
    pool = [
        r for r in CATALOG
        if "2560" in str(r.get("res") or "")
        and int(r.get("max_hz") or 0) >= 180
        and isinstance(r.get("stores"), list)
        and len(r.get("stores")) > 0
    ]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("max_hz") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("Игровые QHD 180+ Гц мониторы с прямыми ссылками РФ не найдены.")
        return
    lines = ["Топ QHD 180+ Гц мониторов с прямыми карточками РФ:"]
    for i, m in enumerate(top, 1):
        st = m["stores"][0]
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}) — {st.get('name')}: {st.get('url')}")
    await update.message.reply_text("\\n".join(lines))


async def cmd_rf_usbc90(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    \"\"\"Show top monitors with USB-C PD 90W+ and verified direct RF store links.\"\"\"
    pool = [
        r for r in CATALOG
        if re.search(r'(?:90|95|96|98|100|120|140)\\s*w', str(r.get("ports") or ""), re.I)
        and re.search(r'usb-c|type-c|thunderbolt', str(r.get("ports") or ""), re.I)
        and isinstance(r.get("stores"), list)
        and len(r.get("stores")) > 0
    ]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("Мониторы с USB-C PD 90+ Вт и прямыми ссылками РФ не найдены.")
        return
    lines = ["Топ мониторов с USB-C PD 90+ Вт и прямыми карточками РФ:"]
    for i, m in enumerate(top, 1):
        st = m["stores"][0]
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}) — {st.get('name')}: {st.get('url')}")
    await update.message.reply_text("\\n".join(lines))
"""
        anchor = '    app.add_handler(CommandHandler("rf_speakers", cmd_rf_speakers))'
        assert anchor in txt, "cmd_rf_speakers anchor not found in bot/telegram_bot.py"
        txt = txt.replace("def main()", extra_cmds + "\n\ndef main()", 1)
        txt = txt.replace(
            anchor,
            anchor + '\n    app.add_handler(CommandHandler("rf_180qhd", cmd_rf_180qhd))\n    app.add_handler(CommandHandler("rf_usbc90", cmd_rf_usbc90))',
            1,
        )

    p.write_text(txt, encoding="utf-8")
    print("OK: patched bot/telegram_bot.py (/rf_180qhd, /rf_usbc90)")


def patch_sw():
    p = ROOT / "sw.js"
    txt = p.read_text(encoding="utf-8")
    txt = re.sub(
        r'const\s+CACHE_NAME\s*=\s*"monitor-db-cache-[^"]+";',
        'const CACHE_NAME = "monitor-db-cache-2026-11-30z250";',
        txt,
        count=1,
    )
    p.write_text(txt, encoding="utf-8")
    print("OK: bumped sw.js to z250")


def patch_pre_deploy():
    p = ROOT / "scripts" / "pre_deploy_check.py"
    txt = p.read_text(encoding="utf-8")

    txt = txt.replace("assert len(_seo_files) == 87,", "assert len(_seo_files) == 90,")
    txt = txt.replace("Expected 87 SEO pages", "Expected 90 SEO pages")
    txt = txt.replace("assert len(_sm_locs) == 88,", "assert len(_sm_locs) == 91,")
    txt = txt.replace("Expected 88 sitemap.xml URLs", "Expected 91 sitemap.xml URLs")
    txt = txt.replace("monitor-db-cache-2026-11-30z245", "monitor-db-cache-2026-11-30z250")
    txt = txt.replace("sw.js not bumped to z245", "sw.js not bumped to z250")

    w250_gate = """
    # Jubilee Mega-Release Wave 246-250 checks: direct_rf>=1430, api/v1/direct_rf_ultrawide.json, 90 SEO pages, 91 sitemap URLs, stores_desc sort, OLED+RF filter, /rf_180qhd & /rf_usbc90, sw.js z250
    with open("api/v1/direct_rf.json", "r", encoding="utf-8") as _f_drf250:
        _ddrf250 = json.load(_f_drf250)
    assert isinstance(_ddrf250, list) and len(_ddrf250) >= 1430, f"api/v1/direct_rf.json below Wave 250 floor: {len(_ddrf250)}"
    with open("api/v1/direct_rf_ultrawide.json", "r", encoding="utf-8") as _f_drfuw:
        _ddrfuw = json.load(_f_drfuw)
    assert isinstance(_ddrfuw, list) and len(_ddrfuw) >= 130, f"api/v1/direct_rf_ultrawide.json too small: {len(_ddrfuw)}"
    assert "WINUI3_W250_STORES_SORT_OLED_RF_JUBILEE" in (_aj + _ae), "split JS missing Wave 250 marker"
    _idx_w250 = open("index.html", encoding="utf-8").read()
    assert "chkCatOledDirectRfW250" in _idx_w250 and 'value="stores_desc"' in _idx_w250, "index.html missing Wave 250 controls"
    _bot_txt250 = open("bot/telegram_bot.py", encoding="utf-8").read()
    assert "cmd_rf_180qhd" in _bot_txt250 and "cmd_rf_usbc90" in _bot_txt250, "bot/telegram_bot.py missing /rf_180qhd or /rf_usbc90"
    print(f"OK: Verified Jubilee Mega-Release Wave 246-250 (direct_rf={len(_ddrf250)}, direct_rf_ultrawide={len(_ddrfuw)}, 90 SEO pages, 91 sitemap URLs, stores_desc sort, OLED+RF filter, /rf_180qhd & /rf_usbc90, sw.js z250)")
"""
    if "Wave 246-250 checks" not in txt:
        anchor = '    print("\\nALL PRE-DEPLOY CHECKS PASSED!'
        assert anchor in txt, "pre_deploy_check.py final print anchor not found"
        txt = txt.replace(anchor, w250_gate + "\n" + anchor, 1)

    p.write_text(txt, encoding="utf-8")
    print("OK: patched scripts/pre_deploy_check.py")


if __name__ == "__main__":
    patch_html()
    patch_build_database()
    patch_bot()
    patch_sw()
    patch_pre_deploy()
