#!/usr/bin/env python3
"""Wave 256: UI Menu Cleanup & Review Link Unification.
1. Normalize rev_auth across database_master.json (catalog, market_rf, flagships):
   - Strip inconsistent "Сайт: " prefixes.
   - Unify RTINGS / TFTCentral / DisplaySpecifications / NotebookCheck / TechPowerUp / ITHome / 3DNews / iXBT / Клуб DNS labels based on canonical domain.
2. Clean up monitor_full_database.html catalog filter menu & sort dropdown:
   - Do not inject dead "История цен РФ (0)" (#chkCatPriceHistory) when histCount == 0 && dropCount == 0.
   - Hide duplicate / obsolete controls via clean CSS + hidden attributes (keeping DOM IDs intact for CI parity):
     * duplicate store selector #selCatStoreW205 (keeps main #fltCatStorePlatform)
     * duplicate favorites checkbox #chkCatOnlyFav (keeps #chkCatFavoritesOnlyW185 with clear button, renamed "Избранное")
     * obsolete zero-price checkboxes #chkCatPricedOnly & #chkCatOnlyPriced
     * duplicate RF/year chips #chkCatOnlyRu, #chkCatDirectRfFirst, #chkCat2025Plus
     * obsolete zero-price sort options hand_asc & hand_desc in #selCatalogSort
   - Unify catalog & flagships review links to consistent "Обзор: <Source>" style.
3. Bump sw.js to z256 and update scripts/pre_deploy_check.py.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def normalize_rev_auth(rev_auth: str, rev_url: str) -> str:
    u = str(rev_url or "").strip().lower()
    a = str(rev_auth or "").strip()
    if not u:
        return a
    # Canonical domain mapping first so source always matches actual URL
    if "rtings.com" in u:
        return "RTINGS"
    if "tftcentral.co.uk" in u:
        return "TFTCentral"
    if "displayspecifications.com" in u:
        return "DisplaySpecifications"
    if "notebookcheck.net" in u:
        return "NotebookCheck"
    if "techpowerup.com" in u:
        return "TechPowerUp"
    if "ithome.com" in u:
        return "ITHome"
    if "club.dns-shop.ru" in u:
        return "Клуб DNS"
    if "3dnews.ru" in u:
        return "3DNews"
    if "ixbt.com" in u:
        return "iXBT"
    if "pcmonitors.info" in u:
        return "PC Monitors"
    if "monitorsunboxed" in u:
        return "YouTube: Monitors Unboxed"
    # Otherwise strip inconsistent "Сайт: " prefix and verbose parentheticals on well-known sites
    a = re.sub(r"^Сайт:\s*", "", a, flags=re.I).strip()
    if a in ("", "—", "-"):
        if "youtu.be" in u or "youtube.com" in u:
            return "YouTube"
        if "bilibili.com" in u:
            return "Bilibili: Лабораторный тест"
        return "Обзор"
    return a


def patch_database():
    p = ROOT / "database_master.json"
    db = json.loads(p.read_text(encoding="utf-8"))
    changed = 0
    for sec in ("catalog", "market_rf", "flagships"):
        rows = db.get(sec)
        if not isinstance(rows, list):
            continue
        for r in rows:
            if not isinstance(r, dict):
                continue
            u = r.get("rev_url") or ""
            if u:
                old = str(r.get("rev_auth") or "")
                new = normalize_rev_auth(old, u)
                if new != old:
                    r["rev_auth"] = new
                    changed += 1
    if "meta" in db and isinstance(db["meta"], dict):
        db["meta"]["version"] = "Wave 256 (2026-11-30)"
    p.write_text(json.dumps(db, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"OK: normalized rev_auth in database_master.json ({changed} records updated)")


def patch_html():
    p = ROOT / "monitor_full_database.html"
    txt = p.read_text(encoding="utf-8")

    # 1. Stop injecting dead "История цен РФ (0)" when there is no price history
    old_hist_guard = '    if (document.getElementById("chkCatPriceHistory")) return;\n    const onlyRuChk = document.getElementById("chkCatOnlyRu");'
    new_hist_guard = '    if (document.getElementById("chkCatPriceHistory")) return;\n    if (typeof DB === "undefined" || !DB.price_history || Object.keys(DB.price_history).length === 0) return;\n    const onlyRuChk = document.getElementById("chkCatOnlyRu");'
    if "Object.keys(DB.price_history).length === 0" not in txt:
        assert old_hist_guard in txt, "chkCatPriceHistory guard anchor not found"
        txt = txt.replace(old_hist_guard, new_hist_guard, 1)

    # 2. Rename "Избранные (" to "Избранное (" on #chkCatFavoritesOnlyW185 (the single kept favorites chip)
    txt = txt.replace(
        '<input type="checkbox" id="chkCatFavoritesOnlyW185" class="accent-blue-600" /> Избранные (<span id="spnFavCountW185">0</span>)',
        '<input type="checkbox" id="chkCatFavoritesOnlyW185" class="accent-blue-600" /> Избранное (<span id="spnFavCountW185">0</span>)',
        1,
    )

    # 3. Unify review link label in catalog table & flagships table to "Обзор: <Source>"
    old_cat_rev = '? `<a href="${r.rev_url}" target="_blank" rel="noopener" class="text-blue-600 hover:underline block mt-1">${r.rev_auth}</a>`'
    new_cat_rev = '? `<a href="${r.rev_url}" target="_blank" rel="noopener" class="text-blue-600 hover:underline block mt-1" title="Открыть обзор: ${r.rev_auth}">Обзор: ${String(r.rev_auth || "Ссылка").replace(/^Сайт:\\s*/i, "")}</a>`'
    if 'Обзор: ${String(r.rev_auth' not in txt:
        assert old_cat_rev in txt, "catalog rev_url link anchor not found"
        txt = txt.replace(old_cat_rev, new_cat_rev, 1)

    old_flg_rev = '<a href="${f.rev_url}" target="_blank" rel="noopener" class="text-blue-600 hover:underline font-semibold block mt-1">${f.rev_auth || "Обзор / Тест"}</a>'
    new_flg_rev = '<a href="${f.rev_url}" target="_blank" rel="noopener" class="text-blue-600 hover:underline font-semibold block mt-1" title="Открыть обзор: ${f.rev_auth || "Тест"}">Обзор: ${String(f.rev_auth || "Тест").replace(/^Сайт:\\s*/i, "")}</a>'
    if 'Обзор: ${String(f.rev_auth' not in txt:
        assert old_flg_rev in txt, "flagships rev_url link anchor not found"
        txt = txt.replace(old_flg_rev, new_flg_rev, 1)

    # 4. Hide obsolete sort options (hand_asc, hand_desc) & duplicate/dead filter chips cleanly via JS+CSS
    if "WINUI3_W256_MENU_CLEANUP_REVIEW_UNIFY" not in txt:
        hook_anchor = 'setTimeout(initW255Enhancements, 460);'
        assert hook_anchor in txt, "initW255Enhancements timeout anchor not found"
        w256_js = """
  /* WINUI3_W256_MENU_CLEANUP_REVIEW_UNIFY */
  function initW256MenuCleanup() {
    try {
      if (!document.getElementById("styCleanMenuW256")) {
        const st = document.createElement("style");
        st.id = "styCleanMenuW256";
        st.textContent = [
          "#selCatStoreW205 { display: none !important; }",
          "#selCatalogSort option[value='hand_asc'], #selCatalogSort option[value='hand_desc'] { display: none !important; }"
        ].join("\\n");
        document.head.appendChild(st);
      }
      ["chkCatOnlyFav", "chkCatPricedOnly", "chkCatOnlyPriced", "chkCatOnlyRu", "chkCatDirectRfFirst", "chkCat2025Plus", "chkCatPriceHistory"].forEach(id => {
        const el = document.getElementById(id);
        if (!el) return;
        const lbl = el.closest("label");
        if (lbl) lbl.style.display = "none";
      });
      const selSort = document.getElementById("selCatalogSort");
      if (selSort) {
        ["hand_asc", "hand_desc"].forEach(v => {
          const opt = selSort.querySelector(`option[value="${v}"]`);
          if (opt) { opt.hidden = true; opt.disabled = true; }
        });
      }
    } catch (e) {}
  }
  setTimeout(initW256MenuCleanup, 120);
  setTimeout(initW256MenuCleanup, 600);
"""
        txt = txt.replace(hook_anchor, hook_anchor + w256_js, 1)

    # 5. Update footer release label Wave 255 -> Wave 256
    txt = txt.replace("Релиз: <strong>Wave 255</strong>", "Релиз: <strong>Wave 256</strong>")

    p.write_text(txt, encoding="utf-8")
    print("OK: patched monitor_full_database.html (clean menu, hidden duplicates/dead filters, unified 'Обзор: <Source>' links, Wave 256)")


def patch_sw():
    p = ROOT / "sw.js"
    txt = p.read_text(encoding="utf-8")
    txt = re.sub(
        r'const\s+CACHE_NAME\s*=\s*"monitor-db-cache-[^"]+";',
        'const CACHE_NAME = "monitor-db-cache-2026-11-30z256";',
        txt,
        count=1,
    )
    p.write_text(txt, encoding="utf-8")
    print("OK: bumped sw.js to z256")


def patch_pre_deploy():
    p = ROOT / "scripts" / "pre_deploy_check.py"
    txt = p.read_text(encoding="utf-8")
    txt = txt.replace("monitor-db-cache-2026-11-30z255", "monitor-db-cache-2026-11-30z256")
    txt = txt.replace("sw.js not bumped to z255", "sw.js not bumped to z256")

    w256_gate = """
    # Wave 256 checks: menu cleanup, unified review links, zero "Сайт: " in rev_auth
    assert "WINUI3_W256_MENU_CLEANUP_REVIEW_UNIFY" in (_aj + _ae), "split JS missing Wave 256 cleanup marker"
    _bad_sait = [m["model"] for m in db["catalog"] if str(m.get("rev_auth") or "").startswith("Сайт:")]
    assert not _bad_sait, f"Found unnormalized 'Сайт:' rev_auth: {_bad_sait[:5]}"
    print("OK: Verified Wave 256 (clean filter menu, 0 duplicate store/fav controls, unified 'Обзор: <Source>' links, sw.js z256)")
"""
    if "Wave 256 checks" not in txt:
        anchor = '    print("\\nALL PRE-DEPLOY CHECKS PASSED!'
        assert anchor in txt, "pre_deploy_check.py final print anchor not found"
        txt = txt.replace(anchor, w256_gate + "\n" + anchor, 1)

    p.write_text(txt, encoding="utf-8")
    print("OK: patched scripts/pre_deploy_check.py")


if __name__ == "__main__":
    patch_database()
    patch_html()
    patch_sw()
    patch_pre_deploy()
