#!/usr/bin/env python3
"""Apply Wave 258-262 code updates across:
- monitor_full_database.html:
  1. Render last verified RF price in RUB + check date ("XX XXX ₽ (Магазин • пров. ДД.ММ.ГГГГ)")
     whenever r.price_verified_rub > 0, falling back cleanly to "Цена в магазине по ссылке".
  2. Add verified_price_asc / verified_price_desc sort options to #selCatalogSort and sort logic.
  3. Compact WinUI 3 catalog quick-filter bar styling (#styCompactFilterBarW262).
  4. Update footer release label Wave 257 -> Wave 262 + marker WINUI3_W262_VERIFIED_PRICE_DATE_COMPACT_BAR.
- build_database.py:
  Expand SEO cluster 93 -> 96 pages (direct-rf-macbook-hidpi, direct-rf-240hz-oled, direct-rf-budget-fhd; 97 sitemap URLs).
- bot/telegram_bot.py (/rf_macbook, /rf_budget with verified price + date when available).
- sw.js (monitor-db-cache-2026-11-30z262).
- scripts/pre_deploy_check.py (Wave 258-262 CI gate).
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def patch_html():
    p = ROOT / "monitor_full_database.html"
    txt = p.read_text(encoding="utf-8")

    # 1. Render verified price + check date when price_verified_rub > 0
    old_status = ' const statusLbl = hasDirect ? "Цена в магазине по ссылке" : "Нет прямой ссылки";'
    new_status = (
        ' const _vpRub = Number(r.price_verified_rub || 0);\n'
        ' const _vpDateRaw = String(r.price_checked_at || "");\n'
        ' const _vpDateFmt = /^\\d{4}-\\d{2}-\\d{2}$/.test(_vpDateRaw) ? _vpDateRaw.split("-").reverse().join(".") : _vpDateRaw;\n'
        ' const _vpStore = String(r.price_store || (Array.isArray(r.stores) && r.stores[0] ? r.stores[0].name : "РФ"));\n'
        ' const statusLbl = (hasDirect && _vpRub > 0)\n'
        '   ? `<span class="font-bold text-slate-900 dark:text-white">${_vpRub.toLocaleString("ru-RU")} ₽</span><span class="text-[10px] font-normal text-slate-500 dark:text-slate-400 ml-1">(${_vpStore}${_vpDateFmt ? " • пров. " + _vpDateFmt : ""})</span>`\n'
        '   : (hasDirect ? "Цена в магазине по ссылке" : "Нет прямой ссылки");'
    )
    if "_vpRub = Number(r.price_verified_rub" not in txt:
        assert old_status in txt, "statusLbl price anchor not found"
        txt = txt.replace(old_status, new_status, 1)

    # 2. Add verified_price_asc / verified_price_desc sort options
    if 'value="verified_price_asc"' not in txt:
        opt_anchor = '<option value="stores_desc">Магазины РФ (больше ссылок ↓)</option>'
        assert opt_anchor in txt, "stores_desc option anchor not found"
        txt = txt.replace(
            opt_anchor,
            opt_anchor
            + '\n <option value="verified_price_asc">Зафиксированная цена РФ (дешевле ↑)</option>'
            + '\n <option value="verified_price_desc">Зафиксированная цена РФ (дороже ↓)</option>',
            1,
        )

    if '_selSortVal === "verified_price_asc"' not in txt:
        sort_anchor = 'if (_selSortVal === "stores_desc") {\n filtered.sort((a, b) => ((Array.isArray(b.stores) ? b.stores.length : 0) - (Array.isArray(a.stores) ? a.stores.length : 0)));\n }'
        assert sort_anchor in txt, "stores_desc sort logic anchor not found"
        vp_sort = (
            sort_anchor
            + '\n if (_selSortVal === "verified_price_asc") {\n'
            ' filtered.sort((a, b) => {\n'
            '   const pa = Number(a.price_verified_rub || 0), pb = Number(b.price_verified_rub || 0);\n'
            '   if (pa > 0 && pb > 0) return pa - pb;\n'
            '   if (pa > 0) return -1;\n'
            '   if (pb > 0) return 1;\n'
            '   return 0;\n'
            ' });\n'
            ' }\n'
            ' if (_selSortVal === "verified_price_desc") {\n'
            ' filtered.sort((a, b) => {\n'
            '   const pa = Number(a.price_verified_rub || 0), pb = Number(b.price_verified_rub || 0);\n'
            '   if (pa > 0 && pb > 0) return pb - pa;\n'
            '   if (pa > 0) return -1;\n'
            '   if (pb > 0) return 1;\n'
            '   return 0;\n'
            ' });\n'
            ' }'
        )
        txt = txt.replace(sort_anchor, vp_sort, 1)

    # 3. Compact filter bar styling + marker
    if "WINUI3_W262_VERIFIED_PRICE_DATE_COMPACT_BAR" not in txt:
        hook_anchor = 'setTimeout(initW257AdvFiltersCleanup, 650);'
        assert hook_anchor in txt, "initW257AdvFiltersCleanup timeout anchor not found"
        w262_js = """
  /* WINUI3_W262_VERIFIED_PRICE_DATE_COMPACT_BAR */
  function initW262CompactFilterBar() {
    try {
      if (!document.getElementById("styCompactFilterBarW262")) {
        const st = document.createElement("style");
        st.id = "styCompactFilterBarW262";
        st.textContent = [
          "#secCatalog label.inline-flex { padding: 3px 8px !important; font-size: 11px !important; border-radius: 6px !important; }",
          "#btnRandomDirectRfW240, #btnCopyCatalogTop10StoresW255 { padding: 3px 9px !important; font-size: 11px !important; border-radius: 6px !important; }"
        ].join("\\n");
        document.head.appendChild(st);
      }
    } catch (e) {}
  }
  setTimeout(initW262CompactFilterBar, 160);
"""
        txt = txt.replace(hook_anchor, hook_anchor + w262_js, 1)

    txt = txt.replace("Релиз: <strong>Wave 257</strong>", "Релиз: <strong>Wave 262</strong>")
    p.write_text(txt, encoding="utf-8")
    print("OK: patched monitor_full_database.html (verified price + check date UI, price sort, compact filter bar, Wave 262)")


def patch_build_database():
    p = ROOT / "build_database.py"
    txt = p.read_text(encoding="utf-8")

    # Expand SEO cluster 93 -> 96 pages (direct-rf-macbook-hidpi, direct-rf-240hz-oled, direct-rf-budget-fhd)
    if '"direct-rf-macbook-hidpi"' not in txt:
        extra_seo = """        (
            "direct-rf-macbook-hidpi",
            "HiDPI мониторы 4K / 5K с USB-C для MacBook и прямыми карточками РФ (2026)",
            "Топ-25 чётких 4K и 5K мониторов с подключением и зарядкой по USB-C для macOS с проверенными прямыми ссылками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if ("3840" in str(r.get("res") or "") or "5120" in str(r.get("res") or "")) and re.search(r"usb-c|type-c|thunderbolt", str(r.get("ports") or ""), re.I) and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-240hz-oled",
            "OLED мониторы 240–500 Гц (QD-OLED и WOLED) с прямыми карточками РФ (2026)",
            "Топ-25 высокогерцовых OLED мониторов от 240 Гц с откликом 0.03 мс и проверенными прямыми ссылками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if "oled" in (str(r.get("ptype") or "") + " " + str(r.get("panel") or "")).lower() and int(r.get("max_hz") or 0) >= 240 and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-budget-fhd",
            "Доступные Full HD мониторы 100–200 Гц (24″–27″) с прямыми карточками РФ (2026)",
            "Топ-25 популярных FHD IPS/VA мониторов 100–200 Гц для дома, учёбы и игр с проверенными прямыми ссылками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if "1920" in str(r.get("res") or "") and 100 <= int(r.get("max_hz") or 0) <= 200 and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
"""
        anchor = '        (\n            "tests",'
        assert anchor in txt, "tests SEO anchor not found in build_database.py"
        txt = txt.replace(anchor, extra_seo + anchor, 1)

    p.write_text(txt, encoding="utf-8")
    print("OK: patched build_database.py (96 SEO pages, 97 sitemap URLs)")


def patch_bot():
    p = ROOT / "bot" / "telegram_bot.py"
    txt = p.read_text(encoding="utf-8")

    if "async def cmd_rf_macbook(" not in txt:
        extra_cmds = """

async def cmd_rf_macbook(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    \"\"\"Show top 4K/5K USB-C HiDPI monitors for MacBook with verified direct RF links.\"\"\"
    pool = [
        r for r in CATALOG
        if ("3840" in str(r.get("res") or "") or "5120" in str(r.get("res") or ""))
        and re.search(r"usb-c|type-c|thunderbolt", str(r.get("ports") or ""), re.I)
        and isinstance(r.get("stores"), list)
        and len(r.get("stores")) > 0
    ]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("Мониторы для MacBook (4K/5K + USB-C) с прямыми ссылками РФ не найдены.")
        return
    lines = ["Топ HiDPI 4K/5K мониторов с USB-C для MacBook (прямые карточки РФ):"]
    for i, m in enumerate(top, 1):
        st = m["stores"][0]
        vp = int(m.get("price_verified_rub") or 0)
        pstr = f" • {vp:,} ₽ (пров. {m.get('price_checked_at')})".replace(",", " ") if vp > 0 else ""
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}{pstr}) — {st.get('name')}: {st.get('url')}")
    await update.message.reply_text("\\n".join(lines))


async def cmd_rf_budget(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    \"\"\"Show top 100-200Hz Full HD monitors with verified direct RF links.\"\"\"
    pool = [
        r for r in CATALOG
        if "1920" in str(r.get("res") or "")
        and 100 <= int(r.get("max_hz") or 0) <= 200
        and isinstance(r.get("stores"), list)
        and len(r.get("stores")) > 0
    ]
    pool.sort(key=lambda x: (-int(x.get("year") or 0), TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("max_hz") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("Доступные Full HD 100–200 Гц мониторы с прямыми ссылками РФ не найдены.")
        return
    lines = ["Топ доступных Full HD 100–200 Гц мониторов с прямыми карточками РФ:"]
    for i, m in enumerate(top, 1):
        st = m["stores"][0]
        vp = int(m.get("price_verified_rub") or 0)
        pstr = f" • {vp:,} ₽ (пров. {m.get('price_checked_at')})".replace(",", " ") if vp > 0 else ""
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}{pstr}) — {st.get('name')}: {st.get('url')}")
    await update.message.reply_text("\\n".join(lines))
"""
        anchor = '    app.add_handler(CommandHandler("rf_360hz", cmd_rf_360hz))'
        assert anchor in txt, "cmd_rf_360hz anchor not found in bot/telegram_bot.py"
        txt = txt.replace("def main()", extra_cmds + "\n\ndef main()", 1)
        txt = txt.replace(
            anchor,
            anchor + '\n    app.add_handler(CommandHandler("rf_macbook", cmd_rf_macbook))\n    app.add_handler(CommandHandler("rf_budget", cmd_rf_budget))',
            1,
        )

    p.write_text(txt, encoding="utf-8")
    print("OK: patched bot/telegram_bot.py (/rf_macbook, /rf_budget)")


def patch_sw():
    p = ROOT / "sw.js"
    txt = p.read_text(encoding="utf-8")
    txt = re.sub(
        r'const\s+CACHE_NAME\s*=\s*"monitor-db-cache-[^"]+";',
        'const CACHE_NAME = "monitor-db-cache-2026-11-30z262";',
        txt,
        count=1,
    )
    p.write_text(txt, encoding="utf-8")
    print("OK: bumped sw.js to z262")


def patch_pre_deploy():
    p = ROOT / "scripts" / "pre_deploy_check.py"
    txt = p.read_text(encoding="utf-8")

    txt = txt.replace("assert len(_seo_files) == 93,", "assert len(_seo_files) == 96,")
    txt = txt.replace("Expected 93 SEO pages", "Expected 96 SEO pages")
    txt = txt.replace("assert len(_sm_locs) == 94,", "assert len(_sm_locs) == 97,")
    txt = txt.replace("Expected 94 sitemap.xml URLs", "Expected 97 sitemap.xml URLs")
    txt = txt.replace("monitor-db-cache-2026-11-30z257", "monitor-db-cache-2026-11-30z262")
    txt = txt.replace("sw.js not bumped to z257", "sw.js not bumped to z262")

    w262_gate = """
    # Mega-Release Wave 258-262 checks: verified prices registry + updater + GitHub Actions workflow + UI price+date + 96 SEO pages + /rf_macbook & /rf_budget + sw.js z262
    assert os.path.exists("data/verified_prices.json"), "Missing data/verified_prices.json"
    assert os.path.exists("scripts/update_verified_prices.py"), "Missing scripts/update_verified_prices.py"
    assert os.path.exists(".github/workflows/update_prices.yml"), "Missing .github/workflows/update_prices.yml"
    assert "WINUI3_W262_VERIFIED_PRICE_DATE_COMPACT_BAR" in (_aj + _ae), "split JS missing Wave 262 marker"
    assert "price_verified_rub" in (_aj + _ae), "split JS missing price_verified_rub rendering"
    _idx_w262 = open("index.html", encoding="utf-8").read()
    assert 'value="verified_price_asc"' in _idx_w262, "index.html missing verified_price_asc sort"
    _bot_txt262 = open("bot/telegram_bot.py", encoding="utf-8").read()
    assert "cmd_rf_macbook" in _bot_txt262 and "cmd_rf_budget" in _bot_txt262, "bot/telegram_bot.py missing /rf_macbook or /rf_budget"
    print("OK: Verified Mega-Release Wave 258-262 (verified prices + date UI, updater script + GH Actions, 96 SEO pages, 97 sitemap URLs, /rf_macbook & /rf_budget, sw.js z262)")
"""
    if "Wave 258-262 checks" not in txt:
        anchor = '    print("\\nALL PRE-DEPLOY CHECKS PASSED!'
        assert anchor in txt, "pre_deploy_check.py final print anchor not found"
        txt = txt.replace(anchor, w262_gate + "\n" + anchor, 1)

    p.write_text(txt, encoding="utf-8")
    print("OK: patched scripts/pre_deploy_check.py")


if __name__ == "__main__":
    patch_html()
    patch_build_database()
    patch_bot()
    patch_sw()
    patch_pre_deploy()
