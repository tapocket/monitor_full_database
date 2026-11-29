#!/usr/bin/env python3
"""Apply Wave 236-240 code updates across:
- monitor_full_database.html:
  1. Add "USB-C + РФ" filter checkbox (#chkCatUsbcDirectRfW240 + #spnUsbcDirectRfCntW240) in Catalog.
  2. Add "Случайная в РФ" button (#btnRandomDirectRfW240) to open a random model with direct RF store links.
  3. Mobile compact direct-link styling (<=640px) + Wave 240 release label + marker WINUI3_W240_RANDOM_USBC_MOBILE_LINKS.
- build_database.py:
  1. api/v1/direct_rf_reviewed.json.
  2. Expand SEO cluster 81 -> 84 pages (direct-rf-24-fhd, direct-rf-27-4k, direct-rf-32-qhd; 85 sitemap URLs).
- bot/telegram_bot.py (/rf_24fhd, /rf_reviewed).
- sw.js (monitor-db-cache-2026-11-30z240).
- scripts/pre_deploy_check.py (Wave 236-240 CI gate).
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def patch_html():
    p = ROOT / "monitor_full_database.html"
    txt = p.read_text(encoding="utf-8")

    # 1. Add #chkCatUsbcDirectRfW240 & #btnRandomDirectRfW240 right after #chkCatReviewedDirectRfW235 label
    if "chkCatUsbcDirectRfW240" not in txt:
        anchor_lbl = 'Обзоры + РФ (<span id="spnRevDirectRfCntW235">0</span>)</label>'
        assert anchor_lbl in txt, "chkCatReviewedDirectRfW235 closing label not found"
        controls_w240 = (
            anchor_lbl
            + '\n <label class="inline-flex items-center gap-1.5 font-semibold text-slate-800 dark:text-slate-200 bg-slate-100 dark:bg-slate-800 border border-slate-300 dark:border-slate-600 px-2.5 py-1 rounded-lg cursor-pointer text-xs" title="Показать только модели с USB-C и прямой карточкой магазина РФ">'
            '<input type="checkbox" id="chkCatUsbcDirectRfW240" class="accent-blue-600" /> USB-C + РФ (<span id="spnUsbcDirectRfCntW240">0</span>)'
            '</label>'
            + '\n <button type="button" id="btnRandomDirectRfW240" class="px-2.5 py-1 rounded-lg border border-slate-300 dark:border-slate-600 bg-white dark:bg-slate-800 text-xs font-semibold text-blue-700 dark:text-blue-300 hover:border-blue-500 transition" title="Открыть паспорт случайного монитора с проверенной прямой карточкой магазина РФ">Случайная в РФ</button>'
        )
        txt = txt.replace(anchor_lbl, controls_w240, 1)

    # Wire #chkCatUsbcDirectRfW240 into renderCatalog filter
    if "onlyUsbcDirectRfW240" not in txt:
        var_anchor = 'const onlyRevDirectRfW235 = (document.getElementById("chkCatReviewedDirectRfW235") || {}).checked || false;'
        assert var_anchor in txt, "onlyRevDirectRfW235 var anchor not found"
        txt = txt.replace(
            var_anchor,
            var_anchor + '\n const onlyUsbcDirectRfW240 = (document.getElementById("chkCatUsbcDirectRfW240") || {}).checked || false;',
            1,
        )
        pred_anchor = 'if (onlyRevDirectRfW235 && !(Boolean(r.rev_url) && Array.isArray(r.stores) && r.stores.length > 0)) return false;'
        assert pred_anchor in txt, "onlyRevDirectRfW235 predicate anchor not found"
        txt = txt.replace(
            pred_anchor,
            pred_anchor + '\n if (onlyUsbcDirectRfW240 && !((/usb-c|type-c/i.test(String(r.ports || ""))) && Array.isArray(r.stores) && r.stores.length > 0)) return false;',
            1,
        )

    # 2. Add JS handlers for #chkCatUsbcDirectRfW240 & #btnRandomDirectRfW240 + mobile store-btn compaction
    if "WINUI3_W240_RANDOM_USBC_MOBILE_LINKS" not in txt:
        hook_anchor = 'setTimeout(initW235Enhancements, 380);'
        assert hook_anchor in txt, "initW235Enhancements timeout anchor not found"
        w240_js = """
  /* WINUI3_W240_RANDOM_USBC_MOBILE_LINKS */
  function initW240Enhancements() {
    try {
      if (typeof DB !== "undefined" && Array.isArray(DB.catalog)) {
        const usbcRfCnt = DB.catalog.filter(m => /usb-c|type-c/i.test(String(m.ports || "")) && Array.isArray(m.stores) && m.stores.length > 0).length;
        const spn = document.getElementById("spnUsbcDirectRfCntW240");
        if (spn) spn.textContent = usbcRfCnt;
      }
      const chk = document.getElementById("chkCatUsbcDirectRfW240");
      if (chk && !chk.dataset.w240Bound) {
        chk.dataset.w240Bound = "1";
        chk.addEventListener("change", () => { if (typeof renderCatalog === "function") renderCatalog(); });
      }
      const rst = document.getElementById("btnResetFilters");
      if (rst && !rst.dataset.w240Reset) {
        rst.dataset.w240Reset = "1";
        rst.addEventListener("click", () => {
          const c = document.getElementById("chkCatUsbcDirectRfW240");
          if (c) c.checked = false;
        });
      }
      if (!document.getElementById("styMobileStoreBtnsW240")) {
        const st = document.createElement("style");
        st.id = "styMobileStoreBtnsW240";
        st.textContent = "@media (max-width: 640px) { .winui-store-btn { padding: 2px 6px !important; font-size: 10px !important; } }";
        document.head.appendChild(st);
      }
    } catch (e) {}
  }
  document.addEventListener("click", ev => {
    const btn = ev.target && ev.target.closest ? ev.target.closest("#btnRandomDirectRfW240") : null;
    if (!btn || typeof DB === "undefined" || !Array.isArray(DB.catalog)) return;
    const pool = DB.catalog.filter(m => Array.isArray(m.stores) && m.stores.length > 0);
    if (!pool.length) return;
    const pick = pool[Math.floor(Math.random() * pool.length)];
    if (pick && typeof openModelModal === "function") openModelModal(Number(pick.id));
  });
  setTimeout(initW240Enhancements, 400);
"""
        txt = txt.replace(hook_anchor, hook_anchor + w240_js, 1)

    # 3. Update footer release label Wave 235 -> Wave 240
    txt = txt.replace("Релиз: <strong>Wave 235</strong>", "Релиз: <strong>Wave 240</strong>")

    p.write_text(txt, encoding="utf-8")
    print("OK: patched monitor_full_database.html (USB-C+RF filter, Random direct-RF button, mobile store-btn CSS, Wave 240)")


def patch_build_database():
    p = ROOT / "build_database.py"
    txt = p.read_text(encoding="utf-8")

    # 1. Add api/v1/direct_rf_reviewed.json
    if '"direct_rf_reviewed": "api/v1/direct_rf_reviewed.json"' not in txt:
        txt = txt.replace(
            '"direct_rf_qhd": "api/v1/direct_rf_qhd.json",',
            '"direct_rf_qhd": "api/v1/direct_rf_qhd.json",\n            "direct_rf_reviewed": "api/v1/direct_rf_reviewed.json",',
            1,
        )
        txt = txt.replace(
            'dump_j("direct_rf_qhd.json", direct_rf_qhd_rows)',
            'dump_j("direct_rf_qhd.json", direct_rf_qhd_rows)\n    direct_rf_reviewed_rows = [m for m in direct_rf_rows if bool(m.get("rev_url"))]\n    dump_j("direct_rf_reviewed.json", direct_rf_reviewed_rows)',
            1,
        )

    # 2. Expand SEO cluster 81 -> 84 pages (direct-rf-24-fhd, direct-rf-27-4k, direct-rf-32-qhd)
    if '"direct-rf-24-fhd"' not in txt:
        extra_seo = """        (
            "direct-rf-24-fhd",
            "24-дюймовые Full HD мониторы (100–360 Гц) с прямыми карточками РФ (2026)",
            "Топ-25 популярных 23.8″–24.5″ FHD мониторов для дома, офиса и киберспорта с проверенными прямыми ссылками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if 23.0 <= float(r.get("diag") or 0) <= 25.0 and "1920" in str(r.get("res") or "") and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-27-4k",
            "27-дюймовые 4K UHD мониторы (HiDPI 163 PPI) с прямыми карточками РФ (2026)",
            "Топ-25 сверхчётких 27″ 4K мониторов (QD-OLED, Mini-LED, IPS Black) для текста, Mac и игр с прямыми карточками РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if 26.0 <= float(r.get("diag") or 0) <= 28.5 and "3840" in str(r.get("res") or "") and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-32-qhd",
            "32-дюймовые QHD мониторы (2560×1440) с прямыми карточками РФ (2026)",
            "Топ-25 крупных 31.5″–32″ QHD мониторов для игр и работы с проверенными прямыми ссылками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if 31.0 <= float(r.get("diag") or 0) <= 32.5 and "2560" in str(r.get("res") or "") and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
"""
        anchor = '        (\n            "tests",'
        assert anchor in txt, "tests SEO anchor not found in build_database.py"
        txt = txt.replace(anchor, extra_seo + anchor, 1)

    p.write_text(txt, encoding="utf-8")
    print("OK: patched build_database.py (84 SEO pages + api/v1/direct_rf_reviewed.json)")


def patch_bot():
    p = ROOT / "bot" / "telegram_bot.py"
    txt = p.read_text(encoding="utf-8")

    if "async def cmd_rf_24fhd(" not in txt:
        extra_cmds = """

async def cmd_rf_24fhd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    \"\"\"Show top 24-inch Full HD monitors with verified direct RF store links.\"\"\"
    pool = [
        r for r in CATALOG
        if 23.0 <= float(r.get("diag") or 0) <= 25.0
        and "1920" in str(r.get("res") or "")
        and isinstance(r.get("stores"), list)
        and len(r.get("stores")) > 0
    ]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("max_hz") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("24″ Full HD мониторы с прямыми ссылками РФ не найдены.")
        return
    lines = ["Топ 24″ Full HD мониторов с прямыми карточками РФ:"]
    for i, m in enumerate(top, 1):
        st = m["stores"][0]
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}) — {st.get('name')}: {st.get('url')}")
    await update.message.reply_text("\\n".join(lines))


async def cmd_rf_reviewed(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    \"\"\"Show top RTINGS/TFTCentral reviewed monitors with verified direct RF store links.\"\"\"
    pool = [
        r for r in CATALOG
        if bool(r.get("rev_url"))
        and isinstance(r.get("stores"), list)
        and len(r.get("stores")) > 0
    ]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("Мониторы с обзорами и прямыми ссылками РФ не найдены.")
        return
    lines = ["Топ мониторов с независимыми замерами и прямыми карточками РФ:"]
    for i, m in enumerate(top, 1):
        st = m["stores"][0]
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}) — {st.get('name')}: {st.get('url')}")
    await update.message.reply_text("\\n".join(lines))
"""
        anchor = '    app.add_handler(CommandHandler("rf_color", cmd_rf_color))'
        assert anchor in txt, "cmd_rf_color anchor not found in bot/telegram_bot.py"
        txt = txt.replace("def main()", extra_cmds + "\n\ndef main()", 1)
        txt = txt.replace(
            anchor,
            anchor + '\n    app.add_handler(CommandHandler("rf_24fhd", cmd_rf_24fhd))\n    app.add_handler(CommandHandler("rf_reviewed", cmd_rf_reviewed))',
            1,
        )

    p.write_text(txt, encoding="utf-8")
    print("OK: patched bot/telegram_bot.py (/rf_24fhd, /rf_reviewed)")


def patch_sw():
    p = ROOT / "sw.js"
    txt = p.read_text(encoding="utf-8")
    txt = re.sub(
        r'const\s+CACHE_NAME\s*=\s*"monitor-db-cache-[^"]+";',
        'const CACHE_NAME = "monitor-db-cache-2026-11-30z240";',
        txt,
        count=1,
    )
    p.write_text(txt, encoding="utf-8")
    print("OK: bumped sw.js to z240")


def patch_pre_deploy():
    p = ROOT / "scripts" / "pre_deploy_check.py"
    txt = p.read_text(encoding="utf-8")

    txt = txt.replace("assert len(_seo_files) == 81,", "assert len(_seo_files) == 84,")
    txt = txt.replace("Expected 81 SEO pages", "Expected 84 SEO pages")
    txt = txt.replace("assert len(_sm_locs) == 82,", "assert len(_sm_locs) == 85,")
    txt = txt.replace("Expected 82 sitemap.xml URLs", "Expected 85 sitemap.xml URLs")
    txt = txt.replace("monitor-db-cache-2026-11-30z235", "monitor-db-cache-2026-11-30z240")
    txt = txt.replace("sw.js not bumped to z235", "sw.js not bumped to z240")

    w240_gate = """
    # Mega-Release Wave 236-240 checks: api/v1/direct_rf_reviewed.json, 84 SEO pages, 85 sitemap URLs, USB-C+RF filter, Random RF button, /rf_24fhd & /rf_reviewed, sw.js z240
    with open("api/v1/direct_rf_reviewed.json", "r", encoding="utf-8") as _f_drfrev:
        _ddrfrev = json.load(_f_drfrev)
    assert isinstance(_ddrfrev, list) and len(_ddrfrev) >= 350, f"api/v1/direct_rf_reviewed.json too small: {len(_ddrfrev)}"
    assert "WINUI3_W240_RANDOM_USBC_MOBILE_LINKS" in (_aj + _ae), "split JS missing Wave 240 marker"
    _idx_w240 = open("index.html", encoding="utf-8").read()
    assert "chkCatUsbcDirectRfW240" in _idx_w240 and "btnRandomDirectRfW240" in _idx_w240, "index.html missing Wave 240 controls"
    _bot_txt240 = open("bot/telegram_bot.py", encoding="utf-8").read()
    assert "cmd_rf_24fhd" in _bot_txt240 and "cmd_rf_reviewed" in _bot_txt240, "bot/telegram_bot.py missing /rf_24fhd or /rf_reviewed"
    print(f"OK: Verified Mega-Release Wave 236-240 (direct_rf_reviewed={len(_ddrfrev)}, 84 SEO pages, 85 sitemap URLs, USB-C+RF filter, Random RF button, /rf_24fhd & /rf_reviewed, sw.js z240)")
"""
    if "Wave 236-240 checks" not in txt:
        anchor = '    print("\\nALL PRE-DEPLOY CHECKS PASSED!'
        assert anchor in txt, "pre_deploy_check.py final print anchor not found"
        txt = txt.replace(anchor, w240_gate + "\n" + anchor, 1)

    p.write_text(txt, encoding="utf-8")
    print("OK: patched scripts/pre_deploy_check.py")


if __name__ == "__main__":
    patch_html()
    patch_build_database()
    patch_bot()
    patch_sw()
    patch_pre_deploy()
