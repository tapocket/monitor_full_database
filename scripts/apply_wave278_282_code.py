#!/usr/bin/env python3
"""Wave 278-282 code updates:
1. monitor_full_database.html:
   - Compact freshness badge #spnVerifiedFreshnessW282 next to catalog count
   - Verified RF price columns in buildSelectionCsv()
   - Footer bump to Wave 282 + marker WINUI3_W282_FRESHNESS_BADGE_CSV_EXPORT
2. build_database.py:
   - Add 3 unique SEO pages: direct-rf-27-4k-60hz, direct-rf-oled-glossy, direct-rf-va-curved-180hz (105 -> 108 pages, 109 sitemap URLs)
3. bot/telegram_bot.py:
   - Add /rf_fresh (cmd_rf_fresh)
4. sw.js:
   - Bump cache to monitor-db-cache-2026-11-30z282
5. scripts/pre_deploy_check.py:
   - Update 105 -> 108, 106 -> 109, z277 -> z282, and add Wave 278-282 CI gate
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def patch_html() -> None:
    p = ROOT / "monitor_full_database.html"
    txt = p.read_text(encoding="utf-8")

    # 1. Freshness badge next to #lblActiveBrands
    old_cnt = '<strong id="lblActiveBrands" class="text-slate-900 dark:text-white">0</strong> брендов • '
    new_cnt = '<span id="spnVerifiedFreshnessW282" class="hidden sm:inline-flex items-center mr-2 px-1.5 py-0.5 rounded border border-slate-300 dark:border-slate-600 bg-slate-100 dark:bg-slate-800 text-[10px] font-semibold text-slate-700 dark:text-slate-200"></span>' + old_cnt
    if "spnVerifiedFreshnessW282" not in txt:
        assert old_cnt in txt, "lblActiveBrands anchor not found"
        txt = txt.replace(old_cnt, new_cnt, 1)

    # 2. Add verified RF price columns to buildSelectionCsv
    old_csv_hdr = '"Цена на руки (₽)", "Розница РФ (₽)", "Порты",'
    new_csv_hdr = '"Цена на руки (₽)", "Розница РФ (₽)", "Цена РФ пров. (₽)", "Дата пров. цены", "Магазин цены", "Пред. цена РФ (₽)", "Порты",'
    if '"Цена РФ пров. (₽)"' not in txt:
        assert old_csv_hdr in txt, "buildSelectionCsv headers not found"
        txt = txt.replace(old_csv_hdr, new_csv_hdr, 1)

    old_csv_row = 'm.hand || 0, m.price_retail_rf || 0, m.ports || "",'
    if old_csv_row in txt:
        txt = txt.replace(
            old_csv_row,
            'm.hand || 0, m.price_retail_rf || 0, m.price_verified_rub || 0, m.price_checked_at || "", m.price_store || "", m.price_prev_rub || 0, m.ports || "",',
            1,
        )

    # 3. Footer bump Wave 277 -> Wave 282 + JS init
    txt = txt.replace("<strong>Wave 277</strong>", "<strong>Wave 282</strong>")
    marker = "WINUI3_W282_FRESHNESS_BADGE_CSV_EXPORT"
    if marker not in txt:
        anchor = "/* WINUI3_W277_SIM_MYMON_PRICES */"
        assert anchor in txt, "WINUI3_W277_SIM_MYMON_PRICES anchor not found"
        js_w282 = anchor + '''
  /* WINUI3_W282_FRESHNESS_BADGE_CSV_EXPORT */
  function initW282FreshnessBadge() {
    try {
      const el = document.getElementById("spnVerifiedFreshnessW282");
      if (!el || typeof DB === "undefined" || !Array.isArray(DB.catalog)) return;
      const priced = DB.catalog.filter(m => Number(m.price_verified_rub || 0) > 0 && Array.isArray(m.stores) && m.stores.length > 0);
      if (!priced.length) { el.classList.add("hidden"); return; }
      const dates = priced.map(m => String(m.price_checked_at || "")).filter(Boolean).sort();
      const latest = dates.length ? dates[dates.length - 1] : "";
      const fmtDt = /^\\d{4}-\\d{2}-\\d{2}$/.test(latest) ? latest.split("-").reverse().join(".") : latest;
      el.textContent = `Цены РФ: ${priced.length} мод.${fmtDt ? " (обн. " + fmtDt + ")" : ""}`;
      el.title = "Количество моделей с последней зафиксированной ценой РФ и датой проверки";
      el.classList.remove("hidden");
    } catch (e) {}
  }
  setTimeout(initW282FreshnessBadge, 240);
  setTimeout(initW282FreshnessBadge, 750);'''
        txt = txt.replace(anchor, js_w282, 1)

    p.write_text(txt, encoding="utf-8")
    print("OK: patched monitor_full_database.html (Wave 278-282)")


def patch_build_database() -> None:
    p = ROOT / "build_database.py"
    txt = p.read_text(encoding="utf-8")

    if '"direct-rf-27-4k-60hz"' not in txt:
        old_seo = '''        (
            "direct-rf-usbc-kvm",
            "Мониторы с USB-C и KVM для работы и двух ПК с прямыми карточками РФ (2026)",
            "Топ-25 рабочих и универсальных мониторов с USB-C и встроенным KVM-переключателем с проверенными прямыми ссылками РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if "usb-c" in (str(r.get("ports") or "") + " " + str(r.get("comm") or "") + " " + str(r.get("use") or "")).lower() and "kvm" in (str(r.get("ports") or "") + " " + str(r.get("comm") or "") + " " + str(r.get("use") or "")).lower() and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),'''
        assert old_seo in txt, "direct-rf-usbc-kvm SEO anchor not found"
        new_seo = old_seo + '''
        (
            "direct-rf-27-4k-60hz",
            "Мониторы 27″ 4K 60 Гц для работы, текста и MacBook с прямыми карточками РФ (2026)",
            "Топ-25 чётких 27″ 4K UHD (163 PPI) мониторов 60 Гц для офиса, кода и работы с цветом с проверенными ссылками РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if 26.5 <= float(r.get("diag_num") or 0) <= 27.5 and "3840" in str(r.get("res") or "") and int(r.get("max_hz") or 0) <= 75 and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-oled-glossy",
            "Глянцевые OLED мониторы (Glossy QD-OLED / WOLED) с прямыми карточками РФ (2026)",
            "Топ-25 OLED мониторов с глянцевым покрытием для максимальной контрастности и глубины чёрного с проверенными ссылками РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if "oled" in (str(r.get("panel") or "") + " " + str(r.get("ptype") or "")).lower() and any(w in (str(r.get("coat") or "") + " " + str(r.get("panel") or "") + " " + str(r.get("use") or "")).lower() for w in ("glossy", "глянц", "semi-gloss")) and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-va-curved-180hz",
            "Изогнутые VA мониторы 165–240 Гц с прямыми карточками РФ (2026)",
            "Топ-25 контрастных изогнутых VA мониторов 165–240 Гц для тёмных комнат и погружения в игры с проверенными ссылками РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if "va" in str(r.get("panel") or "").lower() and "изогн" in (str(r.get("ergo") or "") + " " + str(r.get("use") or "") + " " + str(r.get("panel") or "")).lower() and int(r.get("max_hz") or 0) >= 165 and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),'''
        txt = txt.replace(old_seo, new_seo, 1)

    p.write_text(txt, encoding="utf-8")
    print("OK: patched build_database.py (3 SEO pages -> 108)")


def patch_telegram_bot() -> None:
    p = ROOT / "bot" / "telegram_bot.py"
    txt = p.read_text(encoding="utf-8")

    if "async def cmd_rf_fresh(" not in txt:
        anchor = 'app.add_handler(CommandHandler("rf_price_top", cmd_rf_price_top))'
        assert anchor in txt, "rf_price_top handler anchor not found"
        func_code = '''

async def cmd_rf_fresh(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show the latest verified RF price check date and 10 freshest price snapshots."""
    priced = [
        m for m in CATALOG
        if int(m.get("price_verified_rub") or 0) > 0
        and isinstance(m.get("stores"), list)
        and len(m.get("stores")) > 0
    ]
    priced.sort(key=lambda x: (str(x.get("price_checked_at") or ""), -int(x.get("price_verified_rub") or 0)), reverse=True)
    if not priced:
        await update.message.reply_text("Зафиксированных цен РФ пока нет.")
        return
    latest = str(priced[0].get("price_checked_at") or "—")
    lines = [f"Свежие замеры цен РФ (всего {len(priced)} мод., последний замер: {latest}):"]
    for i, m in enumerate(priced[:10], 1):
        pr = int(m.get("price_verified_rub") or 0)
        dt = str(m.get("price_checked_at") or "")
        st = m["stores"][0]
        lines.append(f"{i}. {m.get('model')} — {pr:,} ₽ ({st.get('name')}, {dt}) | {st.get('url')}")
    await update.message.reply_text("\\n".join(lines))
'''
        idx_def = txt.find("def main(")
        assert idx_def != -1, "def main( not found"
        txt = txt[:idx_def] + func_code + "\n\n" + txt[idx_def:]
        txt = txt.replace(
            anchor,
            anchor + '\n    app.add_handler(CommandHandler("rf_fresh", cmd_rf_fresh))',
            1,
        )
        p.write_text(txt, encoding="utf-8")
        print("OK: patched bot/telegram_bot.py (added /rf_fresh)")


def patch_sw_and_ci() -> None:
    sw = ROOT / "sw.js"
    sw_txt = sw.read_text(encoding="utf-8")
    sw_txt = sw_txt.replace("monitor-db-cache-2026-11-30z277", "monitor-db-cache-2026-11-30z282")
    assert "monitor-db-cache-2026-11-30z282" in sw_txt, "sw.js bump failed"
    sw.write_text(sw_txt, encoding="utf-8")
    print("OK: bumped sw.js to monitor-db-cache-2026-11-30z282")

    pdc = ROOT / "scripts" / "pre_deploy_check.py"
    p_txt = pdc.read_text(encoding="utf-8")
    p_txt = p_txt.replace("monitor-db-cache-2026-11-30z277", "monitor-db-cache-2026-11-30z282")
    p_txt = p_txt.replace("== 105,", "== 108,")
    p_txt = p_txt.replace("== 106,", "== 109,")
    p_txt = p_txt.replace("expected 105", "expected 108")
    p_txt = p_txt.replace("expected 106", "expected 109")

    if "WINUI3_W282_FRESHNESS_BADGE_CSV_EXPORT" not in p_txt:
        anchor = '    print("\\nALL PRE-DEPLOY CHECKS PASSED!'
        assert anchor in p_txt, "pre_deploy_check final print anchor not found"
        gate = '''
    # Mega-Release Wave 278-282 checks: freshness badge + CSV verified price columns + 108 SEO pages (109 sitemap URLs) + /rf_fresh + sw.js z282
    with open("api/v1/verified_prices.json", "r", encoding="utf-8") as _f_vp282:
        _dvp282 = json.load(_f_vp282)
    assert int(_dvp282.get("count") or 0) >= 16, f"Expected >=16 verified prices in Wave 282, got {_dvp282.get('count')}"
    assert "WINUI3_W282_FRESHNESS_BADGE_CSV_EXPORT" in (_aj + _ae), "split JS missing Wave 282 marker"
    _idx_w282 = open("index.html", encoding="utf-8").read()
    assert "spnVerifiedFreshnessW282" in _idx_w282, "index.html missing Wave 282 freshness badge"
    _bot_txt282 = open("bot/telegram_bot.py", encoding="utf-8").read()
    assert "cmd_rf_fresh" in _bot_txt282, "bot/telegram_bot.py missing /rf_fresh"
    for _slug282 in ("direct-rf-27-4k-60hz", "direct-rf-oled-glossy", "direct-rf-va-curved-180hz"):
        assert os.path.exists(f"seo/{_slug282}/index.html"), f"Missing Wave 282 SEO page: {_slug282}"
    print(f"OK: Verified Mega-Release Wave 278-282 (verified_prices={_dvp282['count']}, 108 SEO pages, 109 sitemap URLs, freshness badge + CSV export, /rf_fresh, sw.js z282)")

'''
        p_txt = p_txt.replace(anchor, gate + anchor, 1)

    pdc.write_text(p_txt, encoding="utf-8")
    print("OK: patched scripts/pre_deploy_check.py (Wave 278-282)")


def main():
    patch_html()
    patch_build_database()
    patch_telegram_bot()
    patch_sw_and_ci()


if __name__ == "__main__":
    main()
