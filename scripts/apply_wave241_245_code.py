#!/usr/bin/env python3
"""Apply Wave 241-245 code updates across:
- monitor_full_database.html:
  1. Add "Новинки 2025–2026 + РФ" filter checkbox (#chkCatNew2526DirectRfW245 + #spnNew2526DirectRfCntW245) in Catalog.
  2. Add compact direct RF store count pill (.winui-store-cnt-pill-w245, e.g. "2 маг.") directly in every catalog row.
  3. Add "Магазины РФ" row inside exportCompareToPngCard() + print CSS for compare store links.
  4. Update footer release label Wave 240 -> Wave 245 + marker WINUI3_W245_NEW2526_STORE_CNT_COMPARE_EXPORT.
- build_database.py:
  1. api/v1/direct_rf_speakers.json.
  2. Expand SEO cluster 84 -> 87 pages (direct-rf-miniled-4k, direct-rf-oled-27, direct-rf-oled-32; 88 sitemap URLs).
- bot/telegram_bot.py (/rf_new2026, /rf_speakers).
- sw.js (monitor-db-cache-2026-11-30z245).
- scripts/pre_deploy_check.py (Wave 241-245 CI gate).
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def patch_html():
    p = ROOT / "monitor_full_database.html"
    txt = p.read_text(encoding="utf-8")

    # 1. Add #chkCatNew2526DirectRfW245 right after #btnRandomDirectRfW240
    if "chkCatNew2526DirectRfW245" not in txt:
        anchor_btn = 'Случайная в РФ</button>'
        assert anchor_btn in txt, "btnRandomDirectRfW240 closing tag not found"
        ctrl_w245 = (
            anchor_btn
            + '\n <label class="inline-flex items-center gap-1.5 font-semibold text-slate-800 dark:text-slate-200 bg-slate-100 dark:bg-slate-800 border border-slate-300 dark:border-slate-600 px-2.5 py-1 rounded-lg cursor-pointer text-xs" title="Показать только новинки 2025–2026 гг. с прямыми карточками магазинов РФ">'
            '<input type="checkbox" id="chkCatNew2526DirectRfW245" class="accent-blue-600" /> Новинки 25–26 + РФ (<span id="spnNew2526DirectRfCntW245">0</span>)'
            '</label>'
        )
        txt = txt.replace(anchor_btn, ctrl_w245, 1)

    # Wire #chkCatNew2526DirectRfW245 into renderCatalog filter
    if "onlyNew2526DirectRfW245" not in txt:
        var_anchor = 'const onlyUsbcDirectRfW240 = (document.getElementById("chkCatUsbcDirectRfW240") || {}).checked || false;'
        assert var_anchor in txt, "onlyUsbcDirectRfW240 var anchor not found"
        txt = txt.replace(
            var_anchor,
            var_anchor + '\n const onlyNew2526DirectRfW245 = (document.getElementById("chkCatNew2526DirectRfW245") || {}).checked || false;',
            1,
        )
        pred_anchor = 'if (onlyUsbcDirectRfW240 && !((/usb-c|type-c/i.test(String(r.ports || ""))) && Array.isArray(r.stores) && r.stores.length > 0)) return false;'
        assert pred_anchor in txt, "onlyUsbcDirectRfW240 predicate anchor not found"
        txt = txt.replace(
            pred_anchor,
            pred_anchor + '\n if (onlyNew2526DirectRfW245 && !(Number(r.year || 0) >= 2025 && Array.isArray(r.stores) && r.stores.length > 0)) return false;',
            1,
        )

    # 2. Add compact store count pill (.winui-store-cnt-pill-w245) in catalog row
    if "winui-store-cnt-pill-w245" not in txt:
        row_anchor = '${r.brand} — ${r.model}</button>${r.rev_url ? `<span class="winui-rev-pill-w175'
        assert row_anchor in txt, "catalog row anchor not found"
        store_pill = (
            '${r.brand} — ${r.model}</button>'
            '${Array.isArray(r.stores) && r.stores.length ? `<span class="winui-store-cnt-pill-w245 inline-block ml-1 px-1.5 py-0.5 rounded border border-blue-200 dark:border-blue-800 bg-blue-50 dark:bg-blue-950/60 text-blue-700 dark:text-blue-300 text-[9px] font-semibold align-middle" title="Прямые карточки РФ: ${r.stores.map(s => s.name).join(", ")}">${r.stores.length} маг.</span>` : ""}'
            '${r.rev_url ? `<span class="winui-rev-pill-w175'
        )
        txt = txt.replace(row_anchor, store_pill, 1)

    # 3. Add "Магазины РФ" row inside exportCompareToPngCard()
    if '"Магазины РФ"' not in txt:
        png_anchor = '["Консоли / Mac", r => { const pt = String(r.ports || "").toLowerCase(); const h21 = pt.includes("hdmi 2.1") ? "HDMI 2.1" : "HDMI"; const uc = /usb-c|thunderbolt/i.test(pt) ? "USB-C" : "без USB-C"; return `${h21} • ${uc}`; }],'
        assert png_anchor in txt, "exportCompareToPngCard specs anchor not found"
        txt = txt.replace(
            png_anchor,
            png_anchor + '\n      ["Магазины РФ", r => (Array.isArray(r.stores) && r.stores.length) ? r.stores.map(s => s.name).slice(0, 3).join(", ") : "нет прямой ссылки"],',
            1,
        )

    # 4. Add JS initializer for #chkCatNew2526DirectRfW245 + print CSS for compare store links
    if "WINUI3_W245_NEW2526_STORE_CNT_COMPARE_EXPORT" not in txt:
        hook_anchor = 'setTimeout(initW240Enhancements, 400);'
        assert hook_anchor in txt, "initW240Enhancements timeout anchor not found"
        w245_js = """
  /* WINUI3_W245_NEW2526_STORE_CNT_COMPARE_EXPORT */
  function initW245Enhancements() {
    try {
      if (typeof DB !== "undefined" && Array.isArray(DB.catalog)) {
        const new2526RfCnt = DB.catalog.filter(m => Number(m.year || 0) >= 2025 && Array.isArray(m.stores) && m.stores.length > 0).length;
        const spn = document.getElementById("spnNew2526DirectRfCntW245");
        if (spn) spn.textContent = new2526RfCnt;
      }
      const chk = document.getElementById("chkCatNew2526DirectRfW245");
      if (chk && !chk.dataset.w245Bound) {
        chk.dataset.w245Bound = "1";
        chk.addEventListener("change", () => { if (typeof renderCatalog === "function") renderCatalog(); });
      }
      const rst = document.getElementById("btnResetFilters");
      if (rst && !rst.dataset.w245Reset) {
        rst.dataset.w245Reset = "1";
        rst.addEventListener("click", () => {
          const c = document.getElementById("chkCatNew2526DirectRfW245");
          if (c) c.checked = false;
        });
      }
      if (!document.getElementById("styPrintCompareLinksW245")) {
        const st = document.createElement("style");
        st.id = "styPrintCompareLinksW245";
        st.textContent = "@media print { .cmp-store-links-w215 a::after { content: ' (' attr(href) ')'; font-size: 8px; color: #475569; word-break: break-all; } }";
        document.head.appendChild(st);
      }
    } catch (e) {}
  }
  setTimeout(initW245Enhancements, 420);
"""
        txt = txt.replace(hook_anchor, hook_anchor + w245_js, 1)

    # 5. Update footer release label Wave 240 -> Wave 245
    txt = txt.replace("Релиз: <strong>Wave 240</strong>", "Релиз: <strong>Wave 245</strong>")

    p.write_text(txt, encoding="utf-8")
    print("OK: patched monitor_full_database.html (New2526+RF filter, catalog store-count pill, PNG/print compare RF links, Wave 245)")


def patch_build_database():
    p = ROOT / "build_database.py"
    txt = p.read_text(encoding="utf-8")

    # 1. Add api/v1/direct_rf_speakers.json
    if '"direct_rf_speakers": "api/v1/direct_rf_speakers.json"' not in txt:
        txt = txt.replace(
            '"direct_rf_reviewed": "api/v1/direct_rf_reviewed.json",',
            '"direct_rf_reviewed": "api/v1/direct_rf_reviewed.json",\n            "direct_rf_speakers": "api/v1/direct_rf_speakers.json",',
            1,
        )
        txt = txt.replace(
            'dump_j("direct_rf_reviewed.json", direct_rf_reviewed_rows)',
            'dump_j("direct_rf_reviewed.json", direct_rf_reviewed_rows)\n    direct_rf_speakers_rows = [m for m in direct_rf_rows if bool(m.get("has_spk"))]\n    dump_j("direct_rf_speakers.json", direct_rf_speakers_rows)',
            1,
        )

    # 2. Expand SEO cluster 84 -> 87 pages (direct-rf-miniled-4k, direct-rf-oled-27, direct-rf-oled-32)
    if '"direct-rf-miniled-4k"' not in txt:
        extra_seo = """        (
            "direct-rf-miniled-4k",
            "4K Mini-LED мониторы (HDR 1000+ и локальное затемнение) с прямыми карточками РФ (2026)",
            "Топ-25 ярких 4K UHD Mini-LED мониторов для HDR-игр, фильмов и монтажа с проверенными прямыми ссылками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if ("mini" in str(r.get("ptype") or "").lower() or "mini" in str(r.get("panel") or "").lower() or bool(r.get("has_ld"))) and "3840" in str(r.get("res") or "") and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-oled-27",
            "27-дюймовые OLED мониторы (QD-OLED и WOLED 240–500 Гц) с прямыми карточками РФ (2026)",
            "Топ-25 26.5″–27″ OLED мониторов QHD и 4K с мгновенным откликом 0.03 мс и проверенными прямыми ссылками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if "oled" in (str(r.get("ptype") or "") + " " + str(r.get("panel") or "")).lower() and 26.0 <= float(r.get("diag") or 0) <= 28.0 and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-oled-32",
            "32-дюймовые 4K OLED мониторы (QD-OLED и WOLED 165–240 Гц) с прямыми карточками РФ (2026)",
            "Топ-25 флагманских 31.5″–32″ OLED мониторов для игр, консолей и графики с проверенными прямыми ссылками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if "oled" in (str(r.get("ptype") or "") + " " + str(r.get("panel") or "")).lower() and 31.0 <= float(r.get("diag") or 0) <= 32.5 and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
"""
        anchor = '        (\n            "tests",'
        assert anchor in txt, "tests SEO anchor not found in build_database.py"
        txt = txt.replace(anchor, extra_seo + anchor, 1)

    p.write_text(txt, encoding="utf-8")
    print("OK: patched build_database.py (87 SEO pages + api/v1/direct_rf_speakers.json)")


def patch_bot():
    p = ROOT / "bot" / "telegram_bot.py"
    txt = p.read_text(encoding="utf-8")

    if "async def cmd_rf_new2026(" not in txt:
        extra_cmds = """

async def cmd_rf_new2026(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    \"\"\"Show top 2025-2026 monitor releases with verified direct RF store links.\"\"\"
    pool = [
        r for r in CATALOG
        if int(r.get("year") or 0) >= 2025
        and isinstance(r.get("stores"), list)
        and len(r.get("stores")) > 0
    ]
    pool.sort(key=lambda x: (-int(x.get("year") or 0), TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("max_hz") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("Новинки 2025–2026 с прямыми ссылками РФ не найдены.")
        return
    lines = ["Топ новинок 2025–2026 с прямыми карточками РФ:"]
    for i, m in enumerate(top, 1):
        st = m["stores"][0]
        lines.append(f"{i}. {m.get('model')} ({m.get('year')}, {m.get('diag')}″ {m.get('res')}, {m.get('hz')}) — {st.get('name')}: {st.get('url')}")
    await update.message.reply_text("\\n".join(lines))


async def cmd_rf_speakers(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    \"\"\"Show top monitors with built-in speakers and verified direct RF store links.\"\"\"
    pool = [
        r for r in CATALOG
        if bool(r.get("has_spk"))
        and isinstance(r.get("stores"), list)
        and len(r.get("stores")) > 0
    ]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("Мониторы со встроенными динамиками и прямыми ссылками РФ не найдены.")
        return
    lines = ["Топ мониторов со встроенными динамиками и прямыми карточками РФ:"]
    for i, m in enumerate(top, 1):
        st = m["stores"][0]
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}) — {st.get('name')}: {st.get('url')}")
    await update.message.reply_text("\\n".join(lines))
"""
        anchor = '    app.add_handler(CommandHandler("rf_reviewed", cmd_rf_reviewed))'
        assert anchor in txt, "cmd_rf_reviewed anchor not found in bot/telegram_bot.py"
        txt = txt.replace("def main()", extra_cmds + "\n\ndef main()", 1)
        txt = txt.replace(
            anchor,
            anchor + '\n    app.add_handler(CommandHandler("rf_new2026", cmd_rf_new2026))\n    app.add_handler(CommandHandler("rf_speakers", cmd_rf_speakers))',
            1,
        )

    p.write_text(txt, encoding="utf-8")
    print("OK: patched bot/telegram_bot.py (/rf_new2026, /rf_speakers)")


def patch_sw():
    p = ROOT / "sw.js"
    txt = p.read_text(encoding="utf-8")
    txt = re.sub(
        r'const\s+CACHE_NAME\s*=\s*"monitor-db-cache-[^"]+";',
        'const CACHE_NAME = "monitor-db-cache-2026-11-30z245";',
        txt,
        count=1,
    )
    p.write_text(txt, encoding="utf-8")
    print("OK: bumped sw.js to z245")


def patch_pre_deploy():
    p = ROOT / "scripts" / "pre_deploy_check.py"
    txt = p.read_text(encoding="utf-8")

    txt = txt.replace("assert len(_seo_files) == 84,", "assert len(_seo_files) == 87,")
    txt = txt.replace("Expected 84 SEO pages", "Expected 87 SEO pages")
    txt = txt.replace("assert len(_sm_locs) == 85,", "assert len(_sm_locs) == 88,")
    txt = txt.replace("Expected 85 sitemap.xml URLs", "Expected 88 sitemap.xml URLs")
    txt = txt.replace("monitor-db-cache-2026-11-30z240", "monitor-db-cache-2026-11-30z245")
    txt = txt.replace("sw.js not bumped to z240", "sw.js not bumped to z245")

    w245_gate = """
    # Mega-Release Wave 241-245 checks: direct_rf>=1420, api/v1/direct_rf_speakers.json, 87 SEO pages, 88 sitemap URLs, New2526+RF filter, store-count pill, PNG/print compare RF links, /rf_new2026 & /rf_speakers, sw.js z245
    with open("api/v1/direct_rf.json", "r", encoding="utf-8") as _f_drf245:
        _ddrf245 = json.load(_f_drf245)
    assert isinstance(_ddrf245, list) and len(_ddrf245) >= 1420, f"api/v1/direct_rf.json below Wave 245 floor: {len(_ddrf245)}"
    with open("api/v1/direct_rf_speakers.json", "r", encoding="utf-8") as _f_drfspk:
        _ddrfspk = json.load(_f_drfspk)
    assert isinstance(_ddrfspk, list) and len(_ddrfspk) >= 340, f"api/v1/direct_rf_speakers.json too small: {len(_ddrfspk)}"
    assert "WINUI3_W245_NEW2526_STORE_CNT_COMPARE_EXPORT" in (_aj + _ae), "split JS missing Wave 245 marker"
    assert "winui-store-cnt-pill-w245" in (_aj + _ae), "split JS missing Wave 245 catalog store count pill"
    _idx_w245 = open("index.html", encoding="utf-8").read()
    assert "chkCatNew2526DirectRfW245" in _idx_w245 and "spnNew2526DirectRfCntW245" in _idx_w245, "index.html missing Wave 245 controls"
    _bot_txt245 = open("bot/telegram_bot.py", encoding="utf-8").read()
    assert "cmd_rf_new2026" in _bot_txt245 and "cmd_rf_speakers" in _bot_txt245, "bot/telegram_bot.py missing /rf_new2026 or /rf_speakers"
    print(f"OK: Verified Mega-Release Wave 241-245 (direct_rf={len(_ddrf245)}, direct_rf_speakers={len(_ddrfspk)}, 87 SEO pages, 88 sitemap URLs, New2526+RF filter, store-cnt pill, /rf_new2026 & /rf_speakers, sw.js z245)")
"""
    if "Wave 241-245 checks" not in txt:
        anchor = '    print("\\nALL PRE-DEPLOY CHECKS PASSED!'
        assert anchor in txt, "pre_deploy_check.py final print anchor not found"
        txt = txt.replace(anchor, w245_gate + "\n" + anchor, 1)

    p.write_text(txt, encoding="utf-8")
    print("OK: patched scripts/pre_deploy_check.py")


if __name__ == "__main__":
    patch_html()
    patch_build_database()
    patch_bot()
    patch_sw()
    patch_pre_deploy()
