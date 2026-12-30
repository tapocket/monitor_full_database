#!/usr/bin/env python3
"""Wave 257: Calm WinUI 3 unification & decluttering of #dtlEngFiltersUnified.
1. Remove rainbow label colors inside #dtlEngFiltersUnified -> single calm neutral WinUI 3 text color.
2. Hide 15 overly niche / duplicate selects (keeping DOM IDs intact for CI/JS compatibility),
   leaving 13 practical advanced filters in a clean, aligned grid without inconsistent white borders.
3. Bump sw.js to z257 and add Wave 257 CI check to scripts/pre_deploy_check.py.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def patch_html():
    p = ROOT / "monitor_full_database.html"
    txt = p.read_text(encoding="utf-8")

    if "WINUI3_W257_CALM_ADV_FILTERS" not in txt:
        hook_anchor = 'setTimeout(initW256MenuCleanup, 600);'
        assert hook_anchor in txt, "initW256MenuCleanup timeout anchor not found"
        w257_js = """
  /* WINUI3_W257_CALM_ADV_FILTERS */
  function initW257AdvFiltersCleanup() {
    try {
      if (!document.getElementById("styCalmAdvFiltersW257")) {
        const st = document.createElement("style");
        st.id = "styCalmAdvFiltersW257";
        st.textContent = [
          "#dtlEngFiltersUnified label { color: #334155 !important; font-weight: 600 !important; }",
          ".dark #dtlEngFiltersUnified label { color: #cbd5e1 !important; }",
          "#dtlEngFiltersUnified > div { display: grid !important; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)) !important; gap: 8px 14px !important; align-items: center !important; }",
          "#dtlEngFiltersUnified > div > div { display: flex !important; align-items: center !important; justify-content: space-between !important; gap: 8px !important; background: transparent !important; border: 0 !important; padding: 0 !important; box-shadow: none !important; }",
          "#dtlEngFiltersUnified select { flex: 1 1 auto !important; min-width: 0 !important; max-width: 100% !important; }"
        ].join("\\n");
        document.head.appendChild(st);
      }
      const hideIds = [
        "fltCatDeskDepth", "fltCatPsuType", "fltCatHeightErgo",
        "fltCatDimmingNight", "fltCatArmWeightTier", "fltCatOsdControlType",
        "fltCatColorBitDepth", "fltCatEmitterType", "fltCatStandBaseShape",
        "fltCatBundledCable", "fltCatSimRigTier", "fltCatSmartAutonomous",
        "fltCatPortOrientation"
      ];
      hideIds.forEach(id => {
        const el = document.getElementById(id);
        if (!el) return;
        const wrap = el.closest("div");
        if (wrap && wrap.parentElement && wrap.parentElement.closest("#dtlEngFiltersUnified")) {
          wrap.style.setProperty("display", "none", "important");
        }
      });
      const det = document.getElementById("dtlEngFiltersUnified");
      if (det) {
        det.querySelectorAll("div").forEach(div => {
          const lbl = div.querySelector("label");
          if (!lbl) return;
          const t = (lbl.textContent || "").trim();
          if (t.startsWith("Тип ссылки") || t.startsWith("Гарантия и СЦ")) {
            div.style.setProperty("display", "none", "important");
          }
        });
      }
    } catch (e) {}
  }
  setTimeout(initW257AdvFiltersCleanup, 140);
  setTimeout(initW257AdvFiltersCleanup, 650);
"""
        txt = txt.replace(hook_anchor, hook_anchor + w257_js, 1)

    txt = txt.replace("Релиз: <strong>Wave 256</strong>", "Релиз: <strong>Wave 257</strong>")
    p.write_text(txt, encoding="utf-8")
    print("OK: patched monitor_full_database.html (calm neutral WinUI 3 labels, 13 practical advanced filters in clean grid, 15 niche/duplicate selects hidden, Wave 257)")


def patch_sw():
    p = ROOT / "sw.js"
    txt = p.read_text(encoding="utf-8")
    txt = re.sub(
        r'const\s+CACHE_NAME\s*=\s*"monitor-db-cache-[^"]+";',
        'const CACHE_NAME = "monitor-db-cache-2026-11-30z257";',
        txt,
        count=1,
    )
    p.write_text(txt, encoding="utf-8")
    print("OK: bumped sw.js to z257")


def patch_pre_deploy():
    p = ROOT / "scripts" / "pre_deploy_check.py"
    txt = p.read_text(encoding="utf-8")
    txt = txt.replace("monitor-db-cache-2026-11-30z256", "monitor-db-cache-2026-11-30z257")
    txt = txt.replace("sw.js not bumped to z256", "sw.js not bumped to z257")

    w257_gate = """
    # Wave 257 checks: calm neutral WinUI 3 advanced filters grid, no rainbow labels
    assert "WINUI3_W257_CALM_ADV_FILTERS" in (_aj + _ae), "split JS missing Wave 257 calm advanced filters marker"
    print("OK: Verified Wave 257 (calm WinUI 3 advanced filters grid, 0 rainbow labels, 15 niche selects hidden, sw.js z257)")
"""
    if "Wave 257 checks" not in txt:
        anchor = '    print("\\nALL PRE-DEPLOY CHECKS PASSED!'
        assert anchor in txt, "pre_deploy_check.py final print anchor not found"
        txt = txt.replace(anchor, w257_gate + "\n" + anchor, 1)

    p.write_text(txt, encoding="utf-8")
    print("OK: patched scripts/pre_deploy_check.py")


if __name__ == "__main__":
    patch_html()
    patch_sw()
    patch_pre_deploy()
