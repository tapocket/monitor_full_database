#!/usr/bin/env python3
"""Wave 283-287 code updates:
1. build_database.py:
   - Render verified RF RUB price + store + check date inside static SEO pages (seo/*)
   - Add 3 unique SEO pages: direct-rf-24-fhd-ips, direct-rf-32-qhd-165hz, direct-rf-hdr1000-miniled (108 -> 111 pages, 112 sitemap URLs)
2. monitor_full_database.html:
   - Footer bump to Wave 287
3. bot/telegram_bot.py:
   - Add /rf_store <магазин> (cmd_rf_store)
4. sw.js:
   - Bump cache to monitor-db-cache-2026-11-30z287
5. scripts/pre_deploy_check.py:
   - Update 108 -> 111, 109 -> 112, z282 -> z287, and add Wave 283-287 CI gate
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def patch_build_database() -> None:
    p = ROOT / "build_database.py"
    txt = p.read_text(encoding="utf-8")

    # 1. Verified RF price rendering inside static SEO table rows
    old_pr = 'pr = (f"{int(r.get(\'hand\') or 0):,}".replace(",", " ") + " ₽") if int(r.get("hand") or 0) > 0 else "Уточняется"'
    new_pr = '''_vpr = int(r.get("price_verified_rub") or 0)
                _vpdt = str(r.get("price_checked_at") or "")
                _vpdt_fmt = ".".join(_vpdt.split("-")[::-1]) if len(_vpdt) == 10 and "-" in _vpdt else _vpdt
                _vpst = _html.escape(str(r.get("price_store") or "РФ"))
                pr = (f"{_vpr:,}".replace(",", " ") + f" ₽ ({_vpst}{(' • ' + _vpdt_fmt) if _vpdt_fmt else ''})") if _vpr > 0 else ((f"{int(r.get('hand') or 0):,}".replace(",", " ") + " ₽") if int(r.get('hand') or 0) > 0 else "Уточняется")'''
    if "_vpr = int(r.get" not in txt:
        assert old_pr in txt, "SEO pr line not found"
        txt = txt.replace(old_pr, new_pr, 1)

    # 2. 3 new unique SEO pages -> 111 pages, 112 sitemap URLs
    if '"direct-rf-24-fhd-ips"' not in txt:
        old_seo = '''        (
            "direct-rf-va-curved-180hz",
            "Изогнутые VA мониторы 165–240 Гц с прямыми карточками РФ (2026)",
            "Топ-25 контрастных изогнутых VA мониторов 165–240 Гц для тёмных комнат и погружения в игры с проверенными ссылками РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if "va" in str(r.get("panel") or "").lower() and "изогн" in (str(r.get("ergo") or "") + " " + str(r.get("use") or "") + " " + str(r.get("panel") or "")).lower() and int(r.get("max_hz") or 0) >= 165 and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),'''
        assert old_seo in txt, "direct-rf-va-curved-180hz SEO anchor not found"
        new_seo = old_seo + '''
        (
            "direct-rf-24-fhd-ips",
            "Мониторы 24″ Full HD IPS с прямыми карточками РФ (2026)",
            "Топ-25 популярных 23.8–24.5″ FHD IPS мониторов для игр, офиса и учёбы с проверенными прямыми ссылками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if 23.5 <= float(r.get("diag_num") or 0) <= 25.0 and "1920" in str(r.get("res") or "") and "ips" in str(r.get("panel") or "").lower() and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-32-qhd-165hz",
            "Мониторы 32″ QHD 165–240 Гц с прямыми карточками РФ (2026)",
            "Топ-25 крупных 31.5–32″ QHD (2560×1440) игровых мониторов 165–240 Гц с проверенными прямыми ссылками РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if 31.0 <= float(r.get("diag_num") or 0) <= 32.5 and "2560" in str(r.get("res") or "") and int(r.get("max_hz") or 0) >= 165 and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-hdr1000-miniled",
            "Mini-LED мониторы с яркостью HDR 1000+ нит и прямыми карточками РФ (2026)",
            "Топ-25 Mini-LED мониторов с пиковой яркостью 1000+ нит для настоящего HDR с проверенными прямыми ссылками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if any(k in (str(r.get("panel") or "") + " " + str(r.get("ptype") or "") + " " + str(r.get("use") or "")).lower() for k in ("mini-led", "miniled", "mini led", "fald")) and int(r.get("hdr") or 0) >= 1000 and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),'''
        txt = txt.replace(old_seo, new_seo, 1)

    p.write_text(txt, encoding="utf-8")
    print("OK: patched build_database.py (SEO verified prices + 3 SEO pages -> 111)")


def patch_html() -> None:
    p = ROOT / "monitor_full_database.html"
    txt = p.read_text(encoding="utf-8")
    txt = txt.replace("<strong>Wave 282</strong>", "<strong>Wave 287</strong>")
    p.write_text(txt, encoding="utf-8")
    print("OK: bumped footer to Wave 287 in monitor_full_database.html")


def patch_telegram_bot() -> None:
    p = ROOT / "bot" / "telegram_bot.py"
    txt = p.read_text(encoding="utf-8")

    if "async def cmd_rf_store(" not in txt:
        anchor = 'app.add_handler(CommandHandler("rf_fresh", cmd_rf_fresh))'
        assert anchor in txt, "rf_fresh handler anchor not found"
        func_code = '''

async def cmd_rf_store(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """List top monitors with direct verified links from a specific RF store (e.g. /rf_store ситилинк)."""
    q = " ".join(context.args).strip().lower() if context.args else ""
    if not q:
        await update.message.reply_text("Укажите магазин: /rf_store ситилинк | /rf_store dns | /rf_store регард")
        return
    matches = []
    for m in CATALOG:
        for st in (m.get("stores") or []):
            if isinstance(st, dict) and st.get("url"):
                nm = str(st.get("name") or "").lower()
                ur = str(st.get("url") or "").lower()
                if q in nm or q in ur:
                    matches.append((m, st))
                    break
    matches.sort(key=lambda pair: (-int(pair[0].get("price_verified_rub") or 0 > 0), -int(pair[0].get("year") or 0), TIER_RANK.get(str(pair[0].get("tier") or "").split()[0], 9)))
    if not matches:
        await update.message.reply_text(f"Модели с прямыми ссылками для магазина «{q}» не найдены.")
        return
    lines = [f"Прямые карточки магазина «{q}» ({len(matches)} мод., показано до 10):"]
    for i, (m, st) in enumerate(matches[:10], 1):
        pr = int(m.get("price_verified_rub") or 0)
        pstr = f" — {pr:,} ₽" if pr > 0 else ""
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}){pstr} | {st.get('url')}")
    await update.message.reply_text("\\n".join(lines))
'''
        idx_def = txt.find("def main(")
        assert idx_def != -1, "def main( not found"
        txt = txt[:idx_def] + func_code + "\n\n" + txt[idx_def:]
        txt = txt.replace(
            anchor,
            anchor + '\n    app.add_handler(CommandHandler("rf_store", cmd_rf_store))',
            1,
        )
        p.write_text(txt, encoding="utf-8")
        print("OK: patched bot/telegram_bot.py (added /rf_store)")


def patch_sw_and_ci() -> None:
    sw = ROOT / "sw.js"
    sw_txt = sw.read_text(encoding="utf-8")
    sw_txt = sw_txt.replace("monitor-db-cache-2026-11-30z282", "monitor-db-cache-2026-11-30z287")
    assert "monitor-db-cache-2026-11-30z287" in sw_txt, "sw.js bump failed"
    sw.write_text(sw_txt, encoding="utf-8")
    print("OK: bumped sw.js to monitor-db-cache-2026-11-30z287")

    pdc = ROOT / "scripts" / "pre_deploy_check.py"
    p_txt = pdc.read_text(encoding="utf-8")
    p_txt = p_txt.replace("monitor-db-cache-2026-11-30z282", "monitor-db-cache-2026-11-30z287")
    p_txt = p_txt.replace("== 108,", "== 111,")
    p_txt = p_txt.replace("== 109,", "== 112,")
    p_txt = p_txt.replace("expected 108", "expected 111")
    p_txt = p_txt.replace("expected 109", "expected 112")

    if "cmd_rf_store" not in p_txt:
        anchor = '    print("\\nALL PRE-DEPLOY CHECKS PASSED!'
        assert anchor in p_txt, "pre_deploy_check final print anchor not found"
        gate = '''
    # Mega-Release Wave 283-287 checks: verified prices on SEO pages + 111 SEO pages (112 sitemap URLs) + /rf_store + sw.js z287
    with open("api/v1/verified_prices.json", "r", encoding="utf-8") as _f_vp287:
        _dvp287 = json.load(_f_vp287)
    assert int(_dvp287.get("count") or 0) >= 17, f"Expected >=17 verified prices in Wave 287, got {_dvp287.get('count')}"
    _bot_txt287 = open("bot/telegram_bot.py", encoding="utf-8").read()
    assert "cmd_rf_store" in _bot_txt287, "bot/telegram_bot.py missing /rf_store"
    for _slug287 in ("direct-rf-24-fhd-ips", "direct-rf-32-qhd-165hz", "direct-rf-hdr1000-miniled"):
        assert os.path.exists(f"seo/{_slug287}/index.html"), f"Missing Wave 287 SEO page: {_slug287}"
    print(f"OK: Verified Mega-Release Wave 283-287 (verified_prices={_dvp287['count']}, 111 SEO pages, 112 sitemap URLs, SEO prices, /rf_store, sw.js z287)")

'''
        p_txt = p_txt.replace(anchor, gate + anchor, 1)

    pdc.write_text(p_txt, encoding="utf-8")
    print("OK: patched scripts/pre_deploy_check.py (Wave 283-287)")


def main():
    patch_build_database()
    patch_html()
    patch_telegram_bot()
    patch_sw_and_ci()


if __name__ == "__main__":
    main()
