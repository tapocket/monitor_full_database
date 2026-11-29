#!/usr/bin/env python3
"""Apply Jubilee Wave 196-200 code updates across:
- monitor_full_database.html:
  1. Direct clickable RF store links inside buildSimilar2025PlusHtml (sim-store-links-w200).
  2. #btnCopyModelStoresW200 button inside #divModalDirectLinksW195.
  3. Store count badges ("N магаз.") in #divCompareContent column headers.
  4. Wave 200 footer release label.
- build_database.py (api/v1/direct_rf_2025_2026.json + 60 SEO pages / 61 sitemap URLs)
- bot/telegram_bot.py (/rf_4k, /rf_qhd)
- sw.js (monitor-db-cache-2026-11-30z200)
- scripts/pre_deploy_check.py (Jubilee Wave 196-200 CI gate with direct_rf >= 1300)
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def patch_html():
    p = ROOT / "monitor_full_database.html"
    txt = p.read_text(encoding="utf-8")

    # 1. Add direct clickable RF store links inside buildSimilar2025PlusHtml cards
    if "sim-store-links-w200" not in txt:
        sim_anchor = '<div class="text-[10px] text-slate-500 dark:text-slate-400">${x.year} • ${x.hz} • ${x.ptype}</div></button>'
        assert sim_anchor in txt, "buildSimilar2025PlusHtml anchor not found"
        sim_links = (
            '${(Array.isArray(x.stores) && x.stores.length) ? `<div class="sim-store-links-w200 flex flex-wrap gap-1 mt-1">${x.stores.slice(0, 3).map(s => `<a href="${String(s.url || "").replace(/"/g, "&quot;")}" target="_blank" rel="noopener noreferrer" onclick="event.stopPropagation()" class="px-1.5 py-0.5 rounded border border-slate-300 dark:border-slate-600 bg-slate-50 dark:bg-slate-800 text-[9px] font-semibold text-blue-700 dark:text-sky-300 hover:underline">${String(s.name || "Магазин").replace(/</g, "&lt;")} ↗</a>`).join("")}</div>` : ""}'
        )
        txt = txt.replace(sim_anchor, sim_anchor + sim_links, 1)

    # 2. Add #btnCopyModelStoresW200 button inside #divModalDirectLinksW195 header
    if 'id="btnCopyModelStoresW200"' not in txt:
        hdr_anchor = '<span class="text-xs font-bold text-slate-900 dark:text-slate-100">Прямые проверенные ссылки на модель</span>\n        ${cntBadge}'
        assert hdr_anchor in txt, "divModalDirectLinksW195 header anchor not found"
        copy_btn = (
            '<span class="text-xs font-bold text-slate-900 dark:text-slate-100">Прямые проверенные ссылки на модель</span>\n'
            '        <div class="flex items-center gap-1.5">${cntBadge}<button type="button" id="btnCopyModelStoresW200" data-mdl-id="${r.id}" class="px-2 py-0.5 rounded border border-slate-300 dark:border-slate-600 bg-white dark:bg-slate-900 text-[10px] font-semibold text-slate-700 dark:text-slate-200 hover:border-blue-500 transition" title="Скопировать все проверенные ссылки этой модели">Копировать ссылки</button></div>'
        )
        txt = txt.replace(hdr_anchor, copy_btn, 1)

    # 3. Update footer release label Wave 195 -> Wave 200
    txt = txt.replace("Релиз: <strong>Wave 195</strong>", "Релиз: <strong>Wave 200</strong>")

    # 4. Add Wave 200 JS module: copy all model links + compare column store-count badges
    if "WINUI3_W200_LINKS_COPY_AND_COMPARE_BADGES" not in txt:
        w200_js = """
/* WINUI3_W200_LINKS_COPY_AND_COMPARE_BADGES */
(function() {
  document.addEventListener("click", ev => {
    const t = ev.target && ev.target.closest ? ev.target : null;
    if (!t) return;
    const cp = t.closest("#btnCopyModelStoresW200");
    if (cp && typeof DB !== "undefined" && Array.isArray(DB.catalog)) {
      const mid = Number(cp.dataset.mdlId || window._w175CurrentMdlId || 0);
      const rec = DB.catalog.find(x => x.id === mid);
      if (rec) {
        const lines = [`${rec.brand} ${rec.model}:`];
        (rec.stores || []).forEach(s => {
          if (s && s.url) lines.push(`- ${s.name || "Магазин"}: ${s.url}`);
        });
        if (rec.rev_url) lines.push(`- Обзор (${rec.rev_auth || "Ссылка"}): ${rec.rev_url}`);
        const payload = lines.join("\\n");
        if (navigator.clipboard && navigator.clipboard.writeText) {
          navigator.clipboard.writeText(payload).catch(() => {});
        }
        const orig = cp.textContent;
        cp.textContent = "Скопировано";
        setTimeout(() => { cp.textContent = orig; }, 1600);
      }
    }
  });

  function annotateCompareHeaderStoreBadgesW200() {
    try {
      const box = document.getElementById("divCompareContent");
      if (!box || typeof compareIds === "undefined" || typeof DB === "undefined") return;
      const ths = Array.from(box.querySelectorAll("thead th"));
      if (ths.length < 2) return;
      const items = Array.from(compareIds).map(id => DB.catalog.find(x => x.id === id)).filter(Boolean);
      items.forEach((it, idx) => {
        const th = ths[idx + 1];
        if (!th || th.querySelector(".cmp-store-cnt-w200")) return;
        const cnt = Array.isArray(it.stores) ? it.stores.length : 0;
        if (cnt > 0) {
          const b = document.createElement("span");
          b.className = "cmp-store-cnt-w200 inline-block ml-1 px-1.5 py-0.5 rounded bg-slate-200 dark:bg-slate-700 text-[10px] font-semibold text-slate-700 dark:text-slate-200 align-middle";
          b.textContent = `${cnt} магаз.`;
          th.appendChild(b);
        }
      });
    } catch (e) {}
  }

  function initW200Observer() {
    const box = document.getElementById("divCompareContent");
    if (box && typeof MutationObserver !== "undefined" && !box.dataset.w200Obs) {
      box.dataset.w200Obs = "1";
      new MutationObserver(() => annotateCompareHeaderStoreBadgesW200()).observe(box, { childList: true, subtree: true });
      annotateCompareHeaderStoreBadgesW200();
    }
  }

  setTimeout(initW200Observer, 300);
})();
"""
        idx_end = txt.rfind("</script>")
        assert idx_end != -1, "closing </script> not found"
        txt = txt[:idx_end] + w200_js + "\n" + txt[idx_end:]

    p.write_text(txt, encoding="utf-8")
    print("OK: patched monitor_full_database.html (sim-store-links-w200, #btnCopyModelStoresW200, compare store badges, Wave 200 footer)")


def patch_build_database():
    p = ROOT / "build_database.py"
    txt = p.read_text(encoding="utf-8")

    # 1. Add api/v1/direct_rf_2025_2026.json
    if '"direct_rf_2025_2026": "api/v1/direct_rf_2025_2026.json"' not in txt:
        txt = txt.replace(
            '"direct_rf": "api/v1/direct_rf.json",',
            '"direct_rf": "api/v1/direct_rf.json",\n            "direct_rf_2025_2026": "api/v1/direct_rf_2025_2026.json",',
            1,
        )
        txt = txt.replace(
            'dump_j("direct_rf.json", direct_rf_rows)',
            'dump_j("direct_rf.json", direct_rf_rows)\n    direct_rf_25_26_rows = [m for m in direct_rf_rows if int(m.get("year") or 0) >= 2025]\n    dump_j("direct_rf_2025_2026.json", direct_rf_25_26_rows)',
            1,
        )

    # 2. Expand SEO cluster 57 -> 60 pages (direct-rf-qhd, direct-rf-ultrawide, direct-rf-usbc)
    if '"direct-rf-qhd"' not in txt:
        extra_seo = """        (
            "direct-rf-qhd",
            "QHD-мониторы (2560×1440) с прямыми проверенными карточками в РФ (2026)",
            "Топ-25 актуальных QHD 2K мониторов (QD-OLED, WOLED, Fast IPS и Mini-LED) с прямыми ссылками на карточки магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if "2560" in str(r.get("res") or "") and int(r.get("year") or 0) >= 2024 and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-ultrawide",
            "Ultrawide мониторы (21:9 и 32:9) с прямыми карточками в РФ (2026)",
            "Топ-25 сверхшироких мониторов 34″–49″ (3440×1440, 5120×1440, 5120×2160) с проверенными прямыми карточками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if ("3440" in str(r.get("res") or "") or "5120" in str(r.get("res") or "")) and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-usbc",
            "Мониторы с USB-C / Thunderbolt и прямыми карточками в РФ (2026)",
            "Топ-25 рабочих и универсальных мониторов 2024–2026 с подключением по USB-C / Thunderbolt и прямыми ссылками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if int(r.get("year") or 0) >= 2024 and re.search(r"(usb-c|type-c|thunderbolt)", str(r.get("ports") or ""), re.I) and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
"""
        anchor = '        (\n            "tests",'
        assert anchor in txt, "tests SEO anchor not found in build_database.py"
        txt = txt.replace(anchor, extra_seo + anchor, 1)

    p.write_text(txt, encoding="utf-8")
    print("OK: patched build_database.py (60 SEO pages + api/v1/direct_rf_2025_2026.json)")


def patch_bot():
    p = ROOT / "bot" / "telegram_bot.py"
    txt = p.read_text(encoding="utf-8")

    if "async def cmd_rf_4k(" not in txt:
        extra_cmds = """

async def cmd_rf_4k(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    \"\"\"Show top 4K monitors with verified direct RF store links.\"\"\"
    pool = [
        r for r in CATALOG
        if "3840" in str(r.get("res") or "")
        and int(r.get("year") or 0) >= 2024
        and isinstance(r.get("stores"), list)
        and len(r.get("stores")) > 0
    ]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("4K-мониторы с прямыми ссылками РФ не найдены.")
        return
    lines = ["Топ 4K-мониторов 2024–2026 с прямыми карточками РФ:"]
    for i, m in enumerate(top, 1):
        st = m["stores"][0]
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('hz')}, {m.get('ptype')}) — {st.get('name')}: {st.get('url')}")
    await update.message.reply_text("\\n".join(lines))


async def cmd_rf_qhd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    \"\"\"Show top QHD 2560x1440 monitors with verified direct RF store links.\"\"\"
    pool = [
        r for r in CATALOG
        if "2560" in str(r.get("res") or "")
        and int(r.get("year") or 0) >= 2024
        and isinstance(r.get("stores"), list)
        and len(r.get("stores")) > 0
    ]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("QHD-мониторы с прямыми ссылками РФ не найдены.")
        return
    lines = ["Топ QHD-мониторов 2024–2026 с прямыми карточками РФ:"]
    for i, m in enumerate(top, 1):
        st = m["stores"][0]
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('hz')}, {m.get('ptype')}) — {st.get('name')}: {st.get('url')}")
    await update.message.reply_text("\\n".join(lines))
"""
        anchor = '    app.add_handler(CommandHandler("rf_miniled", cmd_rf_miniled))'
        assert anchor in txt, "cmd_rf_miniled anchor not found in bot/telegram_bot.py"
        txt = txt.replace("def main()", extra_cmds + "\n\ndef main()", 1)
        txt = txt.replace(
            anchor,
            anchor + '\n    app.add_handler(CommandHandler("rf_4k", cmd_rf_4k))\n    app.add_handler(CommandHandler("rf_qhd", cmd_rf_qhd))',
            1,
        )

    p.write_text(txt, encoding="utf-8")
    print("OK: patched bot/telegram_bot.py (/rf_4k, /rf_qhd)")


def patch_sw():
    p = ROOT / "sw.js"
    txt = p.read_text(encoding="utf-8")
    txt = re.sub(
        r'const\s+CACHE_NAME\s*=\s*"monitor-db-cache-[^"]+";',
        'const CACHE_NAME = "monitor-db-cache-2026-11-30z200";',
        txt,
        count=1,
    )
    p.write_text(txt, encoding="utf-8")
    print("OK: bumped sw.js to z200")


def patch_pre_deploy():
    p = ROOT / "scripts" / "pre_deploy_check.py"
    txt = p.read_text(encoding="utf-8")

    txt = txt.replace("assert len(_seo_files) == 57,", "assert len(_seo_files) == 60,")
    txt = txt.replace("Expected 57 SEO pages", "Expected 60 SEO pages")
    txt = txt.replace("assert len(_sm_locs) == 58,", "assert len(_sm_locs) == 61,")
    txt = txt.replace("Expected 58 sitemap.xml URLs", "Expected 61 sitemap.xml URLs")
    txt = txt.replace("monitor-db-cache-2026-11-30z195", "monitor-db-cache-2026-11-30z200")
    txt = txt.replace("sw.js not bumped to z195", "sw.js not bumped to z200")

    w200_gate = """
    # Jubilee Mega-Release Wave 196-200 checks: direct_rf >= 1300, api/v1/direct_rf_2025_2026.json, 60 SEO pages, 61 sitemap URLs, Similar direct links, Copy all model links, Compare store badges, /rf_4k & /rf_qhd, sw.js z200
    assert len(_ddrf) >= 1300, f"Wave 200 milestone not met: direct_rf={len(_ddrf)} < 1300"
    with open("api/v1/direct_rf_2025_2026.json", "r", encoding="utf-8") as _f_drf25:
        _ddrf25 = json.load(_f_drf25)
    assert isinstance(_ddrf25, list) and len(_ddrf25) >= 500, f"api/v1/direct_rf_2025_2026.json too small: {len(_ddrf25)}"
    for _tok200 in ("WINUI3_W200_LINKS_COPY_AND_COMPARE_BADGES", "btnCopyModelStoresW200", "sim-store-links-w200", "cmp-store-cnt-w200"):
        assert _tok200 in (_aj + _ae), f"split JS missing Wave 200 token {_tok200}"
    _bot_txt200 = open("bot/telegram_bot.py", encoding="utf-8").read()
    assert "cmd_rf_4k" in _bot_txt200 and "cmd_rf_qhd" in _bot_txt200, "bot/telegram_bot.py missing /rf_4k or /rf_qhd"
    print(f"OK: Verified Jubilee Wave 196-200 (direct_rf={len(_ddrf)} >= 1300, rf_25_26={len(_ddrf25)}, 60 SEO pages, 61 sitemap URLs, Similar store links, Copy all links, Compare badges, /rf_4k & /rf_qhd, sw.js z200)")
"""
    if "Jubilee Mega-Release Wave 196-200 checks" not in txt:
        anchor = '    print("\\nALL PRE-DEPLOY CHECKS PASSED!'
        assert anchor in txt, "pre_deploy_check.py final print anchor not found"
        txt = txt.replace(anchor, w200_gate + "\n" + anchor, 1)

    p.write_text(txt, encoding="utf-8")
    print("OK: patched scripts/pre_deploy_check.py")


if __name__ == "__main__":
    patch_html()
    patch_build_database()
    patch_bot()
    patch_sw()
    patch_pre_deploy()
