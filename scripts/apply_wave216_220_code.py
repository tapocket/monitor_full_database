#!/usr/bin/env python3
"""Apply Wave 216-220 code updates across:
- monitor_full_database.html:
  1. Export ALL direct RF store links in buildSelectionCsv (Finder & Catalog CSV export).
  2. Show direct-RF count badge (#spnFinderDirectRfCntW220) next to lblFinderCnt in Finder.
  3. Add "Копировать ссылки всех избранных" (#btnCopyFavStoresW220) button in #divFavQuickLinksW215.
  4. Update footer release label Wave 215 -> Wave 220 + marker WINUI3_W220_FINDER_CSV_FAV_COPY.
- build_database.py:
  1. api/v1/direct_rf_kvm.json.
  2. Expand SEO cluster 69 -> 72 pages (direct-rf-white, direct-rf-glossy-oled, direct-rf-esports-360hz; 73 sitemap URLs).
- bot/telegram_bot.py (/rf_white, /rf_glossy).
- sw.js (monitor-db-cache-2026-11-30z220).
- scripts/pre_deploy_check.py (Wave 216-220 CI gate).
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def patch_html():
    p = ROOT / "monitor_full_database.html"
    txt = p.read_text(encoding="utf-8")

    # 1. Upgrade buildSelectionCsv to export ALL direct RF store links ("Прямые ссылки РФ")
    if "WINUI3_W220_FINDER_CSV_FAV_COPY" not in txt:
        old_hdr = '"Порты", "Обзор", "Ссылка магазина"'
        new_hdr = '"Порты", "Обзор", "Прямые ссылки РФ"'
        assert old_hdr in txt, "buildSelectionCsv header anchor not found"
        txt = txt.replace(old_hdr, new_hdr, 1)

        old_row = 'const firstStore = (Array.isArray(r.stores) && r.stores[0] && r.stores[0].url) ? r.stores[0].url : "";'
        new_row = (
            '/* WINUI3_W220_FINDER_CSV_FAV_COPY */\n'
            '      const firstStore = (Array.isArray(r.stores) && r.stores.length) ? r.stores.filter(s => s && s.url).map(s => `${s.name || "Магазин"}: ${s.url}`).join(" | ") : "";'
        )
        assert old_row in txt, "buildSelectionCsv firstStore anchor not found"
        txt = txt.replace(old_row, new_row, 1)

    # 2. Show direct-RF count badge (#spnFinderDirectRfCntW220) next to lblFinderCnt
    if "spnFinderDirectRfCntW220" not in txt:
        lbl_anchor = '<strong id="lblFinderCnt" class="text-slate-900">0</strong>'
        assert lbl_anchor in txt, "lblFinderCnt HTML anchor not found"
        lbl_add = lbl_anchor + ' • с прямыми ссылками РФ: <strong id="spnFinderDirectRfCntW220" class="text-blue-700 dark:text-blue-300">0</strong>'
        txt = txt.replace(lbl_anchor, lbl_add, 1)

        js_lbl_anchor = 'document.getElementById("lblFinderCnt").textContent = pool.length;'
        assert js_lbl_anchor in txt, "lblFinderCnt JS anchor not found"
        js_lbl_add = (
            js_lbl_anchor + '\n'
            ' const spnFndRf = document.getElementById("spnFinderDirectRfCntW220");\n'
            ' if (spnFndRf) spnFndRf.textContent = pool.filter(r => Array.isArray(r.stores) && r.stores.length > 0).length;'
        )
        txt = txt.replace(js_lbl_anchor, js_lbl_add, 1)

    # 3. Add #btnCopyFavStoresW220 button inside #divFavQuickLinksW215 and wire copy handler
    if "btnCopyFavStoresW220" not in txt:
        fav_hdr_old = 'bar.innerHTML = `<div class="font-bold text-slate-800 dark:text-slate-100">Быстрые ссылки по избранному (${favItems.length}):</div>` +'
        fav_hdr_new = (
            'bar.innerHTML = `<div class="flex flex-wrap items-center justify-between gap-2">'
            '<span class="font-bold text-slate-800 dark:text-slate-100">Быстрые ссылки по избранному (${favItems.length}):</span>'
            '<button type="button" id="btnCopyFavStoresW220" class="px-2 py-0.5 rounded-lg border border-slate-300 dark:border-slate-600 bg-white dark:bg-slate-900 text-[11px] font-semibold text-blue-700 dark:text-blue-300 hover:border-blue-500 transition">Копировать ссылки всех избранных</button>'
            '</div>` +'
        )
        assert fav_hdr_old in txt, "divFavQuickLinksW215 header anchor not found"
        txt = txt.replace(fav_hdr_old, fav_hdr_new, 1)

        copy_hook_anchor = '/* Wave 215: Finder Direct-RF toggle + Favorites quick direct store links bar */'
        assert copy_hook_anchor in txt, "Wave 215 comment anchor not found"
        copy_handler = """  /* Wave 220: Copy all direct RF store links for favorited models */
  document.addEventListener("click", ev => {
    const btn = ev.target && ev.target.closest ? ev.target.closest("#btnCopyFavStoresW220") : null;
    if (!btn || typeof DB === "undefined" || !Array.isArray(DB.catalog)) return;
    try {
      const rawFavs = JSON.parse(localStorage.getItem("monitor_db_favs_v1") || "[]");
      const favIds = new Set(Array.isArray(rawFavs) ? rawFavs.map(Number) : []);
      const lines = [];
      DB.catalog.filter(m => favIds.has(Number(m.id))).forEach(m => {
        const sts = (Array.isArray(m.stores) ? m.stores : []).filter(s => s && s.url);
        if (sts.length) {
          lines.push(`${m.model}: ` + sts.map(s => `${s.name || "РФ"} — ${s.url}`).join(" | "));
        }
      });
      const out = lines.join("\\n");
      if (!out) {
        if (typeof showToast === "function") showToast("У избранных моделей пока нет прямых ссылок РФ");
        return;
      }
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(out).then(() => {
          if (typeof showToast === "function") showToast(`Скопированы прямые ссылки для ${lines.length} избранных моделей`);
        });
      }
    } catch (e) {}
  });
"""
        txt = txt.replace(copy_hook_anchor, copy_handler + "\n  " + copy_hook_anchor, 1)

    # 4. Update footer release label Wave 215 -> Wave 220
    txt = txt.replace("Релиз: <strong>Wave 215</strong>", "Релиз: <strong>Wave 220</strong>")

    p.write_text(txt, encoding="utf-8")
    print("OK: patched monitor_full_database.html (Finder CSV all store links, Finder Direct-RF counter, Copy all Favorites links, Wave 220)")


def patch_build_database():
    p = ROOT / "build_database.py"
    txt = p.read_text(encoding="utf-8")

    # 1. Add api/v1/direct_rf_kvm.json
    if '"direct_rf_kvm": "api/v1/direct_rf_kvm.json"' not in txt:
        txt = txt.replace(
            '"direct_rf_usbc": "api/v1/direct_rf_usbc.json",',
            '"direct_rf_usbc": "api/v1/direct_rf_usbc.json",\n            "direct_rf_kvm": "api/v1/direct_rf_kvm.json",',
            1,
        )
        txt = txt.replace(
            'dump_j("direct_rf_usbc.json", direct_rf_usbc_rows)',
            'dump_j("direct_rf_usbc.json", direct_rf_usbc_rows)\n    direct_rf_kvm_rows = [m for m in direct_rf_rows if bool(m.get("has_kvm"))]\n    dump_j("direct_rf_kvm.json", direct_rf_kvm_rows)',
            1,
        )

    # 2. Expand SEO cluster 69 -> 72 pages (direct-rf-white, direct-rf-glossy-oled, direct-rf-esports-360hz)
    if '"direct-rf-white"' not in txt:
        extra_seo = """        (
            "direct-rf-white",
            "Белые мониторы с прямыми проверенными карточками РФ (2026)",
            "Подборка белых и серебристых игровых и рабочих мониторов с проверенными прямыми ссылками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if any(w in (str(r.get("model") or "") + " " + str(r.get("comm") or "")).lower() for w in ("white", "бел", "-w", "ice", "snow")) and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-glossy-oled",
            "Глянцевые OLED-мониторы (Glossy / Semi-Gloss) с прямыми карточками РФ (2026)",
            "Топ-25 глянцевых QD-OLED и WOLED мониторов с максимальной чёткостью и прямыми ссылками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if "oled" in str(r.get("ptype") or "").lower() and any(g in str(r.get("coat") or "").lower() for g in ("глянц", "glossy", "semi-gloss")) and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-esports-360hz",
            "Киберспортивные мониторы 360–540 Гц с прямыми карточками РФ (2026)",
            "Топ-25 сверхбыстрых мониторов 360 Гц, 480 Гц и 540 Гц (QD-OLED, WOLED, Fast IPS, TN) с прямыми карточками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if int(r.get("max_hz") or 0) >= 360 and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
"""
        anchor = '        (\n            "tests",'
        assert anchor in txt, "tests SEO anchor not found in build_database.py"
        txt = txt.replace(anchor, extra_seo + anchor, 1)

    p.write_text(txt, encoding="utf-8")
    print("OK: patched build_database.py (72 SEO pages + api/v1/direct_rf_kvm.json)")


def patch_bot():
    p = ROOT / "bot" / "telegram_bot.py"
    txt = p.read_text(encoding="utf-8")

    if "async def cmd_rf_white(" not in txt:
        extra_cmds = """

async def cmd_rf_white(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    \"\"\"Show top white monitors with verified direct RF store links.\"\"\"
    pool = [
        r for r in CATALOG
        if any(w in (str(r.get("model") or "") + " " + str(r.get("comm") or "")).lower() for w in ("white", "бел", "-w", "ice", "snow"))
        and isinstance(r.get("stores"), list)
        and len(r.get("stores")) > 0
    ]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("Белые мониторы с прямыми ссылками РФ не найдены.")
        return
    lines = ["Топ белых мониторов с прямыми карточками РФ:"]
    for i, m in enumerate(top, 1):
        st = m["stores"][0]
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}) — {st.get('name')}: {st.get('url')}")
    await update.message.reply_text("\\n".join(lines))


async def cmd_rf_glossy(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    \"\"\"Show top glossy OLED monitors with verified direct RF store links.\"\"\"
    pool = [
        r for r in CATALOG
        if "oled" in str(r.get("ptype") or "").lower()
        and any(g in str(r.get("coat") or "").lower() for g in ("глянц", "glossy", "semi-gloss"))
        and isinstance(r.get("stores"), list)
        and len(r.get("stores")) > 0
    ]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("Глянцевые OLED-мониторы с прямыми ссылками РФ не найдены.")
        return
    lines = ["Топ глянцевых OLED-мониторов с прямыми карточками РФ:"]
    for i, m in enumerate(top, 1):
        st = m["stores"][0]
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}) — {st.get('name')}: {st.get('url')}")
    await update.message.reply_text("\\n".join(lines))
"""
        anchor = '    app.add_handler(CommandHandler("rf_34uw", cmd_rf_34uw))'
        assert anchor in txt, "cmd_rf_34uw anchor not found in bot/telegram_bot.py"
        txt = txt.replace("def main()", extra_cmds + "\n\ndef main()", 1)
        txt = txt.replace(
            anchor,
            anchor + '\n    app.add_handler(CommandHandler("rf_white", cmd_rf_white))\n    app.add_handler(CommandHandler("rf_glossy", cmd_rf_glossy))',
            1,
        )

    p.write_text(txt, encoding="utf-8")
    print("OK: patched bot/telegram_bot.py (/rf_white, /rf_glossy)")


def patch_sw():
    p = ROOT / "sw.js"
    txt = p.read_text(encoding="utf-8")
    txt = re.sub(
        r'const\s+CACHE_NAME\s*=\s*"monitor-db-cache-[^"]+";',
        'const CACHE_NAME = "monitor-db-cache-2026-11-30z220";',
        txt,
        count=1,
    )
    p.write_text(txt, encoding="utf-8")
    print("OK: bumped sw.js to z220")


def patch_pre_deploy():
    p = ROOT / "scripts" / "pre_deploy_check.py"
    txt = p.read_text(encoding="utf-8")

    txt = txt.replace("assert len(_seo_files) == 69,", "assert len(_seo_files) == 72,")
    txt = txt.replace("Expected 69 SEO pages", "Expected 72 SEO pages")
    txt = txt.replace("assert len(_sm_locs) == 70,", "assert len(_sm_locs) == 73,")
    txt = txt.replace("Expected 70 sitemap.xml URLs", "Expected 73 sitemap.xml URLs")
    txt = txt.replace("monitor-db-cache-2026-11-30z215", "monitor-db-cache-2026-11-30z220")
    txt = txt.replace("sw.js not bumped to z215", "sw.js not bumped to z220")

    w220_gate = """
    # Mega-Release Wave 216-220 checks: api/v1/direct_rf_kvm.json, 72 SEO pages, 73 sitemap URLs, Finder CSV all links & Direct-RF count, Copy Fav links, /rf_white & /rf_glossy, sw.js z220
    with open("api/v1/direct_rf_kvm.json", "r", encoding="utf-8") as _f_drfk:
        _ddrfk = json.load(_f_drfk)
    assert isinstance(_ddrfk, list) and len(_ddrfk) >= 120, f"api/v1/direct_rf_kvm.json too small: {len(_ddrfk)}"
    assert "WINUI3_W220_FINDER_CSV_FAV_COPY" in (_aj + _ae), "split JS missing Wave 220 marker"
    assert "spnFinderDirectRfCntW220" in open("index.html", encoding="utf-8").read(), "index.html missing spnFinderDirectRfCntW220"
    assert "btnCopyFavStoresW220" in (_aj + _ae), "split JS missing btnCopyFavStoresW220"
    _bot_txt220 = open("bot/telegram_bot.py", encoding="utf-8").read()
    assert "cmd_rf_white" in _bot_txt220 and "cmd_rf_glossy" in _bot_txt220, "bot/telegram_bot.py missing /rf_white or /rf_glossy"
    print(f"OK: Verified Mega-Release Wave 216-220 (direct_rf_kvm={len(_ddrfk)}, 72 SEO pages, 73 sitemap URLs, Finder CSV all links, Copy Fav links, /rf_white & /rf_glossy, sw.js z220)")
"""
    if "Wave 216-220 checks" not in txt:
        anchor = '    print("\\nALL PRE-DEPLOY CHECKS PASSED!'
        assert anchor in txt, "pre_deploy_check.py final print anchor not found"
        txt = txt.replace(anchor, w220_gate + "\n" + anchor, 1)

    p.write_text(txt, encoding="utf-8")
    print("OK: patched scripts/pre_deploy_check.py")


if __name__ == "__main__":
    patch_html()
    patch_build_database()
    patch_bot()
    patch_sw()
    patch_pre_deploy()
