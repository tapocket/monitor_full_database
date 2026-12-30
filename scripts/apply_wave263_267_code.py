#!/usr/bin/env python3
"""Wave 263-267 code updates:
1. monitor_full_database.html:
   - Verified price delta badge (↓ green / ↑ neutral) in catalog rows
   - Verified price + check date + delta inside #mdlDetail modal (dutyLine)
   - #chkCatVerifiedPriceW267 + #spnVerifiedPriceCntW267 ("С ценой РФ") filter
   - Footer bump to Wave 267 + marker WINUI3_W267_PRICE_DELTA_MODAL_FILTER
2. build_database.py:
   - Emit api/v1/verified_prices.json
   - Add 3 unique SEO pages: direct-rf-32-4k-ips, direct-rf-27-qhd-ips, direct-rf-white-setup (96 -> 99 pages, 100 sitemap URLs)
3. bot/telegram_bot.py:
   - Add /rf_price <модель> (cmd_rf_price) showing verified RUB price + check date + delta + direct RF links
4. sw.js:
   - Bump cache to monitor-db-cache-2026-11-30z267
5. scripts/pre_deploy_check.py:
   - Update SEO/sitemap/sw expectations (99 / 100 / z267) and add Wave 263-267 CI gate
"""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent


def patch_html() -> None:
    p = ROOT / "monitor_full_database.html"
    txt = p.read_text(encoding="utf-8")

    # 1. Catalog price delta ↓/↑
    old_vp = ''' const _vpRub = Number(r.price_verified_rub || 0);
 const _vpDateRaw = String(r.price_checked_at || "");
 const _vpDateFmt = /^\\d{4}-\\d{2}-\\d{2}$/.test(_vpDateRaw) ? _vpDateRaw.split("-").reverse().join(".") : _vpDateRaw;
 const _vpStore = String(r.price_store || (Array.isArray(r.stores) && r.stores[0] ? r.stores[0].name : "РФ"));
 const statusLbl = (hasDirect && _vpRub > 0)
   ? `<span class="font-bold text-slate-900 dark:text-white">${_vpRub.toLocaleString("ru-RU")} ₽</span><span class="text-[10px] font-normal text-slate-500 dark:text-slate-400 ml-1">(${_vpStore}${_vpDateFmt ? " • пров. " + _vpDateFmt : ""})</span>`
   : (hasDirect ? "Цена в магазине по ссылке" : "Нет прямой ссылки");'''

    new_vp = ''' const _vpRub = Number(r.price_verified_rub || 0);
 const _vpPrev = Number(r.price_prev_rub || 0);
 const _vpDateRaw = String(r.price_checked_at || "");
 const _vpDateFmt = /^\\d{4}-\\d{2}-\\d{2}$/.test(_vpDateRaw) ? _vpDateRaw.split("-").reverse().join(".") : _vpDateRaw;
 const _vpStore = String(r.price_store || (Array.isArray(r.stores) && r.stores[0] ? r.stores[0].name : "РФ"));
 const _vpDelta = (_vpRub > 0 && _vpPrev > 0 && _vpPrev !== _vpRub)
   ? (_vpRub < _vpPrev
       ? `<span class="text-[10px] font-semibold text-emerald-600 dark:text-emerald-400 ml-1" title="Цена снизилась (было ${_vpPrev.toLocaleString("ru-RU")} ₽)">↓</span>`
       : `<span class="text-[10px] font-semibold text-slate-500 dark:text-slate-400 ml-1" title="Цена выросла (было ${_vpPrev.toLocaleString("ru-RU")} ₽)">↑</span>`)
   : "";
 const statusLbl = (hasDirect && _vpRub > 0)
   ? `<span class="font-bold text-slate-900 dark:text-white">${_vpRub.toLocaleString("ru-RU")} ₽</span>${_vpDelta}<span class="text-[10px] font-normal text-slate-500 dark:text-slate-400 ml-1">(${_vpStore}${_vpDateFmt ? " • пров. " + _vpDateFmt : ""})</span>`
   : (hasDirect ? "Цена в магазине по ссылке" : "Нет прямой ссылки");'''

    if "price_prev_rub" not in txt:
        assert old_vp in txt, "Catalog _vpRub block not found"
        txt = txt.replace(old_vp, new_vp, 1)

    # 2. Modal #mdlDetail verified price + date + delta
    old_mdl = ''' const dutyLine = !(Number(r.hand) > 0)
 ? (hasDirectStoreCard(r) ? `<strong>0 ₽</strong> — цена уточняется п'''
    new_mdl = ''' const _mdlVpRub = Number(r.price_verified_rub || 0);
 const _mdlVpPrev = Number(r.price_prev_rub || 0);
 const _mdlVpDateRaw = String(r.price_checked_at || "");
 const _mdlVpDateFmt = /^\\d{4}-\\d{2}-\\d{2}$/.test(_mdlVpDateRaw) ? _mdlVpDateRaw.split("-").reverse().join(".") : _mdlVpDateRaw;
 const _mdlVpStore = String(r.price_store || (Array.isArray(r.stores) && r.stores[0] ? r.stores[0].name : "РФ"));
 const _mdlVpDelta = (_mdlVpRub > 0 && _mdlVpPrev > 0 && _mdlVpPrev !== _mdlVpRub)
   ? (_mdlVpRub < _mdlVpPrev ? ` <span class="text-emerald-600 dark:text-emerald-400 font-semibold" title="Снижение (было ${_mdlVpPrev.toLocaleString("ru-RU")} ₽)">↓</span>` : ` <span class="text-slate-500 dark:text-slate-400 font-semibold" title="Повышение (было ${_mdlVpPrev.toLocaleString("ru-RU")} ₽)">↑</span>`)
   : "";
 const dutyLine = !(Number(r.hand) > 0)
 ? (hasDirectStoreCard(r) && _mdlVpRub > 0 ? `<strong>${_mdlVpRub.toLocaleString("ru-RU")} ₽</strong>${_mdlVpDelta} (${_mdlVpStore}${_mdlVpDateFmt ? " • пров. " + _mdlVpDateFmt : ""})` : hasDirectStoreCard(r) ? `<strong>0 ₽</strong> — цена уточняется п'''

    if "_mdlVpRub" not in txt:
        assert old_mdl in txt, "Modal dutyLine anchor not found"
        txt = txt.replace(old_mdl, new_mdl, 1)

    # 3. Filter chip #chkCatVerifiedPriceW267 + #spnVerifiedPriceCntW267
    old_chip = '''Mini-LED + РФ (<span id="spnMiniLedDirectRfCntW255">0</span>)</label>'''
    new_chip = '''Mini-LED + РФ (<span id="spnMiniLedDirectRfCntW255">0</span>)</label>
 <label class="inline-flex items-center gap-1.5 font-semibold text-slate-800 dark:text-slate-200 bg-white dark:bg-slate-800 border border-slate-300 dark:border-slate-600 px-2.5 py-1 rounded-lg cursor-pointer text-xs" title="Показать только мониторы с зафиксированной ценой РФ в рублях и датой проверки"><input type="checkbox" id="chkCatVerifiedPriceW267" class="accent-blue-600" /> С ценой РФ (<span id="spnVerifiedPriceCntW267">0</span>)</label>'''

    if "chkCatVerifiedPriceW267" not in txt:
        assert old_chip in txt, "Filter bar chip anchor not found"
        txt = txt.replace(old_chip, new_chip, 1)

    # 4. Filter var + predicate
    old_var = ''' const onlyMiniLedDirectRfW255 = (document.getElementById("chkCatMiniLedDirectRfW255") || {}).checked || false;'''
    new_var = old_var + '''\n const onlyVerifiedPriceW267 = (document.getElementById("chkCatVerifiedPriceW267") || {}).checked || false;'''
    if "onlyVerifiedPriceW267" not in txt:
        assert old_var in txt, "onlyMiniLedDirectRfW255 var not found"
        txt = txt.replace(old_var, new_var, 1)

    old_pred = '''if (onlyMiniLedDirectRfW255 && (!isMiniLedRow(r) || !hasDirectStoreCard(r))) return false;'''
    if old_pred not in txt:
        # fallback regex search for onlyMiniLedDirectRfW255 predicate
        m_pred = re.search(r'if\s*\(\s*onlyMiniLedDirectRfW255[^\n]+return false;', txt)
        assert m_pred, "onlyMiniLedDirectRfW255 predicate not found"
        old_pred = m_pred.group(0)
    if "if (onlyVerifiedPriceW267" not in txt:
        txt = txt.replace(
            old_pred,
            old_pred + '\n if (onlyVerifiedPriceW267 && !(Number(r.price_verified_rub || 0) > 0 && hasDirectStoreCard(r))) return false;',
            1,
        )

    # 5. Footer bump Wave 262 -> Wave 267
    txt = txt.replace("<strong>Wave 262</strong>", "<strong>Wave 267</strong>")

    # 6. Init JS block + marker WINUI3_W267_PRICE_DELTA_MODAL_FILTER
    marker = "WINUI3_W267_PRICE_DELTA_MODAL_FILTER"
    if marker not in txt:
        anchor = "setTimeout(initW262CompactFilterBar, 450);"
        if anchor not in txt:
            m_a = re.search(r'setTimeout\(initW262CompactFilterBar,\s*\d+\);', txt)
            assert m_a, "initW262CompactFilterBar setTimeout anchor not found"
            anchor = m_a.group(0)
        js_w267 = anchor + '''
  /* WINUI3_W267_PRICE_DELTA_MODAL_FILTER */
  function initW267VerifiedPriceFilter() {
    try {
      if (typeof DB !== "undefined" && Array.isArray(DB.catalog)) {
        const vpCnt = DB.catalog.filter(m => Number(m.price_verified_rub || 0) > 0 && Array.isArray(m.stores) && m.stores.length > 0).length;
        const spn = document.getElementById("spnVerifiedPriceCntW267");
        if (spn) spn.textContent = vpCnt;
      }
      const chk = document.getElementById("chkCatVerifiedPriceW267");
      if (chk && !chk.dataset.w267Bound) {
        chk.dataset.w267Bound = "1";
        chk.addEventListener("change", () => { if (typeof renderCatalog === "function") renderCatalog(); });
      }
      const rst = document.getElementById("btnResetFilters");
      if (rst && !rst.dataset.w267Bound) {
        rst.dataset.w267Bound = "1";
        rst.addEventListener("click", () => {
          const c = document.getElementById("chkCatVerifiedPriceW267");
          if (c) c.checked = false;
        });
      }
    } catch (e) {}
  }
  setTimeout(initW267VerifiedPriceFilter, 180);
  setTimeout(initW267VerifiedPriceFilter, 600);'''
        txt = txt.replace(anchor, js_w267, 1)

    p.write_text(txt, encoding="utf-8")
    print("OK: patched monitor_full_database.html (Wave 263-267)")


def patch_build_database() -> None:
    p = ROOT / "build_database.py"
    txt = p.read_text(encoding="utf-8")

    # 1. api/v1/verified_prices.json in summary & emitter
    if '"verified_prices": "api/v1/verified_prices.json"' not in txt:
        old_s = '"direct_rf_pivot": "api/v1/direct_rf_pivot.json",'
        assert old_s in txt, "direct_rf_pivot summary entry not found"
        txt = txt.replace(
            old_s,
            old_s + '\n            "verified_prices": "api/v1/verified_prices.json",',
            1,
        )

    if 'dump_j("verified_prices.json"' not in txt:
        old_e = 'dump_j("direct_rf_pivot.json", direct_rf_pivot_rows)'
        assert old_e in txt, "dump_j direct_rf_pivot.json not found"
        new_e = old_e + '''
    verified_price_rows = [
        {
            "id": m.get("id"),
            "brand": m.get("brand"),
            "model": m.get("model"),
            "year": m.get("year"),
            "price_verified_rub": int(m.get("price_verified_rub") or 0),
            "price_prev_rub": int(m.get("price_prev_rub") or 0),
            "price_checked_at": m.get("price_checked_at") or "",
            "price_store": m.get("price_store") or "",
            "stores": m.get("stores") or [],
        }
        for m in cat
        if int(m.get("price_verified_rub") or 0) > 0 and isinstance(m.get("stores"), list) and len(m.get("stores")) > 0
    ]
    verified_price_rows.sort(key=lambda x: x["price_verified_rub"])
    dump_j("verified_prices.json", {
        "updated_at": today,
        "count": len(verified_price_rows),
        "items": verified_price_rows,
    })'''
        txt = txt.replace(old_e, new_e, 1)

    # 2. Add 3 unique SEO pages -> 99 SEO pages, 100 sitemap URLs
    if '"direct-rf-32-4k-ips"' not in txt:
        old_seo = '''        (
            "direct-rf-budget-fhd",
            "Доступные Full HD мониторы 100–200 Гц (24″–27″) с прямыми карточками РФ (2026)",
            "Топ-25 популярных FHD IPS/VA мониторов 100–200 Гц для дома, учёбы и игр с проверенными прямыми ссылками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if "1920" in str(r.get("res") or "") and 100 <= int(r.get("max_hz") or 0) <= 200 and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),'''
        assert old_seo in txt, "direct-rf-budget-fhd SEO anchor not found"
        new_seo = old_seo + '''
        (
            "direct-rf-32-4k-ips",
            "Мониторы 32″ 4K IPS с прямыми карточками магазинов РФ (2026)",
            "Топ-25 31.5–32″ 4K UHD IPS мониторов для работы, цвета и универсальных игр с проверенными прямыми ссылками РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if 31.0 <= float(r.get("diag_num") or 0) <= 32.5 and "3840" in str(r.get("res") or "") and "ips" in str(r.get("panel") or "").lower() and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-27-qhd-ips",
            "Мониторы 27″ QHD IPS 144–240 Гц с прямыми карточками РФ (2026)",
            "Топ-25 золотого стандарта 27″ 2560×1440 Fast IPS / IPS 144–240 Гц с проверенными прямыми ссылками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if 26.5 <= float(r.get("diag_num") or 0) <= 27.5 and "2560" in str(r.get("res") or "") and "ips" in str(r.get("panel") or "").lower() and 144 <= int(r.get("max_hz") or 0) <= 240 and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-white-setup",
            "Белые и серебристые мониторы с прямыми карточками РФ (2026)",
            "Топ-25 мониторов в белом или серебристом корпусе для светлых рабочих и игровых сетапов с проверенными ссылками РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if any(w in (str(r.get("model") or "") + " " + str(r.get("ergo") or "") + " " + str(r.get("comm") or "") + " " + str(r.get("use") or "")).lower() for w in ("white", "белый", "белом", "бел.", "silver", "серебр")) and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),'''
        txt = txt.replace(old_seo, new_seo, 1)

    p.write_text(txt, encoding="utf-8")
    print("OK: patched build_database.py (api/v1/verified_prices.json + 3 SEO pages -> 99)")


def patch_telegram_bot() -> None:
    p = ROOT / "bot" / "telegram_bot.py"
    txt = p.read_text(encoding="utf-8")

    if "async def cmd_rf_price(" not in txt:
        anchor = 'app.add_handler(CommandHandler("rf_budget", cmd_rf_budget))'
        assert anchor in txt, "rf_budget handler anchor not found"
        func_code = '''

async def cmd_rf_price(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show last verified RF RUB price, check date, delta, and direct RF links for a model."""
    q = " ".join(context.args).strip().lower() if context.args else ""
    if not q:
        priced = [m for m in CATALOG if int(m.get("price_verified_rub") or 0) > 0 and isinstance(m.get("stores"), list) and len(m.get("stores")) > 0]
        priced.sort(key=lambda x: int(x.get("price_verified_rub") or 0))
        if not priced:
            await update.message.reply_text("Укажите модель: /rf_price <модель> (например, /rf_price AOC Q27G41XMN).")
            return
        lines = [f"Зафиксированные цены РФ ({len(priced)} мод., используйте /rf_price <модель> для поиска):"]
        for i, m in enumerate(priced[:10], 1):
            pr = int(m.get("price_verified_rub") or 0)
            prev = int(m.get("price_prev_rub") or 0)
            delta = " ↓" if (prev > 0 and pr < prev) else (" ↑" if (prev > 0 and pr > prev) else "")
            dt = str(m.get("price_checked_at") or "")
            st_name = str(m.get("price_store") or m["stores"][0].get("name") or "РФ")
            st_url = m["stores"][0].get("url") or ""
            lines.append(f"{i}. {m.get('model')} — {pr:,} ₽{delta} ({st_name}, пров. {dt}) | {st_url}")
        await update.message.reply_text("\\n".join(lines))
        return

    matches = [m for m in CATALOG if q in (str(m.get("brand") or "") + " " + str(m.get("model") or "")).lower()]
    if not matches:
        await update.message.reply_text(f"Модель по запросу «{q}» не найдена в базе.")
        return
    lines = [f"Цены и прямые ссылки РФ по запросу «{q}»:"]
    for i, m in enumerate(matches[:6], 1):
        stores = [s for s in (m.get("stores") or []) if isinstance(s, dict) and s.get("url")]
        pr = int(m.get("price_verified_rub") or 0)
        prev = int(m.get("price_prev_rub") or 0)
        dt = str(m.get("price_checked_at") or "")
        st_name = str(m.get("price_store") or (stores[0].get("name") if stores else "РФ"))
        if pr > 0 and stores:
            delta = f" ↓ (было {prev:,} ₽)" if (prev > 0 and pr < prev) else (f" ↑ (было {prev:,} ₽)" if (prev > 0 and pr > prev) else "")
            price_line = f"{pr:,} ₽{delta} ({st_name}, пров. {dt})"
        elif stores:
            price_line = "Цена в магазине по ссылке"
        else:
            price_line = "Нет прямой ссылки РФ"
        links = " | ".join(f"{s.get('name')}: {s.get('url')}" for s in stores[:3])
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}) — {price_line}" + (f"\\n   {links}" if links else ""))
    await update.message.reply_text("\\n".join(lines))
'''
        # Insert function before def main() or before app.add_handler
        idx_def = txt.find("def main(")
        assert idx_def != -1, "def main( not found in telegram_bot.py"
        txt = txt[:idx_def] + func_code + "\n\n" + txt[idx_def:]
        txt = txt.replace(
            anchor,
            anchor + '\n    app.add_handler(CommandHandler("rf_price", cmd_rf_price))',
            1,
        )
        p.write_text(txt, encoding="utf-8")
        print("OK: patched bot/telegram_bot.py (added /rf_price)")


def patch_sw_and_ci() -> None:
    sw = ROOT / "sw.js"
    sw_txt = sw.read_text(encoding="utf-8")
    assert "monitor-db-cache-2026-11-30z262" in sw_txt or "monitor-db-cache-2026-11-30z267" in sw_txt, "sw.js cache version unexpected"
    sw_txt = sw_txt.replace("monitor-db-cache-2026-11-30z262", "monitor-db-cache-2026-11-30z267")
    sw.write_text(sw_txt, encoding="utf-8")
    print("OK: bumped sw.js to monitor-db-cache-2026-11-30z267")

    pdc = ROOT / "scripts" / "pre_deploy_check.py"
    p_txt = pdc.read_text(encoding="utf-8")
    p_txt = p_txt.replace("monitor-db-cache-2026-11-30z262", "monitor-db-cache-2026-11-30z267")
    p_txt = p_txt.replace("== 96,", "== 99,")
    p_txt = p_txt.replace("== 97,", "== 100,")
    p_txt = p_txt.replace("expected 96", "expected 99")
    p_txt = p_txt.replace("expected 97", "expected 100")

    if "WINUI3_W267_PRICE_DELTA_MODAL_FILTER" not in p_txt:
        anchor = '    print("\\nALL PRE-DEPLOY CHECKS PASSED!'
        assert anchor in p_txt, "pre_deploy_check final print anchor not found"
        gate = '''
    # Mega-Release Wave 263-267 checks: price delta ↓/↑ + modal verified price + #chkCatVerifiedPriceW267 + api/v1/verified_prices.json + 99 SEO pages (100 sitemap URLs) + /rf_price + sw.js z267
    with open("api/v1/verified_prices.json", "r", encoding="utf-8") as _f_vp267:
        _dvp267 = json.load(_f_vp267)
    assert isinstance(_dvp267, dict) and int(_dvp267.get("count") or 0) >= 5 and isinstance(_dvp267.get("items"), list), "api/v1/verified_prices.json invalid"
    assert "WINUI3_W267_PRICE_DELTA_MODAL_FILTER" in (_aj + _ae), "split JS missing Wave 267 marker"
    assert "price_prev_rub" in (_aj + _ae), "split JS missing price_prev_rub delta support"
    _idx_w267 = open("index.html", encoding="utf-8").read()
    assert "chkCatVerifiedPriceW267" in _idx_w267 and "spnVerifiedPriceCntW267" in _idx_w267, "index.html missing Wave 267 filter controls"
    _bot_txt267 = open("bot/telegram_bot.py", encoding="utf-8").read()
    assert "cmd_rf_price" in _bot_txt267, "bot/telegram_bot.py missing /rf_price"
    for _slug267 in ("direct-rf-32-4k-ips", "direct-rf-27-qhd-ips", "direct-rf-white-setup"):
        assert os.path.exists(f"seo/{_slug267}/index.html"), f"Missing Wave 267 SEO page: {_slug267}"
    print(f"OK: Verified Mega-Release Wave 263-267 (verified_prices={_dvp267['count']}, 99 SEO pages, 100 sitemap URLs, price delta + modal + filter, /rf_price, sw.js z267)")

'''
        p_txt = p_txt.replace(anchor, gate + anchor, 1)

    pdc.write_text(p_txt, encoding="utf-8")
    print("OK: patched scripts/pre_deploy_check.py (Wave 263-267)")


def main():
    patch_html()
    patch_build_database()
    patch_telegram_bot()
    patch_sw_and_ci()


if __name__ == "__main__":
    main()
