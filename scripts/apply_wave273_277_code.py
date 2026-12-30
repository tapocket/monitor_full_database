#!/usr/bin/env python3
"""Wave 273-277 code updates:
1. monitor_full_database.html:
   - Show verified RF price + check date + ↓/↑ inside Similar 2025-2026 cards
   - Show verified RF price + check date + ↓/↑ inside My Monitor comparison box
   - Footer bump to Wave 277 + marker WINUI3_W277_SIM_MYMON_PRICES
2. build_database.py:
   - Add 3 unique SEO pages: direct-rf-49-dqhd, direct-rf-4k-120hz-plus, direct-rf-usbc-kvm (102 -> 105 pages, 106 sitemap URLs)
3. bot/telegram_bot.py:
   - Add /rf_price_top (cmd_rf_price_top)
4. sw.js:
   - Bump cache to monitor-db-cache-2026-11-30z277
5. scripts/pre_deploy_check.py:
   - Update 102 -> 105, 103 -> 106, z272 -> z277, and add Wave 273-277 CI gate
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def patch_html() -> None:
    p = ROOT / "monitor_full_database.html"
    txt = p.read_text(encoding="utf-8")

    # 1. Similar 2025-2026 verified price badge
    old_sim = '''<span class="winui-sim-store-cnt-w255 inline-block ml-1 px-1 py-0.5 rounded border border-blue-200 dark:border-blue-800 bg-blue-50 dark:bg-blue-950/60 text-blue-700 dark:text-blue-300 text-[9px] font-semibold">${x.stores.length} маг.</span>` : ""}'''
    new_sim = old_sim + '''${(Number(x.price_verified_rub || 0) > 0 && Array.isArray(x.stores) && x.stores.length) ? `<span class="winui-sim-vp-w277 inline-block ml-1 px-1 py-0.5 rounded border border-slate-300 dark:border-slate-600 bg-slate-100 dark:bg-slate-800 text-slate-800 dark:text-slate-100 text-[9px] font-semibold">${Number(x.price_verified_rub).toLocaleString("ru-RU")} ₽${(Number(x.price_prev_rub || 0) > 0 && Number(x.price_prev_rub) !== Number(x.price_verified_rub)) ? (Number(x.price_verified_rub) < Number(x.price_prev_rub) ? " ↓" : " ↑") : ""}</span>` : ""}'''
    if "winui-sim-vp-w277" not in txt:
        assert old_sim in txt, "Similar store count anchor not found"
        txt = txt.replace(old_sim, new_sim, 1)

    # 2. My Monitor verified price pill
    old_mine = '''<span class="text-slate-500 dark:text-slate-400">Мой монитор в РФ:</span>'''
    new_mine = '''<span class="text-slate-500 dark:text-slate-400">Мой монитор в РФ:</span>${(Number(mine.price_verified_rub || 0) > 0) ? `<span class="winui-mine-vp-w277 px-1.5 py-0.5 rounded border border-slate-300 dark:border-slate-600 bg-slate-100 dark:bg-slate-800 font-semibold text-slate-800 dark:text-slate-100">${Number(mine.price_verified_rub).toLocaleString("ru-RU")} ₽${mine.price_checked_at ? " (" + String(mine.price_checked_at).split("-").reverse().join(".") + ")" : ""}</span>` : ""}'''
    if "winui-mine-vp-w277" not in txt:
        assert old_mine in txt, "My Monitor anchor not found"
        txt = txt.replace(old_mine, new_mine, 1)

    # 3. Footer bump Wave 272 -> Wave 277 + marker
    txt = txt.replace("<strong>Wave 272</strong>", "<strong>Wave 277</strong>")
    marker = "WINUI3_W277_SIM_MYMON_PRICES"
    if marker not in txt:
        anchor = "setTimeout(initW272PriceDropFilter, 700);"
        assert anchor in txt, "initW272PriceDropFilter anchor not found"
        txt = txt.replace(anchor, anchor + "\n  /* WINUI3_W277_SIM_MYMON_PRICES */", 1)

    p.write_text(txt, encoding="utf-8")
    print("OK: patched monitor_full_database.html (Wave 273-277)")


def patch_build_database() -> None:
    p = ROOT / "build_database.py"
    txt = p.read_text(encoding="utf-8")

    if '"direct-rf-49-dqhd"' not in txt:
        old_seo = '''        (
            "direct-rf-miniled-qhd",
            "Mini-LED QHD мониторы (27″–32″) с прямыми карточками РФ (2026)",
            "Топ-25 QHD мониторов с локальным затемнением Mini-LED для HDR-игр и фильмов с проверенными прямыми ссылками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if "2560" in str(r.get("res") or "") and any(k in (str(r.get("panel") or "") + " " + str(r.get("ptype") or "") + " " + str(r.get("use") or "")).lower() for k in ("mini-led", "miniled", "mini led", "fald")) and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),'''
        assert old_seo in txt, "direct-rf-miniled-qhd SEO anchor not found"
        new_seo = old_seo + '''
        (
            "direct-rf-49-dqhd",
            "Сверхширокие 49″ DQHD мониторы (5120×1440) с прямыми карточками РФ (2026)",
            "Топ-25 мониторов формата 32:9 (49″ 5120×1440) OLED и VA для симуляторов, работы и игр с проверенными ссылками РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if float(r.get("diag_num") or 0) >= 48.0 and "5120" in str(r.get("res") or "") and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-4k-120hz-plus",
            "Игровые 4K мониторы 120 Гц+ с прямыми карточками РФ (2026)",
            "Топ-25 4K UHD (3840×2160) мониторов с частотой 120 Гц и выше для ПК и консолей с проверенными прямыми ссылками РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if "3840" in str(r.get("res") or "") and int(r.get("max_hz") or 0) >= 120 and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-usbc-kvm",
            "Мониторы с USB-C и KVM для работы и двух ПК с прямыми карточками РФ (2026)",
            "Топ-25 рабочих и универсальных мониторов с USB-C и встроенным KVM-переключателем с проверенными прямыми ссылками РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if "usb-c" in (str(r.get("ports") or "") + " " + str(r.get("comm") or "") + " " + str(r.get("use") or "")).lower() and "kvm" in (str(r.get("ports") or "") + " " + str(r.get("comm") or "") + " " + str(r.get("use") or "")).lower() and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),'''
        txt = txt.replace(old_seo, new_seo, 1)

    p.write_text(txt, encoding="utf-8")
    print("OK: patched build_database.py (3 SEO pages -> 105)")


def patch_telegram_bot() -> None:
    p = ROOT / "bot" / "telegram_bot.py"
    txt = p.read_text(encoding="utf-8")

    if "async def cmd_rf_price_top(" not in txt:
        anchor = 'app.add_handler(CommandHandler("rf_drops", cmd_rf_drops))'
        assert anchor in txt, "rf_drops handler anchor not found"
        func_code = '''

async def cmd_rf_price_top(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """List verified RF RUB prices sorted from lowest to highest with check dates & direct store links."""
    priced = [
        m for m in CATALOG
        if int(m.get("price_verified_rub") or 0) > 0
        and isinstance(m.get("stores"), list)
        and len(m.get("stores")) > 0
    ]
    priced.sort(key=lambda x: int(x.get("price_verified_rub") or 0))
    if not priced:
        await update.message.reply_text("Зафиксированных цен РФ пока нет.")
        return
    lines = [f"Топ моделей с зафиксированной ценой РФ ({len(priced)} шт.):"]
    for i, m in enumerate(priced[:15], 1):
        pr = int(m.get("price_verified_rub") or 0)
        pv = int(m.get("price_prev_rub") or 0)
        delta = " ↓" if (pv > 0 and pr < pv) else (" ↑" if (pv > 0 and pr > pv) else "")
        dt = str(m.get("price_checked_at") or "")
        st = m["stores"][0]
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('hz')}) — {pr:,} ₽{delta} ({st.get('name')}, {dt}) | {st.get('url')}")
    await update.message.reply_text("\\n".join(lines))
'''
        idx_def = txt.find("def main(")
        assert idx_def != -1, "def main( not found"
        txt = txt[:idx_def] + func_code + "\n\n" + txt[idx_def:]
        txt = txt.replace(
            anchor,
            anchor + '\n    app.add_handler(CommandHandler("rf_price_top", cmd_rf_price_top))',
            1,
        )
        p.write_text(txt, encoding="utf-8")
        print("OK: patched bot/telegram_bot.py (added /rf_price_top)")


def patch_sw_and_ci() -> None:
    sw = ROOT / "sw.js"
    sw_txt = sw.read_text(encoding="utf-8")
    sw_txt = sw_txt.replace("monitor-db-cache-2026-11-30z272", "monitor-db-cache-2026-11-30z277")
    assert "monitor-db-cache-2026-11-30z277" in sw_txt, "sw.js bump failed"
    sw.write_text(sw_txt, encoding="utf-8")
    print("OK: bumped sw.js to monitor-db-cache-2026-11-30z277")

    pdc = ROOT / "scripts" / "pre_deploy_check.py"
    p_txt = pdc.read_text(encoding="utf-8")
    p_txt = p_txt.replace("monitor-db-cache-2026-11-30z272", "monitor-db-cache-2026-11-30z277")
    p_txt = p_txt.replace("== 102,", "== 105,")
    p_txt = p_txt.replace("== 103,", "== 106,")
    p_txt = p_txt.replace("expected 102", "expected 105")
    p_txt = p_txt.replace("expected 103", "expected 106")

    if "WINUI3_W277_SIM_MYMON_PRICES" not in p_txt:
        anchor = '    print("\\nALL PRE-DEPLOY CHECKS PASSED!'
        assert anchor in p_txt, "pre_deploy_check final print anchor not found"
        gate = '''
    # Mega-Release Wave 273-277 checks: 14+ verified prices + Similar/MyMonitor price badges + 105 SEO pages (106 sitemap URLs) + /rf_price_top + sw.js z277
    with open("api/v1/verified_prices.json", "r", encoding="utf-8") as _f_vp277:
        _dvp277 = json.load(_f_vp277)
    assert int(_dvp277.get("count") or 0) >= 14, f"Expected >=14 verified prices in Wave 277, got {_dvp277.get('count')}"
    assert "WINUI3_W277_SIM_MYMON_PRICES" in (_aj + _ae), "split JS missing Wave 277 marker"
    assert "winui-sim-vp-w277" in (_aj + _ae) and "winui-mine-vp-w277" in (_aj + _ae), "split JS missing Similar/MyMonitor price badges"
    _bot_txt277 = open("bot/telegram_bot.py", encoding="utf-8").read()
    assert "cmd_rf_price_top" in _bot_txt277, "bot/telegram_bot.py missing /rf_price_top"
    for _slug277 in ("direct-rf-49-dqhd", "direct-rf-4k-120hz-plus", "direct-rf-usbc-kvm"):
        assert os.path.exists(f"seo/{_slug277}/index.html"), f"Missing Wave 277 SEO page: {_slug277}"
    print(f"OK: Verified Mega-Release Wave 273-277 (verified_prices={_dvp277['count']}, 105 SEO pages, 106 sitemap URLs, Similar/MyMonitor prices, /rf_price_top, sw.js z277)")

'''
        p_txt = p_txt.replace(anchor, gate + anchor, 1)

    pdc.write_text(p_txt, encoding="utf-8")
    print("OK: patched scripts/pre_deploy_check.py (Wave 273-277)")


def main():
    patch_html()
    patch_build_database()
    patch_telegram_bot()
    patch_sw_and_ci()


if __name__ == "__main__":
    main()
