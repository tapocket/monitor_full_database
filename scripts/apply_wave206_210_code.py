#!/usr/bin/env python3
"""Apply Wave 206-210 code updates across:
- monitor_full_database.html:
  1. Include direct RF store links in CSV comparison export (exportCompareToCsvW145).
  2. Include direct RF store links in Forum/TG spec copy (buildModelShareMarkdown).
  3. Wave 210 footer release label + marker.
- build_database.py:
  1. Show up to 4 direct RF store buttons + review link on every static SEO page row.
  2. api/v1/direct_rf_miniled.json + 66 SEO pages / 67 sitemap URLs.
- bot/telegram_bot.py (/rf_kvm, /rf_240hz)
- sw.js (monitor-db-cache-2026-11-30z210)
- scripts/pre_deploy_check.py (Wave 206-210 CI gate)
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def patch_html():
    p = ROOT / "monitor_full_database.html"
    txt = p.read_text(encoding="utf-8")

    # 1. Include direct store links in CSV comparison export
    if '["Прямые ссылки РФ", ...items.map(m => (Array.isArray(m.stores) && m.stores.length) ? m.stores.map(s => `${s.name' not in txt:
        csv_anchor = '["Порты", ...items.map(m => m.ports || "")],'
        assert csv_anchor in txt, "exportCompareToCsvW145 ports anchor not found"
        csv_links = (
            '\n      ["Прямые ссылки РФ", ...items.map(m => (Array.isArray(m.stores) && m.stores.length) ? m.stores.map(s => `${s.name || "Магазин"}: ${s.url}`).join(" | ") : "")],'
        )
        txt = txt.replace(csv_anchor, csv_anchor + csv_links, 1)

    # 2. Include direct store links in Forum/TG spec copy (buildModelShareMarkdown)
    if "WINUI3_W210_EXPORT_AND_FORUM_LINKS" not in txt:
        share_anchor = 'if (m.rev_url) lines.push(`Обзор: ${m.rev_url}`);'
        assert share_anchor in txt, "buildModelShareMarkdown rev_url anchor not found"
        share_links = (
            '/* WINUI3_W210_EXPORT_AND_FORUM_LINKS */\n'
            '    (Array.isArray(m.stores) ? m.stores : []).forEach(s => { if (s && s.url) lines.push(`Магазин (${s.name || "РФ"}): ${s.url}`); });\n    '
        )
        txt = txt.replace(share_anchor, share_links + share_anchor, 1)

    # 3. Update footer release label Wave 205 -> Wave 210
    txt = txt.replace("Релиз: <strong>Wave 205</strong>", "Релиз: <strong>Wave 210</strong>")

    p.write_text(txt, encoding="utf-8")
    print("OK: patched monitor_full_database.html (CSV compare store links, Forum/TG store links, Wave 210 footer)")


def patch_build_database():
    p = ROOT / "build_database.py"
    txt = p.read_text(encoding="utf-8")

    # 1. Upgrade SEO table store cell to show up to 4 direct store links + review link
    old_st = 'st_cell = "".join(direct_btns[:2]) if direct_btns else f"<a href=\'{mdl_link}\' style=\'font-size:12px;\'>Паспорт →</a>"'
    new_st = (
        'rev_u = str(r.get("rev_url") or "").strip()\n'
        '                if rev_u.startswith("http"):\n'
        '                    direct_btns.append(f"<a href=\'{_html.escape(rev_u)}\' target=\'_blank\' rel=\'noopener\' style=\'display:inline-block;padding:2px 7px;border-radius:6px;border:1px solid var(--ui-border);margin:1px 3px 1px 0;font-size:12px;\'>Обзор</a>")\n'
        '                st_cell = "".join(direct_btns[:4]) if direct_btns else f"<a href=\'{mdl_link}\' style=\'font-size:12px;\'>Паспорт →</a>"'
    )
    if old_st in txt:
        txt = txt.replace(old_st, new_st, 1)

    # 2. Add api/v1/direct_rf_miniled.json
    if '"direct_rf_miniled": "api/v1/direct_rf_miniled.json"' not in txt:
        txt = txt.replace(
            '"direct_rf_oled": "api/v1/direct_rf_oled.json",',
            '"direct_rf_oled": "api/v1/direct_rf_oled.json",\n            "direct_rf_miniled": "api/v1/direct_rf_miniled.json",',
            1,
        )
        txt = txt.replace(
            'dump_j("direct_rf_oled.json", direct_rf_oled_rows)',
            'dump_j("direct_rf_oled.json", direct_rf_oled_rows)\n    direct_rf_miniled_rows = [m for m in direct_rf_rows if "mini-led" in str(m.get("ptype") or "").lower() or (isinstance(m.get("zones"), (int, float)) and m["zones"] >= 300 and "oled" not in str(m.get("ptype") or "").lower())]\n    dump_j("direct_rf_miniled.json", direct_rf_miniled_rows)',
            1,
        )

    # 3. Expand SEO cluster 63 -> 66 pages (direct-rf-32-4k, direct-rf-27-qhd, direct-rf-speakers)
    if '"direct-rf-32-4k"' not in txt:
        extra_seo = """        (
            "direct-rf-32-4k",
            "32-дюймовые 4K-мониторы с прямыми проверенными карточками в РФ (2026)",
            "Топ-25 32″ 4K UHD мониторов (QD-OLED, WOLED, Mini-LED, IPS Black) с прямыми ссылками на карточки магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if 31.0 <= float(r.get("diag") or 0) <= 32.5 and "3840" in str(r.get("res") or "") and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-27-qhd",
            "27-дюймовые QHD-мониторы с прямыми проверенными карточками в РФ (2026)",
            "Топ-25 популярных 27″ 2560×1440 мониторов (QD-OLED, WOLED, Mini-LED, Fast IPS) с прямыми карточками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if 26.0 <= float(r.get("diag") or 0) <= 27.5 and "2560" in str(r.get("res") or "") and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
        (
            "direct-rf-speakers",
            "Мониторы со встроенными динамиками и прямыми карточками РФ (2026)",
            "Подборка игровых и рабочих мониторов 2024–2026 со встроенной акустикой и проверенными прямыми ссылками магазинов РФ.",
            f"{base_url}/#active24=1",
            sorted([r for r in cat if bool(r.get("has_spk")) and int(r.get("year") or 0) >= 2024 and isinstance(r.get("stores"), list) and len(r.get("stores")) > 0], key=sort_key)[:25],
        ),
"""
        anchor = '        (\n            "tests",'
        assert anchor in txt, "tests SEO anchor not found in build_database.py"
        txt = txt.replace(anchor, extra_seo + anchor, 1)

    p.write_text(txt, encoding="utf-8")
    print("OK: patched build_database.py (66 SEO pages + up to 4 store/review btns per SEO row + api/v1/direct_rf_miniled.json)")


def patch_bot():
    p = ROOT / "bot" / "telegram_bot.py"
    txt = p.read_text(encoding="utf-8")

    if "async def cmd_rf_kvm(" not in txt:
        extra_cmds = """

async def cmd_rf_kvm(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    \"\"\"Show top KVM monitors with verified direct RF store links.\"\"\"
    pool = [
        r for r in CATALOG
        if bool(r.get("has_kvm"))
        and isinstance(r.get("stores"), list)
        and len(r.get("stores")) > 0
    ]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("KVM-мониторы с прямыми ссылками РФ не найдены.")
        return
    lines = ["Топ KVM-мониторов с прямыми карточками РФ:"]
    for i, m in enumerate(top, 1):
        st = m["stores"][0]
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}) — {st.get('name')}: {st.get('url')}")
    await update.message.reply_text("\\n".join(lines))


async def cmd_rf_240hz(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    \"\"\"Show top 240Hz+ monitors with verified direct RF store links.\"\"\"
    pool = [
        r for r in CATALOG
        if int(r.get("max_hz") or 0) >= 240
        and isinstance(r.get("stores"), list)
        and len(r.get("stores")) > 0
    ]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("max_hz") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("Мониторы 240+ Гц с прямыми ссылками РФ не найдены.")
        return
    lines = ["Топ мониторов 240–540 Гц с прямыми карточками РФ:"]
    for i, m in enumerate(top, 1):
        st = m["stores"][0]
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}) — {st.get('name')}: {st.get('url')}")
    await update.message.reply_text("\\n".join(lines))
"""
        anchor = '    app.add_handler(CommandHandler("rf_ultrawide", cmd_rf_ultrawide))'
        assert anchor in txt, "cmd_rf_ultrawide anchor not found in bot/telegram_bot.py"
        txt = txt.replace("def main()", extra_cmds + "\n\ndef main()", 1)
        txt = txt.replace(
            anchor,
            anchor + '\n    app.add_handler(CommandHandler("rf_kvm", cmd_rf_kvm))\n    app.add_handler(CommandHandler("rf_240hz", cmd_rf_240hz))',
            1,
        )

    p.write_text(txt, encoding="utf-8")
    print("OK: patched bot/telegram_bot.py (/rf_kvm, /rf_240hz)")


def patch_sw():
    p = ROOT / "sw.js"
    txt = p.read_text(encoding="utf-8")
    txt = re.sub(
        r'const\s+CACHE_NAME\s*=\s*"monitor-db-cache-[^"]+";',
        'const CACHE_NAME = "monitor-db-cache-2026-11-30z210";',
        txt,
        count=1,
    )
    p.write_text(txt, encoding="utf-8")
    print("OK: bumped sw.js to z210")


def patch_pre_deploy():
    p = ROOT / "scripts" / "pre_deploy_check.py"
    txt = p.read_text(encoding="utf-8")

    txt = txt.replace("assert len(_seo_files) == 63,", "assert len(_seo_files) == 66,")
    txt = txt.replace("Expected 63 SEO pages", "Expected 66 SEO pages")
    txt = txt.replace("assert len(_sm_locs) == 64,", "assert len(_sm_locs) == 67,")
    txt = txt.replace("Expected 64 sitemap.xml URLs", "Expected 67 sitemap.xml URLs")
    txt = txt.replace("monitor-db-cache-2026-11-30z205", "monitor-db-cache-2026-11-30z210")
    txt = txt.replace("sw.js not bumped to z205", "sw.js not bumped to z210")

    w210_gate = """
    # Mega-Release Wave 206-210 checks: api/v1/direct_rf_miniled.json, 66 SEO pages, 67 sitemap URLs, CSV & Forum store links, /rf_kvm & /rf_240hz, sw.js z210
    with open("api/v1/direct_rf_miniled.json", "r", encoding="utf-8") as _f_drfm:
        _ddrfm = json.load(_f_drfm)
    assert isinstance(_ddrfm, list) and len(_ddrfm) >= 200, f"api/v1/direct_rf_miniled.json too small: {len(_ddrfm)}"
    assert "WINUI3_W210_EXPORT_AND_FORUM_LINKS" in (_aj + _ae), "split JS missing Wave 210 marker"
    _bot_txt210 = open("bot/telegram_bot.py", encoding="utf-8").read()
    assert "cmd_rf_kvm" in _bot_txt210 and "cmd_rf_240hz" in _bot_txt210, "bot/telegram_bot.py missing /rf_kvm or /rf_240hz"
    print(f"OK: Verified Mega-Release Wave 206-210 (direct_rf_miniled={len(_ddrfm)}, 66 SEO pages, 67 sitemap URLs, CSV & Forum store links, /rf_kvm & /rf_240hz, sw.js z210)")
"""
    if "Wave 206-210 checks" not in txt:
        anchor = '    print("\\nALL PRE-DEPLOY CHECKS PASSED!'
        assert anchor in txt, "pre_deploy_check.py final print anchor not found"
        txt = txt.replace(anchor, w210_gate + "\n" + anchor, 1)

    p.write_text(txt, encoding="utf-8")
    print("OK: patched scripts/pre_deploy_check.py")


if __name__ == "__main__":
    patch_html()
    patch_build_database()
    patch_bot()
    patch_sw()
    patch_pre_deploy()
