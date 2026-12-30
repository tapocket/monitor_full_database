#!/usr/bin/env python3
"""Wave 268-272 code updates:
1. monitor_full_database.html:
   - #mdlDetail min/max verified price range (when price_max_rub > price_min_rub)
   - #chkCatPriceDropW272 + #spnPriceDropCntW272 ("Снизилась цена ↓") filter wired to renderCatalog() & reset
   - Compare Markdown & CSV export include "Цена РФ (дата)" row with ↓/↑ delta
   - Live Finder card & Compare table header verified price badge injection (WINUI3_W272_PRICE_DROPS_COMPARE_FINDER)
   - Footer bump to Wave 272
2. build_database.py:
   - Emit api/v1/price_drops.json
   - Add 3 unique SEO pages: direct-rf-34-oled-uw, direct-rf-240hz-ips, direct-rf-miniled-qhd (99 -> 102 pages, 103 sitemap URLs)
3. bot/telegram_bot.py:
   - Add /rf_drops (cmd_rf_drops)
4. sw.js:
   - Bump cache to monitor-db-cache-2026-11-30z272
5. scripts/pre_deploy_check.py:
   - Update 99 -> 102, 100 -> 103, z267 -> z272, and add Wave 268-272 CI gate
"""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent


def patch_html() -> None:
    p = ROOT / "monitor_full_database.html"
    txt = p.read_text(encoding="utf-8")

    # 1. Modal #mdlDetail min/max range
    old_mdl = ''' const _mdlVpDelta = (_mdlVpRub > 0 && _mdlVpPrev > 0 && _mdlVpPrev !== _mdlVpRub)
   ? (_mdlVpRub < _mdlVpPrev ? ` <span class="text-emerald-600 dark:text-emerald-400 font-semibold" title="Снижение (было ${_mdlVpPrev.toLocaleString("ru-RU")} ₽)">↓</span>` : ` <span class="text-slate-500 dark:text-slate-400 font-semibold" title="Повышение (было ${_mdlVpPrev.toLocaleString("ru-RU")} ₽)">↑</span>`)
   : "";
 const dutyLine = !(Number(r.hand) > 0)
 ? (hasDirectStoreCard(r) && _mdlVpRub > 0 ? `<strong>${_mdlVpRub.toLocaleString("ru-RU")} ₽</strong>${_mdlVpDelta} (${_mdlVpStore}${_mdlVpDateFmt ? " • пров. " + _mdlVpDateFmt : ""})`'''

    new_mdl = ''' const _mdlVpMin = Number(r.price_min_rub || 0);
 const _mdlVpMax = Number(r.price_max_rub || 0);
 const _mdlVpRange = (_mdlVpMin > 0 && _mdlVpMax > _mdlVpMin) ? ` • диапазон: ${_mdlVpMin.toLocaleString("ru-RU")}–${_mdlVpMax.toLocaleString("ru-RU")} ₽` : "";
 const _mdlVpDelta = (_mdlVpRub > 0 && _mdlVpPrev > 0 && _mdlVpPrev !== _mdlVpRub)
   ? (_mdlVpRub < _mdlVpPrev ? ` <span class="text-emerald-600 dark:text-emerald-400 font-semibold" title="Снижение (было ${_mdlVpPrev.toLocaleString("ru-RU")} ₽)">↓</span>` : ` <span class="text-slate-500 dark:text-slate-400 font-semibold" title="Повышение (было ${_mdlVpPrev.toLocaleString("ru-RU")} ₽)">↑</span>`)
   : "";
 const dutyLine = !(Number(r.hand) > 0)
 ? (hasDirectStoreCard(r) && _mdlVpRub > 0 ? `<strong>${_mdlVpRub.toLocaleString("ru-RU")} ₽</strong>${_mdlVpDelta} (${_mdlVpStore}${_mdlVpDateFmt ? " • пров. " + _mdlVpDateFmt : ""}${_mdlVpRange})`'''

    if "_mdlVpRange" not in txt:
        assert old_mdl in txt, "Modal _mdlVpDelta anchor not found"
        txt = txt.replace(old_mdl, new_mdl, 1)

    # 2. Filter chip #chkCatPriceDropW272 + #spnPriceDropCntW272
    old_chip = '''С ценой РФ (<span id="spnVerifiedPriceCntW267">0</span>)</label>'''
    new_chip = '''С ценой РФ (<span id="spnVerifiedPriceCntW267">0</span>)</label>
 <label class="inline-flex items-center gap-1.5 font-semibold text-slate-800 dark:text-slate-200 bg-white dark:bg-slate-800 border border-slate-300 dark:border-slate-600 px-2.5 py-1 rounded-lg cursor-pointer text-xs" title="Показать только модели, у которых зафиксированная цена РФ снизилась относительно предыдущего замера"><input type="checkbox" id="chkCatPriceDropW272" class="accent-emerald-600" /> Снизилась цена ↓ (<span id="spnPriceDropCntW272">0</span>)</label>'''
    if "chkCatPriceDropW272" not in txt:
        assert old_chip in txt, "Filter bar W267 chip not found"
        txt = txt.replace(old_chip, new_chip, 1)

    # 3. Filter var + predicate
    old_var = ''' const onlyVerifiedPriceW267 = (document.getElementById("chkCatVerifiedPriceW267") || {}).checked || false;'''
    new_var = old_var + '''\n const onlyPriceDropW272 = (document.getElementById("chkCatPriceDropW272") || {}).checked || false;'''
    if "onlyPriceDropW272" not in txt:
        assert old_var in txt, "onlyVerifiedPriceW267 var not found"
        txt = txt.replace(old_var, new_var, 1)

    old_pred = '''if (onlyVerifiedPriceW267 && !(Number(r.price_verified_rub || 0) > 0 && hasDirectStoreCard(r))) return false;'''
    if "if (onlyPriceDropW272" not in txt:
        assert old_pred in txt, "onlyVerifiedPriceW267 predicate not found"
        txt = txt.replace(
            old_pred,
            old_pred + '\n if (onlyPriceDropW272 && !(Number(r.price_verified_rub || 0) > 0 && Number(r.price_prev_rub || 0) > 0 && Number(r.price_verified_rub || 0) < Number(r.price_prev_rub || 0))) return false;',
            1,
        )

    # 4. Compare Markdown & CSV export verified price row
    old_md_row = '''      ["Прямые ссылки РФ", ...items.map(m => (Array.isArray(m.stores) && m.stores.length) ? m.stores.map(s => `[${s.name || "Магазин"}](${s.url})`).join(", ") : "—")],'''
    new_md_row = '''      ["Цена РФ (дата)", ...items.map(m => { const pr = Number(m.price_verified_rub || 0); if (!pr) return "По ссылке"; const pv = Number(m.price_prev_rub || 0); const dl = (pv > 0 && pv !== pr) ? (pr < pv ? " ↓" : " ↑") : ""; const dt = String(m.price_checked_at || ""); return `${pr.toLocaleString("ru-RU")} ₽${dl}${dt ? " (" + dt + ")" : ""}`; })],\n''' + old_md_row
    if '["Цена РФ (дата)"' not in txt:
        assert old_md_row in txt, "Markdown export stores row not found"
        txt = txt.replace(old_md_row, new_md_row, 1)

    old_csv_row = '''      ["Прямые ссылки РФ", ...items.map(m => (Array.isArray(m.stores) && m.stores.length) ? m.stores.map(s => `${s.name || "Магазин"}: ${s.url}`).join(" | ") : "")],'''
    new_csv_row = '''      ["Цена РФ (дата)", ...items.map(m => { const pr = Number(m.price_verified_rub || 0); if (!pr) return "По ссылке"; const pv = Number(m.price_prev_rub || 0); const dl = (pv > 0 && pv !== pr) ? (pr < pv ? " ↓" : " ↑") : ""; const dt = String(m.price_checked_at || ""); return `${pr} ₽${dl}${dt ? " (" + dt + ")" : ""}`; })],\n''' + old_csv_row
    if txt.count('["Цена РФ (дата)"') < 2:
        assert old_csv_row in txt, "CSV export stores row not found"
        txt = txt.replace(old_csv_row, new_csv_row, 1)

    # 5. Footer bump Wave 267 -> Wave 272
    txt = txt.replace("<strong>Wave 267</strong>", "<strong>Wave 272</strong>")

    # 6. JS block: price drop filter + Finder/Compare live verified price pills
    marker = "WINUI3_W272_PRICE_DROPS_COMPARE_FINDER"
    if marker not in txt:
        anchor = "setTimeout(initW267VerifiedPriceFilter, 600);"
        assert anchor in txt, "initW267VerifiedPriceFilter anchor not found"
        js_w272 = anchor + '''
  /* WINUI3_W272_PRICE_DROPS_COMPARE_FINDER */
  function fmtVerifiedPricePillW272(m) {
    const pr = Number(m && m.price_verified_rub || 0);
    if (!pr || !Array.isArray(m.stores) || !m.stores.length) return "";
    const pv = Number(m.price_prev_rub || 0);
    const dtRaw = String(m.price_checked_at || "");
    const dtFmt = /^\\d{4}-\\d{2}-\\d{2}$/.test(dtRaw) ? dtRaw.split("-").reverse().join(".") : dtRaw;
    const stName = String(m.price_store || m.stores[0].name || "РФ");
    const delta = (pv > 0 && pv !== pr)
      ? (pr < pv
          ? `<span class="text-emerald-600 dark:text-emerald-400 font-semibold ml-0.5" title="Снижение (было ${pv.toLocaleString("ru-RU")} ₽)">↓</span>`
          : `<span class="text-slate-500 dark:text-slate-400 font-semibold ml-0.5" title="Повышение (было ${pv.toLocaleString("ru-RU")} ₽)">↑</span>`)
      : "";
    return `<span class="winui-vp-pill-w272 inline-flex items-center gap-0.5 text-[10px] font-semibold text-slate-800 dark:text-slate-100 bg-slate-100 dark:bg-slate-800 border border-slate-300 dark:border-slate-600 rounded px-1.5 py-0.5 mt-1">${pr.toLocaleString("ru-RU")} ₽${delta}<span class="font-normal text-slate-500 dark:text-slate-400">(${stName}${dtFmt ? " • " + dtFmt : ""})</span></span>`;
  }
  function annotateFinderAndComparePricesW272() {
    try {
      if (typeof DB === "undefined" || !Array.isArray(DB.catalog)) return;
      // Finder cards
      document.querySelectorAll(".fnd-open-btn[data-fnd-id]").forEach(btn => {
        if (btn.nextElementSibling && btn.nextElementSibling.classList && btn.nextElementSibling.classList.contains("winui-vp-pill-w272")) return;
        const m = DB.catalog.find(x => x.id === Number(btn.dataset.fndId));
        const pillHtml = fmtVerifiedPricePillW272(m);
        if (pillHtml) btn.insertAdjacentHTML("afterend", pillHtml);
      });
      // Compare header cells (via data-cmp-rm or matching compareIds)
      const cmpBox = document.getElementById("divCompareContent");
      if (cmpBox && typeof getCompareModelsW145 === "function") {
        const items = getCompareModelsW145();
        const ths = cmpBox.querySelectorAll("table thead th");
        if (ths.length >= items.length + 1) {
          items.forEach((m, i) => {
            const th = ths[i + 1];
            if (!th || th.querySelector(".winui-vp-pill-w272")) return;
            const pillHtml = fmtVerifiedPricePillW272(m);
            if (pillHtml) th.insertAdjacentHTML("beforeend", "<div>" + pillHtml + "</div>");
          });
        }
      }
    } catch (e) {}
  }
  function initW272PriceDropFilter() {
    try {
      if (typeof DB !== "undefined" && Array.isArray(DB.catalog)) {
        const dropCnt = DB.catalog.filter(m => Number(m.price_verified_rub || 0) > 0 && Number(m.price_prev_rub || 0) > 0 && Number(m.price_verified_rub || 0) < Number(m.price_prev_rub || 0)).length;
        const spn = document.getElementById("spnPriceDropCntW272");
        if (spn) spn.textContent = dropCnt;
      }
      const chk = document.getElementById("chkCatPriceDropW272");
      if (chk && !chk.dataset.w272Bound) {
        chk.dataset.w272Bound = "1";
        chk.addEventListener("change", () => { if (typeof renderCatalog === "function") renderCatalog(); });
      }
      const rst = document.getElementById("btnResetFilters");
      if (rst && !rst.dataset.w272Bound) {
        rst.dataset.w272Bound = "1";
        rst.addEventListener("click", () => {
          const c = document.getElementById("chkCatPriceDropW272");
          if (c) c.checked = false;
        });
      }
      if (!window.__w272OrigRenderFinder && typeof renderFinder === "function") {
        window.__w272OrigRenderFinder = renderFinder;
        renderFinder = function() {
          window.__w272OrigRenderFinder.apply(this, arguments);
          annotateFinderAndComparePricesW272();
        };
      }
      if (!window.__w272OrigRenderCompare && typeof renderCompare === "function") {
        window.__w272OrigRenderCompare = renderCompare;
        renderCompare = function() {
          window.__w272OrigRenderCompare.apply(this, arguments);
          annotateFinderAndComparePricesW272();
        };
      }
      annotateFinderAndComparePricesW272();
    } catch (e) {}
  }
  setTimeout(initW272PriceDropFilter, 220);
  setTimeout(initW272PriceDropFilter, 700);'''
        txt = txt.replace(anchor, js_w272, 1)

    p.write_text(txt, encoding="utf-8")
    print("OK: patched monitor_full_database.html (Wave 268-272)")


def patch_build_database() -> None:
    p = ROOT / "build_database.py"
    txt = p.read_text(encoding="utf-8")

    # 1. api/v1/price_drops.json in summary & emitter
    if '"price_drops": "api/v1/price_drops.json"' not in txt:
        old_s = '"verified_prices": "api/v1/verified_prices.json",'
        assert old_s in txt, "verified_prices summary entry not found"
        txt = txt.replace(
            old_s,
            old_s + '\n            "price_drops": "api/v1/price_drops.json",',
            1,
        )

    if 'dump_j("price_drops.json"' not in txt:
        old_e = '''    dump_j("verified_prices.json", {
        "updated_at": summary.get("generated_at") or "",
        "count": len(verified_price_rows),
        "items": verified_price_rows,
    })'''
        assert old_e in txt, "dump_j verified_prices.json anchor not found"
        new_e = old_e + '''
    price_drop_rows = [
        {
            **row,
            "drop_rub": int(row["price_prev_rub"]) - int(row["price_verified_rub"]),
        }
        for row in verified_price_rows
        if int(row.get("price_prev_rub") or 0) > 0 and int(row.get("price_verified_rub") or 0) < int(row.get("price_prev_rub") or 0)
    ]
    price_drop_rows.sort(key=lambda x: -x["drop_rub"])
    dump_j("price_drops.json", {
        "updated_at": summary.get("generated_at") or "",
        "count": len(price_drop_rows),
        "items": price_drop_rows,
    })'''
        txt = txt.replace(old_e, new_e, 1)

    # 2. 3 new unique SEO pages -> 102 pages, 103 sitemap URLs
    if '"direct-rf-34-oled-uw"' not in txt:
        old_seo = '''        (
            "direct-rf-white-setup",
            "Белые и серебристые мониторы с прямыми карточками РФ (2026)",
            "Топ-25 мониторов в белом или серебристом корпусе для светлых рабочих и игровых сетапов с проверенными ссылками РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if any(w in (str(r.get("model") or "") + " " + str(r.get("ergo") or "") + " " + str(r.get("comm") or "") + " " + str(r.get("use") or "")).lower() for w in ("white", "белый", "белом", "бел.", "silver", "серебр")) and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),'''
        assert old_seo in txt, "direct-rf-white-setup SEO anchor not found"
        new_seo = old_seo + '''
        (
            "direct-rf-34-oled-uw",
            "Широкоформатные 34″ OLED мониторы (3440×1440) с прямыми карточками РФ (2026)",
            "Топ-25 сверхшироких 34″ UWQHD QD-OLED и WOLED мониторов 21:9 с проверенными прямыми ссылками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if 33.5 <= float(r.get("diag_num") or 0) <= 35.0 and "oled" in (str(r.get("panel") or "") + " " + str(r.get("ptype") or "")).lower() and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-240hz-ips",
            "Игровые IPS мониторы 240 Гц+ с прямыми карточками РФ (2026)",
            "Топ-25 быстрых Fast IPS / IPS мониторов с частотой 240 Гц и выше для киберспорта и динамичных игр с прямыми ссылками РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if "ips" in str(r.get("panel") or "").lower() and "oled" not in str(r.get("panel") or "").lower() and int(r.get("max_hz") or 0) >= 240 and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-miniled-qhd",
            "Mini-LED QHD мониторы (27″–32″) с прямыми карточками РФ (2026)",
            "Топ-25 QHD мониторов с локальным затемнением Mini-LED для HDR-игр и фильмов с проверенными прямыми ссылками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if "2560" in str(r.get("res") or "") and any(k in (str(r.get("panel") or "") + " " + str(r.get("ptype") or "") + " " + str(r.get("use") or "")).lower() for k in ("mini-led", "miniled", "mini led", "fald")) and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),'''
        txt = txt.replace(old_seo, new_seo, 1)

    p.write_text(txt, encoding="utf-8")
    print("OK: patched build_database.py (api/v1/price_drops.json + 3 SEO pages -> 102)")


def patch_telegram_bot() -> None:
    p = ROOT / "bot" / "telegram_bot.py"
    txt = p.read_text(encoding="utf-8")

    if "async def cmd_rf_drops(" not in txt:
        anchor = 'app.add_handler(CommandHandler("rf_price", cmd_rf_price))'
        assert anchor in txt, "rf_price handler anchor not found"
        func_code = '''

async def cmd_rf_drops(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show models with a verified RF RUB price drop (or latest verified prices if no drops yet)."""
    drops = [
        m for m in CATALOG
        if int(m.get("price_verified_rub") or 0) > 0
        and int(m.get("price_prev_rub") or 0) > 0
        and int(m.get("price_verified_rub") or 0) < int(m.get("price_prev_rub") or 0)
        and isinstance(m.get("stores"), list)
        and len(m.get("stores")) > 0
    ]
    drops.sort(key=lambda x: -(int(x.get("price_prev_rub") or 0) - int(x.get("price_verified_rub") or 0)))
    if drops:
        lines = [f"Снижения зафиксированных цен РФ ({len(drops)} мод.):"]
        for i, m in enumerate(drops[:10], 1):
            pr = int(m.get("price_verified_rub") or 0)
            pv = int(m.get("price_prev_rub") or 0)
            diff = pv - pr
            dt = str(m.get("price_checked_at") or "")
            st = m["stores"][0]
            lines.append(f"{i}. {m.get('model')} — {pr:,} ₽ ↓ (-{diff:,} ₽, было {pv:,} ₽, {st.get('name')}, {dt}) | {st.get('url')}")
        await update.message.reply_text("\\n".join(lines))
        return
    priced = [m for m in CATALOG if int(m.get("price_verified_rub") or 0) > 0 and isinstance(m.get("stores"), list) and len(m.get("stores")) > 0]
    priced.sort(key=lambda x: str(x.get("price_checked_at") or ""), reverse=True)
    lines = ["Снижений относительно предыдущего замера пока нет. Последние зафиксированные цены РФ:"]
    for i, m in enumerate(priced[:8], 1):
        pr = int(m.get("price_verified_rub") or 0)
        dt = str(m.get("price_checked_at") or "")
        st = m["stores"][0]
        lines.append(f"{i}. {m.get('model')} — {pr:,} ₽ ({st.get('name')}, пров. {dt}) | {st.get('url')}")
    await update.message.reply_text("\\n".join(lines))
'''
        idx_def = txt.find("def main(")
        assert idx_def != -1, "def main( not found in telegram_bot.py"
        txt = txt[:idx_def] + func_code + "\n\n" + txt[idx_def:]
        txt = txt.replace(
            anchor,
            anchor + '\n    app.add_handler(CommandHandler("rf_drops", cmd_rf_drops))',
            1,
        )
        p.write_text(txt, encoding="utf-8")
        print("OK: patched bot/telegram_bot.py (added /rf_drops)")


def patch_sw_and_ci() -> None:
    sw = ROOT / "sw.js"
    sw_txt = sw.read_text(encoding="utf-8")
    sw_txt = sw_txt.replace("monitor-db-cache-2026-11-30z267", "monitor-db-cache-2026-11-30z272")
    assert "monitor-db-cache-2026-11-30z272" in sw_txt, "sw.js bump failed"
    sw.write_text(sw_txt, encoding="utf-8")
    print("OK: bumped sw.js to monitor-db-cache-2026-11-30z272")

    pdc = ROOT / "scripts" / "pre_deploy_check.py"
    p_txt = pdc.read_text(encoding="utf-8")
    p_txt = p_txt.replace("monitor-db-cache-2026-11-30z267", "monitor-db-cache-2026-11-30z272")
    p_txt = p_txt.replace("== 99,", "== 102,")
    p_txt = p_txt.replace("== 100,", "== 103,")
    p_txt = p_txt.replace("expected 99", "expected 102")
    p_txt = p_txt.replace("expected 100", "expected 103")

    if "WINUI3_W272_PRICE_DROPS_COMPARE_FINDER" not in p_txt:
        anchor = '    print("\\nALL PRE-DEPLOY CHECKS PASSED!'
        assert anchor in p_txt, "pre_deploy_check final print anchor not found"
        gate = '''
    # Mega-Release Wave 268-272 checks: Compare/Finder verified prices + min/max in modal + #chkCatPriceDropW272 + api/v1/price_drops.json + 102 SEO pages (103 sitemap URLs) + /rf_drops + sw.js z272
    with open("api/v1/price_drops.json", "r", encoding="utf-8") as _f_pd272:
        _dpd272 = json.load(_f_pd272)
    assert isinstance(_dpd272, dict) and isinstance(_dpd272.get("items"), list), "api/v1/price_drops.json invalid"
    with open("api/v1/verified_prices.json", "r", encoding="utf-8") as _f_vp272:
        _dvp272 = json.load(_f_vp272)
    assert int(_dvp272.get("count") or 0) >= 8, f"Expected >=8 verified prices in Wave 272, got {_dvp272.get('count')}"
    assert "WINUI3_W272_PRICE_DROPS_COMPARE_FINDER" in (_aj + _ae), "split JS missing Wave 272 marker"
    assert "price_min_rub" in (_aj + _ae) and "Цена РФ (дата)" in (_aj + _ae), "split JS missing min/max or Compare export verified price row"
    _idx_w272 = open("index.html", encoding="utf-8").read()
    assert "chkCatPriceDropW272" in _idx_w272 and "spnPriceDropCntW272" in _idx_w272, "index.html missing Wave 272 filter controls"
    _bot_txt272 = open("bot/telegram_bot.py", encoding="utf-8").read()
    assert "cmd_rf_drops" in _bot_txt272, "bot/telegram_bot.py missing /rf_drops"
    for _slug272 in ("direct-rf-34-oled-uw", "direct-rf-240hz-ips", "direct-rf-miniled-qhd"):
        assert os.path.exists(f"seo/{_slug272}/index.html"), f"Missing Wave 272 SEO page: {_slug272}"
    print(f"OK: Verified Mega-Release Wave 268-272 (verified_prices={_dvp272['count']}, price_drops={_dpd272['count']}, 102 SEO pages, 103 sitemap URLs, Compare/Finder prices + min/max + drop filter, /rf_drops, sw.js z272)")

'''
        p_txt = p_txt.replace(anchor, gate + anchor, 1)

    pdc.write_text(p_txt, encoding="utf-8")
    print("OK: patched scripts/pre_deploy_check.py (Wave 268-272)")


def main():
    patch_html()
    patch_build_database()
    patch_telegram_bot()
    patch_sw_and_ci()


if __name__ == "__main__":
    main()
