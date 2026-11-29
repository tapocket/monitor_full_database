#!/usr/bin/env python3
"""Apply Wave 221-225 code updates across:
- monitor_full_database.html:
  1. Add "Копировать ссылки сравнения" button (#btnCopyCompareStoresW225) in #secCompare header.
  2. Show direct RF store links inside the "Мой монитор" comparison card.
  3. Update footer release label Wave 220 -> Wave 225 + marker WINUI3_W225_COMPARE_MYMON_LINKS.
- ../tapocket_github_io_root/index.html:
  1. Add quick link "С прямыми ссылками РФ" (#lnkRootDirectRfW225) to #divRootSeoLinksW175.
- build_database.py:
  1. api/v1/direct_rf_240hz.json.
  2. Expand SEO cluster 72 -> 75 pages (direct-rf-dp21, direct-rf-tandem-oled, direct-rf-ips-black; 76 sitemap URLs).
- bot/telegram_bot.py (/rf_dp21, /rf_tandem).
- sw.js (monitor-db-cache-2026-11-30z225).
- scripts/pre_deploy_check.py (Wave 221-225 CI gate).
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def patch_html():
    p = ROOT / "monitor_full_database.html"
    txt = p.read_text(encoding="utf-8")

    # 1. Add #btnCopyCompareStoresW225 button in #secCompare header
    if "btnCopyCompareStoresW225" not in txt:
        cmp_hdr_anchor = '<input type="checkbox" id="chkCompareDiffOnly" class="accent-indigo-600 w-4 h-4" />'
        assert cmp_hdr_anchor in txt, "chkCompareDiffOnly anchor not found"
        # Insert button right before the <label ...> wrapping chkCompareDiffOnly
        lbl_idx = txt.rfind('<label', 0, txt.index(cmp_hdr_anchor))
        assert lbl_idx != -1, "label before chkCompareDiffOnly not found"
        btn_html = (
            '<button type="button" id="btnCopyCompareStoresW225" '
            'class="px-3 py-1.5 rounded-lg border border-slate-300 dark:border-slate-600 bg-white dark:bg-slate-800 text-slate-800 dark:text-slate-100 hover:border-blue-500 font-semibold transition" '
            'title="Скопировать в буфер прямые ссылки РФ для всех сравниваемых моделей">Копировать ссылки сравнения</button>\n '
        )
        txt = txt[:lbl_idx] + btn_html + txt[lbl_idx:]

    # 2. Show direct RF store links inside "Мой монитор" card
    if "WINUI3_W225_COMPARE_MYMON_LINKS" not in txt:
        mymon_anchor = '<span>Матрица: <strong>${mine.ptype} → ${r.ptype}</strong></span>\n      </div>'
        assert mymon_anchor in txt, "My Monitor card matrix anchor not found"
        mymon_links = (
            '<span>Матрица: <strong>${mine.ptype} → ${r.ptype}</strong></span>\n      </div>\n'
            '      ${(Array.isArray(mine.stores) && mine.stores.length) ? `<div class="mt-1.5 flex flex-wrap items-center gap-1 text-[10px]"><span class="text-slate-500 dark:text-slate-400">Мой монитор в РФ:</span>${mine.stores.slice(0, 3).map(s => `<a href="${String(s.url || "").replace(/"/g, "&quot;")}" target="_blank" rel="noopener noreferrer" class="winui-store-btn px-1.5 py-0.5 rounded border border-slate-300 dark:border-slate-600 bg-white dark:bg-slate-900 font-semibold text-blue-700 dark:text-blue-300 hover:underline">${String(s.name || "Магазин").replace(/</g, "&lt;")}</a>`).join("")}</div>` : ""}'
        )
        txt = txt.replace(mymon_anchor, mymon_links, 1)

        # Wire #btnCopyCompareStoresW225 click handler
        hook_anchor = '/* Wave 220: Copy all direct RF store links for favorited models */'
        assert hook_anchor in txt, "Wave 220 comment anchor not found"
        w225_handler = """  /* WINUI3_W225_COMPARE_MYMON_LINKS: Copy all direct RF store links for compared models */
  document.addEventListener("click", ev => {
    const btn = ev.target && ev.target.closest ? ev.target.closest("#btnCopyCompareStoresW225") : null;
    if (!btn || typeof DB === "undefined" || typeof compareIds === "undefined") return;
    try {
      const items = Array.from(compareIds).map(id => DB.catalog.find(x => x.id === id)).filter(Boolean);
      const lines = [];
      items.forEach(m => {
        const sts = (Array.isArray(m.stores) ? m.stores : []).filter(s => s && s.url);
        if (sts.length) {
          lines.push(`${m.model}: ` + sts.map(s => `${s.name || "РФ"} — ${s.url}`).join(" | "));
        }
      });
      const out = lines.join("\\n");
      if (!out) {
        if (typeof showToast === "function") showToast("У выбранных в сравнении моделей пока нет прямых ссылок РФ");
        return;
      }
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(out).then(() => {
          if (typeof showToast === "function") showToast(`Скопированы прямые ссылки для ${lines.length} моделей из сравнения`);
        });
      }
    } catch (e) {}
  });
"""
        txt = txt.replace(hook_anchor, w225_handler + "\n  " + hook_anchor, 1)

    # 3. Update footer release label Wave 220 -> Wave 225
    txt = txt.replace("Релиз: <strong>Wave 220</strong>", "Релиз: <strong>Wave 225</strong>")

    p.write_text(txt, encoding="utf-8")
    print("OK: patched monitor_full_database.html (Copy Compare links, My Monitor direct RF links, Wave 225)")


def patch_root_showcase():
    p = ROOT.parent / "tapocket_github_io_root" / "index.html"
    txt = p.read_text(encoding="utf-8")
    if "lnkRootDirectRfW225" not in txt:
        anchor = '<span style="opacity:.75;font-weight:600;">Быстрые подборки:</span>'
        assert anchor in txt, "divRootSeoLinksW175 anchor not found in root index.html"
        add_link = (
            anchor
            + '\n      <a id="lnkRootDirectRfW225" href="./monitor_full_database/seo/direct-rf-27-qhd/" style="color:inherit;text-decoration:none;font-weight:600;">С прямыми ссылками РФ</a>'
            + '\n      <span style="opacity:.35;">•</span>'
        )
        txt = txt.replace(anchor, add_link, 1)
        p.write_text(txt, encoding="utf-8")
    print("OK: patched tapocket_github_io_root/index.html (#lnkRootDirectRfW225)")


def patch_build_database():
    p = ROOT / "build_database.py"
    txt = p.read_text(encoding="utf-8")

    # 1. Add api/v1/direct_rf_240hz.json
    if '"direct_rf_240hz": "api/v1/direct_rf_240hz.json"' not in txt:
        txt = txt.replace(
            '"direct_rf_kvm": "api/v1/direct_rf_kvm.json",',
            '"direct_rf_kvm": "api/v1/direct_rf_kvm.json",\n            "direct_rf_240hz": "api/v1/direct_rf_240hz.json",',
            1,
        )
        txt = txt.replace(
            'dump_j("direct_rf_kvm.json", direct_rf_kvm_rows)',
            'dump_j("direct_rf_kvm.json", direct_rf_kvm_rows)\n    direct_rf_240hz_rows = [m for m in direct_rf_rows if int(m.get("max_hz") or 0) >= 240]\n    dump_j("direct_rf_240hz.json", direct_rf_240hz_rows)',
            1,
        )

    # 2. Expand SEO cluster 72 -> 75 pages (direct-rf-dp21, direct-rf-tandem-oled, direct-rf-ips-black)
    if '"direct-rf-dp21"' not in txt:
        extra_seo = """        (
            "direct-rf-dp21",
            "Мониторы с DisplayPort 2.1 и прямыми проверенными карточками РФ (2026)",
            "Топ-25 мониторов с интерфейсом DisplayPort 2.1 (UHBR13.5 / UHBR20) без DSC и прямыми ссылками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if ("dp 2.1" in str(r.get("ports") or "").lower() or "displayport 2.1" in str(r.get("ports") or "").lower()) and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-tandem-oled",
            "Tandem OLED мониторы (4-го поколения) с прямыми карточками РФ (2026)",
            "Подборка новейших мониторов Primary RGB Tandem WOLED и 5-Layer Tandem QD-OLED с прямыми ссылками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if "tandem" in (str(r.get("ptype") or "") + " " + str(r.get("panel_gen") or "") + " " + str(r.get("pmodel") or "")).lower() and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-ips-black",
            "IPS Black мониторы (2000:1–3000:1) с прямыми карточками РФ (2026)",
            "Подборка высококонтрастных рабочих мониторов IPS Black для текста, кода и цветокоррекции с прямыми ссылками РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if "ips black" in (str(r.get("ptype") or "") + " " + str(r.get("pmodel") or "") + " " + str(r.get("comm") or "")).lower() and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
"""
        anchor = '        (\n            "tests",'
        assert anchor in txt, "tests SEO anchor not found in build_database.py"
        txt = txt.replace(anchor, extra_seo + anchor, 1)

    p.write_text(txt, encoding="utf-8")
    print("OK: patched build_database.py (75 SEO pages + api/v1/direct_rf_240hz.json)")


def patch_bot():
    p = ROOT / "bot" / "telegram_bot.py"
    txt = p.read_text(encoding="utf-8")

    if "async def cmd_rf_dp21(" not in txt:
        extra_cmds = """

async def cmd_rf_dp21(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    \"\"\"Show top DisplayPort 2.1 monitors with verified direct RF store links.\"\"\"
    pool = [
        r for r in CATALOG
        if ("dp 2.1" in str(r.get("ports") or "").lower() or "displayport 2.1" in str(r.get("ports") or "").lower())
        and isinstance(r.get("stores"), list)
        and len(r.get("stores")) > 0
    ]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("Мониторы с DisplayPort 2.1 и прямыми ссылками РФ не найдены.")
        return
    lines = ["Топ мониторов с DisplayPort 2.1 и прямыми карточками РФ:"]
    for i, m in enumerate(top, 1):
        st = m["stores"][0]
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}) — {st.get('name')}: {st.get('url')}")
    await update.message.reply_text("\\n".join(lines))


async def cmd_rf_tandem(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    \"\"\"Show top Tandem OLED monitors with verified direct RF store links.\"\"\"
    pool = [
        r for r in CATALOG
        if "tandem" in (str(r.get("ptype") or "") + " " + str(r.get("panel_gen") or "") + " " + str(r.get("pmodel") or "")).lower()
        and isinstance(r.get("stores"), list)
        and len(r.get("stores")) > 0
    ]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("Tandem OLED мониторы с прямыми ссылками РФ не найдены.")
        return
    lines = ["Топ Tandem OLED мониторов с прямыми карточками РФ:"]
    for i, m in enumerate(top, 1):
        st = m["stores"][0]
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}) — {st.get('name')}: {st.get('url')}")
    await update.message.reply_text("\\n".join(lines))
"""
        anchor = '    app.add_handler(CommandHandler("rf_glossy", cmd_rf_glossy))'
        assert anchor in txt, "cmd_rf_glossy anchor not found in bot/telegram_bot.py"
        txt = txt.replace("def main()", extra_cmds + "\n\ndef main()", 1)
        txt = txt.replace(
            anchor,
            anchor + '\n    app.add_handler(CommandHandler("rf_dp21", cmd_rf_dp21))\n    app.add_handler(CommandHandler("rf_tandem", cmd_rf_tandem))',
            1,
        )

    p.write_text(txt, encoding="utf-8")
    print("OK: patched bot/telegram_bot.py (/rf_dp21, /rf_tandem)")


def patch_sw():
    p = ROOT / "sw.js"
    txt = p.read_text(encoding="utf-8")
    txt = re.sub(
        r'const\s+CACHE_NAME\s*=\s*"monitor-db-cache-[^"]+";',
        'const CACHE_NAME = "monitor-db-cache-2026-11-30z225";',
        txt,
        count=1,
    )
    p.write_text(txt, encoding="utf-8")
    print("OK: bumped sw.js to z225")


def patch_pre_deploy():
    p = ROOT / "scripts" / "pre_deploy_check.py"
    txt = p.read_text(encoding="utf-8")

    txt = txt.replace("assert len(_seo_files) == 72,", "assert len(_seo_files) == 75,")
    txt = txt.replace("Expected 72 SEO pages", "Expected 75 SEO pages")
    txt = txt.replace("assert len(_sm_locs) == 73,", "assert len(_sm_locs) == 76,")
    txt = txt.replace("Expected 73 sitemap.xml URLs", "Expected 76 sitemap.xml URLs")
    txt = txt.replace("monitor-db-cache-2026-11-30z220", "monitor-db-cache-2026-11-30z225")
    txt = txt.replace("sw.js not bumped to z220", "sw.js not bumped to z225")

    w225_gate = """
    # Mega-Release Wave 221-225 checks: api/v1/direct_rf_240hz.json, 75 SEO pages, 76 sitemap URLs, Copy Compare links, My Monitor links, Root direct-RF link, /rf_dp21 & /rf_tandem, sw.js z225
    with open("api/v1/direct_rf_240hz.json", "r", encoding="utf-8") as _f_drf240:
        _ddrf240 = json.load(_f_drf240)
    assert isinstance(_ddrf240, list) and len(_ddrf240) >= 350, f"api/v1/direct_rf_240hz.json too small: {len(_ddrf240)}"
    assert "WINUI3_W225_COMPARE_MYMON_LINKS" in (_aj + _ae), "split JS missing Wave 225 marker"
    assert "btnCopyCompareStoresW225" in open("index.html", encoding="utf-8").read(), "index.html missing btnCopyCompareStoresW225"
    assert "lnkRootDirectRfW225" in open("../tapocket_github_io_root/index.html", encoding="utf-8").read(), "root index.html missing lnkRootDirectRfW225"
    _bot_txt225 = open("bot/telegram_bot.py", encoding="utf-8").read()
    assert "cmd_rf_dp21" in _bot_txt225 and "cmd_rf_tandem" in _bot_txt225, "bot/telegram_bot.py missing /rf_dp21 or /rf_tandem"
    print(f"OK: Verified Mega-Release Wave 221-225 (direct_rf_240hz={len(_ddrf240)}, 75 SEO pages, 76 sitemap URLs, Copy Compare & My Monitor links, Root direct-RF link, /rf_dp21 & /rf_tandem, sw.js z225)")
"""
    if "Wave 221-225 checks" not in txt:
        anchor = '    print("\\nALL PRE-DEPLOY CHECKS PASSED!'
        assert anchor in txt, "pre_deploy_check.py final print anchor not found"
        txt = txt.replace(anchor, w225_gate + "\n" + anchor, 1)

    p.write_text(txt, encoding="utf-8")
    print("OK: patched scripts/pre_deploy_check.py")


if __name__ == "__main__":
    patch_html()
    patch_root_showcase()
    patch_build_database()
    patch_bot()
    patch_sw()
    patch_pre_deploy()
