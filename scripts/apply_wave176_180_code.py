#!/usr/bin/env python3
"""Apply Wave 176-180 code updates across:
- monitor_full_database.html (#chkCatReviewedOnlyW180, #btnMdlPrevW180/#spnMdlPosW180/#btnMdlNextW180, #btnCopyModelUrlW180, #model=<id> deep-link, Wave 180 footer)
- build_database.py (api/v1/dual_mode.json + 48 SEO pages / 49 sitemap URLs)
- bot/telegram_bot.py (/dualmode, /hdr1000)
- sw.js (monitor-db-cache-2026-11-30z180)
- scripts/pre_deploy_check.py (Wave 176-180 CI gate)
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def patch_html():
    p = ROOT / "monitor_full_database.html"
    txt = p.read_text(encoding="utf-8")

    # 1. Add #chkCatReviewedOnlyW180 right after #chkCatActive2024Plus label
    if 'id="chkCatReviewedOnlyW180"' not in txt:
        anchor_chk = '<input type="checkbox" id="chkCatActive2024Plus" class="accent-blue-600" /> Актуальные 2024–2026\n </label>'
        assert anchor_chk in txt, "chkCatActive2024Plus label anchor not found"
        rev_chk = (
            '\n <label class="inline-flex items-center gap-1.5 font-semibold text-slate-800 dark:text-slate-200 bg-slate-100 dark:bg-slate-800 border border-slate-300 dark:border-slate-600 px-2.5 py-1 rounded-lg cursor-pointer text-xs" title="Показать только модели с прямыми инструментальными обзорами RTINGS или TFTCentral">\n'
            ' <input type="checkbox" id="chkCatReviewedOnlyW180" class="accent-blue-600" /> Обзор RTINGS / TFTCentral\n'
            ' </label>'
        )
        txt = txt.replace(anchor_chk, anchor_chk + rev_chk, 1)

    # 2. Wire onlyReviewedProW180 in renderCatalog() filter logic
    if "onlyReviewedProW180" not in txt:
        anchor_var = 'const onlyActive2024Plus = (document.getElementById("chkCatActive2024Plus") || {}).checked || false;'
        assert anchor_var in txt, "onlyActive2024Plus var anchor not found"
        txt = txt.replace(
            anchor_var,
            anchor_var + '\n const onlyReviewedProW180 = (document.getElementById("chkCatReviewedOnlyW180") || {}).checked || false;',
            1,
        )
        anchor_flt = 'if (onlyActive2024Plus && Number(r.year || 0) < 2024) return false;'
        assert anchor_flt in txt, "onlyActive2024Plus filter anchor not found"
        txt = txt.replace(
            anchor_flt,
            anchor_flt + '\n if (onlyReviewedProW180 && !/rtings|tftcentral/i.test(String(r.rev_url || "") + " " + String(r.rev_auth || ""))) return false;',
            1,
        )

    # 3. Add #btnMdlPrevW180, #spnMdlPosW180, #btnMdlNextW180 right before #btnModalCompareToggle in #mdlDetail header
    if 'id="btnMdlPrevW180"' not in txt:
        anchor_hdr = '<button id="btnModalCompareToggle"'
        assert anchor_hdr in txt, "btnModalCompareToggle anchor not found"
        nav_btns = (
            '<div class="inline-flex items-center gap-1 mr-1">'
            '<button id="btnMdlPrevW180" type="button" class="px-2 py-1 rounded bg-slate-800 hover:bg-slate-700 border border-slate-700 text-slate-100 text-xs font-semibold transition" title="Предыдущая модель в списке (клавиша ←)">←</button>'
            '<span id="spnMdlPosW180" class="px-1.5 text-[11px] font-mono text-slate-300 select-none">—</span>'
            '<button id="btnMdlNextW180" type="button" class="px-2 py-1 rounded bg-slate-800 hover:bg-slate-700 border border-slate-700 text-slate-100 text-xs font-semibold transition" title="Следующая модель в списке (клавиша →)">→</button>'
            '</div>\n '
        )
        txt = txt.replace(anchor_hdr, nav_btns + anchor_hdr, 1)

    # 4. Add #btnCopyModelUrlW180 right before #btnCopyForumSpecW140 in #mdlQuickNav
    if 'id="btnCopyModelUrlW180"' not in txt:
        anchor_cp = '<button type="button" id="btnCopyForumSpecW140"'
        assert anchor_cp in txt, "btnCopyForumSpecW140 anchor not found"
        url_btn = (
            '<button type="button" id="btnCopyModelUrlW180" data-mdl-id="${r.id}" '
            'class="px-2 py-0.5 rounded bg-slate-100 hover:bg-slate-200 dark:bg-slate-800 dark:hover:bg-slate-700 text-slate-800 dark:text-slate-100 border border-slate-300 dark:border-slate-600 transition" '
            'title="Скопировать прямую ссылку на эту карточку монитора">Ссылка на карточку</button>` +\n `'
        )
        txt = txt.replace(anchor_cp, url_btn + anchor_cp, 1)

    # 5. Update footer release label Wave 175 -> Wave 180
    txt = txt.replace("Релиз: <strong>Wave 175</strong>", "Релиз: <strong>Wave 180</strong>")

    # 6. Add Wave 180 JS module: modal prev/next buttons + position indicator + copy model URL + #model=<id> deep-link + reviewed-only filter listener
    if "WINUI3_W180_REVIEW_FILTER_NAV_AND_SHARE" not in txt:
        w180_js = """
/* WINUI3_W180_REVIEW_FILTER_NAV_AND_SHARE */
(function() {
  function updateW180ModalPosition() {
    try {
      const spn = document.getElementById("spnMdlPosW180");
      const prevBtn = document.getElementById("btnMdlPrevW180");
      const nextBtn = document.getElementById("btnMdlNextW180");
      if (!spn) return;
      const btns = Array.from(document.querySelectorAll("#tblCatalogBody .mdl-open-btn[data-mdl-id]"));
      let curId = Number(window._w175CurrentMdlId || 0);
      if (!curId) {
        const cp = document.getElementById("btnCopyModelUrlW180");
        if (cp && cp.dataset && cp.dataset.mdlId) curId = Number(cp.dataset.mdlId);
      }
      const idx = btns.findIndex(b => Number(b.dataset.mdlId || 0) === curId);
      if (idx === -1 || btns.length === 0) {
        spn.textContent = "—";
        if (prevBtn) prevBtn.disabled = true;
        if (nextBtn) nextBtn.disabled = true;
        return;
      }
      spn.textContent = `${idx + 1} / ${btns.length}`;
      if (prevBtn) prevBtn.disabled = idx <= 0;
      if (nextBtn) nextBtn.disabled = idx >= btns.length - 1;
    } catch (e) {}
  }

  function stepW180Modal(delta) {
    const btns = Array.from(document.querySelectorAll("#tblCatalogBody .mdl-open-btn[data-mdl-id]"));
    if (btns.length < 2) return;
    let curId = Number(window._w175CurrentMdlId || 0);
    if (!curId) {
      const cp = document.getElementById("btnCopyModelUrlW180");
      if (cp && cp.dataset && cp.dataset.mdlId) curId = Number(cp.dataset.mdlId);
    }
    const idx = btns.findIndex(b => Number(b.dataset.mdlId || 0) === curId);
    if (idx === -1) return;
    const nextIdx = idx + delta;
    if (nextIdx < 0 || nextIdx >= btns.length) return;
    const target = btns[nextIdx];
    window._w175CurrentMdlId = Number(target.dataset.mdlId || 0);
    target.click();
    setTimeout(updateW180ModalPosition, 30);
  }

  document.addEventListener("click", ev => {
    const t = ev.target && ev.target.closest ? ev.target : null;
    if (!t) return;
    if (t.closest(".mdl-open-btn[data-mdl-id]")) {
      setTimeout(updateW180ModalPosition, 40);
    }
    if (t.closest("#btnMdlPrevW180")) {
      ev.preventDefault();
      stepW180Modal(-1);
    }
    if (t.closest("#btnMdlNextW180")) {
      ev.preventDefault();
      stepW180Modal(1);
    }
    const cpBtn = t.closest("#btnCopyModelUrlW180");
    if (cpBtn) {
      const mid = Number(cpBtn.dataset.mdlId || window._w175CurrentMdlId || 0);
      if (mid) {
        const shareUrl = `${window.location.origin}${window.location.pathname}#model=${mid}`;
        if (navigator.clipboard && navigator.clipboard.writeText) {
          navigator.clipboard.writeText(shareUrl).catch(() => {});
        }
        const orig = cpBtn.textContent;
        cpBtn.textContent = "Ссылка скопирована";
        setTimeout(() => { cpBtn.textContent = orig; }, 1600);
      }
    }
  });

  document.addEventListener("keydown", ev => {
    if (ev.key === "ArrowLeft" || ev.key === "ArrowRight") {
      setTimeout(updateW180ModalPosition, 50);
    }
  });

  function initW180Controls() {
    const chk = document.getElementById("chkCatReviewedOnlyW180");
    if (chk && !chk.dataset.w180Bound) {
      chk.dataset.w180Bound = "1";
      chk.addEventListener("change", () => {
        if (typeof renderCatalog === "function") renderCatalog();
      });
    }
    const rst = document.getElementById("btnResetFilters");
    if (rst && !rst.dataset.w180Bound) {
      rst.dataset.w180Bound = "1";
      rst.addEventListener("click", () => {
        const c = document.getElementById("chkCatReviewedOnlyW180");
        if (c) c.checked = false;
      });
    }
    // Deep-link support: #model=<id>
    try {
      const m = String(window.location.hash || "").match(/model=(\d+)/);
      if (m) {
        const targetId = Number(m[1]);
        const btn = document.querySelector(`#tblCatalogBody .mdl-open-btn[data-mdl-id="${targetId}"]`);
        if (btn) {
          window._w175CurrentMdlId = targetId;
          btn.click();
        }
      }
    } catch (e) {}
  }

  setTimeout(initW180Controls, 220);
})();
"""
        idx_end = txt.rfind("</script>")
        assert idx_end != -1, "closing </script> not found"
        txt = txt[:idx_end] + w180_js + "\n" + txt[idx_end:]

    p.write_text(txt, encoding="utf-8")
    print("OK: patched monitor_full_database.html (#chkCatReviewedOnlyW180, modal prev/next + X/N, #btnCopyModelUrlW180, Wave 180 footer)")


def patch_build_database():
    p = ROOT / "build_database.py"
    txt = p.read_text(encoding="utf-8")

    # 1. Add api/v1/dual_mode.json
    if '"dual_mode": "api/v1/dual_mode.json"' not in txt:
        txt = txt.replace(
            '"reviewed_pro": "api/v1/reviewed_pro.json",',
            '"reviewed_pro": "api/v1/reviewed_pro.json",\n            "dual_mode": "api/v1/dual_mode.json",',
            1,
        )
        txt = txt.replace(
            'dump_j("reviewed_pro.json", reviewed_pro_rows)',
            'dump_j("reviewed_pro.json", reviewed_pro_rows)\n    dual_mode_rows = [m for m in (master.get("catalog") or []) if re.search(r"(dual[\\s-]?mode|480\\s*гц.*4k|4k.*480|320\\s*гц.*4k|4k.*320|fhd\\s*480|fhd\\s*320|360\\s*гц.*4k|240/480|160/320)", " ".join(str(m.get(k) or "") for k in ("hz","comm","ver","panel_gen","oem","use")), re.I)]\n    dump_j("dual_mode.json", dual_mode_rows)',
            1,
        )

    # 2. Expand SEO cluster 45 -> 48 pages (27-qhd-240hz, dual-mode-4k-fhd, curved-ultrawide)
    if '"27-qhd-240hz"' not in txt:
        extra_seo = """        (
            "27-qhd-240hz",
            "Лучшие 27-дюймовые QHD мониторы 240–360 Гц (2026)",
            "Топ-25 быстрых 27″ 2560×1440 мониторов (QD-OLED, WOLED, Fast IPS и Mini-LED) с частотой от 240 до 360+ Гц для динамичных игр и киберспорта.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if 26.0 <= float(r.get("diag") or 0) <= 27.5 and "2560" in str(r.get("res") or "") and int(r.get("max_hz") or 0) >= 240], key=sort_key)[:25],
        ),
        (
            "dual-mode-4k-fhd",
            "Лучшие Dual-Mode мониторы 4K 240 Гц / Full HD 480 Гц (2026)",
            "Подборка двухрежимных мониторов с мгновенным переключением между 4K для графики/сюжетных игр и 320–480 Гц Full HD для киберспорта.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if re.search(r"(dual[\\s-]?mode|480\\s*гц.*4k|4k.*480|320\\s*гц.*4k|4k.*320|fhd\\s*480|fhd\\s*320|360\\s*гц.*4k|240/480|160/320)", " ".join(str(r.get(k) or "") for k in ("hz","comm","ver","panel_gen","oem","use")), re.I)], key=sort_key)[:25],
        ),
        (
            "curved-ultrawide",
            "Лучшие изогнутые Ultrawide мониторы 21:9 и 32:9 (2026)",
            "Топ-25 изогнутых сверхшироких мониторов (800R–1800R, 34″–49″, QD-OLED, WOLED и VA) для максимального погружения в игры и симрейсинг.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if float(r.get("diag") or 0) >= 34.0 and ("3440" in str(r.get("res") or "") or "5120" in str(r.get("res") or "") or "3840x1600" in str(r.get("res") or "")) and re.search(r"(изогнут|curved|1800r|1500r|1000r|800r|2300r|3800r)", " ".join(str(r.get(k) or "") for k in ("comm","pmodel","ergo","oem","panel_gen")), re.I)], key=sort_key)[:25],
        ),
"""
        anchor = '        (\n            "tests",'
        assert anchor in txt, "tests SEO anchor not found in build_database.py"
        txt = txt.replace(anchor, extra_seo + anchor, 1)

    p.write_text(txt, encoding="utf-8")
    print("OK: patched build_database.py (48 SEO pages + api/v1/dual_mode.json)")


def patch_bot():
    p = ROOT / "bot" / "telegram_bot.py"
    txt = p.read_text(encoding="utf-8")

    if "async def cmd_dualmode(" not in txt:
        extra_cmds = """

async def cmd_dualmode(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    \"\"\"Show top Dual-Mode (4K 240Hz / FHD 480Hz or 4K 160Hz / FHD 320Hz) monitors.\"\"\"
    pool = [
        r for r in CATALOG
        if re.search(
            r"(dual[\\s-]?mode|480\\s*гц.*4k|4k.*480|320\\s*гц.*4k|4k.*320|fhd\\s*480|fhd\\s*320|240/480|160/320)",
            " ".join(str(r.get(k) or "") for k in ("hz", "comm", "ver", "panel_gen", "oem", "use")),
            re.I,
        )
    ]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("Dual-Mode мониторы не найдены.")
        return
    lines = ["Топ Dual-Mode мониторов (4K + 320–480 Гц FHD):"]
    for i, m in enumerate(top, 1):
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}, {m.get('ptype')}, Тир {m.get('tier')})")
    await update.message.reply_text("\\n".join(lines))


async def cmd_hdr1000(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    \"\"\"Show top 2024-2026 monitors with HDR >= 1000 nits peak brightness.\"\"\"
    pool = [
        r for r in CATALOG
        if int(r.get("year") or 0) >= 2024
        and isinstance(r.get("hdr"), (int, float))
        and r["hdr"] >= 1000
    ]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("hdr") or 0), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("Мониторы с HDR 1000+ нит не найдены.")
        return
    lines = ["Топ мониторов 2024–2026 с HDR 1000+ нит:"]
    for i, m in enumerate(top, 1):
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('ptype')}, HDR {m.get('hdr')} нит, Тир {m.get('tier')})")
    await update.message.reply_text("\\n".join(lines))
"""
        anchor = '    app.add_handler(CommandHandler("daisy", cmd_daisy))'
        assert anchor in txt, "cmd_daisy anchor not found in bot/telegram_bot.py"
        txt = txt.replace("def main()", extra_cmds + "\n\ndef main()", 1)
        txt = txt.replace(
            anchor,
            anchor + '\n    app.add_handler(CommandHandler("dualmode", cmd_dualmode))\n    app.add_handler(CommandHandler("hdr1000", cmd_hdr1000))',
            1,
        )

    p.write_text(txt, encoding="utf-8")
    print("OK: patched bot/telegram_bot.py (/dualmode, /hdr1000)")


def patch_sw():
    p = ROOT / "sw.js"
    txt = p.read_text(encoding="utf-8")
    txt = re.sub(
        r'const\s+CACHE_NAME\s*=\s*"monitor-db-cache-[^"]+";',
        'const CACHE_NAME = "monitor-db-cache-2026-11-30z180";',
        txt,
        count=1,
    )
    p.write_text(txt, encoding="utf-8")
    print("OK: bumped sw.js to z180")


def patch_pre_deploy():
    p = ROOT / "scripts" / "pre_deploy_check.py"
    txt = p.read_text(encoding="utf-8")

    txt = txt.replace("assert len(_seo_files) == 45,", "assert len(_seo_files) == 48,")
    txt = txt.replace("Expected 45 SEO pages", "Expected 48 SEO pages")
    txt = txt.replace("assert len(_sm_locs) == 46,", "assert len(_sm_locs) == 49,")
    txt = txt.replace("Expected 46 sitemap.xml URLs", "Expected 49 sitemap.xml URLs")
    txt = txt.replace("monitor-db-cache-2026-11-30z175", "monitor-db-cache-2026-11-30z180")
    txt = txt.replace("sw.js not bumped to z175", "sw.js not bumped to z180")

    w180_gate = """
    # Mega-Release Wave 176-180 checks: api/v1/dual_mode.json, 48 SEO pages, 49 sitemap URLs, Reviewed-only filter, Modal prev/next + pos indicator, Copy model URL, /dualmode & /hdr1000, sw.js z180
    with open("api/v1/dual_mode.json", "r", encoding="utf-8") as _f_dm:
        _ddm = json.load(_f_dm)
    assert isinstance(_ddm, list) and len(_ddm) >= 80, f"api/v1/dual_mode.json too small: {len(_ddm)}"
    for _tok180 in ("WINUI3_W180_REVIEW_FILTER_NAV_AND_SHARE", "chkCatReviewedOnlyW180", "btnCopyModelUrlW180", "btnMdlPrevW180", "spnMdlPosW180"):
        assert _tok180 in (_aj + _ae), f"split JS missing Wave 180 token {_tok180}"
    _bot_txt180 = open("bot/telegram_bot.py", encoding="utf-8").read()
    assert "cmd_dualmode" in _bot_txt180 and "cmd_hdr1000" in _bot_txt180, "bot/telegram_bot.py missing /dualmode or /hdr1000"
    print(f"OK: Verified Mega-Release Wave 176-180 (dual_mode={len(_ddm)}, 48 SEO pages, 49 sitemap URLs, Reviewed-only filter, Modal prev/next + pos, Copy model URL, /dualmode & /hdr1000, sw.js z180)")
"""
    if "Wave 176-180 checks" not in txt:
        anchor = '    print("\\nALL PRE-DEPLOY CHECKS PASSED!'
        assert anchor in txt, "pre_deploy_check.py final print anchor not found"
        txt = txt.replace(anchor, w180_gate + "\n" + anchor, 1)

    p.write_text(txt, encoding="utf-8")
    print("OK: patched scripts/pre_deploy_check.py")


if __name__ == "__main__":
    patch_html()
    patch_build_database()
    patch_bot()
    patch_sw()
    patch_pre_deploy()
