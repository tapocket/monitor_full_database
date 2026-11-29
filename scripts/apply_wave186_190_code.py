#!/usr/bin/env python3
"""Apply Wave 186-190 code updates across:
- monitor_full_database.html (#chkCatHasKvmW190, #btnClearFavoritesW190, #btnModalFavToggleW190 in #mdlDetail header, Wave 190 footer)
- build_database.py (api/v1/color_pro.json + 54 SEO pages / 55 sitemap URLs)
- bot/telegram_bot.py (/color_pro, /esports24)
- sw.js (monitor-db-cache-2026-11-30z190)
- scripts/pre_deploy_check.py (Wave 186-190 CI gate)
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def patch_html():
    p = ROOT / "monitor_full_database.html"
    txt = p.read_text(encoding="utf-8")

    # 1. Add #btnClearFavoritesW190 right after #chkCatFavoritesOnlyW185 label, and #chkCatHasKvmW190 right after #chkCatHasSpeakersW185 label
    if 'id="btnClearFavoritesW190"' not in txt:
        anchor_fav = '<input type="checkbox" id="chkCatFavoritesOnlyW185" class="accent-blue-600" /> Избранные (<span id="spnFavCountW185">0</span>)\n </label>'
        assert anchor_fav in txt, "chkCatFavoritesOnlyW185 label anchor not found"
        clr_fav_btn = (
            '\n <button type="button" id="btnClearFavoritesW190" class="hidden px-2 py-1 rounded-lg text-[11px] font-semibold border border-slate-300 dark:border-slate-600 bg-white dark:bg-slate-800 text-slate-600 dark:text-slate-300 hover:border-rose-500 hover:text-rose-600 transition" title="Очистить весь список избранных моделей">Очистить избранное</button>'
        )
        txt = txt.replace(anchor_fav, anchor_fav + clr_fav_btn, 1)

    if 'id="chkCatHasKvmW190"' not in txt:
        anchor_spk = '<input type="checkbox" id="chkCatHasSpeakersW185" class="accent-blue-600" /> Встроенные динамики\n </label>'
        assert anchor_spk in txt, "chkCatHasSpeakersW185 label anchor not found"
        kvm_chk = (
            '\n <label class="inline-flex items-center gap-1.5 font-semibold text-slate-800 dark:text-slate-200 bg-slate-100 dark:bg-slate-800 border border-slate-300 dark:border-slate-600 px-2.5 py-1 rounded-lg cursor-pointer text-xs" title="Показать только модели со встроенным KVM-переключателем">\n'
            ' <input type="checkbox" id="chkCatHasKvmW190" class="accent-blue-600" /> Есть KVM\n'
            ' </label>'
        )
        txt = txt.replace(anchor_spk, anchor_spk + kvm_chk, 1)

    # 2. Wire onlyHasKvmW190 in renderCatalog()
    if "onlyHasKvmW190" not in txt:
        anchor_var = 'const onlyHasSpeakersW185 = (document.getElementById("chkCatHasSpeakersW185") || {}).checked || false;'
        assert anchor_var in txt, "onlyHasSpeakersW185 var anchor not found"
        txt = txt.replace(
            anchor_var,
            anchor_var + '\n const onlyHasKvmW190 = (document.getElementById("chkCatHasKvmW190") || {}).checked || false;',
            1,
        )
        anchor_flt = 'if (onlyHasSpeakersW185 && !r.has_spk) return false;'
        assert anchor_flt in txt, "onlyHasSpeakersW185 filter anchor not found"
        txt = txt.replace(
            anchor_flt,
            anchor_flt + '\n if (onlyHasKvmW190 && !r.has_kvm) return false;',
            1,
        )

    # 3. Add #btnModalFavToggleW190 right before #btnModalCompareToggle in #mdlDetail header
    if 'id="btnModalFavToggleW190"' not in txt:
        anchor_cmp = '<button id="btnModalCompareToggle"'
        assert anchor_cmp in txt, "btnModalCompareToggle anchor not found"
        fav_hdr_btn = (
            '<button id="btnModalFavToggleW190" type="button" class="px-2.5 py-1 rounded bg-slate-800 hover:bg-slate-700 border border-slate-700 text-slate-100 text-xs font-semibold transition" title="Добавить или убрать эту модель из избранного">В избранное</button>\n '
        )
        txt = txt.replace(anchor_cmp, fav_hdr_btn + anchor_cmp, 1)

    # 4. Update footer release label Wave 185 -> Wave 190
    txt = txt.replace("Релиз: <strong>Wave 185</strong>", "Релиз: <strong>Wave 190</strong>")

    # 5. Add Wave 190 JS module
    if "WINUI3_W190_KVM_FAV_MODAL_AND_CLEAR" not in txt:
        w190_js = """
/* WINUI3_W190_KVM_FAV_MODAL_AND_CLEAR */
(function() {
  function getCurMdlIdW190() {
    let curId = Number(window._w175CurrentMdlId || 0);
    if (!curId) {
      const cp = document.getElementById("btnCopyModelUrlW180");
      if (cp && cp.dataset && cp.dataset.mdlId) curId = Number(cp.dataset.mdlId);
    }
    return curId;
  }

  function syncW190FavUi() {
    try {
      const hasFavSet = typeof favoriteIds !== "undefined";
      const favSize = hasFavSet ? (favoriteIds.size || 0) : 0;
      const spn = document.getElementById("spnFavCountW185");
      if (spn) spn.textContent = String(favSize);
      const clr = document.getElementById("btnClearFavoritesW190");
      if (clr) {
        if (favSize > 0) clr.classList.remove("hidden");
        else clr.classList.add("hidden");
      }
      const mBtn = document.getElementById("btnModalFavToggleW190");
      if (mBtn && hasFavSet) {
        const curId = getCurMdlIdW190();
        const isFav = curId && favoriteIds.has(curId);
        mBtn.textContent = isFav ? "В избранном" : "В избранное";
        mBtn.classList.toggle("border-amber-400", Boolean(isFav));
        mBtn.classList.toggle("text-amber-300", Boolean(isFav));
      }
    } catch (e) {}
  }

  document.addEventListener("click", ev => {
    const t = ev.target && ev.target.closest ? ev.target : null;
    if (!t) return;

    if (t.closest(".mdl-open-btn[data-mdl-id]") || t.closest("#btnMdlPrevW180") || t.closest("#btnMdlNextW180") || t.closest(".fav-btn")) {
      setTimeout(syncW190FavUi, 45);
    }

    if (t.closest("#btnModalFavToggleW190") && typeof favoriteIds !== "undefined") {
      const curId = getCurMdlIdW190();
      if (curId) {
        if (favoriteIds.has(curId)) favoriteIds.delete(curId);
        else favoriteIds.add(curId);
        try {
          if (typeof saveFavorites === "function") saveFavorites();
          else localStorage.setItem("mon_db_favs_v1", JSON.stringify(Array.from(favoriteIds)));
        } catch (e) {}
        syncW190FavUi();
        if (typeof renderCatalog === "function") renderCatalog();
      }
    }

    if (t.closest("#btnClearFavoritesW190") && typeof favoriteIds !== "undefined") {
      favoriteIds.clear();
      try {
        if (typeof saveFavorites === "function") saveFavorites();
        else localStorage.setItem("mon_db_favs_v1", "[]");
      } catch (e) {}
      const chkFav = document.getElementById("chkCatFavoritesOnlyW185");
      if (chkFav) chkFav.checked = false;
      syncW190FavUi();
      if (typeof renderCatalog === "function") renderCatalog();
    }
  });

  function initW190Controls() {
    const kvm = document.getElementById("chkCatHasKvmW190");
    if (kvm && !kvm.dataset.w190Bound) {
      kvm.dataset.w190Bound = "1";
      kvm.addEventListener("change", () => {
        if (typeof renderCatalog === "function") renderCatalog();
      });
    }
    const rst = document.getElementById("btnResetFilters");
    if (rst && !rst.dataset.w190Bound) {
      rst.dataset.w190Bound = "1";
      rst.addEventListener("click", () => {
        const k = document.getElementById("chkCatHasKvmW190");
        if (k) k.checked = false;
      });
    }
    syncW190FavUi();
  }

  setTimeout(initW190Controls, 260);
})();
"""
        idx_end = txt.rfind("</script>")
        assert idx_end != -1, "closing </script> not found"
        txt = txt[:idx_end] + w190_js + "\n" + txt[idx_end:]

    p.write_text(txt, encoding="utf-8")
    print("OK: patched monitor_full_database.html (#chkCatHasKvmW190, #btnClearFavoritesW190, #btnModalFavToggleW190, Wave 190 footer)")


def patch_build_database():
    p = ROOT / "build_database.py"
    txt = p.read_text(encoding="utf-8")

    # 1. Add api/v1/color_pro.json
    if '"color_pro": "api/v1/color_pro.json"' not in txt:
        txt = txt.replace(
            '"matte_oled": "api/v1/matte_oled.json",',
            '"matte_oled": "api/v1/matte_oled.json",\n            "color_pro": "api/v1/color_pro.json",',
            1,
        )
        txt = txt.replace(
            'dump_j("matte_oled.json", matte_oled_rows)',
            'dump_j("matte_oled.json", matte_oled_rows)\n    color_pro_rows = [m for m in (master.get("catalog") or []) if int(m.get("year") or 0) >= 2024 and (re.search(r"(9[89]|100)", str(m.get("dci") or "")) or re.search(r"(9[89]|100)", str(m.get("argb") or "")) or "proart" in str(m.get("model") or "").lower() or "ultrasharp" in str(m.get("model") or "").lower() or "фото" in str(m.get("use") or "").lower())]\n    dump_j("color_pro.json", color_pro_rows)',
            1,
        )

    # 2. Expand SEO cluster 51 -> 54 pages (24-25-esports-240hz, color-accurate-pro, usb-c-65w-laptop)
    if '"24-25-esports-240hz"' not in txt:
        extra_seo = """        (
            "24-25-esports-240hz",
            "Лучшие киберспортивные мониторы 24–25 дюймов (240–540 Гц, 2026)",
            "Топ-25 компактных турнирных мониторов 24″–25″ с частотой 240–540 Гц (Fast TN DyAc, Fast IPS и OLED) для минимального времени отклика.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if 23.5 <= float(r.get("diag") or 0) <= 25.5 and int(r.get("max_hz") or 0) >= 240], key=sort_key)[:25],
        ),
        (
            "color-accurate-pro",
            "Лучшие мониторы для фото, дизайна и цветокоррекции (98–100% DCI-P3, 2026)",
            "Подборка профессиональных 4K/5K/6K и OLED мониторов 2024–2026 с охватом 98–100% DCI-P3 / Adobe RGB и заводской калибровкой.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if int(r.get("year") or 0) >= 2024 and (re.search(r"(9[89]|100)", str(r.get("dci") or "")) or re.search(r"(9[89]|100)", str(r.get("argb") or "")) or "proart" in str(r.get("model") or "").lower() or "ultrasharp" in str(r.get("model") or "").lower() or "фото" in str(r.get("use") or "").lower())], key=sort_key)[:25],
        ),
        (
            "usb-c-65w-laptop",
            "Лучшие мониторы для ноутбука с зарядкой USB-C 65W–140W (2026)",
            "Топ-25 мониторов 2024–2026 с подключением ноутбука по одному кабелю USB-C / Thunderbolt (Power Delivery 65–140 Вт + USB-хаб).",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if int(r.get("year") or 0) >= 2024 and re.search(r"(65\\s*w|65\\s*вт|90\\s*w|96\\s*w|100\\s*w|140\\s*w|thunderbolt)", str(r.get("ports") or "") + " " + str(r.get("comm") or ""), re.I)], key=sort_key)[:25],
        ),
"""
        anchor = '        (\n            "tests",'
        assert anchor in txt, "tests SEO anchor not found in build_database.py"
        txt = txt.replace(anchor, extra_seo + anchor, 1)

    p.write_text(txt, encoding="utf-8")
    print("OK: patched build_database.py (54 SEO pages + api/v1/color_pro.json)")


def patch_bot():
    p = ROOT / "bot" / "telegram_bot.py"
    txt = p.read_text(encoding="utf-8")

    if "async def cmd_color_pro(" not in txt:
        extra_cmds = """

async def cmd_color_pro(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    \"\"\"Show top 2024-2026 color-accurate monitors for photo/video grading.\"\"\"
    pool = [
        r for r in CATALOG
        if int(r.get("year") or 0) >= 2024
        and (
            re.search(r"(9[89]|100)", str(r.get("dci") or ""))
            or re.search(r"(9[89]|100)", str(r.get("argb") or ""))
            or "proart" in str(r.get("model") or "").lower()
            or "ultrasharp" in str(r.get("model") or "").lower()
        )
    ]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("Мониторы для цветокоррекции не найдены.")
        return
    lines = ["Топ мониторов 2024–2026 для фото и цветокоррекции (98–100% DCI-P3):"]
    for i, m in enumerate(top, 1):
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('ptype')}, DCI-P3 {m.get('dci')}, Тир {m.get('tier')})")
    await update.message.reply_text("\\n".join(lines))


async def cmd_esports24(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    \"\"\"Show top 24-25 inch 240-540Hz esports monitors.\"\"\"
    pool = [
        r for r in CATALOG
        if 23.5 <= float(r.get("diag") or 0) <= 25.5
        and int(r.get("max_hz") or 0) >= 240
    ]
    pool.sort(key=lambda x: (-int(x.get("max_hz") or 0), TIER_RANK.get(str(x.get("tier") or "").split()[0], 9)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("Киберспортивные 24–25″ мониторы 240+ Гц не найдены.")
        return
    lines = ["Топ киберспортивных 24–25″ мониторов (240–540+ Гц):"]
    for i, m in enumerate(top, 1):
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}, {m.get('ptype')}, Тир {m.get('tier')})")
    await update.message.reply_text("\\n".join(lines))
"""
        anchor = '    app.add_handler(CommandHandler("speakers", cmd_speakers))'
        assert anchor in txt, "cmd_speakers anchor not found in bot/telegram_bot.py"
        txt = txt.replace("def main()", extra_cmds + "\n\ndef main()", 1)
        txt = txt.replace(
            anchor,
            anchor + '\n    app.add_handler(CommandHandler("color_pro", cmd_color_pro))\n    app.add_handler(CommandHandler("esports24", cmd_esports24))',
            1,
        )

    p.write_text(txt, encoding="utf-8")
    print("OK: patched bot/telegram_bot.py (/color_pro, /esports24)")


def patch_sw():
    p = ROOT / "sw.js"
    txt = p.read_text(encoding="utf-8")
    txt = re.sub(
        r'const\s+CACHE_NAME\s*=\s*"monitor-db-cache-[^"]+";',
        'const CACHE_NAME = "monitor-db-cache-2026-11-30z190";',
        txt,
        count=1,
    )
    p.write_text(txt, encoding="utf-8")
    print("OK: bumped sw.js to z190")


def patch_pre_deploy():
    p = ROOT / "scripts" / "pre_deploy_check.py"
    txt = p.read_text(encoding="utf-8")

    txt = txt.replace("assert len(_seo_files) == 51,", "assert len(_seo_files) == 54,")
    txt = txt.replace("Expected 51 SEO pages", "Expected 54 SEO pages")
    txt = txt.replace("assert len(_sm_locs) == 52,", "assert len(_sm_locs) == 55,")
    txt = txt.replace("Expected 52 sitemap.xml URLs", "Expected 55 sitemap.xml URLs")
    txt = txt.replace("monitor-db-cache-2026-11-30z185", "monitor-db-cache-2026-11-30z190")
    txt = txt.replace("sw.js not bumped to z185", "sw.js not bumped to z190")

    w190_gate = """
    # Mega-Release Wave 186-190 checks: api/v1/color_pro.json, 54 SEO pages, 55 sitemap URLs, KVM filter, Clear favorites, Modal Fav button, /color_pro & /esports24, sw.js z190
    with open("api/v1/color_pro.json", "r", encoding="utf-8") as _f_cp:
        _dcp = json.load(_f_cp)
    assert isinstance(_dcp, list) and len(_dcp) >= 400, f"api/v1/color_pro.json too small: {len(_dcp)}"
    for _tok190 in ("WINUI3_W190_KVM_FAV_MODAL_AND_CLEAR", "chkCatHasKvmW190", "btnClearFavoritesW190", "btnModalFavToggleW190"):
        assert _tok190 in (_aj + _ae), f"split JS missing Wave 190 token {_tok190}"
    _bot_txt190 = open("bot/telegram_bot.py", encoding="utf-8").read()
    assert "cmd_color_pro" in _bot_txt190 and "cmd_esports24" in _bot_txt190, "bot/telegram_bot.py missing /color_pro or /esports24"
    print(f"OK: Verified Mega-Release Wave 186-190 (color_pro={len(_dcp)}, 54 SEO pages, 55 sitemap URLs, KVM filter, Clear favorites, Modal Fav toggle, /color_pro & /esports24, sw.js z190)")
"""
    if "Wave 186-190 checks" not in txt:
        anchor = '    print("\\nALL PRE-DEPLOY CHECKS PASSED!'
        assert anchor in txt, "pre_deploy_check.py final print anchor not found"
        txt = txt.replace(anchor, w190_gate + "\n" + anchor, 1)

    p.write_text(txt, encoding="utf-8")
    print("OK: patched scripts/pre_deploy_check.py")


if __name__ == "__main__":
    patch_html()
    patch_build_database()
    patch_bot()
    patch_sw()
    patch_pre_deploy()
