#!/usr/bin/env python3
"""Telegram-бот подбора мониторов с интерактивным кнопочным меню, сравнением,
Inline-режимом (@monitor_fdb_bot) и уведомлениями о снижении цен РФ (SQLite).
"""

import asyncio
import datetime
import glob
import hashlib
import json
import os
import re
import sqlite3
import urllib.parse
from telegram import (
    BotCommand,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    InlineQueryResultArticle,
    InputTextMessageContent,
    Update,
)
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    InlineQueryHandler,
)

MASTER_PATH = os.environ.get("MONITOR_DB_MASTER", "database_master.json")
SNAPSHOT_PATH = os.environ.get("MONITOR_DB_SNAPSHOT", "data/prices_rf_snapshot.json")
ALERTS_DB_PATH = os.environ.get("MONITOR_DB_ALERTS_DB", "alerts.db")
ALERT_CHECK_INTERVAL_SEC = int(os.environ.get("ALERT_CHECK_INTERVAL_SEC", "3600"))
PORTAL_URL = os.environ.get("MONITOR_PORTAL_URL", "https://tapocket.github.io/monitor_full_database/")
REPO_URL = os.environ.get("MONITOR_REPO_URL", "https://github.com/tapocket/monitor_full_database")


def load_catalog() -> list[dict]:
    with open(MASTER_PATH, "r", encoding="utf-8") as fp:
        return json.load(fp).get("catalog", [])


def init_alerts_db(db_path: str = ALERTS_DB_PATH) -> None:
    with sqlite3.connect(db_path) as conn:
        conn.execute(
            """CREATE TABLE IF NOT EXISTS price_alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                chat_id INTEGER NOT NULL,
                model_query TEXT NOT NULL,
                target_rub INTEGER NOT NULL,
                triggered INTEGER DEFAULT 0
            )"""
        )


def add_alert(chat_id: int, model_query: str, target_rub: int, db_path: str = ALERTS_DB_PATH) -> int:
    with sqlite3.connect(db_path) as conn:
        cur = conn.execute(
            "INSERT INTO price_alerts (chat_id, model_query, target_rub) VALUES (?, ?, ?)",
            (chat_id, model_query, target_rub),
        )
        return int(cur.lastrowid)


def list_alerts(chat_id: int, db_path: str = ALERTS_DB_PATH) -> list[tuple]:
    with sqlite3.connect(db_path) as conn:
        return conn.execute(
            "SELECT id, model_query, target_rub, triggered FROM price_alerts WHERE chat_id = ? ORDER BY id DESC",
            (chat_id,),
        ).fetchall()


def delete_alert(chat_id: int, alert_id: int, db_path: str = ALERTS_DB_PATH) -> bool:
    with sqlite3.connect(db_path) as conn:
        cur = conn.execute("DELETE FROM price_alerts WHERE chat_id = ? AND id = ?", (chat_id, alert_id))
        return cur.rowcount > 0


def find_triggered_alerts(snapshot_path: str = SNAPSHOT_PATH, db_path: str = ALERTS_DB_PATH) -> list[dict]:
    if not os.path.exists(snapshot_path):
        return []
    with open(snapshot_path, "r", encoding="utf-8") as fp:
        items = json.load(fp).get("items", [])

    triggered_msgs = []
    with sqlite3.connect(db_path) as conn:
        rows = conn.execute(
            "SELECT id, chat_id, model_query, target_rub FROM price_alerts WHERE triggered = 0"
        ).fetchall()
        for aid, chat_id, q, target in rows:
            ql = q.lower()
            for it in items:
                if ql in str(it.get("model_match", "")).lower():
                    best = min(
                        [p for p in (it.get("mp_rf_rub", 0), it.get("retail_rf_rub", 0)) if p and p > 0],
                        default=0,
                    )
                    if best > 0 and best <= target:
                        conn.execute("UPDATE price_alerts SET triggered = 1 WHERE id = ?", (aid,))
                        triggered_msgs.append({
                            "chat_id": chat_id,
                            "model": it.get("model_match", q),
                            "price": best,
                            "target": target,
                            "store": it.get("store", "Рынок РФ"),
                            "url": it.get("url", ""),
                        })
                        break
    return triggered_msgs


def load_service_menus() -> list[dict]:
    if not os.path.exists(MASTER_PATH):
        return []
    try:
        with open(MASTER_PATH, "r", encoding="utf-8") as fp:
            data = json.load(fp)
        return (data.get("ref_sheets") or {}).get("service_menus") or []
    except Exception:
        return []


CATALOG = load_catalog()
SERVICE_MENUS = load_service_menus() if os.path.exists(MASTER_PATH) else []
BY_ID = {int(m["id"]): m for m in CATALOG if "id" in m}
TIER_RANK = {"S": 0, "A": 1, "B": 2, "C": 3, "D": 4, "E": 5, "F": 6}




def load_price_drops(limit: int = 8) -> list[dict]:
    """Return top RF price drops / marketplace discounts from data/price_history/*.jsonl."""
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    ph_dir = os.path.join(base_dir, "data", "price_history")
    files = sorted(glob.glob(os.path.join(ph_dir, "*.jsonl")))
    by_model: dict[str, list[dict]] = {}
    for fp in files:
        try:
            with open(fp, "r", encoding="utf-8") as fh:
                for ln in fh:
                    ln = ln.strip()
                    if not ln:
                        continue
                    rec = json.loads(ln)
                    key = str(rec.get("model_match") or "").strip()
                    if key:
                        by_model.setdefault(key, []).append(rec)
        except Exception:
            continue

    cat_by_name = {str(m.get("model") or "").strip().lower(): m for m in CATALOG}
    drops = []
    for name, recs in by_model.items():
        latest = recs[-1]
        ret = int(latest.get("retail_rf_rub") or 0)
        mp = int(latest.get("mp_rf_rub") or 0)
        # Prefer historical drop across snapshots if present, otherwise retail vs marketplace spread
        first_mp = int(recs[0].get("mp_rf_rub") or recs[0].get("retail_rf_rub") or 0)
        if len(recs) > 1 and first_mp > mp > 0:
            diff = first_mp - mp
            pct = round(diff / first_mp * 100, 1)
            kind = "history"
            base_price = first_mp
            cur_price = mp
        elif ret > mp > 0:
            diff = ret - mp
            pct = round(diff / ret * 100, 1)
            kind = "spread"
            base_price = ret
            cur_price = mp
        else:
            continue
        if diff < 1500 or pct < 5.0 or pct > 52.0:
            continue
        m_obj = cat_by_name.get(name.lower())
        if not m_obj:
            ql = name.lower()
            m_obj = next((c for c in CATALOG if ql in str(c.get("model") or "").lower()), None)
        if not m_obj:
            continue
        # Only include models with a verified direct product link in RF stores
        has_direct = any(
            isinstance(st, dict)
            and str(st.get("url", "")).startswith("http")
            and "/search" not in str(st.get("url", "")).lower()
            and any(dom in str(st.get("url", "")).lower() for dom in (
                "dns-shop.ru/product/", "citilink.ru/product/", "regard.ru/product/",
                "onlinetrade.ru/catalogue/", "ozon.ru/product/", "ozon.ru/t/",
                "market.yandex.ru/card/", "market.yandex.ru/product", "wildberries.ru/catalog/"
            ))
            for st in (m_obj.get("stores") or [])
        )
        if not has_direct:
            continue
        res_l = str(m_obj.get("res") or "").lower()
        if cur_price < 10000 and any(k in res_l for k in ("2560", "3840", "3440", "5120", "4k", "qhd", "2k")):
            continue
        drops.append({
            "model": m_obj["model"],
            "brand": str(m_obj.get("brand") or "").strip().lower(),
            "id": m_obj["id"],
            "base": base_price,
            "cur": cur_price,
            "diff": diff,
            "pct": pct,
            "kind": kind,
            "store": latest.get("store") or "РФ",
            "date": latest.get("date") or "",
        })
    drops.sort(key=lambda x: (1 if x["kind"] == "history" else 0, x["pct"], x["diff"]), reverse=True)
    diversified, seen_brands = [], set()
    for d in drops:
        if d["brand"] in seen_brands:
            continue
        seen_brands.add(d["brand"])
        diversified.append(d)
        if len(diversified) >= limit:
            break
    return diversified




def _load_affiliates() -> dict:
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    p = os.path.join(base_dir, "config", "affiliates.json")
    if not os.path.exists(p):
        return {"enabled": False}
    try:
        with open(p, "r", encoding="utf-8") as fp:
            return json.load(fp)
    except Exception:
        return {"enabled": False}


AFFILIATES_CFG = _load_affiliates()


def wrap_affiliate_url(url: str) -> str:
    if not url or not AFFILIATES_CFG.get("enabled"):
        return url
    u_low = url.lower()
    ym = AFFILIATES_CFG.get("yandex_market") or {}
    if "market.yandex.ru" in u_low and ym.get("clid"):
        parts = urllib.parse.urlsplit(url)
        qs = dict(urllib.parse.parse_qsl(parts.query, keep_blank_values=True))
        qs["clid"] = str(ym["clid"])
        if ym.get("vid"):
            qs["vid"] = str(ym["vid"])
        if ym.get("erid"):
            qs["erid"] = str(ym["erid"])
        return urllib.parse.urlunsplit((parts.scheme, parts.netloc, parts.path, urllib.parse.urlencode(qs), parts.fragment))
    adm = AFFILIATES_CFG.get("admitad_deeplinks") or {}
    for dom, prefix in adm.items():
        if prefix and dom.lower() in u_low:
            sep = "" if prefix.endswith("=") else ("&ulp=" if "?" in prefix else "?ulp=")
            return f"{prefix}{sep}{urllib.parse.quote(url, safe='')}"
    return url


def is_pro_user(chat_id: int) -> bool:
    raw = os.environ.get("PRO_USER_IDS", "")
    ids = {x.strip() for x in raw.split(",") if x.strip()}
    return str(chat_id) in ids


def get_free_alerts_limit() -> int:
    try:
        return max(1, int(os.environ.get("FREE_ALERTS_LIMIT", "3")))
    except Exception:
        return 3


async def cmd_pro(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    lim = get_free_alerts_limit()
    pro_url = os.environ.get("PRO_CONTACT_URL", "").strip() or PORTAL_URL
    is_pro = is_pro_user(update.effective_chat.id)
    status_line = "*Ваш статус: Pro активен (безлимит алертов)*" if is_pro else f"*Ваш статус: Базовый (до {lim} активных алертов)*"
    text = (
        "*monitor_full_database Pro и персональный подбор*\n\n"
        f"{status_line}\n\n"
        "Что даёт Pro-подписка / личный подбор:\n"
        "• Безлимит на подписки о снижении цены (`/alert`)\n"
        "• Приоритетные уведомления о появлении дефицитных OLED и Mini-LED в РФ\n"
        "• Личный подбор 3 лучших моделей под ваш ПК, стол и бюджет с проверкой ревизии матрицы\n\n"
        "Вся база из 2 710 моделей, поиск, сравнение и тест ПВЗ навсегда остаются бесплатными."
    )
    kb = InlineKeyboardMarkup([
        [InlineKeyboardButton("Подключить Pro / Заказать подбор", url=pro_url)],
        [InlineKeyboardButton("Открыть веб-портал", url=PORTAL_URL)],
    ])
    await update.message.reply_text(text, parse_mode="Markdown", reply_markup=kb)

def fmt_rub(val) -> str:
    return f"{int(round(float(val or 0))):,}".replace(",", " ")


def search_models(query_tokens: list[str], limit: int = 5) -> list[dict]:
    budget = None
    diag_filter = None
    tokens = []
    for a in query_tokens:
        if re.fullmatch(r"\d{4,6}", a):
            budget = int(a)
        elif re.fullmatch(r"\d{2}(?:\.\d)?", a):
            diag_filter = float(a)
        elif a.strip():
            tokens.append(a.lower())

    matches = []
    for m in CATALOG:
        price = m.get("price_mp_rf") or m.get("hand") or m.get("rub") or 0
        if budget is not None and (price <= 0 or price > budget):
            continue
        if diag_filter is not None and abs(float(m.get("diag", 0)) - diag_filter) > 1.5:
            continue
        blob = f"{m.get('brand','')} {m.get('brand_canonical','')} {m.get('model','')} {m.get('ptype','')} {m.get('res','')}".lower()
        if all(t in blob for t in tokens):
            matches.append(m)

    matches.sort(
        key=lambda x: (
            TIER_RANK.get(str(x.get("tier", "E"))[:1], 5),
            -(x.get("max_hz") or 0),
            x.get("price_mp_rf") or x.get("hand") or 999999,
        )
    )
    deduped = []
    seen_models = set()
    for m in matches:
        mk = re.sub(r"\s+", " ", str(m.get("model", "")).strip().lower())
        if mk in seen_models:
            continue
        seen_models.add(mk)
        deduped.append(m)
        if len(deduped) >= limit:
            break
    return deduped


def compute_vesa_cts12_label(m: dict) -> str:
    """Estimate VESA DisplayHDR CTS 1.2 tier from panel type, HDR peak brightness, and local dimming zones."""
    ptype = str(m.get("ptype") or "").upper()
    hdr = 0
    try:
        import re as _re
        nums = [int(x) for x in _re.findall(r"\d{3,4}", str(m.get("hdr") or ""))]
        hdr = max(nums) if nums else 0
    except Exception:
        hdr = 0
    zones = 0
    try:
        import re as _re
        znums = [int(x) for x in _re.findall(r"\d+", str(m.get("zones") or ""))]
        zones = max(znums) if znums else 0
    except Exception:
        zones = 0

    if "OLED" in ptype:
        if hdr >= 1400: return "VESA DisplayHDR True Black 1400 (CTS 1.2, 2026)"
        if hdr >= 1000: return "VESA DisplayHDR True Black 1000 (CTS 1.2)"
        if hdr >= 600:  return "VESA DisplayHDR True Black 600 (CTS 1.2)"
        if hdr >= 500:  return "VESA DisplayHDR True Black 500 (CTS 1.2)"
        return "VESA DisplayHDR True Black 400 (CTS 1.2)"
    if zones >= 384 and hdr >= 1400: return "VESA DisplayHDR 1400 (CTS 1.2, 2D FALD)"
    if zones >= 384 and hdr >= 1000: return "VESA DisplayHDR 1000 (CTS 1.2, 2D FALD)"
    if hdr >= 600: return "VESA DisplayHDR 600 (CTS 1.2)"
    if hdr >= 500: return "VESA DisplayHDR 500 (CTS 1.2)"
    if hdr >= 400: return "VESA DisplayHDR 400 (CTS 1.2, 8b+2b FRC)"
    return "SDR / Базовый HDR (<400 нит)"


def format_model_card(m: dict) -> str:
    mp = int(m.get("price_mp_rf") or m.get("hand") or m.get("rub") or 0)
    retail = int(m.get("price_retail_rf") or 0)
    diff_line = ""
    if retail > 0 and mp > 0 and retail != mp:
        diff = retail - mp
        pct = round(diff / mp * 100)
        sign = "+" if diff > 0 else ""
        diff_line = f"\n• Разница розницы РФ vs МП: *{sign}{fmt_rub(diff)} ₽ ({sign}{pct}%)*"
    retail_line = f" | Розница РФ: *{fmt_rub(retail)} ₽*" if retail > 0 else ""
    vesa_label = compute_vesa_cts12_label(m)
    stores = [s for s in (m.get("stores") or []) if isinstance(s, dict) and s.get("url")]
    rf_count = sum(1 for s in stores if any(k in str(s.get("name", "")).lower() for k in ("dns", "ситилинк", "регард", "онлайнтрейд")))
    pvz_note = f"Розница РФ ({rf_count} маг., локальная гарантия)" if rf_count > 0 else "Маркетплейс / зарубеж (проверьте матрицу в ПВЗ)"
    ppi_info = compute_ppi_and_distance(m)
    ppi_line = f"\n• Плотность и посадка: {ppi_info}" if ppi_info else ""
    price_line = f"{price_line}{ppi_line}" if mp > 0 else "*уточняется в магазине*"
    return (
        f"*{m['model']}*\n"
        f"• Бренд: {m.get('brand_canonical', m.get('brand'))} | Год: {m.get('year')} | Тир: `{str(m.get('tier',''))[:1]}`\n"
        f"• Экран: {m.get('diag')}″ {m.get('res')} • {m.get('max_hz')} Гц\n"
        f"• Матрица: `{str(m.get('pmodel',''))[:90]}`\n"
        f"• Отклик GtG 80%: {m.get('gtg80')} мс | Контраст: {m.get('cr')}:1 | HDR: {m.get('hdr')} нит\n"
        f"• VESA CTS 1.2: `{vesa_label}`\n"
        f"• Цена «на руки» (МП/Ozon): *{fmt_rub(mp)} ₽*{retail_line}{diff_line}\n"
        f"• ПВЗ и гарантия: {pvz_note}\n"
        f"• Обзор: {m.get('rev_url') or 'Нет прямой ссылки'}"
    )


def model_card_keyboard(m: dict) -> InlineKeyboardMarkup:
    mid = int(m["id"])
    mp = int(m.get("price_mp_rf") or m.get("hand") or m.get("rub") or 0)
    target_10 = max(5000, int(round(mp * 0.9 / 500) * 500)) if mp > 0 else 30000
    enc_model = urllib.parse.quote(str(m.get("model", "")))
    issue_url = f"{REPO_URL}/issues/new?template=price-update-rf.yml&title=%5B%D0%A6%D0%B5%D0%BD%D0%B0+%D0%A0%D0%A4%5D+{enc_model}"
    model_deep_url = f"{PORTAL_URL.rstrip('/')}/#model={mid}"
    pvz_test_url = f"{PORTAL_URL.rstrip('/')}/#test=guided"

    rows = [
        [
            InlineKeyboardButton("Карточка на портале", url=model_deep_url),
            InlineKeyboardButton(f"Алерт ≤ {fmt_rub(target_10)} ₽", callback_data=f"al:{mid}:{target_10}"),
        ],
    ]

    # Add up to 4 direct store buttons (preferring direct /product/, /card/, /item/ links)
    stores = [s for s in (m.get("stores") or []) if isinstance(s, dict) and s.get("url")]
    stores.sort(key=lambda s: (0 if any(p in s["url"] for p in ("/product/", "/card/", "/item/", "/catalogue/")) else 1))
    store_btns = [InlineKeyboardButton(str(s.get("name", "Магазин"))[:22], url=s["url"]) for s in stores[:4]]
    for i in range(0, len(store_btns), 2):
        rows.append(store_btns[i:i+2])

    rows.append([
        InlineKeyboardButton("14-шаговый тест ПВЗ", url=pvz_test_url),
        InlineKeyboardButton("Чек-лист ПВЗ", callback_data="menu:pvz"),
    ])
    rows.append([
        InlineKeyboardButton("Сообщить цену РФ", url=issue_url),
        InlineKeyboardButton("Новый подбор", callback_data="menu:pick"),
    ])
    return InlineKeyboardMarkup(rows)


def main_menu_keyboard() -> InlineKeyboardMarkup:
    n_fmt = f"{len(CATALOG):,}".replace(",", " ")
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("Подобрать монитор по шагам", callback_data="menu:pick")],
        [
            InlineKeyboardButton("Топ OLED до 70к", callback_data="quick:70000:all:oled"),
            InlineKeyboardButton("Топ Mini-LED до 45к", callback_data="quick:45000:all:mini-led"),
        ],
        [
            InlineKeyboardButton("Скидки РФ (/drops)", callback_data="menu:drops"),
            InlineKeyboardButton("Чек-лист ПВЗ", callback_data="menu:pvz"),
        ],
        [
            InlineKeyboardButton("Мои подписки", callback_data="menu:alerts"),
            InlineKeyboardButton(f"Веб-портал ({n_fmt})", url=PORTAL_URL),
        ],
    ])


async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    text = (
        f"*monitor_full_database* — база мониторов ({len(CATALOG)} моделей).\n\n"
        "Выберите действие кнопками ниже или используйте команды:\n"
        "• `/find 50000 27 OLED` — быстрый поиск\n"
        "• `/oled [бюджет]` и `/miniled [бюджет]` — быстрые подборки\n"
        "• `/drops` — мониторинг скидок и выгодных цен в РФ\n"
        "• `/digest` — еженедельный дайджест новинок и скидок\n"
        "• `/model TCL 27R83U` — полная карточка модели\n"
        "• `/compare PG32UCDM vs 321URX` — сравнение двух моделей\n"
        "• `/pvz ASUS` — чек-лист приёмки и сервисное меню\n"
        "• `/alert TCL 27R83U 45000` — подписка на снижение цены\n\n"
        "В любом чате работает Inline-поиск: `@monitor_fdb_bot PG32UCDM`"
    )
    await update.message.reply_text(text, parse_mode="Markdown", reply_markup=main_menu_keyboard())


async def cmd_find(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    results = search_models(context.args or [], limit=5)
    if not results:
        await update.message.reply_text("Ничего не найдено по этим фильтрам. Попробуйте изменить бюджет или запрос.", reply_markup=main_menu_keyboard())
        return
    await send_search_results(update.message.reply_text, results, "*Подборка по вашему запросу:*")





def compute_ppi_and_distance(m: dict) -> str:
    """Calculate exact PPI, optimal eye distance (cm) and recommended OS scaling."""
    diag = float(m.get("diag") or 0)
    res_s = str(m.get("res") or "")
    rm = re.search(r"(\d{3,4})\s*[xх×]\s*(\d{3,4})", res_s)
    if diag <= 0 or not rm:
        return ""
    w_px, h_px = int(rm.group(1)), int(rm.group(2))
    ppi = round(((w_px ** 2 + h_px ** 2) ** 0.5) / diag)
    dist_cm = round(diag * 2.54 * 0.95)
    scale = "150–200% (HiDPI)" if ppi >= 155 else ("125–150%" if ppi >= 125 else "100%")
    return f"{ppi} PPI • дистанция ~{dist_cm}–{dist_cm + 15} см • масштаб {scale}"













def filter_dual_mode(max_rub: int | None = None, limit: int = 5) -> list[dict]:
    """Return top-rated Dual-Mode monitors (e.g., 4K 240Hz / FHD 480Hz, QHD 540Hz / HD 720Hz)."""
    pool = []
    for r in CATALOG:
        hay = f"{r.get('res', '')} {r.get('hz', '')} {r.get('model', '')} {r.get('alttab', '')}".lower()
        if not ("dual-mode" in hay or "dual mode" in hay or ("/" in str(r.get("hz") or "") and any(ch.isdigit() for ch in str(r.get("hz") or "")))):
            continue
        hand = int(r.get("hand") or 0)
        if max_rub and hand > 0 and hand > max_rub:
            continue
        pool.append(r)
    tier_rank = {"S+": 0, "S": 1, "A+": 2, "A": 3, "B+": 4, "B": 5}
    def _has_direct(m: dict) -> int:
        return 0 if any(isinstance(s, dict) and "/product/" in str(s.get("url", "")) for s in (m.get("stores") or [])) else 1
    pool.sort(key=lambda x: (tier_rank.get(str(x.get("tier") or "").split()[0], 9), _has_direct(x), int(x.get("hand") or 9999999)))
    return pool[:limit]


async def cmd_dualmode(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    raw = "".join(ch for ch in " ".join(context.args or []) if ch.isdigit())
    max_rub = int(raw) if raw else None
    res = filter_dual_mode(max_rub=max_rub, limit=5)
    if not res:
        await update.message.reply_text("Dual-Mode мониторы по заданному бюджету не найдены.")
        return
    hdr = "Топ-5 Dual-Mode мониторов (4K/FHD или QHD/HD)" + (f" до {fmt_rub(max_rub)} ₽:" if max_rub else ":")
    await send_search_results(update.message.reply_text, res, hdr)

def filter_priced_models(max_rub: int | None = None, limit: int = 5) -> list[dict]:
    """Return top-rated models with confirmed price > 0 (and optional max_rub cap)."""
    pool = [r for r in CATALOG if int(r.get("hand") or 0) > 0 and (not max_rub or int(r.get("hand") or 0) <= max_rub)]
    tier_rank = {"S+": 0, "S": 1, "A+": 2, "A": 3, "B+": 4, "B": 5}
    def _has_direct(m: dict) -> int:
        return 0 if any(isinstance(s, dict) and "/product/" in str(s.get("url", "")) for s in (m.get("stores") or [])) else 1
    pool.sort(key=lambda x: (tier_rank.get(str(x.get("tier") or "").split()[0], 9), _has_direct(x), int(x.get("hand") or 9999999)))
    return pool[:limit]


async def cmd_priced(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    raw = "".join(ch for ch in " ".join(context.args or []) if ch.isdigit())
    max_rub = int(raw) if raw else None
    res = filter_priced_models(max_rub=max_rub, limit=5)
    if not res:
        await update.message.reply_text("Модели с подтверждённой ценой по заданному бюджету не найдены.")
        return
    hdr = "Топ-5 моделей с подтверждённой ценой" + (f" до {fmt_rub(max_rub)} ₽:" if max_rub else ":")
    await send_search_results(update.message.reply_text, res, hdr)

def search_reviewed_models(query_tokens: list[str], limit: int = 5) -> list[dict]:
    """Return models that have a verified review URL (http/https), optionally filtered by query tokens."""
    toks = [t.strip().lower() for t in (query_tokens or []) if t.strip()]
    pool = []
    for r in CATALOG:
        rev_u = str(r.get("rev_url") or "").strip()
        if not rev_u.startswith("http"):
            continue
        if toks:
            hay = f"{r.get('brand', '')} {r.get('model', '')} {r.get('rev_auth', '')} {r.get('ptype', '')}".lower()
            if not all(t in hay for t in toks):
                continue
        pool.append(r)
    tier_rank = {"S+": 0, "S": 1, "A+": 2, "A": 3, "B+": 4, "B": 5}
    pool.sort(key=lambda x: (tier_rank.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    return pool[:limit]


async def cmd_review(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    res = search_reviewed_models(list(context.args or []), limit=5)
    if not res:
        await update.message.reply_text("Модели с подтверждённым обзором по этому запросу не найдены. Пример: `/review oled` или `/review asus`.", parse_mode="Markdown")
        return
    await send_search_results(update.message.reply_text, res, "*Модели с проверенным обзором:*")

def build_help_message() -> str:
    """Return a concise grouped command reference for /help."""
    return (
        "*Справка по командам monitor_full_database*\n\n"
        "*Поиск и быстрый подбор:*\n"
        "• `/find <запрос>` — поиск по модели/бренду\n"
        "• `/budget <сумма>` — топ-5 в бюджете (напр. `/budget 35000`)\n• `/priced [бюджет]` — только модели с подтверждённой ценой\n"
        "• `/size <дюймы> [бюджет]` — топ-5 по диагонали (напр. `/size 27 40000`)\n"
        "• `/brand <бренд> [бюджет]` — топ-5 бренда (напр. `/brand lg 60000`)\n"
        "• `/hz <герцовка> [бюджет]` — от заданной частоты (напр. `/hz 240`)\n• `/dualmode [бюджет]` — двухрежимные (4K 240 ↔ FHD 480 Гц)\n"
        "• `/4k [бюджет]` / `/ultrawide [бюджет]` / `/kvm [бюджет]`\n"
        "• `/truehdr [бюджет]` / `/oled [дюймы] [бюджет]` / `/miniled [дюймы] [бюджет]`\n\n"
        "*Анализ, ПВЗ и алерты:*\n"
        "• `/model <название>` — подробная карточка + PPI и дистанция\n• `/review [запрос]` — модели с прямой ссылкой на обзор\n"
        "• `/compare A vs B` (или `/compare A`) — сравнение в лоб + автоподбор пары\n"
        "• `/pvz <бренд>` — вход в сервисное меню (47 брендов)\n"
        "• `/pick` — выбор дня • `/drops` — скидки РФ • `/stats` — сводка базы\n"
        "• `/alert <модель> <цена>`, `/myalerts`, `/delalert <id>`"
    )


async def cmd_help(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(build_help_message(), parse_mode="Markdown")

def build_stats_message() -> str:
    """Return a concise live summary of the monitor database for /stats."""
    total = len(CATALOG)
    brands = len({str(r.get("brand_canonical") or r.get("brand") or "").strip() for r in CATALOG if r.get("brand")})
    oled = sum(1 for r in CATALOG if "oled" in str(r.get("ptype") or "").lower())
    miniled = sum(1 for r in CATALOG if "mini-led" in str(r.get("ptype") or "").lower() or "miniled" in str(r.get("ptype") or "").lower())
    true_hdr = sum(1 for r in CATALOG if "oled" in str(r.get("ptype") or "").lower() or (isinstance(r.get("zones"), (int, float)) and r["zones"] >= 300))
    direct_rf = sum(1 for r in CATALOG if any(isinstance(s, dict) and any(k in str(s.get("url") or "") for k in ("/product/", "/card/", "/detail")) for s in (r.get("stores") or [])))
    return (
        f"*Сводка базы monitor_full_database*\n"
        f"• Моделей в базе: *{total:,}* ({brands} брендов)\n"
        f"• OLED / QD-OLED / Tandem: *{oled}*\n"
        f"• Mini-LED FALD: *{miniled}*\n"
        f"• Настоящий HDR (OLED + Mini-LED ≥300 зон): *{true_hdr}*\n"
        f"• Прямых карточек магазинов РФ: *{direct_rf}*\n"
        f"Портал: {PORTAL_URL}"
    ).replace(",", " ")


async def cmd_stats(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(build_stats_message(), parse_mode="Markdown", disable_web_page_preview=True)

def filter_by_hz(min_hz: int, max_rub: int | None = None, limit: int = 5) -> list[dict]:
    """Return top-rated high-refresh monitors with refresh rate >= min_hz and optional budget."""
    pool = []
    for r in CATALOG:
        hz_val = 0
        for field in ("max_hz", "hz"):
            nums = re.findall(r"\d+", str(r.get(field) or ""))
            if nums:
                hz_val = max(hz_val, max(int(n) for n in nums))
        if hz_val < min_hz:
            continue
        hand = int(r.get("hand") or 0)
        if max_rub and hand > 0 and hand > max_rub:
            continue
        pool.append(r)
    tier_rank = {"S+": 0, "S": 1, "A+": 2, "A": 3, "B+": 4, "B": 5}
    def _has_direct(m: dict) -> int:
        return 0 if any(isinstance(s, dict) and "/product/" in str(s.get("url", "")) for s in (m.get("stores") or [])) else 1
    pool.sort(key=lambda x: (tier_rank.get(str(x.get("tier") or "").split()[0], 9), _has_direct(x), int(x.get("hand") or 9999999)))
    return pool[:limit]


async def cmd_hz(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    args = context.args or []
    if not args:
        await update.message.reply_text("Укажите минимальную герцовку и (опционально) бюджет, например: /hz 240 40000 или /hz 360")
        return
    digits_hz = "".join(ch for ch in args[0] if ch.isdigit())
    if not digits_hz:
        await update.message.reply_text("Не удалось распознать частоту. Пример: /hz 240 или /hz 360 70000")
        return
    min_hz = int(digits_hz)
    max_rub = None
    if len(args) >= 2:
        digits_b = "".join(ch for ch in args[1] if ch.isdigit())
        if digits_b:
            max_rub = int(digits_b)
    res = filter_by_hz(min_hz=min_hz, max_rub=max_rub, limit=5)
    if not res:
        await update.message.reply_text(f"Мониторы от {min_hz} Гц по заданному бюджету не найдены.")
        return
    hdr = f"Топ-5 мониторов от {min_hz} Гц" + (f" до {fmt_rub(max_rub)} ₽:" if max_rub else ":")
    await send_search_results(update.message.reply_text, res, hdr)

def filter_by_kvm(max_rub: int | None = None, limit: int = 5) -> list[dict]:
    """Return top-rated monitors with hardware KVM switch (and optional max_rub budget)."""
    pool = []
    for r in CATALOG:
        has_kvm = bool(r.get("has_kvm")) or ("kvm" in str(r.get("ports") or "").lower()) or ("kvm" in str(r.get("kvm") or "").lower() and "нет" not in str(r.get("kvm") or "").lower()[:6])
        if not has_kvm:
            continue
        hand = int(r.get("hand") or 0)
        if max_rub and hand > 0 and hand > max_rub:
            continue
        pool.append(r)
    tier_rank = {"S+": 0, "S": 1, "A+": 2, "A": 3, "B+": 4, "B": 5}
    def _has_direct(m: dict) -> int:
        return 0 if any(isinstance(s, dict) and "/product/" in str(s.get("url", "")) for s in (m.get("stores") or [])) else 1
    pool.sort(key=lambda x: (tier_rank.get(str(x.get("tier") or "").split()[0], 9), _has_direct(x), int(x.get("hand") or 9999999)))
    return pool[:limit]


async def cmd_kvm(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    raw = "".join(ch for ch in " ".join(context.args or []) if ch.isdigit())
    max_rub = int(raw) if raw else None
    res = filter_by_kvm(max_rub=max_rub, limit=5)
    if not res:
        await update.message.reply_text("Мониторы с KVM-переключателем по заданному бюджету не найдены.")
        return
    hdr = "Топ-5 мониторов с KVM и USB-C" + (f" до {fmt_rub(max_rub)} ₽:" if max_rub else ":")
    await send_search_results(update.message.reply_text, res, hdr)

def filter_by_4k(max_rub: int | None = None, limit: int = 5) -> list[dict]:
    """Return top-rated 4K UHD (3840x2160) models with optional budget."""
    pool = []
    for r in CATALOG:
        res_s = str(r.get("res") or "").lower()
        cat_s = str(r.get("cat") or "").lower()
        if "3840" not in res_s and "4k" not in cat_s:
            continue
        hand = int(r.get("hand") or 0)
        if max_rub and hand > 0 and hand > max_rub:
            continue
        pool.append(r)
    tier_rank = {"S+": 0, "S": 1, "A+": 2, "A": 3, "B+": 4, "B": 5}
    def _has_direct(m: dict) -> int:
        return 0 if any(isinstance(s, dict) and "/product/" in str(s.get("url", "")) for s in (m.get("stores") or [])) else 1
    pool.sort(key=lambda x: (tier_rank.get(str(x.get("tier") or "").split()[0], 9), _has_direct(x), int(x.get("hand") or 9999999)))
    return pool[:limit]


def filter_by_ultrawide(max_rub: int | None = None, limit: int = 5) -> list[dict]:
    """Return top-rated UltraWide (21:9 / 32:9, 3440x1440 / 5120x1440 / 5120x2160) models."""
    pool = []
    for r in CATALOG:
        res_s = str(r.get("res") or "").lower()
        asp_s = str(r.get("aspect") or "").lower()
        if not any(k in res_s for k in ("3440", "5120", "3840x1600", "uwqhd", "dqhd")) and not any(k in asp_s for k in ("21:9", "32:9")):
            continue
        hand = int(r.get("hand") or 0)
        if max_rub and hand > 0 and hand > max_rub:
            continue
        pool.append(r)
    tier_rank = {"S+": 0, "S": 1, "A+": 2, "A": 3, "B+": 4, "B": 5}
    def _has_direct(m: dict) -> int:
        return 0 if any(isinstance(s, dict) and "/product/" in str(s.get("url", "")) for s in (m.get("stores") or [])) else 1
    pool.sort(key=lambda x: (tier_rank.get(str(x.get("tier") or "").split()[0], 9), _has_direct(x), int(x.get("hand") or 9999999)))
    return pool[:limit]


async def cmd_4k(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    raw = "".join(ch for ch in " ".join(context.args or []) if ch.isdigit())
    max_rub = int(raw) if raw else None
    res = filter_by_4k(max_rub=max_rub, limit=5)
    if not res:
        await update.message.reply_text("4K-мониторы по заданному бюджету не найдены.")
        return
    hdr = "Топ-5 4K-мониторов" + (f" до {fmt_rub(max_rub)} ₽:" if max_rub else ":")
    await send_search_results(update.message.reply_text, res, hdr)


async def cmd_ultrawide(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    raw = "".join(ch for ch in " ".join(context.args or []) if ch.isdigit())
    max_rub = int(raw) if raw else None
    res = filter_by_ultrawide(max_rub=max_rub, limit=5)
    if not res:
        await update.message.reply_text("UltraWide-мониторы по заданному бюджету не найдены.")
        return
    hdr = "Топ-5 UltraWide-мониторов (21:9 / 32:9)" + (f" до {fmt_rub(max_rub)} ₽:" if max_rub else ":")
    await send_search_results(update.message.reply_text, res, hdr)

def filter_by_brand(brand_query: str, max_rub: int | None = None, limit: int = 5) -> list[dict]:
    """Return top-rated models for a brand substring and optional max_rub budget."""
    q = (brand_query or "").strip().lower()
    if not q:
        return []
    pool = []
    for r in CATALOG:
        hay = f"{r.get('brand', '')} {r.get('brand_canonical', '')} {r.get('subbrand', '')}".lower()
        if q not in hay:
            continue
        hand = int(r.get("hand") or 0)
        if max_rub and hand > 0 and hand > max_rub:
            continue
        pool.append(r)
    tier_rank = {"S+": 0, "S": 1, "A+": 2, "A": 3, "B+": 4, "B": 5}
    def _has_direct(m: dict) -> int:
        return 0 if any(isinstance(s, dict) and "/product/" in str(s.get("url", "")) for s in (m.get("stores") or [])) else 1
    pool.sort(key=lambda x: (tier_rank.get(str(x.get("tier") or "").split()[0], 9), _has_direct(x), int(x.get("hand") or 9999999)))
    return pool[:limit]


async def cmd_brand(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    args = context.args or []
    if not args:
        await update.message.reply_text("Укажите бренд и (опционально) бюджет, например: /brand lg 60000 или /brand msi")
        return
    brand_q = args[0]
    max_rub = None
    if len(args) >= 2:
        digits = "".join(ch for ch in args[1] if ch.isdigit())
        if digits:
            max_rub = int(digits)
    res = filter_by_brand(brand_query=brand_q, max_rub=max_rub, limit=5)
    if not res:
        await update.message.reply_text(f"Модели бренда «{brand_q}» не найдены.")
        return
    hdr = f"Топ-5 мониторов {brand_q.upper()}" + (f" до {fmt_rub(max_rub)} ₽:" if max_rub else ":")
    await send_search_results(update.message.reply_text, res, hdr)

def filter_by_size(diag: float, max_rub: int | None = None, limit: int = 5) -> list[dict]:
    """Return top-rated models matching target diagonal (±0.8 inch) and optional budget."""
    pool = []
    for r in CATALOG:
        try:
            d = float(r.get("diag") or 0)
        except (TypeError, ValueError):
            continue
        if abs(d - diag) > 0.8:
            continue
        hand = int(r.get("hand") or 0)
        if max_rub and hand > 0 and hand > max_rub:
            continue
        pool.append(r)
    tier_rank = {"S+": 0, "S": 1, "A+": 2, "A": 3, "B+": 4, "B": 5}
    def _has_direct(m: dict) -> int:
        return 0 if any(isinstance(s, dict) and "/product/" in str(s.get("url", "")) for s in (m.get("stores") or [])) else 1
    pool.sort(key=lambda x: (tier_rank.get(str(x.get("tier") or "").split()[0], 9), _has_direct(x), int(x.get("hand") or 9999999)))
    return pool[:limit]


async def cmd_size(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    args = context.args or []
    if not args:
        await update.message.reply_text("Укажите диагональ в дюймах и (опционально) бюджет, например: /size 27 или /size 32 90000")
        return
    try:
        diag = float(args[0].replace(",", ".").replace('"', "").replace("″", ""))
    except ValueError:
        await update.message.reply_text("Не удалось распознать диагональ. Пример: /size 27 или /size 34 80000")
        return
    max_rub = None
    if len(args) >= 2:
        digits = "".join(ch for ch in args[1] if ch.isdigit())
        if digits:
            max_rub = int(digits)
    res = filter_by_size(diag=diag, max_rub=max_rub, limit=5)
    if not res:
        await update.message.reply_text(f"Мониторы с диагональю ~{diag:g}″ не найдены.")
        return
    hdr = f"Топ-5 мониторов ~{diag:g}″" + (f" до {fmt_rub(max_rub)} ₽:" if max_rub else ":")
    await send_search_results(update.message.reply_text, res, hdr)

def filter_by_budget(max_rub: int, limit: int = 5) -> list[dict]:
    """Return top-rated models within max_rub budget (hand price > 0 and <= max_rub)."""
    pool = []
    for r in CATALOG:
        hand = int(r.get("hand") or 0)
        if hand <= 0 or hand > max_rub:
            continue
        pool.append(r)
    tier_rank = {"S+": 0, "S": 1, "A+": 2, "A": 3, "B+": 4, "B": 5}
    def _has_direct(m: dict) -> int:
        return 0 if any(isinstance(s, dict) and "/product/" in str(s.get("url", "")) for s in (m.get("stores") or [])) else 1
    pool.sort(key=lambda x: (tier_rank.get(str(x.get("tier") or "").split()[0], 9), _has_direct(x), -int(x.get("hand") or 0)))
    return pool[:limit]


async def cmd_budget(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    raw = "".join(ch for ch in " ".join(context.args or []) if ch.isdigit())
    if not raw:
        await update.message.reply_text("Укажите бюджет в рублях, например: /budget 35000")
        return
    max_rub = int(raw)
    res = filter_by_budget(max_rub=max_rub, limit=5)
    if not res:
        await update.message.reply_text(f"Мониторы в бюджете до {fmt_rub(max_rub)} ₽ не найдены.")
        return
    await send_search_results(update.message.reply_text, res, f"Топ-5 мониторов в бюджете до {fmt_rub(max_rub)} ₽:")

def filter_true_hdr(max_rub: int | None = None, limit: int = 5) -> list[dict]:
    """Return top True HDR models (OLED or Mini-LED >= 300 zones)."""
    pool = []
    for r in CATALOG:
        ptype = str(r.get("ptype") or "").lower()
        zones = r.get("zones") if isinstance(r.get("zones"), (int, float)) else 0
        if not ("oled" in ptype or zones >= 300):
            continue
        hand = int(r.get("hand") or 0)
        if max_rub and hand > 0 and hand > max_rub:
            continue
        pool.append(r)
    tier_rank = {"S+": 0, "S": 1, "A+": 2, "A": 3, "B": 4}
    pool.sort(key=lambda x: (tier_rank.get(str(x.get("tier") or "").split()[0], 9), int(x.get("hand") or 9999999)))
    return pool[:limit]



def pick_monitor_of_the_day() -> dict | None:
    """Deterministic daily S-Tier monitor highlight with a direct RF store card."""
    import datetime as _dt
    pool = [
        r for r in CATALOG
        if str(r.get("tier") or "").startswith("S")
        and any(isinstance(s, dict) and "/product/" in str(s.get("url", "")) for s in (r.get("stores") or []))
    ]
    if not pool:
        pool = [r for r in CATALOG if str(r.get("tier") or "").startswith("S")]
    if not pool:
        return None
    idx = _dt.date.today().toordinal() % len(pool)
    return pool[idx]



def build_channel_post_digest() -> str:
    """Build a ready-to-publish Telegram channel post (Top-3 RF drops + Pick of the Day)."""
    lines = ["*Дайджест мониторов — лучшие цены и выбор дня*\n"]
    drops = find_top_rf_drops(limit=3) if "find_top_rf_drops" in globals() else []
    if drops:
        lines.append("*Топ-3 выгодных цены в РФ:*")
        for i, d in enumerate(drops[:3], 1):
            lines.append(f"{i}. *{d['model']}* — *{fmt_rub(d['cur'])} ₽* (−{d['pct']}%, {d['store']})")
        lines.append("")
    pick = pick_monitor_of_the_day()
    if pick:
        hand = fmt_rub(int(pick.get("hand") or 0))
        lines.append(f"*Выбор дня:* *{pick.get('brand', '')} {pick.get('model', '')}*")
        lines.append(f"• {pick.get('diag', '')}″ {pick.get('res', '')} • {pick.get('hz', '')} Гц • {pick.get('ptype', '')}")
        lines.append(f"• Итого на руки: *{hand} ₽*")
        ppi = compute_ppi_and_distance(pick)
        if ppi:
            lines.append(f"• {ppi}")
        lines.append("")
    lines.append(f"Полная база ({len(CATALOG)} моделей) и 26 тестов: {PORTAL_URL}")
    return "\n".join(lines)


async def cmd_post(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(build_channel_post_digest(), parse_mode="Markdown")


async def cmd_pick(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    m = pick_monitor_of_the_day()
    if not m:
        await update.message.reply_text("Сегодня подборка недоступна.")
        return
    await update.message.reply_text(
        "*Подбор дня (S-Tier с прямой карточкой РФ):*\n\n" + format_model_card(m),
        parse_mode="Markdown",
        reply_markup=model_card_keyboard(m),
    )


async def cmd_truehdr(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    max_rub = None
    for tok in (context.args or []):
        if tok.isdigit() and int(tok) >= 10000:
            max_rub = int(tok)
            break
    results = filter_true_hdr(max_rub=max_rub, limit=5)
    if not results:
        await update.message.reply_text("Настоящие HDR-мониторы (OLED / Mini-LED ≥300 зон) по этому бюджету не найдены. Пример: `/truehdr 60000`.", parse_mode="Markdown", reply_markup=main_menu_keyboard())
        return
    title = f"*Топ настоящих HDR-мониторов" + (f" до {max_rub:,} ₽".replace(",", " ") if max_rub else "") + ":*"
    await send_search_results(update.message.reply_text, results, title)



def filter_panel_tech(tech_kind: str, diag: float | None = None, max_rub: int | None = None, limit: int = 5) -> list[dict]:
    """Filter OLED or Mini-LED models with optional diagonal (±0.8") and max_rub budget."""
    pool = []
    for r in CATALOG:
        ptype = str(r.get("ptype") or "").lower()
        zones = r.get("zones") if isinstance(r.get("zones"), (int, float)) else 0
        if tech_kind == "oled":
            if "oled" not in ptype:
                continue
        else:
            if not ("mini-led" in ptype or "miniled" in ptype or zones >= 300):
                continue
        if diag is not None:
            try:
                if abs(float(r.get("diag") or 0) - diag) > 0.8:
                    continue
            except (TypeError, ValueError):
                continue
        hand = int(r.get("hand") or 0)
        if max_rub and hand > 0 and hand > max_rub:
            continue
        pool.append(r)
    tier_rank = {"S+": 0, "S": 1, "A+": 2, "A": 3, "B+": 4, "B": 5}
    def _has_direct(m: dict) -> int:
        return 0 if any(isinstance(s, dict) and "/product/" in str(s.get("url", "")) for s in (m.get("stores") or [])) else 1
    pool.sort(key=lambda x: (tier_rank.get(str(x.get("tier") or "").split()[0], 9), _has_direct(x), int(x.get("hand") or 9999999)))
    return pool[:limit]


def _parse_diag_and_budget(args: list[str]) -> tuple[float | None, int | None]:
    diag = None
    max_rub = None
    for tok in (args or []):
        clean = tok.replace(",", ".").replace('"', "").replace("″", "").strip()
        try:
            val = float(clean)
        except ValueError:
            digits = "".join(ch for ch in clean if ch.isdigit())
            if not digits:
                continue
            val = float(digits)
        if 13 <= val <= 65 and diag is None:
            diag = val
        elif val >= 1000 and max_rub is None:
            max_rub = int(val)
    return diag, max_rub

async def cmd_oled(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    diag, max_rub = _parse_diag_and_budget(list(context.args or []))
    results = filter_panel_tech("oled", diag=diag, max_rub=max_rub, limit=5)
    if not results:
        await update.message.reply_text("OLED-модели по этим параметрам не найдены. Пример: `/oled 32 100000` или `/oled 27`.", parse_mode="Markdown", reply_markup=main_menu_keyboard())
        return
    parts = ["*Топ OLED-мониторов"]
    if diag:
        parts.append(f" ~{diag:g}″")
    if max_rub:
        parts.append(f" до {fmt_rub(max_rub)} ₽")
    parts.append(":*")
    await send_search_results(update.message.reply_text, results, "".join(parts))


async def cmd_miniled(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    diag, max_rub = _parse_diag_and_budget(list(context.args or []))
    results = filter_panel_tech("miniled", diag=diag, max_rub=max_rub, limit=5)
    if not results:
        await update.message.reply_text("Mini-LED модели по этим параметрам не найдены. Пример: `/miniled 27 40000` или `/miniled 32`.", parse_mode="Markdown", reply_markup=main_menu_keyboard())
        return
    parts = ["*Топ Mini-LED мониторов (FALD)"]
    if diag:
        parts.append(f" ~{diag:g}″")
    if max_rub:
        parts.append(f" до {fmt_rub(max_rub)} ₽")
    parts.append(":*")
    await send_search_results(update.message.reply_text, results, "".join(parts))


def format_drops_message(drops: list[dict]) -> tuple[str, InlineKeyboardMarkup]:
    if not drops:
        return "Данных по снижениям цен пока нет.", main_menu_keyboard()
    lines = ["*Выгодные цены и снижения в РФ (по базе истории цен):*"]
    kb = []
    for i, d in enumerate(drops, 1):
        tag = "снижение" if d["kind"] == "history" else "дешевле розницы"
        lines.append(
            f"{i}. *{d['model']}*\n"
            f"   *{fmt_rub(d['cur'])} ₽* вместо `{fmt_rub(d['base'])} ₽` (−{fmt_rub(d['diff'])} ₽ / −{d['pct']}%, {tag} • {d['store']})"
        )
        if d.get("id"):
            kb.append([InlineKeyboardButton(f"{i}. {str(d['model'])[:38]}", callback_data=f"card:{d['id']}")])
    kb.append([InlineKeyboardButton("Открыть фильтр скидок на портале", url=PORTAL_URL)])
    return "\n".join(lines), InlineKeyboardMarkup(kb)




def build_weekly_digest_text() -> tuple[str, InlineKeyboardMarkup]:
    today = datetime.date.today().strftime("%d.%m.%Y")
    total = len(CATALOG)
    oled_cnt = sum(1 for m in CATALOG if "oled" in (str(m.get("ptype", "")) + " " + str(m.get("model", ""))).lower())
    mini_cnt = sum(1 for m in CATALOG if "mini-led" in str(m.get("ptype", "")).lower())
    dns_cnt = sum(1 for m in CATALOG for st in (m.get("stores") or []) if isinstance(st, dict) and "dns-shop.ru/product/" in str(st.get("url", "")))

    fresh = CATALOG[-5:][::-1]
    drops = load_price_drops(limit=5)

    lines = [
        f"*Еженедельный дайджест monitor_full_database ({today})*",
        f"В базе: *{total}* моделей ({oled_cnt} OLED • {mini_cnt} Mini-LED • {dns_cnt} прямых карточек DNS)",
        "",
        "🆕 *Свежие новинки в каталоге:*",
    ]
    for m in fresh:
        p_str = f"{fmt_rub(m.get('hand'))} ₽" if m.get("hand") else "ожидается"
        lines.append(f"• *{m['model']}* — {m.get('diag')}″ {m.get('res')} • {m.get('max_hz') or m.get('hz')} Гц ({p_str})")

    if drops:
        lines.append("")
        lines.append("*Топ-5 выгодных цен и скидок РФ на этой неделе:*")
        for d in drops:
            lines.append(
                f"• *{d['model']}* — *{fmt_rub(d['cur'])} ₽* вместо `{fmt_rub(d['base'])} ₽` (−{d['pct']}% • {d['store']})"
            )

    lines.append("")
    lines.append(f"Полный интерактивный каталог и тест ПВЗ: {PORTAL_URL}")
    kb = InlineKeyboardMarkup([
        [
            InlineKeyboardButton("Открыть портал", url=PORTAL_URL),
            InlineKeyboardButton("Режим ПВЗ", url=f"{PORTAL_URL.rstrip('/')}/#tab=tests"),
        ],
        [
            InlineKeyboardButton("Все скидки (/drops)", callback_data="menu:drops"),
            InlineKeyboardButton("Подобрать монитор", callback_data="menu:pick"),
        ],
    ])
    return "\n".join(lines), kb


async def cmd_digest(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    text, kb = build_weekly_digest_text()
    await update.message.reply_text(text, parse_mode="Markdown", reply_markup=kb)


async def weekly_digest_loop(app: Application) -> None:
    """If TELEGRAM_DIGEST_CHAT_ID is set in bot/.env, post weekly digest every Monday ~10:00 MSK."""
    target_chat = os.environ.get("TELEGRAM_DIGEST_CHAT_ID", "").strip()
    if not target_chat:
        return
    last_sent_week = None
    while True:
        try:
            now = datetime.datetime.utcnow() + datetime.timedelta(hours=3)  # MSK
            iso_week = now.isocalendar()[:2]
            if now.weekday() == 0 and now.hour == 10 and last_sent_week != iso_week:
                text, kb = build_weekly_digest_text()
                await app.bot.send_message(chat_id=target_chat, text=text, parse_mode="Markdown", reply_markup=kb)
                last_sent_week = iso_week
        except Exception:
            pass
        await asyncio.sleep(1800)


async def cmd_drops(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    drops = load_price_drops(limit=7)
    text, kb = format_drops_message(drops)
    await update.message.reply_text(text, parse_mode="Markdown", reply_markup=kb)


async def send_search_results(reply_fn, results: list[dict], header: str) -> None:
    lines = [header]
    kb = []
    for i, m in enumerate(results, 1):
        mp = fmt_rub(m.get("price_mp_rf") or m.get("hand"))
        lines.append(
            f"{i}. *{m['model']}*\n"
            f"   {m.get('diag')}″ • {m.get('res')} • {m.get('max_hz')} Гц • Тир `{str(m.get('tier',''))[:1]}` | *{mp} ₽*"
        )
        kb.append([InlineKeyboardButton(f"{i}. {str(m['model'])[:38]}", callback_data=f"card:{m['id']}")])
    kb.append([InlineKeyboardButton("Новый подбор", callback_data="menu:pick")])
    await reply_fn("\n".join(lines), parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(kb))


async def cmd_model(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    q = context.args or []
    if not q:
        await update.message.reply_text("Укажите модель, например: `/model TCL 27R83U`", parse_mode="Markdown")
        return
    results = search_models(q, limit=1)
    if not results:
        await update.message.reply_text("Модель не найдена. Проверьте точный индекс.")
        return
    m = results[0]
    await update.message.reply_text(format_model_card(m), parse_mode="Markdown", reply_markup=model_card_keyboard(m))



def find_closest_competitor(base: dict) -> dict | None:
    """Find the closest same-class competitor for single-model /compare <model>."""
    base_id = base.get("id")
    base_cat = str(base.get("cat") or "")
    base_diag = float(base.get("diag") or 27)
    base_hand = int(base.get("hand") or 0)
    cands = [r for r in CATALOG if r.get("id") != base_id and str(r.get("cat") or "") == base_cat]
    if not cands:
        cands = [r for r in CATALOG if r.get("id") != base_id]
    if not cands:
        return None
    def _dist(x: dict) -> float:
        d_diag = abs(float(x.get("diag") or 27) - base_diag) * 20000
        x_hand = int(x.get("hand") or 0)
        d_price = abs(x_hand - base_hand) if (base_hand > 0 and x_hand > 0) else 15000
        return d_diag + d_price
    cands.sort(key=_dist)
    return cands[0]

async def cmd_compare(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    raw = " ".join(context.args or []).strip()
    if not raw:
        await update.message.reply_text("Формат: `/compare PG32UCDM vs 321URX` или `/compare PG32UCDM` (автоподбор конкурента)", parse_mode="Markdown")
        return
    if " vs " in raw.lower():
        p1, p2 = re.split(r"\s+vs\s+", raw, maxsplit=1, flags=re.I)
        r1, r2 = search_models(p1.split(), limit=1), search_models(p2.split(), limit=1)
        if not r1 or not r2:
            await update.message.reply_text("Не удалось найти одну из моделей для сравнения. Проверьте названия.")
            return
        a, b = r1[0], r2[0]
    else:
        r1 = search_models(raw.split(), limit=1)
        if not r1:
            await update.message.reply_text("Модель для сравнения не найдена. Проверьте название.")
            return
        a = r1[0]
        b = find_closest_competitor(a)
        if not b:
            await update.message.reply_text("Не удалось подобрать конкурента для этой модели.")
            return
    text = (
        f"*Сравнение в лоб:*\n"
        f"1⃣ *{a['model']}*\n"
        f"2⃣ *{b['model']}*\n\n"
        f"• Экран: `{a.get('diag')}″ {a.get('res')}` vs `{b.get('diag')}″ {b.get('res')}`\n"
        f"• Частота: *{a.get('max_hz')} Гц* vs *{b.get('max_hz')} Гц*\n"
        f"• GtG 80%: *{a.get('gtg80')} мс* vs *{b.get('gtg80')} мс*\n"
        f"• HDR пик: *{a.get('hdr')} нит* vs *{b.get('hdr')} нит*\n"
        f"• Контраст: `{a.get('cr')}:1` vs `{b.get('cr')}:1`\n"
        f"• Тир: `{str(a.get('tier',''))[:1]}` vs `{str(b.get('tier',''))[:1]}`\n"
        f"• Цена «на руки»: *{fmt_rub(a.get('price_mp_rf') or a.get('hand'))} ₽* vs *{fmt_rub(b.get('price_mp_rf') or b.get('hand'))} ₽*"
    )
    kb = InlineKeyboardMarkup([
        [
            InlineKeyboardButton(f"1⃣ {str(a['model'])[:22]}", callback_data=f"m:{a['id']}"),
            InlineKeyboardButton(f"2⃣ {str(b['model'])[:22]}", callback_data=f"m:{b['id']}"),
        ],
        [
            InlineKeyboardButton(
                "Открыть сравнение на портале",
                url=f"{PORTAL_URL.rstrip('/')}/#compare={a['id']},{b['id']}",
            )
        ],
    ])
    await update.message.reply_text(text, parse_mode="Markdown", reply_markup=kb)


async def cmd_alert(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    args = context.args or []
    if len(args) < 2 or not re.fullmatch(r"\d{4,6}", args[-1]):
        await update.message.reply_text("Формат: `/alert <модель> <целевая_цена_₽>`, например: `/alert TCL 27R83U 45000`", parse_mode="Markdown")
        return
    target = int(args[-1])
    model_q = " ".join(args[:-1]).strip()
    if not is_pro_user(update.effective_chat.id):
        cur_alerts = list_alerts(update.effective_chat.id)
        lim = get_free_alerts_limit()
        if len(cur_alerts) >= lim:
            await update.message.reply_text(
                f"В базовом тарифе доступно до *{lim}* активных подписок (у вас уже {len(cur_alerts)}).\n"
                "Удалите старую через `/delalert <id>` или откройте безлимит в `/pro`.",
                parse_mode="Markdown",
            )
            return
    aid = add_alert(update.effective_chat.id, model_q, target)
    await update.message.reply_text(
        f"Подписка `#{aid}` создана: уведомлю, когда *{model_q}* станет дешевле *{fmt_rub(target)} ₽*.",
        parse_mode="Markdown",
    )


async def cmd_myalerts(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    rows = list_alerts(update.effective_chat.id)
    if not rows:
        await update.message.reply_text("Активных подписок на цены нет. Добавить: `/alert <модель> <цена>`", parse_mode="Markdown")
        return
    lines = ["*Ваши подписки на снижение цены:*"]
    for aid, mq, tgt, trig in rows:
        st = "сработала" if trig else "отслеживается"
        lines.append(f"• `#{aid}` — *{mq}* ≤ *{fmt_rub(tgt)} ₽* ({st})")
    lines.append("\nУдалить подписку: `/delalert <id>`")
    await update.message.reply_text("\n".join(lines), parse_mode="Markdown")


async def cmd_delalert(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    args = context.args or []
    if not args or not args[0].isdigit():
        await update.message.reply_text("Укажите ID подписки, например: `/delalert 1`", parse_mode="Markdown")
        return
    ok = delete_alert(update.effective_chat.id, int(args[0]))
    await update.message.reply_text("Подписка удалена." if ok else "Подписка с таким ID не найдена.")


PVZ_TEXT = (
    "*Чек-лист приёмки монитора в ПВЗ за 3 минуты:*\n"
    "1. Заливки R/G/B/Белый/Чёрный — проверка битых и горящих субпикселей.\n"
    "2. Тёмно-серый 5% Grey — проверка засветов (Backlight Bleed) и полосатости OLED.\n"
    "3. Однородный белый — проверка цветового тинта по краям и грязных пятен DSE.\n"
    "4. В параметрах дисплея Windows выставить максимальные Гц и проверить комплект кабелей.\n\n"
    "Полноэкранный тест-мастер ПВЗ доступен офлайн прямо на веб-портале (Вкладка 11)."
)


async def cmd_pvz(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    pvz_kb = InlineKeyboardMarkup([
        [
            InlineKeyboardButton("Открыть Режим ПВЗ", url=f"{PORTAL_URL.rstrip('/')}/#tab=tests"),
            InlineKeyboardButton("14-шаговый тест", url=f"{PORTAL_URL.rstrip('/')}/#test=guided"),
        ],
        [InlineKeyboardButton("Новый подбор", callback_data="menu:pick")],
    ])
    brand_q = " ".join(context.args or []).strip()
    if brand_q:
        ql = brand_q.lower()
        hits = [s for s in SERVICE_MENUS if ql in str(s.get("brand", "")).lower()]
        if hits:
            s = hits[0]
            msg = (
                f"*Сервисное меню — {s.get('brand')}*\n\n"
                f"{s.get('howto', 'Нет данных')}\n\n"
                f"_Не меняйте регистры Gain/Offset и не включайте Burn-In/Aging Mode._"
            )
            await update.message.reply_text(msg, parse_mode="Markdown", reply_markup=pvz_kb)
            return
        await update.message.reply_text(
            f"Бренд `{brand_q}` не найден в справочнике сервисных меню ({len(SERVICE_MENUS)} брендов). "
            f"Попробуйте, например: `/pvz ASUS`, `/pvz LG`, `/pvz TCL`, `/pvz MSI`, `/pvz Xiaomi`.",
            parse_mode="Markdown",
            reply_markup=pvz_kb,
        )
        return
    await update.message.reply_text(
        PVZ_TEXT + "\n\n_Вход в сервисное меню по бренду:_ `/pvz ASUS` (или LG, MSI, TCL, Xiaomi, Samsung...)",
        parse_mode="Markdown",
        reply_markup=pvz_kb,
    )


async def on_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    q = update.callback_query
    await q.answer()
    data = q.data or ""

    if data == "menu:pick":
        kb = InlineKeyboardMarkup([
            [InlineKeyboardButton("До 20 000 ₽", callback_data="pb:20000"), InlineKeyboardButton("До 35 000 ₽", callback_data="pb:35000")],
            [InlineKeyboardButton("До 60 000 ₽", callback_data="pb:60000"), InlineKeyboardButton("До 100 000 ₽", callback_data="pb:100000")],
            [InlineKeyboardButton("Любой бюджет", callback_data="pb:999999")],
        ])
        await q.edit_message_text("*Шаг 1 / 3:* Выберите бюджет «на руки» (₽):", parse_mode="Markdown", reply_markup=kb)

    elif data.startswith("pb:"):
        b = data.split(":")[1]
        kb = InlineKeyboardMarkup([
            [InlineKeyboardButton("24″", callback_data=f"pd:{b}:24.5"), InlineKeyboardButton("27″", callback_data=f"pd:{b}:27")],
            [InlineKeyboardButton("32″", callback_data=f"pd:{b}:32"), InlineKeyboardButton("34″+", callback_data=f"pd:{b}:34")],
            [InlineKeyboardButton("Любая диагональ", callback_data=f"pd:{b}:all")],
        ])
        await q.edit_message_text("*Шаг 2 / 3:* Выберите диагональ экрана:", parse_mode="Markdown", reply_markup=kb)

    elif data.startswith("pd:"):
        _, b, d = data.split(":")
        kb = InlineKeyboardMarkup([
            [InlineKeyboardButton("OLED", callback_data=f"quick:{b}:{d}:oled"), InlineKeyboardButton("Mini-LED", callback_data=f"quick:{b}:{d}:mini-led")],
            [InlineKeyboardButton("Fast IPS", callback_data=f"quick:{b}:{d}:ips"), InlineKeyboardButton("VA / HVA", callback_data=f"quick:{b}:{d}:va")],
            [InlineKeyboardButton("Любая матрица", callback_data=f"quick:{b}:{d}:all")],
        ])
        await q.edit_message_text("*Шаг 3 / 3:* Выберите тип матрицы:", parse_mode="Markdown", reply_markup=kb)

    elif data.startswith("quick:"):
        _, b, d, mat = data.split(":")
        tokens = [b]
        if d != "all":
            tokens.append(d)
        if mat != "all":
            tokens.append(mat)
        results = search_models(tokens, limit=5)
        if not results:
            await q.edit_message_text("По выбранным параметрам моделей не нашлось. Попробуйте увеличить бюджет.", reply_markup=main_menu_keyboard())
            return
        await send_search_results(q.edit_message_text, results, "*Топ-5 мониторов по вашим параметрам:*")

    elif data.startswith("card:") or data.startswith("m:"):
        mid = int(data.split(":")[1])
        m = BY_ID.get(mid)
        if not m:
            await q.edit_message_text("Модель не найдена.", reply_markup=main_menu_keyboard())
            return
        await q.edit_message_text(format_model_card(m), parse_mode="Markdown", reply_markup=model_card_keyboard(m))

    elif data.startswith("al:"):
        _, mid_s, tgt_s = data.split(":")
        m = BY_ID.get(int(mid_s))
        if m:
            aid = add_alert(q.message.chat_id, m["model"], int(tgt_s))
            await q.message.reply_text(
                f"Подписка `#{aid}` оформлена: напишу, когда *{m['model']}* станет дешевле *{fmt_rub(int(tgt_s))} ₽*.",
                parse_mode="Markdown",
            )

    elif data == "menu:drops":
        drops = load_price_drops(limit=7)
        text, kb = format_drops_message(drops)
        await q.edit_message_text(text, parse_mode="Markdown", reply_markup=kb)

    elif data == "menu:pvz":
        await q.edit_message_text(PVZ_TEXT, parse_mode="Markdown", reply_markup=main_menu_keyboard())

    elif data == "menu:alerts":
        rows = list_alerts(q.message.chat_id)
        if not rows:
            await q.edit_message_text("Активных подписок пока нет. Откройте любую модель и нажмите «Алерт».", reply_markup=main_menu_keyboard())
        else:
            lines = ["*Ваши подписки:*"] + [
                f"• `#{aid}` — *{mq}* ≤ *{fmt_rub(tgt)} ₽* ({'' if trig else ''})"
                for aid, mq, tgt, trig in rows
            ]
            await q.edit_message_text("\n".join(lines), parse_mode="Markdown", reply_markup=main_menu_keyboard())


async def inline_query(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = (update.inline_query.query or "").strip()
    tokens = query.split() if query else ["OLED"]
    matches = search_models(tokens, limit=10)
    results = []
    for m in matches:
        mp = fmt_rub(m.get("price_mp_rf") or m.get("hand"))
        rid = hashlib.md5(f"{m['id']}:{m['model']}".encode("utf-8")).hexdigest()[:16]
        deep_url = f"{PORTAL_URL.rstrip('/')}/#model={m['id']}"
        inline_kb_rows = [[
            InlineKeyboardButton("Открыть на портале", url=deep_url),
            InlineKeyboardButton("Тест ПВЗ", url=f"{PORTAL_URL.rstrip('/')}/#test=guided"),
        ]]
        store_btns = []
        for st in (m.get("stores") or [])[:2]:
            if isinstance(st, dict) and st.get("url"):
                store_btns.append(InlineKeyboardButton(str(st.get("name", "Магазин"))[:18], url=wrap_affiliate_url(st["url"])))
        if store_btns:
            inline_kb_rows.append(store_btns)
        results.append(
            InlineQueryResultArticle(
                id=rid,
                title=f"{m['model']} — {mp} ₽",
                description=f"{m.get('diag')}″ {m.get('res')} • {m.get('max_hz')} Гц • Тир {str(m.get('tier',''))[:1]} • {str(m.get('ptype',''))[:40]}",
                input_message_content=InputTextMessageContent(format_model_card(m), parse_mode="Markdown"),
                reply_markup=InlineKeyboardMarkup(inline_kb_rows),
            )
        )
    await update.inline_query.answer(results, cache_time=60)


async def alert_loop(app: Application) -> None:
    while True:
        try:
            for msg in find_triggered_alerts():
                await app.bot.send_message(
                    chat_id=msg["chat_id"],
                    text=(
                        f"*Цена снизилась!* {msg['model']}\n"
                        f"Текущая цена: *{fmt_rub(msg['price'])} ₽* (ваш порог: {fmt_rub(msg['target'])} ₽)\n"
                        f"Площадка: {msg['store']}\n{msg['url']}"
                    ),
                    parse_mode="Markdown",
                )
        except Exception:
            pass
        await asyncio.sleep(ALERT_CHECK_INTERVAL_SEC)


async def post_init(app: Application) -> None:
    try:
        await app.bot.set_my_commands([
            BotCommand("start", "Главное меню и подбор по шагам"),
            BotCommand("find", "Поиск: /find 50000 27 OLED"),
            BotCommand("oled", "Топ OLED-мониторов (можно указать бюджет)"),
            BotCommand("miniled", "Топ Mini-LED мониторов (можно указать бюджет)"),
            BotCommand("drops", "Скидки и выгодные цены в РФ"),
            BotCommand("digest", "Еженедельный дайджест новинок и скидок"),
            BotCommand("pro", "Pro-подписка (безлимит алертов) и подбор"),
            BotCommand("model", "Полная карточка модели"),
            BotCommand("compare", "Сравнение: /compare A vs B"),
            BotCommand("pvz", "Чек-лист ПВЗ и сервисные меню (/pvz ASUS)"),
            BotCommand("alert", "Подписка на цену: /alert модель цена"),
            BotCommand("myalerts", "Мои активные подписки"),
        ])
    except Exception:
        pass
    asyncio.create_task(alert_loop(app))
    asyncio.create_task(weekly_digest_loop(app))


def load_local_env() -> None:
    """Auto-load TELEGRAM_BOT_TOKEN from bot/.env, bot/.env.txt, or .env so startup never depends on .bat quoting."""
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    candidates = [
        os.path.join(base_dir, "bot", ".env"),
        os.path.join(base_dir, "bot", ".env.txt"),
        os.path.join(base_dir, ".env"),
    ]
    for p in candidates:
        if not os.path.exists(p):
            continue
        try:
            with open(p, "r", encoding="utf-8-sig") as fh:
                for raw_ln in fh:
                    ln = raw_ln.strip()
                    if not ln or ln.startswith("#") or "=" not in ln:
                        continue
                    k, v = ln.split("=", 1)
                    k, v = k.strip(), v.strip().strip('"').strip("'")
                    if k and v and k not in os.environ:
                        os.environ[k] = v
        except Exception:
            pass
    if not os.environ.get("TELEGRAM_BOT_TOKEN") and os.environ.get("BOT_TOKEN"):
        os.environ["TELEGRAM_BOT_TOKEN"] = os.environ["BOT_TOKEN"]




async def cmd_new2026(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show top verified 2026 monitor releases with direct store cards."""
    pool = [
        r for r in CATALOG
        if int(r.get("year") or 0) >= 2026
        and any(isinstance(s, dict) and "/product/" in str(s.get("url", "")) for s in (r.get("stores") or []))
    ]
    if not pool:
        pool = [r for r in CATALOG if int(r.get("year") or 0) >= 2026]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("max_hz") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("Новинки 2026 года пока не найдены.")
        return
    lines = ["Топ новинок мониторов 2026 года (с прямыми карточками):"]
    for i, m in enumerate(top, 1):
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}, {m.get('ptype')}, Тир {m.get('tier')})")
    await update.message.reply_text("\n".join(lines))




async def cmd_dp21(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show top monitors with DisplayPort 2.1 (UHBR)."""
    pool = [r for r in CATALOG if re.search(r"(dp\s*2\.1|displayport\s*2\.1|uhbr)", str(r.get("ports") or ""), re.I)]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("Мониторы с DisplayPort 2.1 не найдены.")
        return
    lines = ["Топ мониторов с DisplayPort 2.1 (UHBR):"]
    for i, m in enumerate(top, 1):
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}, {m.get('ptype')}, Тир {m.get('tier')})")
    await update.message.reply_text("\n".join(lines))


async def cmd_usbc(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show top monitors with USB-C Power Delivery 90W+ / Thunderbolt."""
    pool = [r for r in CATALOG if re.search(r"(90\s*w|96\s*w|98\s*w|100\s*w|140\s*w|thunderbolt\s*4|pd\s*9|pd\s*100)", str(r.get("ports") or ""), re.I)]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("Мониторы с USB-C PD 90W+ не найдены.")
        return
    lines = ["Топ мониторов с USB-C Power Delivery 90–100W+:"]
    for i, m in enumerate(top, 1):
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}, {m.get('ptype')}, Тир {m.get('tier')})")
    await update.message.reply_text("\n".join(lines))




async def cmd_tandem(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show top 4th-Gen Tandem WOLED / Penta Tandem OLED monitors."""
    pool = [r for r in CATALOG if "tandem" in (str(r.get("ptype") or "") + " " + str(r.get("panel_gen") or "") + " " + str(r.get("pmodel") or "")).lower()]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("Мониторы Tandem OLED пока не найдены.")
        return
    lines = ["Топ мониторов Tandem OLED 2025–2026:"]
    for i, m in enumerate(top, 1):
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}, Тир {m.get('tier')})")
    await update.message.reply_text("\n".join(lines))


async def cmd_mac(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show top 4K/5K/6K HiDPI monitors with USB-C Power Delivery for MacBook."""
    pool = [
        r for r in CATALOG
        if any(k in str(r.get("res") or "") for k in ("3840", "5120", "6016"))
        and re.search(r"(90\s*w|96\s*w|98\s*w|100\s*w|140\s*w|thunderbolt\s*4|pd\s*9|pd\s*100)", str(r.get("ports") or ""), re.I)
    ]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("HiDPI-мониторы для MacBook не найдены.")
        return
    lines = ["Топ 4K/5K/6K мониторов для MacBook (USB-C PD 90W+ / Thunderbolt):"]
    for i, m in enumerate(top, 1):
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}, {m.get('ptype')}, Тир {m.get('tier')})")
    await update.message.reply_text("\n".join(lines))




async def cmd_glossy(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show top glossy / semi-glossy OLED monitors."""
    pool = [
        r for r in CATALOG
        if "oled" in str(r.get("ptype") or "").lower()
        and re.search(r"(gloss|глян|semi-gloss|trueblack|blackshield)", str(r.get("coat") or ""), re.I)
    ]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("Глянцевые OLED-мониторы не найдены.")
        return
    lines = ["Топ глянцевых / полуглянцевых OLED-мониторов:"]
    for i, m in enumerate(top, 1):
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}, Тир {m.get('tier')})")
    await update.message.reply_text("\n".join(lines))


async def cmd_white(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show top white/silver monitors 2024-2026."""
    pool = [
        r for r in CATALOG
        if int(r.get("year") or 0) >= 2024
        and re.search(r"(white|ice|белы|серебр|-w\b|qrfw|urxw|sa-w|wp-w|s2725qc)", (str(r.get("model") or "") + " " + str(r.get("comm") or "")), re.I)
    ]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("Белые мониторы 2024–2026 не найдены.")
        return
    lines = ["Топ белых / серебристых мониторов 2024–2026:"]
    for i, m in enumerate(top, 1):
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}, {m.get('ptype')}, Тир {m.get('tier')})")
    await update.message.reply_text("\n".join(lines))




async def cmd_ultrawide_oled(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show top 34-49 inch Ultrawide OLED monitors."""
    pool = [r for r in CATALOG if "oled" in str(r.get("ptype") or "").lower() and float(r.get("diag") or 0) >= 34]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("Ультраширокие OLED-мониторы не найдены.")
        return
    lines = ["Топ ультрашироких OLED-мониторов 34″–49″:"]
    for i, m in enumerate(top, 1):
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}, Тир {m.get('tier')})")
    await update.message.reply_text("\n".join(lines))


async def cmd_miniled_4k(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show top 4K Mini-LED monitors."""
    pool = [
        r for r in CATALOG
        if "3840" in str(r.get("res") or "")
        and "oled" not in str(r.get("ptype") or "").lower()
        and ("mini-led" in str(r.get("ptype") or "").lower() or (isinstance(r.get("zones"), (int, float)) and r["zones"] >= 300))
    ]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("4K Mini-LED мониторы не найдены.")
        return
    lines = ["Топ 4K Mini-LED мониторов с FALD:"]
    for i, m in enumerate(top, 1):
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}, {m.get('ptype')}, Тир {m.get('tier')})")
    await update.message.reply_text("\n".join(lines))




async def cmd_ps5(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show top 4K 120Hz+ HDMI 2.1 VRR monitors for PS5 Pro / Xbox Series X."""
    pool = [
        r for r in CATALOG
        if "3840" in str(r.get("res") or "")
        and "hdmi 2.1" in str(r.get("ports") or "").lower()
        and int(r.get("max_hz") or 0) >= 120
    ]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("Мониторы для PS5 Pro не найдены.")
        return
    lines = ["Топ 4K HDMI 2.1 мониторов для PS5 Pro / Xbox Series X:"]
    for i, m in enumerate(top, 1):
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″, {m.get('hz')}, {m.get('ptype')}, Тир {m.get('tier')})")
    await update.message.reply_text("\n".join(lines))


async def cmd_similar(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Find similar 2025-2026 monitors by model name query."""
    q = " ".join(context.args).strip().lower() if getattr(context, "args", None) else ""
    if not q:
        await update.message.reply_text("Использование: /similar <название модели>, например: /similar PG32UCDM")
        return
    base = next((r for r in CATALOG if q in str(r.get("model") or "").lower()), None)
    if not base:
        await update.message.reply_text(f"Модель по запросу '{q}' не найдена.")
        return
    b_diag = float(base.get("diag") or 27)
    b_oled = "oled" in str(base.get("ptype") or "").lower()
    pool = [
        r for r in CATALOG
        if r.get("id") != base.get("id")
        and int(r.get("year") or 0) >= 2025
        and abs(float(r.get("diag") or 0) - b_diag) <= 1.5
        and (("oled" in str(r.get("ptype") or "").lower()) == b_oled)
    ]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:6]
    if not top:
        await update.message.reply_text(f"Похожие модели 2025–2026 для {base.get('model')} не найдены.")
        return
    lines = [f"Похожие модели 2025–2026 для {base.get('model')}:"]
    for i, m in enumerate(top, 1):
        lines.append(f"{i}. {m.get('model')} ({m.get('year')}, {m.get('diag')}″ {m.get('res')}, {m.get('hz')}, {m.get('ptype')})")
    await update.message.reply_text("\n".join(lines))




async def cmd_portable(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show top portable 13-18 inch OLED/IPS monitors."""
    pool = [r for r in CATALOG if 10.0 <= float(r.get("diag") or 0) <= 18.5]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("Портативные мониторы не найдены.")
        return
    lines = ["Топ портативных мониторов 13″–18″ (USB-C):"]
    for i, m in enumerate(top, 1):
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}, {m.get('ptype')}, Тир {m.get('tier')})")
    await update.message.reply_text("\n".join(lines))


async def cmd_oled27_4k(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show top 27-inch 4K OLED (166 PPI) monitors."""
    pool = [
        r for r in CATALOG
        if "oled" in str(r.get("ptype") or "").lower()
        and 26.0 <= float(r.get("diag") or 0) <= 27.5
        and "3840" in str(r.get("res") or "")
    ]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("27″ 4K OLED мониторы не найдены.")
        return
    lines = ["Топ 27″ 4K OLED мониторов (166 PPI):"]
    for i, m in enumerate(top, 1):
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″, {m.get('hz')}, {m.get('ptype')}, Тир {m.get('tier')})")
    await update.message.reply_text("\n".join(lines))




async def cmd_oled32_4k(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show top 32-inch 4K OLED monitors."""
    pool = [
        r for r in CATALOG
        if "oled" in str(r.get("ptype") or "").lower()
        and 31.0 <= float(r.get("diag") or 0) <= 32.5
        and "3840" in str(r.get("res") or "")
    ]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("32″ 4K OLED мониторы не найдены.")
        return
    lines = ["Топ 32″ 4K OLED мониторов (QD-OLED и Tandem WOLED):"]
    for i, m in enumerate(top, 1):
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″, {m.get('hz')}, {m.get('ptype')}, Тир {m.get('tier')})")
    await update.message.reply_text("\n".join(lines))


async def cmd_qhd_oled(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show top 27-inch QHD OLED monitors."""
    pool = [
        r for r in CATALOG
        if "oled" in str(r.get("ptype") or "").lower()
        and 26.0 <= float(r.get("diag") or 0) <= 27.5
        and "2560" in str(r.get("res") or "")
    ]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("27″ QHD OLED мониторы не найдены.")
        return
    lines = ["Топ 27″ QHD OLED мониторов (240–540 Гц):"]
    for i, m in enumerate(top, 1):
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″, {m.get('hz')}, {m.get('ptype')}, Тир {m.get('tier')})")
    await update.message.reply_text("\n".join(lines))




async def cmd_ips_black(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show top IPS Black 2000:1-3000:1 monitors."""
    pool = [
        r for r in CATALOG
        if "ips" in str(r.get("ptype") or "").lower()
        and (
            "ips black" in (str(r.get("ptype") or "") + " " + str(r.get("pmodel") or "") + " " + str(r.get("panel_gen") or "")).lower()
            or (isinstance(r.get("cr"), (int, float)) and r["cr"] >= 2000)
            or "2000:1" in str(r.get("cr") or "")
            or "3000:1" in str(r.get("cr") or "")
        )
    ]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("Мониторы IPS Black не найдены.")
        return
    lines = ["Топ мониторов IPS Black (контраст 2000:1–3000:1):"]
    for i, m in enumerate(top, 1):
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}, Тир {m.get('tier')})")
    await update.message.reply_text("\n".join(lines))


async def cmd_pivot(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show top 2024-2026 monitors with Pivot 90° vertical rotation."""
    pool = [
        r for r in CATALOG
        if int(r.get("year") or 0) >= 2024
        and re.search(r"(pivot|портрет|поворот на 90|90°)", str(r.get("ergo") or ""), re.I)
    ]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("Мониторы с Pivot 90° не найдены.")
        return
    lines = ["Топ мониторов 2024–2026 с портретным режимом Pivot 90°:"]
    for i, m in enumerate(top, 1):
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}, {m.get('ptype')}, Тир {m.get('tier')})")
    await update.message.reply_text("\n".join(lines))




async def cmd_reviewed(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show top monitors with direct RTINGS / TFTCentral instrumental reviews."""
    pool = [
        r for r in CATALOG
        if str(r.get("rev_url") or "").strip().startswith("http")
    ]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("Мониторы с прямыми инструментальными обзорами не найдены.")
        return
    lines = ["Топ мониторов с прямыми инструментальными обзорами (RTINGS / TFTCentral):"]
    for i, m in enumerate(top, 1):
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}, {m.get('rev_auth') or 'Обзор'}) — {m.get('rev_url')}")
    await update.message.reply_text("\n".join(lines))


async def cmd_daisy(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show top 2024-2026 monitors with USB-C 90W+ / Thunderbolt / Daisy Chain."""
    pool = [
        r for r in CATALOG
        if int(r.get("year") or 0) >= 2024
        and re.search(r"(daisy|mst|dp out|thunderbolt|usb-c.*(90|96|100|140)\s*w)", str(r.get("ports") or "") + " " + str(r.get("comm") or ""), re.I)
    ]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("Мониторы с USB-C 90W+ / Daisy Chain не найдены.")
        return
    lines = ["Топ мониторов 2024–2026 с USB-C 90W+ / Thunderbolt и Daisy Chain:"]
    for i, m in enumerate(top, 1):
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}, Тир {m.get('tier')})")
    await update.message.reply_text("\n".join(lines))




async def cmd_hdr1000(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show top 2024-2026 monitors with HDR >= 1000 nits peak brightness."""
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
    await update.message.reply_text("\n".join(lines))




async def cmd_matte_oled(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show top OLED monitors with matte / Glare Free anti-reflection coating."""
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
    await update.message.reply_text("\n".join(lines))


async def cmd_speakers(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show top 2024-2026 monitors with built-in speakers."""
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
    await update.message.reply_text("\n".join(lines))




async def cmd_color_pro(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show top 2024-2026 color-accurate monitors for photo/video grading."""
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
    await update.message.reply_text("\n".join(lines))


async def cmd_esports24(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show top 24-25 inch 240-540Hz esports monitors."""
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
    await update.message.reply_text("\n".join(lines))




async def cmd_rf_oled(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show top OLED monitors with verified direct RF store links."""
    pool = [
        r for r in CATALOG
        if "oled" in str(r.get("ptype") or "").lower()
        and isinstance(r.get("stores"), list)
        and len(r.get("stores")) > 0
    ]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("OLED-мониторы с прямыми ссылками РФ не найдены.")
        return
    lines = ["Топ OLED-мониторов с прямыми карточками РФ:"]
    for i, m in enumerate(top, 1):
        st = m["stores"][0]
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}) — {st.get('name')}: {st.get('url')}")
    await update.message.reply_text("\n".join(lines))


async def cmd_rf_miniled(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show top Mini-LED monitors with verified direct RF store links."""
    pool = [
        r for r in CATALOG
        if "mini-led" in str(r.get("ptype") or "").lower()
        and isinstance(r.get("stores"), list)
        and len(r.get("stores")) > 0
    ]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("Mini-LED мониторы с прямыми ссылками РФ не найдены.")
        return
    lines = ["Топ Mini-LED мониторов с прямыми карточками РФ:"]
    for i, m in enumerate(top, 1):
        st = m["stores"][0]
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}) — {st.get('name')}: {st.get('url')}")
    await update.message.reply_text("\n".join(lines))




async def cmd_rf_4k(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show top 4K monitors with verified direct RF store links."""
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
    await update.message.reply_text("\n".join(lines))


async def cmd_rf_qhd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show top QHD 2560x1440 monitors with verified direct RF store links."""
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
    await update.message.reply_text("\n".join(lines))




async def cmd_rf_usbc(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show top USB-C / Thunderbolt monitors with verified direct RF store links."""
    pool = [
        r for r in CATALOG
        if int(r.get("year") or 0) >= 2024
        and re.search(r"(usb-c|type-c|thunderbolt)", str(r.get("ports") or ""), re.I)
        and isinstance(r.get("stores"), list)
        and len(r.get("stores")) > 0
    ]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("USB-C мониторы с прямыми ссылками РФ не найдены.")
        return
    lines = ["Топ мониторов с USB-C / Thunderbolt и прямыми карточками РФ:"]
    for i, m in enumerate(top, 1):
        st = m["stores"][0]
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}) — {st.get('name')}: {st.get('url')}")
    await update.message.reply_text("\n".join(lines))


async def cmd_rf_ultrawide(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show top Ultrawide (21:9 / 32:9) monitors with verified direct RF store links."""
    pool = [
        r for r in CATALOG
        if ("3440" in str(r.get("res") or "") or "5120" in str(r.get("res") or ""))
        and isinstance(r.get("stores"), list)
        and len(r.get("stores")) > 0
    ]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("Ultrawide-мониторы с прямыми ссылками РФ не найдены.")
        return
    lines = ["Топ Ultrawide-мониторов с прямыми карточками РФ:"]
    for i, m in enumerate(top, 1):
        st = m["stores"][0]
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}) — {st.get('name')}: {st.get('url')}")
    await update.message.reply_text("\n".join(lines))




async def cmd_rf_kvm(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show top KVM monitors with verified direct RF store links."""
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
    await update.message.reply_text("\n".join(lines))


async def cmd_rf_240hz(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show top 240Hz+ monitors with verified direct RF store links."""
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
    await update.message.reply_text("\n".join(lines))




async def cmd_rf_hdr1000(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show top HDR1000+ monitors with verified direct RF store links."""
    def _hdr_val(r):
        m_h = re.search(r"\d+", str(r.get("hdr") or ""))
        return int(m_h.group(0)) if m_h else 0
    pool = [
        r for r in CATALOG
        if _hdr_val(r) >= 1000
        and isinstance(r.get("stores"), list)
        and len(r.get("stores")) > 0
    ]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -_hdr_val(x)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("Мониторы HDR1000+ с прямыми ссылками РФ не найдены.")
        return
    lines = ["Топ мониторов HDR1000+ (1000+ нит) с прямыми карточками РФ:"]
    for i, m in enumerate(top, 1):
        st = m["stores"][0]
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, HDR {m.get('hdr')}) — {st.get('name')}: {st.get('url')}")
    await update.message.reply_text("\n".join(lines))


async def cmd_rf_34uw(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show top 34-inch Ultrawide monitors with verified direct RF store links."""
    pool = [
        r for r in CATALOG
        if 33.5 <= float(r.get("diag") or 0) <= 35.0
        and ("3440" in str(r.get("res") or "") or "21:9" in str(r.get("aspect") or ""))
        and isinstance(r.get("stores"), list)
        and len(r.get("stores")) > 0
    ]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("34″ Ultrawide мониторы с прямыми ссылками РФ не найдены.")
        return
    lines = ["Топ 34″ Ultrawide (3440×1440) мониторов с прямыми карточками РФ:"]
    for i, m in enumerate(top, 1):
        st = m["stores"][0]
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}) — {st.get('name')}: {st.get('url')}")
    await update.message.reply_text("\n".join(lines))




async def cmd_rf_white(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show top white monitors with verified direct RF store links."""
    pool = [
        r for r in CATALOG
        if any(w in (str(r.get("model") or "") + " " + str(r.get("comm") or "")).lower() for w in ("white", "бел", "-w", "ice", "snow"))
        and isinstance(r.get("stores"), list)
        and len(r.get("stores")) > 0
    ]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("Белые мониторы с прямыми ссылками РФ не найдены.")
        return
    lines = ["Топ белых мониторов с прямыми карточками РФ:"]
    for i, m in enumerate(top, 1):
        st = m["stores"][0]
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}) — {st.get('name')}: {st.get('url')}")
    await update.message.reply_text("\n".join(lines))


async def cmd_rf_glossy(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show top glossy OLED monitors with verified direct RF store links."""
    pool = [
        r for r in CATALOG
        if "oled" in str(r.get("ptype") or "").lower()
        and any(g in str(r.get("coat") or "").lower() for g in ("глянц", "glossy", "semi-gloss"))
        and isinstance(r.get("stores"), list)
        and len(r.get("stores")) > 0
    ]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("Глянцевые OLED-мониторы с прямыми ссылками РФ не найдены.")
        return
    lines = ["Топ глянцевых OLED-мониторов с прямыми карточками РФ:"]
    for i, m in enumerate(top, 1):
        st = m["stores"][0]
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}) — {st.get('name')}: {st.get('url')}")
    await update.message.reply_text("\n".join(lines))




async def cmd_rf_dp21(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show top DisplayPort 2.1 monitors with verified direct RF store links."""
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
    await update.message.reply_text("\n".join(lines))


async def cmd_rf_tandem(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show top Tandem OLED monitors with verified direct RF store links."""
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
    await update.message.reply_text("\n".join(lines))




async def cmd_rf_ps5(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show top PS5 Pro / HDMI 2.1 monitors with verified direct RF store links."""
    pool = [
        r for r in CATALOG
        if "hdmi 2.1" in str(r.get("ports") or "").lower()
        and int(r.get("max_hz") or 0) >= 120
        and isinstance(r.get("stores"), list)
        and len(r.get("stores")) > 0
    ]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("Мониторы с HDMI 2.1 для PS5 Pro и прямыми ссылками РФ не найдены.")
        return
    lines = ["Топ мониторов для PS5 Pro (HDMI 2.1, 120+ Гц) с прямыми карточками РФ:"]
    for i, m in enumerate(top, 1):
        st = m["stores"][0]
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}) — {st.get('name')}: {st.get('url')}")
    await update.message.reply_text("\n".join(lines))


async def cmd_rf_curved(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show top curved monitors with verified direct RF store links."""
    pool = [
        r for r in CATALOG
        if any(k in (str(r.get("ptype") or "") + " " + str(r.get("comm") or "") + " " + str(r.get("model") or "")).lower() for k in ("curved", "изогнут", "1000r", "1500r", "1800r", "800r"))
        and isinstance(r.get("stores"), list)
        and len(r.get("stores")) > 0
    ]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("Изогнутые мониторы с прямыми ссылками РФ не найдены.")
        return
    lines = ["Топ изогнутых мониторов (Curved) с прямыми карточками РФ:"]
    for i, m in enumerate(top, 1):
        st = m["stores"][0]
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}) — {st.get('name')}: {st.get('url')}")
    await update.message.reply_text("\n".join(lines))




async def cmd_rf_portable(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show top portable monitors with verified direct RF store links."""
    pool = [
        r for r in CATALOG
        if (float(r.get("diag") or 99) <= 18.5 or "портатив" in str(r.get("use") or "").lower() or "portable" in str(r.get("model") or "").lower())
        and isinstance(r.get("stores"), list)
        and len(r.get("stores")) > 0
    ]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("Портативные мониторы с прямыми ссылками РФ не найдены.")
        return
    lines = ["Топ портативных мониторов с прямыми карточками РФ:"]
    for i, m in enumerate(top, 1):
        st = m["stores"][0]
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}) — {st.get('name')}: {st.get('url')}")
    await update.message.reply_text("\n".join(lines))


async def cmd_rf_color(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show top color-accurate creator monitors with verified direct RF store links."""
    pool = [
        r for r in CATALOG
        if any(k in (str(r.get("use") or "") + " " + str(r.get("model") or "") + " " + str(r.get("comm") or "")).lower() for k in ("proart", "ultrasharp", "color", "цветокор", "дизайн", "фото", "pd27", "pd32", "sw27"))
        and isinstance(r.get("stores"), list)
        and len(r.get("stores")) > 0
    ]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("Профессиональные мониторы для цвета с прямыми ссылками РФ не найдены.")
        return
    lines = ["Топ мониторов для цветокоррекции и дизайна с прямыми карточками РФ:"]
    for i, m in enumerate(top, 1):
        st = m["stores"][0]
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}) — {st.get('name')}: {st.get('url')}")
    await update.message.reply_text("\n".join(lines))




async def cmd_rf_24fhd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show top 24-inch Full HD monitors with verified direct RF store links."""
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
    await update.message.reply_text("\n".join(lines))


async def cmd_rf_reviewed(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show top RTINGS/TFTCentral reviewed monitors with verified direct RF store links."""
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
    await update.message.reply_text("\n".join(lines))




async def cmd_rf_new2026(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show top 2025-2026 monitor releases with verified direct RF store links."""
    pool = [
        r for r in CATALOG
        if int(r.get("year") or 0) >= 2025
        and isinstance(r.get("stores"), list)
        and len(r.get("stores")) > 0
    ]
    pool.sort(key=lambda x: (-int(x.get("year") or 0), TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("max_hz") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("Новинки 2025–2026 с прямыми ссылками РФ не найдены.")
        return
    lines = ["Топ новинок 2025–2026 с прямыми карточками РФ:"]
    for i, m in enumerate(top, 1):
        st = m["stores"][0]
        lines.append(f"{i}. {m.get('model')} ({m.get('year')}, {m.get('diag')}″ {m.get('res')}, {m.get('hz')}) — {st.get('name')}: {st.get('url')}")
    await update.message.reply_text("\n".join(lines))


async def cmd_rf_speakers(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show top monitors with built-in speakers and verified direct RF store links."""
    pool = [
        r for r in CATALOG
        if bool(r.get("has_spk"))
        and isinstance(r.get("stores"), list)
        and len(r.get("stores")) > 0
    ]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("Мониторы со встроенными динамиками и прямыми ссылками РФ не найдены.")
        return
    lines = ["Топ мониторов со встроенными динамиками и прямыми карточками РФ:"]
    for i, m in enumerate(top, 1):
        st = m["stores"][0]
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}) — {st.get('name')}: {st.get('url')}")
    await update.message.reply_text("\n".join(lines))




async def cmd_rf_180qhd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show top 180Hz+ QHD monitors with verified direct RF store links."""
    pool = [
        r for r in CATALOG
        if "2560" in str(r.get("res") or "")
        and int(r.get("max_hz") or 0) >= 180
        and isinstance(r.get("stores"), list)
        and len(r.get("stores")) > 0
    ]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("max_hz") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("Игровые QHD 180+ Гц мониторы с прямыми ссылками РФ не найдены.")
        return
    lines = ["Топ QHD 180+ Гц мониторов с прямыми карточками РФ:"]
    for i, m in enumerate(top, 1):
        st = m["stores"][0]
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}) — {st.get('name')}: {st.get('url')}")
    await update.message.reply_text("\n".join(lines))


async def cmd_rf_usbc90(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show top monitors with USB-C PD 90W+ and verified direct RF store links."""
    pool = [
        r for r in CATALOG
        if re.search(r'(?:90|95|96|98|100|120|140)\s*w', str(r.get("ports") or ""), re.I)
        and re.search(r'usb-c|type-c|thunderbolt', str(r.get("ports") or ""), re.I)
        and isinstance(r.get("stores"), list)
        and len(r.get("stores")) > 0
    ]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("Мониторы с USB-C PD 90+ Вт и прямыми ссылками РФ не найдены.")
        return
    lines = ["Топ мониторов с USB-C PD 90+ Вт и прямыми карточками РФ:"]
    for i, m in enumerate(top, 1):
        st = m["stores"][0]
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}) — {st.get('name')}: {st.get('url')}")
    await update.message.reply_text("\n".join(lines))




async def cmd_rf_pivot(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show top Pivot/ergonomic monitors with verified direct RF store links."""
    pool = [
        r for r in CATALOG
        if re.search(r"pivot|портрет|поворот\s*на\s*90", str(r.get("ergo") or ""), re.I)
        and isinstance(r.get("stores"), list)
        and len(r.get("stores")) > 0
    ]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("Мониторы с Pivot и прямыми ссылками РФ не найдены.")
        return
    lines = ["Топ эргономичных мониторов с Pivot и прямыми карточками РФ:"]
    for i, m in enumerate(top, 1):
        st = m["stores"][0]
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}) — {st.get('name')}: {st.get('url')}")
    await update.message.reply_text("\n".join(lines))


async def cmd_rf_360hz(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show top 360Hz+ esports monitors with verified direct RF store links."""
    pool = [
        r for r in CATALOG
        if int(r.get("max_hz") or 0) >= 360
        and isinstance(r.get("stores"), list)
        and len(r.get("stores")) > 0
    ]
    pool.sort(key=lambda x: (-int(x.get("max_hz") or 0), TIER_RANK.get(str(x.get("tier") or "").split()[0], 9)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("Киберспортивные 360+ Гц мониторы с прямыми ссылками РФ не найдены.")
        return
    lines = ["Топ киберспортивных 360–610 Гц мониторов с прямыми карточками РФ:"]
    for i, m in enumerate(top, 1):
        st = m["stores"][0]
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}) — {st.get('name')}: {st.get('url')}")
    await update.message.reply_text("\n".join(lines))




async def cmd_rf_macbook(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show top 4K/5K USB-C HiDPI monitors for MacBook with verified direct RF links."""
    pool = [
        r for r in CATALOG
        if ("3840" in str(r.get("res") or "") or "5120" in str(r.get("res") or ""))
        and re.search(r"usb-c|type-c|thunderbolt", str(r.get("ports") or ""), re.I)
        and isinstance(r.get("stores"), list)
        and len(r.get("stores")) > 0
    ]
    pool.sort(key=lambda x: (TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("year") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("Мониторы для MacBook (4K/5K + USB-C) с прямыми ссылками РФ не найдены.")
        return
    lines = ["Топ HiDPI 4K/5K мониторов с USB-C для MacBook (прямые карточки РФ):"]
    for i, m in enumerate(top, 1):
        st = m["stores"][0]
        vp = int(m.get("price_verified_rub") or 0)
        pstr = f" • {vp:,} ₽ (пров. {m.get('price_checked_at')})".replace(",", " ") if vp > 0 else ""
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}{pstr}) — {st.get('name')}: {st.get('url')}")
    await update.message.reply_text("\n".join(lines))


async def cmd_rf_budget(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show top 100-200Hz Full HD monitors with verified direct RF links."""
    pool = [
        r for r in CATALOG
        if "1920" in str(r.get("res") or "")
        and 100 <= int(r.get("max_hz") or 0) <= 200
        and isinstance(r.get("stores"), list)
        and len(r.get("stores")) > 0
    ]
    pool.sort(key=lambda x: (-int(x.get("year") or 0), TIER_RANK.get(str(x.get("tier") or "").split()[0], 9), -int(x.get("max_hz") or 0)))
    top = pool[:8]
    if not top:
        await update.message.reply_text("Доступные Full HD 100–200 Гц мониторы с прямыми ссылками РФ не найдены.")
        return
    lines = ["Топ доступных Full HD 100–200 Гц мониторов с прямыми карточками РФ:"]
    for i, m in enumerate(top, 1):
        st = m["stores"][0]
        vp = int(m.get("price_verified_rub") or 0)
        pstr = f" • {vp:,} ₽ (пров. {m.get('price_checked_at')})".replace(",", " ") if vp > 0 else ""
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}{pstr}) — {st.get('name')}: {st.get('url')}")
    await update.message.reply_text("\n".join(lines))




async def cmd_rf_price(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show last verified RF RUB price, check date, delta, and direct RF links for a model."""
    q = " ".join(context.args).strip().lower() if context.args else ""
    if not q:
        priced = [m for m in CATALOG if int(m.get("price_verified_rub") or 0) > 0 and isinstance(m.get("stores"), list) and len(m.get("stores")) > 0]
        priced.sort(key=lambda x: int(x.get("price_verified_rub") or 0))
        if not priced:
            await update.message.reply_text("Укажите модель: /rf_price <модель> (например, /rf_price AOC Q27G41XMN).")
            return
        lines = [f"Зафиксированные цены РФ ({len(priced)} мод., используйте /rf_price <модель> для поиска):"]
        for i, m in enumerate(priced[:10], 1):
            pr = int(m.get("price_verified_rub") or 0)
            prev = int(m.get("price_prev_rub") or 0)
            delta = " ↓" if (prev > 0 and pr < prev) else (" ↑" if (prev > 0 and pr > prev) else "")
            dt = str(m.get("price_checked_at") or "")
            st_name = str(m.get("price_store") or m["stores"][0].get("name") or "РФ")
            st_url = m["stores"][0].get("url") or ""
            lines.append(f"{i}. {m.get('model')} — {pr:,} ₽{delta} ({st_name}, пров. {dt}) | {st_url}")
        await update.message.reply_text("\n".join(lines))
        return

    matches = [m for m in CATALOG if q in (str(m.get("brand") or "") + " " + str(m.get("model") or "")).lower()]
    if not matches:
        await update.message.reply_text(f"Модель по запросу «{q}» не найдена в базе.")
        return
    lines = [f"Цены и прямые ссылки РФ по запросу «{q}»:"]
    for i, m in enumerate(matches[:6], 1):
        stores = [s for s in (m.get("stores") or []) if isinstance(s, dict) and s.get("url")]
        pr = int(m.get("price_verified_rub") or 0)
        prev = int(m.get("price_prev_rub") or 0)
        dt = str(m.get("price_checked_at") or "")
        st_name = str(m.get("price_store") or (stores[0].get("name") if stores else "РФ"))
        if pr > 0 and stores:
            delta = f" ↓ (было {prev:,} ₽)" if (prev > 0 and pr < prev) else (f" ↑ (было {prev:,} ₽)" if (prev > 0 and pr > prev) else "")
            price_line = f"{pr:,} ₽{delta} ({st_name}, пров. {dt})"
        elif stores:
            price_line = "Цена в магазине по ссылке"
        else:
            price_line = "Нет прямой ссылки РФ"
        links = " | ".join(f"{s.get('name')}: {s.get('url')}" for s in stores[:3])
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}) — {price_line}" + (f"\n   {links}" if links else ""))
    await update.message.reply_text("\n".join(lines))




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
        await update.message.reply_text("\n".join(lines))
        return
    priced = [m for m in CATALOG if int(m.get("price_verified_rub") or 0) > 0 and isinstance(m.get("stores"), list) and len(m.get("stores")) > 0]
    priced.sort(key=lambda x: str(x.get("price_checked_at") or ""), reverse=True)
    lines = ["Снижений относительно предыдущего замера пока нет. Последние зафиксированные цены РФ:"]
    for i, m in enumerate(priced[:8], 1):
        pr = int(m.get("price_verified_rub") or 0)
        dt = str(m.get("price_checked_at") or "")
        st = m["stores"][0]
        lines.append(f"{i}. {m.get('model')} — {pr:,} ₽ ({st.get('name')}, пров. {dt}) | {st.get('url')}")
    await update.message.reply_text("\n".join(lines))




async def cmd_rf_price_top(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """List verified RF RUB prices sorted from lowest to highest with check dates & direct store links."""
    priced = [
        m for m in CATALOG
        if int(m.get("price_verified_rub") or 0) > 0
        and isinstance(m.get("stores"), list)
        and len(m.get("stores")) > 0
    ]
    priced.sort(key=lambda x: int(x.get("price_verified_rub") or 0))
    if not priced:
        await update.message.reply_text("Зафиксированных цен РФ пока нет.")
        return
    lines = [f"Топ моделей с зафиксированной ценой РФ ({len(priced)} шт.):"]
    for i, m in enumerate(priced[:15], 1):
        pr = int(m.get("price_verified_rub") or 0)
        pv = int(m.get("price_prev_rub") or 0)
        delta = " ↓" if (pv > 0 and pr < pv) else (" ↑" if (pv > 0 and pr > pv) else "")
        dt = str(m.get("price_checked_at") or "")
        st = m["stores"][0]
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('hz')}) — {pr:,} ₽{delta} ({st.get('name')}, {dt}) | {st.get('url')}")
    await update.message.reply_text("\n".join(lines))




async def cmd_rf_fresh(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show the latest verified RF price check date and 10 freshest price snapshots."""
    priced = [
        m for m in CATALOG
        if int(m.get("price_verified_rub") or 0) > 0
        and isinstance(m.get("stores"), list)
        and len(m.get("stores")) > 0
    ]
    priced.sort(key=lambda x: (str(x.get("price_checked_at") or ""), -int(x.get("price_verified_rub") or 0)), reverse=True)
    if not priced:
        await update.message.reply_text("Зафиксированных цен РФ пока нет.")
        return
    latest = str(priced[0].get("price_checked_at") or "—")
    lines = [f"Свежие замеры цен РФ (всего {len(priced)} мод., последний замер: {latest}):"]
    for i, m in enumerate(priced[:10], 1):
        pr = int(m.get("price_verified_rub") or 0)
        dt = str(m.get("price_checked_at") or "")
        st = m["stores"][0]
        lines.append(f"{i}. {m.get('model')} — {pr:,} ₽ ({st.get('name')}, {dt}) | {st.get('url')}")
    await update.message.reply_text("\n".join(lines))




async def cmd_rf_store(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """List top monitors with direct verified links from a specific RF store (e.g. /rf_store ситилинк)."""
    q = " ".join(context.args).strip().lower() if context.args else ""
    if not q:
        await update.message.reply_text("Укажите магазин: /rf_store ситилинк | /rf_store dns | /rf_store регард")
        return
    matches = []
    for m in CATALOG:
        for st in (m.get("stores") or []):
            if isinstance(st, dict) and st.get("url"):
                nm = str(st.get("name") or "").lower()
                ur = str(st.get("url") or "").lower()
                if q in nm or q in ur:
                    matches.append((m, st))
                    break
    matches.sort(key=lambda pair: (-int(pair[0].get("price_verified_rub") or 0 > 0), -int(pair[0].get("year") or 0), TIER_RANK.get(str(pair[0].get("tier") or "").split()[0], 9)))
    if not matches:
        await update.message.reply_text(f"Модели с прямыми ссылками для магазина «{q}» не найдены.")
        return
    lines = [f"Прямые карточки магазина «{q}» ({len(matches)} мод., показано до 10):"]
    for i, (m, st) in enumerate(matches[:10], 1):
        pr = int(m.get("price_verified_rub") or 0)
        pstr = f" — {pr:,} ₽" if pr > 0 else ""
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}){pstr} | {st.get('url')}")
    await update.message.reply_text("\n".join(lines))




async def cmd_rf_multi(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """List top monitors with direct verified links in 2+ RF stores."""
    matches = []
    for m in CATALOG:
        stores = [st for st in (m.get("stores") or []) if isinstance(st, dict) and st.get("url")]
        if len(stores) >= 2:
            matches.append((m, stores))
    matches.sort(key=lambda pair: (
        -int(int(pair[0].get("price_verified_rub") or 0) > 0),
        -len(pair[1]),
        -int(pair[0].get("year") or 0),
        TIER_RANK.get(str(pair[0].get("tier") or "").split()[0], 9),
    ))
    if not matches:
        await update.message.reply_text("Модели с 2+ проверенными магазинами РФ не найдены.")
        return
    lines = [f"Модели с 2+ проверенными магазинами РФ ({len(matches)} мод., показано до 10):"]
    for i, (m, stores) in enumerate(matches[:10], 1):
        pr = int(m.get("price_verified_rub") or 0)
        pstr = f" — {pr:,} ₽" if pr > 0 else ""
        snames = ", ".join(str(s.get("name") or "Магазин") for s in stores[:3])
        lines.append(f"{i}. {m.get('model')} ({m.get('diag')}″ {m.get('res')}, {m.get('hz')}){pstr} [{len(stores)} маг.: {snames}]")
    await update.message.reply_text("\n".join(lines))


def main() -> None:
    load_local_env()
    token = os.environ.get("TELEGRAM_BOT_TOKEN")
    if not token:
        raise RuntimeError("Set TELEGRAM_BOT_TOKEN environment variable first.")
    init_alerts_db()
    app = Application.builder().token(token).post_init(post_init).build()
    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("find", cmd_find))
    app.add_handler(CommandHandler("oled", cmd_oled))
    app.add_handler(CommandHandler("budget", cmd_budget))
    app.add_handler(CommandHandler("size", cmd_size))
    app.add_handler(CommandHandler("brand", cmd_brand))
    app.add_handler(CommandHandler("4k", cmd_4k))
    app.add_handler(CommandHandler("ultrawide", cmd_ultrawide))
    app.add_handler(CommandHandler("kvm", cmd_kvm))
    app.add_handler(CommandHandler("hz", cmd_hz))
    app.add_handler(CommandHandler("stats", cmd_stats))
    app.add_handler(CommandHandler("help", cmd_help))
    app.add_handler(CommandHandler("review", cmd_review))
    app.add_handler(CommandHandler("priced", cmd_priced))
    app.add_handler(CommandHandler("dualmode", cmd_dualmode))
    app.add_handler(CommandHandler("truehdr", cmd_truehdr))
    app.add_handler(CommandHandler("pick", cmd_pick))
    app.add_handler(CommandHandler("post", cmd_post))
    app.add_handler(CommandHandler("miniled", cmd_miniled))
    app.add_handler(CommandHandler("drops", cmd_drops))
    app.add_handler(CommandHandler("digest", cmd_digest))
    app.add_handler(CommandHandler("pro", cmd_pro))
    app.add_handler(CommandHandler("model", cmd_model))
    app.add_handler(CommandHandler("compare", cmd_compare))
    app.add_handler(CommandHandler("alert", cmd_alert))
    app.add_handler(CommandHandler("myalerts", cmd_myalerts))
    app.add_handler(CommandHandler("delalert", cmd_delalert))
    app.add_handler(CommandHandler("pvz", cmd_pvz))
    app.add_handler(CommandHandler("new2026", cmd_new2026))
    app.add_handler(CommandHandler("dp21", cmd_dp21))
    app.add_handler(CommandHandler("usbc", cmd_usbc))
    app.add_handler(CommandHandler("tandem", cmd_tandem))
    app.add_handler(CommandHandler("mac", cmd_mac))
    app.add_handler(CommandHandler("glossy", cmd_glossy))
    app.add_handler(CommandHandler("white", cmd_white))
    app.add_handler(CommandHandler("ultrawide_oled", cmd_ultrawide_oled))
    app.add_handler(CommandHandler("miniled_4k", cmd_miniled_4k))
    app.add_handler(CommandHandler("ps5", cmd_ps5))
    app.add_handler(CommandHandler("similar", cmd_similar))
    app.add_handler(CommandHandler("portable", cmd_portable))
    app.add_handler(CommandHandler("oled27_4k", cmd_oled27_4k))
    app.add_handler(CommandHandler("oled32_4k", cmd_oled32_4k))
    app.add_handler(CommandHandler("qhd_oled", cmd_qhd_oled))
    app.add_handler(CommandHandler("ips_black", cmd_ips_black))
    app.add_handler(CommandHandler("pivot", cmd_pivot))
    app.add_handler(CommandHandler("reviewed", cmd_reviewed))
    app.add_handler(CommandHandler("daisy", cmd_daisy))
    app.add_handler(CommandHandler("hdr1000", cmd_hdr1000))
    app.add_handler(CommandHandler("matte_oled", cmd_matte_oled))
    app.add_handler(CommandHandler("speakers", cmd_speakers))
    app.add_handler(CommandHandler("color_pro", cmd_color_pro))
    app.add_handler(CommandHandler("esports24", cmd_esports24))
    app.add_handler(CommandHandler("rf_oled", cmd_rf_oled))
    app.add_handler(CommandHandler("rf_miniled", cmd_rf_miniled))
    app.add_handler(CommandHandler("rf_4k", cmd_rf_4k))
    app.add_handler(CommandHandler("rf_qhd", cmd_rf_qhd))
    app.add_handler(CommandHandler("rf_usbc", cmd_rf_usbc))
    app.add_handler(CommandHandler("rf_ultrawide", cmd_rf_ultrawide))
    app.add_handler(CommandHandler("rf_kvm", cmd_rf_kvm))
    app.add_handler(CommandHandler("rf_240hz", cmd_rf_240hz))
    app.add_handler(CommandHandler("rf_hdr1000", cmd_rf_hdr1000))
    app.add_handler(CommandHandler("rf_34uw", cmd_rf_34uw))
    app.add_handler(CommandHandler("rf_white", cmd_rf_white))
    app.add_handler(CommandHandler("rf_glossy", cmd_rf_glossy))
    app.add_handler(CommandHandler("rf_dp21", cmd_rf_dp21))
    app.add_handler(CommandHandler("rf_tandem", cmd_rf_tandem))
    app.add_handler(CommandHandler("rf_ps5", cmd_rf_ps5))
    app.add_handler(CommandHandler("rf_curved", cmd_rf_curved))
    app.add_handler(CommandHandler("rf_portable", cmd_rf_portable))
    app.add_handler(CommandHandler("rf_color", cmd_rf_color))
    app.add_handler(CommandHandler("rf_24fhd", cmd_rf_24fhd))
    app.add_handler(CommandHandler("rf_reviewed", cmd_rf_reviewed))
    app.add_handler(CommandHandler("rf_new2026", cmd_rf_new2026))
    app.add_handler(CommandHandler("rf_speakers", cmd_rf_speakers))
    app.add_handler(CommandHandler("rf_180qhd", cmd_rf_180qhd))
    app.add_handler(CommandHandler("rf_usbc90", cmd_rf_usbc90))
    app.add_handler(CommandHandler("rf_pivot", cmd_rf_pivot))
    app.add_handler(CommandHandler("rf_360hz", cmd_rf_360hz))
    app.add_handler(CommandHandler("rf_macbook", cmd_rf_macbook))
    app.add_handler(CommandHandler("rf_budget", cmd_rf_budget))
    app.add_handler(CommandHandler("rf_price", cmd_rf_price))
    app.add_handler(CommandHandler("rf_drops", cmd_rf_drops))
    app.add_handler(CommandHandler("rf_price_top", cmd_rf_price_top))
    app.add_handler(CommandHandler("rf_fresh", cmd_rf_fresh))
    app.add_handler(CommandHandler("rf_store", cmd_rf_store))
    app.add_handler(CommandHandler("rf_multi", cmd_rf_multi))
    app.add_handler(CallbackQueryHandler(on_callback))
    app.add_handler(InlineQueryHandler(inline_query))
    print(f"Telegram bot (menu + compare + inline + alerts) started ({len(CATALOG)} models)...")
    app.run_polling()


if __name__ == "__main__":
    main()
