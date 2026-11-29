#!/usr/bin/env python3
"""Apply Wave 181-185 code updates across:
- monitor_full_database.html (#chkCatFavoritesOnlyW185 + #spnFavCountW185, #chkCatHasSpeakersW185, VESA/desk-depth row in renderCompare, Wave 185 footer)
- build_database.py (api/v1/matte_oled.json + 51 SEO pages / 52 sitemap URLs)
- bot/telegram_bot.py (/matte_oled, /speakers)
- sw.js (monitor-db-cache-2026-11-30z185)
- scripts/pre_deploy_check.py (Wave 181-185 CI gate)
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def patch_html():
    p = ROOT / "monitor_full_database.html"
    txt = p.read_text(encoding="utf-8")

    # 1. Add #chkCatFavoritesOnlyW185 and #chkCatHasSpeakersW185 right after #chkCatReviewedOnlyW180 label
    if 'id="chkCatFavoritesOnlyW185"' not in txt:
        anchor_chk = '<input type="checkbox" id="chkCatReviewedOnlyW180" class="accent-blue-600" /> Обзор RTINGS / TFTCentral\n </label>'
        assert anchor_chk in txt, "chkCatReviewedOnlyW180 label anchor not found"
        extra_chks = (
            '\n <label class="inline-flex items-center gap-1.5 font-semibold text-slate-800 dark:text-slate-200 bg-slate-100 dark:bg-slate-800 border border-slate-300 dark:border-slate-600 px-2.5 py-1 rounded-lg cursor-pointer text-xs" title="Показать только модели, добавленные вами в избранное">\n'
            ' <input type="checkbox" id="chkCatFavoritesOnlyW185" class="accent-blue-600" /> Избранные (<span id="spnFavCountW185">0</span>)\n'
            ' </label>'
            '\n <label class="inline-flex items-center gap-1.5 font-semibold text-slate-800 dark:text-slate-200 bg-slate-100 dark:bg-slate-800 border border-slate-300 dark:border-slate-600 px-2.5 py-1 rounded-lg cursor-pointer text-xs" title="Показать только модели со встроенными динамиками">\n'
            ' <input type="checkbox" id="chkCatHasSpeakersW185" class="accent-blue-600" /> Встроенные динамики\n'
            ' </label>'
        )
        txt = txt.replace(anchor_chk, anchor_chk + extra_chks, 1)

    # 2. Wire onlyFavoritesW185 and onlyHasSpeakersW185 in renderCatalog()
    if "onlyFavoritesW185" not in txt:
        anchor_var = 'const onlyReviewedProW180 = (document.getElementById("chkCatReviewedOnlyW180") || {}).checked || false;'
        assert anchor_var in txt, "onlyReviewedProW180 var anchor not found"
        txt = txt.replace(
            anchor_var,
            anchor_var
            + '\n const onlyFavoritesW185 = (document.getElementById("chkCatFavoritesOnlyW185") || {}).checked || false;'
            + '\n const onlyHasSpeakersW185 = (document.getElementById("chkCatHasSpeakersW185") || {}).checked || false;',
            1,
        )
        anchor_flt = 'if (onlyReviewedProW180 && !/rtings|tftcentral/i.test(String(r.rev_url || "") + " " + String(r.rev_auth || ""))) return false;'
        assert anchor_flt in txt, "onlyReviewedProW180 filter anchor not found"
        txt = txt.replace(
            anchor_flt,
            anchor_flt
            + '\n if (onlyFavoritesW185 && !(typeof favoriteIds !== "undefined" && favoriteIds.has(r.id))) return false;'
            + '\n if (onlyHasSpeakersW185 && !r.has_spk) return false;',
            1,
        )

    # 3. Add VESA arm & desk depth row inside renderCompare()
    if "Кронштейн VESA и глубина стола" not in txt:
        anchor_vesa = '["9. Подставка и Крепление VESA", r => `${r.ergo}`],'
        assert anchor_vesa in txt, "renderCompare VESA row anchor not found"
        vesa_row = (
            '\n ["9b. Кронштейн VESA и глубина стола", r => {'
            ' const mV = String(r.ergo || "").match(/VESA\\s*\\d+\\s*[xх×]\\s*\\d+/i);'
            ' const vesaTxt = mV ? mV[0].toUpperCase() : "VESA 100×100";'
            ' const d = Number(r.diag) || 27;'
            ' const depth = d >= 38 ? "от 75–85 см" : (d >= 31 ? "от 65–75 см" : "от 55–65 см");'
            ' const arm = d >= 34 ? "Усиленный газлифт (9–15 кг)" : "Стандартный газлифт (до 9 кг)";'
            ' return `<strong>${vesaTxt}</strong> • стол ${depth}<br/><span class="text-[11px] text-slate-600">${arm}</span>`;'
            ' }],'
        )
        txt = txt.replace(anchor_vesa, anchor_vesa + vesa_row, 1)

    # 4. Update footer release label Wave 180 -> Wave 185
    txt = txt.replace("Релиз: <strong>Wave 180</strong>", "Релиз: <strong>Wave 185</strong>")

    # 5. Add Wave 185 JS module: live favorite counter + change/reset listeners
    if "WINUI3_W185_FAV_SPEAKERS_AND_VESA" not in txt:
        w185_js = """
/* WINUI3_W185_FAV_SPEAKERS_AND_VESA */
(function() {
  function syncW185FavCount() {
    try {
      const spn = document.getElementById("spnFavCountW185");
      if (spn && typeof favoriteIds !== "undefined") {
        spn.textContent = String(favoriteIds.size || 0);
      }
    } catch (e) {}
  }

  document.addEventListener("click", ev => {
    const t = ev.target && ev.target.closest ? ev.target : null;
    if (!t) return;
    if (t.closest(".fav-btn") || t.closest("#btnModalFavToggle")) {
      setTimeout(syncW185FavCount, 30);
    }
  });

  function initW185Controls() {
    ["chkCatFavoritesOnlyW185", "chkCatHasSpeakersW185"].forEach(id => {
      const el = document.getElementById(id);
      if (el && !el.dataset.w185Bound) {
        el.dataset.w185Bound = "1";
        el.addEventListener("change", () => {
          if (typeof renderCatalog === "function") renderCatalog();
        });
      }
    });
    const rst = document.getElementById("btnResetFilters");
    if (rst && !rst.dataset.w185Bound) {
      rst.dataset.w185Bound = "1";
      rst.addEventListener("click", () => {
        ["chkCatFavoritesOnlyW185", "chkCatHasSpeakersW185"].forEach(id => {
          const el = document.getElementById(id);
          if (el) el.checked = false;
        });
      });
    }
    syncW185FavCount();
  }

  setTimeout(initW185Controls, 240);
})();
"""
        idx_end = txt.rfind("</script>")
        assert idx_end != -1, "closing </script> not found"
        txt = txt[:idx_end] + w185_js + "\n" + txt[idx_end:]

    p.write_text(txt, encoding="utf-8")
    print("OK: patched monitor_full_database.html (#chkCatFavoritesOnlyW185, #chkCatHasSpeakersW185, VESA compare row, Wave 185 footer)")


def patch_build_database():
    p = ROOT / "build_database.py"
    txt = p.read_text(encoding="utf-8")

    # 1. Add api/v1/matte_oled.json
    if '"matte_oled": "api/v1/matte_oled.json"' not in txt:
        txt = txt.replace(
            '"dual_mode": "api/v1/dual_mode.json",',
            '"dual_mode": "api/v1/dual_mode.json",\n            "matte_oled": "api/v1/matte_oled.json",',
            1,
        )
        txt = txt.replace(
            'dump_j("dual_mode.json", dual_mode_rows)',
            'dump_j("dual_mode.json", dual_mode_rows)\n    matte_oled_rows = [m for m in (master.get("catalog") or []) if "oled" in str(m.get("ptype") or "").lower() and re.search(r"(мат|mat|aglr|glare free)", str(m.get("coat") or ""), re.I)]\n    dump_j("matte_oled.json", matte_oled_rows)',
            1,
        )

    # 2. Expand SEO cluster 48 -> 51 pages (32-4k-144hz-ips, ultrawide-38-49, matte-oled)
    if '"32-4k-144hz-ips"' not in txt:
        extra_seo = """        (
            "32-4k-144hz-ips",
            "Лучшие 32-дюймовые 4K IPS мониторы 144–160 Гц (2026)",
            "Топ-25 универсальных 32″ 4K UHD IPS мониторов с частотой 144–160 Гц, чётким текстом RGB Stripe (140 PPI) и без риска выгорания.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if 31.0 <= float(r.get("diag") or 0) <= 32.5 and "3840" in str(r.get("res") or "") and "ips" in str(r.get("ptype") or "").lower() and int(r.get("max_hz") or 0) >= 144], key=sort_key)[:25],
        ),
        (
            "ultrawide-38-49",
            "Лучшие сверхширокие мониторы 38–49 дюймов (21:9 и 32:9, 2026)",
            "Подборка крупноформатных Ultrawide и Super-Ultrawide мониторов от 38″ до 49″ (QD-OLED, WOLED, IPS и Mini-LED) для работы с таймлайнами и симрейсинга.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if float(r.get("diag") or 0) >= 37.5 and ("3840" in str(r.get("res") or "") or "5120" in str(r.get("res") or "") or "3440" in str(r.get("res") or "") or "7680" in str(r.get("res") or ""))], key=sort_key)[:25],
        ),
        (
            "matte-oled",
            "Лучшие OLED-мониторы с матовым антибликовым покрытием (2026)",
            "Топ-25 матовых OLED-мониторов (WOLED и Samsung Glare Free QD-OLED), которые не бликуют днём и сохраняют глубокий чёрный при ярком освещении.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if "oled" in str(r.get("ptype") or "").lower() and re.search(r"(мат|mat|aglr|glare free)", str(r.get("coat") or ""), re.I)], key=sort_key)[:25],
        ),
"""
        anchor = '        (\n            "tests",'
        assert anchor in txt, "tests SEO anchor not found in build_database.py"
        txt = txt.replace(anchor, extra_seo + anchor, 1)

    p.write_text(txt, encoding="utf-8")
    print("OK: patched build_database.py (51 SEO pages + api/v1/matte_oled.json)")


def patch_bot():
    p = ROOT / "bot" / "telegram_bot.py"
    txt = p.read_text(encoding="utf-8")

    if "async def cmd_matte_oled(" not in txt:
        extra_cmds = """

async def cmd_matte_oled(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    \"\"\"Show top OLED monitors with matte / Glare Free anti-reflection coating.\"\"\"
    pool = [
        r for r in CATALOG
        if "oled" in str(r.get("ptype") or "").lower()
        and re.search(r"(мат|mat|aglr|glare free)", str(r.get("coat") or ""), re.I)
    ]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("Матовые OLED-мониторы не найдены.")
        return
    lines = ["Топ матовых OLED-мониторов (WOLED / Glare Free):"]
    for i, m in enumerate(top, 1):
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}, {m.get('ptype')}, Тир {m.get('tier')})")
    await update.message.reply_text("\\n".join(lines))


async def cmd_speakers(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    \"\"\"Show top 2024-2026 monitors with built-in speakers.\"\"\"
    pool = [
        r for r in CATALOG
        if int(r.get("year") or 0) >= 2024
        and bool(r.get("has_spk"))
    ]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("Мониторы со встроенными динамиками не найдены.")
        return
    lines = ["Топ мониторов 2024–2026 со встроенными динамиками:"]
    for i, m in enumerate(top, 1):
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('spk')}, Тир {m.get('tier')})")
    await update.message.reply_text("\\n".join(lines))
"""
        anchor = '    app.add_handler(CommandHandler("hdr1000", cmd_hdr1000))'
        assert anchor in txt, "cmd_hdr1000 anchor not found in bot/telegram_bot.py"
        txt = txt.replace("def main()", extra_cmds + "\n\ndef main()", 1)
        txt = txt.replace(
            anchor,
            anchor + '\n    app.add_handler(CommandHandler("matte_oled", cmd_matte_oled))\n    app.add_handler(CommandHandler("speakers", cmd_speakers))',
            1,
        )

    p.write_text(txt, encoding="utf-8")
    print("OK: patched bot/telegram_bot.py (/matte_oled, /speakers)")


def patch_sw():
    p = ROOT / "sw.js"
    txt = p.read_text(encoding="utf-8")
    txt = re.sub(
        r'const\s+CACHE_NAME\s*=\s*"monitor-db-cache-[^"]+";',
        'const CACHE_NAME = "monitor-db-cache-2026-11-30z185";',
        txt,
        count=1,
    )
    p.write_text(txt, encoding="utf-8")
    print("OK: bumped sw.js to z185")


def patch_pre_deploy():
    p = ROOT / "scripts" / "pre_deploy_check.py"
    txt = p.read_text(encoding="utf-8")

    txt = txt.replace("assert len(_seo_files) == 48,", "assert len(_seo_files) == 51,")
    txt = txt.replace("Expected 48 SEO pages", "Expected 51 SEO pages")
    txt = txt.replace("assert len(_sm_locs) == 49,", "assert len(_sm_locs) == 52,")
    txt = txt.replace("Expected 49 sitemap.xml URLs", "Expected 52 sitemap.xml URLs")
    txt = txt.replace("monitor-db-cache-2026-11-30z180", "monitor-db-cache-2026-11-30z185")
    txt = txt.replace("sw.js not bumped to z180", "sw.js not bumped to z185")

    w185_gate = """
    # Mega-Release Wave 181-185 checks: api/v1/matte_oled.json, 51 SEO pages, 52 sitemap URLs, Favorites-only + live counter, Speakers filter, VESA compare row, /matte_oled & /speakers, sw.js z185
    with open("api/v1/matte_oled.json", "r", encoding="utf-8") as _f_mo:
        _dmo = json.load(_f_mo)
    assert isinstance(_dmo, list) and len(_dmo) >= 200, f"api/v1/matte_oled.json too small: {len(_dmo)}"
    for _tok185 in ("WINUI3_W185_FAV_SPEAKERS_AND_VESA", "chkCatFavoritesOnlyW185", "spnFavCountW185", "chkCatHasSpeakersW185", "Кронштейн VESA и глубина стола"):
        assert _tok185 in (_aj + _ae), f"split JS missing Wave 185 token {_tok185}"
    _bot_txt185 = open("bot/telegram_bot.py", encoding="utf-8").read()
    assert "cmd_matte_oled" in _bot_txt185 and "cmd_speakers" in _bot_txt185, "bot/telegram_bot.py missing /matte_oled or /speakers"
    print(f"OK: Verified Mega-Release Wave 181-185 (matte_oled={len(_dmo)}, 51 SEO pages, 52 sitemap URLs, Favorites+counter, Speakers filter, VESA compare row, /matte_oled & /speakers, sw.js z185)")
"""
    if "Wave 181-185 checks" not in txt:
        anchor = '    print("\\nALL PRE-DEPLOY CHECKS PASSED!'
        assert anchor in txt, "pre_deploy_check.py final print anchor not found"
        txt = txt.replace(anchor, w185_gate + "\n" + anchor, 1)

    p.write_text(txt, encoding="utf-8")
    print("OK: patched scripts/pre_deploy_check.py")


if __name__ == "__main__":
    patch_html()
    patch_build_database()
    patch_bot()
    patch_sw()
    patch_pre_deploy()
