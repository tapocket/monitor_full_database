const DB = (() => {
const _P = window.__DB_PAYLOAD;
if (!_P || !_P.k) { var _tbErr = document.getElementById("tblCatalogBody"); if (_tbErr) _tbErr.innerHTML = '<tr><td colspan="9" class="p-6 text-center text-sm"><div class="font-semibold mb-2">Не удалось загрузить базу мониторов (устаревший кэш браузера или неполная загрузка data/db_payload.js).</div><button type="button" onclick="location.reload(true)" class="winui-store-btn px-4 py-2 rounded-lg font-semibold">Перезагрузить страницу</button></td></tr>'; return; };
const _K = _P.k, _DF = _P.df, _F = _P.f || [], _UP = _P.up, _SC = _P.sc, _kl = _K.length;
const _unf = s => (typeof s === 'string' && s.indexOf('\x02') !== -1) ? s.replace(/\x02(\d+)\x03/g, (_, i) => _F[+i]) : s;
const _D = _P.d.map(_unf);
const _dec = v => {
if (typeof v === 'string') return _unf(v);
if (Array.isArray(v)) {
if (v.length === 1 && typeof v[0] === 'number') return _D[v[0]];
return v.map(_dec);
}
if (v && typeof v === 'object') {
const o = {}; for (const kk in v) o[kk] = _dec(v[kk]); return o;
}
return v;
};
const _decSt = arr => arr.map(s => Array.isArray(s) ? { name: typeof s[0] === 'number' ? _D[s[0]] : s[0], url: (s[1] >= 0 ? _UP[s[1]] : '') + s[2] } : s);
const _cat = _P.r.map(sr => {
const obj = {};
for (let i = 0; i < _kl; i++) {
const dv = _DF[i];
if (dv === '__U__') continue;
obj[_K[i]] = Array.isArray(dv) ? dv.slice() : (dv && typeof dv === 'object' ? Object.assign({}, dv) : dv);
}
for (let j = 0; j < sr.length; j += 2) {
const ci = sr[j], v = sr[j + 1];
if (v === '__U__') { delete obj[_K[ci]]; continue; }
obj[_K[ci]] = (ci === _SC && Array.isArray(v)) ? _decSt(v) : _dec(v);
}
return obj;
});
return Object.assign({ catalog: _cat }, _P.o);
})();
let currentTab = "catalog";
const compareIds = new Set();
const favoriteIds = new Set((() => {
try { return JSON.parse(localStorage.getItem("monitor_db_favs") || "[]"); } catch(e) { return []; }
})());
function saveFavorites() {
try { localStorage.setItem("monitor_db_favs", JSON.stringify(Array.from(favoriteIds))); } catch(e) {}
const el = document.getElementById("lblFavCount");
if (el) el.textContent = String(favoriteIds.size);
}
function applyTheme(isDark) {
document.documentElement.classList.toggle("dark", isDark);
document.body.classList.toggle("dark", isDark);
document.body.classList.toggle("dark-mode", isDark);
document.getElementById("lblThemeIcon").innerHTML = isDark ? '<svg class="winui-mini-ico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="5"/><line x1="12" y1="1" x2="12" y2="3"/><line x1="12" y1="21" x2="12" y2="23"/><line x1="4.22" y1="4.22" x2="5.64" y2="5.64"/><line x1="18.36" y1="18.36" x2="19.78" y2="19.78"/><line x1="1" y1="12" x2="3" y2="12"/><line x1="21" y1="12" x2="23" y2="12"/><line x1="4.22" y1="19.78" x2="5.64" y2="18.36"/><line x1="18.36" y1="5.64" x2="19.78" y2="4.22"/></svg>' : '<svg class="winui-mini-ico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/></svg>';
document.getElementById("lblThemeText").textContent = isDark ? "Светлая тема" : "Тёмная тема";
try { localStorage.setItem("monitor_db_theme", isDark ? "dark" : "light"); } catch(e) {}
}
const savedTheme = (() => { try { return localStorage.getItem("monitor_db_theme"); } catch(e) { return null; } })();
applyTheme(savedTheme === "dark");
document.getElementById("btnToggleTheme").addEventListener("click", () => {
applyTheme(!document.body.classList.contains("dark"));
});
function matchResOption(r, opt) {
if (opt === "FHD") return r.cat === "FHD";
if (opt === "2K") return r.cat === "2K";
if (opt === "UW") return r.cat === "UW";
if (opt === "4K") return r.cat === "4K";
if (opt === "DUAL") return r.res.includes("Dual-Mode") || String(r.hz).includes("Dual-Mode");
if (opt === "5K8K") return r.cat === "5K8K";
return false;
}
function matchPanelGenFilter(r, genVal) {
if (!genVal || genVal === "all") return true;
const g = r.panel_gen || "";
if (genVal === "oled_all") return g.includes("oled");
if (genVal === "miniled_all") return g.startsWith("miniled_");
if (genVal === "qd_oled_gen12") return g === "qd_oled_gen1" || g === "qd_oled_gen2";
return g === genVal;
}
function matchDeskDepthFilter(r, depthVal) {
if (!depthVal || depthVal === "all") return true;
const dk = computeDeskDepthAndMousepadClearance(r);
const d = Number(r.diag) || 27;
if (depthVal === "narrow_55") return (dk.standDepthMm <= 195 || isFlatCompactBase(r)) && d <= 27.6;
if (depthVal === "std_65") return dk.standDepthMm <= 235 && d <= 32.5;
if (depthVal === "deep_75") return d >= 26.5;
return true;
}
function matchPanelOption(r, opt) {
const pt = r.ptype.toUpperCase();
const g = r.panel_gen || "";
if (opt === "IPS") return pt.startsWith("IPS") && !pt.includes("MINI-LED");
if (opt === "IPS_BLACK") return g === "ips_black";
if (opt === "VA") return (pt.startsWith("VA") || (pt.includes("HVA") && !pt.includes("AHVA"))) && !pt.includes("MINI-LED");
if (opt === "MINIIPS") return pt.includes("MINI-LED") && pt.includes("IPS");
if (opt === "MINIVA") return pt.includes("MINI-LED") && !pt.includes("IPS") && !pt.includes("AHVA") && (pt.includes("VA") || pt.includes("HVA"));
if (opt === "MINI_GEN4") return g === "miniled_gen4";
if (opt === "MINI_GEN3") return g === "miniled_gen3";
if (opt === "MINI_GEN2") return g === "miniled_gen2";
if (opt === "MINI_GEN1") return g === "miniled_gen1";
if (opt === "QDOLED") return pt.includes("QD-OLED") || g.startsWith("qd_oled_");
if (opt === "QDOLED_GEN5") return g === "qd_oled_gen5";
if (opt === "QDOLED_GEN4") return g === "qd_oled_gen4";
if (opt === "QDOLED_GEN3") return g === "qd_oled_gen3";
if (opt === "QDOLED_GEN12") return g === "qd_oled_gen1" || g === "qd_oled_gen2";
if (opt === "WOLED") return pt.includes("WOLED") || pt.includes("IJP") || g.startsWith("woled_") || g === "ijp_oled";
if (opt === "WOLED_GEN4") return g === "woled_gen4";
if (opt === "WOLED_GEN3") return g === "woled_gen3";
if (opt === "WOLED_GEN12") return g === "woled_gen12";
if (opt === "IJP_OLED") return g === "ijp_oled";
if (opt === "TN") return pt.startsWith("TN");
return false;
}
function matchDiagOption(r, opt) {
const d = r.diag;
if (opt === "D24") return d <= 24.2;
if (opt === "D25") return d >= 24.3 && d <= 25.5;
if (opt === "D27") return d >= 26.0 && d <= 27.6;
if (opt === "D32") return d >= 27.7 && d <= 32.5;
if (opt === "D34") return d >= 33.5 && d <= 35.5;
if (opt === "D40") return d >= 37.0;
return false;
}
function matchHzOption(r, opt) {
const h = r.max_hz;
if (opt === "HZ120") return h <= 120;
if (opt === "HZ165") return h >= 138 && h <= 175;
if (opt === "HZ200") return h >= 180 && h <= 220;
if (opt === "HZ240") return h >= 240 && h <= 280;
if (opt === "HZ360") return h >= 300 && h <= 390;
if (opt === "HZ400") return h >= 400;
if (opt === "HZDUAL") return r.res.includes("Dual-Mode") || String(r.hz).includes("Dual-Mode");
return false;
}
function hasDirectStoreCard(r) {
return r.stores && r.stores.some(s => !String(s.name || "").includes("(Поиск)") && !String(s.name || "").startsWith("Поиск по модели"));
}
function matchTierOption(r, opt) {
if (opt === "STORES") return hasDirectStoreCard(r);
return r.tier.startsWith(opt);
}
const FACTORY_CATALOG_JSON = JSON.stringify(DB.catalog);
DB.catalog.forEach(r => {
r._base_rub = r.rub;
r._base_usd = r.usd;
r._base_cny = r.cny;
});
DB.market_rf.forEach(m => {
m._base_rub = m.rub;
});
function showToast(msg) {
const t = document.getElementById("divToast");
if (!t) return;
t.textContent = msg;
t.classList.remove("hidden");
clearTimeout(t._timer);
t._timer = setTimeout(() => t.classList.add("hidden"), 2800);
}
const SUBBRAND_RULES = [
["SUB:AGON", "AGON", "AOC", r => r.model.toLowerCase().includes("agon")],
["SUB:MOBIUZ", "MOBIUZ", "BenQ", r => r.model.toLowerCase().includes("mobiuz") || r.model.toLowerCase().includes("ex2")],
["SUB:ZOWIE", "ZOWIE", "BenQ", r => r.model.toLowerCase().includes("zowie") || r.model.toLowerCase().includes("xl2")],
["SUB:Alienware", "Alienware", "Dell (Alienware)", r => r.model.toLowerCase().includes("alienware")],
["SUB:Aceline", "Aceline (СТМ DNS)", "DEXP / Aceline", r => r.model.toLowerCase().startsWith("aceline")],
["SUB:DEXP", "DEXP (СТМ DNS)", "DEXP / Aceline", r => r.model.toLowerCase().startsWith("dexp")],
["SUB:KEYRON", "KEYRON", "DEXP / Aceline", r => r.model.toLowerCase().startsWith("keyron")],
["SUB:Digma", "Digma", "Digma Pro / GMNG", r => r.model.toLowerCase().startsWith("digma ") && !r.model.toLowerCase().startsWith("digma pro")],
["SUB:DigmaPro", "Digma Pro", "Digma Pro / GMNG", r => r.model.toLowerCase().startsWith("digma pro")],
["SUB:GMNG", "GMNG", "Digma Pro / GMNG", r => r.model.toLowerCase().startsWith("gmng")],
["SUB:AORUS", "AORUS", "GIGABYTE", r => r.model.toLowerCase().includes("aorus")],
["SUB:Koorui", "KOORUI", "HKC", r => r.model.toLowerCase().includes("koorui")],
["SUB:AntGamer", "AntGamer", "HKC", r => r.model.toLowerCase().includes("antgamer") || r.model.toLowerCase().includes("ant2")],
["SUB:ADX", "ADX", "IC / HIsPIDA / Tiansu", r => r.model.toLowerCase().startsWith("adx ")],
["SUB:AK", "AK", "IC / HIsPIDA / Tiansu", r => r.model.toLowerCase().startsWith("ak ")],
["SUB:AMZFAST", "AMZFAST", "IC / HIsPIDA / Tiansu", r => r.model.toLowerCase().startsWith("amzfast")],
["SUB:Baer", "Baer", "IC / HIsPIDA / Tiansu", r => r.model.toLowerCase().startsWith("baer")],
["SUB:Chonsun", "Chonsun", "IC / HIsPIDA / Tiansu", r => r.model.toLowerCase().startsWith("chonsun")],
["SUB:ETAU", "ETAU", "IC / HIsPIDA / Tiansu", r => r.model.toLowerCase().startsWith("etau")],
["SUB:Founder", "Founder", "IC / HIsPIDA / Tiansu", r => r.model.toLowerCase().startsWith("founder")],
["SUB:HISPIDA", "HIsPIDA", "IC / HIsPIDA / Tiansu", r => r.model.toLowerCase().includes("hispida")],
["SUB:HuntKey", "HuntKey", "IC / HIsPIDA / Tiansu", r => r.model.toLowerCase().startsWith("huntkey")],
["SUB:IC", "IC / 极创", "IC / HIsPIDA / Tiansu", r => r.model.toLowerCase().startsWith("ic ") || r.model.startsWith("极创")],
["SUB:Ipason", "Ipason / 攀升", "IC / HIsPIDA / Tiansu", r => r.model.toLowerCase().startsWith("ipason") || r.model.startsWith("攀升")],
["SUB:JBEE", "JBEE", "IC / HIsPIDA / Tiansu", r => r.model.toLowerCase().startsWith("jbee")],
["SUB:Konka", "Konka", "IC / HIsPIDA / Tiansu", r => r.model.toLowerCase().startsWith("konka")],
["SUB:Mucai", "Mucai", "IC / HIsPIDA / Tiansu", r => r.model.toLowerCase().startsWith("mucai")],
["SUB:Qiseguo", "Qiseguo", "IC / HIsPIDA / Tiansu", r => r.model.toLowerCase().startsWith("qiseguo")],
["SUB:Sanse", "Sanse", "IC / HIsPIDA / Tiansu", r => r.model.toLowerCase().startsWith("sanse")],
["SUB:SOYO", "SOYO", "IC / HIsPIDA / Tiansu", r => r.model.toLowerCase().startsWith("soyo")],
["SUB:TGD", "TGD", "IC / HIsPIDA / Tiansu", r => r.model.toLowerCase().startsWith("tgd ")],
["SUB:Tiansu", "Tiansu", "IC / HIsPIDA / Tiansu", r => r.model.toLowerCase().startsWith("tiansu")],
["SUB:TUOSHUO", "TUOSHUO", "IC / HIsPIDA / Tiansu", r => r.model.toLowerCase().startsWith("tuoshuo")],
["SUB:VAVG", "VAVG", "IC / HIsPIDA / Tiansu", r => r.model.toLowerCase().startsWith("vavg")],
["SUB:Lecoo", "Lecoo", "Lenovo (Legion / Lecoo)", r => r.model.toLowerCase().includes("lecoo")],
["SUB:Legion", "Legion", "Lenovo (Legion / Lecoo)", r => r.model.toLowerCase().includes("legion")],
["SUB:Arzopa", "Arzopa", "NPC / Arzopa", r => r.model.toLowerCase().startsWith("arzopa")],
["SUB:NPC", "NPC", "NPC / Arzopa", r => r.model.toLowerCase().startsWith("npc ")],
["SUB:Evnia", "Evnia", "Philips", r => r.model.toLowerCase().includes("evnia") || r.model.toLowerCase().includes("m2n")],
["SUB:Champs", "Champs", "SunWind / ExeGate / Chigo / Champs", r => r.model.toLowerCase().startsWith("champs")],
["SUB:Chigo", "Chigo Display", "SunWind / ExeGate / Chigo / Champs", r => r.model.toLowerCase().startsWith("chigo")],
["SUB:ECOVINKA", "ECOVINKA", "SunWind / ExeGate / Chigo / Champs", r => r.model.toLowerCase().startsWith("ecovinka")],
["SUB:ExeGate", "ExeGate", "SunWind / ExeGate / Chigo / Champs", r => r.model.toLowerCase().startsWith("exegate")],
["SUB:HPC", "HPC", "SunWind / ExeGate / Chigo / Champs", r => r.model.toLowerCase().startsWith("hpc ")],
["SUB:Iiyama", "Iiyama", "SunWind / ExeGate / Chigo / Champs", r => r.model.toLowerCase().startsWith("iiyama")],
["SUB:KFA2", "KFA2", "SunWind / ExeGate / Chigo / Champs", r => r.model.toLowerCase().startsWith("kfa2")],
["SUB:Lime", "Lime", "SunWind / ExeGate / Chigo / Champs", r => r.model.toLowerCase().startsWith("lime ")],
["SUB:LYAMBDA", "LYAMBDA", "SunWind / ExeGate / Chigo / Champs", r => r.model.toLowerCase().startsWith("lyambda")],
["SUB:MakGlobal", "MakGlobal", "SunWind / ExeGate / Chigo / Champs", r => r.model.toLowerCase().startsWith("makglobal")],
["SUB:NERPA", "NERPA", "SunWind / ExeGate / Chigo / Champs", r => r.model.toLowerCase().startsWith("nerpa")],
["SUB:Panda", "Panda", "SunWind / ExeGate / Chigo / Champs", r => r.model.toLowerCase().startsWith("panda ")],
["SUB:PINEBRO", "PINEBRO", "SunWind / ExeGate / Chigo / Champs", r => r.model.toLowerCase().startsWith("pinebro")],
["SUB:PrimeBox", "Prime Box", "SunWind / ExeGate / Chigo / Champs", r => r.model.toLowerCase().startsWith("prime box")],
["SUB:RainPix", "RainPix", "SunWind / ExeGate / Chigo / Champs", r => r.model.toLowerCase().startsWith("rainpix")],
["SUB:SBC", "SBC", "SunWind / ExeGate / Chigo / Champs", r => r.model.toLowerCase().startsWith("sbc ")],
["SUB:SunWind", "SunWind", "SunWind / ExeGate / Chigo / Champs", r => r.model.toLowerCase().startsWith("sunwind")],
["SUB:Valday", "Valday", "SunWind / ExeGate / Chigo / Champs", r => r.model.toLowerCase().startsWith("valday")],
["SUB:ZEON", "ЗЕОН", "SunWind / ExeGate / Chigo / Champs", r => r.model.startsWith("ЗЕОН")],
["SUB:TitanHero", "Titan Hero", "Titan Army", r => r.model.toLowerCase().startsWith("titan hero")],
["SUB:Razz", "Razz", "Tuvio / Razz", r => r.model.toLowerCase().startsWith("razz ")],
["SUB:Tuvio", "Tuvio (Яндекс)", "Tuvio / Razz", r => r.model.toLowerCase().startsWith("tuvio")],
["SUB:Redmi", "Redmi", "Xiaomi", r => r.model.toLowerCase().includes("redmi")],
];
const subBrandMap = Object.fromEntries(SUBBRAND_RULES.map(([k, lbl, parent, fn]) => [k, fn]));
function computeBrandOptions() {
const counts = {};
DB.catalog.forEach(r => { counts[r.brand] = (counts[r.brand] || 0) + 1; });
const brands = Array.from(new Set(DB.catalog.map(r => r.brand)))
.sort((a, b) => a.localeCompare(b, "ru", { sensitivity: "base" }));
const groupedOptions = [];
brands.forEach(b => {
groupedOptions.push([b, `${b} (${counts[b]})`]);
const children = SUBBRAND_RULES
.filter(([, , parent]) => parent === b)
.map(([k, lbl, , fn]) => [k, lbl, DB.catalog.filter(fn).length])
.filter(([, , cnt]) => cnt > 0)
.sort((a, b) => a[1].localeCompare(b[1], "ru", { sensitivity: "base" }));
children.forEach(([k, lbl, cnt]) => {
groupedOptions.push([k, ` ↳ ${lbl} (${cnt})`]);
});
});
return {
brands,
counts,
options: groupedOptions
};
}
const initBrandData = computeBrandOptions();
const MS_CONFIG = {
brand: {
defaultLabel: "Все бренды",
options: initBrandData.options,
matcher: (r, val) => {
if (val.startsWith("SUB:") && subBrandMap[val]) return subBrandMap[val](r);
if (val === "Titan Army" && r.model.toLowerCase().startsWith("titan hero")) return true;
return r.brand === val;
},
},
res: {
defaultLabel: "Все разрешения",
options: [
["FHD", "Full HD (1920x1080)"],
["2K", "2K QHD (2560x1440)"],
["UW", "Ultrawide (3440x1440 / 32:9)"],
["4K", "4K UHD (3840x2160)"],
["DUAL", "Dual-Mode (4K ↔ FHD)"],
["5K8K", "5K / 6K / 8K Retina"],
],
matcher: matchResOption,
},
panel: {
defaultLabel: "Все матрицы и поколения",
options: [
["IPS", "IPS (Fast IPS / IPS Black)"],
["IPS_BLACK", "↳ IPS Black 2000:1–3000:1"],
["VA", "VA (Fast HVA / VA)"],
["MINIIPS", "Mini-LED IPS (Все FALD)"],
["MINIVA", "Mini-LED HVA / VA (Все FALD)"],
["MINI_GEN4", "↳ Mini-LED Gen 4 (4000+ зон / RGB)"],
["MINI_GEN3", "↳ Mini-LED Gen 3 (2000–3840 зон)"],
["MINI_GEN2", "↳ Mini-LED Gen 2 (1152–1500 зон)"],
["MINI_GEN1", "↳ Mini-LED Gen 1 (336–576 зон)"],
["QDOLED", "QD-OLED (Все поколения Samsung)"],
["QDOLED_GEN5", "↳ QD-OLED Gen 5 (2026 RGB-Stripe / V-Stripe)"],
["QDOLED_GEN4", "↳ QD-OLED Gen 4 (5-Layer EL 3.0)"],
["QDOLED_GEN3", "↳ QD-OLED Gen 3 (4K 240Гц / QHD 240–360Гц)"],
["QDOLED_GEN12", "↳ QD-OLED Gen 1 / Gen 2 (34″ / 49″)"],
["WOLED", "WOLED / Tandem (Все поколения LG)"],
["WOLED_GEN4", "↳ WOLED Gen 4 (Primary RGB Tandem)"],
["WOLED_GEN3", "↳ WOLED Gen 3 (META 2.0 MLA+)"],
["WOLED_GEN12", "↳ WOLED Gen 1 / Gen 2 (MLA / EX)"],
["IJP_OLED", "IJP True RGB-Stripe OLED (CSOT)"],
["TN", "TN (Киберспорт)"],
],
matcher: matchPanelOption,
},
diag: {
defaultLabel: "Любая диагональ",
options: [
["D24", 'До 24.1" (23.8"–24.1")'],
["D25", '24.5"–25"'],
["D27", '26.5"–27"'],
["D32", '28"–32"'],
["D34", '34" (Ультраширик 21:9)'],
["D40", '38"–57" (Крупный формат)'],
],
matcher: matchDiagOption,
},
hz: {
defaultLabel: "Любая герцовка",
options: [
["HZ120", "60–120 Гц"],
["HZ165", "144–175 Гц"],
["HZ200", "180–220 Гц"],
["HZ240", "240–280 Гц"],
["HZ360", "300–390 Гц"],
["HZ400", "400–720+ Гц"],
["HZDUAL", "Dual-Mode (4K↔FHD)"],
],
matcher: matchHzOption,
},
tier: {
defaultLabel: "Все оценки (S–E)",
options: [
["S", "S — Аж по ляжке (Топ)"],
["A", "A — Номано (Отличный)"],
["B", "B — Почти номано (Хороший)"],
["C", "C — Сомнительно, но окей"],
["D", "D — Такое"],
["F", "F — Ахтунг (Брак)"],
["E", "E — Новинка / Паспорт"],
["STORES", "С проверенной ссылкой РФ"],
],
matcher: matchTierOption,
},
};
const catalogMultiState = {
brand: new Set(),
res: new Set(),
panel: new Set(),
diag: new Set(),
hz: new Set(),
tier: new Set(),
};
document.querySelectorAll(".ms-container").forEach(box => {
const key = box.dataset.ms;
const cfg = MS_CONFIG[key];
const btn = box.querySelector(".ms-btn");
const lbl = box.querySelector(".ms-label");
const drop = box.querySelector(".ms-dropdown");
function updateBtnLabel() {
const sel = catalogMultiState[key];
if (sel.size === 0) {
lbl.textContent = cfg.defaultLabel;
lbl.classList.remove("font-bold", "text-blue-600");
} else {
lbl.textContent = `Выбрано: ${sel.size}`;
lbl.classList.add("font-bold", "text-blue-600");
}
}
const searchBoxHtml = key === "brand"
? `<div class="mb-1.5"><input type="text" placeholder="Быстрый поиск бренда..." class="ms-brand-search w-full border border-slate-300 rounded px-2 py-1 text-[11px] focus:outline-none focus:ring-1 focus:ring-blue-500" /></div>`
: "";
drop.innerHTML = `
<div class="flex items-center justify-between border-b border-slate-200 pb-1.5 mb-1 text-[11px]">
<button type="button" class="ms-sel-all text-blue-600 hover:underline font-semibold">Выбрать все</button>
<button type="button" class="ms-clr-all text-rose-600 hover:underline font-semibold">Сбросить</button>
</div>
${searchBoxHtml}
<div class="ms-opts-list space-y-0.5">
${cfg.options.map(([val, text]) => `
<label class="ms-opt-row flex items-center gap-2 px-1.5 py-1 rounded hover:bg-slate-50 cursor-pointer" data-opt-text="${text.toLowerCase().replace(/"/g, '&quot;')}">
<input type="checkbox" value="${val}" class="ms-chk accent-blue-600 w-3.5 h-3.5" />
<span class="truncate" title="${text.replace(/"/g, '&quot;')}">${text}</span>
</label>
`).join("")}
</div>
`;
const bSearch = drop.querySelector(".ms-brand-search");
if (bSearch) {
bSearch.addEventListener("input", () => {
const sq = bSearch.value.trim().toLowerCase();
drop.querySelectorAll(".ms-opt-row").forEach(row => {
row.classList.toggle("hidden", sq !== "" && !row.dataset.optText.includes(sq));
});
});
}
btn.addEventListener("click", e => {
e.stopPropagation();
document.querySelectorAll(".ms-dropdown").forEach(d => {
if (d !== drop) d.classList.add("hidden");
});
drop.classList.toggle("hidden");
});
drop.addEventListener("click", e => e.stopPropagation());
drop.querySelectorAll(".ms-chk").forEach(chk => {
chk.addEventListener("change", () => {
if (chk.checked) catalogMultiState[key].add(chk.value);
else catalogMultiState[key].delete(chk.value);
updateBtnLabel();
renderCatalog();
});
});
drop.querySelector(".ms-sel-all").addEventListener("click", () => {
drop.querySelectorAll(".ms-chk").forEach(chk => {
chk.checked = true;
catalogMultiState[key].add(chk.value);
});
updateBtnLabel();
renderCatalog();
});
drop.querySelector(".ms-clr-all").addEventListener("click", () => {
drop.querySelectorAll(".ms-chk").forEach(chk => { chk.checked = false; });
catalogMultiState[key].clear();
updateBtnLabel();
renderCatalog();
});
});
document.addEventListener("click", () => {
document.querySelectorAll(".ms-dropdown").forEach(d => d.classList.add("hidden"));
});
const FINDER_5_BLOCKS = [
["res", "1. Разрешение", MS_CONFIG.res.options],
["panel", "2. Матрица", MS_CONFIG.panel.options],
["diag", "3. Диагональ", MS_CONFIG.diag.options],
["hz", "4. Частота", MS_CONFIG.hz.options],
["tier", "5. Оценка (Тир)", [
["S", "S (Аж по ляжке — Топ)"],
["A", "A (Номано — Отличный)"],
["B", "B (Почти номано)"],
["C", "C (Сомнительно, но окей)"],
["D", "D (Такое)"],
["F", "F (Ахтунг)"],
["E", "E (Новинка / Мало инфы)"],
]],
];
const finderState = {
res: new Set(["2K"]),
panel: new Set(),
diag: new Set(["D27"]),
hz: new Set(["HZ200", "HZ240", "HZ360"]),
tier: new Set(["S", "A"]),
};
function buildFinderCheckboxesUI() {
const box = document.getElementById("divFinderCheckboxes");
box.innerHTML = FINDER_5_BLOCKS.map(([key, title, opts]) => `
<div class="bg-slate-50 p-3 rounded-xl border border-slate-200 flex flex-col justify-between">
<div>
<div class="flex items-center justify-between border-b border-slate-200 pb-1.5 mb-2">
<span class="font-bold text-slate-900">${title}</span>
<div class="space-x-1.5 text-[11px]">
<button type="button" data-fnd-all="${key}" class="text-blue-600 hover:underline font-semibold">Все</button>
<button type="button" data-fnd-clr="${key}" class="text-rose-600 hover:underline font-semibold">Сброс</button>
</div>
</div>
<div class="space-y-1.5">
${opts.map(([val, lbl]) => `
<label class="flex items-center gap-2 cursor-pointer hover:bg-white px-1.5 py-1 rounded transition">
<input type="checkbox" data-fnd-key="${key}" value="${val}" class="fnd-chk accent-blue-600 w-3.5 h-3.5" ${finderState[key].has(val) ? "checked" : ""} />
<span>${lbl}</span>
</label>
`).join("")}
</div>
</div>
</div>
`).join("");
box.querySelectorAll(".fnd-chk").forEach(chk => {
chk.addEventListener("change", () => {
const k = chk.dataset.fndKey;
if (chk.checked) finderState[k].add(chk.value);
else finderState[k].delete(chk.value);
renderFinder();
});
});
box.querySelectorAll("[data-fnd-all]").forEach(btn => {
btn.addEventListener("click", () => {
const k = btn.dataset.fndAll;
box.querySelectorAll(`.fnd-chk[data-fnd-key="${k}"]`).forEach(c => {
c.checked = true;
finderState[k].add(c.value);
});
renderFinder();
});
});
box.querySelectorAll("[data-fnd-clr]").forEach(btn => {
btn.addEventListener("click", () => {
const k = btn.dataset.fndClr;
box.querySelectorAll(`.fnd-chk[data-fnd-key="${k}"]`).forEach(c => { c.checked = false; });
finderState[k].clear();
renderFinder();
});
});
}
function storeBadgePriority(s) {
const u = String(s.url || "").toLowerCase();
const n = String(s.name || "").toLowerCase();
if (u.includes("regard.ru") || n.includes("регард") || n.includes("regard")) return 0;
if (u.includes("dns-shop.ru") || n.includes("dns") || n.includes("днс")) return 1;
if (u.includes("citilink.ru") || n.includes("ситилинк")) return 2;
if (u.includes("onlinetrade.ru") || n.includes("онлайнтрейд") || n.includes("онлайн трейд")) return 3;
if (u.includes("ozon.ru") || n.includes("ozon") || n.includes("озон")) return 4;
if (u.includes("wildberries.ru") || n.includes("wb") || n.includes("wildberries")) return 5;
if (u.includes("market.yandex.ru") || n.includes("маркет")) return 6;
if (u.includes("aliexpress.ru") || n.includes("aliexpress")) return 7;
if (u.includes("mvideo.ru")) return 8;
return 9;
}
function formatSpkShort(spk) {
const s = String(spk || "");
return s.split(" + ")[0];
}
function formatHeightShort(h) {
const s = String(h || "");
return s.replace(/\s*\(опускается[^)]*\)/i, "").split(" (")[0];
}
function formatRegBadge(reg) {
const s = String(reg || "").trim();
if (s.includes(" — ")) {
return s.split(" — ")[0] + "]";
}
return s;
}
function normalizeStoreBadgeLabel(rawName, url) {
const n = String(rawName || "Магазин").replace(/^Прямая карточка\s*[—-]\s*/i, "").trim();
const nl = n.toLowerCase();
const ul = String(url || "").toLowerCase();
if (nl.includes("регард") || nl.includes("regard") || ul.includes("regard.ru")) return "Регард";
if (nl.includes("онлайнтрейд") || nl.includes("онлайн трейд") || nl.includes("onlinetrade") || ul.includes("onlinetrade.ru")) return "ОнлайнТрейд";
if (nl.includes("ozon") || ul.includes("ozon.ru")) return "Ozon";
if (nl.includes("dns") || nl.includes("днс") || ul.includes("dns-shop.ru")) return "DNS";
if (nl.includes("wildberries") || nl.includes("wb") || ul.includes("wildberries.ru")) return "Wildberries";
if (nl.includes("яндекс") || nl.includes("маркет") || ul.includes("market.yandex.ru")) return "Яндекс Маркет";
if (nl.includes("ситилинк") || ul.includes("citilink.ru")) return "Ситилинк";
if (nl.includes("м.видео") || ul.includes("mvideo.ru")) return "М.Видео";
if (nl.includes("aliexpress") || ul.includes("aliexpress.ru")) return "AliExpress";
return n.startsWith("") ? n : "" + n;
}
function isDirectStoreCardUrl(url) {
const u = String(url || "").trim().toLowerCase();
if (!u.startsWith("http://") && !u.startsWith("https://")) return false;
if (u.includes("/search") || u.includes("search.aspx") || u.includes("?q=") || u.includes("&q=") || u.includes("?text=") || u.includes("&text=") || u.includes("searchtext=") || u.includes("wholesale?") || u.includes("catalog/0/")) return false;
return true;
}
function doesStoreBadgeMatchFilterKey(s, filterVal) {
if (!s || !filterVal || filterVal === "all" || filterVal === "any_direct" || filterVal === "retail_4") return false;
const u = String(s.url || "").toLowerCase();
const n = String(s.name || "").toLowerCase();
if (filterVal === "dns") return u.includes("dns-shop.ru") || n.includes("dns");
if (filterVal === "regard") return u.includes("regard.ru") || n.includes("регард");
if (filterVal === "citilink") return u.includes("citilink.ru") || n.includes("ситилинк");
if (filterVal === "onlinetrade") return u.includes("onlinetrade.ru") || n.includes("онлайнтрейд");
if (filterVal === "ozon") return u.includes("ozon.ru") || n.includes("ozon");
if (filterVal === "wb") return u.includes("wildberries.ru") || n.includes("wildberries");
if (filterVal === "ym") return u.includes("market.yandex.ru") || n.includes("яндекс");
if (filterVal === "ali") return u.includes("aliexpress") || n.includes("ali");
return false;
}
function renderStoreBadges(stores, brand, model) {
const activeStoreFilter = String((document.getElementById("fltCatStorePlatform") || {}).value || "all");
const directList = (stores || [])
.filter(s => s && isDirectStoreCardUrl(s.url) && !String(s.name || "").includes("(Поиск)") && !String(s.name || "").startsWith("Поиск по модели"))
.slice()
.sort((a, b) => {
const aMatch = doesStoreBadgeMatchFilterKey(a, activeStoreFilter) ? 0 : 1;
const bMatch = doesStoreBadgeMatchFilterKey(b, activeStoreFilter) ? 0 : 1;
if (aMatch !== bMatch) return aMatch - bMatch;
return storeBadgePriority(a) - storeBadgePriority(b);
});
if (directList.length === 0) {
return "";
}
const extIco = `<svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/><polyline points="15 3 21 3 21 9"/><line x1="10" y1="14" x2="21" y2="3"/></svg>`;
return `<div class="mb-0.5 flex flex-wrap items-center">` + directList.map(s => {
const dispLbl = normalizeStoreBadgeLabel(s.name, s.url);
const isHighlighted = doesStoreBadgeMatchFilterKey(s, activeStoreFilter);
const cls = isHighlighted ? "winui-store-btn winui-store-btn-active" : "winui-store-btn";
return `<a href="${s.url}" target="_blank" rel="noopener" class="${cls}" title="${isHighlighted ? 'Выбранная в фильтре торговая площадка' : 'Открыть прямую карточку товара в магазине'}"><span>${dispLbl}</span>${extIco}</a>`;
}).join("") + `</div>`;
}
function computeDealStatusAndSparkline(r) {
return { badgeHtml: "", sparkSvg: "", minRub: 0, diffPct: 0 };
}
const GPU_PROFILES_META = {
rtx50: {
short: "RTX 5090 / 5080",
title: "NVIDIA GeForce RTX 5090 / 5080 (Blackwell)",
ports: "DP 2.1b UHBR20 (80 Гбит/с, данные 77.4 Гбит/с) + HDMI 2.1b FRL6 (48 Гбит/с)",
maxDataGbps: 77.4,
hasDsc: true,
hasDp21: true,
cableRec: "VESA DP80 (UHBR20, 80 Гбит/с) для 4K 240Гц / QHD 500Гц без DSC или Ultra High Speed HDMI 2.1",
espBase: 620, aaaNatBase: 142, aaaUpsBase: 265
},
rtx5070: {
short: "RTX 5070 Ti / 5070",
title: "NVIDIA GeForce RTX 5070 Ti / 5070 / 5060 Ti (Blackwell)",
ports: "DP 2.1b UHBR20 (80 Гбит/с, данные 77.4 Гбит/с) + HDMI 2.1b FRL6 (48 Гбит/с)",
maxDataGbps: 77.4,
hasDsc: true,
hasDp21: true,
cableRec: "VESA DP80 (UHBR20) — передаёт до 77.4 Гбит/с без сжатия DSC (мгновенный Alt+Tab 0.0 с)",
espBase: 490, aaaNatBase: 102, aaaUpsBase: 195
},
rtx4090: {
short: "RTX 4090 / 4080 Super",
title: "NVIDIA GeForce RTX 4090 / 4080 Super (Ada Lovelace)",
ports: "DP 1.4a HBR3 (32.4 Гбит/с, данные 25.92 Гбит/с) + HDMI 2.1 FRL6 (48 Гбит/с, данные 42.6 Гбит/с)",
maxDataGbps: 25.92,
hasDsc: true,
hasDp21: false,
cableRec: "Для 2K 240–360Гц и 4K 144Гц выгоднее подключать по Ultra High Speed HDMI 2.1 (48 Гбит/с шире DP 1.4a!); для >42.6 Гбит/с работает VESA DSC 1.2a",
espBase: 520, aaaNatBase: 118, aaaUpsBase: 198
},
rtx40: {
short: "RTX 4070 TiS / 4070 Super",
title: "NVIDIA GeForce RTX 4070 Ti Super / 4070 Super / 4070",
ports: "DP 1.4a HBR3 (32.4 Гбит/с, данные 25.92 Гбит/с) + HDMI 2.1 FRL6 (48 Гбит/с)",
maxDataGbps: 25.92,
hasDsc: true,
hasDp21: false,
cableRec: "Кабель HDMI 2.1 (48 Гбит/с) даёт в 1.6 раза больше чистой полосы без DSC, чем DP 1.4a (32.4 Гбит/с)",
espBase: 420, aaaNatBase: 88, aaaUpsBase: 155
},
rtx4060: {
short: "RTX 4060 Ti / 4060",
title: "NVIDIA GeForce RTX 4060 Ti / 4060 (и ноутбучные RTX 40)",
ports: "DP 1.4a HBR3 (32.4 Гбит/с) + HDMI 2.1 FRL6 (48 Гбит/с) с поддержкой DSC 1.2a",
maxDataGbps: 25.92,
hasDsc: true,
hasDp21: false,
cableRec: "Оптимален для FHD 240–360Гц и 2K QHD 180–240Гц по DP 1.4a HBR3 (без сжатия DSC до 25.92 Гбит/с)",
espBase: 320, aaaNatBase: 58, aaaUpsBase: 105
},
rtx30: {
short: "RTX 3080 / 3070 / 3060 Ti",
title: "NVIDIA GeForce RTX 3090 / 3080 / 3070 / 3060 Ti (Ampere)",
ports: "DP 1.4a HBR3 (32.4 Гбит/с, данные 25.92 Гбит/с) + HDMI 2.1 (48 Гбит/с, без генератора кадров DLSS FG)",
maxDataGbps: 25.92,
hasDsc: true,
hasDp21: false,
cableRec: "DP 1.4a HBR3 (с DSC свыше 25.92 Гбит/с) или HDMI 2.1 (48 Гбит/с). В играх используйте «Оконный без рамок» для быстрого Alt+Tab",
espBase: 310, aaaNatBase: 64, aaaUpsBase: 98
},
rx9070: {
short: "RX 9070 XT / 7900 XTX",
title: "AMD Radeon RX 9070 XT / RX 7900 XTX / 7900 XT (RDNA 3/4)",
ports: "DP 2.1 UHBR13.5 (54 Гбит/с, данные 52.2 Гбит/с) + HDMI 2.1a (48 Гбит/с)",
maxDataGbps: 52.2,
hasDsc: true,
hasDp21: true,
cableRec: "Сертифицированный кабель VESA DP54 / DP80 (54 Гбит/с UHBR13.5 — пропускает 4K 165Гц и QHD 360Гц 10-bit БЕЗ DSC!)",
espBase: 460, aaaNatBase: 98, aaaUpsBase: 172
},
rx7000: {
short: "RX 7800 XT / 7700 XT",
title: "AMD Radeon RX 7800 XT / 7700 XT / 7600 XT",
ports: "DP 2.1 UHBR10/13.5 (40–54 Гбит/с) + HDMI 2.1 (48 Гбит/с) + FreeSync Premium Pro",
maxDataGbps: 38.7,
hasDsc: true,
hasDp21: true,
cableRec: "Кабель DisplayPort 2.1 (DP54) или HDMI 2.1 (48 Гбит/с) с поддержкой AMD FreeSync Premium Pro",
espBase: 380, aaaNatBase: 76, aaaUpsBase: 132
},
rtx20_rx6000: {
short: "RTX 2060–2080Ti / RX 6700XT",
title: "NVIDIA RTX 2060–2080 Ti / AMD Radeon RX 6600–6900 XT",
ports: "DP 1.4 HBR3 (32.4 Гбит/с с DSC 1.2a) + HDMI 2.0b (18 Гбит/с на RTX 20) / HDMI 2.1 (на RX 6000)",
maxDataGbps: 25.92,
hasDsc: true,
hasDp21: false,
cableRec: "Строго подключать по DisplayPort 1.4 HBR3 (так как HDMI 2.0b на RTX 20 ограничен 14.4 Гбит/с — 1440p 144Гц / 4K 60Гц!)",
espBase: 250, aaaNatBase: 46, aaaUpsBase: 76
},
gtx16_rtx20: {
short: "GTX 1060–1080Ti / GTX 1660S (Без DSC!)",
title: "NVIDIA GTX 1060 / 1070 / 1080 Ti / GTX 1650–1660 Super / RX 580",
ports: "DP 1.4 HBR3 (25.92 Гбит/с БЕЗ аппаратного блока сжатия DSC!) + HDMI 2.0b (14.4 Гбит/с)",
maxDataGbps: 25.92,
hasDsc: false,
hasDp21: false,
cableRec: "ВНИМАНИЕ: видеокарты GTX 10 и части GTX 16 НЕ поддерживают сжатие DSC! Потолок по DP 1.4 = 25.92 Гбит/с (FHD 280Гц, QHD 200Гц 10-bit / 240Гц 8-bit, 4K 98Гц 10-bit / 120Гц 8-bit)",
espBase: 195, aaaNatBase: 34, aaaUpsBase: 52
},
mac_m: {
short: "Apple Mac M1/M2/M3/M4",
title: "Apple MacBook Air/Pro & Mac Mini/Studio (M1 / M2 / M3 / M4)",
ports: "Thunderbolt 4 / USB4 (DP 1.4 HBR3 Alt Mode + DSC до 6K 60Hz / 4K 240Hz) + HDMI 2.1 (на Pro/Max)",
maxDataGbps: 25.92,
hasDsc: true,
hasDp21: false,
cableRec: "Однокабельное подключение USB-C / Thunderbolt 4 (с зарядкой PD 65–140W) или кабель USB-C → DisplayPort 1.4. Для чёткого масштаба HiDPI на 2K используйте BetterDisplay",
espBase: 140, aaaNatBase: 55, aaaUpsBase: 85
},
console: {
short: "PS5 Pro / PS5 / Xbox Series X",
title: "Sony PlayStation 5 / PS5 Pro (40 Гбит/с FRL5) и Xbox Series X (40 Гбит/с)",
ports: "Только HDMI 2.1 FRL5 (40 Гбит/с) / HDMI 2.0 (DisplayPort на консолях отсутствует!)",
maxDataGbps: 35.6,
hasDsc: true,
hasDp21: false,
cableRec: "Комплектный кабель Ultra High Speed HDMI 2.1 (нужен порт HDMI 2.1 на мониторе для 4K 120Hz HDR + VRR; по HDMI 2.0 доступно 1080p/1440p 120Hz)",
espBase: 120, aaaNatBase: 60, aaaUpsBase: 120
}
};
function resolveCatalogModelId(rawName, fallbackId) {
if (fallbackId && DB.catalog.some(x => x.id === Number(fallbackId))) return Number(fallbackId);
const s = String(rawName || "").trim();
if (!s) return null;
const sNoBr = s.replace(/^\[[^\]]+\]\s*/, "").trim();
const sNoSq = sNoBr.replace(/\[[^\]]*\]/g, "").trim();
const cands = [s, sNoBr, sNoSq];
sNoBr.split(/↔|\//).forEach(part => {
const p = part.trim();
if (p) {
cands.push(p);
const pNoSq = p.replace(/\[[^\]]*\]/g, "").trim();
if (pNoSq) cands.push(pNoSq);
const pClean = p.replace(/\[[^\]]*\]|\([^\)]*\)/g, " ")
.replace(/\b(UltraGear|AntGamer|ANTGAMER|Creative Pro|Gaming Monitor|Monitor|Odyssey OLED|Odyssey|Smart|Display|Portal|Silver Wing)\b/gi, " ")
.replace(/\s+/g, " ").trim();
if (pClean) cands.push(pClean);
}
});
const parMatches = sNoBr.match(/\(([A-Za-z0-9\-_ +]{4,})\)/g) || [];
parMatches.forEach(m => cands.push(m.slice(1, -1).trim()));
for (const c of cands) {
const cl = c.toLowerCase();
const exact = DB.catalog.find(x => x.model.toLowerCase() === cl);
if (exact) return exact.id;
}
for (const c of cands) {
const cl = c.toLowerCase().replace(/ plus\+/g, "+").replace(/ plus/g, "+");
const sub = DB.catalog.find(x => {
const xml = x.model.toLowerCase().replace(/ plus\+/g, "+").replace(/ plus/g, "+");
return xml === cl || xml.startsWith(cl) || xml.includes(cl);
});
if (sub) return sub.id;
}
const tokens = sNoBr.match(/\b[A-Za-z0-9\+]{4,}(?:-[A-Za-z0-9\+]+)*\b/g) || [];
const ignoreSet = new Set(["1440P", "1080P", "2025", "2026", "2027", "165HZ", "180HZ", "240HZ", "320HZ", "360HZ", "5088"]);
for (const t of tokens) {
if (/[A-Za-z]/.test(t) && /\d/.test(t) && !ignoreSet.has(t.toUpperCase())) {
const tl = t.toLowerCase();
const tokMatch = DB.catalog.find(x => x.model.toLowerCase().includes(tl));
if (tokMatch) return tokMatch.id;
}
}
return null;
}
function computeGpuAndCableVerdict(r) {
const gpuKey = (document.getElementById("selUserGpu") || {}).value || "rtx40";
const meta = GPU_PROFILES_META[gpuKey] || GPU_PROFILES_META.rtx40;
const resStr = String(r.res || "");
let w = 2560, h = 1440;
const mRes = resStr.match(/(\d{3,4})\s*[xх×]\s*(\d{3,4})/i);
if (mRes) { w = Number(mRes[1]); h = Number(mRes[2]); }
else if (r.cat === "FHD") { w = 1920; h = 1080; }
else if (r.cat === "4K") { w = 3840; h = 2160; }
else if (r.cat === "UW") { w = 3440; h = 1440; }
else if (r.cat === "5K8K") { w = 5120; h = 2880; }
const hz = Number(r.max_hz) || 144;
const gbps10bit = Number(((w * h * hz * 30 * 1.07) / 1e9).toFixed(1));
const portsStr = String(r.ports || "").toUpperCase();
const hasDp21 = portsStr.includes("DP 2.1") || portsStr.includes("DISPLAYPORT 2.1") || portsStr.includes("UHBR");
const hasHdmi21 = portsStr.includes("HDMI 2.1");
const hasUsbc = portsStr.includes("USB-C") || portsStr.includes("TYPE-C") || portsStr.includes("THUNDERBOLT");
const maxHzDp14NoDsc = Math.min(hz, Math.floor((25.92e9) / (w * h * 1.07 * 30)));
const maxHzDp14_8b = Math.min(hz, Math.floor((25.92e9) / (w * h * 1.07 * 24)));
let verdict = "";
let shortBadge = "";
let badgeCls = "bg-emerald-50 text-emerald-900 border-emerald-200";
if (gpuKey === "rtx50" || gpuKey === "rtx5070") {
if (hasDp21 && gbps10bit <= 77.4) {
verdict = `${meta.short} + DP 2.1 UHBR20: поток ${gbps10bit} Гбит/с идёт 10-bit 4:4:4 БЕЗ сжатия DSC (0.0 с Alt+Tab, полные ${hz} Гц)`;
shortBadge = `${meta.short}: ${gbps10bit} Гбит/с БЕЗ DSC (DP 2.1)`;
} else if (gbps10bit <= 25.92) {
verdict = `${meta.short}: поток ${gbps10bit} Гбит/с проходит без сжатия DSC по стандартному DP 1.4 / HDMI 2.1 (полные ${hz} Гц)`;
shortBadge = `${meta.short}: ${gbps10bit} Гбит/с без DSC`;
} else {
verdict = `${meta.short}: поток ${gbps10bit} Гбит/с работает через аппаратный VESA DSC 1.2a (на Blackwell мгновенный Alt+Tab 0.1 с, все ${hz} Гц)`;
shortBadge = `${meta.short}: ${gbps10bit} Гбит/с (DSC 1.2a, ${hz} Гц)`;
}
} else if (gpuKey === "rtx4090" || gpuKey === "rtx40" || gpuKey === "rtx4060") {
if (gbps10bit <= 25.92) {
verdict = `${meta.short}: поток ${gbps10bit} Гбит/с проходит по DP 1.4a HBR3 БЕЗ сжатия DSC (мгновенный Alt+Tab, все ${hz} Гц)`;
shortBadge = `${meta.short}: ${gbps10bit} Гбит/с без DSC`;
} else if (hasHdmi21 && gbps10bit <= 42.6) {
verdict = `${meta.short}: поток ${gbps10bit} Гбит/с — подключите кабелем HDMI 2.1 (48 Гбит/с), чтобы идти БЕЗ сжатия DSC (по DP 1.4a включится DSC)`;
shortBadge = `${meta.short}: лучше по HDMI 2.1 48Гбит/с (${gbps10bit} Гбит/с)`;
badgeCls = "bg-sky-50 text-sky-900 border-sky-200";
} else {
verdict = `ℹ ${meta.short}: поток ${gbps10bit} Гбит/с превышает 25.92 Гбит/с (DP 1.4a) — работает через VESA DSC 1.2a (все ${hz} Гц 10-bit; в играх ставьте «Оконный без рамок»)`;
shortBadge = `ℹ ${meta.short}: ${gbps10bit} Гбит/с через DSC (${hz} Гц)`;
badgeCls = "bg-amber-50 text-amber-900 border-amber-200";
}
} else if (gpuKey === "rtx30") {
if (gbps10bit <= 25.92) {
verdict = `${meta.short}: поток ${gbps10bit} Гбит/с идёт по DP 1.4a HBR3 без сжатия DSC (полные ${hz} Гц, G-Sync Compatible)`;
shortBadge = `${meta.short}: ${gbps10bit} Гбит/с без DSC`;
} else {
verdict = `ℹ ${meta.short}: поток ${gbps10bit} Гбит/с идёт через VESA DSC 1.2a (на архитектуре Ampere при полноэкранном Alt+Tab возможна пауза 1–2 с — включите Borderless Windowed)`;
shortBadge = `ℹ ${meta.short}: ${gbps10bit} Гбит/с (DSC, пауза Alt+Tab в Fullscreen)`;
badgeCls = "bg-amber-50 text-amber-900 border-amber-200";
}
} else if (gpuKey === "rx9070" || gpuKey === "rx7000") {
const capGbps = meta.maxDataGbps;
if (hasDp21 && gbps10bit <= capGbps) {
verdict = `${meta.short} (DP 2.1 UHBR13.5): поток ${gbps10bit} Гбит/с идёт БЕЗ DSC в полосе DP 2.1 (${hz} Гц, FreeSync Premium Pro)`;
shortBadge = `${meta.short}: ${gbps10bit} Гбит/с без DSC (DP 2.1)`;
} else if (gbps10bit <= 25.92) {
verdict = `${meta.short}: поток ${gbps10bit} Гбит/с проходит без сжатия DSC (полные ${hz} Гц 10-bit)`;
shortBadge = `${meta.short}: ${gbps10bit} Гбит/с без DSC`;
} else {
verdict = `${meta.short}: полные ${hz} Гц 10-bit (${gbps10bit} Гбит/с через DSC 1.2a + AMD FreeSync Premium Pro)`;
shortBadge = `${meta.short}: ${gbps10bit} Гбит/с (DSC, ${hz} Гц)`;
badgeCls = "bg-sky-50 text-sky-900 border-sky-200";
}
} else if (gpuKey === "rtx20_rx6000") {
if (gbps10bit <= 25.92) {
verdict = `${meta.short}: поток ${gbps10bit} Гбит/с полностью проходит по DP 1.4 HBR3 без сжатия DSC (все ${hz} Гц)`;
shortBadge = `${meta.short}: ${gbps10bit} Гбит/с без DSC`;
} else {
verdict = `ℹ ${meta.short}: подключать строго по DisplayPort 1.4 (поток ${gbps10bit} Гбит/с работает через DSC 1.2a; порт HDMI 2.0 на RTX 20 не выдаст ${hz} Гц!)`;
shortBadge = `ℹ ${meta.short}: только по DP 1.4 с DSC (${hz} Гц)`;
badgeCls = "bg-amber-50 text-amber-900 border-amber-200";
}
} else if (gpuKey === "gtx16_rtx20") {
if (gbps10bit <= 25.92) {
verdict = `${meta.short}: поток ${gbps10bit} Гбит/с укладывается в предел DP 1.4 (25.92 Гбит/с) — доступны все ${hz} Гц даже без блока DSC!`;
shortBadge = `${meta.short}: все ${hz} Гц (без DSC)`;
} else {
verdict = `${meta.short} (НЕТ блока DSC!): поток ${gbps10bit} Гбит/с превышает 25.92 Гбит/с — частота ограничится до ~${maxHzDp14NoDsc} Гц (10-bit) или ~${maxHzDp14_8b} Гц (8-bit)!`;
shortBadge = `${meta.short}: лимит ~${maxHzDp14_8b} Гц (нет DSC!)`;
badgeCls = "bg-rose-50 text-rose-900 border-rose-300";
}
} else if (gpuKey === "mac_m") {
const ppiMatch = String(r.subp || "").match(/(\d{2,3})\s*PPI/i);
const ppi = ppiMatch ? Number(ppiMatch[1]) : 109;
verdict = `${meta.short}: ${hasUsbc ? "прямое подключение 1 кабелем USB-C/TB4" : "подключение кабелем USB-C → DisplayPort 1.4"} • ${ppi >= 140 ? "эталонная чёткость Retina HiDPI (" + ppi + " PPI)" : "включите HiDPI масштабирование в BetterDisplay (" + ppi + " PPI)"}`;
shortBadge = `Mac: ${hasUsbc ? "USB-C прям." : "USB-C→DP"} (${ppi} PPI)`;
badgeCls = "bg-indigo-50 text-indigo-900 border-indigo-200";
} else if (gpuKey === "console") {
verdict = hasHdmi21
? `${meta.short}: полная поддержка 4K 120Hz HDR + VRR + ALLM по порту HDMI 2.1 (40–48 Гбит/с)`
: `${meta.short}: порт HDMI 2.0 — консоль работает в 1080p/1440p 120Hz SDR (или 4K 60Hz Downscale без HDMI 2.1 VRR)`;
shortBadge = hasHdmi21 ? `PS5/Xbox: 4K 120Hz VRR (HDMI 2.1)` : `PS5/Xbox: до 1440p 120Hz (HDMI 2.0)`;
badgeCls = hasHdmi21 ? "bg-purple-50 text-purple-900 border-purple-200" : "bg-amber-50 text-amber-900 border-amber-200";
}
return { gbps10bit, verdict, shortBadge, badgeCls, gpuKey, gpuMeta: meta };
}
function computePhysicalSizeAndRetina(r) {
const diag = Number(r.diag) || 27;
const asp = String(r.aspect || "16:9");
let arW = 16, arH = 9;
if (asp.includes("21:9")) { arW = 21.5; arH = 9; }
else if (asp.includes("32:9")) { arW = 32; arH = 9; }
else if (asp.includes("16:10")) { arW = 16; arH = 10; }
const diagCm = diag * 2.54;
const hyp = Math.sqrt(arW * arW + arH * arH);
const widthCm = Number(((diagCm * arW) / hyp).toFixed(1));
const heightCm = Number(((diagCm * arH) / hyp).toFixed(1));
let wPx = 2560, hPx = 1440;
const mRes = String(r.res || "").match(/(\d{3,4})\s*[xх×]\s*(\d{3,4})/i);
if (mRes) { wPx = Number(mRes[1]); hPx = Number(mRes[2]); }
else if (r.cat === "FHD") { wPx = 1920; hPx = 1080; }
else if (r.cat === "4K") { wPx = 3840; hPx = 2160; }
else if (r.cat === "UW") { wPx = 3440; hPx = 1440; }
else if (r.cat === "5K8K") { wPx = 5120; hPx = 2880; }
const ppi = Math.round(Math.sqrt(wPx * wPx + hPx * hPx) / diag);
const dotPitchMm = Number((25.4 / ppi).toFixed(3));
const retinaCm = Math.round((3438 / ppi) * 2.54);
const hasVLeg = String(r.ergo || "").toLowerCase().includes("v-образн") || String(r.ergo || "").includes("26–31");
const deskAdvice = hasVLeg
? "Массивная V-образная лапа (~26–30 см): для узкого стола 60 см рекомендуется настольный газлифт-кронштейн VESA"
: "Компактная плоская база (~19–22 см): свободно встает даже на стол глубиной 60 см без потери места для коврика мыши";
const vesaArm = diag <= 27.6
? "Подходит любой стандартный газлифт VESA 100×100 (например, NB F80 / ONKRON G80 на 2–9 кг)"
: "Для диагонали 31.5\"+ рекомендуется усиленный газлифт (NB G40 / F100A / ONKRON G100 до 12–15 кг)";
return { widthCm, heightCm, ppi, dotPitchMm, retinaCm, deskAdvice, vesaArm };
}
function computeEyeSafeScore(r) {
let score = 88;
const notes = [];
const bp = String(r.bit_pwm || "").toLowerCase();
const sp = String(r.spec_eye || "").toLowerCase();
const ct = String(r.coat || "").toLowerCase();
const pt = String(r.ptype || "").toLowerCase();
const hasKsf = sp.includes("ksf") || sp.includes("kfs") || bp.includes("ksf");
const isDc = bp.includes("dc dimming") || bp.includes("dc-dimming") || bp.includes("flicker-free") || bp.includes("без шим") || bp.includes("без мерцания шим") || bp.includes("отсутствие шим") || bp.includes("0 гц (dc");
const hasPwm = !isDc && (bp.includes("шим") || bp.includes("pwm"));
if (hasPwm) {
score -= 18;
notes.push("Есть модуляция ШИМ (PWM)");
} else {
score += 4;
notes.push("Честный DC-Dimming (Flicker-Free без ШИМ)");
}
if (hasKsf) {
score -= 14;
notes.push("Люминофор KSF/KFS (узкий красный пик с инерцией послесвечения)");
} else if (pt.includes("oled")) {
score += 2;
notes.push("Аппаратный сдвиг синего пика (Eyesafe / TUV Low Blue Light)");
} else {
score += 3;
notes.push("Спокойный спектр без агрессивного KSF-люминофора");
}
if (ct.includes("25%") || ct.includes("полуглянец") || ct.includes("глянец")) {
score += 3;
notes.push("Чистое покрытие без кристаллического песка");
} else if (ct.includes("агрессив") || ct.includes("зерн")) {
score -= 8;
notes.push("Матовое покрытие с заметным кристаллическим эффектом");
}
score = Math.max(55, Math.min(99, score));
const isEyeSafe = score >= 82 && !hasKsf && !hasPwm;
const badgeCls = score >= 88
? "bg-teal-100 text-teal-900 border-teal-300"
: (score >= 78 ? "bg-sky-100 text-sky-900 border-sky-300" : "bg-amber-100 text-amber-900 border-amber-300");
return { score, isEyeSafe, hasKsf, hasPwm, notes: notes.join(" • "), badgeCls };
}
function computeDetailedCableAndDsc(r) {
let wPx = 2560, hPx = 1440;
const mRes = String(r.res || "").match(/(\d{3,4})\s*[xх×]\s*(\d{3,4})/i);
if (mRes) { wPx = Number(mRes[1]); hPx = Number(mRes[2]); }
else if (r.cat === "FHD") { wPx = 1920; hPx = 1080; }
else if (r.cat === "4K") { wPx = 3840; hPx = 2160; }
else if (r.cat === "UW") { wPx = 3440; hPx = 1440; }
else if (r.cat === "5K8K") { wPx = 5120; hPx = 2880; }
const hz = Number(r.max_hz) || Number(r.hz) || 144;
const pixRate = wPx * hPx * hz * 1.07;
const gbps8bit = Number(((pixRate * 24) / 1e9).toFixed(1));
const gbps10bit = Number(((pixRate * 30) / 1e9).toFixed(1));
const gbps12bit = Number(((pixRate * 36) / 1e9).toFixed(1));
const portsStr = String(r.ports || "").toUpperCase();
const hasDp21 = portsStr.includes("DP 2.1") || portsStr.includes("UHBR");
const hasHdmi21 = portsStr.includes("HDMI 2.1");
const maxHzHdmi20_8b = Math.min(hz, Math.floor((14.4e9) / (wPx * hPx * 1.07 * 24)));
const maxHzDp14_10b = Math.min(hz, Math.floor((25.92e9) / (wPx * hPx * 1.07 * 30)));
const needsDscOnDp14 = gbps10bit > 25.92;
const needsDscOnHdmi21 = gbps10bit > 42.6;
const dscRatioDp14 = needsDscOnDp14 ? Number((gbps10bit / 25.92).toFixed(2)) : 1.0;
const dscStatus = !needsDscOnDp14
? `Без сжатия DSC (поток ${gbps10bit} Гбит/с свободно умещается в полосу DP 1.4 HBR3 25.92 Гбит/с)`
: (hasDp21 && gbps10bit <= 52.2
? `По DP 2.1 (UHBR13.5/20) идёт БЕЗ DSC; по DP 1.4 HBR3 работает визуально без потерь через VESA DSC 1.2a (коэффициент ~${dscRatioDp14}:1)`
: `Требуется VESA DSC 1.2a (коэффициент сжатия ~${dscRatioDp14}:1 по DP 1.4 HBR3${hasHdmi21 && !needsDscOnHdmi21 ? " или БЕЗ DSC по полному HDMI 2.1 48 Гбит/с" : ""})`);
const recCable = hasDp21
? "Сертифицированный кабель VESA DisplayPort 2.1 (DP54 / DP80 UHBR) или Ultra High Speed HDMI 2.1 (48 Гбит/с)"
: (hasHdmi21 && gbps10bit > 25.92
? "Сертифицированный кабель Ultra High Speed HDMI 2.1 (48 Гбит/с) или VESA DisplayPort 1.4 HBR3 (32.4 Гбит/с)"
: "Сертифицированный кабель VESA DisplayPort 1.4 HBR3 (32.4 Гбит/с, длина до 1.8–2.0 м)");
const gtx10Note = needsDscOnDp14
? `GTX 10xx (нет DSC): максимум ~${maxHzDp14_10b} Гц (10-bit); для всех ${hz} Гц нужна RTX 20+ / RX 5000+`
: `GTX 10xx / 16xx: доступны полные ${hz} Гц по DisplayPort 1.4 без DSC`;
return {
gbps8bit, gbps10bit, gbps12bit,
maxHzHdmi20_8b, maxHzDp14_10b,
needsDscOnDp14, dscStatus, recCable, gtx10Note, hasDp21, hasHdmi21
};
}
function computeDockAndAudioAudit(r) {
return computeDockHubAndAudioAudit(r);
}
function isFlatCompactBase(r) {
const hay = [r.model, r.name, r.notes, r.pros, r.Ergonomics].map(x => String(x || "").toLowerCase()).join(" ");
return /(compact base|flat base|square base|hexagonal|компактн.*подставк|плоск.*основан|xl25|pg248|pg27aqn|xg27aqdmg|xg27acdng|m27q|g27q|27gp850|27gr95|aw2725|odyssey g6|odyssey g8)/i.test(hay);
}
function isWhiteOrSilverChassis(r) {
const hay = [r.model, r.name, r.notes, r.pros, r.Ergonomics].map(x => String(x || "").toLowerCase()).join(" ");
return /(\bwhite\b|silver|белый|серебр|moonlight|frost|glacial|arctic|snow|almond|bape|\bw\b)/i.test(hay);
}
function computePowerThermalAndUpsAudit(r) {
const p = computePowerThermalAndUps(r);
return {
...p,
sdrWatts: p.sdrW,
hdrPeakWatts: p.hdrW,
idleW: p.idleW
};
}
function computeSignalBandwidthAndCableAudit(r) {
const c = computeDetailedCableAndDsc(r);
return {
...c,
rawGbps10Bit: c.gbps10bit,
rawGbps8Bit: c.gbps8bit,
needsDscDp: c.needsDscOnDp14
};
}
function computeSubpixelAndClearType(r) {
const sub = String(r.subp || "").toUpperCase();
const pt = String(r.ptype || "").toUpperCase();
const pm = String(r.pmodel || "").toUpperCase();
let layoutName = "Классическая рядная RGB Stripe (R-G-B)";
let clarityScore = "5.0 / 5 (Эталон)";
let osRecipe = "Windows 11: стандартный ClearType (RGB, контраст 1200) • macOS: нативная чёткость (при <130 PPI включите HiDPI в BetterDisplay)";
let svgContent = `
<rect x="6" y="6" width="14" height="36" rx="2" fill="#ef4444"/><text x="13" y="28" font-size="9" fill="#fff" text-anchor="middle" font-weight="bold">R</text>
<rect x="23" y="6" width="14" height="36" rx="2" fill="#22c55e"/><text x="30" y="28" font-size="9" fill="#fff" text-anchor="middle" font-weight="bold">G</text>
<rect x="40" y="6" width="14" height="36" rx="2" fill="#3b82f6"/><text x="47" y="28" font-size="9" fill="#fff" text-anchor="middle" font-weight="bold">B</text>
`;
if (sub.includes("BGR")) {
layoutName = "Перевёрнутая структура BGR Stripe (B-G-R)";
clarityScore = "3.9 / 5 (Требует настройки ClearType)";
osRecipe = "Windows 11: запустите «Настройка текста ClearType» (или BetterClearTypeTuner) и переключите режим с RGB на BGR • В браузере и PDF используйте масштаб 110–125%";
svgContent = `
<rect x="6" y="6" width="14" height="36" rx="2" fill="#3b82f6"/><text x="13" y="28" font-size="9" fill="#fff" text-anchor="middle" font-weight="bold">B</text>
<rect x="23" y="6" width="14" height="36" rx="2" fill="#22c55e"/><text x="30" y="28" font-size="9" fill="#fff" text-anchor="middle" font-weight="bold">G</text>
<rect x="40" y="6" width="14" height="36" rx="2" fill="#ef4444"/><text x="47" y="28" font-size="9" fill="#fff" text-anchor="middle" font-weight="bold">R</text>
`;
} else if (pt.includes("QD-OLED") || sub.includes("TRIANGULAR") || sub.includes("ТРЕУГОЛЬН")) {
const isGen3 = pm.includes("GEN 3") || pm.includes("GEN3") || Number(r.year) >= 2024;
layoutName = isGen3 ? "QD-OLED Triangular Gen 3 (улучшенная трапециевидная G-R-B)" : "QD-OLED Triangular Gen 1/2 (треугольная G сверху, R-B снизу)";
clarityScore = isGen3 ? "4.5 / 5 (Отличная в 4K / Хорошая в 2K)" : "3.8 / 5 (Заметна микро-кайма на контрастном тексте)";
osRecipe = "Windows 11: в BetterClearTypeTuner включите «Grayscale (Оттенки серого)» или установите профиль MacType (FreeType Grayscale) • Масштабирование ОС: 125% (2K) / 150% (4K)";
svgContent = `
<rect x="14" y="5" width="32" height="15" rx="2" fill="#22c55e"/><text x="30" y="16" font-size="8.5" fill="#fff" text-anchor="middle" font-weight="bold">G</text>
<rect x="8" y="24" width="20" height="18" rx="2" fill="#ef4444"/><text x="18" y="36" font-size="8.5" fill="#fff" text-anchor="middle" font-weight="bold">R</text>
<rect x="32" y="24" width="20" height="18" rx="2" fill="#3b82f6"/><text x="42" y="36" font-size="8.5" fill="#fff" text-anchor="middle" font-weight="bold">B</text>
`;
} else if (pt.includes("WOLED") || sub.includes("RGWB") || sub.includes("RWBG")) {
const isRgwb = sub.includes("RGWB") || pm.includes("RGWB") || Number(r.max_hz) >= 480 || String(r.model).includes("UCDP") || String(r.model).includes("AQDP") || String(r.model).includes("GX790");
layoutName = isRgwb ? "WOLED 3-го поколения RGWB (сближенные R-G-B + W)" : "WOLED RWBG (с дополнительным белым субпикселем W)";
clarityScore = isRgwb ? "4.6 / 5 (Высокая чёткость RGWB без цветных теней)" : "4.0 / 5 (Рекомендуется Grayscale сглаживание)";
osRecipe = isRgwb
? "Панель RGWB отлично работает со стандартным ClearType в Windows 11 • Для идеальной гладкости шрифтов используйте масштаб 125% (QHD) или 150% (4K)"
: "Windows 11: в утилите BetterClearTypeTuner выберите режим «Grayscale» (отключение субпиксельного RGB-рендера убирает тени вокруг букв на RWBG)";
svgContent = isRgwb ? `
<rect x="4" y="6" width="11" height="36" rx="1.5" fill="#ef4444"/><text x="9.5" y="28" font-size="8" fill="#fff" text-anchor="middle" font-weight="bold">R</text>
<rect x="17" y="6" width="11" height="36" rx="1.5" fill="#22c55e"/><text x="22.5" y="28" font-size="8" fill="#fff" text-anchor="middle" font-weight="bold">G</text>
<rect x="30" y="6" width="11" height="36" rx="1.5" fill="#94a3b8"/><text x="35.5" y="28" font-size="8" fill="#fff" text-anchor="middle" font-weight="bold">W</text>
<rect x="43" y="6" width="11" height="36" rx="1.5" fill="#3b82f6"/><text x="48.5" y="28" font-size="8" fill="#fff" text-anchor="middle" font-weight="bold">B</text>
` : `
<rect x="4" y="6" width="11" height="36" rx="1.5" fill="#ef4444"/><text x="9.5" y="28" font-size="8" fill="#fff" text-anchor="middle" font-weight="bold">R</text>
<rect x="17" y="6" width="11" height="36" rx="1.5" fill="#94a3b8"/><text x="22.5" y="28" font-size="8" fill="#fff" text-anchor="middle" font-weight="bold">W</text>
<rect x="30" y="6" width="11" height="36" rx="1.5" fill="#3b82f6"/><text x="35.5" y="28" font-size="8" fill="#fff" text-anchor="middle" font-weight="bold">B</text>
<rect x="43" y="6" width="11" height="36" rx="1.5" fill="#22c55e"/><text x="48.5" y="28" font-size="8" fill="#fff" text-anchor="middle" font-weight="bold">G</text>
`;
}
const svgBox = `<svg viewBox="0 0 60 48" class="w-16 h-12 bg-slate-900 rounded-lg border border-slate-600 shrink-0">${svgContent}</svg>`;
return { layoutName, clarityScore, osRecipe, svgBox };
}
const userNotesMap = (() => {
try { return JSON.parse(localStorage.getItem("monitor_db_user_notes") || "{}"); } catch(e) { return {}; }
})();
function saveUserNotesMap() {
try { localStorage.setItem("monitor_db_user_notes", JSON.stringify(userNotesMap)); } catch(e) {}
}
function getUserNote(id) {
return String(userNotesMap[String(id)] || "");
}
function setUserNote(id, text) {
const clean = String(text || "").trim();
if (clean) userNotesMap[String(id)] = clean;
else delete userNotesMap[String(id)];
saveUserNotesMap();
}
function buildUserNoteCardHtml(r) {
const curNote = getUserNote(r.id).replace(/"/g, "&quot;");
return `<div class="user-note-card p-3 rounded-xl space-y-1.5 shadow-sm">
<div class="flex flex-wrap items-center justify-between gap-2">
<div class="font-bold text-xs">Ваша персональная заметка к модели «${r.brand} ${r.model}» (сохраняется в браузере и JSON-бэкапе):</div>
<span class="text-[10px] opacity-80">Например: цена по карте, адрес ПВЗ, проверенная ревизия матрицы</span>
</div>
<div class="flex items-center gap-2">
<input id="inpModalUserNote" type="text" value="${curNote}" placeholder="Введите заметку (например: Проверил в ПВЗ, матрица NF8, без битых пикселей)..." class="flex-1 border border-amber-400 rounded-lg px-3 py-1.5 text-xs font-semibold bg-white text-slate-900 focus:outline-none focus:ring-2 focus:ring-amber-500" />
<button type="button" id="btnSaveModalUserNote" class="bg-amber-600 hover:bg-amber-500 text-white font-bold px-3 py-1.5 rounded-lg text-xs transition whitespace-nowrap"><svg class="winui-mini-ico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M19 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11l5 5v11a2 2 0 0 1-2 2z"/><polyline points="17 21 17 13 7 13 7 21"/><polyline points="7 3 7 8 15 8"/></svg>Сохранить заметку</button>
</div>
</div>`;
}
let activeTechTileKey = "";
let activeFormFactorKey = "";
const FORM_FACTOR_PRESETS = [
{ key: "ff_24_esports", icon: "", title: "23.8–25″ Киберспорт", areaDesc: "~1 580 см² (база 100% — весь экран в фокусе без поворота головы)", fn: r => r.diag <= 25.2 && r.aspect === "16:9" },
{ key: "ff_27_golden", icon: "", title: "26.5–28″ Золотой 16:9", areaDesc: "~2 010 см² (+27% площади к 24″ — идеал для 2K QHD и 4K HiDPI)", fn: r => r.diag > 25.2 && r.diag <= 28.5 && r.aspect === "16:9" },
{ key: "ff_32_cinema", icon: "", title: "31.5–32″ Крупный 16:9", areaDesc: "~2 740 см² (+73% площади к 24″ и +36% к 27″ — кинотеатр и 4K)", fn: r => r.diag > 28.5 && r.diag <= 33.0 && r.aspect === "16:9" },
{ key: "ff_34_38_uw", icon: "", title: "29–38″ UltraWide 21:9", areaDesc: "~2 680–3 150 см² (+33% шире 27″ — 3 окна в ряд и симрейсинг)", fn: r => r.aspect === "21:9" || (r.cat === "UW" && r.diag <= 38.5) },
{ key: "ff_40_plus", icon: "", title: "39–83″ Кокпит 32:9 / 5K2K", areaDesc: "~3 600+ см² (заменяет два-три монитора без рамок посередине)", fn: r => r.diag >= 39.0 || r.aspect === "32:9" },
];
function renderFormFactorMatrixBar() { return ""; }
function isLinuxReadyMonitor(r) {
const subp = String(r.subp || "").toLowerCase();
const ptype = String(r.ptype || "").toLowerCase();
const ports = String(r.ports || "").toLowerCase();
const isBadSubpixel = (subp.includes("wrgb") || subp.includes("rwbg") || subp.includes("треугольн") || subp.includes("bgr")) && !subp.includes("rgb-stripe") && !subp.includes("rgb stripe") && !subp.includes("v-stripe");
const hasDpOrUsbc = ports.includes("displayport") || ports.includes("dp ") || ports.includes("usb-c") || ports.includes("type-c") || ports.includes("thunderbolt");
return !isBadSubpixel && hasDpOrUsbc && !ptype.includes("tn");
}
function hasWebcamOrMicMonitor(r) {
const hay = (String(r.model || "") + " " + String(r.kvm || "") + " " + String(r.spk || "") + " " + String(r.use || "") + " " + String(r.comm || "")).toLowerCase();
return hay.includes("камер") || hay.includes("webcam") || hay.includes("мп") || hay.includes("windows hello") || hay.includes("микрофон") || hay.includes("conferencing") || hay.includes("poly studio");
}
function computeEsportsFrametimeAndPeekersAdvantageAudit(r) {
const hz = Number(r.max_hz) || 60;
const gtg = Number(r.gtg80) || 4.0;
const frameMs = Number((1000 / hz).toFixed(2));
const frame60Ms = 16.67;
const frame144Ms = 6.94;
const lat = computeEndToEndSystemLatency(r);
const totalReflexMs = Number((frameMs * 0.5 + gtg * 0.5 + 1.8).toFixed(2));
const advVs60Ms = Math.max(0, Number(((frame60Ms - frameMs) + (6.5 - gtg * 0.5)).toFixed(2)));
const advVs144Ms = Math.max(0, Number(((frame144Ms - frameMs) + Math.max(0, 3.2 - gtg * 0.5)).toFixed(2)));
const earlyPixelsVs60 = Math.round((advVs60Ms / 1000) * 1200);
const earlyPixelsVs144 = Math.round((advVs144Ms / 1000) * 1200);
const tierVerdict = hz >= 480
? `Ультра-киберспортивный эшелон (${hz} Гц = ${frameMs} мс/кадр): вы видите выходящего из-за угла соперника на ${advVs60Ms} мс раньше (на ~${earlyPixelsVs60} пикселей раньше!), чем игрок на 60 Гц, и на ${advVs144Ms} мс (~${earlyPixelsVs144} пикс.) раньше игрока на 144 Гц!`
: (hz >= 240
? `Турнирный стандарт (${hz} Гц = ${frameMs} мс/кадр): преимущество первого выстрела (Peeker's Advantage) составляет +${advVs60Ms} мс (~${earlyPixelsVs60} пикс. хода модели врага) против 60 Гц и +${advVs144Ms} мс против 144 Гц.`
: `Частота ${hz} Гц (${frameMs} мс между кадрами): выигрыш по времени кадра против офисных 60 Гц составляет +${advVs60Ms} мс (~${earlyPixelsVs60} пикс.).`);
return { hz, frameMs, totalReflexMs, advVs60Ms, advVs144Ms, earlyPixelsVs60, earlyPixelsVs144, tierVerdict };
}
function computeConferencingWebcamAndDacAudit(r) {
const hasCam = hasWebcamOrMicMonitor(r);
const kvmStr = String(r.kvm || "");
const spkStr = String(r.spk || "");
const portsStr = String(r.ports || "");
const hasEssDac = (spkStr + " " + kvmStr + " " + r.comm).toLowerCase().includes("ess") || (spkStr + " " + kvmStr).toLowerCase().includes("цап") || (spkStr + " " + kvmStr).toLowerCase().includes("dac");
const hasEarc = portsStr.toLowerCase().includes("earc");
const camVerdict = hasCam
? `Встроенный конференц-комплекс (Веб-камера + Микрофон): монитор оснащён интегрированной камерой/микрофоном (${kvmStr}) — готов к видеозвонкам Zoom / Teams / Google Meet и авторизации Windows Hello без покупки внешней камеры!`
: "Встроенной веб-камеры и микрофона нет: для видеозвонков и стриминга рекомендуется внешняя USB-камера на верхнюю рамку (толщина кромки позволяет установку прищепки без перекрытия пикселей).";
const dacVerdict = hasEssDac
? "Выделенный аудиофильский ЦАП (ESS Sabre / Hi-Res Audio): раскачивает студийные наушники до 300 Ом с кристально чистым звуком без фонового шума."
: (hasEarc
? "Поддержка обратного аудиоканала HDMI eARC: позволяет подключить внешний саундбар или ресивер Dolby Atmos напрямую к монитору с регулировкой громкости пультом!"
: (r.has_spk
? `Встроенная акустика (${formatSpkShort(r.spk)}) + транзитный 3.5 мм аудиовыход со скалера для активных колонок или гарнитуры.`
: "Только 3.5 мм транзитный аудиовыход (Line-Out со скалера HDMI/DP): для микрофона гарнитуры подключайте её к звуковой карте ПК или USB-хабу монитора."));
return { hasCam, camVerdict, dacVerdict };
}
function computeLinuxWaylandAndHyprlandCommandsAudit(r) {
const sc = computeOsScalingAndHidpiVramAudit(r);
const scaleDec = (sc.winRecScale / 100).toFixed(2).replace(/\.00$/, "");
const hz = Number(r.max_hz) || 144;
const subp = String(r.subp || "");
const isRgb = subp.includes("RGB") && !subp.includes("RWBG") && !subp.includes("RGWB") && !subp.includes("Triangular") && !subp.includes("BGR");
const fontRender = isRgb ? "rgb (стандартное субпиксельное сглаживание)" : "grayscale (рекомендуется в Fontconfig/KDE для отсутствия цветной каймы на нестандартных субпикселях)";
const hyprCmd = `hyprctl keyword monitor "DP-1,${sc.pxW}x${sc.pxH}@${hz},0x0,${scaleDec},bitdepth,10,vrr,1"`;
const kdeCmd = `kscreen-doctor output.DP-1.mode.${sc.pxW}x${sc.pxH}@${hz} output.DP-1.scale.${scaleDec} output.DP-1.vrrpolicy.automatic output.DP-1.hdr.enable`;
const ddcCmd = `ddcutil setvcp 10 45 && ddcutil getvcp 60`;
return { scaleDec, fontRender, hyprCmd, kdeCmd, ddcCmd };
}
function renderSharpnessAndSiemensCanvas() {
const cnv = document.getElementById("cnvLabSharpnessGeo");
if (!cnv || !cnv.getContext) return;
const ctx = cnv.getContext("2d");
const w = cnv.width, h = cnv.height;
ctx.fillStyle = "#808080";
ctx.fillRect(0, 0, w, h);
const cx = 135, cy = 120, radius = 92, rays = 36;
for (let i = 0; i < rays; i++) {
const a1 = (i * 2 * Math.PI) / rays;
const a2 = ((i + 0.5) * 2 * Math.PI) / rays;
ctx.beginPath();
ctx.moveTo(cx, cy);
ctx.arc(cx, cy, radius, a1, a2);
ctx.closePath();
ctx.fillStyle = "#000000";
ctx.fill();
ctx.beginPath();
ctx.moveTo(cx, cy);
ctx.arc(cx, cy, radius, a2, ((i + 1) * 2 * Math.PI) / rays);
ctx.closePath();
ctx.fillStyle = "#ffffff";
ctx.fill();
}
ctx.fillStyle = "#ffffff";
ctx.font = "bold 11px Inter, sans-serif";
ctx.fillText("1. Звезда Сименса (Фокус и 1:1)", 42, 232);
const gx = 265, gy = 22, gw = 260, gh = 180;
ctx.fillStyle = "#808080";
ctx.fillRect(gx, gy, gw, gh);
for (let x = gx + 10; x < gx + 125; x += 2) {
ctx.fillStyle = "#000000";
ctx.fillRect(x, gy + 10, 1, gh - 20);
ctx.fillStyle = "#ffffff";
ctx.fillRect(x + 1, gy + 10, 1, gh - 20);
}
for (let y = gy + 10; y < gy + gh - 10; y += 2) {
ctx.fillStyle = "#000000";
ctx.fillRect(gx + 135, y, 115, 1);
ctx.fillStyle = "#ffffff";
ctx.fillRect(gx + 135, y + 1, 115, 1);
}
ctx.fillStyle = "#ffffff";
ctx.fillText("2. 1-пиксельная решётка (Попиксельный вывод 1:1)", 265, 232);
const rx = 555;
ctx.strokeStyle = "#000000";
ctx.lineWidth = 2;
ctx.strokeRect(rx, 24, 385, 176);
ctx.fillStyle = "#000000";
ctx.fillRect(rx + 18, 42, 350, 3);
ctx.fillRect(rx + 18, 56, 350, 1);
ctx.font = "bold 18px Inter, sans-serif";
ctx.fillText("ТЕСТ ПЕРЕШАРПА (SHARPNESS HALO)", rx + 18, 90);
ctx.font = "13px Inter, sans-serif";
ctx.fillText("Убавляйте ползунок Sharpness в меню монитора,", rx + 18, 116);
ctx.fillText("пока вокруг этих ЧЁРНЫХ букв на сером фоне #808080", rx + 18, 136);
ctx.fillText("полностью не исчезнет белое свечение (ореол)!", rx + 18, 156);
ctx.font = "11px monospace";
ctx.fillText("0123456789 il1I| O0Q rn m // \\ [] {} () +-=*", rx + 18, 184);
ctx.fillStyle = "#ffffff";
ctx.font = "bold 11px Inter, sans-serif";
ctx.fillText("3. Проверка ореолов перешарпа на 50% сером (#808080)", 565, 232);
}
let currentModalLuxLevel = 150;
function isInternalPsuMonitor(r) {
const e = String(r.ergo || "").toLowerCase();
const b = String(r.box || "").toLowerCase();
const p = String(r.pwr || "").toLowerCase();
const hay = e + " " + b + " " + p;
if (hay.includes("внешний бп") || hay.includes("внешний блок") || hay.includes("адаптер питания")) return false;
if (hay.includes("встроенный бп") || hay.includes("встроенный блок") || hay.includes("кабель питания iec") || hay.includes("сетевой кабель")) return true;
const br = String(r.brand || "");
if ((br.includes("Dell") || br.includes("HP") || br.includes("BenQ") || br.includes("Apple") || br.includes("EIZO")) && Number(r.diag) >= 23.8) return true;
return false;
}
function computeRoomLuxAndScreenBarAudit(r, luxVal) {
const lux = typeof luxVal === "number" ? luxVal : currentModalLuxLevel;
const pt = String(r.ptype || "").toUpperCase();
const coat = String(r.coat || "");
const mdl = String(r.model || "");
const isQdOled = pt.includes("QD-OLED");
const isWoled = pt.includes("WOLED") || (pt.includes("OLED") && !isQdOled && !pt.includes("IJP"));
const isTandemWoled = isWoled && (String(r.pmodel || "").includes("Tandem") || Number(r.sdr_max) >= 300 || Number(r.year) >= 2026);
const isQuantumBlack3H = isQdOled && (coat.includes("3H") || coat.includes("BlackShield") || coat.includes("DarkArmor") || coat.includes("QuantumBlack") || coat.includes("Glare Free") || Number(r.year) >= 2026);
const isSTW = String(r.pmodel || "").includes("S-TW") || String(r.spec_eye || "").includes("S-TW");
const isCurved1000R = coat.includes("1000R") || coat.includes("800R");
const baseBlackNits = pt.includes("OLED") ? 0.0005 : (Number(r.zones) >= 500 ? 0.03 : Number((r.sdr_max / Math.max(800, r.cr)).toFixed(3)));
let reflCoeff = 0.012; // standard matte/AGLR
if (isQdOled && !isQuantumBlack3H) reflCoeff = 0.036; // Gen 1-3 QD-OLED without polarizer (magenta black rise)
else if (isQuantumBlack3H) reflCoeff = 0.019; // 2026 QuantumBlack 3H (-40% reflection!)
else if (isTandemWoled) reflCoeff = 0.0075; // 4th-Gen Tandem WOLED without MLA (99% reflection suppression!)
const ambientBlackNits = Number((baseBlackNits + (lux * reflCoeff)).toFixed(2));
const peakDayLum = Math.max(Number(r.sdr_max) || 300, lux >= 250 ? Number(r.sdr_max) : 200);
const perceivedCr = Math.max(40, Math.round(peakDayLum / Math.max(0.001, ambientBlackNits)));
let luxVerdict = "";
if (lux === 0) {
luxVerdict = pt.includes("OLED")
? "В полной темноте (0 люкс): идеальный бесконечный контраст ∞:1 (точка чёрного 0.0005 нит) без малейших ореолов!"
: `В полной темноте (0 люкс): точка чёрного ~${ambientBlackNits} нит (${Number(r.zones) >= 500 ? "отличная глубина Mini-LED FALD" : "рекомендуется мягкая фоновая подсветка за монитором Bias Lighting 6500K"}).`;
} else if (isQdOled && !isQuantumBlack3H && lux >= 150) {
luxVerdict = `При освещённости ${lux} люкс квантовые точки QD-OLED Gen 1–3 (без поляризатора) переизлучают падающий свет: точка чёрного поднимается до ~${ambientBlackNits} нит (воспринимаемый контраст ~${perceivedCr}:1, заметен пурпурно-серый отлив). Совет: приглушите верхний свет и не направляйте лампу на экран!`;
} else if (isQuantumBlack3H) {
luxVerdict = `Плёнка Samsung QuantumBlack 3H (BlackShield / DarkArmor 2026): при ${lux} люкс гасит на 40% больше паразитного света, удерживая точку чёрного на уровне ~${ambientBlackNits} нит (контраст ~${perceivedCr.toLocaleString("ru-RU")}:1)!`;
} else if (isTandemWoled) {
luxVerdict = `Эталон для светлой комнаты (4th-Gen Primary RGB Tandem WOLED без микролинз MLA): при ${lux} люкс поляризатор блокирует 99% отражений — точка чёрного всего ~${ambientBlackNits} нит (воспринимаемый контраст ~${perceivedCr.toLocaleString("ru-RU")}:1)!`;
} else {
luxVerdict = `При освещённости ${lux} люкс: реальная точка чёрного составляет ~${ambientBlackNits} нит, воспринимаемый дневной контраст — ~${perceivedCr.toLocaleString("ru-RU")}:1 (запас яркости SDR ${r.sdr_max} нит).`;
}
const screenBarTip = isQdOled
? "Лампа на монитор (ScreenBar): используйте ТОЛЬКО лампы с острой асимметричной оптикой (например, BenQ ScreenBar Pro / Halo) и поверните плафон на 5° от стекла, чтобы луч освещал только клавиатуру и не засвечивал слой квантовых точек!"
: (isCurved1000R
? "Лампа на монитор (ScreenBar): из-за крутого изгиба 1000R/800R выбирайте изогнутую лампу (например, BenQ ScreenBar Halo или Baseus Curved R1000), чтобы края экрана не попадали в световой конус."
: "Лампа на монитор (ScreenBar): плоская верхняя грань отлично совместима с любой асимметричной лампой (Xiaomi Mijia Light Bar / BenQ ScreenBar) без бликов на матрице.");
return { lux, ambientBlackNits, perceivedCr, luxVerdict, screenBarTip };
}
function computeHandheldConsoleUsbCDockAudit(r) {
const p = String(r.ports || "");
const pUp = p.toUpperCase();
let pdWatts = 0;
const mPd = p.match(/(\d{2,3})\s*(?:W|Вт)/i);
if (mPd && (pUp.includes("USB-C") || pUp.includes("TYPE-C") || pUp.includes("THUNDERBOLT") || pUp.includes("PD"))) {
pdWatts = Number(mPd[1]);
} else if (pUp.includes("THUNDERBOLT")) {
pdWatts = 90;
}
let dockVerdict = "";
if (pdWatts >= 65) {
dockVerdict = `Полноценный 1-кабельный док (${pdWatts} Вт USB-C PD): напрямую разблокирует максимальный режим «30W Turbo Mode» на ASUS ROG Ally / Ally X, заряжает на полной скорости Steam Deck OLED (45W), Lenovo Legion Go (65W) и Nintendo Switch 2 без внешней док-станции!`;
} else if (pdWatts >= 45) {
dockVerdict = `Док-станция среднего класса (${pdWatts} Вт USB-C PD): полностью питает и заряжает по 1 кабелю Steam Deck OLED (45W) и Nintendo Switch 2, но для включения 30W Turbo Mode на ROG Ally X может потребоваться 65W питание.`;
} else if (pdWatts >= 15) {
dockVerdict = `Зарядка ${pdWatts} Вт по USB-C: передаёт видео 120 Гц VRR с портативной консоли, но мощности ${pdWatts} Вт хватит только на поддержание заряда в лёгких инди-играх (в тяжёлых ААА-играх батарея Steam Deck / ROG Ally будет медленно разряжаться).`;
} else {
dockVerdict = `ℹ Прямого порта USB-C с Power Delivery нет (или только 15W): подключайте Steam Deck / ROG Ally X / Switch 2 через компактный USB-C хаб с проходной зарядкой PD 65–100W и выходом HDMI 2.1 / DisplayPort 1.4.`;
}
const audioAndHubTip = `Вывод звука с консоли: ${r.has_spk ? "напрямую через встроенные колонки монитора (" + formatSpkShort(r.spk) + ")" : "через 3.5 мм аудиовыход монитора на колонки/наушники"}. Подключение геймпада 2.4 ГГц / мыши: ${r.has_kvm ? "прямо в встроенный USB-хаб монитора с автопереключением KVM!" : "через USB-разъём док-станции или консоли."}`;
return { pdWatts, dockVerdict, audioAndHubTip };
}
function computePowerSupplyAndStandingDeskCableAudit(r) {
const isInternal = isInternalPsuMonitor(r);
const psuVerdict = isInternal
? "Встроенный в монитор блок питания (Internal PSU): подключается напрямую стандартным компьютерным кабелем IEC C13 («трилистник») любой длины (1.5–3.0 м) — никакого тяжёлого греющегося «кирпича» на полу или в кабель-канале!"
: "Выносной внешний блок питания («кирпич» 120–280 Вт): снижает нагрев самой матрицы и толщину корпуса, но при установке на стол с электроподъёмом (Standing Desk) блок питания нужно обязательно уложить в подстольную корзину (Cable Tray), так как низковольтный DC-шнур от блока до монитора обычно имеет длину всего 1.2–1.5 м!";
const standingDeskCableTip = "Рекомендация для кронштейна VESA и подъёмного стола (Standing Desk): при прокладке кабеля внутри колен газлифта до системного блока на полу штатного комплектного кабеля DP/HDMI (1.5 м) часто не хватает — используйте сертифицированный кабель длиной 2.0–3.0 м (VESA DP80LL / HDMI 2.1 Ultra High Speed).";
return { isInternal, psuVerdict, standingDeskCableTip };
}
function buildCurrentSelectionPayloadObj() {
const notesObj = {};
try {
for (let i = 0; i < localStorage.length; i++) {
const k = localStorage.key(i);
if (k && k.startsWith("mon_note_")) {
const val = localStorage.getItem(k);
if (val) notesObj[k.replace("mon_note_", "")] = val;
}
}
} catch(e) {}
return {
v: "17.35",
fav: Array.from(favoriteIds),
cmp: Array.from(compareIds),
gpu: (document.getElementById("selUserGpu") || {}).value || "rtx4070s",
cur: activeCurrencyCode,
notes: notesObj
};
}
function encodeSelectionPayload(obj) {
try {
return btoa(unescape(encodeURIComponent(JSON.stringify(obj))));
} catch(e) {
return JSON.stringify(obj);
}
}
function decodeAndApplySelectionPayload(rawStr) {
if (!rawStr || !rawStr.trim()) return false;
let s = rawStr.trim();
if (s.includes("#share=")) s = s.split("#share=")[1].trim();
let obj = null;
try {
if (s.startsWith("{")) obj = JSON.parse(s);
else obj = JSON.parse(decodeURIComponent(escape(atob(s))));
} catch(e) {
return false;
}
if (!obj || typeof obj !== "object") return false;
if (Array.isArray(obj.fav)) {
favoriteIds.clear();
obj.fav.forEach(id => favoriteIds.add(Number(id)));
saveFavorites();
}
if (Array.isArray(obj.cmp)) {
compareIds.clear();
obj.cmp.slice(0, 4).forEach(id => compareIds.add(Number(id)));
updateCompareBadge();
}
if (obj.gpu && document.getElementById("selUserGpu")) {
document.getElementById("selUserGpu").value = obj.gpu;
}
if (obj.notes && typeof obj.notes === "object") {
Object.entries(obj.notes).forEach(([id, txt]) => {
try { localStorage.setItem("mon_note_" + id, String(txt)); } catch(e) {}
});
}
renderCatalog();
renderCompare();
return true;
}
function openShareSelectionModal() {
const mdl = document.getElementById("mdlShareSelection");
if (!mdl) return;
const obj = buildCurrentSelectionPayloadObj();
const b64 = encodeSelectionPayload(obj);
const baseUrl = window.location.href.split("#")[0];
const inpUrl = document.getElementById("inpShareUrlLink");
const txtCode = document.getElementById("txtSharePayloadCode");
if (inpUrl) inpUrl.value = baseUrl + "#share=" + b64;
if (txtCode) txtCode.value = JSON.stringify(obj, null, 2);
mdl.classList.remove("hidden");
mdl.classList.add("flex");
}
let isLiteMode = false;
try { isLiteMode = localStorage.getItem("mon_db_lite_mode") === "1"; } catch(e) {}
let activeCurrencyCode = "RUB";
try { activeCurrencyCode = localStorage.getItem("mon_db_currency") || "RUB"; } catch(e) {}
function formatCurrencyAmount(rubVal, usdVal, cnyVal) {
const rub = Number(rubVal) || 0;
const usd = Number(usdVal) || Math.round(rub / 96);
const cny = Number(cnyVal) || Math.round(rub / 13.5);
if (activeCurrencyCode === "USD") return `$${usd.toLocaleString("en-US")}`;
if (activeCurrencyCode === "CNY") return `¥${cny.toLocaleString("en-US")}`;
if (activeCurrencyCode === "KZT") return `${Math.round(rub * 5.2).toLocaleString("ru-RU")} ₸`;
if (activeCurrencyCode === "BYN") return `${Math.round(rub * 0.035).toLocaleString("ru-RU")} Br`;
return `${rub.toLocaleString("ru-RU")} ₽`;
}
function applyLiteModeUiState() {
if (document.body && document.body.classList) {
document.body.classList.toggle("lite-mode", isLiteMode);
}
const btn = document.getElementById("btnToggleLiteMode");
const icn = document.getElementById("lblLiteModeIcon");
const txt = document.getElementById("lblLiteModeText");
const banner = document.getElementById("divLiteModeActiveBanner");
const hdrPrm = document.getElementById("hdrParamCount");
if (icn) icn.textContent = isLiteMode ? "" : "";
if (txt) txt.textContent = isLiteMode ? "Включить Полную версию" : "Облегчённая версия";
if (btn) {
btn.className = isLiteMode
? "bg-emerald-400 hover:bg-emerald-300 text-slate-950 border border-emerald-200 text-xs font-extrabold px-3 py-1.5 rounded-lg shadow transition flex items-center gap-1.5 ring-2 ring-emerald-200"
: "bg-amber-400 hover:bg-amber-300 text-slate-950 border border-amber-300 text-xs font-extrabold px-3 py-1.5 rounded-lg shadow transition flex items-center gap-1.5";
}
if (banner && banner.classList) {
banner.classList.toggle("hidden", !isLiteMode);
}
if (hdrPrm) hdrPrm.textContent = isLiteMode ? "10 главных" : "62";
}
function toggleLiteMode(forceVal) {
isLiteMode = typeof forceVal === "boolean" ? forceVal : !isLiteMode;
forceFullCardInLiteMode = false;
try { localStorage.setItem("mon_db_lite_mode", isLiteMode ? "1" : "0"); } catch(e) {}
if (isLiteMode) {
const activeTabBtn = document.querySelector(".tab-btn.bg-blue-600");
const curTab = activeTabBtn ? activeTabBtn.dataset.tab : "catalog";
if (["panels_oem", "revisions", "brands_srv", "encyclopedia"].includes(curTab)) {
const catBtn = document.querySelector('.tab-btn[data-tab="catalog"]');
if (catBtn) catBtn.click();
}
}
applyLiteModeUiState();
renderCatalog();
renderFinder();
renderCompare();
renderReferenceSheets();
if (currentModalModelId) {
const mdlEl = document.getElementById("mdlDetail");
if (mdlEl && !mdlEl.classList.contains("hidden")) {
openModelModal(currentModalModelId);
}
}
showToast(isLiteMode
? "Включена Облегчённая версия (отображается только самая базовая информация на всех вкладках)"
: "Включена Полная Инженерная версия (все 62 параметра и лабораторные модули)");
}
let forceFullCardInLiteMode = false;
function isTrue10BitOrProximitySensor(r) {
const bp = String(r.bit_pwm || "").toLowerCase();
const osd = String(r.osd || "").toLowerCase();
const cm = String(r.comm || "").toLowerCase();
const isTrue10 = (bp.includes("10-bit") && !bp.includes("8-bit") && !bp.includes("frc")) || bp.includes("честные 10-bit") || bp.includes("true 10-bit");
const hasProx = osd.includes("proximity") || osd.includes("датчик приближения") || osd.includes("датчик присутствия") || cm.includes("proximity") || cm.includes("датчик присутствия");
return isTrue10 || hasProx;
}
function computeVesaCertificationsAudit(r) {
const pt = String(r.ptype || "").toUpperCase();
const isOled = pt.includes("OLED");
const zones = Number(r.zones) || 0;
const hdr = Number(r.hdr) || 0;
const sdr = Number(r.sdr_max) || 250;
const hz = Number(r.max_hz) || 60;
const hf = String(r.hdr_full || "");
const ports = String(r.ports || "").toUpperCase();
let hdrCert = "Без официального сертификата VESA DisplayHDR (базовый HDR10)";
let hdrExplain = "Экран принимает сигнал HDR10, но без локального затемнения FALD или самосветящихся пикселей OLED динамический диапазон ограничен статическим контрастом матрицы.";
if (isOled) {
if (hf.includes("True Black 500") || hf.includes("TrueBlack 500") || sdr >= 300) {
hdrCert = "VESA DisplayHDR True Black 500 (с пиком до " + hdr + " нит на 1.5–3% APL)";
hdrExplain = `Высший серийный сертификат настольных OLED 2025–2026 гг. (CTS 1.2): гарантирует ≥500 нит на 8% окне, ≥300 нит на 100% белом экране (${sdr} нит), ≥95% DCI-P3 и точку чёрного ≤0.0005 нит.`;
} else {
hdrCert = "VESA DisplayHDR True Black 400 (с режимом Peak " + hdr + " нит на 2% APL)";
hdrExplain = `Официальный сертификат OLED (CTS 1.2): гарантирует ≥400 нит на 8% окне, ≥250 нит на 100% окне, ≥95% DCI-P3 и чёрный ≤0.0005 нит (в 100 раз глубже DisplayHDR 1000).`;
}
} else if (zones >= 384 && hdr >= 1350) {
hdrCert = "VESA DisplayHDR 1400 (Высший класс Mini-LED FALD)";
hdrExplain = `Ковровая подсветка Mini-LED (${zones} зон) выдаёт пик ${hdr} нит и удерживает ≥900 нит на 100% окне без ABL с охватом ≥95% DCI-P3.`;
} else if (zones >= 180 && hdr >= 900) {
hdrCert = "VESA DisplayHDR 1000 (Полноценный аппаратный HDR Mini-LED)";
hdrExplain = `Многозонная подсветка FALD (${zones} зон) обеспечивает пик ${hdr} нит и глубокое затемнение тёмных участков сцены.`;
} else if (hdr >= 550) {
hdrCert = "VESA DisplayHDR 600 (Расширенный цветовой охват DCI-P3)";
hdrExplain = `Пиковая яркость ${hdr} нит и широкий цветовой охват DCI-P3 (${r.dci}%), но при малом числе зон затемнения (${zones || "Edge-LED"}) уступает многозонным Mini-LED и OLED.`;
} else if (hdr >= 380 || hf.includes("DisplayHDR 400")) {
hdrCert = "ℹ VESA DisplayHDR 400 (CTS 1.2: ≥90% DCI-P3, 8b+2b FRC и " + hdr + " нит)";
hdrExplain = "По обновлённому стандарту VESA CTS 1.2 требует ≥400 нит на 8% окне (≥320 нит длительно), ≥90% DCI-P3, сигнал 10-bit (8b+2b FRC) и контраст ≥1 300:1, но без FALD не даёт глубокого ночного HDR.";
}
let clearMrTier = "Не сертифицирован по ClearMR (ориентируйтесь на реальный замер GtG " + r.gtg80 + " мс)";
if (isOled) {
if (hz >= 480) clearMrTier = "VESA ClearMR 21000 (Рекордный класс чёткости в движении 2025–2026: 210× чётких пикселей к размытым!)";
else if (hz >= 320) clearMrTier = "VESA ClearMR 15000 / 18000 (Новые скоростные уровни VESA для 320–360 Гц OLED)";
else if (hz >= 240) clearMrTier = "VESA ClearMR 13000 (В 130 раз больше чётких пикселей, чем размытых, при 0% переразгона Overshoot)";
else clearMrTier = "VESA ClearMR 9000 / 10000 (Мгновенный отклик 0.1 мс без шлейфов)";
} else if (hz >= 360) {
clearMrTier = "Эквивалент VESA ClearMR 9000–11000 (Киберспортивная ЖК-панель " + hz + " Гц)";
} else if (hz >= 165) {
clearMrTier = "Класс VESA ClearMR 6000–8000 (Чёткое движение на " + hz + " Гц без артефактов короны)";
}
const isDualMode = String(r.hz || "").includes("/") || String(r.res || "").toLowerCase().includes("dual");
const adaptiveSyncStr = isDualMode
? `VESA AdaptiveSync v1.1a Dual-Mode (${r.hz} Гц — двойная валидация VRR в обоих разрешениях)`
: `VESA AdaptiveSync / ${r.vrr.split("(")[0].trim()} (диапазон синхронизации до ${hz} Гц)`;
const dpTierStr = ports.includes("UHBR20") || ports.includes("80 ГБИТ")
? "VESA DisplayPort 2.1a/2.1b UHBR20 (полные 80 Гбит/с — кабель DP80 / DP80LL без сжатия DSC!)"
: (ports.includes("UHBR13.5") || ports.includes("54 ГБИТ")
? "VESA DisplayPort 2.1 UHBR13.5 (54 Гбит/с — кабель DP54)"
: (ports.includes("DP 2.1") || ports.includes("UHBR10")
? "ℹ VESA DisplayPort 2.1 UHBR10 (40 Гбит/с — кабель DP40)"
: "Стандарт VESA DisplayPort 1.4 HBR3 (32.4 Гбит/с с поддержкой VESA DSC 1.2a)"));
return { hdrCert, hdrExplain, clearMrTier, adaptiveSyncStr, dpTierStr };
}
function buildVesaCertificationAuditCardHtml() { return ""; }
function computeOsScalingAndHidpiVramAudit(r) {
const geo = computePhysicalSizeAndRetina(r);
const ppi = geo.ppi || 109;
const resStr = String(r.res || "");
let pxW = 2560, pxH = 1440;
const mRes = resStr.match(/(\d{3,4})\s*[x×]\s*(\d{3,4})/i);
if (mRes) { pxW = Number(mRes[1]); pxH = Number(mRes[2]); }
else if (resStr.includes("4K")) { pxW = 3840; pxH = 2160; }
else if (resStr.includes("5K")) { pxW = 5120; pxH = 2880; }
else if (resStr.includes("FullHD") || resStr.includes("FHD")) { pxW = 1920; pxH = 1080; }
const winRecScale = ppi >= 200 ? 200 : (ppi >= 155 ? 150 : (ppi >= 130 ? 125 : 100));
const mmAt100 = Number(((16 / ppi) * 25.4 * 0.72).toFixed(2));
const mmAtRec = Number((mmAt100 * (winRecScale / 100)).toFixed(2));
const effW = Math.round(pxW / (winRecScale / 100));
const effH = Math.round(pxH / (winRecScale / 100));
let macTargetLogW = 2560, macTargetLogH = 1440, macFbW = 5120, macFbH = 2880, macNote = "";
if (pxW === 5120 && pxH === 2880) {
macTargetLogW = 2560; macTargetLogH = 1440; macFbW = 5120; macFbH = 2880;
macNote = "Нативный 5K Retina (2× целочисленный HiDPI без промежуточного даунскейлинга GPU — 0 МБ лишнего буфера VRAM и эталонная чёткость macOS!)";
} else if (pxW === 3840) {
macTargetLogW = 2560; macTargetLogH = Math.round(pxH * (2560 / 3840));
macFbW = 5120; macFbH = macTargetLogH * 2;
macNote = `При комфортном масштабе «Выглядит как ${macTargetLogW}×${macTargetLogH} HiDPI» macOS рендерит рабочий стол во внутреннем буфере ${macFbW}×${macFbH} (14.7 Мп) и сжимает его в 4K (~180–240 МБ видеопамяти VRAM). Совет: для 1:1 попиксельного рендера можно выбрать масштаб 1920×1080 HiDPI (200%).`;
} else if (pxW === 2560 || pxW === 3440) {
macTargetLogW = Math.round(pxW * 0.8); macTargetLogH = Math.round(pxH * 0.8);
macFbW = macTargetLogW * 2; macFbH = macTargetLogH * 2;
macNote = `Нативная плотность ${ppi} PPI (1× LoDPI). Чтобы включить чёткое Retina-сглаживание шрифтов на Mac (M1–M4), активируйте переключатель «HiDPI» в бесплатной утилите BetterDisplay (буфер ${macFbW}×${macFbH}, расход ~120 МБ VRAM).`;
} else {
macTargetLogW = pxW; macTargetLogH = pxH; macFbW = pxW; macFbH = pxH;
macNote = `Стандартный режим 1:1 (${pxW}×${pxH} при ${ppi} PPI).`;
}
return { ppi, pxW, pxH, winRecScale, mmAt100, mmAtRec, effW, effH, macNote };
}
function computeVesaMountAndArmTorqueAudit(r) {
const d = Number(r.diag) || 27;
const ergo = String(r.ergo || "");
const hm = String(r.h_mm || "");
const coat = String(r.coat || "");
const mdl = String(r.model || "");
const isCurved = coat.includes("1000R") || coat.includes("800R") || coat.includes("1500R") || coat.includes("1800R") || mdl.includes("Curved") || String(r.ptype || "").includes("Curved");
const isStrongCurve = coat.includes("1000R") || coat.includes("800R") || ergo.includes("1000R") || ergo.includes("800R");
let headWeightKg = d <= 18.5 ? 0.9 : (d <= 25 ? 3.2 : (d <= 28 ? 4.4 : (d <= 32.5 ? 6.1 : (d <= 35 ? 6.8 : (d <= 45 ? 9.8 : 13.5)))));
const wMatch = (hm + " " + ergo).match(/(\d+(?:\.\d+)?)\s*кг/i);
if (wMatch) {
const parsedW = Number(wMatch[1]);
headWeightKg = parsedW > 8 && d <= 32 ? Number((parsedW * 0.68).toFixed(1)) : parsedW;
}
const effectiveTorqueKg = Number((headWeightKg * (isStrongCurve ? 1.38 : (isCurved ? 1.18 : 1.0))).toFixed(1));
const vesaPattern = d >= 42 ? "VESA 200×200 / 300×300 мм" : (ergo.includes("75x75") || ergo.includes("75×75") ? "VESA 75×75 мм" : "VESA 100×100 мм");
const needsStandoffs = r.brand.includes("Samsung") || r.brand.includes("MSI") || r.brand.includes("Titan Army") || r.brand.includes("Xiaomi") || r.brand.includes("KTC") || r.brand.includes("AOC");
const standoffNote = needsStandoffs
? "Внимание: посадочная площадка VESA утоплена в нишу задней крышки! При монтаже широкой пластины кронштейна (115×115 мм) используйте комплектные металлические втулки-проставки (Standoff Screws M4) из коробки монитора."
: "Стандартная плоская площадка VESA (крепится штатными винтами M4×10 мм напрямую к пластине кронштейна).";
const armClass = effectiveTorqueKg <= 7.5
? `Стандартный настольный газлифт 2–9 кг (например, NB F80 / ONKRON G80 — запас по моменту наклона для ${effectiveTorqueKg} кг экв. нагрузки достаточен)`
: `Требуется УСИЛЕННЫЙ кронштейн Heavy-Duty 8–20 кг с мощным шарниром наклона Tilt (например, NB G40 /G60, ONKRON G100/G200 или Ergotron HX — обычные кронштейны до 9 кг будут «клевать носом» под экв. моментом ${effectiveTorqueKg} кг!)`;
return { headWeightKg, effectiveTorqueKg, vesaPattern, standoffNote, armClass };
}
function buildTop3CompetitorsInBudgetCardHtml(r) {
const price = Number(r.hand) || Number(r.rub) || 25000;
const d = Number(r.diag) || 27;
const cands = DB.catalog.filter(x => {
if (x.id === r.id) return false;
if (String(x.tier || "").startsWith("E") || String(x.tier || "").startsWith("F") || String(x.tier || "").startsWith("D")) return false;
const xp = Number(x.hand) || Number(x.rub) || 25000;
if (Math.abs(xp - price) > Math.max(4500, price * 0.22)) return false;
if (Math.abs((Number(x.diag) || 27) - d) > 5.0) return false;
return true;
}).sort((a, b) => {
const ta = tierRankValue(a.tier), tb = tierRankValue(b.tier);
if (ta !== tb) return ta - tb;
return Math.abs((a.hand || a.rub) - price) - Math.abs((b.hand || b.rub) - price);
}).slice(0, 3);
if (!cands.length) return "";
const itemsHtml = cands.map(c => {
const diffRub = (c.hand || c.rub) - price;
const diffLbl = diffRub === 0 ? "та же цена" : (diffRub > 0 ? `+${diffRub.toLocaleString("ru-RU")} ₽` : `${diffRub.toLocaleString("ru-RU")} ₽`);
return `<div class="bg-white dark:bg-slate-900 p-2.5 rounded-xl border border-emerald-300 dark:border-emerald-700 flex flex-col justify-between gap-1.5 text-[11px]">
<div>
<div class="flex items-center justify-between gap-1">
<span class="winui-tier-badge ${c.tier.startsWith('S')?'winui-tier-s':c.tier.startsWith('A')?'winui-tier-a':c.tier.startsWith('B')?'winui-tier-b':'winui-tier-low'} text-[10px]">Тир ${c.tier.split(" ")[0]}</span>
<span class="font-extrabold text-emerald-800 dark:text-emerald-300">${formatCurrencyAmount(c.hand, c.usd, c.cny)} <span class="font-normal text-[10px] text-slate-500">(${diffLbl})</span></span>
</div>
<button type="button" data-alt-mdl="${c.id}" class="alt-mdl-btn font-extrabold text-blue-700 dark:text-blue-400 hover:underline text-left mt-1 block">${c.brand} — ${c.model}</button>
<div class="text-slate-600 dark:text-slate-300 mt-0.5">${c.diag}" ${c.res} • <strong>${c.hz} Гц</strong> • ${c.ptype} (SDR ${c.sdr_max} / HDR ${c.hdr} нит)</div>
</div>
<div class="flex items-center justify-between gap-1 pt-1 border-t border-slate-100 dark:border-slate-800">
<span class="text-[10px] text-slate-500 truncate">${c.has_spk ? "Колонки" : "Без колонок"} • ${c.has_kvm ? "KVM" : ""}</span>
<button type="button" data-alt-mdl="${c.id}" class="alt-mdl-btn bg-emerald-600 hover:bg-emerald-500 text-white font-bold px-2 py-0.5 rounded text-[10px] whitespace-nowrap">Сравнить →</button>
</div>
</div>`;
}).join("");
return `<div class="top-competitors-card p-3 rounded-xl space-y-2 shadow-sm">
<div class="top-competitors-title font-bold text-xs">Топ-3 прямых конкурента в том же бюджете и диагонали (кликните для мгновенного перехода):</div>
<div class="grid grid-cols-1 md:grid-cols-3 gap-2">${itemsHtml}</div>
</div>`;
}
function renderSubpixelSvgBadge(subpType) {
if (subpType === "RGB-STRIPE" || subpType === "IJP-RGB") {
return `<svg width="68" height="26" viewBox="0 0 68 26" class="rounded border border-slate-300 bg-slate-950 shrink-0" title="Классическая прямая вертикальная полоса True RGB-Stripe (0% цветной бахромы шрифтов)">
<rect x="4" y="3" width="16" height="20" rx="2" fill="#ef4444"/><text x="12" y="16" font-size="9" font-weight="bold" fill="#fff" text-anchor="middle">R</text>
<rect x="24" y="3" width="16" height="20" rx="2" fill="#22c55e"/><text x="32" y="16" font-size="9" font-weight="bold" fill="#052e16" text-anchor="middle">G</text>
<rect x="44" y="3" width="16" height="20" rx="2" fill="#3b82f6"/><text x="52" y="16" font-size="9" font-weight="bold" fill="#fff" text-anchor="middle">B</text>
</svg>`;
}
if (subpType === "V-STRIPE") {
return `<svg width="68" height="26" viewBox="0 0 68 26" class="rounded border border-fuchsia-400 bg-slate-950 shrink-0" title="QD-OLED Gen 5 Penta-Tandem V-Stripe: вертикальные полосы R-G-B без треугольной бахромы!">
<rect x="4" y="2" width="16" height="22" rx="3" fill="#f43f5e"/><text x="12" y="16" font-size="8.5" font-weight="bold" fill="#fff" text-anchor="middle">R</text>
<rect x="24" y="2" width="16" height="22" rx="3" fill="#10b981"/><text x="32" y="16" font-size="8.5" font-weight="bold" fill="#022c22" text-anchor="middle">G</text>
<rect x="44" y="2" width="16" height="22" rx="3" fill="#38bdf8"/><text x="52" y="16" font-size="8.5" font-weight="bold" fill="#082f49" text-anchor="middle">B</text>
</svg>`;
}
if (subpType === "RGWB") {
return `<svg width="68" height="26" viewBox="0 0 68 26" class="rounded border border-indigo-300 bg-slate-950 shrink-0" title="Раскладка RGWB (WOLED Gen 3 & Gen 4 Primary RGB Tandem — чёткий текст и 335 нит SDR)">
<rect x="3" y="3" width="13" height="20" rx="1.5" fill="#ef4444"/><text x="9.5" y="16" font-size="8" font-weight="bold" fill="#fff" text-anchor="middle">R</text>
<rect x="19" y="3" width="13" height="20" rx="1.5" fill="#22c55e"/><text x="25.5" y="16" font-size="8" font-weight="bold" fill="#052e16" text-anchor="middle">G</text>
<rect x="35" y="3" width="13" height="20" rx="1.5" fill="#f8fafc"/><text x="41.5" y="16" font-size="8" font-weight="bold" fill="#0f172a" text-anchor="middle">W</text>
<rect x="51" y="3" width="13" height="20" rx="1.5" fill="#3b82f6"/><text x="57.5" y="16" font-size="8" font-weight="bold" fill="#fff" text-anchor="middle">B</text>
</svg>`;
}
if (subpType === "RWBG") {
return `<svg width="68" height="26" viewBox="0 0 68 26" class="rounded border border-slate-500 bg-slate-950 shrink-0" title="Старая раскладка RWBG (WOLED Gen 1-2 — заметные ореолы шрифтов)">
<rect x="3" y="3" width="13" height="20" rx="1.5" fill="#ef4444"/><text x="9.5" y="16" font-size="8" font-weight="bold" fill="#fff" text-anchor="middle">R</text>
<rect x="19" y="3" width="13" height="20" rx="1.5" fill="#f8fafc"/><text x="25.5" y="16" font-size="8" font-weight="bold" fill="#0f172a" text-anchor="middle">W</text>
<rect x="35" y="3" width="13" height="20" rx="1.5" fill="#3b82f6"/><text x="41.5" y="16" font-size="8" font-weight="bold" fill="#fff" text-anchor="middle">B</text>
<rect x="51" y="3" width="13" height="20" rx="1.5" fill="#22c55e"/><text x="57.5" y="16" font-size="8" font-weight="bold" fill="#052e16" text-anchor="middle">G</text>
</svg>`;
}
return `<svg width="68" height="26" viewBox="0 0 68 26" class="rounded border border-purple-400 bg-slate-950 shrink-0" title="Треугольная раскладка Triangular RGB (QD-OLED Gen 1–4)">
<rect x="22" y="2" width="24" height="10" rx="2" fill="#22c55e"/><text x="34" y="10" font-size="7.5" font-weight="bold" fill="#052e16" text-anchor="middle">G</text>
<rect x="8" y="14" width="22" height="10" rx="2" fill="#ef4444"/><text x="19" y="22" font-size="7.5" font-weight="bold" fill="#fff" text-anchor="middle">R</text>
<rect x="38" y="14" width="22" height="10" rx="2" fill="#3b82f6"/><text x="49" y="22" font-size="7.5" font-weight="bold" fill="#fff" text-anchor="middle">B</text>
</svg>`;
}
function renderVisualOledMiniledInfographic() {
const box = document.getElementById("divVisualOledMiniledInfographic");
if (!box) return;
const oledGens = DB.ref_sheets.guide_part2 || [];
const mledGens = DB.ref_sheets.miniled_gens || [];
const vesaCerts = DB.ref_sheets.vesa_certs || [];
const oledCardsHtml = oledGens.map(g => {
const isWoled = g.gen.startsWith("WOLED");
const isQd = g.gen.startsWith("QD-OLED");
const isIjp = g.gen.startsWith("IJP");
const borderCls = isIjp ? "border-emerald-400 bg-emerald-50/40 dark:bg-slate-900" : (isWoled ? "border-indigo-300 bg-indigo-50/40 dark:bg-slate-900" : "border-fuchsia-300 bg-fuchsia-50/40 dark:bg-slate-900");
const sdrW = Math.min(100, Math.round(((g.sdr_num || 250) / 450) * 100));
const hdrW = Math.min(100, Math.round(((g.hdr_num || 1000) / 2400) * 100));
return `<div class="rounded-2xl border-2 ${borderCls} p-3.5 shadow-sm flex flex-col justify-between space-y-2.5 text-xs">
<div class="space-y-2">
<div class="flex items-start justify-between gap-2">
<div>
<span class="inline-block font-extrabold text-slate-900 dark:text-white text-xs">${g.gen}</span>
<div class="text-[11px] font-bold text-indigo-700 dark:text-indigo-300 mt-0.5">${g.years} • <span class="bg-amber-100 text-amber-950 px-1.5 py-0.5 rounded">${g.vesa_badge || "VESA True Black"}</span></div>
</div>
${renderSubpixelSvgBadge(g.subp_type || "RGWB")}
</div>
<div class="grid grid-cols-2 gap-2 bg-white/90 dark:bg-slate-800 p-2 rounded-xl border border-slate-200 dark:border-slate-700 text-[11px]">
<div>
<div class="flex justify-between font-bold"><span>SDR 100%:</span><span>${g.sdr_num || 250} нит</span></div>
<div class="w-full h-2 bg-slate-200 rounded-full overflow-hidden mt-1"><div class="h-full bg-amber-500 rounded-full" style="width:${sdrW}%"></div></div>
</div>
<div>
<div class="flex justify-between font-bold"><span>HDR Пик:</span><span>${g.hdr_num || 1000} нит</span></div>
<div class="w-full h-2 bg-slate-200 rounded-full overflow-hidden mt-1"><div class="h-full bg-rose-500 rounded-full" style="width:${hdrW}%"></div></div>
</div>
</div>
<div class="text-slate-700 dark:text-slate-300 text-[11px]"><strong>Стек и субпиксель:</strong> ${g.stack}</div>
<div class="text-slate-700 dark:text-slate-300 text-[11px]"><strong>Покрытие (${g.hardness || "3H"}):</strong> ${g.coat}</div>
</div>
<div class="pt-2 border-t border-slate-200/70 dark:border-slate-700 flex flex-wrap items-center justify-between gap-1 text-[11px]">
<div class="text-slate-600 dark:text-slate-400"><strong>Модели:</strong> ${linkifyMonitorListText(g.models)}</div>
<a href="${g.url}" target="_blank" rel="noopener" class="text-blue-700 dark:text-blue-400 font-extrabold hover:underline whitespace-nowrap">Источник →</a>
</div>
</div>`;
}).join("");
const mledCardsHtml = mledGens.map(m => {
const hdrW = Math.min(100, Math.round(((m.hdr_num || 1000) / 2200) * 100));
return `<div class="rounded-2xl border-2 border-amber-300 bg-amber-50/40 dark:bg-slate-900 p-3.5 shadow-sm flex flex-col justify-between space-y-2 text-xs">
<div class="space-y-1.5">
<div class="flex items-center justify-between gap-2">
<span class="font-extrabold text-amber-950 dark:text-amber-300 text-xs">${m.gen}</span>
<span class="bg-amber-200 text-amber-950 font-extrabold px-2 py-0.5 rounded text-[10px] whitespace-nowrap">${m.years}</span>
</div>
<div class="bg-white/90 dark:bg-slate-800 p-2 rounded-xl border border-amber-200 dark:border-slate-700 text-[11px]">
<div class="flex justify-between font-bold"><span>Зон / Кластеров: ${m.zones_num}</span><span>Пик HDR: до ${m.hdr_num} нит (${m.vesa_cert.split("+")[0]})</span></div>
<div class="w-full h-2 bg-slate-200 rounded-full overflow-hidden mt-1"><div class="h-full winui-hdr-bar rounded-full" style="width:${hdrW}%"></div></div>
</div>
<div class="text-slate-700 dark:text-slate-300 text-[11px]"><strong>Архитектура:</strong> ${m.zones_arch}</div>
<div class="text-slate-700 dark:text-slate-300 text-[11px]"><strong>Яркость и ореолы:</strong> ${m.lum_cr}</div>
</div>
<div class="pt-1.5 border-t border-amber-200/70 dark:border-slate-700 flex flex-wrap items-center justify-between gap-1 text-[11px]">
<div class="text-slate-600 dark:text-slate-400"><strong>Модели:</strong> ${linkifyMonitorListText(m.models)}</div>
<a href="${m.url}" target="_blank" rel="noopener" class="text-blue-700 dark:text-blue-400 font-extrabold hover:underline">Источник →</a>
</div>
</div>`;
}).join("");
const vesaRowsHtml = vesaCerts.map(v => `<tr class="hover:bg-slate-50 dark:hover:bg-slate-800/60 align-top">
<td class="p-2.5 font-extrabold text-indigo-950 dark:text-indigo-300 bg-indigo-50/50 dark:bg-slate-800 whitespace-nowrap">${v.std}</td>
<td class="p-2.5 font-semibold">${v.tech}</td>
<td class="p-2.5">${v.req}</td>
<td class="p-2.5 text-emerald-950 dark:text-emerald-300 font-medium">${v.verdict}</td>
<td class="p-2.5 whitespace-nowrap"><a href="${v.url}" target="_blank" rel="noopener" class="text-blue-600 font-bold hover:underline">Стандарт VESA</a></td>
</tr>`).join("");
box.innerHTML = `
<div class="bg-white dark:bg-slate-900 rounded-2xl border-2 border-indigo-300 dark:border-indigo-700 p-4 shadow-sm space-y-3">
<div class="flex flex-wrap items-center justify-between gap-2">
<h3 class="text-sm font-extrabold text-indigo-950 dark:text-indigo-300">Визуальная карта всех 14 поколений OLED (2022–2027: WOLED Gen 1–4.5 Tandem 2.0, QD-OLED Gen 1–5 Penta-Tandem V-Stripe, IJP RGB OLED & PHOLED) со схемами субпикселей:</h3>
<span class="bg-indigo-100 text-indigo-900 font-bold px-2.5 py-0.5 rounded text-[11px]">Наглядное сравнение субпикселей, яркости SDR/HDR и твёрдости 2H/3H/9H</span>
</div>
<div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">${oledCardsHtml}</div>
</div>
<div class="bg-white dark:bg-slate-900 rounded-2xl border-2 border-amber-400 dark:border-amber-600 p-4 shadow-sm space-y-3">
<div class="flex flex-wrap items-center justify-between gap-2">
<h3 class="text-sm font-extrabold text-amber-950 dark:text-amber-300">Визуальная карта эволюции 6 поколений Mini-LED (2021–2027: от 384 зон до 9216 зон, плёнки S-TW и трёхцветного Tri-Color RGB Mini-LED):</h3>
<span class="bg-amber-100 text-amber-950 font-bold px-2.5 py-0.5 rounded text-[11px]">0% риска выгорания • Пик до 2200 нит • 100% BT.2020 на RGB Mini-LED</span>
</div>
<div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">${mledCardsHtml}</div>
</div>
<div class="bg-white dark:bg-slate-900 rounded-2xl border-2 border-emerald-400 dark:border-emerald-700 p-4 shadow-sm space-y-3">
<div class="flex flex-wrap items-center justify-between gap-2">
<h3 class="text-sm font-extrabold text-emerald-950 dark:text-emerald-300">Официальный справочник и расшифровка сертификатов VESA (2025–2026: DisplayHDR 400–1400, True Black 400–1400, ClearMR 3000–21000, AdaptiveSync 1.1a Dual-Mode & DP 2.1b DP80LL):</h3>
<span class="bg-emerald-100 text-emerald-950 font-bold px-2.5 py-0.5 rounded text-[11px]">Почему True Black 400/500 на OLED круче маркетингового HDR1000</span>
</div>
<div class="overflow-x-auto custom-scroll">
<table class="w-full text-left border-collapse text-xs border border-slate-200 dark:border-slate-700">
<thead>
<tr class="bg-slate-800 text-white">
<th class="p-2.5">Официальный стандарт VESA</th>
<th class="p-2.5">Для каких матриц применяется</th>
<th class="p-2.5">Строгие лабораторные нормативы VESA (10% / 100% APL, Чёрный, Охват)</th>
<th class="p-2.5">Что это значит на практике для покупателя</th>
<th class="p-2.5">Реестр</th>
</tr>
</thead>
<tbody class="divide-y divide-slate-200 dark:divide-slate-700">${vesaRowsHtml}</tbody>
</table>
</div>
</div>
`;
}
let isCatalogGridView = false;
let wizardState = { goal: "universal", budget: "35000", size: "27" };
function renderQuick30SecWizard() {
const box = document.getElementById("divQuick30SecWizard");
if (!box) return;
const maxRub = Number(wizardState.budget) || 35000;
const g = wizardState.goal;
const sz = wizardState.size;
const cands = DB.catalog.filter(r => {
if (String(r.tier || "").startsWith("E")) return false;
if (r.hand > maxRub) return false;
const d = Number(r.diag) || 27;
if (sz === "24" && (d < 23 || d > 25.5)) return false;
if (sz === "27" && (d < 26 || d > 28.5)) return false;
if (sz === "32" && (d < 31 || d > 33)) return false;
if (sz === "34" && d < 33.5) return false;
const pt = String(r.ptype || "").toUpperCase();
const res = String(r.res || "").toUpperCase();
const hz = Number(r.max_hz) || 60;
if (g === "esports" && hz < 240) return false;
if (g === "aaa_hdr" && !(pt.includes("OLED") || pt.includes("MINI-LED") || r.zones >= 180 || r.cr >= 2500)) return false;
if (g === "office_code" && (hz < 100 || (pt.includes("OLED") && !res.includes("4K") && !String(r.subp || "").includes("Stripe")))) return false;
if (g === "mac_creator" && (r.dci < 95 || (!res.includes("4K") && !res.includes("5K") && !res.includes("QHD")))) return false;
return true;
}).sort((a, b) => {
const ta = tierRankValue(a.tier), tb = tierRankValue(b.tier);
if (ta !== tb) return ta - tb;
const ra = computeSixAxisRadarScores(a).avgScore;
const rb = computeSixAxisRadarScores(b).avgScore;
return rb - ra;
}).slice(0, 3);
const cardsHtml = cands.length ? cands.map((c, idx) => {
const priceStr = formatCurrencyAmount(c.hand, c.usd, c.cny);
return `<div class="bg-white dark:bg-slate-900 border-2 border-emerald-400/70 rounded-xl p-3 shadow-sm flex flex-col justify-between space-y-2">
<div>
<div class="flex items-center justify-between gap-1">
<span class="winui-tier-badge ${c.tier.startsWith('S')?'winui-tier-s':'winui-tier-a'} text-[11px]">Топ-#${idx + 1} • Тир ${c.tier.split(" ")[0]}</span>
<span class="font-extrabold text-emerald-700 dark:text-emerald-300 text-sm">${priceStr}</span>
</div>
<button type="button" data-wiz-mdl="${c.id}" class="wiz-open-mdl font-extrabold text-blue-700 dark:text-blue-400 hover:underline text-left text-sm mt-1 block">${c.brand} — ${c.model}</button>
<div class="text-slate-700 dark:text-slate-300 text-[11px] mt-0.5"><strong>${c.diag}" ${c.res} • ${c.hz} Гц</strong> • ${c.ptype} (${c.pmodel})</div>
<div class="text-slate-600 dark:text-slate-400 text-[11px] mt-1">${c.comm}</div>
</div>
<div class="pt-1.5 border-t border-slate-100 dark:border-slate-800 flex flex-wrap items-center justify-between gap-1">
<div>${renderStoreBadges(c.stores, c.brand, c.model)}</div>
<button type="button" data-wiz-mdl="${c.id}" class="wiz-open-mdl winui-store-btn" style="margin:0!important;padding:4px 10px!important;"><svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="4" width="18" height="14" rx="2"/><line x1="8" y1="21" x2="16" y2="21"/><line x1="12" y1="18" x2="12" y2="21"/></svg><span>Открыть карточку</span></button>
</div>
</div>`;
}).join("") : `<div class="col-span-3 text-center text-slate-600 py-3">В этом бюджете и диагонали нет точных совпадений — попробуйте поднять бюджет на 1 шаг или выбрать «Любая диагональ».</div>`;
const _wizWasOpen = Boolean(document.getElementById("dtlExpressWizard") && document.getElementById("dtlExpressWizard").open);
box.innerHTML = `<details id="dtlExpressWizard" class="w15-panel" ${_wizWasOpen ? "open" : ""}>
<summary><span class="inline-flex items-center gap-1.5"><svg class="winui-mini-ico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><polyline points="12 7 12 12 15 15"/></svg><span>Экспресс-подбор за 30 секунд (Топ-3 из ${DB.catalog.length.toLocaleString("ru-RU")} моделей)</span><span class="text-[11px] font-semibold opacity-75">Раскрыть / свернуть </span></summary>
<div class="mt-2.5 space-y-3 text-xs">
<div class="grid grid-cols-1 md:grid-cols-3 gap-2.5">
<div>
<label class="block font-bold text-slate-700 dark:text-slate-300 mb-1">1. Для чего в первую очередь берёте монитор?</label>
<select id="selWizGoal" class="w-full border border-emerald-400 rounded-lg px-2.5 py-1.5 bg-white dark:bg-slate-800 font-bold text-slate-900 dark:text-white">
<option value="universal" ${g === "universal" ? "selected" : ""}>+Универсал: Игры + Работа + Кино (50/50)</option>
<option value="esports" ${g === "esports" ? "selected" : ""}>Киберспорт и шутеры (CS2, Valorant, 240–750 Гц)</option>
<option value="aaa_hdr" ${g === "aaa_hdr" ? "selected" : ""}>Сюжетные ААА-игры и Кино в HDR (OLED / Mini-LED)</option>
<option value="office_code" ${g === "office_code" ? "selected" : ""}>Работа с текстом, кодом и таблицами (Защита глаз)</option>
<option value="mac_creator" ${g === "mac_creator" ? "selected" : ""}>Дизайн, Фото/Видео и подключение к MacBook</option>
</select>
</div>
<div>
<label class="block font-bold text-slate-700 dark:text-slate-300 mb-1">2. Ваш максимальный бюджет («на руки» с пошлиной):</label>
<select id="selWizBudget" class="w-full border border-emerald-400 rounded-lg px-2.5 py-1.5 bg-white dark:bg-slate-800 font-bold text-slate-900 dark:text-white">
<option value="15000" ${wizardState.budget === "15000" ? "selected" : ""}>До 15 000 ₽ (Бюджетный хит)</option>
<option value="25000" ${wizardState.budget === "25000" ? "selected" : ""}>До 25 000 ₽ (Народный оптимум 2K)</option>
<option value="35000" ${wizardState.budget === "35000" ? "selected" : ""}>До 35 000 ₽ (2K Mini-LED и 240–320 Гц)</option>
<option value="55000" ${wizardState.budget === "55000" ? "selected" : ""}>До 55 000 ₽ (4K Mini-LED и доступный OLED)</option>
<option value="85000" ${wizardState.budget === "85000" ? "selected" : ""}>До 85 000 ₽ (Премиум OLED 240–540 Гц и 5K)</option>
<option value="500000" ${wizardState.budget === "500000" ? "selected" : ""}>Без ограничений (Абсолютные флагманы)</option>
</select>
</div>
<div>
<label class="block font-bold text-slate-700 dark:text-slate-300 mb-1">3. Предпочтительный размер экрана (диагональ):</label>
<select id="selWizSize" class="w-full border border-emerald-400 rounded-lg px-2.5 py-1.5 bg-white dark:bg-slate-800 font-bold text-slate-900 dark:text-white">
<option value="27" ${sz === "27" ? "selected" : ""}>27 дюймов (Универсальный золотой стандарт)</option>
<option value="24" ${sz === "24" ? "selected" : ""}>24–25 дюймов (Компактный стол / Киберспорт)</option>
<option value="32" ${sz === "32" ? "selected" : ""}>32 дюйма (Крупный экран 4K / Полное погружение)</option>
<option value="34" ${sz === "34" ? "selected" : ""}>34+ дюйма (Ультраширокий 21:9 / 32:9)</option>
<option value="any" ${sz === "any" ? "selected" : ""}>Любая диагональ (Показать лучшие по качеству)</option>
</select>
</div>
</div>
<div class="grid grid-cols-1 md:grid-cols-3 gap-2.5">${cardsHtml}</div>
</div></details>`;
const sG = document.getElementById("selWizGoal");
const sB = document.getElementById("selWizBudget");
const sS = document.getElementById("selWizSize");
if (sG) sG.addEventListener("change", e => { wizardState.goal = e.target.value; renderQuick30SecWizard(); });
if (sB) sB.addEventListener("change", e => { wizardState.budget = e.target.value; renderQuick30SecWizard(); });
if (sS) sS.addEventListener("change", e => { wizardState.size = e.target.value; renderQuick30SecWizard(); });
box.querySelectorAll(".wiz-open-mdl").forEach(btn => {
btn.addEventListener("click", () => openModelModal(Number(btn.dataset.wizMdl)));
});
}
function isGoodSpeakersMonitor(r) {
if (!r.has_spk) return false;
const s = String(r.spk || "").toLowerCase();
return s.includes("2×5") || s.includes("2x5") || s.includes("2×6") || s.includes("2x6") || s.includes("2×8") || s.includes("2x8") || s.includes("2×10") || s.includes("2.1") || s.includes("сабвуфер") || s.includes("саундбар") || s.includes("4×") || s.includes("6 динамик") || s.includes("spatial") || s.includes("poly") || s.includes("20 вт") || s.includes("15 вт");
}
function computeVerticalLaptopStackAudit(r) {
const d = Number(r.diag) || 27;
const hStr = String(r.h_mm || "");
const isPortable = d <= 18.6;
const hMatch = hStr.match(/(\d{2,3})\s*мм/);
const liftMm = hMatch ? Number(hMatch[1]) : 110;
const laptop14TopCm = 22.5;
const laptop16TopCm = 25.5;
const stockMaxBottomCm = liftMm >= 130 ? 18.5 : (liftMm >= 100 ? 15.0 : 9.5);
const stackVerdict = isPortable
? "Идеальный формат для размещения НАД экраном ноутбука 14″–16″ (Stacked Laptop Setup): с высокой раскладной подставкой (до 45–47.5 см) или магнитным держателем становится ровно над веб-камерой ноутбука без нагрузки на шею!"
: (d <= 27.5
? `На штатной ножке нижняя рамка поднимается максимум до ~${stockMaxBottomCm} см над столом (тогда как верхний край раскрытого 14″/16″ ноутбука находится на высоте ${laptop14TopCm}–${laptop16TopCm} см). Чтобы поставить ноутбук прямо ПОД монитор без перекрытия экрана, используйте настольный кронштейн VESA на высокой штанге (Tall Pole ≥40–45 см) или сдвиньте ноутбук чуть вперёд на плоской базе!`
: `Крупная матрица ${d}″: при установке строго над ноутбуком верхний край уйдёт выше 62 см от стола (риск запрокидывания головы >15°). Эргономичнее разместить ноутбук сбоку на подставке на уровне глаз (Side-by-Side) либо наклонить верхний монитор вниз на -10°..-12° на кронштейне VESA.`);
const tiltRecommendation = "Оптимальный угол наклона верхнего экрана в связке с ноутбуком: -8°..-12° вниз к глазам (чтобы взгляд падал перпендикулярно плоскости матрицы без углового Glow)";
return { isPortable, liftMm, stockMaxBottomCm, laptop14TopCm, laptop16TopCm, stackVerdict, tiltRecommendation };
}
function computeUsbCLaneBandwidthSplitAudit(r) {
const p = String(r.ports || "");
const pUp = p.toUpperCase();
const hasTb = pUp.includes("THUNDERBOLT");
const hasUsbC = pUp.includes("USB-C") || pUp.includes("TYPE-C") || hasTb;
if (!hasUsbC) {
return {
hasUsbC: false,
modeTitle: "Подключение по выделенным линиям DisplayPort / HDMI (без мультиплексора USB-C)",
explanation: "Все 4 высокоскоростные линии кабеля DisplayPort / HDMI целиком отданы под видеосигнал — скорость USB-хаба (через отдельный кабель USB-B) никогда не урезает герцовку или битность экрана!",
osdFix: "Не требуется (4 линии видео выделены аппаратно)"
};
}
if (hasTb) {
return {
hasUsbC: true,
modeTitle: "Контроллер Thunderbolt 4 / 5 (40–120 Гбит/с): полная герцовка 10-bit И быстрый USB 3.2 10 Гбит/с одновременно!",
explanation: "В отличие от обычного USB-C DP Alt Mode, туннелирование Thunderbolt передаёт несжатый поток DisplayPort и скоростные данные USB 3.2 / Ethernet по одному кабелю без урезания частоты обновления до 60 Гц!",
osdFix: "Работает на максимальной частоте и с быстрым хабом из коробки без переключения в OSD"
};
}
return {
hasUsbC: true,
modeTitle: "Классическая дилемма мультиплексора USB-C (DP Alt Mode): «4 линии DP + USB 2.0» vs «2 линии DP + USB 3.2»",
explanation: "В физическом разъёме USB Type-C всего 4 высокоскоростные дифференциальные пары. Если в меню монитора включён режим быстрого хаба «USB 3.2 (5Gbps)», под видео остаётся только 2 линии DP (половина пропускной способности — частота 4K/2K может упасть до 60–100 Гц или 8-bit!).",
osdFix: "Рецепт полной герцовки по 1 кабелю USB-C: откройте OSD монитора → раздел USB / Type-C Setting → переключите с «USB 3.2 / High Data Speed» на «USB 2.0 / High Resolution (4-Lane DP)» — монитор мгновенно выдаст полные 144–240 Гц 10-bit (а мышь и клавиатура в хабе продолжат отлично работать по USB 2.0)!"
};
}
function computePetChildSurfaceHardnessAudit(r) {
const coat = String(r.coat || "");
const pt = String(r.ptype || "").toUpperCase();
const mdl = String(r.model || "");
const isGlass = coat.toLowerCase().includes("стекло") || coat.toLowerCase().includes("gorilla") || mdl.includes("Studio Display") || mdl.includes("Kuycon");
const is3hQdOled = pt.includes("QD-OLED") && (coat.includes("3H") || coat.includes("BlackShield") || coat.includes("DarkArmor") || coat.includes("ObsidianShield") || coat.includes("Glare Free") || Number(r.year) >= 2026);
const is2hQdOled = pt.includes("QD-OLED") && !is3hQdOled;
const hardnessRating = isGlass
? "Закалённое оптическое стекло 6H–9H (Gorilla Glass / Laminated Glass): максимальная защита от когтей домашних животных, детских пальцев и сухой протирки!"
: (is3hQdOled
? "Твёрдое покрытие 3H (новое поколение QuantumBlack — BlackShield™ / DarkArmor™ / Glare Free): в 2.5 раза устойчивее к микроцарапинам от когтей кошек и салфеток, чем старые QD-OLED Gen 1–3!"
: (is2hQdOled
? "Мягкая полимерная плёнка 2H (классический полуглянец QD-OLED Gen 1–3): легко царапается когтями кошек, жёсткими бумажными салфетками и ногтями — протирать строго без нажима мягкой микрофиброй!"
: "Классический твёрдый поляризатор 3H (Hard Coating 3H): устойчив к повседневной сухой и влажной уборке микрофиброй и случайным касаниям"));
const stabilityTip = "Для защиты от опрокидывания монитора домашними животными (кошками) или детьми: наиболее безопасна установка на настольный кронштейн со струбциной VESA 100×100 либо придвинутая к стене тяжёлая плоская металлическая база.";
return { isGlass, is2hQdOled, hardnessRating, stabilityTip };
}
const LAB_FULLSCREEN_PATTERNS = [
{ name: "1/12. Чистый Чёрный (RGB 0,0,0)", bg: "#000000", fg: "#ffffff", hint: "Проверьте отсутствие засветов по краям (Backlight Bleed) в темноте и постоянно горящих ярких пикселей (Stuck Pixels)" },
{ name: "2/12. Чистый Белый (RGB 255,255,255)", bg: "#ffffff", fg: "#0f172a", hint: "Проверьте отсутствие чёрных точек (Dead Pixels), грязных пятен (DSE) и розово-зелёного тинта слева/справа" },
{ name: "3/12. Чистый Красный (RGB 255,0,0)", bg: "#ff0000", fg: "#ffffff", hint: "Проверка работы всех красных субпикселей (R) — ищите тёмные или сине-зелёные точки" },
{ name: "4/12. Чистый Зелёный (RGB 0,255,0)", bg: "#00ff00", fg: "#0f172a", hint: "Проверка работы всех зелёных субпикселей (G) — самый чувствительный для глаза канал" },
{ name: "5/12. Чистый Синий (RGB 0,0,255)", bg: "#0000ff", fg: "#ffffff", hint: "Проверка работы всех синих субпикселей (B)" },
{ name: "6/12. Голубой Cyan (G + B)", bg: "#00ffff", fg: "#0f172a", hint: "Проверка парного свечения зелёного и синего субпикселей" },
{ name: "7/12. Пурпурный Magenta (R + B)", bg: "#ff00ff", fg: "#ffffff", hint: "Проверка парного свечения красного и синего субпикселей" },
{ name: "8/12. Жёлтый Yellow (R + G)", bg: "#ffff00", fg: "#0f172a", hint: "Проверка парного свечения красного и зелёного субпикселей" },
{ name: "9/12. 5% Тёмно-серый (RGB 13,13,13 — Главный тест OLED Banding!)", bg: "#0d0d0d", fg: "#e2e8f0", hint: "Главный тест однородности OLED и VA в тенях: оцените отсутствие резких вертикальных полос (Vertical Banding)" },
{ name: "10/12. 15% Тёмно-серый (RGB 38,38,38)", bg: "#262626", fg: "#f8fafc", hint: "Проверка однородности тёмных полутонов в рабочих приложениях с тёмной темой" },
{ name: "11/12. 50% Средне-серый (RGB 128,128,128 — Тест DSE)", bg: "#808080", fg: "#ffffff", hint: "Проверка эффекта «грязного экрана» (Dirty Screen Effect) и виньетирования по углам" },
{ name: "12/12. 75% Светло-серый (RGB 192,192,192)", bg: "#c0c0c0", fg: "#0f172a", hint: "Проверка цветовой температуры и отсутствия жёлтых/розовых пятен на светлом фоне" }
];
let currentFsPatternIdx = 0;
let isLabActive = false;
let labMeasuredHz = 60;
let labFrameSkipIdx = 0;
let labFaldMouseX = 480, labFaldMouseY = 140, labFaldAutoAngle = 0, labFaldHover = false;
let reactionState = "idle", reactionTimerId = null, reactionStartTime = 0;
const EXTENDED_FS_PATTERNS = [
...LAB_FULLSCREEN_PATTERNS.slice(0, 8),
{ name: "9/12. 5% Тёмно-серый (RGB 13,13,13 — Тест OLED Banding)", bg: "#0d0d0d", fg: "#e2e8f0", hint: "Главный тест однородности OLED и VA в тенях: оцените отсутствие резких вертикальных полос (Vertical Banding)" },
{ name: "10/12. 50% Средне-серый (RGB 128,128,128 — Тест DSE и тинта)", bg: "#808080", fg: "#ffffff", hint: "Проверка эффекта «грязного экрана» (Dirty Screen Effect) и розово-зелёного тинта по углам" },
{ name: "11/12. Живой UFO-тест отклика и разгона Overdrive (Движение)", bg: "#0f172a", fg: "#ffffff", mode: "ufo", hint: "Оцените чёткость контура движущихся тарелок и отсутствие тёмных шлейфов (Smearing) или белых ореолов (Overshoot)" },
{ name: "12/12. Градиенты 8/10-бит + Сетка чёткости шрифтов и геометрии", bg: "#090d16", fg: "#ffffff", mode: "grad_text", hint: "Проверьте плавность переходов без ступенек (Banding) и отсутствие цветной бахромы на мелком тексте" }
];
let fsOverlayAnimId = null;
function stopFsOverlayAnimation() {
if (fsOverlayAnimId) {
cancelAnimationFrame(fsOverlayAnimId);
fsOverlayAnimId = null;
}
}
function renderFsOverlayDynamicCanvas(mode) {
stopFsOverlayAnimation();
const cnv = document.getElementById("cnvFsOverlayDynamic");
if (!cnv) return;
if (!mode) {
cnv.classList.add("hidden");
return;
}
cnv.classList.remove("hidden");
const ctx = cnv.getContext("2d");
let xPos = 80;
const drawStep = () => {
const w = cnv.width, h = cnv.height;
ctx.clearRect(0, 0, w, h);
if (mode === "ufo") {
const lanes = [
{ y: 120, bg: "#0f172a", speed: 12, label: "Скоростная дорожка 960 пикс/с (Тёмный фон — поиск шлейфов VA Black Smearing)" },
{ y: 310, bg: "#334155", speed: 8, label: "Средняя дорожка 640 пикс/с (Серый фон 50% — поиск белых ореолов Overdrive Overshoot)" },
{ y: 500, bg: "#1e293b", speed: 10, label: "Дорожка KSF-люминофора (Тёмно-серый ↔ Ярко-красный — проверка красного шлейфа Fast IPS)" }
];
lanes.forEach((ln, idx) => {
ctx.fillStyle = ln.bg;
ctx.fillRect(0, ln.y - 60, w, 140);
ctx.fillStyle = "#94a3b8";
ctx.font = "bold 14px Inter, sans-serif";
ctx.fillText(ln.label, 36, ln.y - 32);
const curX = (xPos * (ln.speed / 10)) % (w - 140);
ctx.fillStyle = idx === 2 ? "#ef4444" : "#38bdf8";
ctx.fillRect(curX, ln.y - 12, 96, 56);
ctx.strokeStyle = "#ffffff";
ctx.lineWidth = 2;
ctx.strokeRect(curX, ln.y - 12, 96, 56);
ctx.fillStyle = "#ffffff";
ctx.font = "bold 15px monospace";
ctx.fillText("UFO", curX + 30, ln.y + 21);
});
xPos += 8;
fsOverlayAnimId = requestAnimationFrame(drawStep);
} else if (mode === "grad_text") {
const bands = [
{ y: 30, r: 1, g: 1, b: 1, name: "Серая шкала (0 → 255): проверка 8/10-bit и FRC" },
{ y: 120, r: 1, g: 0, b: 0, name: "Красный градиент (R)" },
{ y: 210, r: 0, g: 1, b: 0, name: "Зелёный градиент (G)" },
{ y: 300, r: 0, g: 0, b: 1, name: "Синий градиент (B)" }
];
bands.forEach(bd => {
for (let i = 0; i < 256; i++) {
ctx.fillStyle = `rgb(${i * bd.r},${i * bd.g},${i * bd.b})`;
ctx.fillRect(30 + (i * ((w - 60) / 256)), bd.y, ((w - 60) / 256) + 1, 68);
}
ctx.fillStyle = "#f8fafc";
ctx.font = "bold 13px Inter, sans-serif";
ctx.fillText(bd.name, 36, bd.y + 20);
});
ctx.fillStyle = "#0f172a";
ctx.fillRect(30, 400, w - 60, 280);
ctx.strokeStyle = "#475569";
ctx.lineWidth = 1;
for (let gx = 30; gx < w - 30; gx += 40) {
ctx.beginPath(); ctx.moveTo(gx, 400); ctx.lineTo(gx, 680); ctx.stroke();
}
for (let gy = 400; gy <= 680; gy += 40) {
ctx.beginPath(); ctx.moveTo(30, gy); ctx.lineTo(w - 30, gy); ctx.stroke();
}
ctx.fillStyle = "#ffffff";
ctx.font = "bold 16px monospace";
ctx.fillText("ТЕСТ ЧЁТКОСТИ ШРИФТОВ (RGB / RGWB / QD-OLED): Съешь ещё этих мягких французских булок 0123456789", 50, 445);
ctx.font = "13px Inter, sans-serif";
ctx.fillStyle = "#38bdf8";
ctx.fillText("const checkPanel = (ppi, subpixel) => ({ fringing: subpixel === 'RGB-Stripe' ? 0 : 'check edges' });", 50, 480);
}
};
drawStep();
}
function applyFullscreenPattern(idx) {
const ov = document.getElementById("divFullscreenPatternOverlay");
if (!ov) return;
currentFsPatternIdx = ((idx % EXTENDED_FS_PATTERNS.length) + EXTENDED_FS_PATTERNS.length) % EXTENDED_FS_PATTERNS.length;
const p = EXTENDED_FS_PATTERNS[currentFsPatternIdx];
ov.style.backgroundColor = p.bg;
const t = document.getElementById("lblFsPatternTitle");
const h = document.getElementById("lblFsPatternHint");
const sel = document.getElementById("selFsPatternSelect");
if (t) t.textContent = p.name;
if (h) h.textContent = p.hint;
if (sel) sel.value = String(currentFsPatternIdx);
renderFsOverlayDynamicCanvas(p.mode || null);
}
function openFullscreenPatternTester(startIdx) {
const ov = document.getElementById("divFullscreenPatternOverlay");
if (!ov) return;
const sel = document.getElementById("selFsPatternSelect");
if (sel && sel.options.length === 0) {
sel.innerHTML = EXTENDED_FS_PATTERNS.map((p, i) => `<option value="${i}">${p.name}</option>`).join("");
}
ov.classList.remove("hidden");
const hud = document.getElementById("divFullscreenPatternHud");
const btnRest = document.getElementById("btnFsRestoreHud");
if (hud) hud.classList.remove("hidden");
if (btnRest) btnRest.classList.add("hidden");
applyFullscreenPattern(typeof startIdx === "number" ? startIdx : 0);
try {
if (ov.requestFullscreen && !document.fullscreenElement) {
ov.requestFullscreen().catch(() => {});
}
} catch(e) {}
}
function closeFullscreenPatternTester() {
stopFsOverlayAnimation();
const ov = document.getElementById("divFullscreenPatternOverlay");
if (!ov) return;
ov.classList.add("hidden");
try {
if (document.fullscreenElement && document.exitFullscreen) {
document.exitFullscreen().catch(() => {});
}
} catch(e) {}
}
function initBuiltInTestLab() {
const patBox = document.getElementById("divQuickPatternButtons");
if (patBox) {
patBox.innerHTML = LAB_FULLSCREEN_PATTERNS.map((p, i) => `
<button type="button" data-pat-idx="${i}" class="pat-launch-btn p-2.5 rounded-xl border border-white/25 font-bold text-[11px] shadow hover:scale-[1.02] transition text-left" style="background:${p.bg}; color:${p.fg};">
<div>${p.name}</div>
</button>
`).join("");
patBox.querySelectorAll(".pat-launch-btn").forEach(btn => {
btn.addEventListener("click", () => openFullscreenPatternTester(Number(btn.dataset.patIdx)));
});
}
const btnLaunchMain = document.getElementById("btnLaunchFullscreenDeadPixel");
if (btnLaunchMain) btnLaunchMain.addEventListener("click", () => openFullscreenPatternTester(0));
const ov = document.getElementById("divFullscreenPatternOverlay");
if (ov) {
ov.addEventListener("click", e => {
if (e.target.closest("#divFullscreenPatternHud") || e.target.closest("#btnFsRestoreHud")) return;
applyFullscreenPattern(currentFsPatternIdx + 1);
});
}
const btnFsPrev = document.getElementById("btnFsPrevPattern");
if (btnFsPrev) btnFsPrev.addEventListener("click", e => { e.stopPropagation(); applyFullscreenPattern(currentFsPatternIdx - 1); });
const btnFsNext = document.getElementById("btnFsNextPattern");
if (btnFsNext) btnFsNext.addEventListener("click", e => { e.stopPropagation(); applyFullscreenPattern(currentFsPatternIdx + 1); });
const selFsPat = document.getElementById("selFsPatternSelect");
if (selFsPat) selFsPat.addEventListener("change", e => { e.stopPropagation(); applyFullscreenPattern(Number(selFsPat.value) || 0); });
const btnFsHide = document.getElementById("btnFsHideHud");
const btnFsRest = document.getElementById("btnFsRestoreHud");
if (btnFsHide) {
btnFsHide.addEventListener("click", e => {
e.stopPropagation();
const hud = document.getElementById("divFullscreenPatternHud");
if (hud) hud.classList.add("hidden");
if (btnFsRest) btnFsRest.classList.remove("hidden");
});
}
if (btnFsRest) {
btnFsRest.addEventListener("click", e => {
e.stopPropagation();
const hud = document.getElementById("divFullscreenPatternHud");
if (hud) hud.classList.remove("hidden");
btnFsRest.classList.add("hidden");
});
}
const btnFsLab = document.getElementById("btnFsOpenFullLab");
if (btnFsLab) {
btnFsLab.addEventListener("click", e => {
e.stopPropagation();
closeFullscreenPatternTester();
["mdlDetail", "mdlPvzCard"].forEach(mid => {
const m = document.getElementById(mid);
if (m) { m.classList.add("hidden"); m.classList.remove("flex"); }
});
switchTab("tests");
});
}
const btnFsClose = document.getElementById("btnFsCloseOverlay");
if (btnFsClose) btnFsClose.addEventListener("click", e => { e.stopPropagation(); closeFullscreenPatternTester(); });
document.addEventListener("keydown", e => {
if (!ov || ov.classList.contains("hidden")) return;
if (e.key === "ArrowRight" || e.key === " ") {
e.preventDefault();
applyFullscreenPattern(currentFsPatternIdx + 1);
} else if (e.key === "ArrowLeft") {
e.preventDefault();
applyFullscreenPattern(currentFsPatternIdx - 1);
} else if (e.key.toLowerCase() === "h") {
const hud = document.getElementById("divFullscreenPatternHud");
if (hud) hud.classList.toggle("hidden");
} else if (e.key === "Escape") {
closeFullscreenPatternTester();
}
});
const fsGrid = document.getElementById("divFrameSkipGrid");
if (fsGrid) {
fsGrid.innerHTML = Array.from({ length: 24 }, (_, i) => `<div id="cellFrameSkip_${i}" class="h-5 rounded-sm bg-slate-900 border border-slate-800"></div>`).join("");
}
const bcBox = document.getElementById("divBlackCrushBoxes");
if (bcBox) {
bcBox.innerHTML = Array.from({ length: 24 }, (_, i) => {
const v = i + 1;
return `<div class="h-10 rounded border border-slate-800/60 flex items-center justify-center text-[10px] font-mono text-slate-400" style="background:rgb(${v},${v},${v});">RGB ${v}</div>`;
}).join("");
}
const wsBox = document.getElementById("divWhiteSatBoxes");
if (wsBox) {
wsBox.innerHTML = Array.from({ length: 20 }, (_, i) => {
const v = 235 + i;
return `<div class="h-10 rounded border border-slate-200 flex items-center justify-center text-[10px] font-mono text-slate-600" style="background:rgb(${v},${v},${v});">${v}</div>`;
}).join("");
}
document.querySelectorAll(".lab-tool-btn").forEach(btn => {
btn.addEventListener("click", () => {
const target = btn.dataset.labTool;
document.querySelectorAll(".lab-tool-btn").forEach(b => {
b.className = b === btn
? "lab-tool-btn bg-indigo-600 text-white font-bold px-3 py-1.5 rounded-lg transition"
: "lab-tool-btn bg-slate-800 hover:bg-slate-700 text-slate-200 font-bold px-3 py-1.5 rounded-lg transition";
});
document.querySelectorAll(".lab-tool-panel").forEach(p => {
p.classList.toggle("hidden", p.id !== "divLabPanel_" + target);
});
if (typeof window.activateAndRedrawLabStand === "function") {
window.activateAndRedrawLabStand(target);
}
});
});
const btnUfoFs = document.getElementById("btnLabUfoFullscreen");
const cnvUfo = document.getElementById("cnvLabUfo");
if (btnUfoFs && cnvUfo) {
btnUfoFs.addEventListener("click", () => { try { if (cnvUfo.requestFullscreen) cnvUfo.requestFullscreen(); } catch(e) {} });
}
const btnFaldFs = document.getElementById("btnLabFaldFullscreen");
const cnvFald = document.getElementById("cnvLabFald");
if (btnFaldFs && cnvFald) {
btnFaldFs.addEventListener("click", () => { try { if (cnvFald.requestFullscreen) cnvFald.requestFullscreen(); } catch(e) {} });
}
if (cnvFald) {
cnvFald.addEventListener("mousemove", e => {
const rect = cnvFald.getBoundingClientRect();
labFaldMouseX = (e.clientX - rect.left) * (cnvFald.width / Math.max(1, rect.width));
labFaldMouseY = (e.clientY - rect.top) * (cnvFald.height / Math.max(1, rect.height));
labFaldHover = true;
});
cnvFald.addEventListener("mouseleave", () => { labFaldHover = false; });
}
const btnReact = document.getElementById("btnLabReactionBox");
if (btnReact) {
btnReact.addEventListener("click", () => {
if (reactionState === "idle" || reactionState === "done") {
reactionState = "waiting";
btnReact.className = "w-full h-24 rounded-xl bg-rose-600 text-white font-extrabold text-sm flex items-center justify-center shadow transition select-none";
btnReact.textContent = "Ждите ЗЕЛЁНЫЙ сигнал (не нажимайте раньше времени)...";
clearTimeout(reactionTimerId);
reactionTimerId = setTimeout(() => {
reactionState = "go";
reactionStartTime = (typeof performance !== "undefined" ? performance.now() : Date.now());
btnReact.className = "w-full h-24 rounded-xl bg-emerald-500 text-slate-950 font-extrabold text-base flex items-center justify-center shadow-lg transition select-none";
btnReact.textContent = "ЖМИТЕ СЕЙЧАС!";
}, 1400 + Math.random() * 2000);
} else if (reactionState === "waiting") {
clearTimeout(reactionTimerId);
reactionState = "done";
btnReact.className = "w-full h-24 rounded-xl bg-amber-500 text-slate-950 font-extrabold text-sm flex items-center justify-center shadow transition select-none";
btnReact.textContent = "Фальстарт! Нажмите, чтобы попробовать ещё раз";
} else if (reactionState === "go") {
const now = (typeof performance !== "undefined" ? performance.now() : Date.now());
const ms = Math.round(now - reactionStartTime);
reactionState = "done";
btnReact.className = "w-full h-24 rounded-xl bg-indigo-700 hover:bg-indigo-600 text-white font-extrabold text-sm flex items-center justify-center shadow transition select-none";
btnReact.textContent = `Ваша реакция + задержка экрана: ${ms} мс! (Нажмите для повтора)`;
}
});
}
const btnHdrTest = document.getElementById("btnHeaderOpenTestLab");
if (btnHdrTest) {
btnHdrTest.addEventListener("click", () => {
const tabBtn = document.querySelector('.tab-btn[data-tab="tests"]');
if (tabBtn) tabBtn.click();
const labEl = document.getElementById("divBuiltInTestLab");
if (labEl && labEl.scrollIntoView) labEl.scrollIntoView({ behavior: "smooth" });
});
}
if (typeof requestAnimationFrame === "function") {
let lastTs = 0, frameCount = 0, fpsWindowStart = 0;
let ufoX = 0;
const step = ts => {
if (!lastTs) { lastTs = ts; fpsWindowStart = ts; }
const dt = (ts - lastTs) / 1000;
lastTs = ts;
frameCount++;
if (ts - fpsWindowStart >= 500) {
labMeasuredHz = Number(((frameCount * 1000) / (ts - fpsWindowStart)).toFixed(1));
frameCount = 0;
fpsWindowStart = ts;
const b1 = document.getElementById("lblLiveHzBadge");
const b2 = document.getElementById("lblLabUfoFpsStats");
const msFrame = (1000 / Math.max(1, labMeasuredHz)).toFixed(2);
if (b1) b1.textContent = `Экран сейчас: ${labMeasuredHz} Гц (${msFrame} мс/кадр)`; const _w60 = document.getElementById("lblHz60Warning"); if (_w60 && labMeasuredHz > 65) _w60.classList.add("hidden");
if (b2) b2.textContent = `Реальная частота вашего монитора: ${labMeasuredHz} Гц (${msFrame} мс на кадр)`;
}
const secTests = document.getElementById("secTests");
if (secTests && !secTests.classList.contains("hidden")) {
const prevCell = document.getElementById("cellFrameSkip_" + labFrameSkipIdx);
if (prevCell) prevCell.style.backgroundColor = "#0f172a";
labFrameSkipIdx = (labFrameSkipIdx + 1) % 24;
const curCell = document.getElementById("cellFrameSkip_" + labFrameSkipIdx);
if (curCell) curCell.style.backgroundColor = "#ffffff";
const ufoPanel = document.getElementById("divLabPanel_ufo");
if (ufoPanel && !ufoPanel.classList.contains("hidden") && cnvUfo && cnvUfo.getContext) {
const ctx = cnvUfo.getContext("2d");
const spd = Number((document.getElementById("selLabUfoSpeed") || {}).value || 960);
const safeDt = Math.min(Math.max(dt, 0), 0.05);
ufoX = (ufoX + spd * safeDt) % cnvUfo.width;
const bh = Math.floor(cnvUfo.height / 3);
const bands = [
{ y: 0, h: bh, bg: "#090d16", lbl: "Тёмный фон — проверка VA Black Smearing (тёмных шлейфов)", dark: true },
{ y: bh, h: bh, bg: "#475569", lbl: "Средний серый — стандарт GtG 80% (чёткость контура)", dark: true },
{ y: bh * 2, h: cnvUfo.height - bh * 2, bg: "#cbd5e1", lbl: "Светлый фон — проверка Overshoot (белых/инверсных ореолов разгона)", dark: false }
];
bands.forEach(b => {
ctx.fillStyle = b.bg;
ctx.fillRect(0, b.y, cnvUfo.width, b.h);
ctx.fillStyle = b.dark ? "rgba(255,255,255,0.06)" : "rgba(15,23,42,0.08)";
for (let gx = 0; gx < cnvUfo.width; gx += 60) ctx.fillRect(gx, b.y, 1, b.h);
ctx.fillStyle = b.dark ? "#94a3b8" : "#1e293b";
ctx.font = "600 13px Inter, system-ui, sans-serif";
ctx.fillText(b.lbl, 16, b.y + 22);
const cy = b.y + Math.round(b.h * 0.58);
for (let k = 0; k < 2; k++) {
const ux = (ufoX + k * (cnvUfo.width / 2)) % cnvUfo.width;
ctx.fillStyle = "#ef4444";
ctx.fillRect(Math.round(ux), b.y + 8, 2, 12);
ctx.fillRect(Math.round(ux), b.y + b.h - 20, 2, 12);
ctx.fillStyle = "#e0f2fe";
ctx.beginPath();
ctx.ellipse(ux, cy - 8, 16, 9, 0, Math.PI, Math.PI * 2);
ctx.fill();
ctx.fillStyle = "#38bdf8";
ctx.beginPath();
ctx.ellipse(ux, cy, 36, 13, 0, 0, Math.PI * 2);
ctx.fill();
ctx.strokeStyle = "#020617";
ctx.lineWidth = 2;
ctx.stroke();
ctx.fillStyle = "#facc15";
ctx.fillRect(Math.round(ux - 22), cy - 4, 8, 8);
ctx.fillRect(Math.round(ux - 4), cy - 4, 8, 8);
ctx.fillRect(Math.round(ux + 14), cy - 4, 8, 8);
}
});
}
const faldPanel = document.getElementById("divLabPanel_fald");
if (faldPanel && !faldPanel.classList.contains("hidden") && cnvFald && cnvFald.getContext) {
const ctx = cnvFald.getContext("2d");
ctx.fillStyle = "#000000";
ctx.fillRect(0, 0, cnvFald.width, cnvFald.height);
const showStars = (document.getElementById("chkLabFaldStars") || {}).checked;
if (showStars) {
ctx.fillStyle = "#ffffff";
for (let s = 0; s < 65; s++) {
const sx = (s * 137) % cnvFald.width;
const sy = (s * 89) % (cnvFald.height - 45);
ctx.fillRect(sx, sy, s % 3 === 0 ? 2 : 1, s % 3 === 0 ? 2 : 1);
}
ctx.font = "bold 15px Inter, sans-serif";
ctx.fillText("Тест ореолов вокруг белых субтитров на абсолютно чёрном фоне (RGB 0,0,0)", 230, cnvFald.height - 16);
}
const aplScale = Number((document.getElementById("selLabFaldApl") || {}).value || 0.14);
const bw = Math.round(cnvFald.width * aplScale);
const bh = Math.round(cnvFald.height * aplScale);
if (!labFaldHover) {
labFaldAutoAngle += dt * 1.4;
labFaldMouseX = cnvFald.width / 2 + Math.cos(labFaldAutoAngle) * (cnvFald.width * 0.28);
labFaldMouseY = cnvFald.height / 2 + Math.sin(labFaldAutoAngle * 1.3) * (cnvFald.height * 0.22);
}
ctx.fillStyle = "#ffffff";
ctx.fillRect(labFaldMouseX - bw / 2, labFaldMouseY - bh / 2, bw, bh);
}
}
requestAnimationFrame(step);
};
requestAnimationFrame(step);
}
}
function isDaisyChainReady(r) {
const hay = (String(r.ports || "") + " " + String(r.model || "") + " " + String(r.comm || "") + " " + String(r.kvm || "")).toLowerCase();
return hay.includes("daisy-chain") || hay.includes("daisy chain") || hay.includes("dp out") || hay.includes("displayport out") || hay.includes("displayport 1.4 out") || hay.includes("thunderbolt 4 out") || hay.includes("tb4 out") || hay.includes("mst");
}
function computeThunderboltDockAndDaisyChainAudit(r) {
const p = String(r.ports || "");
const pUp = p.toUpperCase();
const hasTb5 = pUp.includes("THUNDERBOLT 5") || pUp.includes("TB5");
const hasTb4 = pUp.includes("THUNDERBOLT 4") || pUp.includes("TB4") || pUp.includes("THUNDERBOLT");
const hasDpOut = isDaisyChainReady(r);
const dk = computeDockHubAndAudioAudit(r);
const dockTier = hasTb5
? `Thunderbolt 5 (80/120 Гбит/с, PD ${dk.pdWatts || 140}W): максимальная пропускная способность одного кабеля для 6K/8K/4K 240Гц без внешних доков`
: (hasTb4
? `Нативный контроллер Thunderbolt 4 (40 Гбит/с, PD ${dk.pdWatts || 96}W): полноценный док в 1 кабель для MacBook Pro и Windows-ультрабуков`
: (dk.pdWatts >= 65
? `Встроенный хаб USB-C DP Alt Mode (PD ${dk.pdWatts}W): заменяет внешнюю док-станцию одним кабелем`
: `Без мощного USB-C PD: отлично работает через внешние док-станции CalDigit TS4/TS5, Ugreen Revodok Pro или Anker Prime TB4 по кабелю DP 1.4 / HDMI 2.1`));
const daisyVerdict = hasTb4 || hasTb5
? "Полная аппаратная цепочка Thunderbolt Daisy-Chain: позволяет подключить второй 4K 60Гц монитор последовательно (Монитор 1 → Монитор 2) от ОДНОГО кабеля как на Windows/Linux, так и на Apple Mac (чипы M1/M2/M3/M4 Pro/Max)!"
: (hasDpOut
? "Есть сквозной выход DisplayPort MST Out (Daisy-Chain): позволяет соединить 2 монитора цепочкой по одному кабелю на ПК с Windows и Linux (внимание: macOS не поддерживает протокол DP MST и дублирует картинку — на Mac подключайте второй монитор отдельным кабелем)"
: "Прямое подключение «Точка-Точка» (без выхода DP Out): в двухмониторном сетапе подключается отдельным видеокабелем напрямую в видеокарту ПК или в порт док-станции Thunderbolt");
return { hasTb5, hasTb4, hasDpOut, dockTier, daisyVerdict };
}
function computeFrcDitheringAndNeuroErgonomicsAudit(r) {
const bp = String(r.bit_pwm || "");
const spec = String(r.spec_eye || "");
const pt = String(r.ptype || "").toUpperCase();
const isTrue10 = bp.includes("Честные 10-bit") || pt.includes("OLED");
const isTrue8 = bp.includes("Честные 8-bit") || (!bp.includes("FRC") && bp.includes("8-bit"));
const ditherType = isTrue10
? "Нативная 10-битная матрица (True 10-bit, 1.07 млрд оттенков без темпорального дизеринга FRC): 0% высокочастотного межпиксельного мерцания полутонов"
: (isTrue8
? "Честные 8-bit без неотключаемого FRC: стабильные статичные пиксели в режиме 8 bpc RGB"
: "ℹ 10-bit (8-bit + Hi-FRC): при чувствительности глаз / мигренях выставите в драйвере видеокарты «Глубина цвета: 8 bpc» — тогда контроллер матрицы отключает темпоральный дизеринг FRC и работает в чистом нативном 8-битном режиме!");
const gpuDitherTip = "Для пользователей с повышенной нейро-чувствительностью к дизерингу видеоядра: на Windows используйте утилиту ColorControl (Novideo / AMD Dithering = Off), а на компьютерах Apple Mac M1–M4 активируйте опцию «Disable GPU Dithering (Stillcolor)» в программе BetterDisplay";
const neuroScore = isTrue10 ? 98 : (spec.includes("DC") || bp.includes("0% ШИМ") ? 91 : 84);
return { isTrue10, ditherType, gpuDitherTip, neuroScore };
}
function computePursuitCameraMotionBlurAudit(r) {
const hz = Math.max(60, Number(r.max_hz) || 144);
const gtg = Number(r.gtg80) || 2.5;
const bfi = String(r.bfi || "");
const hasStrobing = bfi.toLowerCase().startswith ? false : (bfi.includes("Да") || bfi.includes("DyAc") || bfi.includes("ULMB") || bfi.includes("ELMB") || bfi.includes("MBR") || bfi.includes("Pulsar"));
const persistenceMs = 1000 / hz;
const effMprtMs = Number(Math.sqrt(persistenceMs * persistenceMs + (0.8 * gtg) * (0.8 * gtg)).toFixed(2));
const strobedMprtMs = hasStrobing ? Number(Math.max(0.15, effMprtMs * 0.28).toFixed(2)) : effMprtMs;
const blur960Px = Number((960 * (effMprtMs / 1000)).toFixed(1));
const blur1920Px = Number((1920 * (effMprtMs / 1000)).toFixed(1));
const blur960StrobedPx = Number((960 * (strobedMprtMs / 1000)).toFixed(1));
const verdict = blur960Px <= 2.2
? `Бритвенная резкость слежения (${blur960Px} пикс смаза при 960 пикс/с): контуры быстро бегущего противника и текст над головой читаются без малейшего размытия!`
: (blur960Px <= 5.5
? `Высокая динамическая чёткость (${blur960Px} пикс смаза при 960 пикс/с и ${blur1920Px} пикс при резком развороте 1920 пикс/с)`
: `Стандартное размытие удержания кадра Sample-and-Hold (${blur960Px} пикс смаза при 960 пикс/с при ${hz} Гц)`);
return { hz, effMprtMs, strobedMprtMs, hasStrobing, blur960Px, blur1920Px, blur960StrobedPx, verdict };
}
function computeOsdJoystickRemoteAndPuckAudit(r) {
const b = String(r.brand || "");
const m = String(r.model || "");
const box = String(r.box || "");
const osd = String(r.osd || "");
const hasRemote = box.toLowerCase().includes("пульт") || m.includes("32M2V") || m.includes("U8") || m.includes("G80") || m.includes("OLED4") || m.includes("S90H") || m.includes("S99H") || m.includes("EX27") || m.includes("EX32");
const hasPuck = m.includes("XL25") || m.includes("PD32") || m.includes("PD27") || m.includes("PV32") || m.includes("SW27") || m.includes("PG27AQN");
const ctrlType = hasRemote
? "Беспроводной пульт ДУ в комплекте + 5-позиционный джойстик на корпусе (переключение яркости, входов и режимов HDR с дивана или кресла в 1 клик!)"
: (hasPuck
? "Выносная настольная шайба-контроллер (S-Switch / Hotkey Puck) + 5-позиционный джойстик: мгновенное переключение 3 профилей одной кнопкой на столе"
: "5-позиционный тактильный джойстик (Navi-Key) + управление мышью из-под Windows / macOS через протокол DDC/CI (Twinkle Tray / фирменная утилита)");
const swApp = b === "ASUS" ? "ASUS DisplayWidget Center" :
b === "MSI" ? "MSI Gaming Intelligence (по кабелю USB Type-B / Type-C)" :
b === "GIGABYTE" ? "GIGABYTE Control Center (OSD Sidekick)" :
b === "LG" ? "LG OnScreen Control / LG Switch" :
b === "Dell" ? "Dell Display Manager (DDM 2.0)" :
b === "HP" ? "HP Display Center" :
b === "Lenovo" ? "Lenovo Artery (Legion Space)" :
b === "AOC" ? "AOC G-Menu" :
b === "BenQ" ? "BenQ Display Pilot 2 / Palette Master Ultimate" : "Универсальная утилита Twinkle Tray (Windows) / BetterDisplay (macOS)";
return { hasRemote, hasPuck, ctrlType, swApp };
}
function buildLiteBuyerSummaryCardHtml(r) {
const gv = computeGpuAndCableVerdict(r);
const fp = computeGpuFpsAndUpscaling(r);
const ey = computeEyeSafeScore(r);
const hasUsbC = String(r.ports || "").toUpperCase().includes("USB-C") || String(r.ports || "").toUpperCase().includes("THUNDERBOLT");
const hasHeightAdj = !String(r.ergo || "").toLowerCase().includes("только наклон") && !String(r.h_mm || "").toLowerCase().includes("фиксирован");
const hdrSimple = r.zones >= 100 || String(r.ptype || "").toUpperCase().includes("OLED")
? `Настоящий глубокий HDR (пик ${r.hdr} нит, ${r.zones >= 100000 ? "попиксельный OLED" : r.zones + " зон Mini-LED"})`
: `Базовый HDR (пик ${r.hdr} нит, без многозонной подсветки — для игр и работы отлично подходит в обычном режиме SDR ${r.sdr_max} нит)`;
const priceMain = formatCurrencyAmount(r.hand, r.usd, r.cny);
const priceVitrina = formatCurrencyAmount(r.rub, r.usd, r.cny);
return `<div class="lite-summary-passport p-4 rounded-2xl space-y-3 shadow-md">
<div class="flex flex-wrap items-center justify-between gap-2 border-b border-emerald-500/30 pb-2.5">
<div>
<div class="text-xs font-extrabold uppercase tracking-wide text-emerald-800 dark:text-emerald-300">Главный паспорт монитора (10 ключевых параметров для быстрого выбора)</div>
<div class="text-sm font-bold text-slate-900 dark:text-white mt-0.5">${r.brand} — ${r.model} (${r.year} г.)</div>
</div>
<button type="button" id="btnModalLiteToggle" class="px-3 py-1.5 rounded-lg bg-slate-900 hover:bg-slate-800 text-amber-300 font-bold text-xs shadow transition">
${isLiteMode ? "Включить Полную версию сайта (показать все 62 параметра и графики)" : "Включить Облегчённую версию сайта"}
</button>
</div>
<div class="grid grid-cols-1 md:grid-cols-2 gap-2.5 text-xs">
<div class="bg-white/90 dark:bg-slate-900/90 p-2.5 rounded-xl border border-slate-200 dark:border-slate-700">
<div class="font-bold text-slate-500 dark:text-slate-400">1. Оценка и для чего лучше всего подходит:</div>
<div class="font-extrabold text-slate-900 dark:text-white text-sm mt-0.5">Оценка: ${r.tier}</div>
<div class="text-slate-700 dark:text-slate-300 mt-0.5">${r.use}</div>
</div>
<div class="bg-white/90 dark:bg-slate-900/90 p-2.5 rounded-xl border border-slate-200 dark:border-slate-700">
<div class="font-bold text-slate-500 dark:text-slate-400">2. Экран, Разрешение и Чёткость:</div>
<div class="font-extrabold text-slate-900 dark:text-white text-sm mt-0.5">${r.diag}" (${r.aspect || "16:9"}) • ${r.res}</div>
<div class="text-slate-700 dark:text-slate-300 mt-0.5">Покрытие: ${r.coat}</div>
</div>
<div class="bg-white/90 dark:bg-slate-900/90 p-2.5 rounded-xl border border-slate-200 dark:border-slate-700">
<div class="font-bold text-slate-500 dark:text-slate-400">3. Плавность и Скорость в играх:</div>
<div class="font-extrabold text-indigo-700 dark:text-indigo-300 text-sm mt-0.5">${r.hz} Гц • Реальный отклик: ${r.gtg80} мс</div>
<div class="text-slate-700 dark:text-slate-300 mt-0.5">Плавность без разрывов: ${r.vrr.split("|")[0]}</div>
</div>
<div class="bg-white/90 dark:bg-slate-900/90 p-2.5 rounded-xl border border-slate-200 dark:border-slate-700">
<div class="font-bold text-slate-500 dark:text-slate-400">4. Матрица, Яркость и HDR:</div>
<div class="font-extrabold text-slate-900 dark:text-white text-sm mt-0.5">${r.ptype} • Яркость днём: до ${r.sdr_max} нит</div>
<div class="text-slate-700 dark:text-slate-300 mt-0.5">${hdrSimple}</div>
</div>
<div class="bg-white/90 dark:bg-slate-900/90 p-2.5 rounded-xl border border-slate-200 dark:border-slate-700">
<div class="font-bold text-slate-500 dark:text-slate-400">5. Цветопередача и Защита глаз:</div>
<div class="font-extrabold text-teal-800 dark:text-teal-300 text-sm mt-0.5">Комфорт для глаз: ${ey.score}/100 (Без мерцания ШИМ)</div>
<div class="text-slate-700 dark:text-slate-300 mt-0.5">Охват цветов: <strong>${r.srgb}% sRGB / ${r.dci}% DCI-P3</strong></div>
</div>
<div class="bg-white/90 dark:bg-slate-900/90 p-2.5 rounded-xl border border-slate-200 dark:border-slate-700">
<div class="font-bold text-slate-500 dark:text-slate-400">6. Подключение к ПК, Ноутбуку и PS5 / Xbox:</div>
<div class="font-semibold text-slate-900 dark:text-white mt-0.5">${r.ports}</div>
<div class="text-emerald-800 dark:text-emerald-300 font-semibold mt-0.5">${hasUsbC ? "Есть порт USB-C / Thunderbolt для ноутбука" : "Подключение по стандартным кабелям DisplayPort / HDMI"}</div>
</div>
<div class="bg-white/90 dark:bg-slate-900/90 p-2.5 rounded-xl border border-slate-200 dark:border-slate-700">
<div class="font-bold text-slate-500 dark:text-slate-400">7. Подставка, Кронштейн VESA и Колонки:</div>
<div class="font-semibold text-slate-900 dark:text-white mt-0.5">${r.has_spk ? "Встроенные динамики: " + r.spk : "Без динамиков (есть выход 3.5 мм на наушники/колонки)"}</div>
<div class="text-slate-700 dark:text-slate-300 mt-0.5">${hasHeightAdj ? "↕ Подставка с регулировкой высоты" : "Базовая ножка (регулировка наклона)"} • Крепление VESA есть</div>
</div>
<div class="bg-white/90 dark:bg-slate-900/90 p-2.5 rounded-xl border border-slate-200 dark:border-slate-700">
<div class="font-bold text-slate-500 dark:text-slate-400">8. Совместимость с вашей видеокартой и FPS:</div>
<div class="font-bold text-slate-900 dark:text-white mt-0.5">${gv.verdict}</div>
<div class="text-slate-700 dark:text-slate-300 mt-0.5">Ожидаемый FPS (${gv.gpuMeta.short}): <strong>~${fp.espFps} FPS</strong> в шутерах / <strong>~${fp.aaaUpsFps} FPS</strong> в ААА с DLSS/FSR</div>
</div>
<div class="bg-white/90 dark:bg-slate-900/90 p-2.5 rounded-xl border border-slate-200 dark:border-slate-700 md:col-span-2">
<div class="font-bold text-slate-500 dark:text-slate-400">9. Главный вывод эксперта и на что обратить внимание:</div>
<div class="font-semibold text-slate-900 dark:text-white mt-0.5">${r.comm}</div>
<div class="text-amber-900 dark:text-amber-300 text-[11px] mt-1"><strong>Нюансы и комплектация:</strong> ${r.risk} • В коробке: ${r.box || "Кабель видео и питания"}</div>
</div>
<div class="bg-white/95 dark:bg-slate-900/95 p-3 rounded-xl border-2 border-emerald-500/60 md:col-span-2 flex flex-wrap items-center justify-between gap-3">
<div>
<div class="text-xs text-slate-500 dark:text-slate-400">10. Полная стоимость «на руки» (с учётом пошлины РФ) и ссылки на магазины:</div>
<div class="text-base font-extrabold text-emerald-700 dark:text-emerald-300 mt-0.5">${priceMain} <span class="text-xs font-normal text-slate-500">(витрина: ${priceVitrina}, пошлина РФ: +${r.duty.toLocaleString("ru-RU")} ₽)</span></div>
<div class="mt-1.5">${renderStoreBadges(r.stores, r.brand, r.model)}</div>
</div>
<div>
${r.rev_url ? `<a href="${r.rev_url}" target="_blank" rel="noopener" class="winui-store-btn" style="margin:0!important;padding:5px 11px!important;"><span>Открыть обзор (${r.rev_auth})</span><svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/><polyline points="15 3 21 3 21 9"/><line x1="10" y1="14" x2="21" y2="3"/></svg></a>` : ""}
</div>
</div>
</div>
</div>`;
}
function isDp21Uhbr20Ready(r) {
const p = String(r.ports || "").toUpperCase();
return p.includes("UHBR20") || p.includes("80 ГБИТ") || p.includes("80GBPS") || p.includes("80 ГБ/С");
}
function computeMultiMonitorSetupAndGpuHeadAudit(r) {
const diag = Number(r.diag) || 27;
const asp = String(r.aspect || "16:9");
const maxHz = Number(r.max_hz) || 144;
const res = String(r.res || "");
const hasUhbr20 = isDp21Uhbr20Ready(r);
let widthCm = 61.4, heightCm = 36.2;
if (asp.includes("32:9")) { widthCm = Math.round(diag * 2.44); heightCm = Math.round(diag * 0.70); }
else if (asp.includes("21:9") || asp.includes("24:9")) { widthCm = Math.round(diag * 2.35); heightCm = Math.round(diag * 1.02); }
else { widthCm = Math.round(diag * 2.27); heightCm = Math.round(diag * 1.34); }
const dualSideBySideCm = Math.round(widthCm * 2 * 0.96);
const mainPlusPivot27Cm = Math.round(widthCm + 36.5);
const tripleSimRigCm = Math.round(widthCm * 2.65);
const isHighBwDsc = !hasUhbr20 && ((res.includes("4K") && maxHz >= 240) || (res.includes("5K") && maxHz >= 165) || (res.includes("6K")) || maxHz >= 480);
const headsUsed = isHighBwDsc ? "2 из 4 внутренних голов (2 Internal Heads на RTX 30/40 при DSC)" : "1 из 4 внутренних голов (1 Internal Head)";
const maxMonitorsOnGpu = isHighBwDsc
? "На RTX 30/40 этот монитор задействует 2 внутренние головы развёртки (2-Head Dual-Pipe DSC) — к видеокарте можно подключить максимум ещё 2 дополнительных экрана (всего 3 монитора). На RTX 50 (DP 2.1b UHBR20) — занимает 1 голову (до 4 мониторов)"
: "Занимает стандартную 1 внутреннюю голову развёртки GPU — позволяет свободно подключить до 4 независимых мониторов к одной видеокарте RTX 30/40/50 или RX 7000/9000";
const ppiMatchAdvice = diag >= 31 && diag <= 32.5 && res.includes("4K")
? "Идеальный вертикальный напарник 90° Pivot: 18.5″ FHD портативный экран (совпадение высоты ~39 см) или 27″ 4K в портрете"
: (diag >= 26.5 && diag <= 27.6 && res.includes("QHD")
? "Идеальный напарник: второй 27″ QHD горизонтально (109 PPI, 0% ступеньки курсора) или 24″ FHD 16:10 в портрете 90° Pivot"
: `Суммарная ширина стола: 2 монитора рядом ~${dualSideBySideCm} см | Основной + 27″ вертикально (Pivot 90°) ~${mainPlusPivot27Cm} см | Кокпит из 3 экранов под углом 55° ~${tripleSimRigCm} см`);
return { widthCm, heightCm, dualSideBySideCm, mainPlusPivot27Cm, tripleSimRigCm, headsUsed, maxMonitorsOnGpu, ppiMatchAdvice };
}
function computeUpsSineWaveAndPowerRecoveryAudit(r) {
const pwr = computePowerThermalAndUps(r);
const pwrStr = String(r.pwr || "").toLowerCase();
const isExtBrick = pwrStr.includes("внешний") || Number(r.diag) <= 25;
const inrushAmps = isExtBrick ? 25 : (pwr.hdrW >= 95 ? 55 : 40);
const upsSineVerdict = pwr.hdrW >= 85
? `Активный корректор коэффициента мощности (APFC, пик ${pwr.hdrW} Вт, пусковой ток ~${inrushAmps} А): рекомендуется ИБП с чистой синусоидой (Pure Sine Wave, от ${pwr.upsVa} ВА / CyberPower / APC Smart-UPS) — на дешёвых ИБП со ступенчатой аппроксимацией возможен гул дросселя при переходе на батарею`
: `Импульсный БП умеренной мощности (SDR ${pwr.sdrW} Вт / Пик ${pwr.hdrW} Вт, пусковой ток ~${inrushAmps} А): стабильно работает от любого линейно-интерактивного ИБП от ${pwr.upsVa} ВА (время переключения реле 4–8 мс полностью перекрывается конденсатором Hold-Up ~22 мс без мигания экрана!)`;
const isOled = String(r.ptype || "").toUpperCase().includes("OLED");
const recoveryVerdict = isOled
? "При восстановлении 220В после отключения света: скалер переходит в защитный режим ожидания (Standby + проверка компенсационного цикла OLED Pixel Refresh) — никогда не обесточивайте OLED-монитор общим тумблером сетевого фильтра сразу после выключения ПК (дайте 6–8 минут на автоочистку пикселей!)"
: "Память состояния питания (AC Power Recovery — Last State): после подачи электричества автоматически возвращается в активный режим или режим ожидания по сигналу DisplayPort/HDMI от ПК";
return { inrushAmps, upsSineVerdict, recoveryVerdict, upsVa: pwr.upsVa };
}
function computeRetinaDistanceAndVisualAcuityAudit(r) {
const hd = computeHiDpiAndFontHeightMm(r);
const ppi = Number(hd.ppi) || 109;
const retina2020Cm = Math.max(25, Math.round(8732.5 / ppi));
const retina2015Cm = Math.max(30, Math.round(10915 / ppi));
const ppdAt65Cm = Math.round((65 / 2.54) * ppi * (Math.PI / 180));
const diopterNote = ppi >= 155
? `Эталонная плотность ${ppi} PPI (${ppdAt65Cm} PPD на 65 см): отдельные пиксели неразличимы глазом с остротой 1.0 уже с дистанции ${retina2020Cm} см! При миопии (-1.0..-3.5 D) работайте в очках для компьютера с недокоррекцией -0.5 D и масштабом ОС ${hd.scalePct}%`
: (ppi >= 105
? `Золотой стандарт ${ppi} PPI (${ppdAt65Cm} PPD на 65 см): точка слияния пикселей Retina 20/20 достигается на расстоянии ${retina2020Cm} см (для острого зрения 1.3 — с ${retina2015Cm} см)`
: `Крупный пиксель ${ppi} PPI (${ppdAt65Cm} PPD на 65 см): для отсутствия пиксельной сетки отодвиньте экран на ${retina2020Cm} см (при близорукости позволяет комфортно читать текст на 100% масштабе без напряжения аккомодации)`);
return { ppi, retina2020Cm, retina2015Cm, ppdAt65Cm, diopterNote };
}
function computeWebcamBezelLipAndTeleprompterAudit(r) {
const pt = String(r.ptype || "").toUpperCase();
const isOled = pt.includes("OLED");
const hasBuiltInCam = String(r.kvm || "").toLowerCase().includes("камер") || String(r.model || "").toLowerCase().includes("heb") || String(r.model || "").toLowerCase().includes("hev") || String(r.model || "").toLowerCase().includes("vg2756");
const bezelLipMm = isOled ? "1.8 мм пластик + 6.5 мм защитное поле Pixel Shift (BM)" : "2.2 мм внешняя кромка + 5.2 мм внутренний отступ (BM)";
const webcamClampAdvice = hasBuiltInCam
? "В монитор уже встроена штатная веб-камера в верхней рамке — внешняя прищепка не требуется!"
: (isOled
? "Ультратонкая верхняя грань OLED (~4.5–6 мм): при установке веб-камеры (Logitech Brio / Insta360 Link 2 / Razer Kiyo Pro) опирайте передний язычок зажима строго на чёрную отступную рамку BM (не затягивайте пружину струбцины на стекло!)"
: "Прочный верхний торец корпуса (~14–18 мм): выдерживает любые тяжёлые 4K веб-камеры (Elgato Facecam Pro, Logitech Brio 4K) и навесные лампы ScreenBar без перекрытия строки вкладок браузера");
const teleprompterAdvice = isOled
? "Для студийного телесуфлёра (Elgato Prompter ~690 г): НЕ вешайте прищепкой на тонкую OLED-панель — используйте настольную штангу Elgato Master Mount S или крепление в резьбу 1/4″ на стойке монитора"
: "Совместим с настольными телесуфлёрами (Elgato Prompter / Desview T3) при опоре задней лапки на утолщённый кожух скалера";
return { bezelLipMm, webcamClampAdvice, teleprompterAdvice };
}
function computeDaVinciLutAndShadowDetailAudit(r) {
const hz = Number(r.max_hz) || 60;
const ptype = String(r.ptype || "").toUpperCase();
const calib = (String(r.calib || "") + " " + String(r.osd || "") + " " + String(r.oem || "")).toLowerCase();
const dci = Number(r.dci) || 90;
const isOled = ptype.includes("OLED");
const hasHwLut = calib.includes("3d lut") || calib.includes("calman") || calib.includes("hardware calibration") || String(r.model || "").includes("ProArt") || String(r.model || "").includes("PV3250U") || String(r.model || "").includes("SW272U");
const cadence24p = (hz % 24 === 0 || hz >= 120)
? `Идеальная кратность кинокаденции 24p (${hz >= 240 ? "10:1 на 240 Гц / 5:1 на 120 Гц" : "5:1 на 120 Гц / 2:1 на 48 Гц VRR"}): воспроизведение таймлайна 23.976 / 24.00 / 25 / 30 / 60 к/с без рывков 3:2 Pulown Judder`
: "Частота 60/75 Гц не кратна 24 к/с (при просмотре 24p без VRR возможен микро-джаддер 3:2 Pulldown)";
const lutSupport = hasHwLut
? "Аппаратный 14/16-битный 3D LUT в чипе монитора (прямая загрузка `.cube` таблиц Calman / ColourSpace + идеальная работа с платой вывода Blackmagic DeckLink / UltraStudio)"
: (dci >= 95
? "Программный 3D LUT (загрузка `.cube` профиля DisplayCAL непосредственно во вкладке Color Management → 3D Video Monitor Lookup Table в DaVinci Resolve Studio)"
: "Базовый профиль sRGB / Rec.709 (подходит для любительского монтажа YouTube/Reels в Rec.709 Gamma 2.4)");
const shadowDetailIre = isOled
? "Контраст ∞:1 (OLED): идеальная точка 0 IRE, для предотвращения Black Crush на 1–3% IRE при грейдинге рекомендуется переключать кривую гаммы из 2.2 в BT.1886 (2.4)"
: (Number(r.zones) >= 500
? "Mini-LED FALD: при финальной покраске теней (1–5% IRE) в DaVinci Resolve рекомендуется временно отключать Local Dimming во избежание погрешности алгоритма зон"
: "Линейная передача теней 1–5% IRE без вмешательства локального димминга (оптимально для контроля шумов камеры на границе черного)");
return { hasHwLut, cadence24p, lutSupport, shadowDetailIre };
}
function computeEyeglassPolarizerAndCoatAudit(r) {
const coat = (String(r.coat || "") + " " + String(r.spec_eye || "") + " " + String(r.ptype || "")).toLowerCase();
const isCircular = coat.includes("круговой поляриз") || coat.includes("круговым поляриз") || coat.includes("круговой поляризац") || coat.includes("circular polariz") || coat.includes("realblack") || coat.includes("oled");
const isEink = coat.includes("e-ink") || coat.includes("epaper");
const isGlossy = coat.includes("глянц") || coat.includes("glossy");
let polarizerAxis = "Линейный передний поляризатор (0° для IPS / 90° или 45° для VA): в обычных диоптрийных очках прозрачен, но в солнцезащитных поляризационных очках (Polaroid) может затемняться при повороте монитора в портретный режим Pivot 90°";
if (isEink) {
polarizerAxis = "Отражающий экран E-Ink без поляризационной пленки: 0% затемнения в любых очках под любым углом поворота (0°–360°)";
} else if (isCircular) {
polarizerAxis = "Четвертьволновая пластина круговой поляризации (Circular Polarizer / QWP): свет деполяризуется по кругу — экран НЕ темнеет даже в поляризационных очках ни в альбомном, ни в портретном режиме Pivot 90°!";
}
const arGlassesTip = isGlossy
? "Глянцевая поверхность: пользователям в очках с просветляющим покрытием линз (AR / Crizal / Blue-Blocker) рекомендуется ставить монитор перпендикулярно окну и снижать яркость фоновых ламп позади кресла во избежание двойного рефлекса на роговице"
: "Матовый антибликовый слой (Anti-Glare): рассеивает точечные источники света и не создаёт резких паразитных зайчиков на очковых линзах с Blue-Blocker покрытием и торических контактных линзах";
return { isCircular, polarizerAxis, arGlassesTip };
}
function isUltraEyeCareMonitor(r) {
const txt = (String(r.model || "") + " " + String(r.ptype || "") + " " + String(r.coat || "") + " " + String(r.spec_eye || "") + " " + String(r.oem || "")).toLowerCase();
return (
txt.includes("e-ink") ||
txt.includes("epaper") ||
txt.includes("e-paper") ||
txt.includes("rlcd") ||
txt.includes("transflective") ||
txt.includes("circular polariz") ||
txt.includes("круговой поляриз") ||
txt.includes("круговым поляриз") ||
txt.includes("круговой поляризац") ||
txt.includes("5 звезд") ||
txt.includes("5-star") ||
txt.includes("eyesafe") ||
txt.includes("sunlike") ||
txt.includes("softblue") ||
txt.includes("paper-like")
);
}
function computeGridVoltageAndSurgeAudit(r) {
const box = String(r.box || "").toLowerCase();
const pwr = String(r.pwr || "").toLowerCase();
const ports = String(r.ports || "").toLowerCase();
const hasExtBrick = box.includes("блок питания") || box.includes("адаптер питания") || pwr.includes("внешний бп");
const hasHighPd = /90\s*w|96\s*w|98\s*w|100\s*w|140\s*w/i.test(ports);
const isMiniLedOrOled = Number(r.zones) > 0 || String(r.ptype || "").toUpperCase().includes("OLED");
const acRange = "100–240 В AC (рабочий допуск импульсного APFC-драйвера с учётом просадок в сети РФ: 90–264 В, 50/60 Гц)";
const holdUpMs = hasHighPd || isMiniLedOrOled ? "22–28 мс (увеличенные высоковольтные конденсаторы 400–450 В)" : "16–20 мс (достаточно для 1 полупериода переключения реле напряжения РКН / ИБП)";
const inrushAmps = hasHighPd ? "45–60 А (холодный старт БП 180–240 Вт с термистором NTC)" : (isMiniLedOrOled ? "35–45 А" : "20–30 А");
const surgeAdvice = hasExtBrick
? "Внешний блок питания (DC 19–24 В): при грозовом импульсе или отгорании нуля в щитке страдает только сменный внешний адаптер (~1 500–2 500 ₽), а скалер и матрица монитора защищены гальванической развязкой"
: "Встроенный блок питания (кабель C13/C5 напрямую в монитор): рекомендуется включать через сетевой фильтр с варисторной защитой ≥1000 Дж (APC / Brennenstuhl / Pilot Pro) или квартирный РКН с порогом 195–252 В";
return { acRange, holdUpMs, inrushAmps, surgeAdvice };
}
function computeDeskDepthAndMousepadClearance(r) {
const d = Number(r.diag) || 27;
const ergo = (String(r.ergo || "") + " " + String(r.comm || "")).toLowerCase();
const isFlatBase = ergo.includes("плоск") || ergo.includes("гексагон") || ergo.includes("квадрат") || ergo.includes("компактн") || ergo.includes("l-образ") || d <= 18.5;
let standDepthMm = 235;
if (d <= 18.5) standDepthMm = 115;
else if (d <= 25) standDepthMm = isFlatBase ? 185 : 225;
else if (d <= 28) standDepthMm = isFlatBase ? 200 : 255;
else if (d <= 34) standDepthMm = isFlatBase ? 230 : 285;
else standDepthMm = isFlatBase ? 260 : 320;
const minDeskCm = d <= 18.5 ? 45 : (d <= 25 ? 60 : (d <= 28 ? (isFlatBase ? 60 : 70) : (d <= 34 ? 70 : 80)));
const optEyeDistCm = d <= 18.5 ? "45–55 см" : (d <= 25 ? "55–68 см" : (d <= 28 ? "65–78 см" : (d <= 34 ? "75–90 см" : "85–110 см")));
const mousepadVerdict = isFlatBase
? `Плоская/компактная база (глубина ~${standDepthMm} мм): коврик XL (900×400 мм) ложится поверх основания без перекоса, клавиатуру можно сдвигать вплотную и поворачивать под 45°`
: `Глубина штатной опоры ~${standDepthMm} мм: на узком столе 60 см лапы займут ~${Math.round(standDepthMm / 6)}% глубины столешницы (для полной свободы коврика 900×400 мм рекомендуется стол ≥${minDeskCm} см или газлифт VESA)`;
return { standDepthMm, minDeskCm, optEyeDistCm, mousepadVerdict };
}
function computeHdmiEarcSoundbarPassThroughAudit(r) {
const txt = (String(r.ports || "") + " " + String(r.spk || "") + " " + String(r.oem || "") + " " + String(r.comm || "")).toLowerCase();
const hasEarc = txt.includes("earc") || txt.includes("arc");
const hasSpdif = txt.includes("spdif") || txt.includes("оптическ");
const hasDac = txt.includes("цап") || txt.includes("ess") || txt.includes("dts headphone");
let earcStatus = "Порты HDMI работают только на вход (без обратного аудиоканала eARC/ARC): для подключения саундбара используйте второй HDMI-выход видеокарты, оптику SPDIF или USB/аудиовыход 3.5 мм";
if (hasEarc) {
earcStatus = "Аппаратная поддержка обратного аудиоканала HDMI 2.1 eARC / ARC: позволяет подключить саундбар (Sonos Beam / Bose / Samsung Q-Series / Creative Katana) или AV-ресивер одним кабелем HDMI к монитору с передачей многоканального звука Dolby Atmos / LPCM с ПК, PS5 Pro и Xbox Series X!";
}
const audioOutNote = hasSpdif
? "Встроен цифровой оптический выход S/PDIF (Toslink) + 3.5 мм с выделенным ЦАП без фоновых наводок"
: (hasDac
? "Усиленный аудиовыход 3.5 мм с выделенным чипом ЦАП (ESS / DTS Headphone:X) для студийных наушников и активных мониторов"
: "Стандартный линейный выход 3.5 мм Mini-Jack (для исключения земляной петли с активными колонками рекомендуется подключать внешнюю USB-звуковую карту или ЦАП к ПК)");
return { hasEarc, earcStatus, audioOutNote };
}
function isMacReadyMonitor(r) {
const ports = (String(r.ports || "") + " " + String(r.kvm || "") + " " + String(r.scaler_fw || "")).toLowerCase();
const hasHighPd = /65\s*w|70\s*w|80\s*w|90\s*w|96\s*w|98\s*w|100\s*w|140\s*w|thunderbolt/i.test(ports);
const is5k6k = r.cat === "5K8K" || String(r.res || "").includes("5120x2880") || String(r.res || "").includes("6016x3384") || String(r.res || "").includes("6144x3456");
const dci = Number(r.dci) || 0;
return (hasHighPd || is5k6k) && dci >= 94;
}
function computeAmbientRoomTempSeasonAudit(r) {
const pt = String(r.ptype || "").toUpperCase();
const isOled = pt.includes("OLED");
const isVa = pt.includes("VA") || pt.includes("HVA");
const baseGtg = Number(r.gtg80) || 2.5;
let winterStartGtg = `${(baseGtg * 1.25).toFixed(1)} мс (умеренное замедление ЖК в первые 8–10 минут при +16 °C)`;
let summerHeatOd = "Стабильный профиль Overdrive без появления светлых шлейфов (Inverse Ghosting)";
let warmupMinutes = "8–10 мин";
if (isOled) {
winterStartGtg = `${baseGtg.toFixed(2)} мс (0% вязкостного замедления — твердотельный органический стек работает мгновенно при +14..+32 °C!)`;
summerHeatOd = "Летом при +28..+32 °C избегайте прямых солнечных лучей на панель во время цикла Pixel Refresh, чтобы термодатчик TCON не создавал фантомную сетку компенсации";
warmupMinutes = "0 мин (мгновенно)";
} else if (isVa) {
winterStartGtg = `${(baseGtg * 1.65).toFixed(1)} мс на тёмных переходах 0→20% IRE при +15..+17 °C (заметный «Black Smearing» до прогрева панели подсветкой)`;
summerHeatOd = "В летнюю жару (+29..+32 °C) вязкость жидких кристаллов HVA падает на ~25%: если на максимальном разгоне появились белые ореолы (Overshoot), снизьте Overdrive в OSD на 1 ступень";
warmupMinutes = "15–20 мин";
}
return { winterStartGtg, summerHeatOd, warmupMinutes };
}
function computeAppleMacSiliconAudit(r) {
const res = String(r.res || "");
const d = Number(r.diag) || 27;
const ports = (String(r.ports || "") + " " + String(r.kvm || "") + " " + String(r.scaler_fw || "")).toLowerCase();
const pdMatch = ports.match(/(\d+)\s*w/);
const pdWatts = pdMatch ? Number(pdMatch[1]) : 0;
const hasTb = ports.includes("thunderbolt") || ports.includes("usb4");
const pt = String(r.ptype || "").toUpperCase();
let hidpiVerdict = "Нативное 1:1 (109 PPI на 27″ QHD — классический не-Retina масштаб macOS без нагрузки на GPU)";
if (res.includes("5120x2880") || res.includes("6016x3384") || res.includes("6144x3456")) {
hidpiVerdict = "Эталон Apple Retina 2x (218 PPI): попиксельное удвоение 2560×1440 HiDPI (или 3008×1692 на 6K) без промежуточного рескейлинга видеоядра M1/M2/M3/M4!";
} else if (res.includes("3840x2160")) {
hidpiVerdict = `Чёткий HiDPI (на ${d}″ 4K включите в утилите BetterDisplay режим «2560×1440 HiDPI» или «3008×1692 HiDPI» с аппаратной поддержкой Apple Silicon DSC)`;
} else if (res.includes("5120x2160")) {
hidpiVerdict = "Панорамный HiDPI 21:9 (режим 3840×1620 HiDPI через BetterDisplay на чипах M1 Pro / M2 / M3 / M4)";
}
const macCableNote = hasTb
? `Прямое подключение Thunderbolt (${pdWatts || 90}W PD): 1 кабель передаёт 4K/5K/6K 120+ Гц, заряжает MacBook Pro 14/16″ и поднимает USB-хаб без переходников`
: (pdWatts >= 65
? `Однокабельное подключение USB-C DP Alt Mode (${pdWatts}W PD): заряжает MacBook Air / Pro и выводит картинку + звук с управлением яркостью с клавиш F1/F2 через MonitorControl / BetterDisplay`
: "Для подключения к Mac Mini / MacBook используйте кабель USB-C ↔ DisplayPort 1.4/2.1 (например, Ugreen / Cable Matters 8K) — он надёжнее HDMI при выходе Mac из сна и сразу активирует 120–240 Гц VRR");
const flickerSafeNote = pt.includes("OLED")
? "На чипах M1/M2/M3/M4 при работе с кодом в macOS зафиксируйте частоту 120/240 Гц (без VRR), чтобы исключить мерцание тёмно-серых окон Finder и Xcode"
: "Матрица полностью устойчива к temporal-дизерингу видеоядра Apple Silicon (в BetterDisplay можно принудительно выставить 8-bit RGB без мерцания на серых градиентах)";
return { hidpiVerdict, macCableNote, flickerSafeNote };
}
function computeLuminanceAndWhitePointDecay(r) {
const pt = String(r.ptype || "").toUpperCase();
const gen = String(r.pmodel || "").toUpperCase();
const hasLd = Number(r.zones) > 0 && !pt.includes("OLED");
let yr357Retention = "Через 3 года: ~96% • Через 5 лет: ~92% • Через 7 лет: ~87% начальной яркости";
let phosphorDriftNote = "Классическая светодиодная подсветка W-LED / KSF сохраняет стабильную точку белого (сдвиг Δu'v' < 0.004 за 5 лет; раз в 1.5–2 года достаточно прибавить Синий канал B в OSD на +1..+2 ед.)";
if (pt.includes("OLED")) {
const isTandem = gen.includes("TANDEM") || gen.includes("ERG2") || gen.includes("QMC") || String(r.oem || "").toLowerCase().includes("tandem") || String(r.oem || "").toLowerCase().includes("penta");
if (isTandem) {
yr357Retention = "Через 3 года: ~95% • Через 5 лет: ~90% • Через 7 лет: ~84% (усиленный многослойный стек Tandem / Penta-Tandem EL 3.0)";
phosphorDriftNote = "Многослойная структура Tandem OLED снижает токовую нагрузку на каждый органический слой в 2 раза: при работе в SDR на 120–160 нит и включённом автоскрытии панели задач экран сохраняет однородность 6–8+ лет";
} else {
yr357Retention = "Через 3 года: ~91% • Через 5 лет: ~84% • Через 7 лет: ~76% (ресурс до T80 ~18 000–22 000 часов)";
phosphorDriftNote = "Встроенный компенсационный алгоритм TCON автоматически подтягивает напряжение субпикселей по мере наработки часов, удерживая точку белого 6500K без выцветания";
}
} else if (hasLd) {
yr357Retention = "Через 3 года: ~97% • Через 5 лет: ~94% • Через 7 лет: ~90% (ресурс диодов Mini-LED >50 000 часов!)";
phosphorDriftNote = "Массив неорганических кристаллов Mini-LED практически не теряет яркость даже при ежедневной работе в HDR 1000+ нит и не подвержен остаточному выгоранию статики";
}
return { yr357Retention, phosphorDriftNote };
}
function isCompactOrPortableMonitor(r) {
const d = Number(r.diag) || 27;
const asp = String(r.aspect || "");
const txt = (String(r.model || "") + " " + String(r.use || "") + " " + String(r.comm || "")).toLowerCase();
return d <= 24.1 || asp === "16:10" || txt.includes("портатив") || txt.includes("мобильн") || txt.includes("portable");
}
function computeWakeFromSleepAndEdidAudit(r) {
const pt = String(r.ptype || "").toUpperCase();
const fw = (String(r.scaler_fw || "") + " " + String(r.osd || "") + " " + String(r.ports || "")).toLowerCase();
const isOled = pt.includes("OLED");
const hasSmartOs = fw.includes("tizen") || fw.includes("webos") || fw.includes("hyperos") || fw.includes("google tv") || fw.includes("smart");
const hasUsbCHub = fw.includes("kvm") || fw.includes("thunderbolt") || fw.includes("rj45") || fw.includes("90w") || fw.includes("100w") || fw.includes("140w");
let wakeSec = "2.2–3.2 сек";
let multiMonDropRisk = "Низкий (постоянное удержание линии Hot Plug Detect по DP/HDMI)";
let osdFixRecipe = "В меню OSD монитора отключите «Auto Source / Автопоиск входа» (зафиксируйте активный порт вручную, например «DP 1») — это ускоряет выход из сна в 2 раза";
if (hasSmartOs) {
wakeSec = "5.5–8.0 сек (инициализация Smart-ОС Tizen / webOS / HyperOS)";
multiMonDropRisk = "Средний (при глубоком сне Smart-платформа может разрывать опрос EDID на 2–3 сек)";
osdFixRecipe = "Обязательно включите в настройках «Быстрый старт / Quick Start+ / Standby Power On» и зафиксируйте вход ПК, чтобы окна на втором мониторе не слетали при пробуждении Windows 11";
} else if (isOled) {
wakeSec = "3.5–4.8 сек (проверка таймера OLED Care Pixel Refresh при старте)";
multiMonDropRisk = "Низкий (при отключённом Deep Sleep в OSD)";
osdFixRecipe = "Отключите в меню OSD «Deep Sleep / Eco Standby» и «Auto Input Detection»: тогда монитор не будет отключать линию DisplayPort HPD во время гибридного сна Windows 11 Modern Standby (S0)";
} else if (hasUsbCHub) {
wakeSec = "3.0–4.2 сек (пересогласование контроллера USB-C PD и KVM-хаба)";
multiMonDropRisk = "Низкий (при включённом USB Standby Power)";
osdFixRecipe = "Если к монитору подключены мышь/клавиатура, включите в OSD «USB Charging in Standby / Always On USB», чтобы будить ПК и ноутбук нажатием клавиши без задержки";
}
return { wakeSec, multiMonDropRisk, osdFixRecipe };
}
function computeEsports43StretchedAudit(r) {
const res = String(r.res || "");
const bw = computeSignalBandwidthAndCableAudit(r);
const isDsc = bw.needsDscDp && !hasDisplayPort21(r);
let best43Res = "1440×1080 (или классический 1280×960) при растяжении 4:3 Stretched на весь экран";
if (res.includes("2560x1440")) {
best43Res = "1920×1440 (идеальная чёткость по вертикали 1:1 с матрицей 1440p!) или про-стандарт 1440×1080 / 1280×960";
} else if (res.includes("3840x2160")) {
best43Res = "2880×2160 (нативная вертикаль 2160p без мыла!) или 1920×1440 / 1440×1080 (в режиме Dual-Mode FHD — 1440×1080)";
} else if (res.includes("5120x2880")) {
best43Res = "1920×1440 (в режиме QHD 330 Гц даёт эталонную резкость 1:1 по высоте кадра!)";
}
const scalingModeRec = isDsc
? "При активном сжатии DSC в панели NVIDIA / AMD выберите Масштабирование на: «ГП (GPU Scaling)» + «Во весь экран (Full-screen)» + «Замещение режима масштабирования игр»: тогда видеокарта сама растягивает 4:3 в нативный буфер монитора, и переключение Alt+Tab из CS2 на рабочий стол происходит за 0.0 секунды без гашения экрана!"
: "Поток идёт без DSC: можно использовать как «Масштабирование на ГП (GPU Scaling — 0.0 сек Alt+Tab)», так и аппаратный скалер «Дисплей (Display Scaling)» с минимальной задержкой";
return { best43Res, isDsc, scalingModeRec };
}
function computePowerStationBackupRuntime(r) {
const mPwr = String(r.pwr || "").match(/(\d+(?:\.\d+)?)\s*Вт/);
const sdrW = mPwr ? Math.max(6, Number(mPwr[1])) : (r.diag <= 18.5 ? 9 : (r.diag <= 25 ? 20 : 32));
const ecoW = Math.max(5, Math.round(sdrW * 0.68));
const isUsbCPowered = r.diag <= 18.5 || String(r.pwr || "").toLowerCase().includes("питание по usb-c") || String(r.pwr || "").toLowerCase().includes("питание от usb-c");
const eff = isUsbCPowered ? 0.94 : 0.85;
const hrs256Sdr = ((256 * eff) / sdrW).toFixed(1);
const hrs512Sdr = ((512 * eff) / sdrW).toFixed(1);
const hrs512Eco = ((512 * eff) / ecoW).toFixed(1);
const hrs1024Eco = ((1024 * eff) / ecoW).toFixed(1);
const pcCombo512Hrs = ((512 * 0.85) / (ecoW + 45)).toFixed(1); // Monitor in Eco + Laptop/Mini-PC (~45W)
return { sdrW, ecoW, isUsbCPowered, hrs256Sdr, hrs512Sdr, hrs512Eco, hrs1024Eco, pcCombo512Hrs };
}
function hasDisplayPort21(r) {
return /DP\s*2\.1|DisplayPort\s*2\.1|UHBR/i.test(String(r.ports || "") + " " + String(r.scaler_fw || ""));
}
function computeDlssMultiFrameGenAudit(r) {
const hz = Number(r.max_hz) || 144;
const vrrTargetFps = Math.max(58, hz - Math.max(3, Math.round(hz * (hz / 3600))));
const baseFg2 = Math.round(vrrTargetFps / 2);
const baseMfg3 = Math.round(vrrTargetFps / 3);
const baseMfg4 = Math.round(vrrTargetFps / 4);
let mfgVerdict = `Для генерации кадров DLSS 3/4 Frame Gen ×2 требуется базовый рендер ~${baseFg2} FPS (задержка рендера с NVIDIA Reflex ~${(1000 / Math.max(30, baseFg2)).toFixed(1)} мс)`;
if (hz >= 360) {
mfgVerdict = `Идеальный монитор под мультигенерацию DLSS 4 Multi Frame Generation (×3 и ×4 на RTX 5000): при целевом потолке ${vrrTargetFps} FPS базовый честный рендер составляет ~${baseMfg3} FPS (при ×3) и ~${baseMfg4} FPS (при ×4) — отклик мыши остаётся острым (~${(1000 / Math.max(45, baseMfg4)).toFixed(1)} мс базового кадра) без эффекта «желе»!`;
} else if (hz >= 240) {
mfgVerdict = `Оптимален для режимов DLSS 4 Frame Gen ×2 (база ~${baseFg2} FPS) и ×3 (база ~${baseMfg3} FPS) с включённым NVIDIA Reflex 2 Frame Warp`;
} else if (hz <= 144) {
mfgVerdict = `При частоте ${hz} Гц используйте только классический генератор ×2 (база ~${baseFg2} FPS) или чистый апскейлер DLSS 4 Transformer / FSR 4 без генерации кадров (так как при ×3/×4 базовая частота упадёт ниже 45 FPS и появится задержка управления)`;
}
return { vrrTargetFps, baseFg2, baseMfg3, baseMfg4, mfgVerdict };
}
function computeCinema24pJudderAudit(r) {
const hz = Number(r.max_hz) || 60;
const mult24 = hz / 24;
const isExact24Multiple = (hz % 24 === 0);
let judderStatus = isExact24Multiple
? `Идеальная кратность 24p (${hz / 24}:${hz / 24} Pulldown на нативной частоте ${hz} Гц): каждый кинокадр 23.976 / 24.000 к/с повторяется ровно ${hz / 24} раз без малейшего микродерганья панорам (0% 3:2 Telecine Judder!)`
: (hz >= 120
? `Поддержка 24p без строба через VRR (или переключением частоты рабочего стола на 120 Гц для кратности 5:5 Pulldown)`
: `На частоте 60 Гц фильмы 24 к/с идут с чередованием кадров 3:2 Pulldown — для идеальной плавности панорам включите в плеере mpv / MPC-HC синхронизацию или алгоритм плавного движения`);
const pt = String(r.ptype || "").toUpperCase();
const stutterNote = pt.includes("OLED")
? "Важная особенность OLED: из-за мгновенного отклика пикселя 0.03 мс медленные панорамы камеры в кино 24 к/с кажутся более дискретными (Sample-and-Hold Stutter), чем на ЖК — при просмотре кино и аниме садитесь чуть дальше (80–100 см) или включайте фильтр плавности в плеере (RIFE / SVP 48–60 к/с)"
: "Естественное время перехода жидких кристаллов (~2–5 мс) мягко сглаживает границы между кадрами 24p в кино и сериалах без резкого строб-эффекта";
return { isExact24Multiple, judderStatus, stutterNote };
}
function computeScreenSurfaceTempAudit(r) {
const g = computePhysicalSizeAndRetina(r);
const pt = computePowerThermalAndUpsAudit(r);
const areaM2 = Math.max(0.15, (g.widthCm * g.heightCm) / 10000);
const sdrDensityWm2 = pt.sdrWatts / areaM2;
const hdrDensityWm2 = pt.hdrWatts / areaM2;
const hasGraphene = String(r.bit_pwm || "").toLowerCase().includes("графен") || String(r.comm || "").toLowerCase().includes("графен");
const sdrSurfaceC = Number((24 + (sdrDensityWm2 / (hasGraphene ? 12.0 : 10.2))).toFixed(1));
const hdrSurfaceC = Number((24 + (hdrDensityWm2 / (hasGraphene ? 11.5 : 9.6))).toFixed(1));
const tearFilmNote = hdrSurfaceC >= 41.0
? `В режиме HDR Пик поверхность экрана прогревается до ~${hdrSurfaceC} °C (в SDR 140 нит — комнатное тепло ~${sdrSurfaceC} °C): при посадке ближе 55 см инфракрасное излучение большой панели ускоряет испарение слёзной плёнки — ставьте экран на дистанции 65–75 см`
: `Холодная поверхность экрана (~${sdrSurfaceC} °C в SDR 140 нит и ~${hdrSurfaceC} °C в HDR${hasGraphene ? " благодаря графеновому теплоотводу" : ""}): не создаёт теплового потока в лицо летом и не сушит слизистую глаз`;
return { sdrSurfaceC, hdrSurfaceC, tearFilmNote };
}
function computeRetroConsolesAndCrtShaderAudit(r) {
const g = computePhysicalSizeAndRetina(r);
const pt = String(r.ptype || "").toUpperCase();
const isOled = pt.includes("OLED");
let intScaleMults = "240p (×4.5 дробно), 720p (×1.5), 1080p (×1.0 нативно)";
if (r.cat === "4K") {
intScaleMults = "240p (×9 идеально!), 480p (×4.5), 720p (×3 идеально!), 1080p (×2 идеально!)";
} else if (r.cat === "5K8K" && r.res.includes("5120x2880")) {
intScaleMults = "240p (×12 идеально!), 480p (×6 идеально!), 720p (×4 идеально!), 1440p (×2 идеально!)";
} else if (r.cat === "2K" || r.res.includes("1440")) {
intScaleMults = "240p (×6 идеально!), 480p (×3 идеально!), 720p (×2 идеально!)";
}
const crtShaderVerdict = g.ppi >= 138
? `Эталон для шейдеров ЭЛТ-кинескопов (RetroArch CRT-Royale / Mega Bezel / Sony Trinitron Aperture Grille): высокая плотность ${g.ppi} PPI позволяет отрисовать настоящую апертурную решётку и сканлайны на субпиксельном уровне!`
: `Плотность ${g.ppi} PPI отлично подходит для лёгких сканлайн-фильтров (CRT-Geom / Lottes / Pixellate) в RetroArch, DuckStation и PCSX2`;
const pillarboxNote = isOled
? "При игре в классическом формате 4:3 боковые полосы Pillarbox полностью выключены (0.000 нит) — картинка сливается с тёмной комнатой как на настоящем ЭЛТ-телевизоре"
: "В эмуляторах 4:3 (RetroArch / PCSX2) рекомендуется включить декоративные боковые рамки (Mega Bezel Overlay) для равномерной засветки экрана";
return { intScaleMults, crtShaderVerdict, pillarboxNote };
}
function computeSoundbarAndSpeakerClearance(r) {
const g = computePhysicalSizeAndRetina(r);
const hm = String(r.h_mm || "");
const mNums = hm.match(/(\d+)\s*мм/g);
let minClearMm = 50, maxClearMm = 165;
if (mNums && mNums.length >= 2) {
const v1 = parseInt(mNums[0], 10);
const v2 = parseInt(mNums[1], 10);
minClearMm = Math.min(v1, v2);
maxClearMm = Math.max(v1, v2);
} else if (String(r.ergo || "").toLowerCase().includes("только наклон")) {
minClearMm = 72;
maxClearMm = 72;
}
const fitCreative = maxClearMm >= 75 ? "Проходит под экран (высота 68–75 мм)" : "Перекроет нижнюю рамку (нужен VESA-кронштейн)";
const fitLeviathan = maxClearMm >= 84 ? "Проходит под экран (высота 71–84 мм)" : "Впритык к нижней рамке (лучше поднять на VESA)";
const fitSonosBeam = maxClearMm >= 72 ? "Проходит под экран (высота 69 мм)" : "Требуется подъём экрана";
const deskSideLeftRightCm = Math.max(0, Math.round((120 - g.widthCm) / 2));
const fitBookshelf20 = deskSideLeftRightCm >= 16
? `На столе 120 см остаётся по ~${deskSideLeftRightCm} см слева и справа — колонки 2.0 (Edifier MR4 / R1280DB шириной 14–15 см) встают по бокам без перекрытия экрана`
: `Ширина экрана ${g.widthCm} см: на столе 120 см остаётся по ~${deskSideLeftRightCm} см сбоку — для акустики 2.0 (Edifier MR4 / R1280DB) используйте боковые настольные струбцины-стойки или низкопрофильный саундбар под экран`;
return { minClearMm, maxClearMm, fitCreative, fitLeviathan, fitSonosBeam, fitBookshelf20 };
}
function computeChromaAndBitDepthGpuAudit(r) {
const bw = computeSignalBandwidthAndCableAudit(r);
const gbps = bw.rawGbps10Bit;
const ports = String(r.ports || "");
const hasDp21 = /DP\s*2\.1|DisplayPort\s*2\.1|UHBR/i.test(ports);
let gtx10Verdict = "Полные 10-bit RGB 4:4:4 без сжатия (до 25.92 Гбит/с по DP 1.4 HBR3)";
if (gbps > 25.92) {
const safeHzGtx = Math.max(60, Math.floor((25.92 / gbps) * r.max_hz / 10) * 10);
gtx10Verdict = `Видеокарты GTX 10xx / 16xx / RX 580 не поддерживают DSC: на полной частоте ${r.max_hz} Гц драйвер сбросит цвет в 8-bit или YCbCr 4:2:2 (размытые цветные буквы!) — для чистых 10-bit RGB 4:4:4 выставьте частоту ~${safeHzGtx} Гц`;
}
const rtx2040Verdict = gbps <= 25.92
? "Честные 10-bit RGB 4:4:4 без сжатия (Uncompressed) на полной частоте"
: "Полные 10-bit RGB 4:4:4 на максимальной частоте через визуально безпотерьное сжатие VESA DSC 1.2a (3:1)";
const rtx50Verdict = (hasDp21 || gbps <= 25.92)
? "Нативные 10-bit RGB 4:4:4 БЕЗ сжатия DSC (0.0 сек чёрного экрана при Alt+Tab!)"
: "Полные 10-bit RGB 4:4:4 через аппаратный блок DSC (поддержка всех 4 выходов на RTX 5000 / RX 9000)";
return { gbps, gtx10Verdict, rtx2040Verdict, rtx50Verdict };
}
function computeNightDarkRoomScore(r) {
const sdrMin = Number(r.sdr_min) || 20;
const pt = String(r.ptype || "").toUpperCase();
const isOled = pt.includes("OLED");
const hasFald = Number(r.zones) >= 384;
const isVa = pt.includes("VA") && Number(r.cr) >= 2500;
const isLowGlow = isOled || hasFald || isVa;
const isNightReady = sdrMin <= 18 && isLowGlow;
let score = isOled ? 98 : (hasFald ? 91 : (isVa ? 86 : 70));
if (sdrMin <= 15) score = Math.min(99, score + 3);
else if (sdrMin >= 25) score -= 12;
return { sdrMin, isLowGlow, isNightReady, score };
}
function computeLinuxWaylandAndSteamosAudit(r) {
const fv = computeFovAndWorkspace(r);
const scalePct = fv.scalePct;
const waylandScaleVerdict = (scalePct === 100 || scalePct === 200)
? `Целочисленный масштаб ${scalePct}%: 100% нативная совместимость со всеми окружениями Linux (KDE Plasma 6, GNOME 47+, Hyprland, Sway и старыми X11-приложениями) без нагрузки на композитор`
: `Дробный масштаб ${scalePct}%: используйте современный сеанс Wayland (KDE Plasma 6.2+ или GNOME 47+ с включённым экспериментальным ключом scale-monitor-framebuffers) с протоколом wp-fractional-scale-v1 для чёткого рендера без мыла XWayland`;
const linuxHdrVrrNote = `Поддержка VRR и HDR в Linux / SteamOS: переменная частота Adaptive-Sync (48–${r.max_hz} Гц) работает «из коробки» в KDE Plasma 6 и игровом микрокомпозиторе Valve Gamescope (флаги --adaptive-sync --hdr-enabled с драйвером Mesa RADV / NVIDIA 565+)`;
return { scalePct, waylandScaleVerdict, linuxHdrVrrNote };
}
function computePipPbpSplitEquivalents(r) {
const g = computePhysicalSizeAndRetina(r);
const halfW = Number((g.widthCm / 2).toFixed(1));
const fullH = g.heightCm;
const halfDiagInch = Number((Math.sqrt(halfW * halfW + fullH * fullH) / 2.54).toFixed(1));
let pbpResStr = "1280×1440 (два окна 8:9)";
let pbpVerdict = `В режиме PbP 50/50 экран делится на две половинки по ${halfDiagInch}″ (${halfW}×${fullH} см, ${pbpResStr})`;
if (r.aspect === "32:9") {
pbpResStr = r.cat === "5K8K" ? "2× 3840×2160 (два 4K экрана 16:9)" : "2× 2560×1440 (два полноценных 2K QHD экрана 16:9)";
pbpVerdict = `Идеальный бесшовный двухмониторный сетап: в режиме PbP 50/50 панель физически равна двум классическим ${halfDiagInch}″ мониторам 16:9 (${halfW}×${fullH} см каждый, ${pbpResStr}) вообще без центральной пластиковой рамки!`;
} else if (r.aspect === "21:9") {
pbpResStr = "2× 1720×1440 (или асимметрично 2560×1440 + 880×1440)";
pbpVerdict = `Удобный мульти-источник 21:9: в режиме PbP 50/50 вы получаете два квадратных экрана по ${halfDiagInch}″ (${halfW}×${fullH} см, ${pbpResStr}) для одновременного вывода ПК + MacBook / PS5`;
} else if (r.cat === "4K" || r.cat === "5K8K") {
pbpResStr = "2× 1920×2160 (PbP) или 4× 1920×1080 Full HD";
pbpVerdict = `Высокое разрешение 4K позволяет использовать режим «Картинка-в-картинке» (PiP 720p/1080p окно в углу площадью ~${Math.round(g.widthCm * 0.28)}×${Math.round(g.heightCm * 0.28)} см без потери четкости) или PbP ${pbpResStr}`;
}
return { halfW, fullH, halfDiagInch, pbpResStr, pbpVerdict };
}
function computeHandheldAndMiniPcDockAudit(r) {
const dk = computeDockAndAudioAudit(r);
const pdWatts = dk.pdWatts;
const handheldVerdict = pdWatts >= 65
? `Прямой док в 1 кабель USB-C (PD ${pdWatts}W): подключите Steam Deck OLED, ASUS ROG Ally X, Lenovo Legion Go или Nintendo Switch 2 одним комплектным кабелем Type-C — консоль получит максимальный режим питания (30W Turbo) + вывод 120–144 Гц VRR + подключённую к монитору клавиатуру и мышь!`
: (pdWatts >= 45
? `Совместим по 1 кабелю USB-C (PD ${pdWatts}W): полностью заряжает Steam Deck OLED и Nintendo Switch 2 при выводе картинки 120 Гц`
: `Для подключения Steam Deck OLED / ASUS ROG Ally X / Legion Go / Switch 2 используйте компактную док-станцию USB-C → HDMI 2.1 / DP 1.4 (например, Ugreen / Baseus 6-in-1 с проходной зарядкой PD 100W) — монитор примет чистый сигнал 120–144 Гц с VRR`);
return { pdWatts, handheldVerdict };
}
function computeTaaDlaaClarityAudit(r) {
const g = computePhysicalSizeAndRetina(r);
const ppi = g.ppi;
const ppd65 = Number((ppi * 0.4466).toFixed(1));
let taaScore = 78;
let sharpnessRec = "Включите фильтр резкости драйвера (NVIDIA Image Scaling Sharpening / AMD Radeon Image Sharpening CAS) на 25–30%";
if (ppi >= 155) {
taaScore = 98;
sharpnessRec = `Сверхвысокая угловая плотность (${ppd65} пикс/град при 65 см, ${ppi} PPI): временное сглаживание TAA и апскейлеры DLSS 4 / FSR 4 работают из плотной сетки сэмплирования — ветки деревьев, провода и трава в Unreal Engine 5 выглядят бритвенно чётко даже без дополнительного шарпинга (0–10%)`;
} else if (ppi >= 105) {
taaScore = 88;
sharpnessRec = `Оптимальная угловая плотность (${ppd65} пикс/град при 65 см, ${ppi} PPI): отличная чёткость с DLAA и DLSS 4 Transformer Quality; чтобы полностью убрать мягкость TAA в движении, выставьте ползунок резкости CAS / DLSS Sharpness на 15–20%`;
} else {
taaScore = 75;
sharpnessRec = `Угловая плотность ${ppd65} пикс/град (${ppi} PPI): классическое сглаживание TAA в современных играх может слегка «мылить» дальние планы — рекомендуется включать режим DLAA (или DLDSR 1.78x в драйвере NVIDIA) + резкость Radeon CAS / NVIDIA Sharpening на 25–35%`;
}
return { ppi, ppd65, taaScore, sharpnessRec };
}
function computeVramUsageAndGpuTierAudit(r) {
const cat = r.cat;
const g = computePhysicalSizeAndRetina(r);
const areaCm2 = Math.round(g.widthCm * g.heightCm);
const vs24Pct = Math.round(((areaCm2 - 1580) / 1580) * 100);
const vs27Pct = Math.round(((areaCm2 - 2010) / 2010) * 100);
let esportsGb = "4.5–6.0 ГБ";
let aaaUltraGb = "8.5–10.5 ГБ";
let aaaRtFgGb = "10.5–12.0 ГБ";
let minVramRec = "8–12 ГБ VRAM (RTX 4060 / 5060 / RX 7600 XT и выше)";
if (cat === "2K") {
esportsGb = "5.5–7.2 ГБ";
aaaUltraGb = "10.5–12.8 ГБ";
aaaRtFgGb = "12.5–15.2 ГБ";
minVramRec = "Минимум 12 ГБ, оптимально 16 ГБ VRAM (RTX 4070 Super / 4070 Ti Super / 5070 Ti / RX 7800 XT / 9070 XT) — на 8 ГБ картах в 2K QHD с генерацией кадров возможны статтеры";
} else if (cat === "UW") {
esportsGb = "6.2–8.0 ГБ";
aaaUltraGb = "11.5–13.8 ГБ";
aaaRtFgGb = "13.5–16.0 ГБ";
minVramRec = "Рекомендуется 16 ГБ VRAM (3440×1440 / 5120×1440 содержит на 34–100% больше пикселей, чем стандартный 2K QHD)";
} else if (cat === "4K") {
esportsGb = "7.0–9.0 ГБ";
aaaUltraGb = "13.5–16.5 ГБ";
aaaRtFgGb = "16.0–20.5 ГБ";
minVramRec = "Строго от 16 ГБ до 24–32 ГБ VRAM (RTX 4070 Ti Super / 4080 Super / 4090 / 5080 / 5090 / RX 7900 XTX) — буфер кадра 4K + Path Tracing + DLSS Frame Gen требуют +3.5 ГБ видеопамяти";
} else if (cat === "5K8K") {
esportsGb = "9.0–11.5 ГБ";
aaaUltraGb = "16.5–21.0 ГБ";
aaaRtFgGb = "20.0–26.0 ГБ";
minVramRec = "От 16–24 ГБ (для 5K с апскейлингом) до 24–32 ГБ VRAM (RTX 4090 / 5090 / Mac Studio Unified Memory)";
}
return { areaCm2, vs24Pct, vs27Pct, esportsGb, aaaUltraGb, aaaRtFgGb, minVramRec };
}
function computePhotoVideoDesignSuiteAudit(r) {
const srgb = Number(r.srgb) || 99;
const argb = Number(r.argb) || 85;
const dci = Number(r.dci) || 92;
const is10Bit = String(r.bit_pwm || "").includes("10-bit");
const hasGoodCalib = String(r.calib || "").includes("1.") || String(r.calib || "").includes("0.");
const figmaScore = Math.min(99, Math.round(72 + (srgb >= 99 ? 14 : 6) + (hasGoodCalib ? 10 : 4) + (r.cat === "4K" || r.cat === "5K8K" ? 4 : 0)));
const photoPrintScore = Math.min(99, Math.round(45 + (argb >= 97 ? 42 : (argb >= 92 ? 32 : (argb >= 88 ? 22 : 12))) + (hasGoodCalib ? 8 : 3) + (is10Bit ? 4 : 0)));
const resolveVideoScore = Math.min(99, Math.round(48 + (dci >= 98 ? 34 : (dci >= 94 ? 26 : 16)) + (r.hdr >= 1000 || String(r.ptype || "").includes("OLED") ? 12 : 4) + (is10Bit ? 5 : 0)));
const printVerdict = argb >= 95
? `Профессиональный охват ${argb}% Adobe RGB: полностью перекрывает полиграфическую триаду CMYK (ISO Coated v2 / FOGRA39) для допечатной подготовки в Photoshop и Lightroom`
: `Охват Adobe RGB составляет ${argb}%: отлично подходит для цифровой фотографии и соцсетей (sRGB / Display P3), но для контроля голубых/изумрудных оттенков офсетной печати CMYK лучше ориентироваться на программную цветопробу (Soft Proofing)`;
const videoVerdict = dci >= 96 && (r.hdr >= 800 || String(r.ptype || "").includes("OLED"))
? `Охват ${dci}% DCI-P3 + честный HDR (${r.hdr} нит): готов для коммерческого цветогрейдинга SDR (Rec.709 Gamma 2.4) и HDR (PQ ST.2084) в DaVinci Resolve и Premiere Pro`
: `Охват ${dci}% DCI-P3 (${is10Bit ? "10-bit" : "8-bit"}): полностью закрывает монтаж SDR-видео Rec.709 для YouTube / Telegram и любительский грейдинг в DaVinci Resolve`;
return { figmaScore, photoPrintScore, resolveVideoScore, printVerdict, videoVerdict };
}
function computeAudioLipSyncAndDacAudit(r) {
const ports = String(r.ports || "").toLowerCase();
const spk = String(r.spk || "");
const hasEarc = ports.includes("earc") || spk.toLowerCase().includes("earc");
const has35mm = ports.includes("3.5") || spk.includes("3.5");
const hasSpk = Boolean(r.has_spk);
const dacLatencyMs = hasEarc ? 0.8 : 1.9;
const snrDb = (r.tier.startsWith("S") || hasEarc) ? 94 : 89;
const lipSyncVerdict = `Задержка декодирования звука скалером (HDMI/DP → ЦАП 3.5 мм): ~${dacLatencyMs} мс — идеальная синхронизация Lip-Sync с движением губ и выстрелами на экране (без рассинхрона Bluetooth-наушников 120–180 мс)`;
const consoleAudioNote = hasEarc
? "Поддержка HDMI eARC + выход 3.5 мм: позволяет напрямую подключить саундбар Dolby Atmos или колонки при игре на PS5 / PS5 Pro / Xbox (у которых нет оптического выхода SPDIF)"
: (has35mm
? "Выход 3.5 мм (ЦАП ~" + snrDb + " дБ SNR, рассчитан на наушники 16–32 Ом и активную акустику 2.0): решает проблему вывода звука с консолей PS5 / Xbox и ТВ-приставок"
: "Аудиовыход 3.5 мм не заявлен: для вывода звука с ПК или PS5 используйте USB-ЦАП (UAC1) или геймпад DualSense");
const groundLoopTip = "Защита от фонового гула (Ground Loop 50 Гц): если активные колонки питаются от одного сетевого фильтра с ПК и фонят через 3.5 мм монитора — поставьте пассивный гальванический изолятор Ground Loop Isolator 3.5 мм (~350 ₽) или подключите колонки к USB-ЦАП ПК";
return { hasSpk, hasEarc, has35mm, dacLatencyMs, snrDb, lipSyncVerdict, consoleAudioNote, groundLoopTip };
}
function computeStandWobbleStabilityAudit(r) {
const eg = String(r.ergo || "").toLowerCase();
const hasFullErgo = eg.includes("высота") || eg.includes("полная") || eg.includes("газлифт");
const hasFlatBase = isFlatCompactBase(r);
const diag = Number(r.diag) || 27;
let wobbleScore = hasFullErgo ? 88 : 70;
if (hasFlatBase) wobbleScore += 5;
if (diag >= 34) wobbleScore -= 7;
else if (diag <= 25) wobbleScore += 5;
wobbleScore = Math.max(62, Math.min(97, wobbleScore));
const dampTimeSec = Number(((105 - wobbleScore) * 0.018).toFixed(2));
const stabilityVerdict = wobbleScore >= 85
? `Высокая механическая жёсткость (${wobbleScore}/100, затухание колебаний ~${dampTimeSec} сек): массивная стальная колонна и устойчивое основание гасят вибрации стола при резких фликах мышью в CS2 / Valorant`
: `Средняя жёсткость комплектной ножки (${wobbleScore}/100, затухание ~${dampTimeSec} сек): при игре на низкой сенсе (Low-Sens 400–800 DPI с широкими рывками рукой) на шатком столе возможна микро-раскачка — рекомендуется настольный газлифт VESA`;
const vesaDecoupleTip = "Совет для киберспорта: установка монитора на независимый кронштейн-газлифт VESA убирает передачу импульса от коврика мыши на основание монитора и освобождает 100% площади под клавиатуру под углом 45°";
return { wobbleScore, dampTimeSec, stabilityVerdict, vesaDecoupleTip };
}
function renderOemAndYearAnalyticsDashboard() {
const container = document.getElementById("divOemAnalyticsDashboard");
if (!container) return;
const total = DB.catalog.length;
const makers = [
{ key: "BOE", title: "BOE Technology (ADS-IPS / Oxide / Mini-LED)", match: p => p.includes("BOE") || p.includes("MV2") || p.includes("ME2") || p.includes("NF") },
{ key: "CSOT", title: "TCL CSOT (Fast HVA / HFS-IPS / Mini-LED)", match: p => p.includes("CSOT") || p.includes("TCL") || p.includes("SG2") || p.includes("HVA") },
{ key: "AUO", title: "AU Optronics (AHVA Fast IPS / AmLED)", match: p => p.includes("AUO") || p.includes("M270") || p.includes("M240") || p.includes("M250") || p.includes("M320") },
{ key: "LG Display", title: "LG Display (WOLED Tandem / Nano IPS)", match: p => p.includes("LG") || p.includes("LM2") || p.includes("LM3") || p.includes("LW") || p.includes("WOLED") },
{ key: "Samsung Display", title: "Samsung Display (QD-OLED Gen 3/4/Penta)", match: p => p.includes("SAMSUNG") || p.includes("CY-") || p.includes("QD-OLED") || p.includes("LTM") },
{ key: "Innolux", title: "Innolux / HKC / Sharp (AAS-IPS / IGZO)", match: p => p.includes("INNOLUX") || p.includes("HKC") || p.includes("M280") || p.includes("SHARP") || p.includes("SN") }
];
const makerStats = makers.map(m => {
const items = DB.catalog.filter(r => m.match((String(r.pmodel || "") + " " + String(r.ptype || "")).toUpperCase()));
const cnt = items.length;
const pct = Math.round((cnt / Math.max(1, total)) * 100);
const avgHand = cnt ? Math.round(items.reduce((s, x) => s + x.hand, 0) / cnt) : 0;
const avgGtg = cnt ? (items.reduce((s, x) => s + Number(x.gtg80 || 2.5), 0) / cnt).toFixed(2) : "0.00";
return { ...m, cnt, pct, avgHand, avgGtg };
});
const years = [2026, 2025, 2024];
const yearStats = years.map(y => {
const items = DB.catalog.filter(r => (y === 2024 ? Number(r.year) <= 2024 : Number(r.year) === y));
const cnt = items.length;
const avgHz = cnt ? Math.round(items.reduce((s, x) => s + Number(x.max_hz || 165), 0) / cnt) : 0;
const avgHand = cnt ? Math.round(items.reduce((s, x) => s + x.hand, 0) / cnt) : 0;
return { label: y === 2024 ? "2023–2024 гг." : `${y} г.`, cnt, avgHz, avgHand };
});
container.innerHTML = `<div class="oem-analytics-card p-3.5 rounded-xl space-y-3 shadow-sm">
<div class="flex flex-wrap items-center justify-between gap-2">
<div class="font-extrabold text-indigo-950 text-xs">Живая аналитика базы (${total.toLocaleString("ru-RU")} моделей): рыночные доли 6 фабрик матриц и динамика поколений 2023–2026 гг.</div>
<span class="text-[11px] text-slate-600">Нажмите на любую фабрику матриц для фильтрации каталога в 1 клик</span>
</div>
<div class="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-2 text-[11px]">
${makerStats.map(ms => `
<div data-oem-filter-q="${ms.key}" class="btn-oem-dash-filter p-2.5 rounded-lg border border-indigo-200 bg-indigo-50/40 hover:bg-indigo-100/70 cursor-pointer transition space-y-1">
<div class="font-extrabold text-indigo-950">${ms.key} <span class="text-indigo-700">(${ms.cnt} мод. / ~${ms.pct}%)</span></div>
<div class="text-[10px] text-slate-600 leading-tight">${ms.title.split("(")[1] ? "(" + ms.title.split("(")[1] : ms.title}</div>
<div class="text-[10px] font-semibold text-emerald-800">Ср. GtG: ~${ms.avgGtg} мс • ~${ms.avgHand.toLocaleString("ru-RU")} ₽</div>
</div>`).join("")}
</div>
<div class="grid grid-cols-1 md:grid-cols-3 gap-2 text-[11px] pt-1">
${yearStats.map(ys => `
<div class="p-2 rounded-lg border border-slate-200 bg-slate-50 flex items-center justify-between">
<div><strong>Поколение ${ys.label}:</strong> ${ys.cnt.toLocaleString("ru-RU")} моделей</div>
<div class="text-[10px] font-bold text-slate-700">Ср. частота: ${ys.avgHz} Гц • Ср. цена: ${ys.avgHand.toLocaleString("ru-RU")} ₽</div>
</div>`).join("")}
</div>
</div>`;
container.querySelectorAll(".btn-oem-dash-filter").forEach(card => {
card.addEventListener("click", () => {
const q = card.dataset.oemFilterQ || "";
document.getElementById("fltSearch").value = q;
document.querySelector('[data-tab="secCatalog"]').click();
renderCatalog();
showToast(`Отфильтрованы мониторы на матрицах фабрики: ${q}`);
});
});
}
function computeHiDpiAndFontHeightMm(r) {
const g = computePhysicalSizeAndRetina(r);
const fv = computeFovAndWorkspace(r);
const capHeightPx = Math.round(10 * (fv.scalePct / 100));
const capHeightMm = Number((capHeightPx * g.dotPitchMm).toFixed(2));
const win11ScalingNote = fv.scalePct === 100
? "Нативный масштаб 100% (1:1 без дробной интерполяции): даже старые программы Win32 / 1С / CAD отображают шрифты идеально резко"
: (fv.scalePct >= 150
? `Масштаб ${fv.scalePct}% HiDPI (${g.ppi} PPI): каждая буква строится из удвоенной сетки пикселей — шрифты выглядят как полиграфическая печать (для старых программ включите «Переопределение масштабирования DPI -> Система (расширенная)»)`
: `Дробный масштаб ${fv.scalePct}% (${g.ppi} PPI): в современном интерфейсе Windows 11 и браузерах чёткость отличная; для устранения мыла в старых Win32-приложениях включите «Исправлять размытость в приложениях»`);
const macHiDpiNote = g.ppi >= 200
? `Эталонный Apple Retina 2x (${g.ppi} PPI): нативная работа macOS в режиме 2560×1440 HiDPI без нагрузки на GPU`
: (g.ppi >= 135
? `Отличный 4K HiDPI для macOS (${g.ppi} PPI): выберите в настройках дисплея Mac режим «Выглядит как 2560×1440» или «3008×1692»`
: `Плотность ${g.ppi} PPI: в macOS по умолчанию отключено субпиксельное сглаживание — установите бесплатную утилиту BetterDisplay и активируйте ползунок «HiDPI Mode» для гладких шрифтов`);
return { ppi: g.ppi, scalePct: fv.scalePct, capHeightMm, win11ScalingNote, macHiDpiNote };
}
function buildHiDpiScalingCardHtml(r) {
const h = computeHiDpiAndFontHeightMm(r);
return `<div class="hidpi-scaling-card p-3 rounded-xl space-y-2 shadow-sm">
<div class="hidpi-scaling-title font-bold text-xs">Аудит масштабирования Windows ClearType / macOS HiDPI и физического размера букв (${h.ppi} PPI, масштаб ${h.scalePct}%):</div>
<div class="grid grid-cols-1 md:grid-cols-3 gap-2 text-[11px]">
<div class="hidpi-scaling-item p-2 rounded-lg">
<strong>Физический размер шрифта (10pt UI):</strong><br/>
Высота заглавной буквы: <strong>~${h.capHeightMm} мм</strong> (при рекомендуемом масштабе <strong>${h.scalePct}%</strong>)
</div>
<div class="hidpi-scaling-item p-2 rounded-lg">
<strong>Поведение в Windows 11 (Win32 / DPI):</strong><br/>
${h.win11ScalingNote}.
</div>
<div class="hidpi-scaling-item p-2 rounded-lg">
<strong>Поведение в macOS (Retina / BetterDisplay):</strong><br/>
${h.macHiDpiNote}.
</div>
</div>
</div>`;
}
function compute3dColorVolumeAndDilution(r) {
const apl = parseHdrAplValues(r);
const pt = String(r.ptype || "").toUpperCase();
const dci = Number(r.dci) || 95;
const rgbRatioPct = Math.max(45, Math.min(100, Math.round((apl.pRgb / Math.max(250, apl.p10)) * 100)));
const isQd = pt.includes("QD-OLED") || pt.includes("QUANTUM") || String(r.spec_eye || "").toLowerCase().includes("квантов");
const isWoled = pt.includes("WOLED");
const dilutionExplain = isQd
? `Слой квантовых точек (Quantum Dot) без дополнительного белого субпикселя: чистая цветовая яркость RGB составляет ~${apl.pRgb} нит (${rgbRatioPct}% от белого окна) — неоновые вывески, пламя и закаты в HDR сохраняют 100% сочность без выбеливания`
: (isWoled
? `Структура с белым субпикселем (W): на пиковой яркости >800 нит белый субпиксель помогает набрать общую яркость бликов, а чистая цветовая яркость RGB составляет ~${apl.pRgb} нит`
: `Широкий охват ${dci}% DCI-P3 с цветовой яркостью чистых RGB ~${apl.pRgb} нит: естественная насыщенность в SDR и HDR`);
const volumeScore = Math.max(60, Math.min(99, Math.round((dci * 0.65) + Math.min(34, apl.pRgb / 32))));
return { pRgb: apl.pRgb, p10: apl.p10, rgbRatioPct, volumeScore, dilutionExplain };
}
function computeSeasonalBuyCalendar(r) {
const isCn = !r.is_ru;
const minRub = Number(r.min_rub) || Math.round(r.rub * 0.91);
const diffFromMinPct = Math.round(((r.rub - minRub) / Math.max(1000, minRub)) * 100);
const pricePosition = diffFromMinPct <= 5
? `Сейчас отличная цена: текущая витрина (${r.rub.toLocaleString("ru-RU")} ₽) находится вблизи исторического минимума (~${minRub.toLocaleString("ru-RU")} ₽)`
: `Текущая витрина (${r.rub.toLocaleString("ru-RU")} ₽) на ${diffFromMinPct}% выше исторического минимума (~${minRub.toLocaleString("ru-RU")} ₽) — можно ловить купон продавца или распродажу`;
const calendarAdvice = isCn
? "Календарь заказа из КНР (Ozon Global): лучшие цены — 18 июня (618), 11 ноября (11.11) и март–апрель. Внимание: избегайте заказа в период Китайского Нового года (конец января – середина февраля), когда склады в Шэньчжэне не отгружают посылки 2–3 недели"
: "Календарь розницы РФ (DNS / Ситилинк / Склад РФ): быстрая доставка 1–3 дня в любой месяц года; самые выгодные волны скидок — ноябрь (Чёрная пятница), февраль и конец августа";
return { minRub, diffFromMinPct, pricePosition, calendarAdvice };
}
let activeScenarioPresetKey = "";
const SCENARIO_PRESETS = [
{ key: "esports_pro", icon: "", title: "Киберспорт 240–540 Гц", desc: "Минимальный GtG и сквозной лаг для CS2 / Valorant", fn: r => r.max_hz >= 240 && r.gtg80 <= 2.5 && !r.tier.startsWith("E") },
{ key: "hdr_cinema", icon: "", title: "HDR-Кино и ААА в темноте", desc: "OLED или Mini-LED 500+ зон с глубоким чёрным", fn: r => (r.zones >= 500 || String(r.ptype).includes("OLED")) && (r.hdr >= 800 || String(r.ptype).includes("OLED")) },
{ key: "work_code", icon: "", title: "Код, Таблицы и Игры 10+ ч", desc: "Чёткий RGB-текст, DC-Dimming и 0% риска выгорания", fn: r => computeCodingOfficeScore(r).isCodingReady && r.max_hz >= 144 },
{ key: "bright_room", icon: "", title: "Яркая комната с окном", desc: "Высокий запас яркости SDR ≥ 400 нит и антиблик", fn: r => Number(r.sdr_max) >= 400 && !String(r.ptype).includes("QD-OLED") },
{ key: "ps5_console", icon: "", title: "Топ под PS5 Pro / Xbox", desc: "Полный HDMI 2.1 (4K 120Hz HDR VRR)", fn: r => computeConsoleReadinessScore(r).isConsoleReady },
{ key: "value_30k", icon: "", title: "Народный Топ до 30 000 ₽", desc: "Лучшие модели Тир S/A до 30 тыс. ₽ на руки", fn: r => r.hand <= 30000 && (r.tier.startsWith("S") || r.tier.startsWith("A")) },
];
function renderScenarioPresetsBar() { return ""; }
function computeStreamingAndCaptureAudit(r) {
const ports = String(r.ports || "").toUpperCase();
const hasHdmi21 = ports.includes("HDMI 2.1");
const diag = Number(r.diag) || 27;
const ct = String(r.coat || "").toLowerCase();
const isGlossy = ct.includes("глян") || ct.includes("gloss");
const captureVerdict = hasHdmi21
? `Полная совместимость с картами захвата HDMI 2.1 (Elgato 4K X / 4K Pro / AverMedia 2.1): при клонировании экрана в Windows 11 выберите «Масштабирование на ГП (GPU Scaling)», чтобы играть на мониторе при полных ${r.max_hz} Гц и одновременно отдавать 60/120 FPS в OBS на второй ПК`
: `При подключении через карту захвата (Elgato HD60 X / 4K60) подключите сам монитор к видеокарте по DisplayPort (${r.max_hz} Гц), а карту захвата — отдельным кабелем HDMI в режиме клонирования через ГП`;
const pipPbpVerdict = diag >= 31.5 || r.cat === "UW" || r.cat === "4K"
? "Поддерживаются аппаратные режимы PiP (Картинка в картинке) и PbP (Два источника рядом): удобно выводить игру с ПК/консоли и чат/OBS со второго устройства"
: "Оптимален для полноэкранного захвата сцены; для мониторинга чата OBS и донатов удобно поставить рядом вертикальный 24″ монитор";
const keyLightVerdict = isGlossy
? "Глянцевое покрытие: ставьте студийные софтбоксы / Elgato Key Light / кольцевую лампу под углом 35–45° сбоку от веб-камеры, чтобы лампа не отражалась в тёмных сценах"
: "Антибликовый диффузор эффективно рассеивает прямой свет кольцевой лампы и софтбоксов стримера без зеркальных бликов в кадре";
return { captureVerdict, pipPbpVerdict, keyLightVerdict };
}
function computeUniformityDseAndTintAudit(r) {
const pt = String(r.ptype || "").toUpperCase();
const zones = Number(r.zones) || 0;
const unifRaw = String(r.unif || "");
let score = 85;
let dseRisk = "Низкий риск DSE (чистое белое и серое поле без тёмных пятен на панорамах неба и футбольного газона)";
let tintAndGrey = "Перепад цветовой температуры по краям ΔC < 1.8 (отсутствие розового/зелёного тинта на белом листе)";
if (pt.includes("OLED")) {
score = 93;
dseRisk = "Эталонная однородность светлых и ярких сцен (самосветящаяся панель без диффузорных слоёв подсветки и без угловых пятен)";
tintAndGrey = "На 5% тёмно-сером поле возможна лёгкая вертикальная текстура (5% Grey Banding), которая выравнивается после первого автоматического цикла Pixel Cleaning";
} else if (zones >= 1000) {
score = 88;
dseRisk = `Плотная матрица Mini-LED (${zones} зон) с оптическим рассеивателем: равномерное поле без сетки диодов`;
tintAndGrey = "При проверке в ПВЗ выведите 20% серый и 100% белый фон — убедитесь в отсутствии локальных затемнений по самым углам рамки";
} else if (zones > 0 && zones < 1000) {
score = 81;
dseRisk = `Базовая сетка Mini-LED (${zones} зон): на сплошных серых заливках 20% Grey при включённом FALD возможен лёгкий рельеф зон (в SDR для работы с документами FALD лучше отключать)`;
}
return { score, dseRisk, tintAndGrey, unifRaw };
}
function computeBoxDimensionsAndLogistics(r) {
const g = computePhysicalSizeAndRetina(r);
const diag = Number(r.diag) || 27;
const ergo = String(r.ergo || "");
const isCurved = ergo.includes("1000R") || ergo.includes("1500R") || ergo.includes("1800R") || ergo.includes("800R");
const boxLenCm = Math.round(g.widthCm + (diag >= 31.5 ? 16 : 12));
const boxHeightCm = Math.round(g.heightCm + (diag >= 31.5 ? 15 : 12));
const boxDepthCm = isCurved ? (diag >= 34 ? 26 : 21) : (diag >= 31.5 ? 18 : 15);
const grossKg = Number((diag <= 25 ? 5.8 : (diag <= 27.6 ? 7.6 : (diag <= 32.5 ? 10.9 : (diag <= 35 ? 12.2 : 16.8)))).toFixed(1));
const transportAdvice = diag <= 27.6
? `Компактная коробка (${boxLenCm}×${boxHeightCm}×${boxDepthCm} см, вес ~${grossKg} кг): легко нести из ПВЗ в одной руке за штатную ручку и свободно помещается в багажник любого авто`
: (diag <= 32.5
? `Крупная коробка (${boxLenCm}×${boxHeightCm}×${boxDepthCm} см, вес ~${grossKg} кг): помещается в багажник или на заднее сиденье седана/кроссовера; нести из ПВЗ удобнее за боковые прорези или на такси`
: `Габаритный ультраширокий бокс (${boxLenCm}×${boxHeightCm}×${boxDepthCm} см, вес ~${grossKg} кг): толстый пенопластовый ложемент под изгиб — перевозите на заднем сиденье авто или со сложенной спинкой`);
const foamProtection = "Двухслойный демпфер из плотного формованного пенопласта (EPS) / сотового картона: при заказе через Ozon Global обязательно снимите распаковку на видео в ПВЗ";
return { boxLenCm, boxHeightCm, boxDepthCm, grossKg, transportAdvice, foamProtection };
}
function computePanelLotteryAudit(r) {
const pm = String(r.pmodel || "");
const cm = String(r.comm || "");
const hay = (pm + " " + cm).toLowerCase();
const hasLotteryKeyword = hay.includes("лотерея") || hay.includes("разные матрицы") || hay.includes("подмена") || pm.includes("/") || hay.includes("ревизи");
const pt = String(r.ptype || "").toUpperCase();
const isOled = pt.includes("OLED");
if (isOled) {
return {
isFixed: true,
score: 99,
statusLabel: "100% фиксированная матрица (0% риска лотереи)",
detail: "Панели Samsung Display (QD-OLED) и LG Display (WOLED) уникальны по диагонали и частоте — тихая подмена на другого OEM-поставщика физически невозможна",
pvzCheck: "Достаточно проверить целостность заводской пломбы и счётчик часов наработки (0–5 ч)"
};
}
if (hasLotteryKeyword) {
return {
isFixed: false,
score: 68,
statusLabel: "Внимание: возможна смена ревизии матрицы от партии к партии",
detail: `В разных партиях этой модели могут встречаться отличающиеся ревизии ЖК-ячейки (${pm}): скорость и контраст зависят от даты выпуска`,
pvzCheck: "Обязательно откройте Инженерное (Сервисное) меню в ПВЗ и сверьте строку Panel/LCM со спецификацией, а также проверьте дату производства на стикере коробки"
};
}
return {
isFixed: true,
score: 94,
statusLabel: "Стабильная OEM-спецификация матрицы (Высокая предсказуемость)",
detail: `Модель поставляется на фиксированной базовой ячейке ${extractCleanCellCode(pm)} без зафиксированных случаев ухудшения параметров в свежих партиях`,
pvzCheck: "Стандартный осмотр в ПВЗ: сверка индекса модели на коробке и быстрый прогон заливок RGB"
};
}
function computeCodingOfficeScore(r) {
const g = computePhysicalSizeAndRetina(r);
const eye = computeEyeSafeScore(r);
const sp = computeSubpixelAndClearType(r);
const pt = String(r.ptype || "").toUpperCase();
const d = computeDockHubAndAudioAudit(r);
const isOled = pt.includes("OLED");
const isRgbStripe = sp.layoutName.includes("RGB Stripe");
let score = 72;
const notes = [];
if (isRgbStripe) {
score += 10;
notes.push("Эталонная структура RGB Stripe (бритвенная резкость текста в IDE/Excel)");
} else if (sp.layoutName.includes("RGWB") || g.ppi >= 138) {
score += 6;
notes.push("Высокая плотность сглаживает субпиксельную структуру");
} else {
score -= 6;
notes.push("Нестандартная раскладка субпикселей (требуется MacType / ClearType)");
}
if (!isOled) {
score += 8;
notes.push("0% риска выгорания статических панелей кода и таблиц 12 ч/день");
} else {
score -= 4;
notes.push("При работе со статикой 10+ ч включите автоскрытие панели задач и тёмную тему IDE");
}
if (g.ppi >= 135) { score += 6; notes.push(`Высокая чёткость ${g.ppi} PPI`); }
else if (g.ppi >= 105) { score += 3; notes.push(`Оптимальные ${g.ppi} PPI`); }
if (eye.isEyeSafe) { score += 4; }
if (d.pdWatts >= 60 || r.has_kvm) { score += 3; notes.push("Удобный USB-C / KVM для рабочего ноутбука"); }
score = Math.max(54, Math.min(99, score));
const isCodingReady = score >= 88 && !isOled && isRgbStripe;
return { score, isCodingReady, notes: notes.join(" • ") };
}
function computeGpuDriverBlurBustersRecipe(r) {
const hz = Math.max(60, Number(r.max_hz) || Number(r.hz) || 144);
const exactFpsCap = Math.max(57, Math.round(hz - (hz * (hz / 3600))));
const bp = String(r.bit_pwm || "");
const colorDepthSetting = bp.includes("10-bit")
? "Формат цвета: RGB • Динамический диапазон: Полный (0–255) • Глубина цвета: 10 bpc (10-бит)"
: "Формат цвета: RGB • Динамический диапазон: Полный (0–255) • Глубина цвета: 8 bpc + Dithering";
const vrrDriverRecipe = `В панели NVIDIA / AMD: G-Sync / FreeSync = ВКЛ • V-Sync в драйвере = ВКЛ (в настройках самой игры V-Sync = ВЫКЛ!) • Лимит кадров (Max Frame Rate / RTSS) = ровно ${exactFpsCap} FPS (или включите NVIDIA Reflex / AMD Anti-Lag 2, который сам ограничит FPS до ~${exactFpsCap} к/с)`;
return { hz, exactFpsCap, colorDepthSetting, vrrDriverRecipe };
}
function renderHallOfFameRecordsDashboard() {
const box = document.getElementById("divHallOfFameRecordsBar");
if (!box) return;
const fastest = DB.catalog.slice().sort((a, b) => (b.max_hz - a.max_hz) || (a.gtg80 - b.gtg80))[0];
const brightest = DB.catalog.slice().sort((a, b) => ((b.hdr || b.sdr_max) - (a.hdr || a.sdr_max)))[0];
const mostZones = DB.catalog.filter(x => x.zones < 100000).sort((a, b) => (b.zones - a.zones) || (b.hdr - a.hdr))[0];
const bestValueDjun = DB.catalog.filter(x => String(x.rev_auth || "").includes("Джун") && x.tier.startsWith("S")).sort((a, b) => a.hand - b.hand)[0] || DB.catalog[0];
const recs = [
{ icon: "", title: "Рекорд частоты и скорости", m: fastest, metric: `${fastest.max_hz} Гц • GtG ${fastest.gtg80} мс` },
{ icon: "", title: "Рекорд яркости HDR", m: brightest, metric: `Пик ${brightest.hdr || brightest.sdr_max} нит` },
{ icon: "", title: "Рекорд зон Mini-LED FALD", m: mostZones, metric: `${mostZones.zones} зон • ${mostZones.hdr} нит` },
{ icon: "", title: "Выбор Джуна (Тир S, выгода)", m: bestValueDjun, metric: `${bestValueDjun.hand.toLocaleString("ru-RU")} ₽ на руки` },
];
box.innerHTML = `<div class="winui-summary-strip rounded-xl p-2.5 text-xs">
<div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-2">
${recs.map(rc => `<button type="button" data-hof-mdl="${rc.m.id}" class="hof-mdl-btn text-left p-2 rounded-lg bg-white/10 hover:bg-white/20 border border-white/15 transition flex items-center justify-between gap-2">
<div>
<div class="text-[10px] text-amber-300 font-bold">${rc.icon} ${rc.title}</div>
<div class="font-extrabold text-white underline">${rc.m.brand} ${rc.m.model}</div>
</div>
<div class="text-right">
<div class="font-bold text-emerald-300 whitespace-nowrap">${rc.metric}</div>
<div class="text-[10px] text-slate-300">${rc.m.hand.toLocaleString("ru-RU")} ₽</div>
</div>
</button>`).join("")}
</div>
</div>`;
box.querySelectorAll(".hof-mdl-btn").forEach(btn => {
btn.addEventListener("click", () => openModelModal(Number(btn.dataset.hofMdl)));
});
}
function isWhiteOrSilverModel(r) {
const s = (r.brand + " " + r.model + " " + r.comm + " " + r.ergo).toLowerCase();
return s.includes("white") || s.includes("белый") || s.includes("белом") || s.includes(" серебр") ||
s.includes("silver") || s.includes(" ice") || s.includes("-w") || s.includes("34c2a") ||
s.includes("27c2a") || s.includes("kuycon") || s.includes("mateview") || s.includes("alienware aw2725df") ||
s.includes("g80sd") || s.includes("evnia");
}
function hasFlatCompactBase(r) {
const e = String(r.ergo || "").toLowerCase();
return !e.includes("v-образн") && !e.includes("26–31") && !e.includes("широкая лапа");
}
function computeOffAxisViewingAngles(r) {
const pt = String(r.ptype || "").toUpperCase();
const diag = Number(r.diag) || 27;
const ergo = String(r.ergo || "");
const isCurved = ergo.includes("1000R") || ergo.includes("1500R") || ergo.includes("1800R") || ergo.includes("800R");
if (pt.includes("OLED")) {
return {
ret30: "98% контраста и 99% точности цвета (ΔE < 0.8)",
ret45: "95% контраста без сдвига гаммы (эталон 178°)",
glowBehavior: "Полное отсутствие углового свечения IPS Glow и сдвига гаммы VA — картинка идеальна даже при просмотре вдвоём с дивана под углом 45–60°",
angleScore: 99
};
}
if (pt.includes("VA")) {
return {
ret30: "72% контраста (умеренное высветление полутонов Gamma Shift)",
ret45: "48% контраста (заметно падение насыщенности и высветление теней)",
glowBehavior: isCurved
? `Изгиб экрана компенсирует углы обзора матрицы HVA с места пользователя (края находятся под прямым углом к глазам), но для просмотра вдвоём сбоку лучше садиться по центру`
: (diag >= 31.5
? "На крупной плоской диагонали 32″+ с расстояния <65 см края матрицы VA видны под углом ~28° (возможно лёгкое высветление чёрного по самым углам — садитесь на дистанции 75–80 см)"
: "Отличный глубокий чёрный прямо перед экраном, при отклонении головы >30° тени становятся чуть светлее без паразитного цветного Glow"),
angleScore: isCurved ? 84 : 76
};
}
return {
ret30: "89% сохранения цветового тона и гаммы (стабильная кривая 2.2)",
ret45: "82% сохранения цвета (на тёмном фоне под диагональным углом проявляется мягкий IPS Glow)",
glowBehavior: "Широкие углы обзора по цвету и гамме (отлично подходит для работы с графикой, таблицами и просмотра вдвоём), в полной темноте не смотрите на экран сверху-сбоку во избежание углового свечения поляризатора",
angleScore: 90
};
}
function computeColdWarmupDrift(r) {
const pt = String(r.ptype || "").toUpperCase();
const gtgWarm = Number(r.gtg80) || 2.5;
if (pt.includes("OLED")) {
return {
coldGtg: `${gtgWarm} мс (0% замедления)`,
warmGtg: `${gtgWarm} мс (с 1-й секунды)`,
warmupMin: "0 минут (прогрев не требуется)",
pvzAdvice: "Органические светодиоды не имеют вязкого жидкого кристалла — скорость 0.1 мс максимальна сразу при включении даже в прохладном ПВЗ зимой"
};
}
const isVa = pt.includes("VA");
const coldMultiplier = isVa ? 1.85 : 1.38;
const coldGtgNum = Number((gtgWarm * coldMultiplier).toFixed(2));
const warmupMin = isVa ? "15–20 минут" : "10–12 минут";
const pvzAdvice = isVa
? `Важно для ПВЗ (особенно зимой/осенью): холодная матрица HVA при +18 °C в первые 5 минут почти в 1.8 раза медленнее на тёмных переходах (${coldGtgNum} мс против рабочих ${gtgWarm} мс). Дайте монитору поработать 15 минут на ярком фоне перед запуском UFO-теста!`
: `При холодном старте (+18–20 °C) вязкость ЖК-слоя IPS снижает отклик до ~${coldGtgNum} мс; паспортная скорость ${gtgWarm} мс и точный баланс белого 6500K устанавливаются через 10–12 минут прогрева`;
return {
coldGtg: `~${coldGtgNum} мс (при +18..20 °C)`,
warmGtg: `${gtgWarm} мс (при +34 °C)`,
warmupMin,
pvzAdvice
};
}
function computeMousePollingRateSync(r) {
const hz = Math.max(60, Number(r.max_hz) || Number(r.hz) || 144);
let optPollHz = "1000 Гц (интервал 1.0 мс)";
let recDpi = "800–1600 DPI";
let jitterNote = "Частоты опроса 1000 Гц полностью достаточно для идеальной синхронизации с развёрткой кадра без лишней нагрузки на ядра CPU";
if (hz >= 400) {
optPollHz = "4000 – 8000 Гц (интервал 0.25 – 0.125 мс)";
recDpi = "1600 – 3200 DPI (для полного насыщения шины 4K/8K Hz при микро-доводках прицела)";
jitterNote = `Сверхвысокая частота развёртки ${hz} Гц (окно кадра всего ${(1000/hz).toFixed(2)} мс) раскрывает мыши с частотой опроса 4000–8000 Гц: микро-джиттер ввода снижается до <0.15 мс (включите Raw Input в CS2 / Valorant)`;
} else if (hz >= 240) {
optPollHz = "2000 – 4000 Гц (интервал 0.5 – 0.25 мс)";
recDpi = "1600 DPI (и снизьте чувствительность в игре в 2 раза относительно 800 DPI)";
jitterNote = `Для ${hz} Гц оптимальный золотой стандарт — мышь на 2000–4000 Гц при 1600 DPI: движение камеры становится визуально монолитным без микро-ступенек`;
}
return { optPollHz, recDpi, jitterNote };
}
function generateSocialExpertPostText(r) {
const g = computePhysicalSizeAndRetina(r);
const rad = computeSixAxisRadarScores(r);
const lat = computeEndToEndSystemLatency(r);
const co = computeCustomsAndWalletOptimizer(r);
const tw = findOemPanelTwins(r);
const h = computeHdrCalibrationSliders(r);
const twinsLine = tw.topTwins.slice(0, 3).map(x => `${x.brand} ${x.model} (${x.hand.toLocaleString("ru-RU")} ₽)`).join(", ") || "Уникальная платформа";
return [
`ЭКСПЕРТНЫЙ РАЗБОР МОНИТОРА: ${r.brand} — ${r.model} (${r.year} г.)`,
`Итоговый грейд: ${r.tier} | Инженерный радар: ${rad.avgScore}/100`,
``,
`Матрица и экран:`,
`• Диагональ и разрешение: ${r.diag}″ (${g.widthCm}×${g.heightCm} см) • ${r.res} @ ${r.hz} Гц (${g.ppi} PPI)`,
`• Точная модель панели [CELL]: ${r.pmodel} (${r.ptype})`,
`• Подсветка и контраст: ${r.zones >= 100000 ? "Попиксельный OLED (∞:1)" : (r.zones > 0 ? "Mini-LED FALD " + r.zones + " зон (" + r.cr + ":1)" : "Классическая подсветка (" + r.cr + ":1)")}`,
`• Прямые клоны на этой же матрице: ${twinsLine}`,
``,
`Скорость и HDR:`,
`• Реальный отклик GtG 80% / 100%: ${r.gtg80} мс / ${r.gtg100} мс (Лучший Overdrive: ${r.od})`,
`• Сквозная задержка «Клик → Фотон» (SDR): ${lat.totalSdrMs} мс (${lat.esportsTier})`,
`• Яркость HDR по окнам APL: ${r.hdr_full}`,
`• Настройка ползунков Windows 11 HDR Calibration: 0 / ${h.maxLum} / ${h.fullFrameLum} нит (PS5: ${h.ps5Clicks} кликов)`,
``,
`Цена в РФ и покупка:`,
`• Витрина: ${r.rub.toLocaleString("ru-RU")} ₽ | Пошлина РФ: ${r.duty.toLocaleString("ru-RU")} ₽ → ИТОГО НА РУКИ: ${r.hand.toLocaleString("ru-RU")} ₽`,
`• По Ozon Карте / СБП (~ -4%): ~${co.cardTotalHandRub.toLocaleString("ru-RU")} ₽ на руки`,
`• Вердикт: ${r.comm}`,
`• Основной обзор: ${r.rev_auth} ${r.rev_url ? "(" + r.rev_url + ")" : ""}`
].join("\r\n");
}
function classifyMonitorTechBucket(r) {
const pt = String(r.ptype || "").toUpperCase();
const zones = Number(r.zones) || 0;
if (pt.includes("QD-OLED")) return "QD-OLED";
if (pt.includes("WOLED") || pt.includes("OLED")) return "WOLED";
if ((zones >= 160 && zones < 100000) || pt.includes("MINI-LED")) {
return pt.includes("VA") ? "Mini-LED HVA" : "Mini-LED IPS";
}
if (pt.includes("VA")) return "Fast VA / HVA";
return "Fast IPS / IPS";
}
function computeConsoleReadinessScore(r) {
const ports = String(r.ports || "").toUpperCase();
const con = String(r.console || "").toLowerCase();
const hasHdmi21 = ports.includes("HDMI 2.1") || con.includes("hdmi 2.1");
const hasDownscaler = con.includes("downscale") || con.includes("даунскейл") || con.includes("4k -> 2k") || con.includes("4k → 2k") || r.cat === "2K";
const hdrPeak = Number(r.hdr) || Number(r.sdr_max) || 350;
let score = 66;
const notes = [];
if (hasHdmi21) {
score += 18;
notes.push("HDMI 2.1 (4K 120Hz HDR + VRR)");
} else {
score += 4;
notes.push("HDMI 2.0 (1440p/1080p 120Hz)");
}
if (r.cat === "4K") {
score += 8;
notes.push("Нативный 4K UHD для PS5 Pro / Series X");
} else if (hasDownscaler) {
score += 5;
notes.push("Поддержка 4K Downscale в 1440p");
}
if (hdrPeak >= 800 || Number(r.zones) >= 300) {
score += 6;
notes.push(`Настоящий HDR (${hdrPeak} нит)`);
}
if (r.has_spk) {
score += 3;
notes.push("Встроенные динамики + 3.5 мм ЦАП");
}
score = Math.max(55, Math.min(99, score));
const isConsoleReady = score >= 88 && hasHdmi21;
const badgeCls = score >= 88
? "bg-indigo-100 text-indigo-950 border-indigo-300"
: "bg-slate-100 text-slate-700 border-slate-300";
return { score, isConsoleReady, hasHdmi21, notes: notes.join(" • "), badgeCls };
}
function computeDualModeAndCropSim(r) {
const hzStr = String(r.hz || "");
const altStr = String(r.alttab || "");
const isNativeDual = isNativeDualModeMonitor(r);
const diag = Number(r.diag) || 27;
let scalingMode = "Нативное попиксельное отображение 1:1 без интерполяции";
if (r.cat === "4K") {
scalingMode = isNativeDual
? `Аппаратный переключатель Dual-Mode (${hzStr} Гц): мгновенный переход между 4K UHD и скоростным FHD (для идеальной резкости пикселей в 1080p включите Integer Scaling 1:4 в драйвере GPU)`
: "Матрица 3840×2160 кратна 1920×1080 ровно 1:4 (2×2 пикселя): при включении «Целочисленного масштабирования (Integer Scaling)» в панели NVIDIA/AMD режим 1080p выглядит идеально чётко без билинейного мыла";
} else if (r.cat === "2K") {
scalingMode = "Матрица 2560×1440 не кратна 1080p (коэффициент 1.33×): вместо снижения разрешения экрана в шутерах всегда оставляйте нативные 2560×1440 и включайте DLSS / FSR Quality";
}
const cropVerdict = diag >= 26.5
? `Доступна эмуляция киберспортивной диагонали 24.5″ (режим 1:1 Pixel Crop в OSD или «Без масштабирования» в панели NVIDIA/AMD — например, окно 2368×1332 или 1920×1080 с чёрными полями по краям для CS2 / Valorant)`
: "Компактная киберспортивная диагональ 24–25″ — весь экран сразу охватывается взглядом без необходимости обрезки кадра";
return { isNativeDual, scalingMode, cropVerdict };
}
function computeThermalPsuAndCoilWhine(r) {
const boxStr = String(r.box || "").toLowerCase();
const bpStr = String(r.bit_pwm || "").toLowerCase();
const pwrStr = String(r.pwr || "").toLowerCase();
const hasExtBrick = boxStr.includes("внешний бп") || boxStr.includes("адаптер питания") || (!boxStr.includes("встроенный бп") && Number(r.diag) <= 27.6);
const hasFan = bpStr.includes("вентилятор") || bpStr.includes("активн") || pwrStr.includes("вентилятор");
const psuType = hasExtBrick
? "Внешний блок питания («кирпич»): нагрев трансформатора и высоковольтные дроссели вынесены за пределы корпуса матрицы (экран меньше греется, а БП легко заменить при скачке сети)"
: "Встроенный внутренний блок питания (стандартный кабель C13): удобно укладывать в кабель-канал кронштейна VESA без внешнего адаптера на полу";
const coolingType = hasFan
? "Активное охлаждение с малошумным микро-вентилятором (~22 дБ в пике HDR)"
: "Полностью пассивное бесшумное охлаждение 0 дБ (графеновый теплоотвод / алюминиевый радиатор без движущихся частей)";
const silenceScore = hasFan ? 82 : 98;
const coilWhineTip = "Совет при проверке в ПВЗ: выведите 100% белое поле на максимальной яркости и прислушайтесь к верхней решётке корпуса с 10 см — качественный экземпляр не издаёт высокочастотного писка дросселей (Coil Whine)";
return { psuType, coolingType, silenceScore, coilWhineTip };
}
function computeCustomsAndWalletOptimizer(r) {
const eurRate = Number((document.getElementById("inpRateEur") || {}).value) || 105;
const thresholdRub = Math.round(200 * eurRate);
const cardPriceRub = Math.round(r.rub * 0.96);
const isCrossBorder = r.duty > 0 || String(r.risk || "").includes("за рубежа");
let cardDutyRub = 0;
if (isCrossBorder && cardPriceRub > thresholdRub) {
cardDutyRub = Math.round((cardPriceRub - thresholdRub) * 0.15) + 500;
}
const cardTotalHandRub = cardPriceRub + cardDutyRub;
const totalSavedWithCard = Math.max(0, r.hand - cardTotalHandRub);
const dutyExplain = r.duty > 0
? `Заказ из-за рубежа (Ozon Global / CN): беспошлинный лимит 200 € = <strong>${thresholdRub.toLocaleString("ru-RU")} ₽</strong>. Пошлина составляет 15% с суммы превышения + ~500 ₽ сбор таможенного брокера (Танаис / Юнитрейд)`
: `Локальный склад РФ / официальная розница (DNS / Ситилинк / WB РФ): таможенная пошлина = <strong>0 ₽</strong> (даже при цене свыше ${thresholdRub.toLocaleString("ru-RU")} ₽)`;
const promoTarget = r.duty > 0
? `Если на распродаже (11.11 / Чёрная пятница) цена опустится до <strong>≤ ${thresholdRub.toLocaleString("ru-RU")} ₽</strong> (200 €), таможенная пошлина полностью обнулится!`
: "Товар уже находится в контуре РФ — можно смело забирать в ПВЗ или оформлять курьером без заполнения ИНН и паспортных данных для таможни";
return { thresholdRub, cardPriceRub, cardDutyRub, cardTotalHandRub, totalSavedWithCard, dutyExplain, promoTarget };
}
function renderTechHeatmapDashboard() {
const box = document.getElementById("divTechHeatmapBar");
if (!box) return;
const bucketsOrder = ["QD-OLED", "WOLED", "Mini-LED IPS", "Mini-LED HVA", "Fast IPS / IPS", "Fast VA / HVA"];
const stats = new Map(bucketsOrder.map(k => [k, { count: 0, minHand: Infinity, sumHand: 0 }]));
DB.catalog.forEach(r => {
const b = classifyMonitorTechBucket(r);
const st = stats.get(b);
if (st) {
st.count += 1;
if (r.hand < st.minHand) st.minHand = r.hand;
st.sumHand += r.hand;
}
});
box.innerHTML = `<div class="bg-white border border-slate-200 rounded-xl p-2.5 shadow-sm text-xs">
<div class="flex flex-wrap items-center justify-between gap-2 mb-2">
<span class="font-bold text-slate-800">Интерактивная карта технологий базы (клик по плитке фильтрует таблицу в 1 клик):</span>
${activeTechTileKey ? `<button type="button" id="btnClearTechTile" class="text-rose-600 font-bold hover:underline">✕ Сбросить фильтр «${activeTechTileKey}»</button>` : `<span class="text-[11px] text-slate-500">Показаны все 6 классов матриц</span>`}
</div>
<div class="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-2">
${bucketsOrder.map(k => {
const st = stats.get(k);
const avg = st.count ? Math.round(st.sumHand / st.count) : 0;
const minP = st.count ? st.minHand : 0;
const isAct = activeTechTileKey === k;
return `<button type="button" data-tech-tile="${k}" class="tech-tile-btn text-left p-2 rounded-lg border transition ${isAct ? 'bg-indigo-50 border-2 border-indigo-600 shadow' : 'bg-slate-50 hover:bg-slate-100 border-slate-200'}">
<div class="font-extrabold text-slate-900 flex items-center justify-between">
<span>${k}</span>
<span class="bg-slate-200 text-slate-800 px-1.5 py-0.5 rounded text-[10px]">${st.count}</span>
</div>
<div class="text-[10px] text-slate-600 mt-1">От <strong>${minP.toLocaleString("ru-RU")} ₽</strong> • Средн.: ${avg.toLocaleString("ru-RU")} ₽</div>
</button>`;
}).join("")}
</div>
</div>`;
box.querySelectorAll(".tech-tile-btn").forEach(btn => {
btn.addEventListener("click", () => {
const k = btn.dataset.techTile;
activeTechTileKey = (activeTechTileKey === k) ? "" : k;
renderCatalog();
});
});
const clrBtn = document.getElementById("btnClearTechTile");
if (clrBtn) {
clrBtn.addEventListener("click", () => {
activeTechTileKey = "";
renderCatalog();
});
}
}
function computeTcoAndResaleValue(r) {
const p = computePowerThermalAndUps(r);
const elec3YrRub = p.rubYear * 3;
const topBrands = ["ASUS", "MSI", "LG", "SAMSUNG", "DELL", "BENQ", "AOC", "GIGABYTE", "XIAOMI", "TCL", "PHILIPS"];
const isTopBrand = topBrands.some(b => String(r.brand || "").toUpperCase().includes(b));
const pt = String(r.ptype || "").toUpperCase();
const isMiniLed = Number(r.zones) >= 300 && Number(r.zones) < 100000;
const isOled = pt.includes("OLED");
let retentionPct = isTopBrand ? 64 : 56;
if (isMiniLed) retentionPct += 5;
else if (isOled) retentionPct -= 3;
if (r.tier.startsWith("S")) retentionPct += 4;
const resaleRub3Yr = Math.round((r.hand * retentionPct) / 100 / 500) * 500;
const totalOutlay3Yr = r.hand + elec3YrRub;
const netCost3Yr = Math.max(3000, totalOutlay3Yr - resaleRub3Yr);
const netCostPerMonth = Math.round(netCost3Yr / 36);
const liquidityLabel = retentionPct >= 64
? "Высокая ликвидность на Авито (уходит за 2–5 дней)"
: "Средняя ликвидность (ценится среди энтузиастов матриц)";
return { elec3YrRub, retentionPct, resaleRub3Yr, totalOutlay3Yr, netCost3Yr, netCostPerMonth, liquidityLabel };
}
function computeTurnkeySetupBundle(r) {
const diag = Number(r.diag) || 27;
const c = computeDetailedCableAndDsc(r);
const armName = diag <= 27.6 ? "Газлифт NB F80 / ONKRON G80 (VESA 100×100)" : "Усиленный газлифт NB G40 / ONKRON G100 (до 12–15 кг)";
const armRub = diag <= 27.6 ? 2100 : 3800;
const cableName = c.hasDp21
? "Сертифицированный кабель VESA DP 2.1 (DP54/DP80, 2 м)"
: "Сертифицированный кабель VESA DP 1.4 HBR3 32.4Gbps / HDMI 2.1 (2 м)";
const cableRub = c.hasDp21 ? 1900 : 1200;
const lightName = "Навесная лампа ScreenBar + фоновая LED-лента 6500K Bias Light";
const lightRub = 2500;
const totalBundleRub = r.hand + armRub + cableRub + lightRub;
return { armName, armRub, cableName, cableRub, lightName, lightRub, totalBundleRub };
}
function computeSixAxisRadarScores(r) {
const hz = Math.max(60, Number(r.max_hz) || Number(r.hz) || 144);
const gtg = Number(r.gtg80) || 2.5;
const lat = computeEndToEndSystemLatency(r).totalSdrMs;
const axEsports = Math.max(45, Math.min(99, Math.round(52 + Math.min(28, (hz - 60) / 11) + Math.max(0, 19 - gtg * 3.8))));
const halo = computeFaldZoneGeometryAndBlooming(r).haloScore;
const hdrPeak = Number(r.hdr) || Number(r.sdr_max) || 350;
const axHdr = Math.max(40, Math.min(99, Math.round(halo * 0.62 + Math.min(37, hdrPeak / 38))));
const axCreator = computeCreatorColorScore(r).score;
const axEye = computeEyeSafeScore(r).score;
const d = computeDockHubAndAudioAudit(r);
const c = computeDetailedCableAndDsc(r);
let axDock = 58;
if (c.hasDp21) axDock += 12;
if (c.hasHdmi21) axDock += 10;
if (d.pdWatts >= 65) axDock += 12;
else if (d.pdWatts > 0) axDock += 5;
if (r.has_kvm) axDock += 6;
if (r.has_spk) axDock += 5;
axDock = Math.min(99, axDock);
const lg = computePanelLongevityAndBurnIn(r).score;
const tierBonus = r.tier.startsWith("S") ? 12 : (r.tier.startsWith("A") ? 8 : 3);
const axValue = Math.max(55, Math.min(99, Math.round(lg * 0.85 + tierBonus)));
return {
axes: [
{ label: "Киберспорт", val: axEsports },
{ label: "HDR/Контраст", val: axHdr },
{ label: "Цвет/Mac", val: axCreator },
{ label: "Глаза", val: axEye },
{ label: "Порты/Док", val: axDock },
{ label: "Ресурс/Выгода", val: axValue },
],
avgScore: Math.round((axEsports + axHdr + axCreator + axEye + axDock + axValue) / 6)
};
}
function getRadarPolygonPoints(vals, cx, cy, maxR) {
return vals.map((v, idx) => {
const angle = (-Math.PI / 2) + (idx * (2 * Math.PI / 6));
const rad = (Math.max(15, Math.min(100, v)) / 100) * maxR;
const x = Number((cx + rad * Math.cos(angle)).toFixed(1));
const y = Number((cy + rad * Math.sin(angle)).toFixed(1));
return `${x},${y}`;
}).join(" ");
}
function computeUpgradeFromLegacyMonitor(r) {
const m = computeMotionClarityMprt(r);
const lat = computeEndToEndSystemLatency(r);
const g = computePhysicalSizeAndRetina(r);
const hdrPeak = Number(r.hdr) || Number(r.sdr_max) || 350;
const vs60ClarityGain = Number((13.5 / Math.max(0.5, m.effMprtNoBfi)).toFixed(1));
const vs60LagSaved = Number(Math.max(2.0, 21.5 - lat.totalSdrMs).toFixed(1));
const vs144ClarityGain = Number((6.2 / Math.max(0.5, m.effMprtNoBfi)).toFixed(1));
const vs144HdrGain = Number((hdrPeak / 320).toFixed(1));
return { vs60ClarityGain, vs60LagSaved, vs144ClarityGain, vs144HdrGain, ppi: g.ppi };
}
function computeFirmwareAndScalerAudit(r) {
const sf = String(r.scaler_fw || "");
const con = String(r.console || "");
const hasUsbUpdate = sf.toLowerCase().includes("usb") || sf.toLowerCase().includes("обновлен") || sf.toLowerCase().includes("sidekick") || sf.toLowerCase().includes("intelligence") || sf.toLowerCase().includes("displaywidget");
const fwUpdateVerdict = hasUsbUpdate
? "Поддерживается домашнее обновление прошивки пользователем (через USB-кабель или флешку с сайта производителя — исправляются алгоритмы FALD, DSC и EDID)"
: "Заводская прошивка без пользовательского USB-апдейтера (обновление только через программатор в АСЦ; перед покупкой в ПВЗ сверьте ревизию в сервисном меню)";
const ddcVerdict = "Поддерживается протокол DDC/CI по DisplayPort и HDMI: можно менять яркость, контраст и источник сигнала прямо из трея Windows 11 (утилита Twinkle Tray) или с клавиатуры Mac (BetterDisplay / MonitorControl) без нажатия кнопок монитора";
return { scalerInfo: sf || "Современный мульти-интерфейсный скалер DP 1.4 + HDMI", fwUpdateVerdict, ddcVerdict, conInfo: con };
}
function generatePvzReturnClaimText(r) {
return [
`====================================================================`,
`ЗАЯВЛЕНИЕ / ПРЕТЕНЗИЯ НА ВОЗВРАТ ТОВАРА ПРИ ДИСТАНЦИОННОЙ ПОКУПКЕ`,
`(Для подачи в личном кабинете Ozon / Wildberries / Яндекс Маркет / DNS / Ситилинк или в ПВЗ)`,
`====================================================================`,
`Товар: Монитор ${r.brand} ${r.model} (${r.diag}", ${r.res}, ${r.hz} Гц)`,
`Ожидаемая панель по спецификации: ${r.pmodel} (${r.ptype})`,
`Полная стоимость «на руки»: ${r.hand.toLocaleString("ru-RU")} руб.`,
``,
`ВАРИАНТ А. БЕЗУСЛОВНЫЙ ВОЗВРАТ В ТЕЧЕНИЕ 7 ДНЕЙ (СТ. 26.1 ЗОЗПП — ДИСТАНЦИОННАЯ ТОРГОВЛЯ):`,
`«В соответствии с п. 4 ст. 26.1 Закона РФ "О защите прав потребителей" и Правилами продажи товаров по договору розничной купли-продажи (Постановление Правительства РФ № 2463), при дистанционном способе продажи (через интернет-магазин / маркетплейс) технически сложный товар надлежащего качества подлежит безусловному возврату в течение 7 (семи) календарных дней после передачи товара. Товарный вид, пломбы, защитные пленки и фабричная упаковка монитора ${r.brand} ${r.model} полностью сохранены, следы эксплуатации отсутствуют. Прошу принять товар и вернуть уплаченную денежную сумму в установленный законом 10-дневный срок.»`,
``,
`ВАРИАНТ Б. ВОЗВРАТ ПО ПРИЧИНЕ ПРОИЗВОДСТВЕННОГО ДЕФЕКТА МАТРИЦЫ / ПОДСВЕТКИ (СТ. 18 ЗОЗПП):`,
`«При проверке монитора ${r.brand} ${r.model} в пункте выдачи заказов / при первичном включении выявлен существенный производственный недостаток панели отображения:`,
`[Отметьте нужное:]`,
`[ ] Постоянно горящий яркий дефектный пиксель (Bright Dot) в центральной рабочей зоне экрана;`,
`[ ] Критический локальный засвет подсветки из-под рамки (Backlight Bleed) / неисправность секции локального затемнения FALD;`,
`[ ] Вертикальная полоса дешифратора столбца матрицы / дефект равномерности (DSE);`,
`[ ] Несоответствие установленной внутри матрицы [CELL] заявленной спецификации (подмена ревизии панели) / наработка в сервисном меню более 5 часов.`,
`На основании п. 1 ст. 18 Закона РФ "О защите прав потребителей" (обнаружение недостатка в технически сложном товаре в течение 15 дней со дня передачи потребителю) отказываюсь от исполнения договора купли-продажи и прошу вернуть уплаченную сумму в полном объеме.»`,
`====================================================================`
].join("\r\n");
}
function computeAmbientLightContrast(r) {
const pt = String(r.ptype || "").toUpperCase();
const ct = String(r.coat || "").toLowerCase();
const sdrMax = Number(r.sdr_max) || 350;
const cr = Number(r.cr) || 1000;
const zones = Number(r.zones) || 0;
const isQdOled = pt.includes("QD-OLED");
const isWoled = pt.includes("WOLED") || (pt.includes("OLED") && !isQdOled);
const isGlossy = ct.includes("глян") || ct.includes("gloss");
const black0Lux = (isQdOled || isWoled || zones >= 500) ? 0.0005 : Number((160 / Math.max(800, cr)).toFixed(3));
const cr0LuxStr = (isQdOled || isWoled) ? "∞:1 (Абсолютный 0.000 нит)" : (zones >= 500 ? `~${Math.min(50000, zones * 25).toLocaleString("ru-RU")}:1 (с FALD)` : `${cr}:1`);
const refl50 = isQdOled ? 0.09 : (isWoled ? 0.025 : 0.045);
const refl250 = isQdOled ? 0.48 : (isWoled ? 0.19 : 0.34);
const black50 = Number((black0Lux + refl50).toFixed(3));
const black250 = Number((black0Lux + refl250).toFixed(2));
const cr50 = Math.round((Math.min(200, sdrMax) + refl50) / black50);
const cr250 = Math.round((sdrMax + refl250) / black250);
const lightAdvice = isQdOled
? "На QD-OLED отсутствует поляризатор: в темноте и при контровом свете сзади чёрный эталонный, но избегайте прямого света лампы/окна на экран (чтобы не было фиолетового отлива)"
: (isWoled
? "Поляризатор WOLED отлично подавляет паразитную засветку: глубокий чёрный сохраняется даже при включённом торшере или лампе"
: (sdrMax >= 450
? `Высокий запас яркости SDR (${sdrMax} нит) легко перебивает дневной свет из окна без потери читаемости`
: "Оптимален для умеренного комнатного освещения (не ставьте экраном прямо напротив солнечного окна)"));
return { cr0LuxStr, black50, cr50, black250, cr250, sdrMax, isGlossy, lightAdvice };
}
function computeVariableOverdriveCurve(r) {
const pt = String(r.ptype || "").toUpperCase();
const gtgMax = Number(r.gtg80) || 2.5;
const hz = Math.max(60, Number(r.max_hz) || Number(r.hz) || 144);
const odStr = String(r.od || "");
if (pt.includes("OLED")) {
return {
modeName: "Мгновенный самосветящийся отклик OLED (без LCD Overdrive)",
gtgAtMax: `${gtgMax} мс (0% Overshoot)`,
gtgAt120: `${gtgMax} мс (0% Overshoot)`,
gtgAt60: `${gtgMax} мс (0% Overshoot)`,
singleSettingOk: true,
verdict: "Эталон VRR: кристаллы не требуют разгона напряжением — отклик одинаково мгновенный и на 60 Гц в тяжёлых AAA-играх, и на максимальных Гц без единого артефакта переразгона"
};
}
const hasVarOd = odStr.toLowerCase().includes("variable") || odStr.toLowerCase().includes("динамич") || odStr.toLowerCase().includes("единый") || gtgMax <= 2.3;
const gtg120 = Number((gtgMax * 1.18).toFixed(2));
const gtg60 = Number((gtgMax * 1.35).toFixed(2));
const overshoot60 = hasVarOd ? "3–5% (чисто)" : "9–14% (заметны лёгкие светлые шлейфы на 60 FPS)";
const verdict = hasVarOd
? `Профиль «${odStr.split("(")[0].trim()}» отлично откалиброван под весь диапазон VRR (60–${hz} Гц): можно выставить один раз и не переключать между киберспортом и 60 FPS играми`
: `При падении FPS до 60–75 кадров/с в тяжёлых AAA-играх рекомендуется снизить Overdrive на 1 ступень вниз от «${odStr.split("(")[0].trim()}» для исключения светлых ореолов (Inverse Ghosting)`;
return {
modeName: hasVarOd ? "Адаптивный профиль разгона во всём окне VRR" : "Фиксированный табличный профиль Overdrive",
gtgAtMax: `${gtgMax} мс (~2–4% Overshoot)`,
gtgAt120: `${gtg120} мс (~4–6% Overshoot)`,
gtgAt60: `${gtg60} мс (${overshoot60})`,
singleSettingOk: hasVarOd,
verdict
};
}
function computeDockHubAndAudioAudit(r) {
const ports = String(r.ports || "");
const kvm = String(r.kvm || "");
const spk = String(r.spk || "");
const mPd = ports.match(/(\d{2,3})\s*W/i) || kvm.match(/(\d{2,3})\s*W/i);
const pdWatts = mPd ? Number(mPd[1]) : (ports.toUpperCase().includes("USB-C") ? 15 : 0);
let pdVerdict = "Порт USB-C отсутствует — подключение к ПК/ноутбуку по DisplayPort или HDMI";
if (pdWatts >= 85) {
pdVerdict = `Полноценная док-станция 1 кабелем (${pdWatts} Вт PD): заряжает MacBook Pro 14/16 и мощные ультрабуки под полной нагрузкой + передаёт видео DP Alt Mode и данные USB`;
} else if (pdWatts >= 60) {
pdVerdict = `Универсальный док 1 кабелем (${pdWatts} Вт PD): полностью питает MacBook Air / Pro 14 и рабочие ноутбуки без штатного блока питания`;
} else if (pdWatts > 0) {
pdVerdict = `Передача видеосигнала DP Alt Mode по USB-C + базовая подпитка (${pdWatts} Вт — хватит для смартфона/планшета iPad, ноутбуку нужен свой БП)`;
}
const kvmVerdict = r.has_kvm
? `Есть аппаратный KVM-свитч: 1 комплект клавиатуры и мыши переключается между рабочим ноутбуком и игровым ПК (${kvm.split("|")[0].trim()})`
: "Аппаратный KVM отсутствует (для переключения периферии между 2 ПК можно использовать внешний USB-свитч за ~900 ₽)";
const audioVerdict = r.has_spk
? `Встроенная акустика: ${spk.split("|")[0].trim()} (плюс сквозной аудиовыход 3.5 мм с ЦАП скалера)`
: "Встроенных динамиков нет — используйте чистый линейный выход 3.5 мм на мониторе для активных колонок / саундбара или ЦАП ПК";
return { pdWatts, pdVerdict, kvmVerdict, audioVerdict };
}
function computePanelLongevityAndBurnIn(r) {
const pt = String(r.ptype || "").toUpperCase();
const pm = String(r.pmodel || "").toUpperCase();
const bp = String(r.bit_pwm || "").toLowerCase();
const zones = Number(r.zones) || 0;
if (pt.includes("OLED")) {
const isTandem = pm.includes("TANDEM") || String(r.model).includes("AQWP") || Number(r.hdr) >= 1450;
const isGen3 = pm.includes("GEN 3") || pm.includes("GEN3") || pm.includes("RGWB") || Number(r.year) >= 2024;
const hasGraphene = bp.includes("графен") || bp.includes("радиатор") || bp.includes("хитсинк");
const t90Hours = isTandem ? 38000 : (isGen3 ? 28000 : 21000);
const yearsAt8h = Number((t90Hours / (8 * 365)).toFixed(1));
const score = isTandem ? 89 : (isGen3 ? (hasGraphene ? 84 : 80) : 74);
const burnInRisk = isTandem
? "Низкий риск (4-слойный стек Primary RGB Tandem + дейтериевая стабилизация + графеновый теплоотвод)"
: (isGen3
? "Умеренно-низкий риск (панель 3-го поколения с алгоритмом термокомпенсации OLED Care 2.0/3.0)"
: "Средний риск при статике >6 ч/день (требуется автоскрытие панели задач и Pixel Shift)");
const careTips = "Включить Pixel Shift (сдвиг пикселей), Logo Luminance Adjustment = Medium/High, запускать очистку пикселей (Pixel Cleaning) каждые 4–6 ч работы, в Windows 11 включить автоскрытие панели задач и тёмную тему";
return { score, t90Hours, yearsAt8h, burnInRisk, careTips, techClass: isTandem ? "4th Gen Tandem OLED" : "3rd Gen OLED + Heatsink" };
}
if (zones >= 160) {
const t90Hours = 48000;
const yearsAt8h = Number((t90Hours / (8 * 365)).toFixed(1));
const score = 94;
const burnInRisk = "Нулевой риск органического выгорания статики (0% Burn-In — неорганические диоды Mini-LED)";
const careTips = "При работе с текстом и кодом в SDR используйте яркость 120–150 нит (Local Dimming = Off или Low) для снижения тепловой нагрузки на массив драйверов FALD";
return { score, t90Hours, yearsAt8h, burnInRisk, careTips, techClass: `Mini-LED FALD (${zones} зон)` };
}
const t90Hours = 58000;
const yearsAt8h = Number((t90Hours / (8 * 365)).toFixed(1));
const score = 97;
const burnInRisk = "Абсолютная стойкость к статическим интерфейсам 24/7 (0% Burn-In — классическая W-LED / QD-LED подсветка)";
const careTips = "Не требует циклов очистки пикселей и скрытия панели задач; идеален для 10–14 часов работы с таблицами, кодом и CAD";
return { score, t90Hours, yearsAt8h, burnInRisk, careTips, techClass: "Классический LCD (IPS / HVA)" };
}
function computeFovAndWorkspace(r) {
const g = computePhysicalSizeAndRetina(r);
const fov65 = Number(((2 * Math.atan(g.widthCm / (2 * 65))) * (180 / Math.PI)).toFixed(1));
const fov80 = Number(((2 * Math.atan(g.widthCm / (2 * 80))) * (180 / Math.PI)).toFixed(1));
let wPx = 2560, hPx = 1440;
const mRes = String(r.res || "").match(/(\d{3,4})\s*[xх×]\s*(\d{3,4})/i);
if (mRes) { wPx = Number(mRes[1]); hPx = Number(mRes[2]); }
else if (r.cat === "FHD") { wPx = 1920; hPx = 1080; }
else if (r.cat === "4K") { wPx = 3840; hPx = 2160; }
else if (r.cat === "UW") { wPx = 3440; hPx = 1440; }
else if (r.cat === "5K8K") { wPx = 5120; hPx = 2880; }
const scalePct = g.ppi >= 180 ? 200 : (g.ppi >= 135 ? 150 : (g.ppi >= 115 ? 125 : 100));
const logW = Math.round(wPx / (scalePct / 100));
const logH = Math.round(hPx / (scalePct / 100));
const windowsCnt = wPx >= 5120 ? "3–4 полноразмерных окна в ряд + широкий таймлайн" : (wPx >= 3440 ? "3 окна в ряд (IDE + Браузер + Документация)" : (wPx >= 2560 ? "2 полноценных окна бок о бок без горизонтального скролла" : "1–2 компактных окна"));
const fovVerdict = fov65 <= 46
? "Укладывается в центральное поле зрения (не нужно крутить головой в шутерах CS2 / Valorant)"
: "Широкий периферийный охват (эффект погружения в симрейсинге, авиасимуляторах и RPG)";
return { fov65, fov80, scalePct, logW, logH, windowsCnt, fovVerdict };
}
function computeGpuFpsAndUpscaling(r) {
const gpuKey = (document.getElementById("selUserGpu") || {}).value || "rtx40";
let wPx = 2560, hPx = 1440;
const mRes = String(r.res || "").match(/(\d{3,4})\s*[xх×]\s*(\d{3,4})/i);
if (mRes) { wPx = Number(mRes[1]); hPx = Number(mRes[2]); }
else if (r.cat === "FHD") { wPx = 1920; hPx = 1080; }
else if (r.cat === "4K") { wPx = 3840; hPx = 2160; }
else if (r.cat === "UW") { wPx = 3440; hPx = 1440; }
else if (r.cat === "5K8K") { wPx = 5120; hPx = 2880; }
const mpix = (wPx * hPx) / 1e6;
const refMpix = (2560 * 1440) / 1e6; // 3.686 MP baseline (QHD)
const resFactor = Math.pow(refMpix / Math.max(1.8, mpix), 0.78);
const meta = GPU_PROFILES_META[gpuKey] || GPU_PROFILES_META.rtx40;
const gpuBase = {
name: meta.short,
esp: meta.espBase,
aaaNat: meta.aaaNatBase,
aaaUps: meta.aaaUpsBase
};
const hz = Math.max(60, Number(r.max_hz) || Number(r.hz) || 144);
const espFps = Math.round(gpuBase.esp * resFactor);
const aaaNatFps = Math.round(gpuBase.aaaNat * resFactor);
const aaaUpsFps = Math.round(gpuBase.aaaUps * resFactor);
const utilEspPct = Math.min(100, Math.round((espFps / hz) * 100));
const utilAaaPct = Math.min(100, Math.round((aaaUpsFps / hz) * 100));
return { gpuName: gpuBase.name, espFps, aaaNatFps, aaaUpsFps, utilEspPct, utilAaaPct, hz };
}
function computeCreatorColorScore(r) {
let score = 68;
const notes = [];
const dci = Number(r.dci) || 90;
const argb = Number(r.argb) || 85;
const ppi = computePhysicalSizeAndRetina(r).ppi;
const cal = String(r.calib || "").toLowerCase();
const ports = String(r.ports || "").toUpperCase();
const pt = String(r.ptype || "").toUpperCase();
if (dci >= 98) { score += 10; notes.push(`Охват ${dci}% DCI-P3`); }
else if (dci >= 94) { score += 6; notes.push(`${dci}% DCI-P3`); }
if (argb >= 95) { score += 9; notes.push(`Полиграфия ${argb}% Adobe RGB`); }
else if (argb >= 89) { score += 4; }
if (cal.includes("3d lut") || cal.includes("колориметр") || cal.includes("proart") || cal.includes("calman")) {
score += 8;
notes.push("Аппаратная калибровка / ΔE < 1.5");
} else if (cal.includes("δe < 2") || cal.includes("de < 2") || cal.includes("заводская")) {
score += 5;
notes.push("Заводская калибровка ΔE < 2");
}
if (ppi >= 140) { score += 7; notes.push(`Высокая плотность ${ppi} PPI (Retina HiDPI)`); }
else if (ppi >= 108) { score += 3; }
if (ports.includes("65W") || ports.includes("90W") || ports.includes("96W") || ports.includes("THUNDERBOLT")) {
score += 6;
notes.push("USB-C PD 65–96W для MacBook");
}
if (pt.includes("IPS") || pt.includes("OLED")) {
score += 3;
}
score = Math.max(52, Math.min(99, score));
const isCreatorReady = score >= 89 && (dci >= 96 || argb >= 92) && ppi >= 108;
const badgeCls = score >= 88
? "bg-fuchsia-100 text-fuchsia-950 border-fuchsia-300"
: (score >= 80 ? "bg-purple-100 text-purple-900 border-purple-300" : "bg-slate-100 text-slate-700 border-slate-300");
return { score, isCreatorReady, notes: notes.join(" • ") || "Базовый цветовой профиль", badgeCls };
}
function computeMotionClarityMprt(r) {
const hz = Math.max(60, Number(r.max_hz) || Number(r.hz) || 144);
const gtg80 = Number(r.gtg80) || 2.5;
const sampleHoldMs = Number((1000 / hz).toFixed(2));
const effMprtNoBfi = Number(Math.sqrt(Math.pow(sampleHoldMs * 0.82, 2) + Math.pow(gtg80 * 0.65, 2)).toFixed(2));
const pt = String(r.ptype || "").toUpperCase();
const isOled = pt.includes("OLED");
const equivLcdHz = isOled ? Math.round(hz * 1.48) : Math.round(1000 / Math.max(0.8, effMprtNoBfi));
const bfiStr = String(r.bfi || "");
const hasStrobing = !bfiStr.toLowerCase().includes("отсутствует") && (bfiStr.includes("BFI") || bfiStr.includes("MBR") || bfiStr.includes("DyAc") || bfiStr.includes("ULMB") || bfiStr.includes("ELMB") || bfiStr.includes("Pulsar") || bfiStr.includes("строб"));
const strobedMprtMs = hasStrobing ? (hz >= 360 ? 0.45 : (hz >= 240 ? 0.75 : 1.15)) : effMprtNoBfi;
const strobedEquivHz = hasStrobing ? Math.round(1000 / strobedMprtMs) : equivLcdHz;
const clearMrTier = effMprtNoBfi <= 1.8
? "VESA ClearMR 13000–21000 (Эталонная резкость контуров при быстрых разворотах камеры)"
: (effMprtNoBfi <= 3.6
? "VESA ClearMR 9000–11000 (Высокая чёткость в динамических шутерах)"
: (effMprtNoBfi <= 5.8 ? "VESA ClearMR 6000–7000 (Хорошая игровая чёткость)" : "Базовая чёткость 60–120 Гц"));
return { hz, gtg80, sampleHoldMs, effMprtNoBfi, equivLcdHz, hasStrobing, strobedMprtMs, strobedEquivHz, clearMrTier };
}
function buildMotionClarityCardHtml(r) {
const m = computeMotionClarityMprt(r);
return `<div class="motion-mprt-card p-3 rounded-xl space-y-2 shadow-sm">
<div class="motion-mprt-title font-bold text-xs">Симулятор чёткости в движении (MPRT, Sample-and-Hold Persistence и эквивалентные Гц с BFI / DyAc / Pulsar):</div>
<div class="grid grid-cols-1 md:grid-cols-3 gap-2 text-[11px]">
<div class="motion-mprt-item p-2 rounded-lg">
<strong>Удержание кадра (Sample-and-Hold):</strong><br/>
Окно кадра: <strong>${m.sampleHoldMs} мс</strong> (${m.hz} Гц) + GtG 80%: <strong>${m.gtg80} мс</strong> → Эффективный MPRT: <strong>~${m.effMprtNoBfi} мс</strong>
</div>
<div class="motion-mprt-item p-2 rounded-lg">
<strong>Эквивалентная чёткость без стробирования:</strong><br/>
Визуально соответствует <strong>~${m.equivLcdHz} Гц LCD</strong> • Класс: <strong>${m.clearMrTier}</strong>
</div>
<div class="motion-mprt-item p-2 rounded-lg">
<strong>Режим вставки чёрного кадра (BFI / MBR / Pulsar):</strong><br/>
${m.hasStrobing ? `Доступен стробинг: сжимает MPRT до <strong>~${m.strobedMprtMs} мс</strong> (чёткость уровня <strong>~${m.strobedEquivHz} Гц</strong>)` : "Аппаратный стробинг BFI не требуется или отключён ради сохранения VRR и полной яркости"}
</div>
</div>
</div>`;
}
function computeHdrCalibrationSliders(r) {
const apl = parseHdrAplValues(r);
const zones = Number(r.zones) || 0;
const pt = String(r.ptype || "").toUpperCase();
const isTrueBlack = zones >= 160 || pt.includes("OLED");
const minLum = isTrueBlack ? "0.000 нит (полностью до упора влево)" : `${Number(((Number(r.sdr_min) || 20) / 1000).toFixed(3))} нит (1–2 деления от нуля)`;
const maxLum = apl.p2 >= 950 ? apl.p2 : Math.max(400, apl.p10);
const fullFrameLum = Math.max(250, apl.p100);
const ps5Clicks = maxLum >= 1450 ? 20 : (maxLum >= 1200 ? 18 : (maxLum >= 950 ? 16 : (maxLum >= 750 ? 14 : (maxLum >= 550 ? 12 : 10))));
return { minLum, maxLum, fullFrameLum, ps5Clicks, isTrueBlack };
}
function extractCleanCellCode(pmodel) {
const s = String(pmodel || "").split("[")[0].split("(")[0].trim();
return s;
}
function findOemPanelTwins(r) {
const cellCode = extractCleanCellCode(r.pmodel);
const cellKey = cellCode.toLowerCase();
let twins = DB.catalog.filter(x => x.id !== r.id && extractCleanCellCode(x.pmodel).toLowerCase() === cellKey);
if (twins.length < 2) {
twins = DB.catalog.filter(x => x.id !== r.id && x.cat === r.cat && Math.abs(Number(x.max_hz) - Number(r.max_hz)) <= 60 && String(x.ptype).slice(0, 6) === String(r.ptype).slice(0, 6));
}
if (twins.length < 2) {
twins = DB.catalog.filter(x => x.id !== r.id && x.cat === r.cat);
}
twins.sort((a, b) => a.hand - b.hand);
return { cellCode, totalTwins: twins.length, topTwins: twins.slice(0, 6) };
}
function buildOemPanelTwinsCardHtml(r) {
const t = findOemPanelTwins(r);
if (!t.topTwins.length) return "";
const cheapest = t.topTwins[0];
const savingRub = r.hand - cheapest.hand;
const savingBadge = savingRub > 500
? `<span class="bg-emerald-100 text-emerald-950 font-bold px-2 py-0.5 rounded">Самый выгодный клон (${cheapest.model}) дешевле на ${savingRub.toLocaleString("ru-RU")} ₽!</span>`
: `<span class="bg-blue-100 text-blue-950 font-bold px-2 py-0.5 rounded">Эта модель — одна из самых выгодных на данной матрице!</span>`;
const twinButtons = t.topTwins.map(tw => {
const diff = tw.hand - r.hand;
const diffStr = diff < 0 ? `(${diff.toLocaleString("ru-RU")} ₽)` : (diff > 0 ? `(+${diff.toLocaleString("ru-RU")} ₽)` : "(та же цена)");
return `<button type="button" data-twin-mdl-id="${tw.id}" class="twin-jump-btn oem-twins-item px-2.5 py-1.5 rounded-lg text-left hover:border-blue-500 transition flex items-center justify-between gap-2">
<div>
<strong class="underline">${tw.brand} ${tw.model}</strong> <span class="text-[10px] opacity-80">[${tw.tier.split(" ")[0]}]</span>
</div>
<div class="font-bold whitespace-nowrap">${tw.hand.toLocaleString("ru-RU")} ₽ <span class="text-[10px] font-normal">${diffStr}</span></div>
</button>`;
}).join("");
return `<div class="oem-twins-card p-3 rounded-xl space-y-2 shadow-sm">
<div class="flex flex-wrap items-center justify-between gap-2">
<div class="oem-twins-title font-bold text-xs">Детектор OEM-клонов и альтернатив на той же матрице (${t.cellCode} — найдено ещё ${t.totalTwins} мод.):</div>
${savingBadge}
</div>
<div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-1.5 text-[11px]">
${twinButtons}
</div>
<div class="pt-1 flex justify-end">
<button type="button" data-filter-cell="${t.cellCode.replace(/"/g, '&quot;')}" class="btn-filter-by-cell bg-blue-600 hover:bg-blue-500 text-white font-bold px-3 py-1 rounded-lg text-[11px] transition">
Показать все ${t.totalTwins + 1} моделей на матрице «${t.cellCode}» в главной таблице
</button>
</div>
</div>`;
}
function computePowerThermalAndUps(r) {
const pwrStr = String(r.pwr || "");
const mSdr = pwrStr.match(/SDR[^:]*:\s*~?(\d+)\s*[–-]\s*(\d+)\s*Вт/i) || pwrStr.match(/(\d+)\s*[–-]\s*(\d+)\s*Вт/i);
const mHdr = pwrStr.match(/HDR[^:]*:\s*~?(\d+)\s*[–-]\s*(\d+)\s*Вт/i) || pwrStr.match(/Пик[^:]*:\s*~?(\d+)\s*Вт/i);
const diag = Number(r.diag) || 27;
const zones = Number(r.zones) || 0;
let sdrW = mSdr ? Math.round((Number(mSdr[1]) + Number(mSdr[2])) / 2) : Math.round(diag * 1.15);
let hdrW = mHdr ? (mHdr[2] ? Number(mHdr[2]) : Number(mHdr[1])) : (zones >= 500 && zones < 100000 ? Math.round(sdrW * 2.4) : Math.round(sdrW * 1.65));
sdrW = Math.max(18, Math.min(95, sdrW));
hdrW = Math.max(sdrW + 15, Math.min(220, hdrW));
const dailyWh = (sdrW * 4.5) + (hdrW * 1.5);
const kwhYear = Number(((dailyWh * 365) / 1000).toFixed(1));
const rubYear = Math.round(kwhYear * 6.5);
const btuSdr = Math.round(sdrW * 3.412);
const btuHdr = Math.round(hdrW * 3.412);
const heatVerdict = hdrW <= 65
? "Холодный экран (не нагревает воздух перед лицом даже летом)"
: (hdrW <= 110 ? "Умеренное тепловыделение в HDR (желательно проветривание)" : "Высокое тепловыделение в HDR (работает как мини-обогреватель на пиковой яркости)");
const totalSystemW = hdrW + 550;
const upsVa = totalSystemW <= 630 ? "1000 ВА / 600 Вт" : (totalSystemW <= 850 ? "1500 ВА / 900 Вт (Pure Sine Wave APFC)" : "2000 ВА / 1200 Вт (Pure Sine Wave APFC)");
return { sdrW, hdrW, kwhYear, rubYear, btuSdr, btuHdr, heatVerdict, upsVa };
}
function computeFaldZoneGeometryAndBlooming(r) {
const g = computePhysicalSizeAndRetina(r);
const zones = Number(r.zones) || 0;
const pt = String(r.ptype || "").toUpperCase();
const widthMm = g.widthCm * 10;
const heightMm = g.heightCm * 10;
if (zones >= 100000 || pt.includes("OLED")) {
return {
mode: "oled",
gridStr: "Попиксельное управление (~8.3 млн самосветящихся субпикселей)",
zoneSizeMm: `${g.dotPitchMm} × ${g.dotPitchMm} мм (размер 1 пикселя)`,
haloScore: 100,
haloVerdict: "Эталон 100/100: полное отсутствие ореолов (Zero Blooming) вокруг мелких звёзд, курсора и субтитров на абсолютно чёрном фоне",
haloRadiusPx: 0
};
}
if (zones >= 160) {
const aspect = widthMm / Math.max(100, heightMm);
const cols = Math.max(8, Math.round(Math.sqrt(zones * aspect)));
const rows = Math.max(6, Math.round(zones / cols));
const zW = Number((widthMm / cols).toFixed(1));
const zH = Number((heightMm / rows).toFixed(1));
const haloScore = zones >= 2000 ? 92 : (zones >= 1000 ? 85 : (zones >= 500 ? 76 : 66));
const haloRadiusPx = zones >= 2000 ? 5 : (zones >= 1000 ? 8 : (zones >= 500 ? 12 : 16));
const haloVerdict = zones >= 2000
? `Рекордная плотность Mini-LED (${haloScore}/100): минимальный ореол только под острым углом на сложных субтитрах`
: (zones >= 1000
? `Высокая точность FALD (${haloScore}/100): отличная отсечка чёрного фона в играх и кино (рекомендуется профиль Local Dimming: Medium / Standard)`
: `Базовый FALD (${haloScore}/100): заметно повышает контраст в HDR, но вокруг яркого курсора на чёрном фоне виден мягкий ореол`);
return {
mode: "miniled",
gridStr: `Матрица FALD: ~${cols} × ${rows} (${zones} независимых зон)`,
zoneSizeMm: `${zW} × ${zH} мм (габарит 1 зоны подсветки)`,
haloScore,
haloVerdict,
haloRadiusPx
};
}
return {
mode: "edgelit",
gridStr: "Краевая / глобальная подсветка без мелкой сетки FALD (0 зон)",
zoneSizeMm: `Весь экран (${Math.round(widthMm)} × ${Math.round(heightMm)} мм)`,
haloScore: pt.includes("VA") ? 52 : 38,
haloVerdict: pt.includes("VA")
? "Высокий нативный контраст VA (~3000–4000:1), но без локального затемнения FALD в HDR светится вся подложка"
: "Стандартный контраст IPS (~1000–1300:1): ориентирован на SDR и киберспорт при внешнем освещении",
haloRadiusPx: 26
};
}
function computeEndToEndSystemLatency(r) {
const hz = Math.max(60, Number(r.max_hz) || Number(r.hz) || 144);
const gtg = Number(r.gtg80) || 2.5;
const lagStr = String(r.in_lag || "");
const mScaler = lagStr.match(/Выкл\):\s*~?(\d+(?:\.\d+)?)/i) || lagStr.match(/~(\d+(?:\.\d+)?)\s*мс/i);
const scalerMs = mScaler ? Number(mScaler[1]) : 1.1;
const hasHeavyFaldBuf = lagStr.includes("буфериз") || lagStr.includes("+8.") || lagStr.includes("+9.");
const faldAddMs = (Number(r.zones) > 0 && Number(r.zones) < 100000) ? (hasHeavyFaldBuf ? 9.1 : 1.1) : 0.0;
const mouseAndPcMs = Number((1.0 + Math.max(1.4, 360 / hz)).toFixed(1));
const scanoutAvgMs = Number(((1000 / hz) * 0.5).toFixed(2));
const totalSdrMs = Number((mouseAndPcMs + scanoutAvgMs + scalerMs + gtg).toFixed(1));
const totalHdrFaldMs = Number((totalSdrMs + faldAddMs).toFixed(1));
const esportsTier = totalSdrMs <= 6.5
? "Ультра-киберспорт (Tier-0 для CS2 / Valorant / OW2 — мгновенный отклик)"
: (totalSdrMs <= 10.5 ? "Высокий соревновательный класс (отличная отзывчивость без киселя)" : "Комфортный игровой / рабочий класс");
return { mouseAndPcMs, scanoutAvgMs, scalerMs, gtg, faldAddMs, totalSdrMs, totalHdrFaldMs, esportsTier };
}
function computeCie1931PrimariesAndLutText(r) {
const pt = String(r.ptype || "").toUpperCase();
const dci = Number(r.dci) || 95;
const argb = Number(r.argb) || 88;
let rx = 0.680, ry = 0.315, gx = 0.255, gy = 0.695, bx = 0.148, by = 0.058;
if (pt.includes("QD-OLED") || dci >= 98) {
rx = 0.692; ry = 0.306; gx = 0.232; gy = 0.718; bx = 0.146; by = 0.048;
} else if (pt.includes("WOLED")) {
rx = 0.684; ry = 0.314; gx = 0.258; gy = 0.692; bx = 0.145; by = 0.054;
} else if (argb >= 96) {
rx = 0.675; ry = 0.320; gx = 0.215; gy = 0.710; bx = 0.148; by = 0.060;
}
return [
`====================================================================`,
`ПРОГРАММНЫЙ ПРОФИЛЬ sRGB CLAMP, ГАММЫ 2.20 И КООРДИНАТ CIE 1931 (x, y)`,
`Монитор: ${r.brand} — ${r.model} (${r.ptype} | ${r.pmodel})`,
`Паспортные цветовые охваты: ${r.srgb}% sRGB | ${r.argb}% Adobe RGB | ${r.dci}% DCI-P3`,
`====================================================================`,
``,
`1. РАСЧЕТНЫЕ КООРДИНАТЫ ПЕРВИЧНЫХ ЦВЕТОВ CIE 1931 (ДЛЯ NOVIDEO_SRGB / COLORCONTROL / DISPLAYCAL):`,
`- Red (Красный): x = ${rx.toFixed(3)}, y = ${ry.toFixed(3)}`,
`- Green (Зеленый): x = ${gx.toFixed(3)}, y = ${gy.toFixed(3)}`,
`- Blue (Синий) : x = ${bx.toFixed(3)}, y = ${by.toFixed(3)}`,
`- White (Белый D65, 6500K): x = 0.3127, y = 0.3290`,
``,
`2. НАСТРОЙКА ИДЕАЛЬНОГО sRGB С ЧЕСТНОЙ ГАММОЙ 2.20 (БЕЗ ВЫСВЕТЛЕНИЯ ТЕНЕЙ):`,
`- Аудит встроенного режима sRGB в мониторе: ${r.srgb_audit}`,
`- Пошаговый рецепт для видеокарт NVIDIA (утилита novideo_srgb / ColorControl):`,
` 1) В меню монитора (OSD) оставьте режим «User / Standard» (широкий охват, где разблокированы ползунки яркости и R-G-B).`,
` 2) Запустите novideo_srgb, отметьте галочкой ваш дисплей ${r.model} и нажмите «Advanced».`,
` 3) Выберите «Use EDID primaries» (или введите координаты CIE 1931 выше), Target: sRGB.`,
` 4) В поле Transfer Function (Tone Response Curve) выберите «Pure Power 2.20» (вместо sRGB Piecewise) — это даст глубокий черный цвет в темных сценах без серой пелены.`,
`- Для Windows 11 (23H2 / 24H2+):`,
` Параметры -> Система -> Дисплей -> Управление цветом -> Включить «Автоматическое управление цветом для приложений (ACM)».`,
`====================================================================`
].join("\r\n");
}
function buildSubpixelAndEyeCardHtml(r) {
const sp = computeSubpixelAndClearType(r);
const eye = computeEyeSafeScore(r);
return `<div class="subpixel-eye-card p-3 rounded-xl space-y-2 shadow-sm">
<div class="subpixel-eye-title font-bold text-xs">Субпиксельная схема чёткости шрифтов и Индекс безопасности для чувствительных глаз:</div>
<div class="grid grid-cols-1 md:grid-cols-3 gap-2 text-[11px]">
<div class="subpixel-eye-item p-2 rounded-lg flex items-center gap-2.5">
${sp.svgBox}
<div>
<strong>${sp.layoutName}</strong><br/>
Чёткость текста: <strong>${sp.clarityScore}</strong>
</div>
</div>
<div class="subpixel-eye-item p-2 rounded-lg">
<strong>Рецепт сглаживания шрифтов (Windows / macOS):</strong><br/>
${sp.osRecipe}.
</div>
<div class="subpixel-eye-item p-2 rounded-lg">
<strong>Индекс комфорта глаз: ${eye.score} / 100</strong><br/>
${eye.notes}.
</div>
</div>
</div>`;
}
function formatSecondaryCurrencySuffix(r) {
const mode = String((document.getElementById("selCatalogCurrencyView") || {}).value || "rub_usd");
if (mode === "rub_only" || mode === "usd_only" || mode === "cny_only") return "";
if (mode === "all_three") return ` <span class="text-slate-500 font-normal ml-1">($${r.usd} / ¥${r.cny})</span>`;
return ` <span class="text-slate-500 font-normal ml-1">($${r.usd})</span>`;
}
function renderPriceAndDutyHtml(r) {
const hasDirect = hasDirectStoreCard(r);
const rubVal = Number(r.rub) || 0;
const handVal = Number(r.hand) || 0;
const dutyVal = Number(r.duty) || 0;
const gpuInfo = computeGpuAndCableVerdict(r);
const flowSpan = `<span class="text-[10px] text-slate-500 dark:text-slate-400 font-medium" title="${gpuInfo.verdict}">Поток ${gpuInfo.gbps10bit} Гбит/с</span>`;
if (!hasDirect || (rubVal <= 0 && handVal <= 0)) {
const syncBtnZero = hasDirect
? `<button type="button" data-sync-price-id="${r.id}" class="btn-sync-single text-[10px] text-blue-600 dark:text-sky-400 hover:underline font-semibold ml-1.5" title="Проверить актуальную цену по прямой ссылке">По ссылке</button>`
: "";
const _vpRub = Number(r.price_verified_rub || 0);
const _vpPrev = Number(r.price_prev_rub || 0);
const _vpDateRaw = String(r.price_checked_at || "");
const _vpDateFmt = /^\d{4}-\d{2}-\d{2}$/.test(_vpDateRaw) ? _vpDateRaw.split("-").reverse().join(".") : _vpDateRaw;
const _vpStore = String(r.price_store || (Array.isArray(r.stores) && r.stores[0] ? r.stores[0].name : "РФ"));
const _vpDelta = (_vpRub > 0 && _vpPrev > 0 && _vpPrev !== _vpRub)
? (_vpRub < _vpPrev
? `<span class="text-[10px] font-semibold text-emerald-600 dark:text-emerald-400 ml-1" title="Цена снизилась (было ${_vpPrev.toLocaleString("ru-RU")} ₽)">↓</span>`
: `<span class="text-[10px] font-semibold text-slate-500 dark:text-slate-400 ml-1" title="Цена выросла (было ${_vpPrev.toLocaleString("ru-RU")} ₽)">↑</span>`)
: "";
const statusLbl = (hasDirect && _vpRub > 0)
? `<span class="font-bold text-slate-900 dark:text-white">${_vpRub.toLocaleString("ru-RU")} ₽</span>${_vpDelta}<span class="text-[10px] font-normal text-slate-500 dark:text-slate-400 ml-1">(${_vpStore}${_vpDateFmt ? " • пров. " + _vpDateFmt : ""})</span>`
: (hasDirect ? "Цена в магазине по ссылке" : "Нет прямой ссылки");
return `<div class="font-semibold text-slate-700 dark:text-slate-300 mb-0.5 flex flex-wrap items-center">${statusLbl}</div>
<div class="mt-0.5 mb-1">${flowSpan}</div>`;
}
const baseStr = formatCurrencyAmount(rubVal, r.usd, r.cny);
const secSuffix = formatSecondaryCurrencySuffix(r);
const liveBadge = r._live_updated
? `<span class="inline-block bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-200 border border-slate-300 dark:border-slate-600 text-[10px] font-semibold px-1.5 py-0.5 rounded ml-1" title="Цена синхронизирована по ссылке (${r._live_updated})">Онлайн</span>`
: "";
const syncBtn = `<button type="button" data-sync-price-id="${r.id}" class="btn-sync-single text-[10px] text-blue-600 dark:text-sky-400 hover:underline font-semibold ml-1.5" title="Проверить и пересчитать актуальную цену онлайн по прямой ссылке на магазин">По ссылке</button>`;
const deal = computeDealStatusAndSparkline(r);
const metaRow = deal.badgeHtml
? `<div class="mt-0.5 mb-1 flex flex-wrap items-center gap-1.5">${deal.badgeHtml}${flowSpan}</div>`
: `<div class="mt-0.5 mb-1">${flowSpan}</div>`;
if (dutyVal > 0) {
return `<div class="font-bold text-slate-900 dark:text-slate-100 flex flex-wrap items-center">${baseStr}${secSuffix}${deal.sparkSvg}${liveBadge}${syncBtn}</div>
<div class="text-[11px] font-semibold text-amber-900 dark:text-amber-200 bg-amber-50 dark:bg-amber-950/40 border border-amber-200 dark:border-amber-800 px-1.5 py-0.5 rounded mt-0.5">
+${dutyVal.toLocaleString("ru-RU")} ₽ пошлина → <strong>${formatCurrencyAmount(handVal, r.usd, r.cny)} на руки</strong>
</div>
${metaRow}`;
}
return `<div class="font-bold text-slate-900 dark:text-slate-100 mb-0.5 flex flex-wrap items-center">${baseStr}${secSuffix}${deal.sparkSvg}${liveBadge}${syncBtn}</div>
<div class="text-[10px] text-slate-600 dark:text-slate-400">Пошлина 0 ₽ (по прямой ссылке РФ)</div>
${metaRow}`;
}
let currentModalModelId = null;
function parseHdrAplValues(r) {
const s = String(r.hdr_apl || "") + " | " + String(r.hdr_full || "");
const m2 = s.match(/2%[^:]*:\s*~?(\d+)/i);
const m10 = s.match(/10%[^:]*:\s*~?(\d+)/i);
const m100 = s.match(/100%[^:]*:\s*~?(\d+)/i);
const mRgb = s.match(/RGB[^:]*:\s*~?(\d+)/i);
const p2 = m2 ? Number(m2[1]) : (Number(r.hdr) || Number(r.sdr_max) || 350);
const p10 = m10 ? Number(m10[1]) : Math.round(p2 * 0.75);
const p100 = m100 ? Number(m100[1]) : (Number(r.sdr_max) || 300);
const pRgb = mRgb ? Number(mRgb[1]) : Math.round(p10 * 0.8);
return { p2, p10, p100, pRgb, sdr: Number(r.sdr_max) || 300 };
}
function buildModelSvgChartsHtml(r) {
const apl = parseHdrAplValues(r);
const maxNit = Math.max(1600, apl.p2, apl.p10, apl.p100, apl.pRgb, apl.sdr);
const bars = [
["HDR 2% (Детали)", apl.p2, "#f59e0b"],
["HDR 10% (Окно)", apl.p10, "#eab308"],
["HDR 100% (Весь экран / ABL)", apl.p100, "#10b981"],
["Чистая яркость RGB", apl.pRgb, "#ec4899"],
["SDR Макс. (100% окно)", apl.sdr, "#3b82f6"],
];
const hdrSvg = `<svg viewBox="0 0 380 125" class="w-full h-28 overflow-visible">
${bars.map(([lbl, val, col], idx) => {
const y = idx * 24 + 4;
const w = Math.max(6, Math.round((val / maxNit) * 180));
return `<g transform="translate(0, ${y})">
<text x="0" y="13" font-size="10" fill="currentColor" font-weight="600">${lbl}</text>
<rect x="148" y="2" width="180" height="14" rx="4" fill="#e2e8f0" opacity="0.35"></rect>
<rect x="148" y="2" width="${w}" height="14" rx="4" fill="${col}"></rect>
<text x="${153 + w}" y="13" font-size="10" fill="currentColor" font-weight="700">${val} нит</text>
</g>`;
}).join("")}
</svg>`;
const frameMs = Number((1000 / Math.max(60, Number(r.max_hz) || 60)).toFixed(2));
const gtg80 = Number(r.gtg80) || 1;
const gtg100 = Number(r.gtg100) || (gtg80 * 1.5);
const maxMs = Math.max(12, frameMs * 1.4, gtg100 * 1.2);
const fitsWindow = gtg80 <= frameMs;
const gtgBars = [
["Отклик GtG 80%", gtg80, "#0d9488"],
["Полный GtG 100%", gtg100, "#6366f1"],
[`Окно кадра (${r.max_hz} Гц)`, frameMs, "#f43f5e"],
];
const gtgSvg = `<svg viewBox="0 0 380 95" class="w-full h-24 overflow-visible">
${gtgBars.map(([lbl, val, col], idx) => {
const y = idx * 26 + 6;
const w = Math.max(4, Math.round((val / maxMs) * 185));
return `<g transform="translate(0, ${y})">
<text x="0" y="14" font-size="10" fill="currentColor" font-weight="600">${lbl}</text>
<rect x="140" y="2" width="185" height="15" rx="4" fill="#e2e8f0" opacity="0.35"></rect>
<rect x="140" y="2" width="${w}" height="15" rx="4" fill="${col}"></rect>
<text x="${145 + w}" y="14" font-size="10" fill="currentColor" font-weight="700">${val} мс</text>
</g>`;
}).join("")}
</svg>`;
return `<div class="grid grid-cols-1 md:grid-cols-2 gap-3 bg-slate-50 p-3 rounded-xl border border-slate-200">
<div>
<div class="font-bold text-slate-800 mb-1">Декомпозиция яркости HDR по окнам APL и ABL</div>
${hdrSvg}
</div>
<div>
<div class="font-bold text-slate-800 mb-1">Скорость матрицы GtG против окна кадра (${r.max_hz} Гц = ${frameMs} мс)</div>
${gtgSvg}
<div class="text-[11px] font-semibold ${fitsWindow ? 'text-emerald-800' : 'text-amber-800'} mt-0.5">
${fitsWindow ? 'Переход GtG 80% полностью укладывается в окно обновления кадра (чистая четкость без шлейфов)' : 'Переход GtG 80% близок к длительности кадра — используйте рекомендуемый профиль Overdrive'}
</div>
</div>
</div>`;
}
function openPvzInspectionModal(id) {
const r = DB.catalog.find(x => x.id === id);
if (!r) return;
document.getElementById("mdlPvzTitle").textContent = `${r.brand} — ${r.model}`;
const srvEntry = DB.ref_sheets.service_menus.find(s => s.brand.toLowerCase() === r.brand.toLowerCase()) ||
DB.ref_sheets.service_menus.find(s => r.brand.toLowerCase().includes(s.brand.toLowerCase().split(" ")[0])) ||
{ howto: "Зажать джойстик вниз/вверх или кнопку Menu при включении кабеля питания (зависит от шасси OEM KTC / Sanc / Innocn)." };
const body = document.getElementById("mdlPvzBody");
body.innerHTML = `
<div class="bg-emerald-50 border border-emerald-200 p-3 rounded-xl space-y-1">
<div class="flex flex-wrap items-center justify-between gap-1">
<span class="font-bold text-emerald-950 text-sm">${r.model}</span>
<span class="bg-emerald-100 text-emerald-900 font-bold px-2 py-0.5 rounded">${r.tier}</span>
</div>
<div class="text-slate-700">Экран: <strong>${r.diag}" • ${r.res} • ${r.hz} Гц</strong> | Покрытие: <strong>${r.coat}</strong></div>
<div class="text-slate-900">Ожидаемая матрица в Service OSD: <code class="bg-amber-100 text-amber-950 font-bold px-1.5 py-0.5 rounded">${r.pmodel}</code></div>
<div class="text-slate-600 text-[11px]">OEM-платформа: ${r.oem}</div>
</div>
<div class="bg-blue-50 border border-blue-200 p-3 rounded-xl space-y-1">
<div class="font-bold text-blue-950">Как войти в Инженерное (Сервисное) меню (${r.brand}):</div>
<div class="text-slate-800 leading-relaxed">${srvEntry.howto}</div>
</div>
<div class="bg-white border border-slate-200 p-3 rounded-xl space-y-2">
<div class="flex items-center justify-between">
<span class="font-bold text-slate-900">Пошаговый чек-лист проверки в ПВЗ (отмечайте при осмотре):</span>
<span id="lblPvzProgress" class="font-bold text-emerald-700">0 / 4</span>
</div>
<label class="flex items-start gap-2.5 p-2 rounded-lg hover:bg-slate-50 cursor-pointer border border-slate-100">
<input type="checkbox" class="pvz-step-chk accent-emerald-600 w-4 h-4 mt-0.5" />
<span><strong>Шаг 1. Сверка модели матрицы и герцовки:</strong> В сервисном меню проверить строку <code>Panel / LCD Model</code> (ожидается <strong>${r.pmodel}</strong>) и в параметрах дисплея ОС выставить максимальные <strong>${r.max_hz} Гц</strong>.</span>
</label>
<label class="flex items-start gap-2.5 p-2 rounded-lg hover:bg-slate-50 cursor-pointer border border-slate-100">
<input type="checkbox" class="pvz-step-chk accent-emerald-600 w-4 h-4 mt-0.5" />
<span><strong>Шаг 2. Проверка часов наработки (Backlight Hours):</strong> В сервисном меню счетчик <code>Time / On Time / Backlight</code> у нового монитора должен быть <strong>0–5 часов</strong> (заводской прогон).</span>
</label>
<label class="flex items-start gap-2.5 p-2 rounded-lg hover:bg-slate-50 cursor-pointer border border-slate-100">
<input type="checkbox" class="pvz-step-chk accent-emerald-600 w-4 h-4 mt-0.5" />
<span><strong>Шаг 3. Проверка на битые пиксели, DSE и 5% Grey Banding:</strong> Запустить заливки ниже (черный, белый, RGB, 5% и 20% серый) и убедиться в отсутствии битых точек и пятен.</span>
</label>
<label class="flex items-start gap-2.5 p-2 rounded-lg hover:bg-slate-50 cursor-pointer border border-slate-100">
<input type="checkbox" class="pvz-step-chk accent-emerald-600 w-4 h-4 mt-0.5" />
<span><strong>Шаг 4. Проверка подсветки, FALD и отсутствия писка (Coil Whine):</strong> На 100% яркости послушать корпус сверху (нет ли высокочастотного писка дросселей) и проверить работу Local Dimming (${r.zones >= 100000 ? "Попиксельный OLED" : r.zones + " зон"}).</span>
</label>
</div>
<div class="bg-slate-50 border border-slate-300 p-3 rounded-xl space-y-2">
<div class="font-bold text-slate-900">Визуальный атлас дефектов в ПВЗ (как за 10 секунд отличить особенность матрицы от гарантийного брака):</div>
<div class="grid grid-cols-1 sm:grid-cols-2 gap-2 text-[11px]">
<div class="bg-white p-2 rounded-lg border border-slate-200 flex items-center gap-2.5">
<svg viewBox="0 0 60 42" class="w-14 h-10 bg-slate-950 rounded border border-slate-700 shrink-0">
<circle cx="8" cy="36" r="14" fill="#fbbf24" opacity="0.28"/>
<rect x="28" y="0" width="8" height="7" fill="#ffffff" opacity="0.85"/>
</svg>
<div>
<strong>1. IPS Glow (Норма) vs Засвет BLB (Брак):</strong><br/>
Мягкое свечение в углу, меняющееся при наклоне головы — это норма (Glow). Острый яркий луч из-под самой рамки, не меняющийся при наклоне — пережатие рамки (Брак).
</div>
</div>
<div class="bg-white p-2 rounded-lg border border-slate-200 flex items-center gap-2.5">
<svg viewBox="0 0 60 42" class="w-14 h-10 bg-slate-950 rounded border border-slate-700 shrink-0">
<rect x="0" y="0" width="30" height="42" fill="#050505"/>
<rect x="30" y="0" width="30" height="42" fill="#f8fafc"/>
<circle cx="15" cy="21" r="2.2" fill="#ff0055"/>
<circle cx="45" cy="21" r="2.2" fill="#000000"/>
</svg>
<div>
<strong>2. Горящий пиксель vs Тёмная точка:</strong><br/>
Яркая белая/красная/зелёная точка на чёрном фоне (Bright Dot) сильно бросается в глаза в кино — лучше сразу оформить отказ в ПВЗ.
</div>
</div>
<div class="bg-white p-2 rounded-lg border border-slate-200 flex items-center gap-2.5">
<svg viewBox="0 0 60 42" class="w-14 h-10 bg-[#141414] rounded border border-slate-700 shrink-0">
<rect x="10" y="0" width="4" height="42" fill="#222222"/>
<rect x="22" y="0" width="5" height="42" fill="#202020"/>
<rect x="44" y="0" width="1.5" height="42" fill="#22c55e"/>
</svg>
<div>
<strong>3. 5% Grey Banding vs Полоса драйвера:</strong><br/>
Лёгкие серые «шторы» на новом OLED уходят после 1-й очистки пикселей. Тонкая цветная линия во весь экран — обрыв шлейфа (100% брак).
</div>
</div>
<div class="bg-white p-2 rounded-lg border border-slate-200 flex items-center gap-2.5">
<svg viewBox="0 0 60 42" class="w-14 h-10 bg-slate-100 rounded border border-slate-400 shrink-0">
<rect x="22" y="14" width="14" height="12" rx="2" fill="#475569" opacity="0.65"/>
</svg>
<div>
<strong>4. Проверка зон Mini-LED на белом поле:</strong><br/>
На 100% белой заливке не должно быть потухшего серого квадратика (выгоревшего диода одной зоны FALD).
</div>
</div>
</div>
</div>
<div class="bg-emerald-50/90 dark:bg-slate-800 border-2 border-emerald-400 dark:border-emerald-600 p-3 rounded-xl space-y-2.5">
<div class="flex flex-wrap items-center justify-between gap-2">
<div class="font-extrabold text-emerald-950 dark:text-emerald-300 text-xs">Генератор акта осмотра ПВЗ (выявленные / не выявленные неисправности):</div>
<span class="bg-emerald-700 text-white font-bold px-2 py-0.5 rounded text-[10px]">Печатает только чистый акт без остального сайта</span>
</div>
<div class="grid grid-cols-1 sm:grid-cols-3 gap-2 text-[11px]">
<div>
<label class="block font-bold text-slate-700 dark:text-slate-300 mb-0.5">Модель монитора:</label>
<input id="inpPvzRepModel" type="text" value="${(r.brand + ' — ' + r.model).replace(/"/g, '&quot;')}" class="w-full border border-slate-300 dark:border-slate-600 rounded-lg px-2 py-1 bg-white dark:bg-slate-900 font-bold text-slate-900 dark:text-white" />
</div>
<div>
<label class="block font-bold text-slate-700 dark:text-slate-300 mb-0.5">Магазин / ПВЗ и S/N:</label>
<input id="inpPvzRepSn" type="text" placeholder="DNS / Ozon / WB • S/N: ..." class="w-full border border-slate-300 dark:border-slate-600 rounded-lg px-2 py-1 bg-white dark:bg-slate-900 text-slate-900 dark:text-white" />
</div>
<div>
<label class="block font-bold text-slate-700 dark:text-slate-300 mb-0.5">Матрица и часы наработки:</label>
<input id="inpPvzRepPanelCode" type="text" value="${String(r.pmodel || '').replace(/"/g, '&quot;')} • 0–5 ч" class="w-full border border-slate-300 dark:border-slate-600 rounded-lg px-2 py-1 bg-white dark:bg-slate-900 text-slate-900 dark:text-white" />
</div>
</div>
<div class="grid grid-cols-1 sm:grid-cols-2 gap-1.5 text-[11px]">
<label class="flex items-center gap-2 bg-white dark:bg-slate-900 p-2 rounded-lg border border-slate-200 dark:border-slate-700 cursor-pointer">
<input type="checkbox" id="chkRepBoxIntact" checked class="w-4 h-4 accent-emerald-600" />
<span>1. Заводской скотч, корпус и покрытие без царапин</span>
</label>
<label class="flex items-center gap-2 bg-white dark:bg-slate-900 p-2 rounded-lg border border-slate-200 dark:border-slate-700 cursor-pointer">
<input type="checkbox" id="chkRepZeroDead" checked class="w-4 h-4 accent-emerald-600" />
<span>2. Битые тёмные и горящие яркие пиксели: 0 шт.</span>
</label>
<label class="flex items-center gap-2 bg-white dark:bg-slate-900 p-2 rounded-lg border border-slate-200 dark:border-slate-700 cursor-pointer">
<input type="checkbox" id="chkRepNoBleed" checked class="w-4 h-4 accent-emerald-600" />
<span>3. Нет сильных засветов рамки (Bleed) и пыли под стеклом</span>
</label>
<label class="flex items-center gap-2 bg-white dark:bg-slate-900 p-2 rounded-lg border border-slate-200 dark:border-slate-700 cursor-pointer">
<input type="checkbox" id="chkRepGrey5Ok" checked class="w-4 h-4 accent-emerald-600" />
<span>4. Однородность 5% Grey и 50% Grey без бандинга и тинта</span>
</label>
<label class="flex items-center gap-2 bg-white dark:bg-slate-900 p-2 rounded-lg border border-slate-200 dark:border-slate-700 cursor-pointer">
<input type="checkbox" id="chkRepFullHzOk" checked class="w-4 h-4 accent-emerald-600" />
<span>5. Стабильно держит ${r.max_hz} Гц и 10-bit без миганий</span>
</label>
<label class="flex items-center gap-2 bg-white dark:bg-slate-900 p-2 rounded-lg border border-slate-200 dark:border-slate-700 cursor-pointer">
<input type="checkbox" id="chkRepNoCoilWhine" checked class="w-4 h-4 accent-emerald-600" />
<span>6. Нет писка дросселей (Coil Whine) и шума вентилятора</span>
</label>
</div>
<input id="inpPvzRepNotes" type="text" placeholder="Дополнительные заметки (если обнаружен дефект — снимите соответствующую галочку выше)..." class="w-full border border-slate-300 dark:border-slate-600 rounded-lg px-2.5 py-1.5 bg-white dark:bg-slate-900 text-slate-900 dark:text-white text-[11px]" />
<div id="divPvzReportLiveSummary" class="bg-slate-900 text-white border border-slate-700 rounded-xl p-2.5 text-[11px] space-y-1.5"></div>
<div class="flex flex-wrap items-center justify-between gap-2 pt-1">
<button type="button" id="btnDownloadPvzReportTxt" class="bg-emerald-600 hover:bg-emerald-500 text-white font-extrabold px-3 py-1.5 rounded-xl shadow transition text-xs flex-1">Скачать акт ПВЗ (.txt)</button>
<button type="button" id="btnPrintPvzReport" class="bg-teal-700 hover:bg-teal-600 text-white font-extrabold px-3 py-1.5 rounded-xl shadow transition text-xs flex-1">Распечатать акт неисправностей</button>
</div>
</div>
<div class="flex flex-wrap items-center justify-between gap-2 pt-1">
<button id="btnStartOfflinePixelTest" class="bg-indigo-600 hover:bg-indigo-500 text-white font-bold px-3.5 py-2 rounded-xl shadow transition flex-1 text-center">
Запустить встроенный Офлайн-тест экрана (12 режимов)
</button>
<button id="btnDownloadPvzReturnClaim" class="bg-amber-600 hover:bg-amber-500 text-white font-bold px-3 py-2 rounded-xl shadow transition" title="Скачать готовый юридический бланк заявления на возврат / обмен монитора по ст. 26.1 и ст. 18 ЗоЗПП для Ozon / WB / DNS / Ситилинк">
Бланк возврата (ЗоЗПП .txt)
</button>
<a href="https://testufo.com/frameskipping" target="_blank" rel="noopener" class="bg-slate-800 hover:bg-slate-700 text-white font-semibold px-3 py-2 rounded-xl transition">TestUFO</a>
</div>
`;
body.querySelectorAll(".pvz-step-chk").forEach(chk => {
chk.addEventListener("change", () => {
const done = body.querySelectorAll(".pvz-step-chk:checked").length;
document.getElementById("lblPvzProgress").textContent = `${done} / 4`;
});
});
["inpPvzRepModel", "inpPvzRepSn", "inpPvzRepPanelCode", "inpPvzRepNotes", "chkRepBoxIntact", "chkRepZeroDead", "chkRepNoBleed", "chkRepGrey5Ok", "chkRepFullHzOk", "chkRepNoCoilWhine"].forEach(fid => {
const el = document.getElementById(fid);
if (el) {
el.addEventListener("change", renderPvzLiveSummaryBox);
el.addEventListener("input", renderPvzLiveSummaryBox);
}
});
renderPvzLiveSummaryBox();
const btnDlAct = document.getElementById("btnDownloadPvzReportTxt");
if (btnDlAct) {
btnDlAct.addEventListener("click", () => {
const txt = buildPvzInspectionReportText();
const blob = new Blob([txt], { type: "text/plain;charset=utf-8" });
const a = document.createElement("a");
a.href = URL.createObjectURL(blob);
a.download = `${r.model.replace(/[^a-zA-Z0-9_-]/g, "_")}_PVZ_Inspection_Act.txt`;
a.click();
showToast("Акт осмотра ПВЗ (выявленные / не выявленные неисправности) сохранён в .txt");
});
}
const btnPrAct = document.getElementById("btnPrintPvzReport");
if (btnPrAct) {
btnPrAct.addEventListener("click", printPvzInspectionActOnly);
}
document.getElementById("btnStartOfflinePixelTest").addEventListener("click", startOfflinePixelTester);
document.getElementById("btnDownloadPvzReturnClaim").addEventListener("click", () => {
const txt = generatePvzReturnClaimText(r);
const blob = new Blob([txt], { type: "text/plain;charset=utf-8" });
const a = document.createElement("a");
a.href = URL.createObjectURL(blob);
a.download = `${r.model.replace(/[^a-zA-Z0-9_-]/g, "_")}_Return_Claim_ZoZPP.txt`;
a.click();
showToast("Юридический бланк возврата / претензии по ст. 26.1 и 18 ЗоЗПП скачан!");
});
const mdl = document.getElementById("mdlPvzCard");
mdl.classList.remove("hidden");
mdl.classList.add("flex");
}
const PIXEL_PATTERNS = [
{ bg: "#000000", fg: "#ffffff", name: "1/11. Черное поле (#000000) — проверка засветов, IPS Glow и горящих субпикселей" },
{ bg: "#ffffff", fg: "#000000", name: "2/11. Белое поле (#FFFFFF) — проверка темных битых пикселей и равномерности цветовой температуры (Тинт)" },
{ bg: "#ff0000", fg: "#ffffff", name: "3/11. Красное поле (#FF0000) — проверка красных субпикселей" },
{ bg: "#00ff00", fg: "#000000", name: "4/11. Зеленое поле (#00FF00) — проверка зеленых субпикселей" },
{ bg: "#0000ff", fg: "#ffffff", name: "5/11. Синее поле (#0000FF) — проверка синих субпикселей" },
{ bg: "#0d0d0d", fg: "#e2e8f0", name: "6/11. Темно-серое поле 5% Grey (#0D0D0D) — проверка вертикального бандинга на OLED (эффект жалюзи)" },
{ bg: "#333333", fg: "#ffffff", name: "7/11. Серое поле 20% Grey (#333333) — проверка эффекта грязного экрана (DSE) на Mini-LED и IPS/VA" },
{ bg: "#0f172a", fg: "#ffffff", name: "8/11. Живой UFO-тест отклика и овердрайва (960 / 480 пикс/с — проверка шлейфов VA и артефактов Overdrive)", mode: "ufo" },
{ bg: "#090d16", fg: "#ffffff", name: "9/11. Тест плавности градиентов 8-bit vs 10-bit (проверка ступенек Banding и дизеринга FRC)", mode: "gradient" },
{ bg: "#141414", fg: "#ffffff", name: "10/11. Стресс-тест VRR Flicker (проверка мерцания G-Sync / FreeSync на темно-сером фоне при скачках FPS)", mode: "vrr" },
{ bg: "#1e293b", fg: "#ffffff", name: "11/11. Субпиксельная сетка четкости шрифтов и геометрии (RGB vs BGR vs QD-OLED / WOLED)", mode: "text" },
];
let pixelTestIdx = 0;
let testerAnimFrameId = null;
function stopTesterAnimation() {
if (testerAnimFrameId) {
cancelAnimationFrame(testerAnimFrameId);
testerAnimFrameId = null;
}
}
function startOfflinePixelTester() {
openFullscreenPatternTester(0);
}
function closeOfflinePixelTester() {
closeFullscreenPatternTester();
}
function isNativeDualModeMonitor(r) {
const hzStr = String(r.hz || "");
const altLow = String(r.alttab || "").toLowerCase();
const hay = (String(r.model || "") + " " + String(r.osd || "") + " " + String(r.comm || "")).toLowerCase();
if (hzStr.includes("/")) return true;
if (altLow.includes("режим dual-mode") || (altLow.includes("dual-mode") && !altLow.includes("без dual-mode"))) return true;
return hay.includes("dual-mode") || hay.includes("dual mode") || hay.includes("frame rate boost") || hay.includes("dfhd") || hay.includes("480hz fhd") || hay.includes("320hz fhd") || hay.includes("1000hz");
}
const TURNKEY_CONFIG_STATE = {
arm: "auto",
cable: "auto",
light: "bar_pro",
ups: "none"
};
function computeInteractiveTurnkeyOptions(r) {
const vm = computeVesaMountAndArmTorqueAudit(r);
const cb = computeDetailedCableAndDsc(r);
const up = computeUpsSineWaveAndPowerRecoveryAudit(r);
const hasUsbC = String(r.ports || "").toUpperCase().includes("USB-C") || String(r.ports || "").toUpperCase().includes("THUNDERBOLT");
const isHeavy = vm.effectiveTorqueKg > 8.5 || (Number(r.diag) || 27) >= 34;
const isDp21 = String(r.ports || "").toUpperCase().includes("DP 2.1") || String(r.ports || "").toUpperCase().includes("UHBR");
const armOptions = {
std_gas: { name: "Газлифт 2–9 кг (ONKRON G80 / NB F80 VESA 100×100)", rub: 2600 },
heavy_gas: { name: "Усиленный Heavy-Duty кронштейн 8–20 кг (NB G50 / ONKRON G130 / Ergotron HX)", rub: 6900 },
tall_pole: { name: "Высокая штанга 45–80 см для установки над ноутбуком (ONKRON G100 / Brateck)", rub: 3900 },
none: { name: "Без кронштейна (Использовать штатную заводскую подставку из коробки)", rub: 0 }
};
const defaultArmKey = !vm.hasVesa ? "none" : (isHeavy ? "heavy_gas" : "std_gas");
const activeArmKey = TURNKEY_CONFIG_STATE.arm === "auto" ? defaultArmKey : TURNKEY_CONFIG_STATE.arm;
const cableOptions = {
dp80_2m: { name: "Сертифицированный кабель VESA DP80 / DP 2.1 UHBR20 (80 Гбит/с, 2 м, Ugreen / Club3D)", rub: 2400 },
dp14_3m: { name: "Кабель VESA DisplayPort 1.4 HBR3 (32.4 Гбит/с, 3 м, медный 26AWG с защёлкой)", rub: 1500 },
hdmi21_2m: { name: "Сертифицированный Ultra High Speed HDMI 2.1 (48 Гбит/с, 2 м, под ПК и PS5)", rub: 1600 },
tb4_100w: { name: "Активный кабель Thunderbolt 4 / USB4 (40 Гбит/с + зарядка PD 100W/240W, 1.5 м)", rub: 3200 },
stock: { name: "Использовать комплектный кабель из коробки монитора (0 ₽)", rub: 0 }
};
const defaultCableKey = hasUsbC ? "tb4_100w" : (isDp21 ? "dp80_2m" : "dp14_3m");
const activeCableKey = TURNKEY_CONFIG_STATE.cable === "auto" ? defaultCableKey : TURNKEY_CONFIG_STATE.cable;
const lightOptions = {
bar_pro: { name: "Асимметричная лампа на монитор (Xiaomi Mijia Bar / Baseus i-Wok / Quntis CRI≥95 + Bias 6500K)", rub: 3400 },
bar_halo: { name: "Флагманская лампа с задней контровой подсветкой (BenQ ScreenBar Halo / Yeelight Pro)", rub: 12900 },
none: { name: "Без экранной лампы (0 ₽)", rub: 0 }
};
const activeLightKey = TURNKEY_CONFIG_STATE.light || "bar_pro";
const upsOptions = {
sine_1000: { name: `ИБП с чистой синусоидой и AVR (${up.upsVa || 1000} ВА, защита APFC блока питания и OLED Pixel Refresh)`, rub: 11500 },
surge_filter: { name: "Сетевой фильтр-стабилизатор с варисторной защитой 1500 Дж (APC / Pilot / Brennenstuhl)", rub: 2400 },
none: { name: "Без дополнительного ИБП / фильтра (0 ₽)", rub: 0 }
};
const activeUpsKey = TURNKEY_CONFIG_STATE.ups || "none";
const armChoice = armOptions[activeArmKey] || armOptions.std_gas;
const cableChoice = cableOptions[activeCableKey] || cableOptions.dp14_3m;
const lightChoice = lightOptions[activeLightKey] || lightOptions.bar_pro;
const upsChoice = upsOptions[activeUpsKey] || upsOptions.none;
const extrasRub = armChoice.rub + cableChoice.rub + lightChoice.rub + upsChoice.rub;
const totalRub = (Number(r.hand) || Number(r.rub) || 0) + extrasRub;
return {
armOptions, cableOptions, lightOptions, upsOptions,
activeArmKey, activeCableKey, activeLightKey, activeUpsKey,
armChoice, cableChoice, lightChoice, upsChoice,
extrasRub, totalRub, headKg: vm.headWeightKg, torqueKg: vm.effectiveTorqueKg, gbps: cb.gbps10bit
};
}
function computeDualPcStreamingAndCaptureCardAudit(r) {
const ports = String(r.ports || "");
const hasHdmi21 = ports.toUpperCase().includes("HDMI 2.1");
const hz = Number(r.max_hz) || 144;
const cat = String(r.cat || "2K");
const diag = Number(r.diag) || 27;
const kvm = String(r.kvm || "");
const hasPipPbp = kvm.toLowerCase().includes("pip") || kvm.toLowerCase().includes("pbp") || diag >= 31.5 || cat === "UW";
const passthroughMode = hasHdmi21
? (cat === "4K"
? `HDMI 2.1 VRR Passthrough: карты захвата Elgato 4K Pro (PCIe) и Elgato 4K X (USB-C 10Gbps) пропускают сквозной сигнал 4K до ${Math.min(240, hz)} Гц HDR10 с активным VRR без задержки на игровой монитор и пишут поток 4K60 / 1440p120 на второй стрим-ПК`
: `HDMI 2.1 / 2.0 VRR Passthrough: сквозной пропуск ${r.res} до ${Math.min(240, hz)} Гц с VRR через Elgato 4K X / AverMedia Live Gamer Ultra 2.1 (GC553G2)`)
: `DP-клонирование (Dual-Cable GPU Out): подключите этот монитор к игровому ПК по DisplayPort на полных ${hz} Гц, а карту захвата на втором ПК — отдельным кабелем HDMI 2.0/2.1 из второго выхода видеокарты (в OBS включите проектор на полный экран, чтобы избежать лимита 60 Гц в Windows Clone Mode)`;
const obsSplitVerdict = hasPipPbp
? `Аппаратный режим PiP / PbP в скалере: позволяет вывести на одну часть экрана (${diag}" ${r.aspect || "16:9"}) игру с основного ПК или PS5, а в окно PiP / боковую панель PbP — интерфейс OBS Studio, чат Twitch/YouTube и донаты со второго ПК или ноутбука без оверлеев поверх игры!`
: `ℹ Классический одноэкранный вывод: для чтения чата Twitch/YouTube и контроля битрейта OBS без потери FPS в полноэкранном Exclusive-режиме рекомендуется поставить рядом компактный 15.6"–24" вертикальный экран либо использовать телефон/планшет`;
return { hasHdmi21, hasPipPbp, passthroughMode, obsSplitVerdict };
}
function drawLabOffAxisGlowCanvas() {}
const GEN_OFFICIAL_BADGE = {
"qd_oled_gen5": "QD-OLED Gen 5 (2026 True RGB-Stripe / V-Stripe Penta-Tandem)",
"qd_oled_gen4": "QD-OLED Gen 4 (5-Layer Penta-Tandem EL 3.0)",
"qd_oled_gen3": "QD-OLED Gen 3 (Deuterium EL 2.0+)",
"qd_oled_gen2": "QD-OLED Gen 2 (Deuterium EL 2.0)",
"qd_oled_gen1": "QD-OLED Gen 1 (2022)",
"woled_gen4": "WOLED Gen 4 (4-Stack Primary RGB Tandem)",
"woled_gen3": "WOLED Gen 3 (META 2.0 MLA+)",
"woled_gen12": "WOLED Gen 2 (Deuterium EX / MLA)",
"ijp_oled": "IJP True RGB-Stripe OLED Gen 1 (TCL CSOT)",
"miniled_gen4": "Mini-LED Gen 4 (4000–9216 зон COB / RGB Mini-LED)",
"miniled_gen3": "Mini-LED Gen 3 (2000–3840 зон COB FALD)",
"miniled_gen2": "Mini-LED Gen 2 (1152–1500 зон FALD)",
"miniled_gen1": "Mini-LED Gen 1 (336–576 зон FALD)",
"ips_black": "IPS Black 2000:1–3000:1",
"fast_ips": "Fast IPS / Oxide IPS",
"fast_va": "Fast HVA / VA",
"esports_tn": "Esports Fast TN"
};
let currentBaselineUserMonKey = "24_fhd_144_ips";
const USER_CURRENT_MON_PRESETS = {
"24_fhd_60_ips": { title: '24" Full HD (1920×1080) • 60 Гц • Офисный IPS (14 мс GtG, 250 нит)', ppi: 92, hz: 60, gtg: 8.5, sdr: 250, hdr: 250, cr: 1000 },
"24_fhd_144_ips": { title: '24" Full HD (1920×1080) • 144–165 Гц • Игровой IPS (4.5 мс GtG, 300 нит)', ppi: 92, hz: 144, gtg: 4.5, sdr: 300, hdr: 320, cr: 1000 },
"27_fhd_165_va": { title: '27" Full HD (1920×1080) • 144–165 Гц • Бюджетный VA (9.5 мс GtG, 280 нит)', ppi: 82, hz: 165, gtg: 9.5, sdr: 280, hdr: 300, cr: 3000 },
"27_qhd_165_ips": { title: '27" 2K QHD (2560×1440) • 144–180 Гц • Стандартный Fast IPS (3.2 мс GtG, 350 нит)', ppi: 109, hz: 165, gtg: 3.2, sdr: 350, hdr: 380, cr: 1100 },
"27_qhd_165_va": { title: '27" 2K QHD (2560×1440) • 144–165 Гц • Стандартный VA (7.8 мс GtG, 300 нит)', ppi: 109, hz: 165, gtg: 7.8, sdr: 300, hdr: 350, cr: 3000 },
"34_uw_144_va": { title: '34" UWQHD (3440×1440) • 144–165 Гц • Изогнутый VA (7.2 мс GtG, 350 нит)', ppi: 110, hz: 144, gtg: 7.2, sdr: 350, hdr: 380, cr: 3000 },
"27_4k_60_ips": { title: '27" 4K UHD (3840×2160) • 60 Гц • Рабочий IPS (8.0 мс GtG, 350 нит)', ppi: 163, hz: 60, gtg: 8.0, sdr: 350, hdr: 350, cr: 1100 }
};
function computePersonalizedPvzWeakSpotChecklist(r) {
const g = r.panel_gen || "";
const b = String(r.brand || "");
const pl = computePanelLotteryAudit(r);
const srvCombo = b === "ASUS" ? "Зажать центральную кнопку джойстика (5-way) при включении питания кнопкой Power" :
b === "MSI" ? "Зажать кнопку Navi Key вниз/внутрь при включении сетевого тумблера или кабеля питания" :
b === "GIGABYTE" ? "Зажать джойстик вверх или влево при нажатии кнопки включения" :
b === "AOC" || b === "Philips" ? "Зажать кнопку Menu (ОК) при включении монитора, затем открыть пункт Factory" :
b === "LG" ? "Джойстик: Влево → Влево → Влево → Вправо → Нажать центр и открыть меню настроек" :
b === "Samsung" ? "Выставить яркость и контраст на 0, затем зажать кнопку Enter/Джойстик на 5 секунд" :
"Зажать кнопку Menu (или джойстик) во время подачи питания для сверки ревизии";
const step1 = `1. Заводской пломбировочный скотч и геометрия рамки: убедитесь в отсутствии следов повторной проклейки и микроцарапин на антибликовом покрытии (${r.coat}).`;
const step2 = g.startsWith("woled_")
? `2. Спецпроверка WOLED (${GEN_OFFICIAL_BADGE[g] || r.ptype}): откройте заливку «5% Dark Grey (#0d0d0d)» в ПВЗ-тестере — убедитесь в отсутствии резких вертикальных полос (Vertical Banding) и розово-зелёного тинта по краям.`
: (g.startsWith("qd_oled_")
? `2. Спецпроверка QD-OLED (${GEN_OFFICIAL_BADGE[g] || r.ptype}): посветите фонариком смартфона под углом на выключенный экран — убедитесь, что полуглянцевый антиблик не имеет синих разводов от чужих салфеток и царапин.`
: (g.startsWith("miniled_")
? `2. Спецпроверка Mini-LED FALD (${r.zones} зон, ${GEN_OFFICIAL_BADGE[g] || r.ptype}): на белой заливке проверьте отсутствие тёмных пылинок под рассеивателем и тёмной сетки межзонных стыков (DSE), а на чёрной с курсором — работу локального затемнения.`
: `2. Спецпроверка матрицы (${r.ptype}): на чёрной заливке (#000000) оцените отсутствие жёлтых пятен пережатия рамки (Backlight Bleed), а на белой (#ffffff) — равномерность цветовой температуры.`));
const step3 = `3. Экспресс-прогон 5 базовых цветов (Чёрный, Белый, Красный, Зелёный, Синий): 0 горящих ярких (Stuck) и 0 тёмных (Dead) субпикселей в центральной зоне экрана.`;
const step4 = pl.score < 95
? `4. Контроль «лотереи матриц» в сервис-меню: войдите в сервисное меню (${srvCombo}) и сверьте строку CELL/Panel с эталоном «${r.pmodel.split("•")[0].trim()}» и счётчик наработки (Time: 0–2 ч).`
: `4. Фиксированная эталонная матрица (Без риска лотереи): модель строго комплектуется панелью «${r.pmodel.split("•")[0].trim()}» — при желании проверьте нулевой счётчик часов наработки (${srvCombo}).`;
const step5 = `5. Проверка БП и комплектации: приложите ухо к верхней грани на белом фоне (отсутствие высокочастотного писка дросселей Coil Whine) и проверьте комплектацию в коробке (${r.box || "кабель DP/HDMI и блок питания"}).`;
return { g, srvCombo, steps: [step1, step2, step3, step4, step5] };
}
function renderLabIdeCleartypeBox() {
const box = document.getElementById("divIdeFontTestBox");
if (!box) return;
const theme = (document.getElementById("selLabFontTheme") || {}).value || "dark_ide";
const fSize = Number((document.getElementById("selLabFontSize") || {}).value || 12);
const fWeight = Number((document.getElementById("selLabFontWeight") || {}).value || 400);
let bg = "#0f172a", fg = "#f8fafc", accent = "#38bdf8", kw = "#f472b6", strCol = "#4ade80", borderCol = "#334155";
if (theme === "light_doc") {
bg = "#ffffff"; fg = "#0f172a"; accent = "#0284c7"; kw = "#be185d"; strCol = "#15803d"; borderCol = "#cbd5e1";
} else if (theme === "oled_grey") {
bg = "#141414"; fg = "#e2e8f0"; accent = "#60a5fa"; kw = "#c084fc"; strCol = "#34d399"; borderCol = "#404040";
} else if (theme === "high_contrast") {
bg = "#000000"; fg = "#fef08a"; accent = "#22d3ee"; kw = "#fb7185"; strCol = "#4ade80"; borderCol = "#52525b";
}
box.style.backgroundColor = bg;
box.style.color = fg;
box.style.borderColor = borderCol;
box.style.fontSize = fSize + "px";
box.style.fontWeight = String(fWeight);
box.innerHTML = `
<div class="grid grid-cols-1 md:grid-cols-2 gap-3 font-mono leading-relaxed">
<div class="p-2.5 rounded-lg border" style="border-color:${borderCol};">
<div style="color:${accent}; font-weight:700;">// 1. Тест кода IDE и глифов-двойников (${fSize}px, weight ${fWeight})</div>
<div><span style="color:${kw};">const</span> glyphCheck = <span style="color:${strCol};">"Il1| O0Qo rn/m {}[] () &lt;&gt; !== ==="</span>;</div>
<div><span style="color:${kw};">function</span> calcSubpixelFringing(ppi = 110, layout = <span style="color:${strCol};">"RGB-Stripe"</span>) {</div>
<div>&nbsp;&nbsp;<span style="color:${kw};">return</span> ppi &gt;= 140 ? <span style="color:${strCol};">"Retina Clean"</span> : layout;</div>
<div>}</div>
</div>
<div class="p-2.5 rounded-lg border font-sans" style="border-color:${borderCol};">
<div style="color:${accent}; font-weight:700;">2. Чтение текста и микротаблиц (${fSize}px, кириллица + латиница)</div>
<div>Съешь же ещё этих мягких французских булок, да выпей чаю. 0123456789 ₽ $ € ¥</div>
<div>The quick brown fox jumps over the lazy dog. Subpixel ClearType / MacType / FreeType audit.</div>
<div class="mt-1 opacity-85">Оцените верхние и нижние кромки букв «Ш, Щ, Н, П, І, M, W, E»: на эталонной RGB-Stripe матрице нет цветной каймы.</div>
</div>
</div>
`;
}
let currentCompareBaselineId = null;
const PANEL_GENERATIONS_DIRECTORY = [
{ code: "qd_oled_gen5", title: "QD-OLED Gen 5 (2026)", maker: "Samsung Display", arch: "5-Layer Penta-Tandem EL 3.0 + True RGB-Stripe / V-Stripe + BlackShield / DarkArmor 3H", subp: "Прямая вертикальная RGB-Stripe / V-Stripe (0% цветной бахромы шрифтов)", hdr: "Пик 1300–1500 нит (True Black 500), 100% APL: 300–350 нит", examples: "ASUS PG34WCDN, ASUS PG32UCDM3, MSI 341CQR X36, MSI 322URDX36, Samsung G80SJ / G95SJ, ASRock TCO27USA-W, Alienware AW2527HX" },
{ code: "qd_oled_gen4", title: "QD-OLED Gen 4 (2025)", maker: "Samsung Display", arch: "5-Layer Tandem EL 3.0 (Deuterium + повышенная светоотдача синего эмиттера)", subp: "Улучшенная треугольная RGB (166 PPI на 27″ 4K — бритвенная чёткость Retina)", hdr: "Пик 1000–1300 нит (True Black 500 на 500Гц), 100% APL: 275–300 нит", examples: "ASUS PG27UCDM, MSI MPG 272URX, Dell AW2725Q, GIGABYTE MO27U / FO27Q5P, Samsung G81SF / G60SF" },
{ code: "qd_oled_gen3", title: "QD-OLED Gen 3 (2024–2026)", maker: "Samsung Display", arch: "3-Layer Deuterium EL 2.0+ (включая линейку QD-OLED Edge 2026)", subp: "Квадратно-треугольная RGB Gen 3 (чёткий контур букв на 4K 140 PPI и QHD)", hdr: "Пик 1000 нит (2% APL), 100% APL: 250 нит (True Black 400)", examples: "ASUS PG32UCDM, MSI MPG 321URX / 271QRX, GIGABYTE FO32U2P / FO27Q3, AOC Q27G4ZDB, Dell AW3225QF" },
{ code: "qd_oled_gen12", title: "QD-OLED Gen 1 / Gen 2 (2022–2023)", maker: "Samsung Display", arch: "Первые поколения QD-OLED 34″ 165–175Гц и 49″ 144–240Гц", subp: "Треугольная RGB (Gen 1) / Ромбовидная (Gen 2)", hdr: "Пик 1000 нит (2% APL), 100% APL: 250 нит", examples: "Dell AW3423DWF, Samsung G85SB, MSI MPG 491CQP, Samsung Odyssey G9 G95SC" },
{ code: "woled_gen4", title: "WOLED Gen 4 (Primary RGB Tandem)", maker: "LG Display", arch: "4-Stack Primary RGB Tandem (2 синих + раздельные красный и зелёный слои без MLA)", subp: "True RGB-Stripe (на 27″ 4K / 31.5″ 4K / 39″ 5K2K) и улучшенная RGWB (на 27″ QHD 280/540Гц)", hdr: "Пик 1300–1500 нит (True Black 500), 100% APL: 335–400 нит", examples: "GIGABYTE MO27Q28G, LG 27GX790B / 39GX950B / 45GX950A, ASUS PG32UCWM / PG27AQWP-W, TCL 32X3A" },
{ code: "woled_gen3", title: "WOLED Gen 3 (META 2.0 MLA+)", maker: "LG Display", arch: "Микролинзовый массив второго поколения MLA+ и аппаратный Dual-Mode 240/480Гц", subp: "Переработанная RGWB (улучшенная работа с ClearType по сравнению с RWBG)", hdr: "Пик 1300 нит (1.5% APL), 100% APL: 275 нит (True Black 400)", examples: "LG 32GS95UE, ASUS PG32UCDP / PG27AQDP, Sony INZONE M10S, LG 34GS95QE" },
{ code: "woled_gen12", title: "WOLED Gen 1 / Gen 2 (MLA / EX)", maker: "LG Display", arch: "Deuterium OLED EX и первое поколение микролинз META 1.0 MLA", subp: "Классическая RWBG", hdr: "Пик 800–1000 нит, 100% APL: 200–250 нит", examples: "ASUS PG27AQDM / XG27AQDMG, LG 27GR95QE, Corsair Xeneon 27QHD240, Philips 42OLED901" },
{ code: "ijp_oled", title: "IJP True RGB-Stripe OLED", maker: "TCL CSOT", arch: "Струйная печать чистых RGB-эмиттеров без белого субпикселя и без цветовых фильтров", subp: "Эталонная классическая RGB-Stripe (164 PPI на 27″ 4K)", hdr: "Пик 1000 нит, 99% DCI-P3 и Adobe RGB, ΔE < 1", examples: "Lenovo ThinkVision P27UL-40, MSI Pro Max OLED 271UPJW12" },
{ code: "miniled_gen4", title: "Mini-LED Gen 4 (4000–9216 зон / RGB)", maker: "BOE / CSOT / AUO", arch: "Сверхплотная COB-матрица 4032–9216 зон и трёхцветная подсветка Tri-Color RGB Mini-LED", subp: "Прямая RGB-Stripe (Fast IPS / IPS Black / HVA)", hdr: "Пик 1600–3000 нит (DisplayHDR 1400), практически нулевой блуминг", examples: "ASUS ProArt PA32KCX (4032 зоны), RedMagic GM001S / 5K (5088–5184 зоны), HKC M10 Ultra (RGB Mini-LED)" },
{ code: "miniled_gen3", title: "Mini-LED Gen 3 (2000–3840 зон COB)", maker: "AUO / CSOT / BOE", arch: "Ковровая COB-подсветка 2000–2304 зоны + оптический поляризатор S-TW", subp: "Прямая RGB-Stripe (Fast IPS / HVA)", hdr: "Пик 1200–2000 нит (DisplayHDR 1000 / 1400)", examples: "INNOCN 32M2V (2026 2304 зоны), INNOCN GA27V1M / GA32V1M, Titan Army P275MV MAX, Hisense GX Ultra, MSI 271KRAW18" },
{ code: "miniled_gen2", title: "Mini-LED Gen 2 (1152–1500 зон FALD)", maker: "BOE / AUO / CSOT", arch: "Золотой стандарт 1152 независимых зон локального затемнения с квантовыми точками QD", subp: "Прямая RGB-Stripe (Fast IPS / Fast HVA)", hdr: "Пик 1000–1400 нит (DisplayHDR 1000 / 1400)", examples: "Xiaomi G Pro 27i / 27Qi / 27U, INNOCN GA27T1M, Titan Army P275MS+, AOC Q27G4XM / U27G4XM, KTC M27T20" },
{ code: "miniled_gen1", title: "Mini-LED Gen 1 (336–576 зон FALD)", maker: "BOE / CSOT / AUO", arch: "Базовая ковровая подсветка 336–576 зон для доступного настоящего HDR", subp: "Прямая RGB-Stripe (Fast IPS / Fast VA)", hdr: "Пик 700–1000 нит (DisplayHDR 600 / 1000)", examples: "AOC Q27G3XMN (336 зоны), Acer XV275K P3 (576 зон), Titan Army P27A2R" }
];
function renderPanelGenerationsDirectory() {
const box = document.getElementById("divPanelGensDirectory");
if (!box) return;
const counts = {};
DB.catalog.forEach(r => {
const g = r.panel_gen || "";
counts[g] = (counts[g] || 0) + 1;
if (g === "qd_oled_gen1" || g === "qd_oled_gen2") counts["qd_oled_gen12"] = (counts["qd_oled_gen12"] || 0) + 1;
});
box.innerHTML = `<div class="bg-white dark:bg-slate-900 rounded-2xl shadow-sm border-2 border-indigo-300 dark:border-slate-700 p-4 space-y-3 text-xs">
<div class="flex flex-wrap items-center justify-between gap-2">
<div>
<h3 class="font-extrabold text-sm md:text-base text-indigo-950 dark:text-indigo-300">Интерактивный классификатор всех поколений OLED (QD-OLED Gen 1–5 / WOLED Gen 1–4 / IJP) и Mini-LED (Gen 1–4)</h3>
<p class="text-slate-600 dark:text-slate-300 mt-0.5">Сравните физику субпикселей, пиковую яркость и архитектуру каждого поколения и нажмите кнопку в правом столбце, чтобы отфильтровать все модели этого поколения в главной базе.</p>
</div>
</div>
<div class="overflow-x-auto custom-scroll">
<table class="w-full text-left border-collapse">
<thead>
<tr class="bg-slate-800 text-white">
<th class="p-2.5">Поколение матрицы</th>
<th class="p-2.5">Производитель</th>
<th class="p-2.5">Архитектура стека и подсветки</th>
<th class="p-2.5">Субпиксельная схема (Чёткость шрифтов)</th>
<th class="p-2.5">Реальная яркость HDR</th>
<th class="p-2.5">Ключевые представители в базе</th>
<th class="p-2.5 text-center">Моделей в базе</th>
</tr>
</thead>
<tbody class="divide-y divide-slate-200 dark:divide-slate-700">
${PANEL_GENERATIONS_DIRECTORY.map(item => `
<tr class="hover:bg-indigo-50/40 dark:hover:bg-slate-800/60 align-top">
<td class="p-2.5 font-extrabold text-indigo-950 dark:text-indigo-300 whitespace-nowrap">${item.title}</td>
<td class="p-2.5 font-semibold">${item.maker}</td>
<td class="p-2.5">${item.arch}</td>
<td class="p-2.5 font-medium text-teal-900 dark:text-teal-300">${item.subp}</td>
<td class="p-2.5 font-bold text-amber-900 dark:text-amber-300">${item.hdr}</td>
<td class="p-2.5 text-slate-700 dark:text-slate-300">${item.examples}</td>
<td class="p-2.5 text-center whitespace-nowrap">
<button type="button" data-jump-gen="${item.code}" class="btn-jump-panel-gen bg-indigo-600 hover:bg-indigo-500 text-white font-bold px-2.5 py-1 rounded-lg transition shadow-sm">Показать (${counts[item.code] || 0})</button>
</td>
</tr>
`).join("")}
</tbody>
</table>
</div>
</div>`;
box.querySelectorAll(".btn-jump-panel-gen").forEach(btn => {
btn.addEventListener("click", () => {
const gCode = btn.dataset.jumpGen;
const sel = document.getElementById("fltCatPanelGen");
if (sel) sel.value = gCode;
switchTab("catalog");
renderCatalog();
showToast(`Отфильтровано поколение: ${gCode}`);
});
});
}
function drawLabHdrClippingCanvas() {}
let _ruBaseKeysCache = null;
function hasRuRetailTwinInCatalog(r) {
if (r.is_ru) return false;
if (!_ruBaseKeysCache) {
_ruBaseKeysCache = new Set(DB.catalog.filter(x => x.is_ru).map(x => `${x.brand}_${x.diag}_${x.cat}_${x.max_hz}`));
}
if (String(r.reg || "").includes("↔")) return true;
return _ruBaseKeysCache.has(`${r.brand}_${r.diag}_${r.cat}_${r.max_hz}`);
}
function matchPortComboFilter(r, comboVal) {
if (!comboVal || comboVal === "all") return true;
const p = String(r.ports || "").toUpperCase();
const k = String(r.kvm || "").toUpperCase();
if (comboVal === "dp21_uhbr20") return isDp21Uhbr20Ready(r);
if (comboVal === "dp21_any") return hasDisplayPort21(r);
const has90 = /(?:90|95|96|98|100|140)\s*(?:W|ВТ)/i.test(p) || /(?:90|95|96|98|100|140)\s*(?:W|ВТ)/i.test(k);
const has65 = has90 || /(?:65|67|70|75|80|85)\s*(?:W|ВТ)/i.test(p) || /(?:65|67|70|75|80|85)\s*(?:W|ВТ)/i.test(k);
if (comboVal === "usbc_90_kvm") {
return has90 && Boolean(r.has_kvm);
}
if (comboVal === "usbc_65") {
return has65;
}
if (comboVal === "daisy_chain") return isDaisyChainReady(r);
if (comboVal === "rj45_lan") return p.includes("RJ45") || p.includes("LAN") || p.includes("ETHERNET") || k.includes("RJ45");
if (comboVal === "hdmi21_audio") return p.includes("HDMI 2.1") && !p.includes("2.0/2.1") && (p.includes("3.5") || String(r.spk || "").includes("3.5"));
return true;
}
const STANDARD_PPI_FORMATS = [
{ key: "24_fhd", name: '24" FHD (1920×1080)', ppi: 92, pitch: 0.277, scale: "100%", winW: 1920 },
{ key: "27_qhd", name: '27" QHD (2560×1440)', ppi: 109, pitch: 0.233, scale: "100% / 125%", winW: 2560 },
{ key: "34_uw", name: '34" UWQHD (3440×1440)', ppi: 110, pitch: 0.232, scale: "100%", winW: 3440 },
{ key: "32_4k", name: '31.5" 4K (3840×2160)', ppi: 140, pitch: 0.181, scale: "125% / 150%", winW: 3072 },
{ key: "27_4k", name: '27" 4K (3840×2160)', ppi: 163, pitch: 0.155, scale: "150%", winW: 2560 },
{ key: "27_5k", name: '27" 5K Retina (5120×2880)', ppi: 218, pitch: 0.117, scale: "200% HiDPI", winW: 2560 }
];
function drawLabTintD65Canvas() {}
const expandedQuickPeekIds = new Set();
function buildInlineQuickPeekHtml(r) {
const genBadge = GEN_OFFICIAL_BADGE[r.panel_gen] || r.ptype;
const vc = computeVesaCertificationsAudit(r);
const ey = computeEyeSafeScore(r);
const gv = computeGpuAndCableVerdict(r);
return `<div class="mt-2 p-2.5 rounded-xl bg-indigo-50/90 dark:bg-slate-800 border border-indigo-300 dark:border-slate-600 text-[11px] space-y-1.5 shadow-sm">
<div class="font-extrabold text-indigo-950 dark:text-indigo-200 flex flex-wrap items-center justify-between gap-1">
<span>Экспресс-резюме «${r.brand} ${r.model}»:</span>
<span class="bg-indigo-600 text-white px-2 py-0.5 rounded text-[10px]">${genBadge}</span>
</div>
<div class="grid grid-cols-1 sm:grid-cols-2 gap-1.5 text-slate-800 dark:text-slate-200">
<div>• <strong>Точная матрица CELL:</strong> ${r.pmodel}</div>
<div>• <strong>Лучший Overdrive и отклик:</strong> ${r.od} (GtG 80%: <strong>${r.gtg80} мс</strong>)</div>
<div>• <strong>Яркость и VESA HDR:</strong> SDR до <strong>${r.sdr_max} нит</strong> • HDR до <strong>${r.hdr} нит</strong> (${vc.hdrCert.split("(")[0].trim()})</div>
<div>• <strong>Защита зрения и порты:</strong> ${ey.score}/100 (${r.bit_pwm ? r.bit_pwm.split("|")[0] : "DC-Dimming"}) • ${r.ports}</div>
</div>
<div class="text-emerald-900 dark:text-emerald-300 font-medium"><strong>Главный вывод:</strong> ${r.comm}</div>
<div class="text-slate-600 dark:text-slate-300"><strong>Вердикт под вашу GPU:</strong> ${gv.verdict}</div>
</div>`;
}
function copyMonitorsAsTsvToClipboard(modelsList, sourceLabel) {
if (!modelsList || !modelsList.length) {
showToast("Список моделей для копирования пуст!");
return;
}
const headers = [
"ID", "Бренд", "Модель", "Регион", "Тир-грейд", "Диагональ (дюймы)", "Разрешение",
"Частота (Гц)", "Тип матрицы", "Официальное поколение", "Точная матрица [CELL]",
"Отклик GtG 80% (мс)", "Контраст", "Яркость SDR (нит)", "Пик HDR (нит)", "Зоны FALD",
"Порты", "Цена витрины (₽)", "Пошлина РФ (₽)", "Итого на руки (₽)", "Прямая ссылка РФ", "Обзор / Тест"
];
const cleanCell = v => String(v == null ? "" : v).replace(/[\t\r\n]+/g, " ").trim();
const lines = [headers.join("\t")];
modelsList.forEach(r => {
const directUrl = (r.stores && r.stores[0] && r.stores[0].url) ? r.stores[0].url : "";
lines.push([
r.id, r.brand, r.model, r.reg, r.tier, r.diag, r.res,
r.hz, r.ptype, GEN_OFFICIAL_BADGE[r.panel_gen] || r.ptype, r.pmodel,
r.gtg80, r.cr >= 100000 ? "∞:1 (OLED)" : r.cr + ":1", r.sdr_max, r.hdr, r.zones,
r.ports, r.rub, r.duty, r.hand, directUrl, r.rev_url || ""
].map(cleanCell).join("\t"));
});
const tsvPayload = lines.join("\n");
try {
if (navigator.clipboard && navigator.clipboard.writeText) {
navigator.clipboard.writeText(tsvPayload);
}
} catch(e) {}
showToast(`Скопировано ${modelsList.length} моделей (${sourceLabel}) в формате TSV! Нажмите Ctrl+V в Excel или Google Таблицах.`);
}
function matchCoatingTypeFilter(r, coatVal) {
if (!coatVal || coatVal === "all") return true;
const c = (String(r.coat || "") + " " + String(r.ptype || "") + " " + String(r.spec_eye || "")).toLowerCase();
if (coatVal === "true_glossy") {
return (c.includes("глянцевое") || c.includes("trueblack glossy") || c.includes("gorilla glass") || c.includes("стекло")) && !c.includes("полуглянцевое");
}
if (coatVal === "semi_glossy_ar") {
return c.includes("полуглянцевое") || c.includes("semi-glossy") || c.includes("ar qd-oled") || c.includes("blackshield") || c.includes("darkarmor");
}
if (coatVal === "no_purple_ar") {
const fullStr = (c + " " + String(r.model || "") + " " + String(r.reg || "") + " " + String(r.comm || "")).toLowerCase();
return fullStr.includes("black armor") || fullStr.includes("blackshield") || fullStr.includes("obsidianshield") || fullStr.includes("glare free") || fullStr.includes("circular polarized") || fullStr.includes("круговой поляриз") || fullStr.includes("trueblack glossy");
}
if (coatVal === "low_haze_matte") {
return c.includes("glare free") || c.includes("matte aglr woled") || c.includes("mla+") || c.includes("circular polarized") || c.includes("круговой поляризатор");
}
if (coatVal === "matte_std") {
return (c.includes("матовое") || c.includes("matte")) && !c.includes("полуглянцевое") && !c.includes("trueblack glossy");
}
return true;
}
let ksfAnimFrameId = null;
let ksfAnimX = 60;
function drawLabKsfOverdriveCanvas() {}
function findSameCellPanelSiblings(r) {
const cleanCode = extractCleanCellCode(r.pmodel);
let siblings = [];
if (cleanCode && cleanCode.length >= 5 && !cleanCode.toUpperCase().includes("MODULE") && !cleanCode.toUpperCase().includes("DISPLAY")) {
siblings = DB.catalog.filter(x => x.id !== r.id && extractCleanCellCode(x.pmodel) === cleanCode);
}
if (siblings.length < 3) {
const extra = DB.catalog.filter(x =>
x.id !== r.id &&
!siblings.some(s => s.id === x.id) &&
x.panel_gen === r.panel_gen &&
Math.abs((Number(x.diag) || 27) - (Number(r.diag) || 27)) <= 1.0 &&
x.cat === r.cat
);
siblings = siblings.concat(extra);
}
if (siblings.length < 3) {
const extra2 = DB.catalog.filter(x =>
x.id !== r.id &&
!siblings.some(s => s.id === x.id) &&
x.panel_gen === r.panel_gen
);
siblings = siblings.concat(extra2);
}
return siblings.sort((a, b) => a.hand - b.hand).slice(0, 6);
}
function generatePersonalSetupMemoText(r) {
const cb = computeDetailedCableAndDsc(r);
const genBadge = GEN_OFFICIAL_BADGE[r.panel_gen] || r.ptype;
return [
"======================================================================",
`ПЕРСОНАЛЬНАЯ ШПАРГАЛКА НАСТРОЙКИ МОНИТОРА: ${r.brand} — ${r.model}`,
"======================================================================",
`Экран и частота: ${r.diag}″ ${r.res} @ ${r.hz} Гц (${genBadge})`,
`Точная матрица CELL: ${r.pmodel}`,
`Покрытие экрана: ${r.coat}`,
"----------------------------------------------------------------------",
"1. КАБЕЛЬ И НАСТРОЙКА ДРАЙВЕРА ВИДЕОКАРТЫ (NVIDIA / AMD / MAC):",
` • Видеопоток 10-bit: ${cb.gbps10bit} Гбит/с (порты: ${r.ports})`,
` • В панели NVIDIA / AMD Adrenalin выставить: Глубина цвета 10 bpc, Формат пикселей RGB 4:4:4, Динамический диапазон Полный (0–255).`,
"----------------------------------------------------------------------",
"2. ЯРКОСТЬ ДЛЯ ДНЯ И НОЧИ, КОНТРАСТ И ЦВЕТОВАЯ ТЕМПЕРАТУРА В МЕНЮ (OSD):",
` • Диапазон яркости SDR: ${r.sdr_min}–${r.sdr_max} нит.`,
` • Дневная работа (200–250 люкс в комнате): выставить Яркость ~35–48% (~140–160 нит).`,
` • Вечер / Темнота: снизить Яркость до ~12–22% (~80–100 нит) для защиты глаз.`,
` • Профиль цвета и sRGB Clamp: ${r.srgb_audit}`,
"----------------------------------------------------------------------",
"3. ЛУЧШИЙ ПРОФИЛЬ РАЗГОНА (OVERDRIVE) И ЗАЩИТА ОТ VRR FLICKER:",
` • Рекомендуемый Overdrive: ${r.od} (реальный отклик GtG 80%: ${r.gtg80} мс).`,
` • Настройка VRR / G-Sync / FreeSync: ${r.vrr}`,
"----------------------------------------------------------------------",
"4. НАСТРОЙКА РЕЖИМА HDR И ЛОКАЛЬНОГО ЗАТЕМНЕНИЯ (FALD / OLED CARE):",
` • Пиковая яркость HDR: ${r.hdr} нит (${r.hdr_apl}).`,
` • Профиль PQ EOTF / ABL: ${r.pq_abl || "Использовать режим TrueBlack / Console HDR без динамического пересвета"}`,
` • Защита OLED / алгоритм FALD: ${r.fald}`,
"======================================================================"
].join("\n");
}
function matchEyeSpectrumFilter(r, specVal) {
if (!specVal || specVal === "all") return true;
const eyeStr = (String(r.spec_eye || "") + " " + String(r.bit_pwm || "") + " " + String(r.ptype || "") + " " + String(r.coat || "")).toLowerCase();
if (specVal === "dc_no_ksf") {
const isDc = eyeStr.includes("dc dimming") || eyeStr.includes("dc-dimming") || eyeStr.includes("без мерцания") || eyeStr.includes("0 гц");
const hasKsf = eyeStr.includes("ksf") || eyeStr.includes("kfs") || eyeStr.includes("pfs");
return isDc && !hasKsf;
}
if (specVal === "hw_low_blue") {
return eyeStr.includes("hardware low blue") || eyeStr.includes("455") || eyeStr.includes("456") || eyeStr.includes("458") || eyeStr.includes("460") || eyeStr.includes("eyesafe");
}
if (specVal === "circ_polar") {
return eyeStr.includes("круговой поляризатор") || eyeStr.includes("circular polarized") || eyeStr.includes("tüv") || eyeStr.includes("tuv") || eyeStr.includes("sunlike");
}
if (specVal === "self_oled") {
return String(r.ptype || "").toUpperCase().includes("OLED");
}
if (specVal === "eink_rlcd") {
return isUltraEyeCareMonitor(r);
}
return true;
}
function drawLabSubpixelFringingCanvas() {
const cnv = document.getElementById("cnvLabSubpixelFringing");
if (!cnv) return;
const ctx = cnv.getContext("2d");
const pat = (document.getElementById("selLabFringingPattern") || {}).value || "white_on_black";
const zoom = Number((document.getElementById("selLabFringingZoom") || {}).value) || 1;
const w = cnv.width, h = cnv.height;
ctx.clearRect(0, 0, w, h);
if (pat === "subpixel_sim") {
ctx.fillStyle = "#0f172a";
ctx.fillRect(0, 0, w, h);
const layouts = [
{ name: "1. RGB-Stripe (IPS / VA / IJP)", cols: ["#ef4444", "#22c55e", "#3b82f6"], note: "Эталон ClearType (0% каймы)" },
{ name: "2. QD-OLED Gen 5 (V-Stripe)", cols: ["#ef4444", "#22c55e", "#3b82f6"], note: "Вертикальные полосы (чёткий текст)" },
{ name: "3. QD-OLED Gen 3/4 (Triangular)", cols: ["#22c55e", "#ef4444", "#3b82f6"], note: "Треугольный пик G сверху" },
{ name: "4. WOLED Gen 3/4 (RGWB Tandem)", cols: ["#ef4444", "#22c55e", "#ffffff", "#3b82f6"], note: "Доп. белый субпиксель W" },
{ name: "5. BGR-Stripe (Часть VA/Mini-LED)", cols: ["#3b82f6", "#22c55e", "#ef4444"], note: "Требует настройки ClearType" }
];
const cardW = Math.floor((w - 40) / layouts.length);
layouts.forEach((ly, idx) => {
const x0 = 20 + idx * cardW;
ctx.fillStyle = "#1e293b";
ctx.fillRect(x0 + 4, 16, cardW - 8, h - 32);
ctx.strokeStyle = "#475569";
ctx.strokeRect(x0 + 4, 16, cardW - 8, h - 32);
ctx.fillStyle = "#f8fafc";
ctx.font = "bold 11px Inter, sans-serif";
ctx.fillText(ly.name, x0 + 10, 38);
const barW = Math.floor((cardW - 36) / ly.cols.length);
ly.cols.forEach((c, ci) => {
ctx.fillStyle = c;
ctx.fillRect(x0 + 16 + ci * barW, 56, barW - 4, 110);
});
ctx.fillStyle = "#cbd5e1";
ctx.font = "10px Inter, sans-serif";
ctx.fillText(ly.note, x0 + 10, 195);
});
return;
}
let bg = "#000000", fg = "#ffffff";
if (pat === "black_on_white") { bg = "#ffffff"; fg = "#000000"; }
else if (pat === "green_on_magenta") { bg = "#ff00ff"; fg = "#00ff00"; }
ctx.fillStyle = bg;
ctx.fillRect(0, 0, w, h);
ctx.fillStyle = fg;
const px = zoom;
for (let y = 24; y <= 110; y += 16 * zoom) {
ctx.fillRect(24, y, Math.floor(w * 0.45), px);
}
for (let x = Math.floor(w * 0.52); x <= w - 24; x += 16 * zoom) {
ctx.fillRect(x, 24, px, 100);
}
ctx.font = `${11 * Math.min(2, zoom)}px monospace`;
ctx.fillText("1px Контрастный текст: H E I L M N T W V X Z 0 1 2 3 4 5 6 7 8 9 — проверка отсутствия цветных ореолов", 24, 155);
ctx.font = `bold ${13 * Math.min(2, zoom)}px Inter, sans-serif`;
ctx.fillText("Сравните верхнюю и нижнюю кромки белых полос выше: на RGB-Stripe они чисто белые без зелёного/розового тинта.", 24, 190);
ctx.font = "11px monospace";
ctx.fillText("Масштаб линий: " + zoom + "px | Нажмите «На весь экран» для попиксельной проверки1:1", 24, 220);
}
let pinnedReferenceId = (() => {
try {
const v = Number(localStorage.getItem("monitor_db_pinned_ref"));
return v > 0 ? v : null;
} catch(e) { return null; }
})();
function setPinnedReferenceMonitor(id) {
if (pinnedReferenceId === id || !id) {
pinnedReferenceId = null;
try { localStorage.removeItem("monitor_db_pinned_ref"); } catch(e) {}
showToast("Закреплённый эталон монитора сброшен");
} else {
pinnedReferenceId = id;
try { localStorage.setItem("monitor_db_pinned_ref", String(id)); } catch(e) {}
const r = DB.catalog.find(x => x.id === id);
if (r) showToast(`Монитор «${r.brand} ${r.model}» закреплён как эталон для сравнения по всей базе!`);
}
renderPinnedReferenceBanner();
renderCatalog();
}
function renderPinnedReferenceBanner() {
const bar = document.getElementById("divPinnedReferenceBanner");
if (!bar) return;
const ref = pinnedReferenceId ? DB.catalog.find(x => x.id === pinnedReferenceId) : null;
if (!ref) {
onlyBetterNotPricierThanRef = false;
bar.classList.add("hidden");
return;
}
bar.classList.remove("hidden");
bar.innerHTML = `
<div class="flex flex-wrap items-center gap-2">
<span class="bg-amber-400 text-slate-950 font-extrabold px-2 py-0.5 rounded">ВАШ ЭТАЛОН</span>
<strong class="text-amber-300 text-sm">${ref.brand} — ${ref.model}</strong>
<span class="text-slate-200">(${ref.diag}″ ${ref.res} • ${ref.max_hz} Гц • GtG ${ref.gtg80} мс • HDR ${ref.hdr} нит • <strong>${ref.hand.toLocaleString("ru-RU")} ₽ на руки</strong>)</span>
</div>
<div class="flex flex-wrap items-center gap-2">
<button type="button" id="btnPinToggleBetterNotPricier" class="${onlyBetterNotPricierThanRef ? 'bg-emerald-500 text-slate-950 border-2 border-white' : 'bg-emerald-700 hover:bg-emerald-600 text-white'} font-extrabold px-3 py-1 rounded-lg shadow transition">
${onlyBetterNotPricierThanRef ? 'Показаны только модели ≤ ' + ref.hand.toLocaleString("ru-RU") + ' ₽ и лучше эталона' : 'Скрыть модели дороже эталона (Показать выгодные апгрейды)'}
</button>
<button type="button" id="btnPinBannerOpenModal" class="bg-indigo-600 hover:bg-indigo-500 text-white font-bold px-2.5 py-1 rounded-lg">Паспорт эталона</button>
<button type="button" id="btnPinBannerClear" class="bg-rose-600 hover:bg-rose-500 text-white font-bold px-2.5 py-1 rounded-lg">✕ Сбросить эталон</button>
</div>`;
const bToggle = document.getElementById("btnPinToggleBetterNotPricier");
if (bToggle) {
bToggle.addEventListener("click", () => {
onlyBetterNotPricierThanRef = !onlyBetterNotPricierThanRef;
renderPinnedReferenceBanner();
renderCatalog();
showToast(onlyBetterNotPricierThanRef
? `Включён фильтр: показаны только модели не дороже «${ref.model}» (${ref.hand.toLocaleString("ru-RU")} ₽), превосходящие его по Гц, HDR или матрице!`
: "Показаны все модели каталога");
});
}
const bOpen = document.getElementById("btnPinBannerOpenModal");
if (bOpen) bOpen.addEventListener("click", () => openModelModal(ref.id));
const bClr = document.getElementById("btnPinBannerClear");
if (bClr) bClr.addEventListener("click", () => setPinnedReferenceMonitor(null));
}
function buildDeltaAgainstPinnedReferenceHtml(r) {
if (!pinnedReferenceId || pinnedReferenceId === r.id) return "";
const ref = DB.catalog.find(x => x.id === pinnedReferenceId);
if (!ref) return "";
const dRub = r.hand - ref.hand;
const dHz = (Number(r.max_hz) || 0) - (Number(ref.max_hz) || 0);
const dHdr = (Number(r.hdr) || 0) - (Number(ref.hdr) || 0);
const rubTxt = dRub === 0 ? "0 ₽" : (dRub > 0 ? `+${dRub.toLocaleString("ru-RU")} ₽` : `${dRub.toLocaleString("ru-RU")} ₽`);
const hzTxt = dHz === 0 ? "=Гц" : (dHz > 0 ? `+${dHz} Гц` : `${dHz} Гц`);
const hdrTxt = dHdr === 0 ? "=HDR" : (dHdr > 0 ? `+${dHdr} нит` : `${dHdr} нит`);
return `<div class="mt-1 px-1.5 py-0.5 rounded bg-amber-50 dark:bg-slate-800 border border-amber-300 dark:border-amber-600 text-[10px] font-bold text-amber-950 dark:text-amber-300" title="Отличие этой модели от закреплённого эталона ${ref.brand} ${ref.model}">
Против эталона: ${rubTxt} • ${hzTxt} • ${hdrTxt}
</div>`;
}
function compareRevisionPairInTab3(revModelId) {
const r = DB.catalog.find(x => x.id === revModelId);
if (!r) return;
const baseName = r.model.toLowerCase().trim();
const matchingRevs = DB.catalog.filter(x => x.model.toLowerCase().trim() === baseName || (x.brand === r.brand && x.is_rev_pair && x.model.toLowerCase().slice(0, 10) === baseName.slice(0, 10)));
compareIds.clear();
compareIds.add(r.id);
matchingRevs.forEach(m => {
if (compareIds.size < 4) compareIds.add(m.id);
});
updateCompareBadge();
const chkDiff = document.getElementById("chkCompareDiffOnly");
if (chkDiff) chkDiff.checked = true;
switchTab("compare");
showToast(`Ревизии «${r.model}» (${compareIds.size} шт.) загружены в сравнение с подсветкой отличий!`);
}
const BRAND_SUPPORT_AND_OSD_LINKS = {
"ASUS": {
appName: "ASUS DisplayWidget Center & Firmware",
supUrl: "https://www.asus.com/ru/support/",
appUrl: "https://www.asus.com/content/displaywidget-center/"
},
"MSI": {
appName: "MSI Gaming Intelligence (USB Type-B / DP DDC)",
supUrl: "https://ru.msi.com/support",
appUrl: "https://www.msi.com/Landing/gaming-intelligence"
},
"LG": {
appName: "LG OnScreen Control / LG Switch",
supUrl: "https://www.lg.com/ru/support/software-firmware",
appUrl: "https://www.lg.com/global/business/monitor/lg-onscreen-control"
},
"Gigabyte": {
appName: "Gigabyte Control Center (GCC) / OSD Sidekick",
supUrl: "https://www.gigabyte.com/Support/Consumer/Download",
appUrl: "https://www.gigabyte.com/Consumer/Software/GIGABYTE-Control-Center/"
},
"Dell": {
appName: "Dell Display Manager 2.2 & Alienware Command Center",
supUrl: "https://www.dell.com/support/home/",
appUrl: "https://www.dell.com/en-us/lp/dell-display-manager"
},
"Samsung": {
appName: "Samsung Easy Setting Box & USB Firmware",
supUrl: "https://www.samsung.com/ru/support/",
appUrl: "https://displaysolutions.samsung.com/support/resources/product-support"
},
"AOC": {
appName: "AOC G-Menu (Управление OSD, профилями и MBR)",
supUrl: "https://aoc.com/ru/gaming/Support",
appUrl: "https://aoc.com/ru/gaming/g-menu"
},
"Philips": {
appName: "Philips SmartControl & Evnia Precision Center",
supUrl: "https://www.philips.ru/c-m-so/monitors/support",
appUrl: "https://www.philips.co.uk/c-m-so/monitors"
},
"BenQ": {
appName: "BenQ Display Pilot 2 / XL Setting to Share",
supUrl: "https://www.benq.com/ru-ru/support.html",
appUrl: "https://www.benq.com/en-us/monitor/software/display-pilot.html"
},
"Acer": {
appName: "Acer Display Widget (DDC/CI управление)",
supUrl: "https://www.acer.com/ru-ru/support/drivers-and-manuals",
appUrl: "https://www.acer.com/us-en/monitors/gaming/predator-x27u"
},
"ViewSonic": {
appName: "ViewSonic vDisplay Manager",
supUrl: "https://www.viewsonic.com/ru/support/downloads/",
appUrl: "https://www.viewsonic.com/global/products/sheet/vDisplay%20Manager"
},
"HP": {
appName: "HP Display Center & OMEN Gaming Hub",
supUrl: "https://support.hp.com/ru-ru/drivers",
appUrl: "https://www.omen.com/us/en/omen-gaming-hub.html"
},
"Lenovo": {
appName: "Lenovo Artery (Lenovo Display Control Center)",
supUrl: "https://pcsupport.lenovo.com/",
appUrl: "https://support.lenovo.com/solutions/ht509981-lenovo-artery"
}
};
function matchPsuTypeFilter(r, psuVal) {
if (!psuVal || psuVal === "all") return true;
const hay = (String(r.ergo || "") + " " + String(r.pwr || "") + " " + String(r.box || "") + " " + String(r.ports || "")).toLowerCase();
const diag = Number(r.diag) || 27;
if (psuVal === "usbc_powered") {
return diag <= 18.6 || hay.includes("питание от usb-c") || hay.includes("type-c powered");
}
if (psuVal === "internal_iec") {
return isInternalPsuMonitor(r);
}
if (psuVal === "external_brick") {
return !isInternalPsuMonitor(r) && diag > 18.6;
}
return true;
}
let hzDivAnimId = null;
let hzDivFrameTick = 0;
let hzDivBaseX = 60;
let hzDivPos2 = 60, hzDivPos4 = 60, hzDivPos60 = 60;
let hzDivLast60Time = 0;
function drawLabHzDividerCanvas() {
const cnv = document.getElementById("cnvLabHzDivider");
if (!cnv) return;
const ctx = cnv.getContext("2d");
const spd = Number((document.getElementById("selLabHzDivSpeed") || {}).value) || 960;
const w = cnv.width, h = cnv.height;
ctx.fillStyle = "#090d16";
ctx.fillRect(0, 0, w, h);
hzDivFrameTick++;
const stepPx = Math.max(3, Math.round(spd / 120));
hzDivBaseX = (hzDivBaseX + stepPx) % (w - 110);
if (hzDivFrameTick % 2 === 0) hzDivPos2 = hzDivBaseX;
if (hzDivFrameTick % 4 === 0) hzDivPos4 = hzDivBaseX;
const nowMs = typeof performance !== "undefined" ? performance.now() : Date.now();
if (nowMs - hzDivLast60Time >= 16.5) {
hzDivPos60 = hzDivBaseX;
hzDivLast60Time = nowMs;
}
const estNativeHz = Math.max(60, Number(labMeasuredHz) || 144);
const tracks = [
{ pos: hzDivBaseX, col: "#10b981", label: `1. Нативная частота 1/1 (~${estNativeHz} Гц): минимальное удержание кадра Sample-and-Hold`, tag: `${estNativeHz} Hz` },
{ pos: hzDivPos2, col: "#38bdf8", label: `2. Половинная частота 1/2 (~${Math.round(estNativeHz / 2)} Гц): пропуск каждого 2-го кадра`, tag: `1/2 Hz` },
{ pos: hzDivPos4, col: "#f59e0b", label: `3. Четверть частоты 1/4 (~${Math.round(estNativeHz / 4)} Гц): заметное стробирование контура`, tag: `1/4 Hz` },
{ pos: hzDivPos60, col: "#f43f5e", label: `4. Эмуляция 60 Гц (~16.7 мс удержания кадра): максимальный смаз движения на сетчатке`, tag: `60 Hz` }
];
const trH = Math.floor(h / 4);
tracks.forEach((tr, i) => {
const y0 = i * trH;
ctx.strokeStyle = "#1e293b";
ctx.strokeRect(0, y0, w, trH);
ctx.fillStyle = "#cbd5e1";
ctx.font = "bold 11px Inter, sans-serif";
ctx.fillText(tr.label, 14, y0 + 16);
const by = y0 + 22;
const bh = trH - 28;
ctx.fillStyle = tr.col;
ctx.fillRect(tr.pos, by, 92, bh);
ctx.strokeStyle = "#ffffff";
ctx.lineWidth = 1.5;
ctx.strokeRect(tr.pos, by, 92, bh);
ctx.fillStyle = "#0f172a";
ctx.font = "bold 12px monospace";
ctx.fillText(tr.tag, tr.pos + 16, by + Math.floor(bh / 2) + 4);
});
}
function computeEightDisciplineComparisonWins(items) {
const disciplines = [
{ key: "gtg", name: "Скорость отклика GtG 80%", fn: r => Number(r.gtg80) || 5, higherBetter: false },
{ key: "hz", name: "Частота обновления (Гц)", fn: r => Number(r.max_hz) || 60, higherBetter: true },
{ key: "sdr", name: "Яркость SDR (нит)", fn: r => Number(r.sdr_max) || 250, higherBetter: true },
{ key: "hdr", name: "Пиковая яркость HDR (нит)", fn: r => Number(r.hdr) || Number(r.sdr_max) || 250, higherBetter: true },
{ key: "cr", name: "Статический контраст", fn: r => Number(r.cr) || 1000, higherBetter: true },
{ key: "zones", name: "Зоны локального затемнения", fn: r => Number(r.zones) || 0, higherBetter: true },
{ key: "dci", name: "Цветовой охват DCI-P3 (%)", fn: r => Number(r.dci) || 90, higherBetter: true },
{ key: "hand", name: "Выгода по цене «на руки»", fn: r => Number(r.hand) || Number(r.rub) || 999999, higherBetter: false }
];
const tally = new Map(items.map(it => [it.id, { wins: 0, wonList: [] }]));
disciplines.forEach(d => {
const vals = items.map(it => d.fn(it));
if (new Set(vals).size <= 1) return; // tie across all
const bestVal = d.higherBetter ? Math.max(...vals) : Math.min(...vals);
items.forEach(it => {
if (d.fn(it) === bestVal) {
const entry = tally.get(it.id);
entry.wins += 1;
entry.wonList.push(d.name);
}
});
});
return { disciplines, tally };
}
function buildEightDisciplineScoreboardHtml(items) {
if (!items || items.length < 2) return "";
const { tally } = computeEightDisciplineComparisonWins(items);
const sorted = items.slice().sort((a, b) => (tally.get(b.id).wins - tally.get(a.id).wins) || (a.hand - b.hand));
const leader = sorted[0];
const leaderWins = tally.get(leader.id).wins;
return `<div id="divCompareScoreboard" class="mb-4 p-3.5 rounded-xl bg-amber-50/90 dark:bg-slate-800 border-2 border-amber-400 dark:border-amber-500 space-y-2.5 text-xs shadow-sm">
<div class="flex flex-wrap items-center justify-between gap-2">
<div class="font-extrabold text-sm text-amber-950 dark:text-amber-300">Счёт побед по 8 ключевым дисциплинам (GtG • Гц • SDR • HDR • Контраст • Зоны • DCI-P3 • Цена):</div>
<span class="bg-emerald-600 text-white font-extrabold px-2.5 py-0.5 rounded">Лидер по параметрам: ${leader.brand} ${leader.model} (${leaderWins} из 8 побед)</span>
</div>
<div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-${Math.min(4, items.length)} gap-2.5">
${items.map(it => {
const st = tally.get(it.id);
const isTop = st.wins === leaderWins && leaderWins > 0;
return `<div class="bg-white dark:bg-slate-900 p-2.5 rounded-xl border ${isTop ? 'border-2 border-emerald-500' : 'border-slate-200 dark:border-slate-700'} space-y-1">
<div class="flex items-center justify-between gap-1">
<strong class="text-slate-900 dark:text-white">${it.brand} ${it.model}</strong>
<span class="bg-emerald-100 dark:bg-emerald-900/60 text-emerald-900 dark:text-emerald-200 font-extrabold px-2 py-0.5 rounded whitespace-nowrap">Побед: ${st.wins} / 8 </span>
</div>
<div class="text-[11px] text-slate-600 dark:text-slate-300">
${st.wonList.length ? `Лучший в: <strong>${st.wonList.join(", ")}</strong>` : "Ровный середняк без экстремальных рекордов"}
</div>
</div>`;
}).join("")}
</div>
</div>`;
}
function computeRowWinnerIds(label, items) {
if (!items || items.length < 2) return new Set();
const lbl = String(label || "").toLowerCase();
let metricFn = null;
let higherBetter = true;
if (lbl.includes("частота обновления")) { metricFn = r => Number(r.max_hz) || 0; higherBetter = true; }
else if (lbl.includes("отклик gtg")) { metricFn = r => Number(r.gtg80) || 99; higherBetter = false; }
else if (lbl.includes("зоны затемнения")) { metricFn = r => Number(r.zones) || 0; higherBetter = true; }
else if (lbl.includes("контраст и яркость sdr") || lbl.includes("контрастность")) { metricFn = r => Number(r.cr) || 0; higherBetter = true; }
else if (lbl.includes("яркость hdr") || lbl.includes("пик hdr")) { metricFn = r => Number(r.hdr) || Number(r.sdr_max) || 0; higherBetter = true; }
else if (lbl.includes("цветовые охваты") || lbl.includes("цветовой охват")) { metricFn = r => Number(r.dci) || 0; higherBetter = true; }
else if (lbl.includes("цена, пошлина") || lbl.includes("итоговая цена")) { metricFn = r => Number(r.hand) || Number(r.rub) || 9999999; higherBetter = false; }
else if (lbl.includes("защита глаз")) { metricFn = r => computeEyeSafeScore(r).score; higherBetter = true; }
else if (lbl.includes("средний балл по 6 осям радара")) { metricFn = r => computeSixAxisRadarScores(r).avgScore; higherBetter = true; }
else if (lbl.includes("сквозная задержка")) { metricFn = r => computeEndToEndSystemLatency(r).totalSdrMs; higherBetter = false; }
if (!metricFn) return new Set();
const vals = items.map(metricFn);
if (new Set(vals).size <= 1) return new Set();
const bestVal = higherBetter ? Math.max(...vals) : Math.min(...vals);
return new Set(items.filter(it => metricFn(it) === bestVal).map(it => it.id));
}
let onlyBetterNotPricierThanRef = false;
function matchBetterNotPricierThanPinnedRef(r) {
if (!onlyBetterNotPricierThanRef || !pinnedReferenceId) return true;
if (r.id === pinnedReferenceId) return true;
const ref = DB.catalog.find(x => x.id === pinnedReferenceId);
if (!ref) return true;
if (r.hand > ref.hand) return false;
const betterHz = (Number(r.max_hz) || 0) > (Number(ref.max_hz) || 0);
const betterHdr = (Number(r.hdr) || 0) > (Number(ref.hdr) || 0);
const betterZones = (Number(r.zones) || 0) > (Number(ref.zones) || 0);
const betterGtg = (Number(r.gtg80) || 99) < (Number(ref.gtg80) || 99);
return betterHz || betterHdr || betterZones || betterGtg;
}
function parseMinMaxHeightMm(r) {
const hStr = String(r.h_mm || "");
const mMin = hStr.match(/Мин\.?\s*~?(\d+)/i);
const mMax = hStr.match(/Макс\.?\s*~?(\d+)/i);
return {
minMm: mMin ? Number(mMin[1]) : 65,
maxMm: mMax ? Number(mMax[1]) : 140
};
}
function matchHeightErgoFilter(r, hVal) {
if (!hVal || hVal === "all") return true;
const ergoStr = (String(r.ergo || "") + " " + String(r.h_mm || "")).toLowerCase();
const { minMm, maxMm } = parseMinMaxHeightMm(r);
if (hVal === "esports_low") {
return minMm <= 45;
}
if (hVal === "soundbar_high") {
return maxMm >= 165;
}
if (hVal === "pivot_90") {
return ergoStr.includes("pivot") || ergoStr.includes("портрет") || ergoStr.includes("90°");
}
if (hVal === "full_has") {
return ergoStr.includes("полная эргономика") || (ergoStr.includes("высота") && ergoStr.includes("наклон"));
}
return true;
}
let strobeAnimId = null;
let strobePosX = 80;
function drawLabStrobeCrosstalkCanvas() {
const cnv = document.getElementById("cnvLabStrobeCrosstalk");
if (!cnv) return;
const ctx = cnv.getContext("2d");
const bgMode = (document.getElementById("selLabStrobeBg") || {}).value || "dark_grey";
const spd = Number((document.getElementById("selLabStrobeSpeed") || {}).value) || 960;
const w = cnv.width, h = cnv.height;
let bgCol = "#262626", boxCol = "#f8fafc", txtCol = "#0f172a", ghostCol = "rgba(248,250,252,0.22)";
if (bgMode === "mid_grey") {
bgCol = "#52525b"; boxCol = "#ffffff"; txtCol = "#090d16"; ghostCol = "rgba(255,255,255,0.25)";
} else if (bgMode === "light_inv") {
bgCol = "#d4d4d8"; boxCol = "#18181b"; txtCol = "#ffffff"; ghostCol = "rgba(24,24,27,0.22)";
}
ctx.fillStyle = bgCol;
ctx.fillRect(0, 0, w, h);
const stepPx = Math.max(3, Math.round(spd / 120));
strobePosX = (strobePosX + stepPx) % (w - 110);
const zones = [
{ label: "Зона 1 (10% Верхний край): область ранней фазы вертикального бланкинга", tag: "TOP 10%" },
{ label: "Зона 2 (30% Верхняя треть): переходная зона стробирования", tag: "UPPER 30%" },
{ label: "Зона 3 (50% Центр экрана): эталонная точка синхронизации импульса BFI / DyAc", tag: "CENTER 50%" },
{ label: "Зона 4 (70% Нижняя треть): проверка симметрии затухания GtG", tag: "LOWER 70%" },
{ label: "Зона 5 (90% Нижний край): зона максимального риска двоения контура (Strobe Crosstalk)", tag: "BOTTOM 90%" }
];
const rowH = Math.floor(h / 5);
zones.forEach((z, idx) => {
const y0 = idx * rowH;
ctx.strokeStyle = bgMode === "light_inv" ? "#a1a1aa" : "#3f3f46";
ctx.strokeRect(0, y0, w, rowH);
ctx.fillStyle = bgMode === "light_inv" ? "#27272a" : "#cbd5e1";
ctx.font = "bold 10px Inter, sans-serif";
ctx.fillText(z.label, 12, y0 + 13);
const by = y0 + 17;
const bh = rowH - 22;
ctx.fillStyle = boxCol;
ctx.fillRect(strobePosX, by, 86, bh);
ctx.strokeStyle = "#f59e0b";
ctx.lineWidth = 1.5;
ctx.strokeRect(strobePosX, by, 86, bh);
ctx.strokeStyle = ghostCol;
ctx.strokeRect(Math.max(4, strobePosX - 24), by, 86, bh);
ctx.fillStyle = txtCol;
ctx.font = "bold 11px monospace";
ctx.fillText(z.tag, strobePosX + 10, by + Math.floor(bh / 2) + 4);
});
}
let recentlyViewedIds = (() => {
try {
const arr = JSON.parse(localStorage.getItem("monitor_db_recent_views") || "[]");
return Array.isArray(arr) ? arr.map(Number).filter(Boolean).slice(0, 8) : [];
} catch(e) { return []; }
})();
function pushRecentlyViewedMonitor(id) {
if (!id) return;
recentlyViewedIds = [id, ...recentlyViewedIds.filter(x => x !== id)].slice(0, 8);
try { localStorage.setItem("monitor_db_recent_views", JSON.stringify(recentlyViewedIds)); } catch(e) {}
renderRecentlyViewedBar();
}
function renderRecentlyViewedBar() {
const box = document.getElementById("divRecentlyViewedBar");
if (!box) return;
const validItems = recentlyViewedIds.map(id => DB.catalog.find(x => x.id === id)).filter(Boolean);
if (validItems.length === 0) {
box.classList.add("hidden");
return;
}
box.classList.remove("hidden");
box.innerHTML = `<div class="bg-white dark:bg-slate-900 border border-indigo-200 dark:border-slate-700 rounded-xl px-3.5 py-2.5 shadow-sm flex flex-wrap items-center justify-between gap-2 text-xs">
<div class="flex flex-wrap items-center gap-1.5">
<span class="font-extrabold text-indigo-950 dark:text-indigo-300 mr-1">Вы недавно смотрели (${validItems.length}):</span>
${validItems.map(r => `<button type="button" data-recent-mdl-id="${r.id}" class="btn-recent-mdl bg-slate-100 hover:bg-indigo-50 dark:bg-slate-800 dark:hover:bg-slate-700 text-slate-900 dark:text-slate-100 border border-slate-300 dark:border-slate-600 font-bold px-2.5 py-1 rounded-lg transition text-[11px]">
${r.brand} ${r.model} <span class="text-emerald-700 dark:text-emerald-300">(${r.hand.toLocaleString("ru-RU")} ₽)</span>
</button>`).join("")}
</div>
<div class="flex items-center gap-2">
${validItems.length >= 2 ? `<button type="button" id="btnCompareRecentViewed" class="bg-indigo-600 hover:bg-indigo-500 text-white font-bold px-2.5 py-1 rounded-lg text-[11px] transition">Сравнить последние (${Math.min(4, validItems.length)}) в лоб</button>` : ""}
<button type="button" id="btnClearRecentViewed" class="text-rose-600 hover:underline font-semibold text-[11px]">✕ Очистить</button>
</div>
</div>`;
box.querySelectorAll(".btn-recent-mdl").forEach(btn => {
btn.addEventListener("click", () => openModelModal(Number(btn.dataset.recentMdlId)));
});
const btnCmpRec = document.getElementById("btnCompareRecentViewed");
if (btnCmpRec) {
btnCmpRec.addEventListener("click", () => {
compareIds.clear();
validItems.slice(0, 4).forEach(r => compareIds.add(r.id));
updateCompareBadge();
switchTab("compare");
showToast(`Загружено ${compareIds.size} недавно просмотренных монитора в сравнение!`);
});
}
const btnClrRec = document.getElementById("btnClearRecentViewed");
if (btnClrRec) {
btnClrRec.addEventListener("click", () => {
recentlyViewedIds = [];
try { localStorage.removeItem("monitor_db_recent_views"); } catch(e) {}
renderRecentlyViewedBar();
});
}
}
function matchAudioTypeFilter(r, audVal) {
if (!audVal || audVal === "all") return true;
const spkStr = (String(r.spk || "") + " " + String(r.ports || "") + " " + String(r.console || "")).toLowerCase();
if (audVal === "hi_fi_spk") {
return isGoodSpeakersMonitor(r);
}
if (audVal === "any_spk") {
return Boolean(r.has_spk);
}
if (audVal === "spdif_earc_dac") {
return spkStr.includes("цап") || spkStr.includes("spdif") || spkStr.includes("earc") || spkStr.includes("ess ") || spkStr.includes("сабвуфер");
}
if (audVal === "headphone_35") {
return !r.has_spk;
}
return true;
}
let flashbangState = "idle"; // idle | flashing | dark_target | result
let flashbangTimer = null;
let flashbangDarkStartMs = 0;
let flashbangTarget = { x: 480, y: 120, r: 24 };
let flashbangLastRecoveryMs = 0;
let flashbangMissCount = 0;
let flashbangLastMissPt = null;
function drawLabFlashbangFaldCanvas() {}
function triggerFlashbangTestSequence() {
if (flashbangTimer) clearTimeout(flashbangTimer);
const dur = Number((document.getElementById("selFlashbangDuration") || {}).value) || 800;
const cnv = document.getElementById("cnvLabFlashbangFald");
const w = cnv ? cnv.width : 960;
const h = cnv ? cnv.height : 240;
flashbangTarget = {
x: Math.floor(140 + Math.random() * (w - 280)),
y: Math.floor(55 + Math.random() * (h - 110)),
r: 22
};
flashbangState = "flashing";
const statusEl = document.getElementById("lblFlashbangStatus");
if (statusEl) statusEl.textContent = "Вспышка 100% белого... Приготовьтесь искать мишень в темноте!";
drawLabFlashbangFaldCanvas();
flashbangTimer = setTimeout(() => {
flashbangState = "dark_target";
flashbangDarkStartMs = typeof performance !== "undefined" ? performance.now() : Date.now();
if (statusEl) statusEl.textContent = "Тёмный тоннель (2% APL): быстрее кликните по слабоконтрастному кругу мишени!";
drawLabFlashbangFaldCanvas();
}, dur);
}
function updateNotesCountBadge() {
const el = document.getElementById("lblNotesCount");
if (el) {
const cnt = Object.keys(userNotesMap || {}).filter(k => String(userNotesMap[k] || "").trim().length > 0).length;
el.textContent = String(cnt);
}
}
function promptEditUserNoteForModel(id) {
const r = DB.catalog.find(x => x.id === id);
if (!r) return;
const cur = getUserNote(id);
if (typeof window.prompt === "function") {
const nextVal = window.prompt(`Персональная заметка для «${r.brand} ${r.model}» (оставьте пустым для удаления):`, cur);
if (nextVal !== null) {
setUserNote(id, nextVal);
updateNotesCountBadge();
renderCatalog();
showToast(nextVal.trim() ? `Заметка к «${r.model}» сохранена!` : `Заметка к «${r.model}» удалена`);
}
}
}
let activeFlagshipClassFilter = "all";
function matchFlagshipClassFilter(f, clsKey) {
if (!clsKey || clsKey === "all") return true;
const hay = (String(f.cls || "") + " " + String(f.feat || "") + " " + String(f.res_hz || "") + " " + String(f.model || "")).toLowerCase();
if (clsKey === "oled_gen45") {
return hay.includes("oled") && (hay.includes("tandem") || hay.includes("gen 4") || hay.includes("gen 5") || hay.includes("rgb-stripe") || hay.includes("v-stripe") || hay.includes("540") || hay.includes("480") || hay.includes("720"));
}
if (clsKey === "miniled_pro") {
return hay.includes("mini-led") || hay.includes("зон") || hay.includes("fald");
}
if (clsKey === "ultrawide_5k") {
return /(?:34|38|39|40|45|49|57)[″"]|5k|6k|8k|21:9|32:9/i.test(hay);
}
return true;
}
function matchGtgSpeedFilter(r, gtgVal) {
if (!gtgVal || gtgVal === "all") return true;
const g = Number(r.gtg80) || 4.0;
const isOled = String(r.ptype || "").toUpperCase().includes("OLED");
if (gtgVal === "oled_instant") {
return isOled || g <= 0.35;
}
if (gtgVal === "ultra_fast_15") {
return !isOled && g <= 1.55;
}
if (gtgVal === "fast_gaming_25") {
return g <= 2.55;
}
if (gtgVal === "comfort_40") {
return g <= 4.05;
}
return true;
}
let judderAnimId = null;
let judderNativeX = 40;
let judder24pX = 40;
let judder32X = 40;
let judderLast24Ms = 0;
let judderLast32Ms = 0;
let judder32Toggle = false;
function drawLabCinemaJudderCanvas() {
const cnv = document.getElementById("cnvLabCinemaJudder");
if (!cnv) return;
const ctx = cnv.getContext("2d");
const spd = Number((document.getElementById("selLabJudderSpeed") || {}).value) || 240;
const w = cnv.width, h = cnv.height;
ctx.fillStyle = "#090d16";
ctx.fillRect(0, 0, w, h);
const nowMs = typeof performance !== "undefined" ? performance.now() : Date.now();
const stepNative = Math.max(1.5, spd / 60);
judderNativeX = (judderNativeX + stepNative) % (w - 110);
if (nowMs - judderLast24Ms >= 41.67) {
judder24pX = judderNativeX;
judderLast24Ms = nowMs;
}
const wait32 = judder32Toggle ? 50.0 : 33.33;
if (nowMs - judderLast32Ms >= wait32) {
judder32X = judderNativeX;
judderLast32Ms = nowMs;
judder32Toggle = !judder32Toggle;
}
const tracks = [
{ x: judder24pX, col: "#a855f7", label: "1. Честная каденция 24.0 к/с (Равномерный шаг каждые 41.7 мс — проверка OLED Stutter на панорамах)", tag: "24p EVEN" },
{ x: judder32X, col: "#f43f5e", label: "2. Срыв 3:2 Pulldown в 60 Гц (Чередование 50 мс и 33.3 мс — видны микро-рывки Telecine Judder)", tag: "3:2 JUDDER" },
{ x: judderNativeX, col: "#10b981", label: "3. Нативная плавная развёртка экрана (Эталон HFR / уплавнителя SVP / RIFE)", tag: "NATIVE HFR" }
];
const trH = Math.floor(h / 3);
tracks.forEach((tr, i) => {
const y0 = i * trH;
ctx.strokeStyle = "#1e293b";
ctx.strokeRect(0, y0, w, trH);
ctx.fillStyle = "#e2e8f0";
ctx.font = "bold 11px Inter, sans-serif";
ctx.fillText(tr.label, 14, y0 + 18);
const by = y0 + 26;
const bh = trH - 34;
ctx.fillStyle = tr.col;
ctx.fillRect(tr.x, by, 104, bh);
ctx.strokeStyle = "#ffffff";
ctx.lineWidth = 2;
ctx.strokeRect(tr.x, by, 104, bh);
ctx.fillStyle = "#090d16";
ctx.font = "bold 11px monospace";
ctx.fillText(tr.tag, tr.x + 12, by + Math.floor(bh / 2) + 4);
});
}
function jumpToCatalogWithQuery(queryStr, toastLabel) {
const inp = document.getElementById("fltSearch");
if (inp) inp.value = queryStr;
switchTab("catalog");
renderCatalog();
showToast(`Отфильтрованы модели в главной базе: ${toastLabel}`);
}
function isDjunReviewedMonitor(r) {
const a = (String(r.rev_auth || "") + " " + String(r.rev_full || "") + " " + String(r.comm || "")).toLowerCase();
return a.includes("джун") || a.includes("djunn") || (String(r.rev_url || "").includes("youtube.com") && a.includes("видео"));
}
function matchReviewSourceFilter(r, revVal) {
if (!revVal || revVal === "all") return true;
const u = String(r.rev_url || "").toLowerCase();
const a = String(r.rev_auth || "").toLowerCase();
if (revVal === "djun") {
return isDjunReviewedMonitor(r);
}
if (revVal === "west_lab") {
return u.includes("rtings.com") || u.includes("tftcentral") || u.includes("displayninja") || u.includes("techspot") || u.includes("notebookcheck");
}
if (revVal === "any_review") {
return Boolean(u && u.startsWith("https://"));
}
if (revVal === "no_review_2026") {
return !u && Number(r.year) >= 2026;
}
return true;
}
function updateDjunCountBadge() {
const el = document.getElementById("lblDjunCount");
if (el) {
el.textContent = String(DB.catalog.filter(isDjunReviewedMonitor).length);
}
}
function matchPortOrientationFilter(r, poVal) {
if (!poVal || poVal === "all") return true;
const d = Number(r.diag) || 27;
const hay = (String(r.ports || "") + " " + String(r.ergo || "") + " " + String(r.comm || "") + " " + String(r.kvm || "")).toLowerCase();
if (poVal === "stand_dock_base") {
return d <= 18.5 || hay.includes("стойке") || hay.includes("подставке") || hay.includes("snap stand") || hay.includes("omni stand") || hay.includes("колёс");
}
if (poVal === "side_quick_usb") {
return hay.includes("сбоку") || hay.includes("боков") || hay.includes("хаб") || hay.includes("usb-a") || hay.includes("usb 3.") || (r.has_kvm === true);
}
if (poVal === "downward_wall") {
return d >= 23.5 && hay.includes("vesa");
}
return true;
}
let isCompactCatalogRows = false;
function toggleCatalogCompactRowDensity() {
isCompactCatalogRows = !isCompactCatalogRows;
document.body.classList.toggle("compact-catalog-rows", isCompactCatalogRows);
const btn = document.getElementById("btnToggleCompactRows");
if (btn) {
if (isCompactCatalogRows) {
btn.className = "bg-indigo-600 text-white border border-indigo-700 px-2.5 py-0.5 rounded-lg font-extrabold transition shadow-sm";
btn.textContent = "Компактно: ВКЛ";
} else {
btn.className = "bg-slate-100 hover:bg-slate-200 text-slate-800 border border-slate-300 px-2 py-0.5 rounded-lg font-bold transition";
btn.textContent = "Компактно";
}
}
showToast(isCompactCatalogRows ? "Включён компактный режим таблицы (на экране помещается на 40% больше строк)!" : "Возвращён стандартный просторный интервал строк таблицы");
}
function drawLabNineZoneTintCanvas() {
const cnv = document.getElementById("cnvLabNineZoneTint");
if (!cnv) return;
const ctx = cnv.getContext("2d");
const w = cnv.width, h = cnv.height;
const mode = String((document.getElementById("selLabNineZoneMode") || {}).value || "pure_d65_patches");
ctx.fillStyle = "#090d16";
ctx.fillRect(0, 0, w, h);
const gridW = 546, gridH = 228;
const startX = 14, startY = 11;
const cols = 3, rows = 3;
const gap = 12;
const cellW = Math.floor((gridW - gap * (cols - 1)) / cols);
const cellH = Math.floor((gridH - gap * (rows - 1)) / rows);
const rowNames = ["A", "B", "C"];
for (let r = 0; r < rows; r++) {
for (let c = 0; c < cols; c++) {
const x = startX + c * (cellW + gap);
const y = startY + r * (cellH + gap);
let patchCol = "#f8fafc";
let subLbl = "6500K D65";
if (mode === "grey_50_patches") {
patchCol = "rgb(128, 128, 128)";
subLbl = "50% IRE (128,128,128)";
} else if (mode === "sim_pink_green") {
if (c === 0) {
patchCol = "rgb(252, 236, 240)";
subLbl = "6100K (Розовый тинт ΔC)";
} else if (c === 1) {
patchCol = "rgb(248, 250, 252)";
subLbl = "6500K (Эталон D65)";
} else {
patchCol = "rgb(235, 251, 240)";
subLbl = "6900K (Зелёный тинт ΔC)";
}
}
ctx.fillStyle = patchCol;
ctx.fillRect(x, y, cellW, cellH);
ctx.strokeStyle = "#475569";
ctx.lineWidth = 1;
ctx.strokeRect(x + 0.5, y + 0.5, cellW - 1, cellH - 1);
ctx.fillStyle = mode === "grey_50_patches" ? "#f8fafc" : "#1e293b";
ctx.font = "bold 11px monospace";
ctx.fillText(`Зона ${rowNames[r]}${c + 1}`, x + 8, y + 18);
ctx.font = "10px sans-serif";
ctx.fillText(subLbl, x + 8, y + cellH - 8);
}
}
const rx = 576;
ctx.fillStyle = "#c4b5fd";
ctx.font = "bold 13px sans-serif";
ctx.fillText("Диагностика тинта (Pink / Green Tint) по 9 зонам", rx, 34);
const tips = [
["Почему именно 9 изолированных окон:", "Тёмные перегородки между квадратами A1–C3 сбивают цветовую адаптацию мозга и мгновенно обнажают разницу оттенков левого и правого края!"],
["Критерий отличного экземпляра:", "Все 9 прямоугольников (особенно в режиме 50% IRE) имеют одинаковый нейтральный оттенок без розовой левой и зеленоватой правой половины."],
["Быстрое переключение на холсте:", "Кликните мышью по холсту для циклической смены: 100% Белый D65 → 50% Серый IRE → Демонстрация брака Pink/Green Tint."]
];
tips.forEach(([k, v], i) => {
const y = 66 + i * 56;
ctx.fillStyle = "#38bdf8";
ctx.font = "bold 11.5px sans-serif";
ctx.fillText(k, rx, y);
ctx.fillStyle = "#f1f5f9";
ctx.font = "11px sans-serif";
ctx.fillText(v.slice(0, 56), rx, y + 17);
if (v.length > 56) ctx.fillText(v.slice(56, 112), rx, y + 32);
if (v.length > 112) ctx.fillText(v.slice(112, 168), rx, y + 46);
});
}
function matchSmartAutonomousFilter(r, smVal) {
if (!smVal || smVal === "all") return true;
const hay = (String(r.model || "") + " " + String(r.reg || "") + " " + String(r.use || "") + " " + String(r.osd || "") + " " + String(r.kvm || "") + " " + String(r.pwr || "") + " " + String(r.scaler_fw || "")).toLowerCase();
const isSmart = hay.includes("tizen") || hay.includes("webos") || hay.includes("google tv") || hay.includes("android") || hay.includes("hyperos") || hay.includes("stanbyme") || hay.includes("smart monitor") || hay.includes("freescreen") || hay.includes("mobiview") || hay.includes("movemate");
const hasBattery = hay.includes("аккумулятор") || hay.includes("батаре") || hay.includes("mah") || hay.includes("вт·ч") || hay.includes("wh battery");
const isMultiScreen = hay.includes("2×") || hay.includes("3×") || hay.includes("dual-screen") || hay.includes("triple") || hay.includes("двухэкран") || hay.includes("трёхэкран") || hay.includes("flipgo");
if (smVal === "smart_os_tv") return isSmart;
if (smVal === "built_in_battery") return hasBattery;
if (smVal === "multi_screen_fold") return isMultiScreen;
if (smVal === "pure_hardware") return !isSmart;
return true;
}
function copyFavoritesListMarkdown() {
const favItems = Array.from(favoriteIds).map(id => DB.catalog.find(x => x.id === id)).filter(Boolean);
if (!favItems.length) {
showToast("ℹСписок Избранного () пока пуст — отметьте понравившиеся мониторы звёздочкой в таблице!");
return;
}
const lines = [
`Мой список избранных мониторов (${favItems.length} шт. — База мониторов ):`,
...favItems.map((it, idx) => `${idx + 1}. **${it.brand} ${it.model}** (${it.diag}″ ${it.res}, ${it.hz} Гц, ${it.ptype.split("(")[0].trim()}, отклик ${it.gtg80} мс, Тир ${it.tier.split(" ")[0]}) — **${(it.hand || it.rub).toLocaleString("ru-RU")} ₽ на руки** (~$${it.usd})${it.rev_url ? " • [Обзор](" + it.rev_url + ")" : ""}`)
];
const txt = lines.join("\n");
if (navigator.clipboard && navigator.clipboard.writeText) {
navigator.clipboard.writeText(txt).then(() => showToast(`Список Избранного (${favItems.length} мон.) скопирован в буфер обмена!`));
} else {
showToast(`Список Избранного (${favItems.length} мон.) подготовлен!`);
}
}
let pursuitAnimId = null;
let pursuitMouseX = 260;
let pursuitMouseY = 125;
let pursuitTotalFrames = 0;
let pursuitHitFrames = 0;
let pursuitLastTs = 0;
let pursuitDeltaHistory = [];
function drawLabSmoothPursuitTrainerFrame(ts) {
const cnv = document.getElementById("cnvLabSmoothPursuitTrainer");
const panel = document.getElementById("divLabPanel_smooth_pursuit_trainer");
if (!cnv) return;
const ctx = cnv.getContext("2d");
const w = cnv.width, h = cnv.height;
const spd = Number((document.getElementById("selLabPursuitSpeed") || {}).value || 480);
if (!ts) ts = performance.now();
const dtMs = pursuitLastTs ? Math.min(100, ts - pursuitLastTs) : 16.67;
pursuitLastTs = ts;
if (dtMs > 1 && dtMs < 80) {
pursuitDeltaHistory.push(dtMs);
if (pursuitDeltaHistory.length > 90) pursuitDeltaHistory.shift();
}
const arenaW = 540;
ctx.fillStyle = "#020617";
ctx.fillRect(0, 0, w, h);
ctx.strokeStyle = "#1e293b";
ctx.lineWidth = 1;
for (let gx = 40; gx < arenaW; gx += 50) {
ctx.beginPath(); ctx.moveTo(gx, 10); ctx.lineTo(gx, h - 10); ctx.stroke();
}
ctx.strokeStyle = "#475569";
ctx.strokeRect(10.5, 10.5, arenaW - 10, h - 21);
const tSec = ts / 1000;
const freq = spd / 360;
const targetX = Math.round(275 + Math.sin(tSec * freq * 1.9) * 210);
const targetY = Math.round(125 + Math.cos(tSec * freq * 1.15) * 72);
const targetR = 24;
const dist = Math.hypot(pursuitMouseX - targetX, pursuitMouseY - targetY);
const isOnTarget = dist <= targetR;
pursuitTotalFrames++;
if (isOnTarget) pursuitHitFrames++;
ctx.beginPath();
ctx.arc(targetX, targetY, targetR, 0, Math.PI * 2);
ctx.fillStyle = isOnTarget ? "rgba(16, 185, 129, 0.38)" : "rgba(244, 63, 94, 0.30)";
ctx.fill();
ctx.lineWidth = 2.5;
ctx.strokeStyle = isOnTarget ? "#34d399" : "#fb7185";
ctx.stroke();
ctx.beginPath();
ctx.arc(targetX, targetY, 5, 0, Math.PI * 2);
ctx.fillStyle = "#ffffff";
ctx.fill();
if (pursuitMouseX >= 10 && pursuitMouseX <= arenaW) {
ctx.strokeStyle = "#38bdf8";
ctx.lineWidth = 1.8;
ctx.beginPath();
ctx.moveTo(pursuitMouseX - 12, pursuitMouseY); ctx.lineTo(pursuitMouseX + 12, pursuitMouseY);
ctx.moveTo(pursuitMouseX, pursuitMouseY - 12); ctx.lineTo(pursuitMouseX, pursuitMouseY + 12);
ctx.stroke();
}
const avgDt = pursuitDeltaHistory.length
? pursuitDeltaHistory.reduce((a, b) => a + b, 0) / pursuitDeltaHistory.length
: 16.67;
const estHz = Math.round(1000 / Math.max(1, avgDt));
const hitPct = pursuitTotalFrames > 0 ? ((pursuitHitFrames / pursuitTotalFrames) * 100).toFixed(1) : "0.0";
const rx = 566;
ctx.fillStyle = "#7dd3fc";
ctx.font = "bold 13px sans-serif";
ctx.fillText("Телеметрия Smooth Pursuit Трекинга и Кадров", rx, 34);
const stats = [
["Текущая частота кадров браузера:", `~${estHz} FPS / Гц (шаг кадра ${avgDt.toFixed(2)} мс)`],
["Точность удержания мишени:", `${hitPct}% времени в хитбоксе (${isOnTarget ? "В ЦЕЛИ!" : "Ведите курсор за кругом"})`],
["Скорость маневрирования цели:", `${spd} пикс/с (сложная траектория Strafe + Sine)`],
["Как тестировать монитор:", "Наведите мышь на движущийся круг: на 240–500+ Гц контур мишени остаётся идеально чётким!"]
];
stats.forEach(([k, v], idx) => {
const y = 66 + idx * 44;
ctx.fillStyle = "#38bdf8";
ctx.font = "bold 11.5px sans-serif";
ctx.fillText(k, rx, y);
ctx.fillStyle = "#f1f5f9";
ctx.font = "11px sans-serif";
ctx.fillText(v.slice(0, 56), rx, y + 17);
if (v.length > 56) ctx.fillText(v.slice(56, 114), rx, y + 31);
});
if (panel && !panel.classList.contains("hidden") && currentTab === "tests") {
pursuitAnimId = requestAnimationFrame(drawLabSmoothPursuitTrainerFrame);
} else {
pursuitAnimId = null;
}
}
function drawLabSmoothPursuitTrainerCanvas() {}
function matchSimRigTierFilter(r, simVal) {
if (!simVal || simVal === "all") return true;
const d = Number(r.diag) || 27;
const hz = Number(r.max_hz) || 60;
const asp = String(r.aspect || "16:9");
const hay = (String(r.model || "") + " " + String(r.ptype || "") + " " + String(r.use || "") + " " + String(r.ergo || "")).toLowerCase();
const isCurved = hay.includes("800r") || hay.includes("1000r") || hay.includes("1500r") || hay.includes("1800r") || hay.includes("изогнут");
if (simVal === "curved_cockpit") {
return (asp.includes("21:9") || asp.includes("32:9") || d >= 34) && (isCurved || asp.includes("32:9") || asp.includes("21:9")) && hz >= 120;
}
if (simVal === "triple_rig_flat") {
return d >= 26.5 && d <= 32.5 && !isCurved && hz >= 165 && (r.cat === "2K" || r.cat === "4K") && hay.includes("vesa");
}
if (simVal === "giant_sim_display") {
return d >= 37.5 && hz >= 120;
}
return true;
}
function launchRandomSTierBattle() {
const sPool = DB.catalog.filter(x => String(x.tier || "").startsWith("S") && (x.cat === "2K" || x.cat === "4K" || x.cat === "UW"));
if (sPool.length < 2) return;
const cats = ["2K", "4K", "UW"];
const chosenCat = cats[Math.floor(Math.random() * cats.length)];
const catPool = sPool.filter(x => x.cat === chosenCat);
const pool = catPool.length >= 2 ? catPool : sPool;
const idx1 = Math.floor(Math.random() * pool.length);
let idx2 = Math.floor(Math.random() * pool.length);
for (let tries = 0; tries < 15 && (idx2 === idx1 || pool[idx2].brand === pool[idx1].brand); tries++) {
idx2 = Math.floor(Math.random() * pool.length);
}
const m1 = pool[idx1];
const m2 = pool[idx2];
compareIds.clear();
compareIds.add(m1.id);
compareIds.add(m2.id);
currentCompareBaselineId = m1.id;
saveUserCompareAndFavs();
updateCompareBadge();
renderCompare();
renderCatalog();
showToast(`Запущена турнирная битва флагманов: ${m1.brand} ${m1.model} против ${m2.brand} ${m2.model}!`);
}
function drawLabHdrAplClippingCanvas() {}
function matchBundledCableFilter(r, bVal) {
if (!bVal || bVal === "all") return true;
const box = String(r.box || "").toLowerCase();
const calib = String(r.calib || "").toLowerCase();
const osd = String(r.osd || "").toLowerCase();
if (bVal === "usbc_tb_cable") {
return box.includes("usb-c") || box.includes("type-c") || box.includes("thunderbolt");
}
if (bVal === "both_dp_hdmi") {
return (box.includes("dp") || box.includes("displayport")) && box.includes("hdmi");
}
if (bVal === "calib_report") {
return box.includes("отчёт") || box.includes("отчет") || box.includes("калибров") || calib.includes("отчёт") || calib.includes("поштучн") || calib.includes("сертификат");
}
if (bVal === "remote_hood") {
return box.includes("пульт") || box.includes("козыр") || box.includes("шайб") || box.includes("puck") || osd.includes("пульт") || osd.includes("puck");
}
return true;
}
let onlySelectedCompareOrFav = false;
function updateSelectedOnlyButtonBadge() {
const cntEl = document.getElementById("lblSelectedOnlyBtnCnt");
const btnEl = document.getElementById("btnToggleSelectedOnlyFilter");
const unionIds = new Set([...Array.from(compareIds), ...Array.from(favoriteIds)]);
if (cntEl) cntEl.textContent = String(unionIds.size);
if (btnEl) {
if (onlySelectedCompareOrFav) {
btnEl.className = "bg-amber-500 text-slate-950 border-2 border-amber-700 px-2.5 py-0.5 rounded-lg font-extrabold transition shadow-sm";
} else {
btnEl.className = "bg-amber-100 hover:bg-amber-200 text-amber-950 border border-amber-400 px-2 py-0.5 rounded-lg font-extrabold transition";
}
}
}
function toggleSelectedOnlyCatalogFilter() {
const unionIds = new Set([...Array.from(compareIds), ...Array.from(favoriteIds)]);
if (!onlySelectedCompareOrFav && unionIds.size === 0) {
showToast("ℹСначала отметьте хотя бы 1 монитор галочкой (в Сравнение) или сердечком (в Избранное)!");
return;
}
onlySelectedCompareOrFav = !onlySelectedCompareOrFav;
virtualRenderLimit = 100;
updateSelectedOnlyButtonBadge();
renderCatalog();
if (onlySelectedCompareOrFav) {
showToast(`В таблице оставлены только выбранные вами мониторы (${unionIds.size} шт.)!`);
} else {
showToast("Показаны все модели каталога");
}
}
function drawLabGlowBleedDetectorCanvas() {
const cnv = document.getElementById("cnvLabGlowBleedDetector");
if (!cnv) return;
const ctx = cnv.getContext("2d");
const w = cnv.width, h = cnv.height;
const mode = String((document.getElementById("selLabGlowMode") || {}).value || "pure_dark_grid");
ctx.fillStyle = "#000000";
ctx.fillRect(0, 0, w, h);
if (mode === "sim_ips_glow") {
const corners = [
[0, 0, "rgba(148, 163, 184, 0.28)"],
[w, 0, "rgba(148, 163, 184, 0.24)"],
[0, h, "rgba(251, 191, 36, 0.30)"],
[w, h, "rgba(148, 163, 184, 0.32)"]
];
corners.forEach(([cx, cy, col]) => {
const rg = ctx.createRadialGradient(cx, cy, 10, cx, cy, 240);
rg.addColorStop(0, col);
rg.addColorStop(1, "rgba(0,0,0,0)");
ctx.fillStyle = rg;
ctx.fillRect(0, 0, w, h);
});
} else if (mode === "sim_bezel_bleed") {
const pinchSpots = [
[190, 0, 75, 42],
[680, 0, 65, 38],
[340, h, 85, 45]
];
pinchSpots.forEach(([px, py, rx, ry]) => {
const rg = ctx.createRadialGradient(px, py, 2, px, py, rx);
rg.addColorStop(0, "rgba(253, 224, 71, 0.78)");
rg.addColorStop(0.5, "rgba(245, 158, 11, 0.35)");
rg.addColorStop(1, "rgba(0,0,0,0)");
ctx.fillStyle = rg;
ctx.fillRect(px - rx, Math.max(0, py - ry), rx * 2, ry * 2);
});
}
ctx.strokeStyle = "rgba(71, 85, 105, 0.45)";
ctx.lineWidth = 1;
ctx.strokeRect(8.5, 8.5, w - 17, h - 17);
const cornerLabels = [
[20, 26, "↖ Верхний левый угол (Репер #1)"],
[w - 235, 26, "↗ Верхний правый угол (Репер #2)"],
[20, h - 16, "↙ Нижний левый угол (Репер #3)"],
[w - 235, h - 16, "↘ Нижний правый угол (Репер #4)"]
];
ctx.fillStyle = "rgba(148, 163, 184, 0.70)";
ctx.font = "11px monospace";
cornerLabels.forEach(([lx, ly, txt]) => ctx.fillText(txt, lx, ly));
ctx.fillStyle = "rgba(15, 23, 42, 0.82)";
ctx.fillRect(w / 2 - 315, h / 2 - 44, 630, 88);
ctx.strokeStyle = "#0d9488";
ctx.strokeRect(w / 2 - 315, h / 2 - 44, 630, 88);
ctx.fillStyle = "#5eead4";
ctx.font = "bold 12px sans-serif";
const titleMap = {
pure_dark_grid: "Режим осмотра вашего экрана в ПВЗ: сделайте шаг влево-вправо и покачайте головой",
sim_ips_glow: "Симуляция НОРМЫ (IPS Glow): мягкое угловое свечение смещается при изменении угла взгляда",
sim_bezel_bleed: "Симуляция БРАКА (Backlight Bleed): яркие пятна у кромки рамки НЕ исчезают под любым углом"
};
ctx.fillText(titleMap[mode] || titleMap.pure_dark_grid, w / 2 - 298, h / 2 - 18);
ctx.fillStyle = "#e2e8f0";
ctx.font = "11px sans-serif";
ctx.fillText("• Правило 1: Проверяйте экран с расстояния 70–80 см (вплотную с 20 см любой IPS светится по углам из-за угла падения лучей).", w / 2 - 298, h / 2 + 4);
ctx.fillText("• Правило 2: Кликните по холсту для переключения между Чистым Чёрным полем, эталоном IPS Glow и примером брака Bleed.", w / 2 - 298, h / 2 + 24);
}
function classifyStandBaseShape(r) {
const ergo = String(r.ergo || "").toLowerCase();
const model = String(r.model || "").toLowerCase();
const brand = String(r.brand || "").toLowerCase();
const d = Number(r.diag) || 27;
if (d <= 19.5 || ergo.includes("kickstand") || ergo.includes("откидн") || ergo.includes("чехол") || ergo.includes("магнит") || ergo.includes("папк") || ergo.includes("складн") || model.includes("flipgo") || model.includes("triple boost")) {
return "kickstand_fold";
}
if (ergo.includes("плоск") || ergo.includes("пластин") || ergo.includes("круглая") || ergo.includes("кругл") || brand === "apple" || brand === "huawei" || brand === "benq" || model.includes("oled g6") || model.includes("oled g8") || model.includes("redmi") || model.includes("studio display")) {
return "flat_plate";
}
if (ergo.includes("компакт") || ergo.includes("шестиугольн") || ergo.includes("квадрат") || ergo.includes("скошен") || model.includes("zowie") || model.includes("xl25") || model.includes("rog strix") || model.includes("agon") || model.includes("cs24a") || model.includes("legion")) {
return "compact_hex";
}
return "v_legs_wide";
}
function matchStandBaseShapeFilter(r, shapeVal) {
if (!shapeVal || shapeVal === "all") return true;
return classifyStandBaseShape(r) === shapeVal;
}
function drawLabAspectCropSimCanvas() {
const cnv = document.getElementById("cnvLabAspectCropSim");
if (!cnv) return;
const ctx = cnv.getContext("2d");
const w = cnv.width, h = cnv.height;
const mode = String((document.getElementById("selLabAspectCropMode") || {}).value || "crop_245");
const hostDiag = Number((document.getElementById("selLabAspectHostDiag") || {}).value || 27);
ctx.fillStyle = "#020617";
ctx.fillRect(0, 0, w, h);
const scrX = 28, scrY = 22, scrW = 396, scrH = 206;
ctx.fillStyle = "#090d16";
ctx.fillRect(scrX, scrY, scrW, scrH);
ctx.strokeStyle = "#475569";
ctx.lineWidth = 2;
ctx.strokeRect(scrX, scrY, scrW, scrH);
let actX = scrX, actY = scrY, actW = scrW, actH = scrH;
let modeTitle = "24.5″ eSports Crop (Попиксельное окно 1:1 в центре экрана)";
let activeCmStr = hostDiag === 32 ? "54.3 × 30.5 см (24.5″ внутри 32″)" : "54.3 × 30.5 см (24.5″ внутри 27″)";
let targetWidthBonus = "Стандартные пропорции 1:1 (нулевое мыло интерполяции)";
let proTip = "Включается в меню OSD мониторов 27″–32″ для турниров CS2 / Valorant, чтобы весь радар и углы попадали в фокус зрения без поворота головы.";
let targetStretchX = 1.0;
if (mode === "crop_245") {
const ratio = hostDiag === 32 ? (24.5 / 31.5) : (24.5 / 27.0);
actW = Math.round(scrW * ratio);
actH = Math.round(scrH * ratio);
actX = scrX + Math.round((scrW - actW) / 2);
actY = scrY + Math.round((scrH - actH) / 2);
} else if (mode === "cs2_stretched") {
modeTitle = "↔4:3 Stretched (1280×960 / 1440×1080 растянутый на весь экран 16:9)";
activeCmStr = hostDiag === 32 ? "69.7 × 39.2 см (весь экран 32″)" : "59.8 × 33.6 см (весь экран 27″)";
targetWidthBonus = "Ширина модели противника на экране увеличена на +33%!";
proTip = "Самый популярный режим про-сцены Counter-Strike 2 (m0NESY, donk, ZywOo): головы и силуэты врагов визуально на 33% шире, хотя горизонтальная угловая скорость выше.";
targetStretchX = 1.33;
} else if (mode === "cs2_blackbars") {
actW = Math.round(scrH * (4 / 3) * (scrW / (scrH * (16 / 9))));
actX = scrX + Math.round((scrW - actW) / 2);
modeTitle = "⬛ 4:3 Black Bars (Классический 4:3 с чёрными полосами по бокам)";
activeCmStr = hostDiag === 32 ? "52.3 × 39.2 см (4:3 по центру)" : "44.8 × 33.6 см (4:3 по центру)";
targetWidthBonus = "Естественные пропорции 1:1 с суженным полем зрения FOV 74°";
proTip = "Сохраняет привычную одинаковую скорость мыши по осям X и Y, убирая отвлекающую периферию по краям экрана.";
} else if (mode === "uw_21_9") {
actH = Math.round(scrH * (9 / 12));
actY = scrY + Math.round((scrH - actH) / 2);
modeTitle = "21:9 Ultrawide Letterbox (3840×1600 / 2560×1080 на 16:9 экране)";
activeCmStr = hostDiag === 32 ? "69.7 × 29.8 см (экв. ~29.5″ 21:9)" : "59.8 × 25.6 см (экв. ~25.4″ 21:9)";
targetWidthBonus = "Панорамный боковой обзор шире на +31% (в Dota 2, Diablo IV, гонках и кино)";
proTip = "Отличная фишка 32″ 4K OLED/Mini-LED мониторов: превращает экран в ультраширокий 21:9 без покупки отдельного 34″ дисплея.";
} else if (mode === "dual_int4x") {
modeTitle = "Dual-Mode 4K ↔ FHD (Целочисленный скейлинг 2×2 пикселя = 1 макропиксель)";
activeCmStr = hostDiag === 32 ? "69.7 × 39.2 см (удвоенная частота 320–480 Гц!)" : "59.8 × 33.6 см (удвоенная частота 320–480 Гц!)";
targetWidthBonus = "Двукратный рост частоты обновления (например, 4K 240 Гц → FHD 480 Гц)";
proTip = "Аппаратное переключение EDID одной кнопкой на мониторе: в сюжетных играх и работе — бритвенный 4K, а в CS2/Apex — молниеносные 320–480 Гц в FHD.";
} else {
modeTitle = "Полный 16:9 Native (100% площади матрицы в родном разрешении)";
activeCmStr = hostDiag === 32 ? "69.7 × 39.2 см (100% площади 31.5″)" : "59.8 × 33.6 см (100% площади 27.0″)";
targetWidthBonus = "Максимальная детализация вдали и эталонная чёткость HUD";
proTip = "Оптимальный режим для современных шутеров (Call of Duty, Battlefield, PUBG), работы и фильмов 16:9.";
}
const grad = ctx.createLinearGradient(actX, actY, actX, actY + actH);
grad.addColorStop(0, "#1e293b");
grad.addColorStop(1, "#0f172a");
ctx.fillStyle = grad;
ctx.fillRect(actX, actY, actW, actH);
ctx.strokeStyle = "#38bdf8";
ctx.lineWidth = 2;
ctx.strokeRect(actX, actY, actW, actH);
const cx = Math.round(actX + actW / 2);
const cy = Math.round(actY + actH / 2);
const headRx = Math.round(13 * targetStretchX);
const headRy = 13;
const bodyW = Math.round(38 * targetStretchX);
const bodyH = 44;
ctx.fillStyle = "rgba(244, 63, 94, 0.35)";
ctx.strokeStyle = "#fb7185";
ctx.lineWidth = 1.8;
ctx.beginPath();
ctx.ellipse(cx, cy - 16, headRx, headRy, 0, 0, Math.PI * 2);
ctx.fill();
ctx.stroke();
ctx.fillRect(cx - Math.round(bodyW / 2), cy - 2, bodyW, bodyH);
ctx.strokeRect(cx - Math.round(bodyW / 2), cy - 2, bodyW, bodyH);
ctx.strokeStyle = "#4ade80";
ctx.lineWidth = 2;
ctx.beginPath();
ctx.moveTo(cx - 18, cy - 16);
ctx.lineTo(cx - 5, cy - 16);
ctx.moveTo(cx + 5, cy - 16);
ctx.lineTo(cx + 18, cy - 16);
ctx.moveTo(cx, cy - 34);
ctx.lineTo(cx, cy - 21);
ctx.moveTo(cx, cy - 11);
ctx.lineTo(cx, cy + 2);
ctx.stroke();
ctx.fillStyle = "#e2e8f0";
ctx.font = "bold 11px monospace";
ctx.fillText(`Активное окно: ${activeCmStr}`, actX + 8, actY + actH - 8);
const rx = 446;
ctx.fillStyle = "#a5b4fc";
ctx.font = "bold 13px sans-serif";
ctx.fillText(modeTitle, rx, 36);
const infoRows = [
["Физический размер активной зоны:", activeCmStr],
["Геометрия мишени (хитбокса):", targetWidthBonus],
["Влияние на задержку скалера:", mode === "crop_245" || mode === "dual_int4x" ? "~0.2–0.4 мс (аппаратный режим без лага)" : "0.00 мс (при выборе ГП-масштабирования в драйвере)"],
["Инженерная рекомендация:", proTip]
];
infoRows.forEach(([lbl, val], idx) => {
const y = 66 + idx * 44;
ctx.fillStyle = "#38bdf8";
ctx.font = "bold 11.5px sans-serif";
ctx.fillText(lbl, rx, y);
ctx.fillStyle = "#f1f5f9";
ctx.font = "11px sans-serif";
ctx.fillText(val.slice(0, 72), rx, y + 17);
if (val.length > 72) {
ctx.fillText(val.slice(72, 144), rx, y + 31);
}
});
}
function exportComparisonTableHtml() {
const box = document.getElementById("divCompareContent");
const items = Array.from(compareIds).map(id => DB.catalog.find(x => x.id === id)).filter(Boolean);
if (!box || !items.length) {
showToast("Сначала добавьте мониторы в таблицу сравнения!");
return;
}
const titleStr = items.map(x => `${x.brand} ${x.model}`).join(" vs ");
const docHtml = `<!DOCTYPE html><html lang="ru"><head><meta charset="utf-8"><title>Сравнение мониторов: ${titleStr}</title><style>body{font-family:system-ui,-apple-system,sans-serif;background:#f8fafc;color:#0f172a;padding:24px;max-width:1280px;margin:0 auto}table{width:100%;border-collapse:collapse;background:#fff;font-size:13px;margin-top:16px}th,td{border:1px solid #cbd5e1;padding:10px;text-align:left;vertical-align:top}th{background:#1e293b;color:#fff}h1{font-size:20px;margin-bottom:8px}.meta{color:#475569;font-size:12px;margin-bottom:16px}</style></head><body><h1>Сравнительная ведомость мониторов: ${titleStr}</h1><div class="meta">Сформировано в инженерной базе мониторов (${DB.catalog.length} моделей)</div>${box.innerHTML}</body></html>`;
const blob = new Blob([docHtml], { type: "text/html;charset=utf-8" });
const a = document.createElement("a");
a.href = URL.createObjectURL(blob);
a.download = "monitor_comparison_v17_65.html";
document.body.appendChild(a);
a.click();
setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 250);
showToast("Автономная таблица сравнения сохранена в файл monitor_comparison_v17_65.html!");
}
function copyComparisonTableMarkdown() {
const items = Array.from(compareIds).map(id => DB.catalog.find(x => x.id === id)).filter(Boolean);
if (!items.length) {
showToast("Сначала добавьте мониторы в таблицу сравнения!");
return;
}
const hdr = ["Параметр", ...items.map(x => `${x.brand} ${x.model}`)];
const sep = hdr.map(() => "---");
const rows = [
["Тир-грейд", ...items.map(x => x.tier)],
["Диагональ и Разрешение", ...items.map(x => `${x.diag}″ ${x.res}`)],
["Частота и Отклик GtG 80%", ...items.map(x => `${x.hz} Гц • ${x.gtg80} мс`)],
["Матрица и Покрытие", ...items.map(x => `${x.ptype} (${x.coat})`)],
["Яркость SDR / HDR и Зоны", ...items.map(x => `SDR ${x.sdr_max} нит / HDR ${x.hdr} нит (${x.zones >= 100000 ? "OLED" : x.zones + " зон"})`)],
["Контрастность", ...items.map(x => x.cr >= 100000 ? "∞:1 (OLED)" : `${x.cr}:1`)],
["Цветовой охват", ...items.map(x => `${x.srgb}% sRGB / ${x.dci}% DCI-P3`)],
["Видеовходы", ...items.map(x => x.ports)],
["Цена «на руки» в РФ", ...items.map(x => `${(x.hand || x.rub).toLocaleString("ru-RU")} ₽ (~$${x.usd})`)]
];
const mdLines = [
`### Сравнение мониторов (${items.map(x => x.model).join(" vs ")})`,
`| ${hdr.join(" | ")} |`,
`| ${sep.join(" | ")} |`,
...rows.map(r => `| ${r.map(c => String(c || "").replace(/\|/g, "/")).join(" | ")} |`)
];
const txt = mdLines.join("\n");
if (navigator.clipboard && navigator.clipboard.writeText) {
navigator.clipboard.writeText(txt).then(() => showToast("Markdown-таблица сравнения скопирована в буфер обмена!"));
} else {
showToast("Markdown-таблица подготовлена!");
}
}
function matchEmitterTypeFilter(r, emVal) {
if (!emVal || emVal === "all") return true;
const ptype = String(r.ptype || "").toUpperCase();
const hay = (String(r.ptype || "") + " " + String(r.pmodel || "") + " " + String(r.fald || "") + " " + String(r.bit_pwm || "") + " " + String(r.comm || "")).toLowerCase();
if (emVal === "eink_paper") {
return ptype.includes("E-INK") || hay.includes("e-ink") || hay.includes("epaper") || hay.includes("e-paper");
}
if (emVal === "quantum_dot") {
return ptype.includes("QD-OLED") || hay.includes("qd-miniled") || hay.includes("qd-mini") || hay.includes("qled") || hay.includes("quantum dot") || hay.includes("квантов") || hay.includes("qd ");
}
if (emVal === "woled_tandem") {
return ptype.includes("WOLED") || (ptype.includes("OLED") && !ptype.includes("QD-OLED"));
}
if (emVal === "wled_ksf") {
return !ptype.includes("OLED") && !ptype.includes("E-INK") && !hay.includes("qd-miniled") && !hay.includes("qled") && !hay.includes("квантов");
}
return true;
}
let activeDirectCompetitorBaseId = null;
function filterRowDirectCompetitors(id) {
const ref = DB.catalog.find(x => x.id === Number(id));
if (!ref) return;
if (activeDirectCompetitorBaseId === ref.id) {
activeDirectCompetitorBaseId = null;
onlySelectedCompareOrFav = false;
updateSelectedOnlyButtonBadge();
renderCatalog();
showToast("Фильтр прямых аналогов отключён — показана вся выборка");
return;
}
activeDirectCompetitorBaseId = ref.id;
virtualRenderLimit = 100;
renderCatalog();
showToast(`Отобраны все прямые аналоги «${ref.brand} ${ref.model}» (${ref.diag}″ ${ref.cat}, бюджет ±20% от ${ref.hand.toLocaleString("ru-RU")} ₽)!`);
}
function matchDirectCompetitorTarget(r) {
if (!activeDirectCompetitorBaseId) return true;
if (r.id === activeDirectCompetitorBaseId) return true;
const ref = DB.catalog.find(x => x.id === activeDirectCompetitorBaseId);
if (!ref) return true;
const sameCat = r.cat === ref.cat;
const closeDiag = Math.abs((Number(r.diag) || 27) - (Number(ref.diag) || 27)) <= 1.2;
const minH = Math.round(ref.hand * 0.80);
const maxH = Math.round(ref.hand * 1.20);
return sameCat && closeDiag && r.hand >= minH && r.hand <= maxH;
}
function drawLabCodeExcelThemesCanvas() {
const cnv = document.getElementById("cnvLabCodeExcelThemes");
if (!cnv) return;
const ctx = cnv.getContext("2d");
const w = cnv.width, h = cnv.height;
const theme = String((document.getElementById("selLabCodeTheme") || {}).value || "vscode_dark");
const fSize = Number((document.getElementById("selLabCodeFontSize") || {}).value || 12);
const palettes = {
vscode_dark: {
codeBg: "#1e1e1e", codeFg: "#d4d4d4", kw: "#569cd6", str: "#ce9178", num: "#b5cea8", cmt: "#6a9955", fn: "#dcdcaa",
xlBg: "#0f172a", xlHdrBg: "#1e293b", xlGrid: "#334155", xlTxt: "#f8fafc", xlPos: "#34d399", xlNeg: "#fb7185"
},
github_light: {
codeBg: "#ffffff", codeFg: "#24292f", kw: "#cf222e", str: "#0a3069", num: "#0550ae", cmt: "#57606a", fn: "#8250df",
xlBg: "#ffffff", xlHdrBg: "#f1f5f9", xlGrid: "#cbd5e1", xlTxt: "#0f172a", xlPos: "#15803d", xlNeg: "#b91c1c"
},
solarized_dark: {
codeBg: "#002b36", codeFg: "#839496", kw: "#859900", str: "#2aa198", num: "#d33682", cmt: "#586e75", fn: "#268bd2",
xlBg: "#073642", xlHdrBg: "#002b36", xlGrid: "#586e75", xlTxt: "#eee8d5", xlPos: "#859900", xlNeg: "#dc322f"
},
matrix_term: {
codeBg: "#020604", codeFg: "#22c55e", kw: "#4ade80", str: "#86efac", num: "#bef264", cmt: "#15803d", fn: "#a7f3d0",
xlBg: "#020604", xlHdrBg: "#052e16", xlGrid: "#14532d", xlTxt: "#4ade80", xlPos: "#86efac", xlNeg: "#fde047"
}
};
const pal = palettes[theme] || palettes.vscode_dark;
const halfW = Math.floor(w / 2);
ctx.fillStyle = pal.codeBg;
ctx.fillRect(0, 0, halfW, h);
ctx.strokeStyle = pal.xlGrid;
ctx.strokeRect(0.5, 0.5, halfW - 1, h - 1);
const codeLines = [
{ c: pal.cmt, t: "// 1. Проверка чёткости глифов IDE: 0OIl1|! {}[]() => != ===" },
{ c: pal.kw, t: "export async function evaluateMonitorPanel(modelId = 2705) {" },
{ c: pal.codeFg, t: " const ppi = Math.hypot(3840, 2160) / 27.0; // 163.18 PPI" },
{ c: pal.str, t: " const subpixel = 'RGB-Stripe vs V-Stripe QD-OLED Gen 5';" },
{ c: pal.num, t: " const gtg80ms = 0.03, sdrNits = 250, hdrPeak = 1000;" },
{ c: pal.fn, t: " if (ppi >= 109 && gtg80ms <= 2.5) return { tier: 'S+' };" },
{ c: pal.cmt, t: " /* Кириллица + Латиница: Съешь же ещё этих мягких булок */" },
{ c: pal.codeFg, t: " return { id: modelId, subpixel, sdrNits, hdrPeak };" },
{ c: pal.kw, t: "}" }
];
const lineH = Math.max(18, fSize + 8);
codeLines.forEach((ln, idx) => {
const y = 26 + idx * lineH;
if (y > h - 10) return;
ctx.fillStyle = pal.cmt;
ctx.font = `${fSize - 1}px monospace`;
ctx.fillText(String(idx + 1).padStart(2, " "), 8, y);
ctx.fillStyle = ln.c;
ctx.font = `${fSize}px monospace`;
ctx.fillText(ln.t, 34, y);
});
ctx.fillStyle = pal.xlBg;
ctx.fillRect(halfW, 0, w - halfW, h);
const cols = ["A (Модель)", "B (Матрица)", "C (Гц)", "D (Цена ₽)", "E (Δ Выгода)"];
const colWidths = [135, 105, 62, 85, 85];
const rowsData = [
["Dahua E331AY", "27″ Fast IPS", "200 Гц", "16 990 ₽", "+12.4% Выгодно"],
["Titan G2783S", "27″ QD-OLED", "240 Гц", "23 990 ₽", "+28.0% Рекорд"],
["AOC U32G5D", "32″ Tandem", "180 Гц", "68 900 ₽", "DP 2.1 без DSC"],
["Acer XV270X P", "27″ 5K/QHD", "165/330", "74 900 ₽", "218 PPI Retina"],
["MSI 272QP X50", "27″ QD-OLED", "500 Гц", "76 900 ₽", "ClearMR 21000"],
["Boox Mira Pro", "25″ E-Ink", "60 Гц", "175 000 ₽", "0% ШИМ Бумага"],
["ИТОГО СРЕДНЕЕ", "2 705 мод.", "240 Гц", "34 500 ₽", "-4.2% к рынку"]
];
let cx = halfW + 6;
const rowH = 26;
ctx.fillStyle = pal.xlHdrBg;
ctx.fillRect(cx, 12, w - halfW - 12, rowH);
cols.forEach((cname, cIdx) => {
ctx.strokeStyle = pal.xlGrid;
ctx.strokeRect(cx + 0.5, 12.5, colWidths[cIdx], rowH);
ctx.fillStyle = pal.xlTxt;
ctx.font = `bold ${Math.min(12, fSize)}px sans-serif`;
ctx.fillText(cname, cx + 5, 12 + 17);
cx += colWidths[cIdx];
});
rowsData.forEach((rArr, rIdx) => {
let rx = halfW + 6;
const ry = 12 + (rIdx + 1) * rowH;
if (ry + rowH > h - 4) return;
rArr.forEach((cellVal, cIdx) => {
ctx.strokeStyle = pal.xlGrid;
ctx.strokeRect(rx + 0.5, ry + 0.5, colWidths[cIdx], rowH);
ctx.fillStyle = cIdx === 4 ? (cellVal.startsWith("-") ? pal.xlNeg : pal.xlPos) : pal.xlTxt;
ctx.font = `${Math.min(12, fSize)}px monospace`;
ctx.fillText(cellVal, rx + 5, ry + 17);
rx += colWidths[cIdx];
});
});
}
function matchColorBitDepthFilter(r, bitVal) {
if (!bitVal || bitVal === "all") return true;
const bp = (String(r.bit_pwm || "") + " " + String(r.srgb_audit || "") + " " + String(r.comm || "")).toLowerCase();
const isFrc = bp.includes("frc") || bp.includes("8+2") || bp.includes("6+2");
const has10 = bp.includes("10-bit") || bp.includes("10 бит") || bp.includes("10bit") || bp.includes("1.07");
const isOled = String(r.ptype || "").toUpperCase().includes("OLED");
if (bitVal === "true_10bit") {
return (has10 && !isFrc) || bp.includes("честные 10") || bp.includes("нативные 10") || bp.includes("true 10") || isOled;
}
if (bitVal === "any_10bit") {
return has10 || isOled;
}
if (bitVal === "pure_8bit") {
return !has10 && !isOled;
}
return true;
}
function renderTop10Awards2026Showcase() {
const box = document.getElementById("divTop10Awards2026Bar");
if (!box) return;
const nominations = [
{ title: "1. Лучший народный до 15 000 ₽", fn: r => r.is_ru && r.hand <= 15500 && (Number(r.max_hz) || 0) >= 180 },
{ title: "2. Лучший 27″ 2K QHD до 25 000 ₽", fn: r => r.cat === "2K" && r.hand <= 25500 && (Number(r.max_hz) || 0) >= 180 },
{ title: "3. Лучший Mini-LED HDR1000 до 38 000 ₽", fn: r => (Number(r.zones) || 0) >= 500 && (Number(r.zones) || 0) < 100000 && r.hand <= 38500 },
{ title: "4. Самый выгодный 27″ 240Hz QD-OLED", fn: r => String(r.ptype || "").includes("QD-OLED") && r.cat === "2K" && (Number(r.max_hz) || 0) >= 240 },
{ title: "5. Лучший Dual-Mode (4K ↔ FHD 320–520Hz)", fn: r => isNativeDualModeMonitor(r) },
{ title: "6. Лучший 34″ Ultrawide (21:9)", fn: r => Math.abs((Number(r.diag) || 0) - 34) <= 0.6 },
{ title: "7. Лучший 5K / HiDPI под Mac и Код", fn: r => r.cat === "5K8K" || String(r.res || "").includes("5120x2880") },
{ title: "8. Лучший 4K 120Hz+ для PS5 Pro / Xbox", fn: r => r.cat === "4K" && String(r.ports || "").toUpperCase().includes("HDMI 2.1") && (Number(r.hdr) || 0) >= 1000 },
{ title: "9. Эталон безопасности для чувствительных глаз", fn: r => computeEyeSafeScore(r).score >= 94 },
{ title: "10. Ультимативный OLED / DP 2.1 Флагман 2026", fn: r => String(r.ptype || "").includes("OLED") && hasDisplayPort21(r) && r.year >= 2026 }
];
const tierRank = { "S (Эталон / Флагман)": 6, "A+ (Выбор редакции / Лучший за свою цену)": 5, "A (Отличный выбор)": 4, "B (Хороший бюджетный вариант)": 3 };
const cards = nominations.map(nom => {
const candidates = DB.catalog.filter(nom.fn).sort((a, b) => {
const ta = tierRank[a.tier] || (String(a.tier).startsWith("S") ? 6 : 4);
const tb = tierRank[b.tier] || (String(b.tier).startsWith("S") ? 6 : 4);
if (tb !== ta) return tb - ta;
return (Number(a.hand) || 999999) - (Number(b.hand) || 999999);
});
const win = candidates[0] || DB.catalog[0];
return `<div class="bg-slate-900/95 border border-indigo-500/40 rounded-xl p-2.5 flex flex-col justify-between gap-1 text-[11px] text-white shadow-sm">
<div class="font-extrabold text-amber-300">${nom.title}</div>
<button type="button" data-award-mdl-id="${win.id}" class="btn-open-award-winner font-bold text-sky-300 hover:underline text-left truncate">${win.brand} — ${win.model}</button>
<div class="text-[10px] text-slate-300 truncate">${win.diag}″ ${win.res} • ${win.hz} Гц • ${win.ptype.split("(")[0].trim()}</div>
<div class="flex items-center justify-between pt-1 border-t border-slate-700/80">
<span class="font-extrabold text-emerald-300">${win.hand.toLocaleString("ru-RU")} ₽</span>
<span class="px-1.5 py-0.5 rounded bg-indigo-600/80 text-[10px] font-bold">${win.tier.split(" ")[0]}</span>
</div>
</div>`;
}).join("");
box.innerHTML = `<div class="winui-summary-strip p-3.5 rounded-xl space-y-2.5">
<div class="flex flex-wrap items-center justify-between gap-2">
<div>
<div class="text-xs md:text-sm font-extrabold text-amber-300">Золотая десятка 2026: ТОП-10 лучших мониторов базы по 10 ключевым номинациям</div>
<div class="text-[11px] text-slate-300">Автоматически рассчитывается в реальном времени по всем ${DB.catalog.length} моделям с учётом текущих курсов и пошлин (нажмите на победителя для открытия паспорта)</div>
</div>
<button type="button" id="btnCompareTop4Winners2026" class="px-3 py-1 rounded-lg bg-amber-400 hover:bg-amber-300 text-slate-950 font-extrabold text-[11px] transition">Сравнить 4 главных победителя</button>
</div>
<div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-2">${cards}</div>
</div>`;
box.querySelectorAll(".btn-open-award-winner").forEach(btn => {
btn.addEventListener("click", () => openModelModal(Number(btn.getAttribute("data-award-mdl-id"))));
});
const btnCmpWin = document.getElementById("btnCompareTop4Winners2026");
if (btnCmpWin) {
btnCmpWin.addEventListener("click", () => {
const btns = Array.from(box.querySelectorAll(".btn-open-award-winner")).slice(0, 4);
compareIds.clear();
btns.forEach(b => compareIds.add(Number(b.getAttribute("data-award-mdl-id"))));
updateCompareBadge();
switchTab("compare");
showToast("4 главных победителя номинаций 2026 года загружены в сравнение!");
});
}
}
let dscSwitchHistory = [];
let dscSwitchStartPerf = 0;
function triggerLabDscModeSwitchTest() {
const cnv = document.getElementById("cnvLabDscHandshakeTimer");
if (!cnv) return;
dscSwitchStartPerf = performance.now();
try {
if (!document.fullscreenElement) {
if (cnv.requestFullscreen) cnv.requestFullscreen();
} else {
if (document.exitFullscreen) document.exitFullscreen();
}
} catch(e) {}
}
function recordLabDscTransitionEvent(eventLabel) {
const now = performance.now();
const elapsedMs = dscSwitchStartPerf > 0 ? Math.max(12, Math.round(now - dscSwitchStartPerf)) : 65;
dscSwitchStartPerf = 0;
const verdict = elapsedMs <= 220
? "Мгновенно (Без DSC Black Screen)"
: (elapsedMs <= 1200 ? "Умеренная пауза скалера" : "Долгое гашение DSC Handshake");
dscSwitchHistory.push({
label: eventLabel,
ms: elapsedMs,
verdict
});
if (dscSwitchHistory.length > 7) dscSwitchHistory.shift();
drawLabDscHandshakeTimerCanvas();
}
function drawLabDscHandshakeTimerCanvas() {
const cnv = document.getElementById("cnvLabDscHandshakeTimer");
if (!cnv) return;
const ctx = cnv.getContext("2d");
const w = cnv.width, h = cnv.height;
ctx.fillStyle = "#070b14";
ctx.fillRect(0, 0, w, h);
const lastItem = dscSwitchHistory.length ? dscSwitchHistory[dscSwitchHistory.length - 1] : null;
ctx.fillStyle = "#0f172a";
ctx.fillRect(16, 16, 330, h - 32);
ctx.strokeStyle = "#334155";
ctx.lineWidth = 2;
ctx.strokeRect(16, 16, 330, h - 32);
ctx.fillStyle = "#94a3b8";
ctx.font = "bold 11px sans-serif";
ctx.fillText("ПОСЛЕДНИЙ ПЕРЕХОД ЭКРАНА:", 32, 44);
ctx.fillStyle = lastItem ? (lastItem.ms <= 220 ? "#34d399" : "#fbbf24") : "#38bdf8";
ctx.font = "bold 36px monospace";
ctx.fillText(lastItem ? `${lastItem.ms} мс` : "0.00 с", 32, 95);
ctx.fillStyle = "#e2e8f0";
ctx.font = "bold 11px sans-serif";
ctx.fillText(lastItem ? lastItem.verdict : "Нажмите кнопку теста или Alt+Tab", 32, 128);
ctx.fillStyle = "#64748b";
ctx.font = "10px sans-serif";
ctx.fillText("• Без DSC / DP 2.1: 40–180 мс", 32, 162);
ctx.fillText("• Со сжатием DSC 1.2a: 1500–4000 мс", 32, 180);
ctx.fillText("• Клик по холсту = вход/выход Fullscreen", 32, 198);
const rx = 364, rw = w - 380;
ctx.fillStyle = "#0f172a";
ctx.fillRect(rx, 16, rw, h - 32);
ctx.strokeStyle = "#334155";
ctx.strokeRect(rx, 16, rw, h - 32);
ctx.fillStyle = "#fde047";
ctx.font = "bold 11px sans-serif";
ctx.fillText("Журнал замеров пересинхронизации Fullscreen / Alt+Tab (последние 7 событий):", rx + 14, 38);
if (!dscSwitchHistory.length) {
ctx.fillStyle = "#64748b";
ctx.font = "11px sans-serif";
ctx.fillText("Нажмите «Тест перехода Fullscreen ↔ Оконный» или сверните/разверните браузер (Alt+Tab)...", rx + 14, 120);
} else {
dscSwitchHistory.forEach((item, idx) => {
const by = 52 + idx * 25;
const barW = Math.min(rw - 240, Math.max(18, Math.round((item.ms / 2500) * (rw - 240))));
ctx.fillStyle = item.ms <= 220 ? "#059669" : (item.ms <= 1200 ? "#d97706" : "#e11d48");
ctx.fillRect(rx + 14, by, barW, 18);
ctx.fillStyle = "#f8fafc";
ctx.font = "bold 10px monospace";
ctx.fillText(`#${idx + 1} ${item.label}: ${item.ms} мс (${item.verdict})`, rx + 22 + barW, by + 13);
});
}
}
function matchOsdControlTypeFilter(r, osdVal) {
if (!osdVal || osdVal === "all") return true;
const osd = (String(r.osd || "") + " " + String(r.scaler_fw || "") + " " + String(r.comm || "")).toLowerCase();
if (osdVal === "joystick_app") {
return osd.includes("джойстик") || osd.includes("g-menu") || osd.includes("displaywidget") || osd.includes("gaming intelligence") || osd.includes("control center") || osd.includes("display center") || osd.includes("ddc/ci");
}
if (osdVal === "remote_ir") {
return osd.includes("пульт") || osd.includes("remote") || osd.includes("tizen") || osd.includes("webos") || osd.includes("google tv");
}
if (osdVal === "hotkey_switch") {
return osd.includes("dual-mode") || osd.includes("dfr") || osd.includes("переключ") || Boolean(r.has_kvm) || osd.includes("kvm");
}
return true;
}
const CUSTOM_PRESETS_STORAGE_KEY = "mon_db_custom_presets_v62";
function loadSavedCustomFilterPresets() {
try {
const raw = localStorage.getItem(CUSTOM_PRESETS_STORAGE_KEY);
const parsed = raw ? JSON.parse(raw) : [null, null, null];
return Array.isArray(parsed) && parsed.length === 3 ? parsed : [null, null, null];
} catch(e) {
return [null, null, null];
}
}
function captureCurrentFilterSnapshot() {
const snap = {
q: (document.getElementById("fltSearch") || {}).value || "",
selects: {},
checks: {},
multi: {}
};
[
"fltCatMaxHand", "fltCatPanelGen", "fltCatLocalDimmingTier", "fltCatAspectRatio", "fltCatStorePlatform",
"fltCatDeskDepth", "fltCatPortCombo", "fltCatCoatingType", "fltCatEyeSpectrum", "fltCatPsuType",
"fltCatHeightErgo", "fltCatAudioType", "fltCatGtgSpeed", "fltCatReviewSource", "fltCatUsbCPdWatt",
"fltCatVesaMount", "fltCatPipPbpMode", "fltCatVideoBandwidth", "fltCatCurvatureType",
"fltCatDimmingNight", "fltCatConsoleReady", "fltCatArmWeightTier", "fltCatOsdControlType"
].forEach(sid => {
const el = document.getElementById(sid);
if (el && el.value && el.value !== "all" && el.value !== "500000") {
snap.selects[sid] = el.value;
}
});
[
"chkCatOnlyRu", "chkCatRetailPixelCheck", "chkCatBestBudget25k", "chkCatOnly2026", "chkCatHdr1000Plus",
"chkCatOnlyDjun", "chkCatOnlyFav", "chkCatOnlyBfiStrobe", "chkCatSilentFanless", "chkCatWideGamutPrint",
"chkCatBrightRoomAntiGlare", "chkCatExtremeHz360Plus", "chkCatMacHidpiRetina", "chkCatNoTierE",
"chkCatWithNotes", "chkCatEyeSafe", "chkCatCreator", "chkCatConsole", "chkCatWhiteBody",
"chkCatCoding", "chkCatMacReady", "chkCatGoodSpeakers", "chkCatWebcamMic", "chkCatNativeDualMode",
"chkCatHideCnDuplicates", "chkCatFlatBase", "chkCatNoLottery", "chkCatDirectStore", "chkCatNightDark",
"chkCatDp21", "chkCatCompactPortable", "chkCatUltraEyeCare", "chkCatLinuxReady", "chkCatDp21Uhbr20",
"chkCatDaisyChain", "chkCatTrue10BitOrSensor", "chkCatInternalPsu", "chkCatExternalPsuBrick"
].forEach(cid => {
const el = document.getElementById(cid);
if (el && el.checked) snap.checks[cid] = true;
});
if (typeof catalogMultiState === "object" && catalogMultiState) {
Object.keys(catalogMultiState).forEach(k => {
if (catalogMultiState[k] && catalogMultiState[k].size > 0) {
snap.multi[k] = Array.from(catalogMultiState[k]);
}
});
}
const summaryParts = [];
if (snap.q) summaryParts.push(`«${snap.q}»`);
Object.values(snap.multi).forEach(arr => summaryParts.push(arr.join(",")));
if (snap.selects.fltCatMaxHand) summaryParts.push(`≤${Math.round(Number(snap.selects.fltCatMaxHand)/1000)}к₽`);
if (snap.checks.chkCatOnlyRu) summaryParts.push("РФ");
if (snap.checks.chkCatHdr1000Plus) summaryParts.push("HDR1000+");
const count = Array.isArray(window._lastFilteredCatalog) ? window._lastFilteredCatalog.length : 0;
snap.title = (summaryParts.slice(0, 3).join(" • ") || "Своя выборка") + ` (${count} мод.)`;
return snap;
}
function applySavedFilterSnapshot(snap) {
if (!snap) return;
const resetBtn = document.getElementById("btnResetFilters");
if (resetBtn) resetBtn.click();
const sEl = document.getElementById("fltSearch");
if (sEl) sEl.value = snap.q || "";
Object.entries(snap.selects || {}).forEach(([sid, val]) => {
const el = document.getElementById(sid);
if (el) el.value = val;
});
Object.keys(snap.checks || {}).forEach(cid => {
const el = document.getElementById(cid);
if (el) el.checked = true;
});
Object.entries(snap.multi || {}).forEach(([k, arr]) => {
if (catalogMultiState && catalogMultiState[k] && Array.isArray(arr)) {
arr.forEach(v => catalogMultiState[k].add(v));
document.querySelectorAll(`.ms-container[data-ms="${k}"] .ms-chk`).forEach(c => {
if (arr.includes(c.value)) c.checked = true;
});
}
});
if (typeof updateMultiSelectSummaryLabels === "function") updateMultiSelectSummaryLabels();
renderCatalog();
}
function renderCustomFilterPresetsBar() {
const bar = document.getElementById("divCustomFilterPresetsBar");
if (!bar) return;
const slots = loadSavedCustomFilterPresets();
const slotsHtml = [0, 1, 2].map(idx => {
const item = slots[idx];
if (!item) {
return `<button type="button" data-save-preset-slot="${idx}" class="btn-save-custom-preset px-2.5 py-0.5 rounded-lg bg-white dark:bg-slate-900 hover:bg-indigo-50 text-slate-700 dark:text-slate-200 border border-dashed border-slate-400 font-semibold text-[11px] transition" title="Сохранить текущую комбинацию фильтров в Слот №${idx + 1}">Сохранить пресет №${idx + 1}</button>`;
}
return `<div class="inline-flex items-center rounded-lg overflow-hidden border border-indigo-400 shadow-sm">` +
`<button type="button" data-apply-preset-slot="${idx}" class="btn-apply-custom-preset bg-indigo-600 hover:bg-indigo-500 text-white font-extrabold px-2.5 py-0.5 text-[11px] transition" title="Применить сохранённый пресет №${idx + 1}">№${idx + 1}: ${item.title}</button>` +
`<button type="button" data-clear-preset-slot="${idx}" class="btn-clear-custom-preset bg-indigo-800 hover:bg-rose-600 text-indigo-200 hover:text-white font-bold px-1.5 py-0.5 text-[11px] transition" title="Удалить пресет №${idx + 1}">✕</button>` +
`</div>`;
}).join("");
bar.innerHTML =
`<div class="flex flex-wrap items-center gap-1.5">` +
`<span class="font-extrabold text-slate-700 dark:text-slate-300">Мои пресеты фильтров:</span>` +
slotsHtml +
`</div>` +
`<span class="text-[11px] text-slate-500 dark:text-slate-400 hidden md:inline">Сохраняются в браузере (localStorage) для быстрого вызова в 1 клик</span>`;
bar.querySelectorAll(".btn-save-custom-preset").forEach(btn => {
btn.addEventListener("click", () => {
const idx = Number(btn.getAttribute("data-save-preset-slot"));
const currentSlots = loadSavedCustomFilterPresets();
currentSlots[idx] = captureCurrentFilterSnapshot();
try { localStorage.setItem(CUSTOM_PRESETS_STORAGE_KEY, JSON.stringify(currentSlots)); } catch(e) {}
renderCustomFilterPresetsBar();
showToast(`Текущая выборка сохранена в Пресет №${idx + 1}: «${currentSlots[idx].title}»!`);
});
});
bar.querySelectorAll(".btn-apply-custom-preset").forEach(btn => {
btn.addEventListener("click", () => {
const idx = Number(btn.getAttribute("data-apply-preset-slot"));
const currentSlots = loadSavedCustomFilterPresets();
if (currentSlots[idx]) {
applySavedFilterSnapshot(currentSlots[idx]);
showToast(`Применён ваш Пресет №${idx + 1}: «${currentSlots[idx].title}»`);
}
});
});
bar.querySelectorAll(".btn-clear-custom-preset").forEach(btn => {
btn.addEventListener("click", () => {
const idx = Number(btn.getAttribute("data-clear-preset-slot"));
const currentSlots = loadSavedCustomFilterPresets();
currentSlots[idx] = null;
try { localStorage.setItem(CUSTOM_PRESETS_STORAGE_KEY, JSON.stringify(currentSlots)); } catch(e) {}
renderCustomFilterPresetsBar();
showToast(`Пресет №${idx + 1} очищен`);
});
});
}
function drawLabCornerConvergenceCanvas() {}
function estimatePanelOnlyWeightKg(r) {
const ergo = String(r.ergo || "") + " " + String(r.comm || "");
const mExplicit = ergo.match(/(\d+[\.,]\d+)\s*кг/i);
if (mExplicit) {
const val = parseFloat(mExplicit[1].replace(",", "."));
if (val > 0.4 && val < 20) return val;
}
const d = Number(r.diag) || 27;
if (d <= 19) return 1.1;
if (d <= 25) return 3.2;
if (d <= 27.5) return (Number(r.zones) || 0) >= 500 && (Number(r.zones) || 0) < 100000 ? 5.1 : 4.2;
if (d <= 32.5) return (Number(r.zones) || 0) >= 500 && (Number(r.zones) || 0) < 100000 ? 6.8 : 5.8;
if (d <= 35) return 6.9;
if (d <= 40) return 8.4;
return 11.2;
}
function matchArmWeightTierFilter(r, tierVal) {
if (!tierVal || tierVal === "all") return true;
const wKg = estimatePanelOnlyWeightKg(r);
if (tierVal === "light_45") return wKg <= 4.5;
if (tierVal === "std_nb_f80") return wKg >= 2.0 && wKg <= 7.5;
if (tierVal === "heavy_f100a") return wKg > 6.5 || (Number(r.diag) || 27) >= 34;
return true;
}
function isExternalPsuBrickMonitor(r) {
return !isInternalPsuMonitor(r);
}
function compareCohortTop3Models() {
const list = Array.isArray(window._lastFilteredCatalog) ? window._lastFilteredCatalog : [];
if (!list.length) return;
const tierRank = { "S (Эталон / Флагман)": 6, "A+ (Выбор редакции / Лучший за свою цену)": 5, "A (Отличный выбор)": 4, "B (Хороший бюджетный вариант)": 3, "C (Компромиссный)": 2, "E (Опасно к покупке / Мусор)": 0 };
const sorted = [...list].sort((a, b) => {
const ta = tierRank[a.tier] !== undefined ? tierRank[a.tier] : (String(a.tier).startsWith("S") ? 6 : (String(a.tier).startsWith("A+") ? 5 : (String(a.tier).startsWith("A") ? 4 : 2)));
const tb = tierRank[b.tier] !== undefined ? tierRank[b.tier] : (String(b.tier).startsWith("S") ? 6 : (String(b.tier).startsWith("A+") ? 5 : (String(b.tier).startsWith("A") ? 4 : 2)));
if (tb !== ta) return tb - ta;
return (Number(a.hand) || 999999) - (Number(b.hand) || 999999);
});
const picks = sorted.slice(0, 4);
compareIds.clear();
picks.forEach(p => compareIds.add(p.id));
updateCompareBadge();
switchTab("compare");
showToast(`В сравнение загружены Топ-${picks.length} модели из вашей выборки!`);
}
let mousePollTimestamps = [];
let mousePollIntervalsMs = [];
let mousePollCurrentHz = 0;
let mousePollPeakHz = 0;
let mousePollJitterMs = 0;
let mousePollTrail = [];
function resetLabMousePollingStats() {
mousePollTimestamps = [];
mousePollIntervalsMs = [];
mousePollCurrentHz = 0;
mousePollPeakHz = 0;
mousePollJitterMs = 0;
mousePollTrail = [];
drawLabMousePollingSyncCanvas();
}
function handleLabMousePollingMove(e) {
const cnv = document.getElementById("cnvLabMousePollingSync");
if (!cnv) return;
const rect = cnv.getBoundingClientRect();
const events = (typeof e.getCoalescedEvents === "function") ? e.getCoalescedEvents() : [e];
const nowPerf = performance.now();
events.forEach(ev => {
const ts = ev.timeStamp && ev.timeStamp > 0 ? ev.timeStamp : nowPerf;
if (mousePollTimestamps.length > 0) {
const dt = ts - mousePollTimestamps[mousePollTimestamps.length - 1];
if (dt > 0.08 && dt < 50) {
mousePollIntervalsMs.push(dt);
if (mousePollIntervalsMs.length > 140) mousePollIntervalsMs.shift();
}
}
mousePollTimestamps.push(ts);
if (mousePollTimestamps.length > 240) mousePollTimestamps.shift();
const cx = (ev.clientX - rect.left) * (cnv.width / Math.max(1, rect.width));
const cy = (ev.clientY - rect.top) * (cnv.height / Math.max(1, rect.height));
mousePollTrail.push({ x: cx, y: cy });
if (mousePollTrail.length > 60) mousePollTrail.shift();
});
if (mousePollIntervalsMs.length >= 6) {
const recent = mousePollIntervalsMs.slice(-40);
const avgDt = recent.reduce((a, b) => a + b, 0) / recent.length;
mousePollCurrentHz = Math.round(1000 / Math.max(0.12, avgDt));
if (mousePollCurrentHz > mousePollPeakHz) mousePollPeakHz = mousePollCurrentHz;
const mean = avgDt;
const variance = recent.reduce((acc, v) => acc + Math.pow(v - mean, 2), 0) / recent.length;
mousePollJitterMs = +(Math.sqrt(variance)).toFixed(2);
}
drawLabMousePollingSyncCanvas();
}
function drawLabMousePollingSyncCanvas() {
const cnv = document.getElementById("cnvLabMousePollingSync");
if (!cnv) return;
const ctx = cnv.getContext("2d");
const w = cnv.width, h = cnv.height;
ctx.fillStyle = "#060a14";
ctx.fillRect(0, 0, w, h);
const ax = 155, ay = 135, ar = 92;
ctx.beginPath();
ctx.arc(ax, ay, ar, 0, Math.PI * 2);
ctx.fillStyle = "#0f172a";
ctx.fill();
ctx.strokeStyle = "#334155";
ctx.lineWidth = 2;
ctx.stroke();
if (mousePollTrail.length > 1) {
for (let i = 0; i < mousePollTrail.length; i++) {
const pt = mousePollTrail[i];
ctx.beginPath();
ctx.arc(pt.x, pt.y, 2.5, 0, Math.PI * 2);
ctx.fillStyle = i === mousePollTrail.length - 1 ? "#fde047" : "#38bdf8";
ctx.fill();
}
} else {
ctx.fillStyle = "#64748b";
ctx.font = "bold 11px sans-serif";
ctx.fillText("Вращайте мышь здесь ↻", ax - 64, ay + 4);
}
ctx.fillStyle = "#1e293b";
ctx.fillRect(280, 12, 660, 44);
ctx.strokeStyle = "#475569";
ctx.strokeRect(280, 12, 660, 44);
ctx.fillStyle = "#38bdf8";
ctx.font = "bold 14px monospace";
ctx.fillText(`Текущая: ${mousePollCurrentHz} Гц`, 294, 39);
ctx.fillStyle = "#34d399";
ctx.fillText(`Пик: ${mousePollPeakHz} Гц`, 465, 39);
ctx.fillStyle = "#fbbf24";
ctx.fillText(`Джиттер Δt: ±${mousePollJitterMs} мс`, 605, 39);
const syncVerdict = mousePollPeakHz >= 900
? "Отлично (1000+ Гц — подходит для 240–540 Гц)"
: (mousePollPeakHz >= 450
? "500 Гц (Норма до 180 Гц)"
: (mousePollPeakHz > 0 ? "125–250 Гц (Офисная/BT — рывки на 240+ Гц!)" : "Ожидание движения мыши..."));
ctx.fillStyle = "#f8fafc";
ctx.font = "bold 11px sans-serif";
ctx.fillText(syncVerdict, 24, 24);
const gx = 280, gy = 68, gw = 660, gh = 166;
ctx.fillStyle = "#0f172a";
ctx.fillRect(gx, gy, gw, gh);
ctx.strokeStyle = "#334155";
ctx.strokeRect(gx, gy, gw, gh);
const refLines = [
{ ms: 1.0, label: "1.0 мс (1000 Гц)", col: "#10b981" },
{ ms: 2.0, label: "2.0 мс (500 Гц)", col: "#38bdf8" },
{ ms: 4.0, label: "4.0 мс (250 Гц)", col: "#f59e0b" },
{ ms: 8.0, label: "8.0 мс (125 Гц BT)", col: "#f43f5e" }
];
refLines.forEach(rl => {
const y = gy + gh - Math.min(gh - 12, (rl.ms / 10.0) * (gh - 20)) - 6;
ctx.strokeStyle = "rgba(148, 163, 184, 0.2)";
ctx.beginPath();
ctx.moveTo(gx, y);
ctx.lineTo(gx + gw, y);
ctx.stroke();
ctx.fillStyle = rl.col;
ctx.font = "9px monospace";
ctx.fillText(rl.label, gx + gw - 110, y - 3);
});
if (mousePollIntervalsMs.length > 1) {
ctx.beginPath();
const stepX = (gw - 120) / Math.max(1, mousePollIntervalsMs.length - 1);
mousePollIntervalsMs.forEach((dt, idx) => {
const x = gx + 10 + idx * stepX;
const y = gy + gh - Math.min(gh - 12, (dt / 10.0) * (gh - 20)) - 6;
if (idx === 0) ctx.moveTo(x, y);
else ctx.lineTo(x, y);
});
ctx.strokeStyle = "#38bdf8";
ctx.lineWidth = 2;
ctx.stroke();
}
}
const MULTI_MON_SPECS = {
"27_16_9_2560_1440": { diag: 27.0, wCm: 59.8, hCm: 33.6, pxW: 2560, pxH: 1440, ppi: 109, label: "27″ QHD (16:9)" },
"27_16_9_3840_2160": { diag: 27.0, wCm: 59.8, hCm: 33.6, pxW: 3840, pxH: 2160, ppi: 163, label: "27″ 4K (16:9)" },
"31.5_16_9_3840_2160": { diag: 31.5, wCm: 69.7, hCm: 39.2, pxW: 3840, pxH: 2160, ppi: 140, label: "31.5″ 4K (16:9)" },
"34_21_9_3440_1440": { diag: 34.0, wCm: 79.7, hCm: 33.4, pxW: 3440, pxH: 1440, ppi: 110, label: "34″ UWQHD (21:9)" },
"24.5_16_9_1920_1080": { diag: 24.5, wCm: 54.3, hCm: 30.5, pxW: 1920, pxH: 1080, ppi: 90, label: "24.5″ FHD (16:9)" },
"49_32_9_5120_1440": { diag: 49.0, wCm: 119.5, hCm: 33.6, pxW: 5120, pxH: 1440, ppi: 109, label: "49″ DQHD (32:9)" },
"16_16_10_2560_1600_P": { diag: 16.0, wCm: 21.5, hCm: 34.5, pxW: 1600, pxH: 2560, ppi: 189, label: "16″ 2.5K (Pivot 90°)" },
"23.8_16_9_1920_1080_P": { diag: 23.8, wCm: 29.6, hCm: 52.7, pxW: 1080, pxH: 1920, ppi: 93, label: "23.8″ FHD (Pivot 90°)" },
"27_16_9_2560_1440_L": { diag: 27.0, wCm: 59.8, hCm: 33.6, pxW: 2560, pxH: 1440, ppi: 109, label: "27″ QHD (Горизонт.)" },
"27_16_9_2560_1440_P": { diag: 27.0, wCm: 33.6, hCm: 59.8, pxW: 1440, pxH: 2560, ppi: 109, label: "27″ QHD (Pivot 90°)" },
"24_16_10_1920_1200_P": { diag: 24.0, wCm: 32.3, hCm: 51.7, pxW: 1200, pxH: 1920, ppi: 94, label: "24″ 16:10 (Pivot 90°)" },
"31.5_16_9_3840_2160_L": { diag: 31.5, wCm: 69.7, hCm: 39.2, pxW: 3840, pxH: 2160, ppi: 140, label: "31.5″ 4K (Горизонт.)" }
};
function renderMultiMonitorSetupPlanner() {
const cnv = document.getElementById("cnvMultiMonitorSetup");
const vBox = document.getElementById("divMultiMonitorVerdict");
if (!cnv || !vBox) return;
const mainKey = (document.getElementById("selMultiMonMain") || {}).value || "27_16_9_2560_1440";
const sideKey = (document.getElementById("selMultiMonSide") || {}).value || "16_16_10_2560_1600_P";
const cnt = Number((document.getElementById("selMultiMonCount") || {}).value || 2);
const deskW = Number((document.getElementById("selMultiMonDeskWidth") || {}).value || 140);
const mSpec = MULTI_MON_SPECS[mainKey] || MULTI_MON_SPECS["27_16_9_2560_1440"];
const sSpec = MULTI_MON_SPECS[sideKey] || MULTI_MON_SPECS["16_16_10_2560_1600_P"];
const sideCount = cnt === 3 ? 2 : 1;
const rawTotalWidthCm = +(mSpec.wCm + sideCount * sSpec.wCm).toFixed(1);
const angledWidthCm = +((mSpec.wCm + sideCount * sSpec.wCm * 0.94)).toFixed(1);
const heightDiffMm = Math.round(Math.abs(mSpec.hCm - sSpec.hCm) * 10);
const ppiDiff = Math.abs(mSpec.ppi - sSpec.ppi);
const fitsDesk = angledWidthCm <= deskW;
const heightMatchBadge = heightDiffMm <= 15
? `<span class="px-2 py-0.5 rounded bg-emerald-100 text-emerald-900 font-extrabold text-[11px]">Идеальное совпадение высоты (разница всего ${heightDiffMm} мм)</span>`
: `<span class="px-2 py-0.5 rounded bg-amber-100 text-amber-900 font-bold text-[11px]">Разница высоты рамок: ${(heightDiffMm / 10).toFixed(1)} см (${sSpec.hCm} vs ${mSpec.hCm} см)</span>`;
const deskBadge = fitsDesk
? `<span class="px-2 py-0.5 rounded bg-emerald-100 text-emerald-900 font-extrabold text-[11px]">Помещается на стол ${deskW} см (с изгибом ~${angledWidthCm} см, запас ${(deskW - angledWidthCm).toFixed(1)} см)</span>`
: `<span class="px-2 py-0.5 rounded bg-rose-100 text-rose-900 font-extrabold text-[11px]">Шире столешницы ${deskW} см (~${angledWidthCm} см — края выступят на ${(angledWidthCm - deskW).toFixed(1)} см)</span>`;
vBox.innerHTML = `
<div class="flex flex-wrap items-center gap-1.5">${heightMatchBadge} ${deskBadge}</div>
<div class="text-[11px] text-slate-700 dark:text-slate-200">
• <strong>Суммарная ширина сетапа:</strong> по прямой <strong>${rawTotalWidthCm} см</strong> (с разворотом боковых к глазам 15°: <strong>~${angledWidthCm} см</strong>). Высота основного: <strong>${mSpec.hCm} см</strong>, бокового: <strong>${sSpec.hCm} см</strong>.
</div>
<div class="text-[11px] text-slate-700 dark:text-slate-200">
• <strong>Плотность пикселей (PPI) и переход курсора:</strong> основной <strong>${mSpec.ppi} PPI</strong> vs боковой <strong>${sSpec.ppi} PPI</strong> (${ppiDiff <= 6 ? "одинаковый масштаб 100% без ступеньки курсора" : `разница ${ppiDiff} PPI — в Windows 11 включите "Выравнивание перемещения курсора между экранами"`}).
</div>
<div class="text-[11px] text-indigo-800 dark:text-indigo-300 font-semibold">
<strong>Рекомендуемый кронштейн:</strong> ${cnt === 3 ? "Усиленный тройной кронштейн или связка сдвоенного газлифта NB F160 (2–9 кг × 2) + одиночного NB F80." : "Сдвоенный настольный газлифт North Bayou NB F160 / ONKRON G160 (до 2×9 кг, VESA 75/100)."}
</div>
`;
const ctx = cnv.getContext("2d");
const w = cnv.width, h = cnv.height;
ctx.fillStyle = "#090d16";
ctx.fillRect(0, 0, w, h);
const scale = 2.6; // 1 cm = 2.6 px
const deskPx = Math.min(w - 20, deskW * scale);
const deskX = Math.floor((w - deskPx) / 2);
ctx.fillStyle = "#334155";
ctx.fillRect(deskX, h - 22, deskPx, 8);
ctx.fillStyle = "#94a3b8";
ctx.font = "bold 10px sans-serif";
ctx.fillText(`Столешница: ${deskW} см`, deskX + 6, h - 26);
const screens = cnt === 3 ? [sSpec, mSpec, sSpec] : [mSpec, sSpec];
const totalPxW = screens.reduce((acc, s) => acc + s.wCm * scale, 0) + (screens.length - 1) * 4;
let curX = Math.floor((w - totalPxW) / 2);
const centerLineY = Math.floor((h - 26) / 2) + 4;
screens.forEach((sc, idx) => {
const sw = Math.round(sc.wCm * scale);
const sh = Math.round(sc.hCm * scale * 0.72);
const sy = Math.round(centerLineY - sh / 2);
const isMain = (cnt === 3 && idx === 1) || (cnt === 2 && idx === 0);
ctx.fillStyle = isMain ? "#1e1b4b" : "#0f172a";
ctx.fillRect(curX, sy, sw, sh);
ctx.strokeStyle = isMain ? "#38bdf8" : "#a855f7";
ctx.lineWidth = 2;
ctx.strokeRect(curX, sy, sw, sh);
ctx.fillStyle = isMain ? "#bae6fd" : "#e9d5ff";
ctx.font = "bold 9px sans-serif";
ctx.fillText(sc.label, curX + 4, sy + 13);
ctx.fillStyle = "#cbd5e1";
ctx.font = "9px monospace";
ctx.fillText(`${sc.wCm}×${sc.hCm}см`, curX + 4, sy + sh - 5);
curX += sw + 4;
});
}
let labAudioCtx = null;
let labAudioOsc = null;
let labAudioGain = null;
let labAudioAnimId = null;
let labAudioActiveMode = "idle";
function stopLabAudioTone() {
if (labAudioOsc) {
try { labAudioOsc.stop(); labAudioOsc.disconnect(); } catch(e) {}
labAudioOsc = null;
}
if (labAudioAnimId) {
cancelAnimationFrame(labAudioAnimId);
labAudioAnimId = null;
}
labAudioActiveMode = "idle";
drawLabAudioStereoDacCanvas();
}
function playLabAudioTone(mode) {
stopLabAudioTone();
try {
const AudioCtx = window.AudioContext || window.webkitAudioContext;
if (!AudioCtx) {
showToast("Браузер не поддерживает Web Audio API");
return;
}
if (!labAudioCtx) labAudioCtx = new AudioCtx();
if (labAudioCtx.state === "suspended") labAudioCtx.resume();
const osc = labAudioCtx.createOscillator();
const gain = labAudioCtx.createGain();
const panner = labAudioCtx.createStereoPanner ? labAudioCtx.createStereoPanner() : null;
let freq = 440;
let panVal = 0;
if (mode === "left") { freq = 440; panVal = -1; }
else if (mode === "right") { freq = 440; panVal = 1; }
else if (mode === "center") { freq = 528; panVal = 0; }
else if (mode === "bass_rattle") { freq = 120; panVal = 0; }
else if (mode === "dac_1khz") { freq = 1000; panVal = 0; }
osc.type = "sine";
osc.frequency.setValueAtTime(freq, labAudioCtx.currentTime);
gain.gain.setValueAtTime(0.18, labAudioCtx.currentTime);
if (panner) {
panner.pan.setValueAtTime(panVal, labAudioCtx.currentTime);
osc.connect(gain);
gain.connect(panner);
panner.connect(labAudioCtx.destination);
} else {
osc.connect(gain);
gain.connect(labAudioCtx.destination);
}
osc.start();
labAudioOsc = osc;
labAudioGain = gain;
labAudioActiveMode = mode;
const animateWave = () => {
drawLabAudioStereoDacCanvas();
if (labAudioActiveMode !== "idle") {
labAudioAnimId = requestAnimationFrame(animateWave);
}
};
animateWave();
} catch(e) {
showToast("Ошибка запуска генератора WebAudio");
}
}
function drawLabAudioStereoDacCanvas() {
const cnv = document.getElementById("cnvLabAudioStereoDac");
if (!cnv) return;
const ctx = cnv.getContext("2d");
const w = cnv.width, h = cnv.height;
ctx.fillStyle = "#080d1a";
ctx.fillRect(0, 0, w, h);
const lActive = labAudioActiveMode === "left" || labAudioActiveMode === "center" || labAudioActiveMode === "bass_rattle" || labAudioActiveMode === "dac_1khz";
const rActive = labAudioActiveMode === "right" || labAudioActiveMode === "center" || labAudioActiveMode === "bass_rattle" || labAudioActiveMode === "dac_1khz";
ctx.fillStyle = lActive ? "rgba(14, 165, 233, 0.22)" : "#111827";
ctx.fillRect(24, 42, 180, 165);
ctx.strokeStyle = lActive ? "#38bdf8" : "#334155";
ctx.lineWidth = 2;
ctx.strokeRect(24, 42, 180, 165);
ctx.fillStyle = lActive ? "#7dd3fc" : "#64748b";
ctx.font = "bold 13px sans-serif";
ctx.fillText("ЛЕВЫЙ КАНАЛ (L)", 42, 72);
ctx.font = "11px sans-serif";
ctx.fillText(lActive ? "Сигнал: АКТИВЕН" : "Ожидание", 52, 130);
ctx.fillStyle = rActive ? "rgba(99, 102, 241, 0.22)" : "#111827";
ctx.fillRect(w - 204, 42, 180, 165);
ctx.strokeStyle = rActive ? "#818cf8" : "#334155";
ctx.lineWidth = 2;
ctx.strokeRect(w - 204, 42, 180, 165);
ctx.fillStyle = rActive ? "#a5b4fc" : "#64748b";
ctx.font = "bold 13px sans-serif";
ctx.fillText("ПРАВЫЙ КАНАЛ (R) ", w - 188, 72);
ctx.font = "11px sans-serif";
ctx.fillText(rActive ? "Сигнал: АКТИВЕН" : "Ожидание", w - 170, 130);
const wx0 = 224, ww = w - 448, wyMid = 125;
ctx.fillStyle = "#0f172a";
ctx.fillRect(wx0, 42, ww, 165);
ctx.strokeStyle = "#334155";
ctx.strokeRect(wx0, 42, ww, 165);
ctx.beginPath();
const tNow = performance.now() * 0.008;
const freqMult = labAudioActiveMode === "bass_rattle" ? 0.03 : (labAudioActiveMode === "dac_1khz" ? 0.14 : 0.07);
const amp = labAudioActiveMode === "idle" ? 2 : 48;
for (let x = 0; x <= ww; x += 3) {
const y = wyMid + Math.sin(x * freqMult - tNow) * amp;
if (x === 0) ctx.moveTo(wx0 + x, y);
else ctx.lineTo(wx0 + x, y);
}
ctx.strokeStyle = labAudioActiveMode === "idle" ? "#475569" : "#34d399";
ctx.lineWidth = 2.5;
ctx.stroke();
const statusLabels = {
idle: "Генератор остановлен — нажмите любую кнопку выше для проверки колонок L/R или 3.5 мм выхода",
left: "Тест ЛЕВОГО динамика (440 Гц): звук должен идти строго с левой стороны монитора",
right: "Тест ПРАВОГО динамика (440 Гц): звук должен идти строго с правой стороны монитора",
center: "Тест ЦЕНТРАЛЬНОЙ стереопанорамы (528 Гц L+R): звук должен ощущаться ровно по центру экрана",
bass_rattle: "Стресс-тест на резонанс и дребезг пластика корпуса (120 Гц): корпус не должен дребезжать на громкости 70–80%",
dac_1khz: "Эталонный тон 1000 Гц для проверки 3.5 мм ЦАП монитора: звук в наушниках должен быть чистым без треска и фона"
};
ctx.fillStyle = "#fde047";
ctx.font = "bold 11px sans-serif";
ctx.fillText(statusLabels[labAudioActiveMode] || statusLabels.idle, 24, 24);
}
function copyRowBriefCard(id) {
const r = DB.catalog.find(x => x.id === Number(id));
if (!r) return;
const storeUrl = (r.stores && r.stores.length && r.stores[0].url) ? r.stores[0].url : (r.rev_url || "");
const lines = [
`${r.brand} — ${r.model} [${r.tier}]`,
`• Экран: ${r.diag}″ ${r.res} • ${r.hz} Гц (${r.gtg80} мс GtG) • ${r.ptype} (${r.pmodel}) • HDR ${r.hdr} нит`,
`• Цена на руки: ${r.hand.toLocaleString("ru-RU")} ₽ ($${r.usd} / ¥${r.cny}) | Назначение: ${r.use}` + (storeUrl ? `\n• Ссылка: ${storeUrl}` : "")
];
const text = lines.join("\n");
if (navigator.clipboard && navigator.clipboard.writeText) {
navigator.clipboard.writeText(text).then(() => {
showToast(`Краткая сводка «${r.brand} ${r.model}» скопирована в буфер обмена!`);
}).catch(() => {
showToast(`Скопировано: ${r.brand} ${r.model}`);
});
} else {
showToast(`Скопировано: ${r.brand} ${r.model}`);
}
}
function renderActiveFilterPillsBar() {
const bar = document.getElementById("divActiveFilterPillsBar");
if (!bar) return;
const pills = [];
if (onlySelectedCompareOrFav) {
pills.push({
type: "selected_only",
key: "onlySelectedCompareOrFav",
val: "",
label: "Только выбранные (Сравнение / Избранное)"
});
}
if (activeDirectCompetitorBaseId) {
const refM = DB.catalog.find(x => x.id === activeDirectCompetitorBaseId);
if (refM) {
pills.push({
type: "competitors",
key: "activeDirectCompetitorBaseId",
val: "",
label: `Прямые аналоги: ${refM.brand} ${refM.model} (±20%)`
});
}
}
const searchEl = document.getElementById("fltSearch");
if (searchEl && searchEl.value.trim()) {
pills.push({
type: "search",
key: "fltSearch",
val: "",
label: `Поиск: «${searchEl.value.trim()}»`
});
}
const multiLabels = {
brand: "Бренд",
res: "Разрешение",
panel: "Матрица",
diag: "Диагональ",
hz: "Частота",
tier: "Тир"
};
if (typeof catalogMultiState === "object" && catalogMultiState) {
Object.keys(multiLabels).forEach(mKey => {
const setObj = catalogMultiState[mKey];
if (setObj && setObj.size > 0) {
setObj.forEach(v => {
pills.push({
type: "multi",
key: mKey,
val: String(v),
label: `${multiLabels[mKey]}: ${v}`
});
});
}
});
}
const selectFilterIds = [
"fltCatMaxHand", "fltCatPanelGen", "fltCatLocalDimmingTier", "fltCatAspectRatio", "fltCatStorePlatform",
"fltCatDeskDepth", "fltCatPortCombo", "fltCatCoatingType", "fltCatEyeSpectrum", "fltCatPsuType",
"fltCatHeightErgo", "fltCatAudioType", "fltCatGtgSpeed", "fltCatReviewSource", "fltCatUsbCPdWatt",
"fltCatVesaMount", "fltCatPipPbpMode", "fltCatVideoBandwidth", "fltCatCurvatureType",
"fltCatDimmingNight", "fltCatConsoleReady", "fltCatArmWeightTier", "fltCatOsdControlType", "fltCatColorBitDepth", "fltCatEmitterType", "fltCatStandBaseShape", "fltCatBundledCable", "fltCatSimRigTier", "fltCatSmartAutonomous", "fltCatPortOrientation", "fltCatDirectLinkType", "fltCatWarrantyTier", "fltCatChassisColor", "fltCatOsdSoftware"
];
selectFilterIds.forEach(sId => {
const el = document.getElementById(sId);
if (el && el.value && el.value !== "all") {
const optText = (el.options && el.selectedIndex >= 0) ? el.options[el.selectedIndex].text : el.value;
pills.push({
type: "select",
key: sId,
val: "all",
label: optText.replace(/^Все\s+/i, "")
});
}
});
const checkboxFilterIds = [
"chkCatOnlyRu", "chkCatRetailPixelCheck", "chkCatBestBudget25k", "chkCatOnly2026", "chkCatHdr1000Plus",
"chkCatOnlyDjun", "chkCatOnlyFav", "chkCatOnlyBfiStrobe", "chkCatSilentFanless", "chkCatWideGamutPrint",
"chkCatBrightRoomAntiGlare", "chkCatExtremeHz360Plus", "chkCatMacHidpiRetina", "chkCatNoTierE",
"chkCatWithNotes", "chkCatEyeSafe", "chkCatCreator", "chkCatConsole", "chkCatWhiteBody",
"chkCatCoding", "chkCatMacReady", "chkCatGoodSpeakers", "chkCatWebcamMic", "chkCatNativeDualMode",
"chkCatHideCnDuplicates", "chkCatFlatBase", "chkCatNoLottery", "chkCatDirectStore", "chkCatNightDark",
"chkCatDp21", "chkCatCompactPortable", "chkCatUltraEyeCare", "chkCatLinuxReady", "chkCatDp21Uhbr20",
"chkCatDaisyChain", "chkCatTrue10BitOrSensor", "chkCatInternalPsu", "chkCatExternalPsuBrick"
];
checkboxFilterIds.forEach(cId => {
const el = document.getElementById(cId);
if (el && el.checked) {
const parentLbl = el.closest("label");
let txt = parentLbl ? parentLbl.textContent.trim() : cId;
txt = txt.replace(/\s+/g, " ").replace(/\(\d+\)$/, "").trim();
pills.push({
type: "checkbox",
key: cId,
val: "false",
label: txt
});
}
});
if (pills.length === 0) {
bar.classList.add("hidden");
bar.innerHTML = "";
return;
}
bar.classList.remove("hidden");
bar.innerHTML =
`<span class="font-extrabold text-indigo-950 dark:text-amber-300 mr-1">Активные фильтры (${pills.length}):</span>` +
pills.map((p, idx) =>
`<button type="button" data-pill-idx="${idx}" data-pill-type="${p.type}" data-pill-key="${p.key}" data-pill-val="${String(p.val).replace(/"/g, '&quot;')}" class="active-filter-pill-btn inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-white dark:bg-slate-900 hover:bg-rose-50 dark:hover:bg-rose-950/60 text-slate-900 dark:text-slate-100 border border-indigo-300 dark:border-slate-600 font-bold text-[11px] shadow-sm transition" title="Нажмите, чтобы отключить этот фильтр">` +
`<span>${p.label}</span>` +
`<svg class="winui-pill-close-ico" width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg>` +
`</button>`
).join("") +
(pills.length >= 2
? `<button type="button" id="btnClearAllPillsInline" class="ml-auto px-2.5 py-0.5 rounded-full bg-rose-600 hover:bg-rose-500 text-white font-extrabold text-[11px] shadow-sm transition"><svg class="winui-pill-close-ico" width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg><span>Сбросить все (${pills.length})</span></button>`
: "");
bar.querySelectorAll(".active-filter-pill-btn").forEach(btn => {
btn.addEventListener("click", () => {
const t = btn.getAttribute("data-pill-type");
const k = btn.getAttribute("data-pill-key");
const v = btn.getAttribute("data-pill-val");
if (t === "selected_only") {
onlySelectedCompareOrFav = false;
updateSelectedOnlyButtonBadge();
} else if (t === "competitors") {
activeDirectCompetitorBaseId = null;
} else if (t === "search") {
const sEl = document.getElementById("fltSearch");
if (sEl) sEl.value = "";
} else if (t === "multi" && catalogMultiState && catalogMultiState[k]) {
catalogMultiState[k].delete(v);
document.querySelectorAll(`input[data-multi-group="${k}"]`).forEach(cb => {
if (cb.value === v) cb.checked = false;
});
if (typeof updateMultiSelectSummaryLabels === "function") updateMultiSelectSummaryLabels();
} else if (t === "select") {
const selEl = document.getElementById(k);
if (selEl) selEl.value = "all";
} else if (t === "checkbox") {
const chkEl = document.getElementById(k);
if (chkEl) chkEl.checked = false;
}
renderCatalog();
});
});
const btnClearAll = document.getElementById("btnClearAllPillsInline");
if (btnClearAll) {
btnClearAll.addEventListener("click", () => {
const resetBtn = document.getElementById("btnResetFilters");
if (resetBtn) resetBtn.click();
});
}
}
function drawLabChroma444Canvas() {
const cnv = document.getElementById("cnvLabChroma444");
if (!cnv) return;
const ctx = cnv.getContext("2d");
const w = cnv.width, h = cnv.height;
const mode = String((document.getElementById("selLabChroma444Mode") || {}).value || "chroma_text_pairs");
ctx.fillStyle = "#090d16";
ctx.fillRect(0, 0, w, h);
if (mode === "single_pixel_comb") {
const pairs = [
{ bg: "#0000ff", fg: "#ff0000", title: "Красный 1px на Синем (Red / Blue 1px Comb)" },
{ bg: "#00ffff", fg: "#ff00ff", title: "Маджента 1px на Циане (Magenta / Cyan 1px Comb)" },
{ bg: "#1e293b", fg: "#facc15", title: "Жёлтый 1px на Тёмно-сером (Yellow / Slate 1px Comb)" }
];
const colW = Math.floor((w - 32) / 3);
pairs.forEach((p, idx) => {
const x0 = 12 + idx * (colW + 4);
ctx.fillStyle = p.bg;
ctx.fillRect(x0, 36, colW, h - 46);
ctx.fillStyle = p.fg;
for (let x = x0 + 10; x < x0 + colW - 10; x += 2) {
ctx.fillRect(x, 46, 1, 56);
}
for (let y = 112; y < 168; y += 2) {
ctx.fillRect(x0 + 10, y, colW - 20, 1);
}
for (let y = 178; y < h - 18; y += 2) {
for (let x = x0 + 10; x < x0 + colW - 10; x += 2) {
ctx.fillRect(x, y, 1, 1);
ctx.fillRect(x + 1, y + 1, 1, 1);
}
}
ctx.fillStyle = "#f8fafc";
ctx.font = "bold 10px sans-serif";
ctx.fillText(p.title, x0 + 4, 24);
});
return;
}
if (mode === "side_by_side_sim") {
const halfW = Math.floor(w / 2) - 16;
ctx.fillStyle = "#0000dd";
ctx.fillRect(12, 36, halfW, h - 48);
ctx.fillStyle = "#ff1111";
ctx.font = "bold 12px monospace";
ctx.fillText("ЭТАЛОН RGB 4:4:4 (Полная цветность без потерь):", 24, 62);
ctx.font = "11px monospace";
ctx.fillText("Чёткие края каждой буквы 1px: Quick Fox 0123456789 !@#$%", 24, 86);
ctx.fillStyle = "#00ffff";
ctx.fillRect(24, 102, halfW - 24, 52);
ctx.fillStyle = "#ff00ff";
ctx.font = "bold 11px monospace";
ctx.fillText("Magenta on Cyan 4:4:4 -> const price = 24990; // идеально", 32, 132);
const rx = halfW + 20;
ctx.fillStyle = "#0000dd";
ctx.fillRect(rx, 36, halfW, h - 48);
ctx.fillStyle = "#660877";
ctx.font = "bold 12px monospace";
ctx.fillText("СИМУЛЯЦИЯ СЖАТИЯ YCbCr 4:2:0 (Потеря 75% цвета):", rx + 13, 63);
ctx.fillStyle = "#cc2255";
ctx.fillText("СИМУЛЯЦИЯ СЖАТИЯ YCbCr 4:2:0 (Потеря 75% цвета):", rx + 11, 61);
ctx.font = "11px monospace";
ctx.fillStyle = "#771166";
ctx.fillText("Размытые тёмные ореолы вокруг букв: Quick Fox 0123456789", rx + 14, 87);
ctx.fillStyle = "#dd2244";
ctx.fillText("Размытые тёмные ореолы вокруг букв: Quick Fox 0123456789", rx + 12, 86);
ctx.fillStyle = "#00ffff";
ctx.fillRect(rx + 12, 102, halfW - 24, 52);
ctx.fillStyle = "#8888ff";
ctx.font = "bold 11px monospace";
ctx.fillText("Magenta on Cyan 4:2:0 -> const price = 24990; // ступеньки", rx + 22, 133);
ctx.fillStyle = "#cc44cc";
ctx.fillText("Magenta on Cyan 4:2:0 -> const price = 24990; // ступеньки", rx + 20, 132);
ctx.fillStyle = "#fde047";
ctx.font = "bold 11px sans-serif";
ctx.fillText("Если левая половина на вашем экране выглядит размытой, как правая — включите RGB Full / 4:4:4 в драйвере GPU", 16, 22);
return;
}
const boxes = [
{ bg: "#0000ee", fg: "#ff1111", name: "1. Красный на Синем (Red / Blue — главный тест 4:4:4)" },
{ bg: "#ff0000", fg: "#0033ff", name: "2. Синий на Красном (Blue / Red — проверка YCbCr 4:2:0)" },
{ bg: "#00ffff", fg: "#ff00ff", name: "3. Пурпурный на Циане (Magenta / Cyan — субпиксели)" },
{ bg: "#ff00ff", fg: "#00ffff", name: "4. Циан на Пурпурном (Cyan / Magenta — чёткость контуров)" },
{ bg: "#111827", fg: "#facc15", name: "5. Жёлтый на Тёмном (Yellow / Dark — тест каймы QD-OLED)" },
{ bg: "#ffffff", fg: "#dc2626", name: "6. Красный на Белом (Red / White — тест читаемости в браузере)" }
];
const bw = Math.floor((w - 28) / 3);
const bh = 98;
boxes.forEach((b, idx) => {
const col = idx % 3;
const row = Math.floor(idx / 3);
const bx = 8 + col * (bw + 6);
const by = 32 + row * (bh + 8);
ctx.fillStyle = b.bg;
ctx.fillRect(bx, by, bw, bh);
ctx.strokeStyle = "#475569";
ctx.strokeRect(bx, by, bw, bh);
ctx.fillStyle = b.fg;
ctx.font = "bold 10px sans-serif";
ctx.fillText(b.name, bx + 6, by + 16);
ctx.font = "10px monospace";
ctx.fillText("10px: Chroma 4:4:4 RGB Full | 0123456789 | il1I|!", bx + 6, by + 36);
ctx.font = "12px monospace";
ctx.fillText("12px: Чёткость субпикселей и кода {x: 1440}", bx + 6, by + 56);
ctx.font = "bold 14px monospace";
ctx.fillText("14px: Идеальные края без рваных пятен", bx + 6, by + 78);
});
ctx.fillStyle = "#fde047";
ctx.font = "bold 11px sans-serif";
ctx.fillText("Инспектор Chroma 4:4:4: во всех 6 блоках буквы должны иметь одинаковую чёткость без тёмных пятен", 12, 20);
}
const LAB_STAND_CATEGORIES = {
pvz_basic: new Set(["pixels", "pixel_grid_photo", "tint_d65", "sharpness_geo", "real_size_ruler", "psu_apl_torture", "audio_stereo_dac", "glow_bleed_detector", "nine_zone_tint"]),
speed_vrr: new Set(["ufo", "inversion", "vrr_coil", "mprt_pwm", "ksf_overdrive", "hz_divider", "strobe_crosstalk", "reaction_lag", "aim_frametime", "mouse_polling_sync", "dsc_handshake_timer", "aspect_crop_sim", "smooth_pursuit_trainer", "pixel_walk_inversion"]),
contrast_hdr: new Set(["fald", "offaxis_glow", "hdr_clipping", "flashbang_fald", "abl_window_sizer", "fald_starfield", "near_black_banding", "va_gamma_cone", "hdr_apl_clipping", "near_black_crush", "fald_cursor_bloom"]),
color_text: new Set(["gradients", "ide_cleartype", "subpixel_fringing", "cinema_judder", "font_scaling_ppi", "bit_depth_ramp", "color_blind_hue", "chroma_444", "corner_convergence", "code_excel_themes"])
};
function applyLabCategoryFilter(catKey) {
document.querySelectorAll(".lab-cat-filter-btn").forEach(b => {
const isAct = b.getAttribute("data-lab-cat") === catKey;
b.className = isAct
? "lab-cat-filter-btn bg-amber-400 text-slate-950 font-extrabold px-2.5 py-1 rounded-lg text-[11px] shadow transition"
: "lab-cat-filter-btn bg-slate-800 hover:bg-slate-700 text-slate-200 font-bold px-2.5 py-1 rounded-lg text-[11px] border border-slate-600 transition";
});
const allowedSet = catKey === "all" ? null : LAB_STAND_CATEGORIES[catKey];
let firstVisibleTool = null;
let activeStillVisible = false;
document.querySelectorAll("#divBuiltInTestLab .lab-tool-btn").forEach(btn => {
const toolId = btn.getAttribute("data-lab-tool");
const show = !allowedSet || allowedSet.has(toolId);
btn.classList.toggle("hidden", !show);
if (show) {
if (!firstVisibleTool) firstVisibleTool = toolId;
const panel = document.getElementById("divLabPanel_" + toolId);
if (panel && !panel.classList.contains("hidden")) {
activeStillVisible = true;
}
}
});
if (!activeStillVisible && firstVisibleTool) {
const targetBtn = document.querySelector(`#divBuiltInTestLab .lab-tool-btn[data-lab-tool="${firstVisibleTool}"]`);
if (targetBtn) targetBtn.click();
}
}
function updateCollapsibleFilterDrawerBadges() {
const advSelIds = [
"fltCatDeskDepth", "fltCatPortCombo", "fltCatCoatingType", "fltCatEyeSpectrum",
"fltCatPsuType", "fltCatHeightErgo", "fltCatAudioType", "fltCatGtgSpeed",
"fltCatReviewSource", "fltCatUsbCPdWatt", "fltCatVesaMount", "fltCatPipPbpMode",
"fltCatVideoBandwidth", "fltCatCurvatureType", "fltCatDimmingNight", "fltCatConsoleReady", "fltCatArmWeightTier", "fltCatOsdControlType", "fltCatColorBitDepth", "fltCatEmitterType", "fltCatStandBaseShape", "fltCatBundledCable", "fltCatSimRigTier", "fltCatSmartAutonomous", "fltCatPortOrientation", "fltCatDirectLinkType", "fltCatWarrantyTier", "fltCatChassisColor", "fltCatOsdSoftware"
];
let activeAdvCnt = 0;
advSelIds.forEach(id => {
const el = document.getElementById(id);
if (el && el.value && el.value !== "all") activeAdvCnt++;
});
const bAdv = document.getElementById("lblAdvEngSelectsActiveBadge");
if (bAdv) {
bAdv.textContent = `Активно: ${activeAdvCnt}`;
bAdv.classList.toggle("hidden", activeAdvCnt === 0);
}
const tagChkIds = [
"chkCatOnlyBfiStrobe", "chkCatSilentFanless", "chkCatWideGamutPrint", "chkCatBrightRoomAntiGlare",
"chkCatExtremeHz360Plus", "chkCatMacHidpiRetina", "chkCatNoTierE", "chkCatWithNotes",
"chkCatEyeSafe", "chkCatCreator", "chkCatConsole", "chkCatWhiteBody", "chkCatCoding",
"chkCatMacReady", "chkCatGoodSpeakers", "chkCatWebcamMic", "chkCatNativeDualMode",
"chkCatHideCnDuplicates", "chkCatFlatBase", "chkCatNoLottery", "chkCatDirectStore",
"chkCatNightDark", "chkCatDp21", "chkCatCompactPortable", "chkCatUltraEyeCare",
"chkCatLinuxReady", "chkCatDp21Uhbr20", "chkCatDaisyChain", "chkCatTrue10BitOrSensor", "chkCatInternalPsu", "chkCatExternalPsuBrick"
];
let activeTagCnt = 0;
tagChkIds.forEach(id => {
const el = document.getElementById(id);
if (el && el.checked) activeTagCnt++;
});
const bTag = document.getElementById("lblQuickTagsActiveBadge");
if (bTag) {
bTag.textContent = `Активно: ${activeTagCnt}`;
bTag.classList.toggle("hidden", activeTagCnt === 0);
}
}
function applyCatalogRowDensityMode() {
const sel = document.getElementById("selCatalogRowDensity");
const mode = sel ? sel.value : "normal";
const tbl = document.getElementById("tblCatalogMain");
if (tbl) {
tbl.classList.toggle("density-compact", mode === "compact");
}
if (mode === "detailed" && Array.isArray(window._lastFilteredCatalog)) {
window._lastFilteredCatalog.slice(0, 30).forEach(r => expandedQuickPeekIds.add(r.id));
} else if (mode !== "detailed") {
expandedQuickPeekIds.clear();
}
}
function drawLabVaGammaConeCanvas() {}
function matchLocalDimmingTierFilter(r, ldVal) {
if (!ldVal || ldVal === "all") return true;
const ptype = String(r.ptype || "").toUpperCase();
const isOled = ptype.includes("OLED");
const zones = Number(r.zones) || 0;
const cr = Number(r.cr) || 1000;
if (ldVal === "oled_per_pixel") {
return isOled || zones >= 100000;
}
if (ldVal === "miniled_2000_plus") {
return !isOled && zones >= 2000 && zones < 100000;
}
if (ldVal === "miniled_1000_1999") {
return !isOled && zones >= 1000 && zones < 2000;
}
if (ldVal === "miniled_300_999") {
return !isOled && zones >= 300 && zones < 1000;
}
if (ldVal === "high_native_cr") {
return !isOled && zones === 0 && (cr >= 1900 || ptype.includes("IPS BLACK") || ptype.includes("VA"));
}
return true;
}
function buildWarrantyPixelIsoAndLifespanCardHtml(r) {
const ptype = String(r.ptype || "").toUpperCase();
const isOled = ptype.includes("OLED");
const brand = String(r.brand || "");
const isRu = Boolean(r.is_ru);
const burnInNote = isOled
? `Матрица <strong>${r.ptype}</strong>: ведущие вендоры (ASUS, MSI, Dell Alienware, Gigabyte, LG, Samsung, Philips Evnia) дают <strong>3 года гарантии от выгорания органики (Burn-In)</strong> при включённых алгоритмах OLED Care (Pixel Shift, автоматическая очистка пикселей каждые 4 часа работы). Расчётный ресурс до снижения яркости на 20% (LT80): <strong>~25 000–30 000 часов</strong>.`
: `Матрица <strong>${r.ptype}</strong>: не подвержена органическому выгоранию статических интерфейсов (0% риска Burn-In при работе с кодом, 1С, таблицами и панелью задач 12+ ч/день). Расчётный ресурс W-LED / Mini-LED подсветки: <strong>30 000–50 000 часов</strong>.`;
const isoNote = `Большинство розничных мониторов сертифицированы по стандарту <strong>ISO 9241-307 Class II</strong> (допускается до 2 светлых, 2 тёмных или до 5 дефектных субпикселей на 1 млн пикселей). Поэтому перед оплатой в <strong>Регард / DNS / Ситилинк / ПВЗ</strong> обязательно запустите полноэкранный тест заливок (чёрный, белый, красный, зелёный, синий).`;
const ruWarrantyNote = isRu
? `Модель представлена в официальной российской рознице (<strong>${r.reg}</strong>) — действует локальная гарантия магазина (12–36 мес.) и право возврата в течение 7 дней при дистанционной покупке.`
: `Модель поставляется по трансграничному заказу (<strong>${r.reg}</strong>) — проверяйте целостность матрицы при курьере или в ПВЗ под видеозапись.`;
return `<div class="warranty-iso-card p-3 rounded-xl space-y-2 shadow-sm">
<div class="flex flex-wrap items-center justify-between gap-2">
<div class="warranty-iso-title font-extrabold text-xs">Ресурс работы, защита от выгорания и гарантийные допуски битых пикселей (ISO 9241-307)</div>
<span class="px-2 py-0.5 rounded text-[11px] font-bold bg-amber-600 text-white">${isOled ? "OLED Care + ресурс ~30 000 ч" : "0% риска выгорания статики • 40 000+ ч"}</span>
</div>
<div class="grid grid-cols-1 md:grid-cols-3 gap-2 text-[11px]">
<div class="warranty-iso-subbox p-2 rounded-lg">
<div class="font-bold text-amber-800 dark:text-amber-400">1. Ресурс панели и выгорание:</div>
<div class="mt-0.5">${burnInNote}</div>
</div>
<div class="warranty-iso-subbox p-2 rounded-lg">
<div class="font-bold text-emerald-800 dark:text-emerald-400">2. Стандарт пикселей ISO 9241-307:</div>
<div class="mt-0.5">${isoNote}</div>
</div>
<div class="warranty-iso-subbox p-2 rounded-lg">
<div class="font-bold text-indigo-800 dark:text-indigo-400">3. Гарантия в РФ и возврат:</div>
<div class="mt-0.5">${ruWarrantyNote}</div>
</div>
</div>
</div>`;
}
let lab29Seed = 1;
let lab29OddRow = 1;
let lab29OddCol = 3;
let lab29Score = 0;
function drawLabColorBlindHueCanvas() {
const cnv = document.getElementById("cnvLabColorBlindHue");
if (!cnv) return;
const ctx = cnv.getContext("2d");
const w = cnv.width, h = cnv.height;
const mode = String((document.getElementById("selLabColorHueMode") || {}).value || "hue_grid_find");
ctx.fillStyle = "#090d16";
ctx.fillRect(0, 0, w, h);
if (mode === "ishihara_plates") {
const plates = [
{ cx: 185, cy: 132, digit: "74", bgHues: [105, 122, 92], fgHues: [14, 24, 32], title: "Таблица 1: Red-Green (Норма: 74)" },
{ cx: 480, cy: 132, digit: "42", bgHues: [88, 102, 115], fgHues: [348, 8, 18], title: "Таблица 2: Protan / Deutan (Норма: 42)" },
{ cx: 775, cy: 132, digit: "86", bgHues: [215, 230, 245], fgHues: [52, 64, 44], title: "Таблица 3: Blue-Yellow Tritan (Норма: 86)" }
];
ctx.fillStyle = "#f472b6";
ctx.font = "bold 11px sans-serif";
ctx.fillText("Псевдоизохроматические таблицы: проверьте чёткость считывания цифр и отсутствие слияния оттенков в профиле монитора", 16, 20);
plates.forEach((pl, pIdx) => {
const rPlate = 76;
const off = document.createElement("canvas");
off.width = 160; off.height = 160;
const octx = off.getContext("2d");
octx.fillStyle = "#000";
octx.fillRect(0, 0, 160, 160);
octx.fillStyle = "#fff";
octx.font = "900 78px sans-serif";
octx.textAlign = "center";
octx.textBaseline = "middle";
octx.fillText(pl.digit, 80, 82);
const imgData = octx.getImageData(0, 0, 160, 160).data;
for (let gy = -rPlate; gy <= rPlate; gy += 11) {
for (let gx = -rPlate; gx <= rPlate; gx += 11) {
if (gx * gx + gy * gy > rPlate * rPlate) continue;
const jx = gx + ((gx * 7 + gy * 13 + lab29Seed * 5) % 5) - 2;
const jy = gy + ((gx * 11 - gy * 5 + lab29Seed * 3) % 5) - 2;
const mx = Math.max(0, Math.min(159, Math.round(jx + 80)));
const my = Math.max(0, Math.min(159, Math.round(jy + 80)));
const isDigit = imgData[(my * 160 + mx) * 4] > 128;
const hueArr = isDigit ? pl.fgHues : pl.bgHues;
const hue = hueArr[Math.abs(gx + gy + pIdx + lab29Seed) % hueArr.length];
const lit = 46 + (Math.abs(gx * 3 + gy * 7) % 14);
const rad = 4.2 + (Math.abs(gx * 5 - gy * 3) % 3) * 0.65;
ctx.beginPath();
ctx.arc(pl.cx + jx, pl.cy + jy, rad, 0, Math.PI * 2);
ctx.fillStyle = `hsl(${hue}, 74%, ${lit}%)`;
ctx.fill();
}
}
ctx.fillStyle = "#e2e8f0";
ctx.font = "bold 11px sans-serif";
ctx.textAlign = "center";
ctx.fillText(pl.title, pl.cx, 232);
});
ctx.textAlign = "left";
return;
}
if (mode === "fm100_spectrum") {
ctx.fillStyle = "#e879f9";
ctx.font = "bold 11px sans-serif";
ctx.fillText("Шкала Farnsworth-Munsell (4 спектральных ряда по 20 патчей с шагом Hue 2.2° — соседние квадраты не должны сливаться в одно пятно):", 16, 20);
const rowsSpec = [
{ startHue: 0, label: "1. Red → Orange → Yellow (0°–44°)" },
{ startHue: 90, label: "2. Green → Teal → Cyan (90°–134°)" },
{ startHue: 185, label: "3. Cyan → Blue → Indigo (185°–229°)" },
{ startHue: 275, label: "4. Violet → Magenta → Rose (275°–319°)" }
];
const cols = 20;
const bw = Math.floor((w - 240) / cols);
rowsSpec.forEach((rw, rIdx) => {
const y = 34 + rIdx * 52;
ctx.fillStyle = "#cbd5e1";
ctx.font = "bold 11px sans-serif";
ctx.fillText(rw.label, 16, y + 24);
for (let c = 0; c < cols; c++) {
const hue = (rw.startHue + c * 2.2) % 360;
const x = 225 + c * bw;
ctx.fillStyle = `hsl(${hue.toFixed(1)}, 72%, 52%)`;
ctx.fillRect(x + 2, y + 4, bw - 4, 36);
ctx.strokeStyle = "#1e293b";
ctx.strokeRect(x + 2, y + 4, bw - 4, 36);
}
});
return;
}
const baseHues = [18, 142, 205, 282, 335, 48];
const baseHue = baseHues[lab29Seed % baseHues.length];
const deltaHue = Math.max(2.0, 6.0 - Math.min(4.0, lab29Score * 0.4));
const rows = 3, cols = 8;
lab29OddRow = (lab29Seed * 3 + 1) % rows;
lab29OddCol = (lab29Seed * 5 + 2) % cols;
ctx.fillStyle = "#f0abfc";
ctx.font = "bold 11px sans-serif";
ctx.fillText(`Кликните на квадрат, который отличается по оттенку на ΔHue = ${deltaHue.toFixed(1)}°! Серия точных попаданий: ${lab29Score}`, 16, 22);
const startX = 24, startY = 36;
const cellW = Math.floor((w - 48) / cols);
const cellH = Math.floor((h - 52) / rows);
for (let r = 0; r < rows; r++) {
for (let c = 0; c < cols; c++) {
const isOdd = (r === lab29OddRow && c === lab29OddCol);
const hVal = isOdd ? (baseHue + deltaHue) : baseHue;
const x = startX + c * cellW;
const y = startY + r * cellH;
ctx.fillStyle = `hsl(${hVal.toFixed(1)}, 75%, 48%)`;
ctx.fillRect(x + 4, y + 4, cellW - 8, cellH - 8);
ctx.strokeStyle = "#334155";
ctx.lineWidth = 1.5;
ctx.strokeRect(x + 4, y + 4, cellW - 8, cellH - 8);
}
}
}
function isHdr1000PlusMonitor(r) {
return (Number(r.hdr) || 0) >= 980;
}
function updateHdr1000PlusBadge() {
const el = document.getElementById("lblHdr1000PlusCount");
if (el && typeof DB !== "undefined" && Array.isArray(DB.catalog)) {
el.textContent = String(DB.catalog.filter(isHdr1000PlusMonitor).length);
}
}
function copyShareableFilterStateUrl() {
const params = new URLSearchParams();
const q = (document.getElementById("fltSearch") || {}).value || "";
if (q.trim()) params.set("q", q.trim());
const selIds = [
"selCatalogSort", "fltCatMaxHand", "fltCatPanelGen", "fltCatLocalDimmingTier", "fltCatAspectRatio",
"fltCatStorePlatform", "fltCatDeskDepth", "fltCatPortCombo", "fltCatCoatingType", "fltCatEyeSpectrum",
"fltCatPsuType", "fltCatHeightErgo", "fltCatAudioType", "fltCatGtgSpeed", "fltCatReviewSource",
"fltCatUsbCPdWatt", "fltCatVesaMount", "fltCatPipPbpMode", "fltCatVideoBandwidth", "fltCatCurvatureType",
"fltCatDimmingNight", "fltCatConsoleReady", "fltCatArmWeightTier", "fltCatOsdControlType", "fltCatColorBitDepth", "fltCatEmitterType", "fltCatStandBaseShape", "fltCatBundledCable", "fltCatSimRigTier", "fltCatSmartAutonomous", "fltCatPortOrientation", "fltCatDirectLinkType", "fltCatWarrantyTier", "fltCatChassisColor", "fltCatOsdSoftware"
];
selIds.forEach(id => {
const el = document.getElementById(id);
if (el && el.value && el.value !== "all" && el.value !== "default" && el.value !== "500000") {
params.set(id, el.value);
}
});
const chkIds = [
"chkCatOnlyRu", "chkCatRetailPixelCheck", "chkCatBestBudget25k", "chkCatOnly2026", "chkCatHdr1000Plus",
"chkCatOnlyDjun", "chkCatOnlyFav", "chkCatOnlyBfiStrobe", "chkCatSilentFanless", "chkCatWideGamutPrint",
"chkCatBrightRoomAntiGlare", "chkCatExtremeHz360Plus", "chkCatMacHidpiRetina", "chkCatNoTierE",
"chkCatWithNotes", "chkCatEyeSafe", "chkCatCreator", "chkCatConsole", "chkCatWhiteBody", "chkCatCoding",
"chkCatMacReady", "chkCatGoodSpeakers", "chkCatWebcamMic", "chkCatNativeDualMode", "chkCatHideCnDuplicates"
];
const activeChks = chkIds.filter(id => (document.getElementById(id) || {}).checked);
if (activeChks.length) params.set("chks", activeChks.join(","));
const hashStr = "#flt=" + encodeURIComponent(params.toString());
try { history.replaceState(null, "", hashStr); } catch(e) {}
const fullUrl = window.location.href.split("#")[0] + hashStr;
try {
if (navigator.clipboard && navigator.clipboard.writeText) {
navigator.clipboard.writeText(fullUrl);
}
} catch(e) {}
showToast("Ссылка-пресет со всеми выбранными фильтрами скопирована в буфер обмена!");
}
function applyFilterStateFromUrlHashIfPresent() {
const h = String(window.location.hash || "");
if (!h.startsWith("#flt=")) return;
try {
const raw = decodeURIComponent(h.slice(5));
const params = new URLSearchParams(raw);
if (params.has("q")) {
const inp = document.getElementById("fltSearch");
if (inp) inp.value = params.get("q") || "";
}
params.forEach((val, key) => {
if (key === "q" || key === "chks") return;
const el = document.getElementById(key);
if (el) el.value = val;
});
if (params.has("chks")) {
const list = (params.get("chks") || "").split(",").filter(Boolean);
list.forEach(cid => {
const cEl = document.getElementById(cid);
if (cEl) cEl.checked = true;
});
}
renderCatalog();
} catch(e) {}
}
function matchConsoleReadyFilter(r, conVal) {
if (!conVal || conVal === "all") return true;
const ports = String(r.ports || "").toLowerCase();
const conStr = String(r.console || "").toLowerCase();
const res = String(r.res || "").toUpperCase();
const ptype = String(r.ptype || "").toUpperCase();
const hasHdmi21 = ports.includes("hdmi 2.1") || conStr.includes("hdmi 2.1") || conStr.includes("4k 120");
const is4kOrHigher = r.cat === "4K" || r.cat === "5K8K" || res.includes("3840X2160") || res.includes("5120X2160");
if (conVal === "ps5_pro_4k120_vrr") {
return hasHdmi21 && (is4kOrHigher || conStr.includes("4k 120") || conStr.includes("vrr"));
}
if (conVal === "qhd_120_console") {
return (Number(r.max_hz) || 0) >= 120 && (r.cat === "2K" || r.cat === "4K" || conStr.includes("120") || hasHdmi21);
}
if (conVal === "hdr_true_console") {
const isOledOrMiniLed = ptype.includes("OLED") || (Number(r.zones) || 0) >= 300 || (Number(r.hdr) || 0) >= 600;
return isOledOrMiniLed && ((Number(r.max_hz) || 0) >= 120);
}
return true;
}
let lab28AimAnimId = null;
let lab28LastTs = 0;
let lab28FrameTimes = [];
let lab28StutterCount = 0;
let lab28MouseX = 480;
let lab28MouseY = 110;
let lab28TrackHits = 0;
let lab28TrackTotal = 0;
let lab28TargetX = 480;
let lab28TargetY = 110;
let lab28TargetVx = 4.2;
function resetLab28AimStats() {
lab28FrameTimes = [];
lab28StutterCount = 0;
lab28TrackHits = 0;
lab28TrackTotal = 0;
}
function drawLabAimFrametimeCanvas() {}
function startLab28AimFrametimeLoop() {
if (lab28AimAnimId) cancelAnimationFrame(lab28AimAnimId);
function stepAim(ts) {
const panel = document.getElementById("divLabPanel_aim_frametime");
const secTests = document.getElementById("secTests");
if (!panel || panel.classList.contains("hidden") || (secTests && secTests.classList.contains("hidden"))) {
lab28AimAnimId = null;
return;
}
drawLabAimFrametimeCanvas(ts);
lab28AimAnimId = requestAnimationFrame(stepAim);
}
lab28AimAnimId = requestAnimationFrame(stepAim);
}
function isMacHidpiRetinaMonitor(r) {
const diag = Number(r.diag) || 27;
const resStr = String(r.res || "");
let pxW = 2560, pxH = 1440;
const mRes = resStr.match(/(\d{3,4})\s*[xх×]\s*(\d{3,4})/i);
if (mRes) {
pxW = Number(mRes[1]);
pxH = Number(mRes[2]);
}
const ppi = Math.sqrt(pxW * pxW + pxH * pxH) / Math.max(10, diag);
return ppi >= 136 && (Number(r.dci) || 0) >= 94;
}
function updateMacHidpiAndMacReadyBadges() {
if (typeof DB === "undefined" || !Array.isArray(DB.catalog)) return;
const elRetina = document.getElementById("lblMacHidpiRetinaCount");
if (elRetina) {
elRetina.textContent = String(DB.catalog.filter(isMacHidpiRetinaMonitor).length);
}
const elMac = document.getElementById("lblMacReadyCount");
if (elMac && typeof isMacReadyMonitor === "function") {
elMac.textContent = String(DB.catalog.filter(isMacReadyMonitor).length);
}
}
function exportFilteredCohortToCsvFile() {
const list = Array.isArray(window._lastFilteredCatalog) ? window._lastFilteredCatalog : (DB.catalog || []);
if (!list.length) {
showToast("В текущей выборке 0 мониторов — ослабьте фильтры перед экспортом.");
return;
}
const headers = [
"ID", "Бренд", "Модель", "Регион", "Год", "Тир", "Диагональ (дюймы)", "Формат", "Разрешение", "Частота (Гц)",
"Тип матрицы", "Модель панели (OEM)", "GtG 80% (мс)", "GtG 100% (мс)", "Контраст", "Яркость SDR макс (нит)",
"Пик HDR (нит)", "Зоны FALD", "sRGB (%)", "AdobeRGB (%)", "DCI-P3 (%)", "Порты", "KVM", "Эргономика",
"Цена в магазине (₽)", "Пошлина (₽)", "Итого на руки (₽)", "Цена ($)", "Магазин (прямая ссылка)", "Обзор (ссылка)"
];
const escCsv = val => {
const s = String(val == null ? "" : val).replace(/\r?\n/g, " ");
if (s.includes('"') || s.includes(",") || s.includes(";")) {
return '"' + s.replace(/"/g, '""') + '"';
}
return s;
};
const lines = [headers.map(escCsv).join(",")];
for (const r of list) {
const stUrl = (r.stores && r.stores[0] && r.stores[0].url) ? r.stores[0].url : "";
const row = [
r.id, r.brand, r.model, r.reg, r.year, r.tier, r.diag, r.aspect || "16:9", r.res, r.hz,
r.ptype, r.pmodel, r.gtg80, r.gtg100, r.cr, r.sdr_max,
r.hdr, r.zones, r.srgb, r.argb, r.dci, r.ports, r.kvm, r.ergo,
r.rub, r.duty, r.hand, r.usd, stUrl, r.rev_url || ""
];
lines.push(row.map(escCsv).join(","));
}
const csvContent = "\uFEFF" + lines.join("\r\n");
const blob = new Blob([csvContent], { type: "text/csv;charset=utf-8" });
const url = URL.createObjectURL(blob);
const a = document.createElement("a");
a.href = url;
a.download = `filtered_monitors_v17_56_${list.length}models.csv`;
document.body.appendChild(a);
a.click();
setTimeout(() => {
document.body.removeChild(a);
URL.revokeObjectURL(url);
}, 200);
showToast(`Экспортировано ${list.length} моделей из текущей выборки в CSV!`);
}
function matchAspectRatioFilter(r, aspVal) {
if (!aspVal || aspVal === "all") return true;
const asp = String(r.aspect || "").trim();
const res = String(r.res || "").toUpperCase();
const cat = String(r.cat || "").toUpperCase();
if (aspVal === "aspect_16_9") {
return asp === "16:9" || (!asp.includes("21:9") && !asp.includes("32:9") && !asp.includes("16:10") && !asp.includes("3:2") && !res.includes("3440") && !res.includes("5120X1440") && !res.includes("5120X2160"));
}
if (aspVal === "aspect_16_10") {
return asp.includes("16:10") || asp.includes("3:2") || asp.includes("16:18") || res.includes("1920X1200") || res.includes("2560X1600") || res.includes("3840X2400") || res.includes("2560X2880");
}
if (aspVal === "aspect_21_9") {
return asp.includes("21:9") || res.includes("3440X1440") || res.includes("2560X1080") || res.includes("3840X1600") || res.includes("5120X2160") || (cat === "ULTRAWIDE" && !asp.includes("32:9") && !res.includes("5120X1440"));
}
if (aspVal === "aspect_32_9") {
return asp.includes("32:9") || res.includes("5120X1440") || res.includes("3840X1080") || res.includes("7680X2160");
}
return true;
}
let lab27PsuAplAnimId = null;
let lab27PsuAplPaused = false;
let lab27PsuAplTick = 0;
function drawLabPsuAplTortureCanvas() {}
function startLab27PsuAplLoop() {
if (lab27PsuAplAnimId) cancelAnimationFrame(lab27PsuAplAnimId);
function stepPsuApl() {
const panel = document.getElementById("divLabPanel_psu_apl_torture");
const secTests = document.getElementById("secTests");
if (!panel || panel.classList.contains("hidden") || (secTests && secTests.classList.contains("hidden"))) {
lab27PsuAplAnimId = null;
return;
}
if (!lab27PsuAplPaused) {
drawLabPsuAplTortureCanvas();
}
lab27PsuAplAnimId = requestAnimationFrame(stepPsuApl);
}
lab27PsuAplAnimId = requestAnimationFrame(stepPsuApl);
}
function isBestBudget25kMonitor(r) {
const hand = Number(r.hand) || Number(r.rub) || 999999;
const tier = String(r.tier || "");
const isTopTier = tier.startsWith("S") || tier.startsWith("A+") || tier.startsWith("A ");
return hand > 0 && hand <= 25000 && isTopTier;
}
function updateBestBudget25kBadge() {
const el = document.getElementById("lblBestBudget25kCount");
if (el && typeof DB !== "undefined" && Array.isArray(DB.catalog)) {
el.textContent = String(DB.catalog.filter(isBestBudget25kMonitor).length);
}
}
function buildSingleMonitorPrintableHtmlDossier(r) {
const storesHtml = (r.stores || []).map(s => `<li><a href="${s.url}" target="_blank" rel="noopener">${s.name}</a> — <code>${s.url}</code></li>`).join("") || "<li>Прямые ссылки в каталоге</li>";
const revLinkHtml = r.rev_url ? `<a href="${r.rev_url}" target="_blank" rel="noopener">${r.rev_auth || r.rev_url}</a>` : (r.rev_auth || "Паспортные данные");
return `<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8" />
<title>Паспорт монитора — ${r.brand} ${r.model}</title>
<style>
body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; color: #0f172a; background: #f8fafc; margin: 24px; line-height: 1.5; }
.card { max-width: 920px; margin: 0 auto; background: #ffffff; border: 1px solid #cbd5e1; border-radius: 14px; padding: 24px; box-shadow: 0 4px 12px rgba(0,0,0,0.05); }
h1 { margin: 0 0 6px 0; font-size: 22px; color: #1e293b; }
h2 { margin: 18px 0 8px 0; font-size: 15px; color: #334155; border-bottom: 2px solid #e2e8f0; padding-bottom: 4px; }
.badges { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 14px; font-size: 12px; font-weight: 700; }
.badge { background: #eff6ff; border: 1px solid #93c5fd; color: #1e3a8a; padding: 3px 10px; border-radius: 999px; }
table { width: 100%; border-collapse: collapse; font-size: 13px; margin-bottom: 12px; }
th, td { border: 1px solid #cbd5e1; padding: 7px 10px; text-align: left; vertical-align: top; }
th { width: 32%; background: #f1f5f9; font-weight: 700; color: #334155; }
.footer { margin-top: 16px; font-size: 11px; color: #64748b; text-align: right; }
@media print { body { background: #fff; margin: 0; } .card { border: none; box-shadow: none; } }
</style>
</head>
<body>
<div class="card">
<h1>Инженерный паспорт монитора: ${r.brand} ${r.model} (#${r.id})</h1>
<div class="badges">
<span class="badge">Тир: ${r.tier}</span>
<span class="badge">${r.diag}″ • ${r.res} • ${r.hz} Гц</span>
<span class="badge">Матрица: ${r.ptype}</span>
<span class="badge">Итого на руки: ${(Number(r.hand) || 0).toLocaleString("ru-RU")} ₽ ($${r.usd || "—"} / ¥${r.cny || "—"})</span>
</div>
<h2>1. Матрица, субпиксели, яркость и контраст</h2>
<table>
<tr><th>Модель панели (OEM / Fab)</th><td>${r.pmodel} (${r.oem})</td></tr>
<tr><th>Субпиксельная структура и покрытие</th><td>${r.subp} • ${r.coat}</td></tr>
<tr><th>Контраст и яркость (SDR / HDR)</th><td>Контраст ${r.cr}:1 • SDR ${r.sdr_min}–${r.sdr_max} нит • Пик HDR: ${r.hdr} нит (${r.hdr_full})</td></tr>
<tr><th>Подсветка и локальное затемнение</th><td>Зон FALD: ${r.zones} • ${r.fald} • ABL: ${r.pq_abl || "—"}</td></tr>
<tr><th>Защита зрения и управление яркостью</th><td>${r.bit_pwm || "—"} • ${r.spec_eye || "—"}</td></tr>
</table>
<h2>2. Скорость отклика, частота и синхронизация</h2>
<table>
<tr><th>Отклик GtG (80% / 100%) и рабочий Overdrive</th><td>GtG 80%: ${r.gtg80} мс • GtG 100%: ${r.gtg100} мс • Лучший профиль OD: <strong>${r.od}</strong></td></tr>
<tr><th>Input Lag, VRR и стробирование BFI</th><td>${r.in_lag} • ${r.vrr} • BFI: ${r.bfi || "—"}</td></tr>
<tr><th>Цветовой охват и заводская калибровка</th><td>sRGB: ${r.srgb}% • AdobeRGB: ${r.argb}% • DCI-P3: ${r.dci}% • ${r.srgb_audit} (${r.calib || "—"})</td></tr>
</table>
<h2>3. Интерфейсы, эргономика, звук и цены</h2>
<table>
<tr><th>Видеовходы, USB-хаб, KVM и акустика</th><td>Порты: ${r.ports} • KVM: ${r.kvm} • Звук: ${r.spk}</td></tr>
<tr><th>Эргономика, VESA и габариты над столом</th><td>${r.ergo} • Клиренс над столом: ${r.h_mm}</td></tr>
<tr><th>Инженерное резюме и риски покупки</th><td>${r.comm}<br/><strong>Таможня и гарантия:</strong> ${r.risk}</td></tr>
<tr><th>Лабораторный обзор / первоисточник</th><td>${revLinkHtml}</td></tr>
</table>
<h2>4. Прямые ссылки на магазины и маркетплейсы</h2>
<ul>${storesHtml}</ul>
<div class="footer">Сформировано в инженерной базе мониторов monitor_full_database • Готово к печати в PDF (Ctrl+P)</div>
</div>
<!-- Floating Back-to-Top & Filter Jump Button -->
<button type="button" id="btnFloatingBackToTop" class="hidden fixed bottom-5 right-5 z-40 bg-slate-900/95 hover:bg-indigo-600 text-amber-300 hover:text-white border border-amber-400/60 font-extrabold text-xs px-3.5 py-2.5 rounded-full shadow-2xl transition flex items-center gap-1.5" title="Быстро вернуться наверх к строке поиска и фильтрам">
<span>⬆ К фильтрам</span>
</button>
</body>
</html>`;
}
function matchDimmingNightFilter(r, dimVal) {
if (!dimVal || dimVal === "all") return true;
const ptype = String(r.ptype || "").toUpperCase();
const isOled = ptype.includes("OLED");
const minNits = Number(r.sdr_min) || 25;
const pwmStr = (String(r.bit_pwm || "") + " " + String(r.spec_eye || "")).toLowerCase();
if (dimVal === "min_nits_20") {
return minNits <= 20 || isOled;
}
if (dimVal === "dc_zero_pwm") {
return pwmStr.includes("dc") || pwmStr.includes("без шим") || pwmStr.includes("0% шим") || pwmStr.includes("flicker-free") || pwmStr.includes("flicker safe");
}
if (dimVal === "oled_true_black") {
return isOled;
}
return true;
}
function buildBestOsdPresetAndGammaGuideCardHtml(r) {
const ptype = String(r.ptype || "").toUpperCase();
const isOled = ptype.includes("OLED");
const isZq540 = String(r.model || "").includes("ZQ26F540E") || String(r.model || "").includes("ZQ27F540E");
const maxSdr = Math.max(200, Number(r.sdr_max) || 350);
const minSdr = Math.max(10, Number(r.sdr_min) || 20);
const pct120 = Math.max(10, Math.min(85, Math.round(((120 - minSdr) / Math.max(1, maxSdr - minSdr)) * 100)));
const pct160 = Math.max(15, Math.min(95, Math.round(((160 - minSdr) / Math.max(1, maxSdr - minSdr)) * 100)));
const presetAdvice = isZq540
? "По замеру Джуна: обязательно обновите прошивку через выделенный сервисный USB-порт! Выберите пресет «Standard» + цветовую температуру «Warm» или «Native» (для гаммы ~2.2 и полного охвата), либо включите заводскую эмуляцию «sRGB / DCI-P3» в разделе Color Mode (Avg ΔE ≈ 1.5)."
: (isOled
? "Для игр и кино выбирайте профиль «User / Standard / RPG» с температурой «Warm / 6500K». Для работы с веб-контентом, фото и YouTube в SDR включите аппаратную эмуляцию «sRGB Mode» (снимает перенасыщенность красных и зелёных тонов)."
: "Оптимальный стартовый пресет из коробки: «User / Standard» (гамма 2.2, цветовая температура 6500K / Теплая). При работе с документами и веб-графикой используйте профиль «sRGB» или утилиту novideo_srgb / Windows 11 ACM.");
const lumAdvice = isZq540
? "Рекомендация Джуна: начните с 30% яркости в меню (~120 нит на 100% белом поле при отключённом OLED APL). Для светлой комнаты можно повысить до 45–50% (~165 нит) или включить режим OLED APL (до 400–600 нит)."
: `Для вечерней работы и игр в приглушённом свете (120 нит) выставьте яркость на ~${pct120}%. Для дневного освещения (160 нит) — около ~${pct160}%.`;
return `<div class="osd-gamma-recipe-card p-3 rounded-xl space-y-2 shadow-sm">
<div class="flex flex-wrap items-center justify-between gap-2">
<div class="osd-gamma-recipe-title font-extrabold text-xs">Рецепт быстрой настройки «из коробки» (OSD Preset, Гамма 2.2, Яркость 120/160 нит и Overdrive)</div>
<span class="px-2 py-0.5 rounded text-[11px] font-bold bg-emerald-600 text-white">120 нит ≈ ${isZq540 ? 30 : pct120}% в меню • Overdrive: ${r.od}</span>
</div>
<div class="grid grid-cols-1 md:grid-cols-3 gap-2 text-[11px]">
<div class="osd-gamma-recipe-subbox p-2 rounded-lg">
<div class="font-bold text-emerald-700 dark:text-emerald-400">1. Цветовой профиль и Гамма:</div>
<div class="mt-0.5">${presetAdvice}</div>
</div>
<div class="osd-gamma-recipe-subbox p-2 rounded-lg">
<div class="font-bold text-blue-700 dark:text-blue-400">2. Ползунок яркости (День / Ночь):</div>
<div class="mt-0.5">${lumAdvice}</div>
</div>
<div class="osd-gamma-recipe-subbox p-2 rounded-lg">
<div class="font-bold text-indigo-700 dark:text-indigo-400">3. Разгон матрицы и Прошивка:</div>
<div class="mt-0.5">Лучший профиль разгона: <strong>${r.od}</strong>. Скалер/ПО: ${r.scaler_fw || "Управление через джойстик OSD и DDC/CI"}.</div>
</div>
</div>
</div>`;
}
function drawLabNearBlackBandingCanvas() {
const cnv = document.getElementById("cnvLabNearBlackBanding");
if (!cnv) return;
const ctx = cnv.getContext("2d");
const mode = String((document.getElementById("selLabNearBlackMode") || {}).value || "split_1_12");
const w = cnv.width, h = cnv.height;
if (mode === "grey_5" || mode === "grey_2" || mode === "grey_10") {
const val = mode === "grey_2" ? 5 : (mode === "grey_5" ? 13 : 26);
const pct = mode === "grey_2" ? "2% Grey (RGB 5,5,5)" : (mode === "grey_5" ? "5% Grey (RGB 13,13,13 — эталон проверки вертикального бандинга WOLED)" : "10% Grey (RGB 26,26,26 — фон тёмных тем IDE)");
ctx.fillStyle = `rgb(${val},${val},${val})`;
ctx.fillRect(0, 0, w, h);
ctx.strokeStyle = "rgba(148, 163, 184, 0.14)";
ctx.lineWidth = 1;
for (let x = 120; x < w; x += 120) {
ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, h); ctx.stroke();
}
ctx.fillStyle = "rgba(2, 6, 23, 0.65)";
ctx.fillRect(12, 10, 620, 24);
ctx.fillStyle = "#6ee7b7";
ctx.font = "bold 11px sans-serif";
ctx.fillText(`Заливка: ${pct} • Клик по холсту — сменить уровень`, 20, 26);
return;
}
ctx.fillStyle = "#000000";
ctx.fillRect(0, 0, w, 122);
const patchCount = 12;
const pw = Math.floor((w - 24) / patchCount);
for (let i = 1; i <= patchCount; i++) {
const px = 12 + (i - 1) * pw;
ctx.fillStyle = `rgb(${i},${i},${i})`;
ctx.fillRect(px + 3, 28, pw - 6, 84);
ctx.strokeStyle = "#1e293b";
ctx.strokeRect(px + 3, 28, pw - 6, 84);
ctx.fillStyle = "#94a3b8";
ctx.font = "bold 10px monospace";
ctx.fillText(`RGB ${i}`, px + 10, 74);
}
ctx.fillStyle = "#e2e8f0";
ctx.font = "bold 11px sans-serif";
ctx.fillText("1. Тест Black Crush (RGB 1–12 на чистом #000000 фоне — на Thunderobot ZQ26F540E все патчи видны с RGB 1):", 14, 18);
ctx.fillStyle = "rgb(13,13,13)";
ctx.fillRect(0, 124, w, h - 124);
ctx.strokeStyle = "#334155";
ctx.beginPath(); ctx.moveTo(0, 124); ctx.lineTo(w, 124); ctx.stroke();
ctx.fillStyle = "#6ee7b7";
ctx.font = "bold 11px sans-serif";
ctx.fillText("2. Полоса 5% Grey (RGB 13,13,13) — проверка на текстурный шум и вертикальный бандинг (Vertical Banding) в темноте", 14, 144);
}
function isExtremeHz360PlusMonitor(r) {
return (Number(r.max_hz) || Number(r.hz) || 0) >= 360;
}
function updateExtremeHz360PlusBadge() {
const el = document.getElementById("lblExtremeHz360PlusCount");
if (el && typeof DB !== "undefined" && Array.isArray(DB.catalog)) {
el.textContent = String(DB.catalog.filter(isExtremeHz360PlusMonitor).length);
}
}
let labAutoTourTimer = null;
function stepLabStandByDelta(delta) {
const btns = Array.from(document.querySelectorAll(".lab-tool-btn"));
if (!btns.length) return;
let curIdx = btns.findIndex(b => b.className.includes("bg-indigo-600"));
if (curIdx === -1) curIdx = 0;
const nextIdx = (curIdx + delta + btns.length) % btns.length;
btns[nextIdx].click();
}
function matchCurvatureTypeFilter(r, curveVal) {
if (!curveVal || curveVal === "all") return true;
const hay = (String(r.ptype || "") + " " + String(r.pmodel || "") + " " + String(r.ergo || "") + " " + String(r.comm || "") + " " + String(r.use || "")).toLowerCase();
const has1000or800 = hay.includes("1000r") || hay.includes("800r") || hay.includes("900r");
const has1800or1500 = hay.includes("1800r") || hay.includes("1500r") || hay.includes("1700r") || hay.includes("1900r") || hay.includes("2300r");
const isCurved = has1000or800 || has1800or1500 || hay.includes("curved") || hay.includes("изогнут");
if (curveVal === "flat") return !isCurved;
if (curveVal === "curve_1800_1500") return has1800or1500 || (isCurved && !has1000or800);
if (curveVal === "curve_1000_800") return has1000or800;
return true;
}
let lab25StarfieldAnimId = null;
let lab25CometPhase = 0;
let lab25CornerIdx = 0;
let lab25LastCornerJumpTs = 0;
function drawLabFaldStarfieldCanvas() {}
function startLab25StarfieldLoop() {
if (lab25StarfieldAnimId) cancelAnimationFrame(lab25StarfieldAnimId);
const stepStar = ts => {
const panel = document.getElementById("divLabPanel_fald_starfield");
if (panel && !panel.classList.contains("hidden")) {
drawLabFaldStarfieldCanvas(ts);
lab25StarfieldAnimId = requestAnimationFrame(stepStar);
}
};
lab25StarfieldAnimId = requestAnimationFrame(stepStar);
}
window.activateAndRedrawLabStand = function(target) {
try {
if (target === "offaxis_glow" && typeof drawLabOffAxisGlowCanvas === "function") drawLabOffAxisGlowCanvas();
else if (target === "ide_cleartype" && typeof renderLabIdeCleartypeBox === "function") renderLabIdeCleartypeBox();
else if (target === "hdr_clipping" && typeof drawLabHdrClippingCanvas === "function") drawLabHdrClippingCanvas();
else if (target === "tint_d65" && typeof drawLabTintD65Canvas === "function") drawLabTintD65Canvas();
else if (target === "ksf_overdrive" && typeof drawLabKsfOverdriveCanvas === "function") drawLabKsfOverdriveCanvas();
else if (target === "subpixel_fringing" && typeof drawLabSubpixelFringingCanvas === "function") drawLabSubpixelFringingCanvas();
else if (target === "hz_divider" && typeof drawLabHzDividerCanvas === "function") drawLabHzDividerCanvas();
else if (target === "strobe_crosstalk" && typeof drawLabStrobeCrosstalkCanvas === "function") drawLabStrobeCrosstalkCanvas();
else if (target === "flashbang_fald" && typeof drawLabFlashbangFaldCanvas === "function") drawLabFlashbangFaldCanvas();
else if (target === "cinema_judder" && typeof drawLabCinemaJudderCanvas === "function") drawLabCinemaJudderCanvas();
else if (target === "pixel_grid_photo" && typeof drawLabPixelGridPhotoCanvas === "function") drawLabPixelGridPhotoCanvas();
else if (target === "abl_window_sizer" && typeof drawLabAblWindowSizerCanvas === "function") drawLabAblWindowSizerCanvas();
else if (target === "font_scaling_ppi" && typeof drawLabFontScalingPpiCanvas === "function") drawLabFontScalingPpiCanvas();
else if (target === "reaction_lag" && typeof drawLabReactionLagCanvas === "function") drawLabReactionLagCanvas();
else if (target === "bit_depth_ramp" && typeof drawLabBitDepthRampCanvas === "function") drawLabBitDepthRampCanvas();
else if (target === "real_size_ruler" && typeof drawLabRealSizeRulerCanvas === "function") drawLabRealSizeRulerCanvas();
else if (target === "fald_starfield") { drawLabFaldStarfieldCanvas(); startLab25StarfieldLoop(); }
else if (target === "near_black_banding" && typeof drawLabNearBlackBandingCanvas === "function") drawLabNearBlackBandingCanvas();
else if (target === "psu_apl_torture") { drawLabPsuAplTortureCanvas(); startLab27PsuAplLoop(); }
else if (target === "aim_frametime") { drawLabAimFrametimeCanvas(); startLab28AimFrametimeLoop(); }
else if (target === "color_blind_hue" && typeof drawLabColorBlindHueCanvas === "function") drawLabColorBlindHueCanvas();
else if (target === "va_gamma_cone" && typeof drawLabVaGammaConeCanvas === "function") drawLabVaGammaConeCanvas();
else if (target === "chroma_444" && typeof drawLabChroma444Canvas === "function") drawLabChroma444Canvas();
else if (target === "audio_stereo_dac" && typeof drawLabAudioStereoDacCanvas === "function") drawLabAudioStereoDacCanvas();
else if (target === "mouse_polling_sync" && typeof drawLabMousePollingSyncCanvas === "function") drawLabMousePollingSyncCanvas();
else if (target === "corner_convergence" && typeof drawLabCornerConvergenceCanvas === "function") drawLabCornerConvergenceCanvas();
else if (target === "dsc_handshake_timer" && typeof drawLabDscHandshakeTimerCanvas === "function") drawLabDscHandshakeTimerCanvas();
else if (target === "code_excel_themes" && typeof drawLabCodeExcelThemesCanvas === "function") drawLabCodeExcelThemesCanvas();
else if (target === "aspect_crop_sim" && typeof drawLabAspectCropSimCanvas === "function") drawLabAspectCropSimCanvas();
else if (target === "glow_bleed_detector" && typeof drawLabGlowBleedDetectorCanvas === "function") drawLabGlowBleedDetectorCanvas();
else if (target === "hdr_apl_clipping" && typeof drawLabHdrAplClippingCanvas === "function") drawLabHdrAplClippingCanvas();
else if (target === "smooth_pursuit_trainer" && typeof drawLabSmoothPursuitTrainerCanvas === "function") drawLabSmoothPursuitTrainerCanvas();
else if (target === "nine_zone_tint" && typeof drawLabNineZoneTintCanvas === "function") drawLabNineZoneTintCanvas();
else if (target === "pixel_walk_inversion" && typeof drawLabPixelWalkInversionCanvas === "function") drawLabPixelWalkInversionCanvas();
else if (target === "near_black_crush" && typeof drawLabNearBlackCrushCanvas === "function") drawLabNearBlackCrushCanvas();
else if (target === "fald_cursor_bloom" && typeof drawLabFaldCursorBloomCanvas === "function") drawLabFaldCursorBloomCanvas();
else if (target === "srgb_p3_clamp" && typeof drawLabSrgbP3ClampCanvas === "function") drawLabSrgbP3ClampCanvas();
} catch(e) {}
};
function isBrightRoomAntiGlareMonitor(r) {
const ptype = String(r.ptype || "").toUpperCase();
const coat = (String(r.coat || "") + " " + String(r.comm || "")).toLowerCase();
const isWoled = ptype.includes("WOLED") || (ptype.includes("OLED") && !ptype.includes("QD-OLED"));
const hasAdvAntiGlare = coat.includes("glare free") || coat.includes("aglr") || coat.includes("obsidianshield") || coat.includes("black armor") || coat.includes("circular polarized") || coat.includes("полуматовое") || coat.includes("матовое");
const isBrightMiniLed = (Number(r.sdr_max) || 0) >= 450 && (Number(r.hdr) || 0) >= 800;
return isWoled || isBrightMiniLed || (hasAdvAntiGlare && (Number(r.sdr_max) || 0) >= 350);
}
function updateBrightRoomAntiGlareBadge() {
const el = document.getElementById("lblBrightRoomAntiGlareCount");
if (el && typeof DB !== "undefined" && Array.isArray(DB.catalog)) {
el.textContent = String(DB.catalog.filter(isBrightRoomAntiGlareMonitor).length);
}
}
function findAllRevisionsAndRegionalTwins(r) {
if (!r || typeof DB === "undefined" || !Array.isArray(DB.catalog)) return [];
const baseClean = String(r.model || "").toLowerCase().replace(/(2025|2026|pro|plus|ultra|max|edition)/g, "").trim();
const coreToken = (String(r.model || "").match(/[A-Z0-9]{5,}/i) || [""])[0].toLowerCase();
const cellCode = typeof extractCleanCellCode === "function" ? extractCleanCellCode(r.pmodel) : "";
const twins = DB.catalog.filter(x => {
if (x.id === r.id) return false;
const xm = String(x.model || "").toLowerCase();
if (xm === String(r.model || "").toLowerCase()) return true;
if (coreToken && coreToken.length >= 6 && xm.includes(coreToken)) return true;
if ((r.id === 2656 && x.id === 2657) || (r.id === 2657 && x.id === 2656)) return true;
if (cellCode && cellCode.length >= 6 && !cellCode.includes("Паспорт") && String(x.pmodel || "").includes(cellCode) && x.res === r.res) return true;
return false;
});
return twins.slice(0, 5);
}
function matchVideoBandwidthFilter(r, bwVal) {
if (!bwVal || bwVal === "all") return true;
const p = (String(r.ports || "") + " " + String(r.alttab || "") + " " + String(r.comm || "")).toLowerCase();
if (bwVal === "dp21_uhbr") {
return p.includes("dp 2.1") || p.includes("displayport 2.1") || p.includes("uhbr13") || p.includes("uhbr20") || p.includes("80 гбит") || p.includes("54 гбит");
}
if (bwVal === "hdmi21_48g") {
return (p.includes("hdmi 2.1") && !p.includes("только tmds")) || p.includes("48 гбит") || p.includes("48gbps") || p.includes("40 гбит");
}
if (bwVal === "no_dsc_native") {
return p.includes("без dsc") || p.includes("без сжатия dsc") || p.includes("uhbr20") || ((Number(r.max_hz) || 144) <= 180 && String(r.cat || "") !== "4K" && String(r.cat || "") !== "5K");
}
return true;
}
function buildOledCareAndCleaningGuideCardHtml(r) {
const ptype = String(r.ptype || "").toUpperCase();
const coat = String(r.coat || "").toLowerCase();
const isQdOled = ptype.includes("QD-OLED") || coat.includes("qd-oled");
const isWoled = ptype.includes("OLED") && !isQdOled;
const isGlossy = coat.includes("глянц") || coat.includes("glossy") || coat.includes("semi-glossy") || coat.includes("полуглянц");
const careTitle = isQdOled
? "Защита QD-OLED (Pixel Refresh каждые 4 ч, Logo/Taskbar Dimming, датчик присутствия)"
: (isWoled
? "Защита WOLED (Image Cleaning каждые 4 ч, Screen Move, Convex Subpixel Dimming)"
: "Долговечность подсветки ЖК / Mini-LED (0% риска выгорания статичного интерфейса)");
const careBody = (isQdOled || isWoled)
? "Не отключайте монитор от розетки 220 В сразу после выключения ПК — в первые 5–7 минут в режиме Standby автоматически выполняется быстрый цикл компенсации напряжения субпикселей (Pixel Cleaning). Для работы в ОС рекомендуется включить автоскрытие панели задач Windows и скринсейвер через 3 минуты."
: "Матрица на неорганических жидких кристаллах (IPS / VA / Mini-LED) не подвержена выгоранию статики: можно круглосуточно держать открытыми таблицы Excel, панели IDE, графики терминалов и статичные HUD-интерфейсы.";
const cleanTitle = isQdOled
? "Деликатная очистка полуглянцевого покрытия QD-OLED (Без спирта и нажима!):"
: (isGlossy
? "Очистка глянцевого покрытия (TrueBlack Glossy / Стекло):"
: "Очистка матового антибликового поляризатора (Matte 3H):");
const cleanBody = isQdOled
? "Поверхностный антирефлексный слой QD-OLED чувствителен к микроцарапинам и жировым разводам. Используйте ТОЛЬКО две новые бесшовные салфетки из плотной микрофибры (70% полиэстер / 30% полиамид) и дистиллированную воду (1-я салфетка слегка влажная без капель, 2-я — сухая для располировки без нажима). Категорически запрещены спирт, аммиак и бумажные салфетки."
: "Очищайте только при холодном выключенном экране бесшовной микрофиброй, слегка увлажнённой дистиллированной водой (или специальным нейтральным спреем для оптики 0% спирта), нанося жидкость на салфетку, а не на матрицу.";
return `<div class="oled-care-clean-card p-3 rounded-xl space-y-2 shadow-sm">
<div class="flex flex-wrap items-center justify-between gap-2">
<div class="oled-care-clean-title font-extrabold text-xs">Регламент защиты матрицы (OLED Care / Ресурс) и правила безопасной очистки покрытия (${r.coat})</div>
<span class="px-2 py-0.5 rounded text-[11px] font-bold bg-teal-600 text-white">${(isQdOled || isWoled) ? "Авто-очистка в Standby: 5–7 мин" : "Статика 24/7 без выгорания"}</span>
</div>
<div class="grid grid-cols-1 md:grid-cols-2 gap-2 text-[11px]">
<div class="oled-care-clean-subbox p-2 rounded-lg">
<div class="font-bold text-teal-700 dark:text-teal-400">${careTitle}</div>
<div class="mt-0.5">${careBody}</div>
</div>
<div class="oled-care-clean-subbox p-2 rounded-lg">
<div class="font-bold text-cyan-700 dark:text-cyan-400">${cleanTitle}</div>
<div class="mt-0.5">${cleanBody}</div>
</div>
</div>
</div>`;
}
function drawLabRealSizeRulerCanvas() {
const cnv = document.getElementById("cnvLabRealSizeRuler");
if (!cnv) return;
const ctx = cnv.getContext("2d");
const myDiag = Number((document.getElementById("selLabRulerMyDiag") || {}).value) || 27;
const mode = String((document.getElementById("selLabRulerOverlay") || {}).value || "sizes_compare");
const w = cnv.width, h = cnv.height;
ctx.fillStyle = "#020617";
ctx.fillRect(0, 0, w, h);
const screenWidthCm = myDiag === 24 ? 53.5 : (myDiag === 27 ? 59.8 : (myDiag === 32 ? 69.7 : 79.7));
const pxPerCm = w / screenWidthCm;
ctx.fillStyle = "#0f172a";
ctx.fillRect(0, 0, w, 34);
ctx.strokeStyle = "#14b8a6";
ctx.lineWidth = 1;
ctx.beginPath();
ctx.moveTo(0, 34);
ctx.lineTo(w, 34);
ctx.stroke();
for (let mm = 0; mm <= Math.ceil(screenWidthCm * 10); mm++) {
const x = Math.round((mm / 10) * pxPerCm);
if (x > w) break;
const isCm = mm % 10 === 0;
const isHalfCm = mm % 5 === 0 && !isCm;
const tickH = isCm ? 14 : (isHalfCm ? 9 : 5);
ctx.strokeStyle = isCm ? "#5eead4" : "#475569";
ctx.beginPath();
ctx.moveTo(x, 0);
ctx.lineTo(x, tickH);
ctx.stroke();
if (isCm && mm > 0) {
ctx.fillStyle = "#ccfbf1";
ctx.font = "bold 10px sans-serif";
ctx.fillText(`${mm / 10} см`, x - 12, 26);
}
}
if (mode === "a4_card") {
const a4W = Math.round(29.7 * pxPerCm);
const a4H = Math.min(h - 52, Math.round(21.0 * pxPerCm * 0.45));
ctx.fillStyle = "rgba(248, 250, 252, 0.92)";
ctx.fillRect(24, 44, a4W, a4H);
ctx.strokeStyle = "#38bdf8";
ctx.lineWidth = 2;
ctx.strokeRect(24, 44, a4W, a4H);
ctx.fillStyle = "#0f172a";
ctx.font = "bold 13px sans-serif";
ctx.fillText("Лист А4 (Альбомная ширина 29.7 см / 297 мм)", 36, 72);
ctx.font = "11px sans-serif";
ctx.fillText(`Занимает ${Math.round((29.7 / screenWidthCm) * 100)}% ширины вашего ${myDiag}″ экрана`, 36, 92);
const cardW = Math.round(8.56 * pxPerCm);
const cardH = Math.round(5.40 * pxPerCm * 0.65);
const cx = 44 + a4W;
ctx.fillStyle = "rgba(20, 184, 166, 0.25)";
ctx.fillRect(cx, 54, cardW, cardH);
ctx.strokeStyle = "#2dd4bf";
ctx.strokeRect(cx, 54, cardW, cardH);
ctx.fillStyle = "#5eead4";
ctx.font = "bold 11px sans-serif";
ctx.fillText("Карта ID-1 (85.6×54 мм)", cx + 8, 76);
ctx.fillStyle = "#cbd5e1";
ctx.font = "10px sans-serif";
ctx.fillText("Приложите карту для сверки 1:1", cx + 8, 94);
} else if (mode === "esports_24") {
const w24 = Math.round(54.3 * pxPerCm);
const x0 = Math.round((w - w24) / 2);
ctx.strokeStyle = "#f59e0b";
ctx.lineWidth = 2;
ctx.strokeRect(x0, 44, w24, h - 54);
ctx.fillStyle = "rgba(245, 158, 11, 0.14)";
ctx.fillRect(x0, 44, w24, h - 54);
ctx.fillStyle = "#fde68a";
ctx.font = "bold 13px sans-serif";
ctx.fillText(`Киберспортивное окно 24.5″ (ширина 54.3 см = ${Math.round((54.3 / screenWidthCm) * 100)}% ширины вашего ${myDiag}″ экрана)`, x0 + 16, 135);
} else {
const boxes = [
{ label: "34″ UltraWide 21:9 (79.7×33.5 см)", wCm: 79.7, color: "#a855f7" },
{ label: "31.5″ 16:9 4K (69.7×39.2 см)", wCm: 69.7, color: "#38bdf8" },
{ label: "27.0″ 16:9 QHD/4K (59.8×33.6 см)", wCm: 59.8, color: "#10b981" },
{ label: "24.5″ 16:9 FHD (54.3×30.5 см)", wCm: 54.3, color: "#f59e0b" }
];
boxes.forEach((b, idx) => {
const bw = Math.min(w - 20, Math.round(b.wCm * (w / 82)));
const bh = Math.round((h - 56) * (1 - idx * 0.12));
const bx = Math.round((w - bw) / 2);
const by = h - 8 - bh;
ctx.strokeStyle = b.color;
ctx.lineWidth = 2;
ctx.strokeRect(bx, by, bw, bh);
ctx.fillStyle = b.color;
ctx.font = "bold 11px sans-serif";
ctx.fillText(b.label, bx + 10, by + 18);
});
}
}
function isWideGamutPrintAndCinemaMonitor(r) {
return (Number(r.dci) || 0) >= 95 && (Number(r.argb) || 0) >= 95;
}
function updateWideGamutPrintBadge() {
const el = document.getElementById("lblWideGamutPrintCount");
if (el && typeof DB !== "undefined" && Array.isArray(DB.catalog)) {
el.textContent = String(DB.catalog.filter(isWideGamutPrintAndCinemaMonitor).length);
}
}
function isReleaseYear2026Monitor(r) {
return (Number(r.year) || 0) >= 2026;
}
function updateOnly2026Badge() {
const el = document.getElementById("lblOnly2026Count");
if (el && typeof DB !== "undefined" && Array.isArray(DB.catalog)) {
el.textContent = String(DB.catalog.filter(isReleaseYear2026Monitor).length);
}
}
function matchPipPbpModeFilter(r, pipVal) {
if (!pipVal || pipVal === "all") return true;
const hay = (String(r.osd || "") + " " + String(r.kvm || "") + " " + String(r.ports || "") + " " + String(r.comm || "")).toLowerCase();
const isUltrawideOr4K = (Number(r.diag) || 27) >= 31.5 || String(r.cat || "") === "UW" || String(r.cat || "") === "4K" || String(r.cat || "") === "5K";
const hasPipPbpText = hay.includes("pip") || hay.includes("pbp") || hay.includes("picture-by-picture") || hay.includes("picture-in-picture") || hay.includes("multi-view") || hay.includes("2 пк");
if (pipVal === "pbp_split") {
return hasPipPbpText || isUltrawideOr4K;
}
if (pipVal === "pip_overlay") {
return hasPipPbpText || isUltrawideOr4K || Boolean(r.has_kvm);
}
if (pipVal === "dual_pc_kvm") {
return Boolean(r.has_kvm) || (hasPipPbpText && (hay.includes("kvm") || hay.includes("usb-c") || hay.includes("type-c")));
}
return true;
}
function buildGpuRequirementAndVramCardHtml(r) {
const cat = String(r.cat || "2K");
const res = String(r.res || "");
const hz = Number(r.max_hz) || Number(r.hz) || 144;
const ports = String(r.ports || "").toLowerCase();
const isDp21 = ports.includes("dp 2.1") || ports.includes("uhbr");
let minVram = "8 ГБ VRAM";
let recVram = "12 ГБ VRAM";
let esportsGpu = "RTX 4060 / RX 7600 / RTX 5060";
let aaaGpu = "RTX 4070 Super / RTX 5070 / RX 9070";
let bwGbps = "18–25 Гбит/с (Без DSC)";
if (cat === "FHD") {
minVram = "8 ГБ VRAM";
recVram = "8–12 ГБ VRAM";
esportsGpu = hz >= 360 ? "RTX 4070 / RTX 5070 + CPU X3D (для 360–600 FPS)" : "RTX 4060 / RX 7600 / Arc B580";
aaaGpu = "RTX 4060 Ti / RTX 5060 Ti / RX 7700 XT";
bwGbps = hz >= 360 ? "24–32 Гбит/с (DP 1.4 HBR3)" : "12–18 Гбит/с (Без DSC)";
} else if (cat === "2K") {
minVram = "12 ГБ VRAM";
recVram = "12–16 ГБ VRAM";
esportsGpu = hz >= 300 ? "RTX 4070 Super / RTX 5070 / RX 9070 XT" : "RTX 4060 Ti / RX 7700 XT / RTX 5060 Ti";
aaaGpu = "RTX 4070 Ti Super / RTX 5070 Ti / RX 9070 XT (16 ГБ)";
bwGbps = hz >= 240 ? "32–48 Гбит/с (DP 1.4 DSC / HDMI 2.1)" : "22–28 Гбит/с (DP 1.4 HBR3)";
} else if (cat === "UW") {
minVram = "12 ГБ VRAM";
recVram = "16 ГБ VRAM";
esportsGpu = "RTX 4070 Super / RTX 5070 / RX 9070";
aaaGpu = "RTX 4080 Super / RTX 5070 Ti / RTX 5080 / RX 9070 XT";
bwGbps = "36–54 Гбит/с (DSC 1.2a / HDMI 2.1 48G)";
} else {
minVram = "16 ГБ VRAM";
recVram = "16–24 ГБ VRAM";
esportsGpu = "RTX 4070 Ti Super / RTX 5070 Ti / RX 9070 XT";
aaaGpu = "RTX 4080 Super / RTX 4090 / RTX 5080 / RTX 5090 (DLSS 4 / FSR 4)";
bwGbps = isDp21 ? "64–80 Гбит/с (DP 2.1 UHBR13.5 / UHBR20)" : "48–64 Гбит/с (DP 1.4 DSC 1.2a / HDMI 2.1)";
}
return `<div class="gpu-vram-card p-3 rounded-xl space-y-2 shadow-sm">
<div class="flex flex-wrap items-center justify-between gap-2">
<div class="gpu-vram-title font-extrabold text-xs">Требования к видеокарте (GPU &amp; VRAM) и полосе пропускания под ${res} @ ${hz} Гц</div>
<span class="px-2 py-0.5 rounded text-[11px] font-bold bg-blue-600 text-white">Рекомендуемый буфер: ${recVram} (мин. ${minVram})</span>
</div>
<div class="grid grid-cols-1 md:grid-cols-3 gap-2 text-[11px]">
<div class="gpu-vram-subbox p-2 rounded-lg">
<div class="font-bold text-blue-700 dark:text-blue-400">Киберспорт (${hz} FPS в CS2 / Valorant):</div>
<div class="mt-0.5">Ориентир GPU: <strong>${esportsGpu}</strong> (при частоте ≥300 Гц критичен процессор уровня Ryzen 7 7800X3D / 9800X3D).</div>
</div>
<div class="gpu-vram-subbox p-2 rounded-lg">
<div class="font-bold text-indigo-700 dark:text-indigo-400">AAA-игры на Ультра + RT (${res}):</div>
<div class="mt-0.5">Ориентир GPU: <strong>${aaaGpu}</strong> (с поддержкой генерации кадров DLSS 4 / FSR 4 и запасом памяти <strong>${recVram}</strong>).</div>
</div>
<div class="gpu-vram-subbox p-2 rounded-lg">
<div class="font-bold text-emerald-700 dark:text-emerald-400">Поток видеосигнала (10-bit RGB):</div>
<div class="mt-0.5">Полоса: <strong>~${bwGbps}</strong>. Подключайте комплектным кабелем DP / HDMI 2.1 напрямую в первый слот видеокарты.</div>
</div>
</div>
</div>`;
}
function drawLabBitDepthRampCanvas() {}
function isSilentFanlessMonitor(r) {
const s = (String(r.bit_pwm || "") + " " + String(r.pwr || "") + " " + String(r.comm || "")).toLowerCase();
if (s.includes("активный кулер") || s.includes("активное охлаждение") || s.includes("есть вентилятор") || s.includes("шум кулера")) {
return false;
}
return true;
}
function updateSilentFanlessBadge() {
const el = document.getElementById("lblSilentFanlessCount");
if (el && typeof DB !== "undefined" && Array.isArray(DB.catalog)) {
el.textContent = String(DB.catalog.filter(isSilentFanlessMonitor).length);
}
}
function buildMonitorForumAndTelegramPostText(r) {
if (!r) return "";
const stLinks = (r.stores || []).map(s => `${normalizeStoreBadgeLabel(s.name, s.url)}: ${s.url}`).join(" | ") || "Прямые ссылки уточняются";
const revLine = r.rev_url ? `${r.rev_auth}: ${r.rev_url}` : "Ожидается лабораторный замер";
return [
`**${r.brand} — ${r.model}** (${r.year} г., Тир: ${r.tier})`,
`• **Экран и частота:** ${r.diag}″ ${r.res} (${r.aspect || "16:9"}) • ${r.hz} Гц`,
`• **Матрица [CELL/LCM]:** ${r.ptype} — ${r.pmodel}`,
`• **Покрытие и субпиксели:** ${r.coat} | ${r.subp}`,
`• **Реальный отклик и разгон:** GtG 80%: ${r.gtg80} мс | GtG 100%: ${r.gtg100} мс (Лучший Overdrive: ${r.od})`,
`• **Яркость и Контраст:** Контраст ${r.cr >= 100000 ? "∞:1 (OLED)" : r.cr + ":1"} | SDR ${r.sdr_min}–${r.sdr_max} нит | HDR пик ${r.hdr} нит (Зон FALD: ${r.zones >= 100000 ? "Попиксельно OLED" : r.zones})`,
`• **Порты и функции:** ${r.ports} | ${r.kvm}`,
`• **Итоговая цена «на руки»:** ${r.hand.toLocaleString("ru-RU")} ₽ (витрина: ${r.rub.toLocaleString("ru-RU")} ₽, пошлина РФ: +${r.duty.toLocaleString("ru-RU")} ₽)`,
`• **Где купить (прямые карточки):** ${stLinks}`,
`• **Обзор / Тест:** ${revLine}`,
"",
`[b]BBCode для 4PDA / IXBT / Overclockers:[/b]`,
`[b]${r.brand} — ${r.model}[/b] [${r.tier}] | ${r.diag}″ ${r.res} @ ${r.hz} Гц | Панель: [i]${r.pmodel}[/i] | GtG 80%: [b]${r.gtg80} мс[/b] (OD: ${r.od}) | SDR/HDR: ${r.sdr_max}/${r.hdr} нит | Цена на руки: [b]${r.hand.toLocaleString("ru-RU")} ₽[/b]`
].join("\r\n");
}
function estimateMonitorNetWeightKg(r) {
const d = Number(r.diag) || 27;
const isOled = String(r.ptype || "").toUpperCase().includes("OLED");
const isMiniLed = (Number(r.zones) || 0) >= 300 && !isOled;
if (d <= 18) return 1.1;
if (d <= 25) return isOled ? 3.6 : 3.4;
if (d <= 28) return isMiniLed ? 5.1 : (isOled ? 4.3 : 4.2);
if (d <= 33) return isMiniLed ? 6.8 : (isOled ? 5.9 : 6.1);
if (d <= 39) return 6.9;
return 9.2;
}
function matchVesaMountFilter(r, vesaVal) {
if (!vesaVal || vesaVal === "all") return true;
const e = (String(r.ergo || "") + " " + String(r.comm || "") + " " + String(r.model || "")).toLowerCase();
const netKg = estimateMonitorNetWeightKg(r);
const isRecessed = e.includes("стойки") || e.includes("standoff") || e.includes("проставк") || e.includes("ниша") || e.includes("адаптер vesa") ||
["msi", "samsung", "alienware", "xiaomi", "redmi", "titan army", "innocn", "ktc"].includes(String(r.brand || "").toLowerCase());
if (vesaVal === "flat_100") {
return !isRecessed && (e.includes("100x100") || e.includes("100×100") || e.includes("vesa"));
}
if (vesaVal === "standoffs_inc") {
return isRecessed;
}
if (vesaVal === "light_arm_45") {
return netKg <= 4.8;
}
if (vesaVal === "heavy_arm_70") {
return netKg >= 5.8 || (Number(r.diag) || 27) >= 31.5;
}
return true;
}
function computeMonitorPowerProfile(r) {
const d = Number(r.diag) || 27;
const hz = Number(r.hz) || 144;
const ptype = String(r.ptype || "").toUpperCase();
const isOled = ptype.includes("OLED");
const isMiniLed = (Number(r.zones) || 0) >= 300 && !isOled;
const areaFactor = Math.pow(d / 27, 1.35);
const hzFactor = 1 + Math.max(0, (hz - 144) / 600);
const sdrWatts = Math.round((isOled ? 34 : (isMiniLed ? 38 : 26)) * areaFactor * hzFactor);
const hdrWatts = Math.round((isOled ? 68 : (isMiniLed ? 92 : 44)) * areaFactor * hzFactor);
const mixWatts = Math.round(sdrWatts * 0.7 + hdrWatts * 0.3);
return { sdrWatts, hdrWatts, mixWatts, netKg: estimateMonitorNetWeightKg(r) };
}
window.recalcModalPowerCard = function(id) {
const r = DB.catalog.find(x => x.id === id);
if (!r) return;
const p = computeMonitorPowerProfile(r);
const selEl = document.getElementById("selModalPowerMode_" + id);
const hrsEl = document.getElementById("inpModalPowerHours_" + id);
const tarEl = document.getElementById("inpModalPowerTariff_" + id);
if (!selEl || !hrsEl || !tarEl) return;
const watts = Math.max(5, Number(selEl.value) || p.mixWatts);
const hrs = Math.max(1, Math.min(24, Number(hrsEl.value) || 8));
const tariff = Math.max(0.5, Math.min(50, Number(tarEl.value) || 6.5));
const annualKwh = Math.round((watts * hrs * 365) / 100) / 10;
const annualRub = Math.round(annualKwh * tariff);
const btu = Math.round(watts * 3.412);
const bdgEl = document.getElementById("bdgModalPowerAnnual_" + id);
const thEl = document.getElementById("valModalPowerThermal_" + id);
if (bdgEl) bdgEl.textContent = `За год: ~${annualRub.toLocaleString("ru-RU")} ₽ (${annualKwh} кВт·ч/год)`;
if (thEl) thEl.textContent = `~${watts} Вт (${btu} BTU/ч) • Вес без лапы: ~${p.netKg} кг`;
};
let lab22ReactionState = "idle"; // idle | waiting | ready | result | early
let lab22ReactionTimer = null;
let lab22ReactionGreenTs = 0;
let lab22ReactionHistoryMs = [188, 179, 184];
function drawLabReactionLagCanvas(lastMs) {
const cnv = document.getElementById("cnvLabReactionLag");
if (!cnv) return;
const ctx = cnv.getContext("2d");
const w = cnv.width, h = cnv.height;
ctx.fillStyle = "#020617";
ctx.fillRect(0, 0, w, h);
const padW = 370;
let padBg = "#1e293b";
let padBorder = "#475569";
let mainTitle = "Нажмите сюда или «Начать замер»";
let subTitle = "Кликните мгновенно, когда поле станет ЗЕЛЁНЫМ";
if (lab22ReactionState === "waiting") {
padBg = "#7f1d1d";
padBorder = "#ef4444";
mainTitle = "ЖДИТЕ ЗЕЛЁНЫЙ СИГНАЛ...";
subTitle = "Не нажимайте раньше времени!";
} else if (lab22ReactionState === "ready") {
padBg = "#065f46";
padBorder = "#10b981";
mainTitle = "ЖМИТЕ СЕЙЧАС! (КЛИК)";
subTitle = "Идёт отсчёт миллисекунд...";
} else if (lab22ReactionState === "early") {
padBg = "#78350f";
padBorder = "#f59e0b";
mainTitle = "Фальстарт! Слишком рано";
subTitle = "Нажмите ещё раз, чтобы повторить попытку";
} else if (lab22ReactionState === "result" && lastMs) {
padBg = "#1e1b4b";
padBorder = "#818cf8";
mainTitle = `Ваша реакция: ${lastMs.toFixed(1)} мс`;
const avgMs = lab22ReactionHistoryMs.reduce((a, b) => a + b, 0) / Math.max(1, lab22ReactionHistoryMs.length);
subTitle = `Среднее за ${lab22ReactionHistoryMs.length} попыток: ${avgMs.toFixed(1)} мс (Клик — ещё раз)`;
}
ctx.fillStyle = padBg;
ctx.fillRect(10, 10, padW, h - 20);
ctx.strokeStyle = padBorder;
ctx.lineWidth = 2;
ctx.strokeRect(10, 10, padW, h - 20);
ctx.fillStyle = "#ffffff";
ctx.font = "bold 16px sans-serif";
ctx.fillText(mainTitle, 26, 110);
ctx.fillStyle = "#cbd5e1";
ctx.font = "12px sans-serif";
ctx.fillText(subTitle, 26, 136);
const avgVal = Math.round(lab22ReactionHistoryMs.reduce((a, b) => a + b, 0) / Math.max(1, lab22ReactionHistoryMs.length));
ctx.fillStyle = "#94a3b8";
ctx.font = "11px sans-serif";
ctx.fillText(`База для расчёта графиков справа: ${avgVal} мс`, 26, 215);
const rx0 = padW + 28;
const rw = w - rx0 - 14;
ctx.fillStyle = "#f8fafc";
ctx.font = "bold 12px sans-serif";
ctx.fillText("Полная задержка выстрела (Реакция + Шаг кадра + GtG матрицы):", rx0, 26);
const tiers = [
{ label: "60 Гц Офис IPS (16.7 мс кадр + 6.0 мс GtG)", addMs: 22.7, color: "#ef4444" },
{ label: "144 Гц Бюджет IPS (6.9 мс кадр + 4.2 мс GtG)", addMs: 11.1, color: "#f59e0b" },
{ label: "240 Гц Fast IPS (4.2 мс кадр + 2.2 мс GtG)", addMs: 6.4, color: "#38bdf8" },
{ label: "360 Гц QD-OLED (2.8 мс кадр + 0.3 мс GtG)", addMs: 3.1, color: "#a855f7" },
{ label: "500–540 Гц OLED / TN (1.9 мс кадр + 0.3 мс GtG)", addMs: 2.2, color: "#10b981" }
];
tiers.forEach((t, idx) => {
const y = 44 + idx * 40;
const tot = avgVal + t.addMs;
const barMaxW = rw - 10;
const barW = Math.min(barMaxW, Math.round((tot / (avgVal + 30)) * barMaxW));
ctx.fillStyle = "#1e293b";
ctx.fillRect(rx0, y, barMaxW, 28);
ctx.fillStyle = t.color;
ctx.fillRect(rx0, y, barW, 28);
ctx.fillStyle = "#ffffff";
ctx.font = "bold 11px sans-serif";
ctx.fillText(`${t.label} → Итого: ${tot.toFixed(1)} мс (+${t.addMs.toFixed(1)} мс монитор)`, rx0 + 10, y + 18);
});
}
function triggerLabReactionTestClick(e) {
if (e && e.target && e.target.id === "cnvLabReactionLag" && typeof e.clientX === "number") {
const rect = e.target.getBoundingClientRect();
const mx = ((e.clientX - rect.left) / Math.max(1, rect.width)) * e.target.width;
if (mx > 385) return;
}
if (lab22ReactionState === "idle" || lab22ReactionState === "result" || lab22ReactionState === "early") {
lab22ReactionState = "waiting";
drawLabReactionLagCanvas();
if (lab22ReactionTimer) clearTimeout(lab22ReactionTimer);
const delay = 1200 + Math.floor(Math.random() * 1800);
lab22ReactionTimer = setTimeout(() => {
lab22ReactionState = "ready";
lab22ReactionGreenTs = performance.now();
drawLabReactionLagCanvas();
}, delay);
} else if (lab22ReactionState === "waiting") {
if (lab22ReactionTimer) { clearTimeout(lab22ReactionTimer); lab22ReactionTimer = null; }
lab22ReactionState = "early";
drawLabReactionLagCanvas();
} else if (lab22ReactionState === "ready") {
const elapsed = Math.max(80, performance.now() - lab22ReactionGreenTs);
lab22ReactionHistoryMs.push(elapsed);
if (lab22ReactionHistoryMs.length > 8) lab22ReactionHistoryMs.shift();
lab22ReactionState = "result";
drawLabReactionLagCanvas(elapsed);
}
}
function hasHardwareBfiStrobe(r) {
const b = String(r.bfi || "").toLowerCase();
if (!b || b.startsWith("нет") || b.includes("нет bfi") || b.includes("без bfi")) return false;
return b.includes("dyac") || b.includes("ulmb") || b.includes("pulsar") || b.includes("elmb") || b.includes("mprt") || b.includes("aim stabilizer") || b.includes("bfi") || b.includes("строб");
}
function updateBfiStrobeBadge() {
const el = document.getElementById("lblBfiStrobeCount");
if (el && typeof DB !== "undefined" && Array.isArray(DB.catalog)) {
el.textContent = String(DB.catalog.filter(hasHardwareBfiStrobe).length);
}
}
function renderFilteredCohortSummaryBar(filtered) {
const bar = document.getElementById("divFilteredCohortSummaryBar");
if (!bar) return;
if (!filtered || !filtered.length) {
bar.innerHTML = `<div class="font-bold text-amber-300">По текущим фильтрам не найдено ни одной модели. Нажмите «Сбросить все фильтры», чтобы вернуться ко всей базе (202 модели).</div>`;
return;
}
const hands = filtered.map(x => Number(x.hand) || 0).filter(v => v > 0).sort((a, b) => a - b);
const minHand = hands[0] || 0;
const maxHand = hands[hands.length - 1] || 0;
const medHand = hands[Math.floor(hands.length / 2)] || 0;
const avgGtg = (filtered.reduce((s, x) => s + (Number(x.gtg80) || 4), 0) / filtered.length).toFixed(2);
const avgHz = Math.round(filtered.reduce((s, x) => s + (Number(x.hz) || 144), 0) / filtered.length);
const tierRank = { "Тир S+": 6, "Тир S": 5, "Тир A+": 4, "Тир A": 3, "Тир B": 2, "Тир C": 1, "Тир E": 0 };
const bestPick = [...filtered].sort((a, b) => {
const tDiff = (tierRank[b.tier] || 0) - (tierRank[a.tier] || 0);
if (tDiff !== 0) return tDiff;
return (Number(a.hand) || 999999) - (Number(b.hand) || 999999);
})[0];
bar.innerHTML = `
<div class="flex flex-wrap items-center gap-3">
<span class="px-2.5 py-1 rounded-lg bg-indigo-600/90 font-extrabold text-white">Выборка: ${filtered.length} из ${DB.catalog.length} (${Math.round((filtered.length / DB.catalog.length) * 100)}%)</span>
<span>Цена «на руки»: <strong>от ${minHand.toLocaleString("ru-RU")} ₽</strong> • медиана <strong>${medHand.toLocaleString("ru-RU")} ₽</strong> • до <strong>${maxHand.toLocaleString("ru-RU")} ₽</strong></span>
<span class="hidden sm:inline">Средние по выборке: <strong>${avgHz} Гц</strong> • GtG 80%: <strong>${avgGtg} мс</strong></span>
</div>
<div class="flex flex-wrap items-center gap-2">
<button type="button" onclick="openModelModal(${bestPick.id})" class="px-3 py-1 rounded-lg bg-emerald-500 hover:bg-emerald-400 text-slate-950 font-extrabold text-[11px] transition shadow-sm" title="Открыть паспорт лучшего монитора в текущей отфильтрованной выборке по соотношению Тир / Цена">Топ выборки: ${bestPick.brand} ${bestPick.model} (${bestPick.hand.toLocaleString("ru-RU")} ₽)</button>
${filtered.length >= 2 ? `<button type="button" onclick="compareCohortTop3Models()" class="px-2.5 py-1 rounded-lg bg-amber-400 hover:bg-amber-300 text-slate-950 font-extrabold text-[11px] transition shadow-sm" title="Загрузить до 4 лучших мониторов из текущей отфильтрованной выборки сразу на вкладку 3. Сравнение в 1 клик">Сравнить Топ-${Math.min(4, filtered.length)} выборки</button>` : ""}
</div>
`;
}
window.recalcModalBonusCard = function(id, manualInput) {
const r = DB.catalog.find(x => x.id === id);
if (!r) return;
const baseHand = Number(r.hand) || Number(r.rub) || 25000;
const selEl = document.getElementById("selModalBonusProg_" + id);
const bonusEl = document.getElementById("inpModalBonusRub_" + id);
const cbEl = document.getElementById("inpModalCashbackPct_" + id);
if (!bonusEl || !cbEl) return;
if (!manualInput && selEl) {
const opt = selEl.options[selEl.selectedIndex];
const pct = Number(opt ? opt.getAttribute("data-pct") : 0) || 0;
if (pct > 0) {
bonusEl.value = String(Math.round((baseHand * (pct / 100)) / 100) * 100);
}
}
const bonusRub = Math.max(0, Math.min(baseHand, Number(bonusEl.value) || 0));
const cbPct = Math.max(0, Math.min(50, Number(cbEl.value) || 0));
const afterBonus = Math.max(0, baseHand - bonusRub);
const cashbackRub = Math.round(afterBonus * (cbPct / 100));
const netPrice = Math.max(0, afterBonus - cashbackRub);
const totalSaved = baseHand - netPrice;
const rubPerHz = Math.round(netPrice / Math.max(60, Number(r.hz) || 60));
const netEl = document.getElementById("valModalNetPrice_" + id);
const metaEl = document.getElementById("valModalNetMeta_" + id);
const bdgEl = document.getElementById("bdgModalNetSaving_" + id);
if (netEl) netEl.textContent = netPrice.toLocaleString("ru-RU") + " ₽";
if (metaEl) metaEl.textContent = `Кэшбэк: −${cashbackRub.toLocaleString("ru-RU")} ₽ • ~${rubPerHz} ₽ за 1 Гц`;
if (bdgEl) bdgEl.textContent = `Общая выгода: −${totalSaved.toLocaleString("ru-RU")} ₽ (${Math.round((totalSaved / Math.max(1, baseHand)) * 100)}%)`;
};
function hasRetailPixelCheckStore(r) {
const stores = Array.isArray(r.stores) ? r.stores : [];
return stores.some(s => {
const u = String(s.url || "").toLowerCase();
const n = String(s.name || "").toLowerCase();
return u.includes("regard.ru") || u.includes("dns-shop.ru") || u.includes("citilink.ru") || u.includes("onlinetrade.ru") ||
n.includes("регард") || n.includes("dns") || n.includes("ситилинк") || n.includes("онлайнтрейд");
});
}
function updateRetailPixelCheckBadge() {
const el = document.getElementById("lblRetailPixelCheckCount");
if (el && typeof DB !== "undefined" && Array.isArray(DB.catalog)) {
el.textContent = String(DB.catalog.filter(hasRetailPixelCheckStore).length);
}
}
function drawLabFontScalingPpiCanvas() {}
function matchUsbCPdWattFilter(r, usbVal) {
if (!usbVal || usbVal === "all") return true;
const p = (String(r.ports || "") + " " + String(r.ergo || "") + " " + String(r.osd || "") + " " + String(r.comm || "")).toLowerCase();
if (usbVal === "pd_65_140") {
return /usb-c[^,;]*?(60|65|80|85|90|96|98|100|140)\s*(w|вт)/i.test(p) || p.includes("65w") || p.includes("65 вт") || p.includes("90w") || p.includes("90 вт") || p.includes("96w") || p.includes("100w") || p.includes("140w");
}
if (usbVal === "dp_alt_15_45") {
return p.includes("usb-c") || p.includes("type-c") || p.includes("dp alt");
}
if (usbVal === "kvm_hub") {
return p.includes("kvm") || p.includes("usb-хаб") || p.includes("usb hub") || p.includes("2x usb") || p.includes("3x usb") || p.includes("4x usb");
}
return true;
}
function findBestCheaperPeerMonitor(r) {
if (!r || typeof DB === "undefined" || !Array.isArray(DB.catalog)) return null;
const tierRank = { "Тир S+": 6, "Тир S": 5, "Тир A+": 4, "Тир A": 3, "Тир B": 2, "Тир C": 1, "Тир E": 0 };
const curHand = Number(r.hand) || 999999;
const curHz = Number(r.hz) || 60;
const candidates = DB.catalog.filter(x =>
x.id !== r.id &&
x.res === r.res &&
Number(x.hand) < curHand &&
Number(x.hz) >= Math.min(curHz, Math.round(curHz * 0.85)) &&
!String(x.tier || "").includes("Тир E")
);
if (!candidates.length) {
const fallback = DB.catalog.filter(x => x.id !== r.id && x.res === r.res && Number(x.hand) < curHand && !String(x.tier || "").includes("Тир E"));
if (!fallback.length) return null;
fallback.sort((a, b) => (tierRank[b.tier] || 0) - (tierRank[a.tier] || 0) || (Number(a.gtg80) || 99) - (Number(b.gtg80) || 99));
return fallback[0];
}
candidates.sort((a, b) => {
const tDiff = (tierRank[b.tier] || 0) - (tierRank[a.tier] || 0);
if (tDiff !== 0) return tDiff;
const gDiff = (Number(a.gtg80) || 99) - (Number(b.gtg80) || 99);
if (Math.abs(gDiff) > 0.3) return gDiff;
return (Number(a.hand) || 0) - (Number(b.hand) || 0);
});
return candidates[0];
}
function matchStorePlatformFilter(r, storeVal) {
if (!storeVal || storeVal === "all") return true;
const stores = Array.isArray(r.stores) ? r.stores : [];
if (!stores.length) return false;
return stores.some(s => {
const u = String(s.url || "").toLowerCase();
const n = String(s.name || "").toLowerCase();
if (storeVal === "regard") return u.includes("regard.ru") || n.includes("регард");
if (storeVal === "dns") return u.includes("dns-shop.ru") || n.includes("dns");
if (storeVal === "citilink") return u.includes("citilink.ru") || n.includes("ситилинк");
if (storeVal === "onlinetrade") return u.includes("onlinetrade.ru") || n.includes("онлайнтрейд") || n.includes("онлайн трейд");
if (storeVal === "ozon") return u.includes("ozon.ru") || n.includes("ozon");
if (storeVal === "wb") return u.includes("wildberries.ru") || n.includes("wildberries") || n.includes("wb");
if (storeVal === "ym") return u.includes("market.yandex.ru") || n.includes("маркет");
if (storeVal === "ali") return u.includes("aliexpress.ru") || n.includes("aliexpress");
return false;
});
}
let ablAutoTimer = null;
const ABL_STEP_SEQ = [2, 5, 10, 25, 50, 75, 100];
let ablStepIdx = 0;
function drawLabAblWindowSizerCanvas() {}
function buildCompareSummaryCheatSheetText() {
const list = DB.catalog.filter(x => compareIds.has(x.id));
if (!list.length) return "";
const lines = [
"====================================================================",
"ШПАРГАЛКА СРАВНЕНИЯ МОНИТОРОВ В ЛОБ (monitor_full_database )",
"====================================================================",
`Выбрано моделей для сравнения: ${list.length}`,
""
];
list.forEach((r, idx) => {
const stLinks = (r.stores || []).map(s => `${normalizeStoreBadgeLabel(s.name, s.url)}: ${s.url}`).join(" | ") || "Нет прямых ссылок";
lines.push(`${idx + 1}. ${r.brand} — ${r.model} [${r.tier}]`);
lines.push(` • Экран: ${r.diag}″ ${r.res} • ${r.hz} Гц • Матрица: ${r.ptype} (${r.pmodel})`);
lines.push(` • Отклик и Яркость: GtG 80% ${r.gtg80} мс | SDR ${r.sdr_max} нит | HDR Пик ${r.hdr} нит | Зон FALD: ${r.zones}`);
lines.push(` • Покрытие и Порты: ${r.coat} | ${r.ports}`);
lines.push(` • Итоговая цена «на руки»: ${r.hand.toLocaleString("ru-RU")} ₽ (витрина: ${r.rub.toLocaleString("ru-RU")} ₽, пошлина: +${r.duty.toLocaleString("ru-RU")} ₽)`);
lines.push(` • Прямые карточки магазинов: ${stLinks}`);
if (r.rev_url) lines.push(` • Лабораторный обзор (${r.rev_auth}): ${r.rev_url}`);
lines.push("");
});
lines.push("Чек-лист при получении в ПВЗ:");
lines.push("1. Сверьте ревизию панели в сервисном меню (вкладка №8) с заявленной в паспорте.");
lines.push("2. Запустите встроенный Офлайн-тест (11 режимов) или Стенд №19 (Сетка секторов A1–H6) для проверки на битые пиксели.");
lines.push("3. Проверьте кабель питания и комплектные кабели DP / HDMI / USB-C по чек-листу карточки.");
return lines.join("\r\n");
}
let photoGridMarkers = [];
function getSectorCodeFromCoords(x, y, w, h) {
const cols = ["A", "B", "C", "D", "E", "F", "G", "H"];
const cIdx = Math.min(7, Math.max(0, Math.floor((x / Math.max(1, w)) * 8)));
const rIdx = Math.min(5, Math.max(0, Math.floor((y / Math.max(1, h)) * 6))) + 1;
return `${cols[cIdx]}${rIdx}`;
}
function drawLabPixelGridPhotoCanvas() {
const cnv = document.getElementById("cnvLabPixelGridPhoto");
if (!cnv) return;
const ctx = cnv.getContext("2d");
const bg = (document.getElementById("selLabPhotoBg") || {}).value || "#000000";
const showGrid = (document.getElementById("chkLabPhotoGrid") || {}).checked !== false;
const w = cnv.width, h = cnv.height;
ctx.fillStyle = bg;
ctx.fillRect(0, 0, w, h);
const isLightBg = bg === "#ffffff" || bg === "#00ff00";
if (showGrid) {
const cols = ["A", "B", "C", "D", "E", "F", "G", "H"];
const cw = w / 8;
const rh = h / 6;
ctx.strokeStyle = isLightBg ? "rgba(15, 23, 42, 0.28)" : "rgba(248, 250, 252, 0.25)";
ctx.lineWidth = 1;
ctx.font = "bold 11px monospace";
ctx.fillStyle = isLightBg ? "rgba(15, 23, 42, 0.55)" : "rgba(248, 250, 252, 0.55)";
for (let c = 0; c < 8; c++) {
for (let r = 0; r < 6; r++) {
const x0 = Math.round(c * cw);
const y0 = Math.round(r * rh);
ctx.strokeRect(x0, y0, Math.round(cw), Math.round(rh));
ctx.fillText(`${cols[c]}${r + 1}`, x0 + 6, y0 + 14);
}
}
}
photoGridMarkers.forEach((m, idx) => {
ctx.strokeStyle = isLightBg ? "#dc2626" : "#facc15";
ctx.lineWidth = 2.5;
ctx.beginPath();
ctx.arc(m.x, m.y, 18, 0, Math.PI * 2);
ctx.stroke();
ctx.beginPath();
ctx.moveTo(m.x - 26, m.y); ctx.lineTo(m.x - 12, m.y);
ctx.moveTo(m.x + 12, m.y); ctx.lineTo(m.x + 26, m.y);
ctx.moveTo(m.x, m.y - 26); ctx.lineTo(m.x, m.y - 12);
ctx.moveTo(m.x, m.y + 12); ctx.lineTo(m.x, m.y + 26);
ctx.stroke();
ctx.fillStyle = isLightBg ? "#991b1b" : "#fef08a";
ctx.font = "bold 12px Inter, sans-serif";
ctx.fillText(`#${idx + 1} [${m.sector}]`, Math.min(w - 75, m.x + 22), Math.max(16, m.y - 6));
});
const btnClr = document.getElementById("btnClearPhotoMarkers");
if (btnClr) btnClr.textContent = `Очистить маркеры (${photoGridMarkers.length})`;
}
function openModelModal(id) {
currentModalModelId = id;
const r = DB.catalog.find(x => x.id === id);
if (!r) return;
pushRecentlyViewedMonitor(r.id);
if (typeof window.__recordRecentMonitor === "function") window.__recordRecentMonitor(r.id);
document.getElementById("mdlTitle").textContent = `${r.brand} — ${r.model} (${r.year} г., ${r.rel_date || ""})`;
const _cmpBtnHdr = document.getElementById("btnModalCompareToggle");
if (_cmpBtnHdr) _cmpBtnHdr.textContent = compareIds.has(r.id) ? "В сравнении" : "Сравнить";
const _issHdr = document.getElementById("lnkModalReportIssueHdr");
if (_issHdr) _issHdr.href = "https://github.com/tapocket/monitor_full_database/issues/new?template=fix-error.yml&title=" + encodeURIComponent("[Ошибка] " + (r.brand || "") + " " + (r.model || ""));
const _mdlVpRub = Number(r.price_verified_rub || 0);
const _mdlVpPrev = Number(r.price_prev_rub || 0);
const _mdlVpDateRaw = String(r.price_checked_at || "");
const _mdlVpDateFmt = /^\d{4}-\d{2}-\d{2}$/.test(_mdlVpDateRaw) ? _mdlVpDateRaw.split("-").reverse().join(".") : _mdlVpDateRaw;
const _mdlVpStore = String(r.price_store || (Array.isArray(r.stores) && r.stores[0] ? r.stores[0].name : "РФ"));
const _mdlVpMin = Number(r.price_min_rub || 0);
const _mdlVpMax = Number(r.price_max_rub || 0);
const _mdlVpRange = (_mdlVpMin > 0 && _mdlVpMax > _mdlVpMin) ? ` • диапазон: ${_mdlVpMin.toLocaleString("ru-RU")}–${_mdlVpMax.toLocaleString("ru-RU")} ₽` : "";
const _mdlVpDelta = (_mdlVpRub > 0 && _mdlVpPrev > 0 && _mdlVpPrev !== _mdlVpRub)
? (_mdlVpRub < _mdlVpPrev ? ` <span class="text-emerald-600 dark:text-emerald-400 font-semibold" title="Снижение (было ${_mdlVpPrev.toLocaleString("ru-RU")} ₽)">↓</span>` : ` <span class="text-slate-500 dark:text-slate-400 font-semibold" title="Повышение (было ${_mdlVpPrev.toLocaleString("ru-RU")} ₽)">↑</span>`)
: "";
const dutyLine = !(Number(r.hand) > 0)
? (hasDirectStoreCard(r) && _mdlVpRub > 0 ? `<strong>${_mdlVpRub.toLocaleString("ru-RU")} ₽</strong>${_mdlVpDelta} (${_mdlVpStore}${_mdlVpDateFmt ? " • пров. " + _mdlVpDateFmt : ""}${_mdlVpRange})` : hasDirectStoreCard(r) ? `<strong>0 ₽</strong> — цена уточняется по прямой ссылке магазина` : `<strong>0 ₽</strong> — нет прямой ссылки на магазин`)
: (r.duty > 0
? `Цена витрины: <strong>${r.rub.toLocaleString("ru-RU")} ₽</strong> ($${r.usd} / ¥${r.cny}) + Таможенная пошлина РФ (>200€): <strong>+${r.duty.toLocaleString("ru-RU")} ₽</strong> = <strong>${r.hand.toLocaleString("ru-RU")} ₽ ИТОГО «НА РУКИ»</strong>`
: `<strong>${r.rub.toLocaleString("ru-RU")} ₽</strong> ($${r.usd} / ¥${r.cny}) — Пошлина РФ: 0 ₽ (Итого на руки: ${r.hand.toLocaleString("ru-RU")} ₽)`);
const revHtml = r.rev_url
? `<a href="${r.rev_url}" target="_blank" rel="noopener" class="text-blue-600 font-bold hover:underline">${r.rev_auth} (${r.rev_url})</a>`
: `<span class="text-slate-500">${r.rev_auth || "Нет обзора (Ожидается лабораторный тест)"}</span>`;
const rows = [
["1–2. Бренд, Модель и Региональная версия [CN] ↔ [Global/RU]", `<strong>${r.brand} — ${r.model}</strong> • <span class="text-blue-700 font-semibold">${r.reg}</span>`],
["3. OEM-завод (ODM-платформа) и прямые клоны (Близнецы)", r.oem],
["4–5. Год выпуска и Дата релиза / внесения в базу", `${r.year} г. (${r.rel_date || "—"})`],
["6–7. Итоговый Тир-грейд и Статус верификации данных", `<strong>${r.tier}</strong> • ${r.ver}`],
["8. Профиль целевого назначения (Сценарии использования)", r.use],
["9–12. Диагональ, Соотношение сторон, Разрешение и Герцовка", `<strong>${r.diag}"</strong> (${r.aspect || "16:9"}) • <strong>${r.res}</strong> • <strong>${r.hz} Гц</strong> (макс. ${r.max_hz} Гц)`],
["13–15. Реальный отклик (GtG 80% / 100%) и Overshoot", `<strong>GtG 80%: ${r.gtg80} мс | GtG 100%: ${r.gtg100} мс</strong> — ${r.gtg_desc || ""}`],
["16. Зависимость скорости матрицы от прогрева (Температурный дрейф)", r.temp_drift || "—"],
["17. Лучший профиль разгона (Best Overdrive)", `<strong>${r.od}</strong>`],
["18. Задержка ввода (Signal Processing Lag скалера и задержка FALD)", r.in_lag],
["19. Поведение VRR (G-Sync / FreeSync), Anti-Flicker и рецепт CRU", r.vrr],
["20. Вставка черного кадра (BFI / MBR / DyAc 2 / Pulsar)", r.bfi || "—"],
["21. Игровые функции OSD (Прицел, Снайперский зум, Высветление теней)", r.osd],
["22–23. Тип и точная модель матрицы [CELL/LCM] и ревизии", `<strong>${r.ptype}</strong> | <strong>${r.pmodel}</strong>`],
["24–25. Субпиксельная структура, PPI и Тип покрытия экрана", `${r.subp} | <strong>${r.coat}</strong>`],
["26. Спектр подсветки и защита зрения (Blue Peak / Поляризатор)", r.spec_eye || "—"],
["27. Битность матрицы, управление яркостью (ШИМ / DC) и охлаждение", r.bit_pwm || "—"],
["28–30. Локальное затемнение, Число зон FALD и настройка алгоритма", `${r.has_ld || ""} | Зон: <strong>${r.zones >= 100000 ? "Попиксельное OLED (" + r.zones.toLocaleString("ru-RU") + ")" : r.zones}</strong> | ${r.fald}`],
["31. Аппаратный скалер и обновление прошивки (USB Update)", r.scaler_fw || "—"],
["32–36. Измеренный статический контраст и Мин. / Макс. яркость SDR", `Контраст: <strong>${r.cr >= 100000 ? "∞:1 (OLED)" : r.cr + ":1"}</strong> | SDR: <strong>${r.sdr_min}–${r.sdr_max} нит</strong> (${r.sdr_desc || ""})`],
["35, 37. Пиковая яркость HDR по окнам APL (2% / 10% / 100%) и RGB", `<strong>Пик: ${r.hdr} нит</strong> | ${r.hdr_full}`],
["38. Точность кривой PQ EOTF в HDR и работа лимитера ABL", r.pq_abl || "—"],
["39. Угловой Glow-эффект и виньетирование краев", r.glow || "—"],
["40. Однородность поля экрана (DSE / Тинт / Vertical Banding 5% Grey)", r.unif || "—"],
["41–44. Цветовые охваты (sRGB / Adobe RGB / DCI-P3) и Аудит sRGB Clamp", `<strong>${r.srgb}% sRGB / ${r.argb}% Adobe RGB / ${r.dci}% DCI-P3</strong> — ${r.srgb_audit}`],
["45. Заводская калибровка (ΔE, гамма, Т° цвета) и 3D LUT", r.calib || "—"],
["46. Интерфейсы, пропускная способность (Гбит/с, DSC) и мультиплексор USB-C PD", r.ports],
["47. Поведение при Alt+Tab (DSC Black Screen) и Dual-Mode", r.alttab || "—"],
["48. Консольные функции (PS5 / Xbox 4K 120Hz VRR) и софт DDC/CI", r.console || "—"],
["49. Встроенные колонки (Акустика, Вт) и аудиовыход 3.5 мм", r.spk],
["50. Аппаратный KVM-переключатель, конфигурация USB-хаба и веб-камера", r.kvm],
["51–52. Эргономика, глубина ножки и Высота над столом (Мин.–Макс., мм)", `${r.ergo} | <strong>${r.h_mm}</strong>`],
["53. Реальное энергопотребление (Вт: SDR / HDR Пик) и нагрев", r.pwr || "—"],
["54. Реальная комплектация в коробке (Кабели и аксессуары)", r.box || "—"],
["55. Авторский комментарий из таблицы Гоши (Дословно)", r.comm],
["56. Риски покупки, таможенная пошлина РФ (>200€) и гарантия", r.risk],
["57–60. Полная стоимость «на руки» и Ссылки на 6 маркетплейсов РФ", `${dutyLine}<div class="mt-1.5">${renderStoreBadges(r.stores, r.brand, r.model)}</div>`],
["61–62. Основной обзор / Лабораторный тест", revHtml],
];
const gpuCard = computeGpuAndCableVerdict(r);
const fpsCard = computeGpuFpsAndUpscaling(r);
const dealCard = computeDealStatusAndSparkline(r);
const curGpuVal = (document.getElementById("selUserGpu") || {}).value || "rtx40";
const gpuOptsHtml = Object.entries(GPU_PROFILES_META).map(([k, v]) => `<option value="${k}" ${k === curGpuVal ? "selected" : ""}>${v.title}</option>`).join("");
const gpuBannerHtml = `<div class="p-3 rounded-xl border ${gpuCard.badgeCls} space-y-2">
<div class="flex flex-wrap items-center justify-between gap-2">
<div class="font-bold">Профиль вашей видеокарты (меняет расчёт кабеля, DSC и FPS прямо в паспорте):</div>
<div>${dealCard.badgeHtml}</div>
</div>
<select id="selModalUserGpu" class="w-full border border-slate-300 rounded-lg px-2 py-1 bg-white text-slate-900 font-bold text-xs">${gpuOptsHtml}</select>
<div class="text-xs"><strong>Вердикт по интерфейсу и кабелю:</strong> ${gpuCard.verdict}</div>
<div class="text-xs"><strong>Ожидаемый FPS на «${gpuCard.gpuMeta.short}» (${r.res}):</strong> Киберспорт ~<strong>${fpsCard.espFps} FPS</strong> (${fpsCard.utilEspPct}% раскрытия ${fpsCard.hz} Гц) • ААА Натив ~<strong>${fpsCard.aaaNatFps} FPS</strong> • ААА с DLSS/FSR ~<strong>${fpsCard.aaaUpsFps} FPS</strong></div>
</div>`;
const basic12Rows = [
["1. Монитор и Регион", `<strong>${r.brand} — ${r.model}</strong> (${r.year} г., ${r.reg})`],
["2. Оценка и Для чего подходит", `<strong>${r.tier}</strong> — ${r.use}`],
["3. Размер экрана и Разрешение", `<strong>${r.diag}"</strong> (${r.aspect || "16:9"}) • <strong>${r.res}</strong>`],
["4. Частота обновления и Отклик", `<strong>${r.hz} Гц</strong> • Отклик GtG: <strong>${r.gtg80} мс</strong>`],
["5. Матрица и Покрытие экрана", `<strong>${r.ptype}</strong> (${r.pmodel}) • Покрытие: <strong>${r.coat}</strong>`],
["6. Яркость, Контраст и HDR", `Яркость днём (SDR): <strong>${r.sdr_max} нит</strong> • Пик HDR: <strong>${r.hdr} нит</strong> • Контраст: <strong>${r.cr >= 100000 ? "∞:1 (OLED)" : r.cr + ":1"}</strong>`],
["7. Цветовой охват", `<strong>${r.srgb}% sRGB • ${r.dci}% DCI-P3 • ${r.argb}% Adobe RGB</strong>`],
["8. Защита глаз (Мерцание ШИМ)", r.bit_pwm || "DC-Dimming (Без мерцания ШИМ)"],
["9. Видеовходы и зарядка USB-C", r.ports],
["10. Колонки, Хаб KVM и Подставка", `Звук: <strong>${r.spk}</strong> • KVM: <strong>${r.kvm}</strong> • Эргономика: ${r.ergo}`],
["11. Краткий вывод и Итоговая цена", `<strong>${r.comm}</strong><br/><span class="text-emerald-800">${dutyLine}</span>`],
["12. Где купить и Обзор", `<div class="mb-1.5">${renderStoreBadges(r.stores, r.brand, r.model)}</div>${revHtml}`]
];
if (isLiteMode && !forceFullCardInLiteMode) {
document.getElementById("mdlBody").innerHTML =
buildLiteBuyerSummaryCardHtml(r) + (typeof buildModalDirectLinksCardW195 === 'function' ? buildModalDirectLinksCardW195(r) : '') + (typeof buildVsMyMonitorHtmlW160 === 'function' ? buildVsMyMonitorHtmlW160(r) : '') + buildSubpixelAndPpiCardHtml(r) + (typeof buildConsoleMacCompatHtml === 'function' ? buildConsoleMacCompatHtml(r) : '') + (typeof buildPanelRiskAndFaldHtml === 'function' ? buildPanelRiskAndFaldHtml(r) : '') + (typeof buildVesaAndDeskHtmlW155 === 'function' ? buildVesaAndDeskHtmlW155(r) : '') + (typeof buildSimilar2025PlusHtml === 'function' ? buildSimilar2025PlusHtml(r) : '') +
`<div class="bg-white dark:bg-slate-900 rounded-xl border border-slate-200 dark:border-slate-700 p-3 space-y-2">
<div class="flex flex-wrap items-center justify-between gap-2 border-b border-slate-200 dark:border-slate-700 pb-2">
<span class="font-bold text-slate-900 dark:text-white text-xs">Главные параметры монитора (Облегчённая карточка — 12 пунктов)</span>
<button id="btnExpandFull62InModal" class="bg-slate-800 hover:bg-slate-700 text-sky-300 border border-slate-600 text-[11px] font-bold px-2.5 py-1 rounded-md transition">Открыть все 62 параметра и аналитику</button>
</div>` +
liteRows.map(([k, v]) => `
<div class="grid grid-cols-1 sm:grid-cols-3 gap-1 border-b border-slate-100 dark:border-slate-800 pb-2 text-xs">
<div class="font-semibold text-slate-500 dark:text-slate-400">${k}</div>
<div class="sm:col-span-2 text-slate-900 dark:text-slate-100 break-words">${v}</div>
</div>`).join("") +
`</div>`;
} else {
const cleanSpecRows = [
["Модель, бренд и год", `<strong>${r.brand} — ${r.model}</strong> (${r.year || "—"} г.)`],
["Регион и рынок", r.reg || "—"],
["Класс (Тир) и сценарий", `<strong>${r.tier || "—"}</strong>${r.use ? " • " + r.use : ""}`],
["Диагональ, PPI и масштаб", (() => {
const g = typeof computePhysicalSizeAndRetina === "function" ? computePhysicalSizeAndRetina(r) : null;
if (!g) return `<strong>${r.diag}"</strong> • ${r.res || "—"}`;
const recScale = g.ppi >= 155 ? "150–200% (HiDPI / Retina)" : (g.ppi >= 125 ? "125–150%" : "100%");
const distCm = Math.round((Number(r.diag) || 27) * 2.54 * 0.95);
return `<strong>${r.diag}"</strong> • ${r.res || "—"} • <strong>${g.ppi} PPI</strong> (${g.widthCm}×${g.heightCm} см)<div class="text-[11px] text-slate-500 dark:text-slate-400 mt-0.5">Оптимальная дистанция: ~${distCm}–${distCm + 15} см • Масштаб ОС: ${recScale}</div>`;
})()],
["Частота обновления", `<strong>${r.hz || "—"} Гц</strong>`],
["Тип и поколение матрицы", r.ptype || "—"],
["Код матрицы (OEM / CELL)", r.pmodel || "Нет данных"],
["Покрытие экрана", r.coat || "—"],
["Локальное затемнение", r.zones >= 100000 ? "Попиксельное (OLED, ∞:1)" : (r.zones > 0 ? `<strong>${r.zones} зон</strong> Mini-LED FALD` : (r.has_ld || "Нет"))],
["Отклик GtG и Overdrive", `GtG 80%: <strong>${r.gtg80} мс</strong> • GtG 100%: ${r.gtg100} мс${r.od ? " • OD: " + r.od : ""}`],
["Контраст и яркость SDR", `Контраст: <strong>${r.cr >= 100000 ? "∞:1 (OLED)" : (r.cr ? r.cr + ":1" : "—")}</strong> • SDR: ${r.sdr_min || "—"}–${r.sdr_max || "—"} нит`],
["Яркость HDR и окна APL", `${r.hdr ? "Пик <strong>" + r.hdr + " нит</strong>" : "—"}${r.hdr_apl ? " • " + r.hdr_apl : ""}`],
["Цветовые охваты", `sRGB: <strong>${r.srgb || "—"}%</strong> • DCI-P3: <strong>${r.dci || "—"}%</strong> • Adobe RGB: ${r.argb || "—"}%`],
["VRR и BFI", `VRR: ${r.vrr || "—"} • BFI: ${r.bfi || "Нет"}`],
["Интерфейсы и KVM", `${r.ports || "—"}${r.has_kvm ? " • <strong>Есть KVM-хаб</strong>" : ""}`],
["Эргономика и высота", `${r.ergo || "—"}${r.h_mm ? " • " + r.h_mm : ""}`],
["Звук / динамики", r.spk || "Только выход 3.5 мм"],
["Обзоры и заметки", `${r.rev_url ? `<a href="${r.rev_url}" target="_blank" rel="noopener" class="text-blue-600 dark:text-sky-400 underline font-semibold">${r.rev_auth || "Открыть обзор"}</a>` : "Нет ссылки на обзор"}${r.comm ? `<div class="mt-1 text-slate-600 dark:text-slate-300">${r.comm}</div>` : ""}`]
];
document.getElementById("mdlBody").innerHTML =
`<div id="mdlQuickNav" class="sticky top-0 z-10 -mx-1 px-2 py-1.5 mb-2 rounded-lg bg-slate-100/95 dark:bg-slate-800/95 backdrop-blur border border-slate-200 dark:border-slate-700 flex flex-wrap items-center gap-1.5 text-[11px] font-semibold">` +
`<button type="button" data-mdl-jump="mdlSecPassport" class="px-2 py-0.5 rounded bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 hover:border-blue-500 transition">Паспорт</button>` +
`<button type="button" data-mdl-jump="divCleanSpecsTable" class="px-2 py-0.5 rounded bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 hover:border-blue-500 transition">Характеристики</button>` +
`<button type="button" data-mdl-jump="dtlModalLazyEngineering" class="px-2 py-0.5 rounded bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 hover:border-blue-500 transition">Аналитика</button>` +
`<button type="button" id="btnSetMyMonitorW160" class="px-2 py-0.5 rounded bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 hover:border-blue-500 transition" title="Сохранить как мой текущий монитор для сравнения апгрейда">Мой монитор</button>` +
`<button type="button" id="btnFilterBrandW165" class="px-2 py-0.5 rounded bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 hover:border-blue-500 transition" title="Показать в каталоге все модели этого бренда">Все модели бренда</button>` +
`${r.rev_url ? `<a id="spnRevBadgeW170" href="${r.rev_url}" target="_blank" rel="noopener" class="px-2 py-0.5 rounded bg-emerald-50 dark:bg-emerald-950/40 border border-emerald-300 dark:border-emerald-700 text-emerald-800 dark:text-emerald-300 font-semibold hover:underline">Обзор: ${r.rev_auth || "Открыть"}</a>` : `<span id="spnRevBadgeW170" class="px-2 py-0.5 rounded bg-slate-100 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 text-slate-600 dark:text-slate-300">Паспорт specs</span>`}` +
`<button type="button" id="btnCopyModelUrlW180" data-mdl-id="${r.id}" class="px-2 py-0.5 rounded bg-slate-100 hover:bg-slate-200 dark:bg-slate-800 dark:hover:bg-slate-700 text-slate-800 dark:text-slate-100 border border-slate-300 dark:border-slate-600 transition" title="Скопировать прямую ссылку на эту карточку монитора">Ссылка на карточку</button>` +
`<button type="button" id="btnCopyForumSpecW140" class="ml-auto px-2 py-0.5 rounded bg-blue-600 hover:bg-blue-700 text-white border border-blue-600 transition" title="Скопировать характеристики в формате Markdown для форума или Telegram">Копировать для форума / TG</button>` +
`</div><div id="mdlSecPassport"></div>` +
(typeof buildModalDirectLinksCardW195 === 'function' ? buildModalDirectLinksCardW195(r) : '') +
buildLiteBuyerSummaryCardHtml(r) + (typeof buildVsMyMonitorHtmlW160 === 'function' ? buildVsMyMonitorHtmlW160(r) : '') + buildSubpixelAndPpiCardHtml(r) + (typeof buildConsoleMacCompatHtml === 'function' ? buildConsoleMacCompatHtml(r) : '') + (typeof buildPanelRiskAndFaldHtml === 'function' ? buildPanelRiskAndFaldHtml(r) : '') + (typeof buildVesaAndDeskHtmlW155 === 'function' ? buildVesaAndDeskHtmlW155(r) : '') + (typeof buildSimilar2025PlusHtml === 'function' ? buildSimilar2025PlusHtml(r) : '') +
buildTop3CompetitorsInBudgetCardHtml(r) +
buildUserNoteCardHtml(r) +
`<div id="divCleanSpecsTable" class="bg-white dark:bg-slate-900 rounded-xl border border-slate-200 dark:border-slate-700 p-3 space-y-2">
<div class="font-bold text-slate-900 dark:text-white text-xs border-b border-slate-200 dark:border-slate-700 pb-2">Проверенные характеристики (18 реальных параметров):</div>` +
cleanSpecRows.map(([k, v]) => `
<div class="grid grid-cols-1 sm:grid-cols-3 gap-1 border-b border-slate-100 dark:border-slate-800 pb-2 text-xs">
<div class="font-semibold text-slate-500 dark:text-slate-400">${k}</div>
<div class="sm:col-span-2 text-slate-900 dark:text-slate-100 wrap-anywhere">${v}</div>
</div>`).join("") +
`</div>` +
`<details id="dtlModalLazyEngineering" class="win-lazy-accordion rounded-xl p-3">
<summary class="cursor-pointer font-bold text-xs select-none flex items-center justify-between gap-2">
<span>Расширенная инженерная аналитика (Графики, Субпиксели/HiDPI, GPU/Кабель, OSD/HDR, Сервис-меню)</span>
<span class="text-[11px] opacity-70">Развернуть </span>
</summary>
<div id="divModalLazyEngineeringBody" class="pt-3 space-y-3 text-xs opacity-80">Загрузка модулей...</div>
</details>`;
document.querySelectorAll("#mdlQuickNav [data-mdl-jump]").forEach(btn => {
btn.addEventListener("click", () => {
const tid = btn.getAttribute("data-mdl-jump");
const el = document.getElementById(tid);
if (!el) return;
if (tid === "dtlModalLazyEngineering" && el.tagName === "DETAILS" && !el.open) el.open = true;
el.scrollIntoView({ behavior: "smooth", block: "start" });
});
});
const dtlLazy = document.getElementById("dtlModalLazyEngineering");
if (dtlLazy) {
dtlLazy.addEventListener("toggle", () => {
if (!dtlLazy.open || dtlLazy.dataset.loaded === "1") return;
dtlLazy.dataset.loaded = "1";
const box = document.getElementById("divModalLazyEngineeringBody");
if (!box) return;
const safeCall = (fn) => { try { return typeof fn === "function" ? fn(r) : ""; } catch (e) { return ""; } };
box.innerHTML =
safeCall(buildModelSvgChartsHtml) +
safeCall(buildSubpixelAndEyeCardHtml) +
safeCall(buildHiDpiScalingCardHtml) +
safeCall(buildMotionClarityCardHtml) +
safeCall(buildGpuRequirementAndVramCardHtml) +
safeCall(buildBestOsdPresetAndGammaGuideCardHtml) +
safeCall(buildWin11HdrCalibrationAndAcmCardHtml) +
safeCall(buildFactoryServiceMenuGuideCardHtml) +
safeCall(buildOemPanelTwinsCardHtml) +
safeCall(buildWarrantyPixelIsoAndLifespanCardHtml) +
safeCall(buildOledCareAndCleaningGuideCardHtml);
box.querySelectorAll(".twin-jump-btn").forEach(btn => {
btn.addEventListener("click", () => openModelModal(Number(btn.dataset.twinMdlId)));
});
box.querySelectorAll(".btn-filter-by-cell").forEach(btn => {
btn.addEventListener("click", () => {
const cellQ = btn.dataset.filterCell || "";
document.getElementById("mdlDetail").classList.add("hidden");
document.getElementById("mdlDetail").classList.remove("flex");
const fsEl = document.getElementById("fltSearch");
if (fsEl) fsEl.value = cellQ;
renderCatalog();
});
});
});
}
}
const btnExp62 = document.getElementById("btnExpandFull62InModal");
if (btnExp62) btnExp62.addEventListener("click", () => { forceFullCardInLiteMode = true; openModelModal(id); });
const selCurMon = document.getElementById("selCurrentUserMonitor");
if (selCurMon) {
selCurMon.addEventListener("change", () => {
currentBaselineUserMonKey = selCurMon.value;
openModelModal(id);
});
}
const btnCopyPvzWeak = document.getElementById("btnCopyPersonalizedPvzChecklist");
if (btnCopyPvzWeak) {
btnCopyPvzWeak.addEventListener("click", () => {
const pvz = computePersonalizedPvzWeakSpotChecklist(r);
const txt = `Персональный чек-лист ПВЗ (${r.brand} ${r.model}):\n` + pvz.steps.join("\n");
try { if (navigator.clipboard) navigator.clipboard.writeText(txt); } catch(e) {}
showToast("Персональный 5-шаговый чек-лист ПВЗ скопирован!");
});
}
["selTurnkeyArm", "selTurnkeyCable", "selTurnkeyLight", "selTurnkeyUps"].forEach(selId => {
const el = document.getElementById(selId);
if (el) {
el.addEventListener("change", () => {
if (selId === "selTurnkeyArm") TURNKEY_CONFIG_STATE.arm = el.value;
if (selId === "selTurnkeyCable") TURNKEY_CONFIG_STATE.cable = el.value;
if (selId === "selTurnkeyLight") TURNKEY_CONFIG_STATE.light = el.value;
if (selId === "selTurnkeyUps") TURNKEY_CONFIG_STATE.ups = el.value;
openModelModal(id);
});
}
});
const btnCopyTk = document.getElementById("btnCopyTurnkeySummary");
if (btnCopyTk) {
btnCopyTk.addEventListener("click", () => {
const tk = computeInteractiveTurnkeyOptions(r);
const txt = `Смета рабочего места под ключ (${r.brand} ${r.model}):\n• Монитор на руки: ${(r.hand || r.rub).toLocaleString("ru-RU")} ₽\n• Кронштейн: ${tk.armChoice.name} (+${tk.armChoice.rub} ₽)\n• Кабель: ${tk.cableChoice.name} (+${tk.cableChoice.rub} ₽)\n• Свет: ${tk.lightChoice.name} (+${tk.lightChoice.rub} ₽)\n• Защита питания: ${tk.upsChoice.name} (+${tk.upsChoice.rub} ₽)\n= ИТОГО ПОД КЛЮЧ: ${tk.totalRub.toLocaleString("ru-RU")} ₽`;
try { if (navigator.clipboard) navigator.clipboard.writeText(txt); } catch(e) {}
showToast("Смета рабочего места под ключ скопирована в буфер обмена!");
});
}
document.querySelectorAll(".alt-mdl-btn").forEach(b => b.addEventListener("click", () => openModelModal(Number(b.dataset.altMdl))));
document.querySelectorAll(".lux-sim-btn").forEach(b => b.addEventListener("click", () => { currentModalLuxLevel = Number(b.dataset.luxVal); openModelModal(id); }));
const mdlBodyEl = document.getElementById("mdlBody");
const btnMdlLite = document.getElementById("btnModalLiteToggle");
if (btnMdlLite) {
btnMdlLite.addEventListener("click", () => toggleLiteMode());
}
const btnCopyPvzShort = document.getElementById("btnCopyMobilePvzNote");
if (btnCopyPvzShort) {
btnCopyPvzShort.addEventListener("click", () => {
const shortTxt = `ПВЗ-шпаргалка: ${r.brand} ${r.model} | Ожидаемая матрица CELL: ${r.pmodel} | Итого на руки: ${r.hand.toLocaleString("ru-RU")} ₽ | Overdrive: ${r.od}`;
try { if (navigator.clipboard) navigator.clipboard.writeText(shortTxt); } catch(e) {}
showToast("Короткая шпаргалка для смартфона скопирована!");
});
}
const btnSaveNote = document.getElementById("btnSaveModalUserNote");
if (btnSaveNote) {
btnSaveNote.addEventListener("click", () => {
const val = (document.getElementById("inpModalUserNote") || {}).value || "";
setUserNote(r.id, val);
renderCatalog();
showToast(val.trim() ? "Личная заметка к модели сохранена!" : "Заметка удалена");
});
}
mdlBodyEl.querySelectorAll(".twin-jump-btn").forEach(btn => {
btn.addEventListener("click", () => openModelModal(Number(btn.dataset.twinMdlId)));
});
const firstRunChks = mdlBodyEl.querySelectorAll(".chk-first-run-step");
const lblFirstRunProg = document.getElementById("lblModalFirstRunProgress");
if (firstRunChks.length && lblFirstRunProg) {
firstRunChks.forEach(chk => {
chk.addEventListener("change", () => {
const doneCnt = Array.from(firstRunChks).filter(c => c.checked).length;
lblFirstRunProg.textContent = `Выполнено: ${doneCnt} / ${firstRunChks.length}`;
if (doneCnt === firstRunChks.length) {
showToast("Поздравляем! Все 8 шагов первичной настройки монитора выполнены!");
}
});
});
}
mdlBodyEl.querySelectorAll(".btn-filter-by-cell").forEach(btn => {
btn.addEventListener("click", () => {
const cellQ = btn.dataset.filterCell || "";
document.getElementById("mdlDetail").classList.add("hidden");
document.getElementById("mdlDetail").classList.remove("flex");
document.getElementById("fltSearch").value = cellQ;
renderCatalog();
showToast(`Отфильтрованы все модели на матрице: ${cellQ}`);
});
});
const selMdlGpu = document.getElementById("selModalUserGpu");
if (selMdlGpu) {
selMdlGpu.addEventListener("change", () => {
const mainSel = document.getElementById("selUserGpu");
if (mainSel) mainSel.value = selMdlGpu.value;
updateGpuCalcBarSummary();
renderCatalog();
renderFinder();
if (currentTab === "compare") renderCompare();
openModelModal(r.id);
});
}
const qSel = document.getElementById("selGpuQuickModel");
if (qSel && Array.from(qSel.options).some(o => Number(o.value) === r.id)) {
qSel.value = String(r.id);
updateGpuCalcBarSummary();
}
const mdl = document.getElementById("mdlDetail");
mdl.classList.remove("hidden");
mdl.classList.add("flex");
}
document.getElementById("btnCloseModal").addEventListener("click", () => {
const mdl = document.getElementById("mdlDetail");
mdl.classList.add("hidden");
mdl.classList.remove("flex");
});
function updateCompareBadge() {
document.getElementById("lblCompareCnt").textContent = compareIds.size;
}
function checkMultiSet(r, key, setObj) {
if (!setObj || setObj.size === 0) return true;
const matcher = MS_CONFIG[key].matcher;
for (const val of setObj) {
if (matcher(r, val)) return true;
}
return false;
}
const tierRankValue = t => t.startsWith("S") ? 0 : (t.startsWith("A") ? 1 : (t.startsWith("B") ? 2 : (t.startsWith("C") ? 3 : (t.startsWith("D") ? 4 : (t.startsWith("F") ? 5 : 6)))));
let activeHeaderCol = "";
let activeHeaderAsc = true;
document.querySelectorAll(".sort-th").forEach(th => {
th.addEventListener("click", () => {
const col = th.dataset.sortCol;
if (activeHeaderCol === col) {
activeHeaderAsc = !activeHeaderAsc;
} else {
activeHeaderCol = col;
activeHeaderAsc = (col === "hand" || col === "gtg" || col === "model" || col === "tier");
}
const sel = document.getElementById("selCatalogSort");
if (col === "hand") sel.value = activeHeaderAsc ? "hand_asc" : "hand_desc";
else if (col === "gtg" && activeHeaderAsc) sel.value = "gtg_asc";
else if (col === "hz" && !activeHeaderAsc) sel.value = "hz_desc";
else if (col === "zones" && !activeHeaderAsc) sel.value = "zones_desc";
else if (col === "cr" && !activeHeaderAsc) sel.value = "cr_desc";
renderCatalog();
});
});
document.getElementById("selCatalogSort").addEventListener("change", e => {
const v = e.target.value;
if (v === "default") { activeHeaderCol = ""; }
else if (v === "hand_asc") { activeHeaderCol = "hand"; activeHeaderAsc = true; }
else if (v === "hand_desc") { activeHeaderCol = "hand"; activeHeaderAsc = false; }
else if (v === "gtg_asc") { activeHeaderCol = "gtg"; activeHeaderAsc = true; }
else if (v === "hz_desc") { activeHeaderCol = "hz"; activeHeaderAsc = false; }
else if (v === "zones_desc") { activeHeaderCol = "zones"; activeHeaderAsc = false; }
else if (v === "cr_desc") { activeHeaderCol = "cr"; activeHeaderAsc = false; }
else if (v === "hdr_desc") { activeHeaderCol = "hdr"; activeHeaderAsc = false; }
renderCatalog();
});
function renderCatalog() {
const q = document.getElementById("fltSearch").value.trim().toLowerCase();
const maxHand = Number(document.getElementById("fltCatMaxHand").value || 500000);
const onlyRu = document.getElementById("chkCatOnlyRu").checked;
const only2026 = (document.getElementById("chkCatOnly2026") || {}).checked || false;
const onlyTrueHdr = (document.getElementById("chkCatTrueHdr") || {}).checked || false;
const onlyWorkMac = (document.getElementById("chkCatWorkMac") || {}).checked || false;
const onlyPriced = Boolean((document.getElementById("chkCatOnlyPriced") || {}).checked || (document.getElementById("chkCatPricedOnly") || {}).checked);
const onlyReviewed = (document.getElementById("chkCatOnlyReviewed") || {}).checked || false;
const only2025Plus = (document.getElementById("chkCat2025Plus") || {}).checked || false;
const onlyRgbStripe = (document.getElementById("chkCatRgbStripe") || {}).checked || false;
const only5kPlus = (document.getElementById("chkCat5kPlus") || {}).checked || false;
const onlyDualMode = (document.getElementById("chkCatDualMode") || {}).checked || false;
const noTierE = document.getElementById("chkCatNoTierE").checked;
const onlyFav = (document.getElementById("chkCatOnlyFav") || {}).checked || false;
const onlyEyeSafe = (document.getElementById("chkCatEyeSafe") || {}).checked || false;
const onlyCreator = (document.getElementById("chkCatCreator") || {}).checked || false;
const onlyConsole = (document.getElementById("chkCatConsole") || {}).checked || false;
const onlyWhite = (document.getElementById("chkCatWhiteBody") || {}).checked || false;
const onlyFlatBase = (document.getElementById("chkCatFlatBase") || {}).checked || false;
const onlyNoLottery = (document.getElementById("chkCatNoLottery") || {}).checked || false;
const onlyCoding = (document.getElementById("chkCatCoding") || {}).checked || false;
const onlyDirectStore = (document.getElementById("chkCatDirectStore") || {}).checked || false;
const onlyNightDark = (document.getElementById("chkCatNightDark") || {}).checked || false;
const onlyDp21 = (document.getElementById("chkCatDp21") || {}).checked || false;
const onlyNoDsc = (document.getElementById("chkCatNoDsc") || {}).checked || false;
const onlyActive2024Plus = (document.getElementById("chkCatActive2024Plus") || {}).checked || false;
const onlyReviewedProW180 = (document.getElementById("chkCatReviewedOnlyW180") || {}).checked || false;
const onlyFavoritesW185 = (document.getElementById("chkCatFavoritesOnlyW185") || {}).checked || false;
const onlyHasSpeakersW185 = (document.getElementById("chkCatHasSpeakersW185") || {}).checked || false;
const onlyHasKvmW190 = (document.getElementById("chkCatHasKvmW190") || {}).checked || false;
const onlyDirectRfW195 = (document.getElementById("chkCatDirectRfOnlyW195") || {}).checked || false;
const storeFilterW205 = (document.getElementById("selCatStoreW205") || {}).value || "all";
const onlyMultiStoreW230 = (document.getElementById("chkCatMultiStoreW230") || {}).checked || false;
const onlyRevDirectRfW235 = (document.getElementById("chkCatReviewedDirectRfW235") || {}).checked || false;
const onlyUsbcDirectRfW240 = (document.getElementById("chkCatUsbcDirectRfW240") || {}).checked || false;
const onlyNew2526DirectRfW245 = (document.getElementById("chkCatNew2526DirectRfW245") || {}).checked || false;
const onlyOledDirectRfW250 = (document.getElementById("chkCatOledDirectRfW250") || {}).checked || false;
const onlyMiniLedDirectRfW255 = (document.getElementById("chkCatMiniLedDirectRfW255") || {}).checked || false;
const onlyVerifiedPriceW267 = (document.getElementById("chkCatVerifiedPriceW267") || {}).checked || false;
const onlyPriceDropW272 = (document.getElementById("chkCatPriceDropW272") || {}).checked || false;
const w140Coat = (document.getElementById("selCatCoatingW140") || {}).value || "all";
const w140OledGen = (document.getElementById("selCatOledGenW140") || {}).value || "all";
const w150Aspect = (document.getElementById("selCatAspectW150") || {}).value || "all";
const onlyCompactPortable = (document.getElementById("chkCatCompactPortable") || {}).checked || false;
const onlyMacReady = (document.getElementById("chkCatMacReady") || {}).checked || false;
const onlyUltraEyeCare = (document.getElementById("chkCatUltraEyeCare") || {}).checked || false;
const onlyLinuxReady = (document.getElementById("chkCatLinuxReady") || {}).checked || false;
const onlyDp21Uhbr20 = (document.getElementById("chkCatDp21Uhbr20") || {}).checked;
const onlyDaisyChain = (document.getElementById("chkCatDaisyChain") || {}).checked || false;
const onlyGoodSpk = (document.getElementById("chkCatGoodSpeakers") || {}).checked || false;
const onlyTrue10OrSensor = (document.getElementById("chkCatTrue10BitOrSensor") || {}).checked || false;
const onlyNativeDualMode = (document.getElementById("chkCatNativeDualMode") || {}).checked || false;
const panelGenFilterVal = (document.getElementById("fltCatPanelGen") || {}).value || "all";
const deskDepthFilterVal = (document.getElementById("fltCatDeskDepth") || {}).value || "all";
const portComboFilterVal = (document.getElementById("fltCatPortCombo") || {}).value || "all";
const coatingFilterVal = (document.getElementById("fltCatCoatingType") || {}).value || "all";
const eyeSpecFilterVal = (document.getElementById("fltCatEyeSpectrum") || {}).value || "all";
const psuTypeFilterVal = (document.getElementById("fltCatPsuType") || {}).value || "all";
const heightErgoFilterVal = (document.getElementById("fltCatHeightErgo") || {}).value || "all";
const audioTypeFilterVal = (document.getElementById("fltCatAudioType") || {}).value || "all";
const gtgSpeedFilterVal = (document.getElementById("fltCatGtgSpeed") || {}).value || "all";
const revSourceFilterVal = (document.getElementById("fltCatReviewSource") || {}).value || "all";
const storePlatFilterVal = (document.getElementById("fltCatStorePlatform") || {}).value || "all";
const usbCPdFilterVal = (document.getElementById("fltCatUsbCPdWatt") || {}).value || "all";
const onlyRetailPixelCheck = (document.getElementById("chkCatRetailPixelCheck") || {}).checked || false;
const vesaMountFilterVal = (document.getElementById("fltCatVesaMount") || {}).value || "all";
const onlyBfiStrobe = (document.getElementById("chkCatOnlyBfiStrobe") || {}).checked || false;
const pipPbpFilterVal = (document.getElementById("fltCatPipPbpMode") || {}).value || "all";
const onlySilentFanless = (document.getElementById("chkCatSilentFanless") || {}).checked || false;
const videoBwFilterVal = (document.getElementById("fltCatVideoBandwidth") || {}).value || "all";
const onlyWideGamutPrint = (document.getElementById("chkCatWideGamutPrint") || {}).checked || false;
const onlyYear2026 = (document.getElementById("chkCatOnly2026") || {}).checked || false;
const curvatureFilterVal = (document.getElementById("fltCatCurvatureType") || {}).value || "all";
const onlyBrightAntiGlare = (document.getElementById("chkCatBrightRoomAntiGlare") || {}).checked || false;
const dimNightFilterVal = (document.getElementById("fltCatDimmingNight") || {}).value || "all";
const onlyExtremeHz360 = (document.getElementById("chkCatExtremeHz360Plus") || {}).checked || false;
const aspectFilterVal = (document.getElementById("fltCatAspectRatio") || {}).value || "all";
const onlyBestBudget25k = (document.getElementById("chkCatBestBudget25k") || {}).checked || false;
const consoleReadyFilterVal = (document.getElementById("fltCatConsoleReady") || {}).value || "all";
const onlyMacHidpiRetina = (document.getElementById("chkCatMacHidpiRetina") || {}).checked || false;
const localDimTierFilterVal = (document.getElementById("fltCatLocalDimmingTier") || {}).value || "all";
const onlyHdr1000Plus = (document.getElementById("chkCatHdr1000Plus") || {}).checked || false;
const onlyWithNotes = (document.getElementById("chkCatWithNotes") || {}).checked || false;
const onlyDjun = (document.getElementById("chkCatOnlyDjun") || {}).checked || false;
const onlyInternalPsu = (document.getElementById("chkCatInternalPsu") || {}).checked || false;
const onlyExternalPsuBrick = (document.getElementById("chkCatExternalPsuBrick") || {}).checked || false;
const armWeightFilterVal = (document.getElementById("fltCatArmWeightTier") || {}).value || "all";
const osdCtrlFilterVal = (document.getElementById("fltCatOsdControlType") || {}).value || "all";
const colorBitDepthFilterVal = (document.getElementById("fltCatColorBitDepth") || {}).value || "all";
const emitterTypeFilterVal = (document.getElementById("fltCatEmitterType") || {}).value || "all";
const standBaseShapeFilterVal = (document.getElementById("fltCatStandBaseShape") || {}).value || "all";
const bundledCableFilterVal = (document.getElementById("fltCatBundledCable") || {}).value || "all";
const simRigTierFilterVal = (document.getElementById("fltCatSimRigTier") || {}).value || "all";
const smartAutonomousFilterVal = (document.getElementById("fltCatSmartAutonomous") || {}).value || "all";
const portOrientationFilterVal = (document.getElementById("fltCatPortOrientation") || {}).value || "all";
const directLinkTypeFilterVal = (document.getElementById("fltCatDirectLinkType") || {}).value || "all";
const warrantyTierFilterVal = (document.getElementById("fltCatWarrantyTier") || {}).value || "all";
const chassisColorFilterVal = (document.getElementById("fltCatChassisColor") || {}).value || "all";
const osdSoftwareFilterVal = (document.getElementById("fltCatOsdSoftware") || {}).value || "all";
updateDnsDirectFilterButtonState();
updateSelectedOnlyButtonBadge();
renderTop10Awards2026Showcase();
const onlyWebcamMic = (document.getElementById("chkCatWebcamMic") || {}).checked || false;
renderQuick30SecWizard();
renderScenarioPresetsBar();
renderFormFactorMatrixBar();
renderTechHeatmapDashboard();
renderHallOfFameRecordsDashboard();
const activeScenObj = SCENARIO_PRESETS.find(s => s.key === activeScenarioPresetKey);
const activeFormFactorObj = FORM_FACTOR_PRESETS.find(f => f.key === activeFormFactorKey);
let lastFilteredList = [];
const filtered = DB.catalog.filter(r => {
if (activeScenObj && !activeScenObj.fn(r)) return false;
if (activeFormFactorObj && !activeFormFactorObj.fn(r)) return false;
if (onlyFav && !favoriteIds.has(r.id)) return false;
if (onlyEyeSafe && !computeEyeSafeScore(r).isEyeSafe) return false;
if (onlyCreator && !computeCreatorColorScore(r).isCreatorReady) return false;
if (onlyConsole && !computeConsoleReadinessScore(r).isConsoleReady) return false;
if (onlyWhite && !isWhiteOrSilverModel(r)) return false;
if (onlyFlatBase && !hasFlatCompactBase(r)) return false;
if (onlyNoLottery && !computePanelLotteryAudit(r).isFixed) return false;
if (onlyCoding && !computeCodingOfficeScore(r).isCodingReady) return false;
if (onlyDirectStore && !hasDirectStoreCard(r)) return false;
if (onlyNightDark && !computeNightDarkRoomScore(r).isNightReady) return false;
if (onlyDp21 && !hasDisplayPort21(r)) return false;
if (onlyNoDsc && (!computeBandwidthAndDscInfo(r).native10)) return false;
if (onlyActive2024Plus && Number(r.year || 0) < 2024) return false;
if (onlyReviewedProW180 && !/rtings|tftcentral/i.test(String(r.rev_url || "") + " " + String(r.rev_auth || ""))) return false;
if (onlyFavoritesW185 && !(typeof favoriteIds !== "undefined" && favoriteIds.has(r.id))) return false;
if (onlyHasSpeakersW185 && !r.has_spk) return false;
if (onlyHasKvmW190 && !r.has_kvm) return false;
if (onlyDirectRfW195 && !(Array.isArray(r.stores) && r.stores.length > 0)) return false;
if (onlyMultiStoreW230 && !(Array.isArray(r.stores) && r.stores.length >= 2)) return false;
if (onlyRevDirectRfW235 && !(Boolean(r.rev_url) && Array.isArray(r.stores) && r.stores.length > 0)) return false;
if (onlyUsbcDirectRfW240 && !((/usb-c|type-c/i.test(String(r.ports || ""))) && Array.isArray(r.stores) && r.stores.length > 0)) return false;
if (onlyNew2526DirectRfW245 && !(Number(r.year || 0) >= 2025 && Array.isArray(r.stores) && r.stores.length > 0)) return false;
if (onlyOledDirectRfW250 && !(/oled/i.test(String(r.ptype || "") + " " + String(r.panel || "")) && Array.isArray(r.stores) && r.stores.length > 0)) return false;
if (onlyMiniLedDirectRfW255 && !((/mini-led/i.test(String(r.ptype || "")) || (Number(r.zones || 0) >= 300 && !/oled/i.test(String(r.ptype || "")))) && Array.isArray(r.stores) && r.stores.length > 0)) return false;
if (onlyVerifiedPriceW267 && !(Number(r.price_verified_rub || 0) > 0 && hasDirectStoreCard(r))) return false;
if (onlyPriceDropW272 && !(Number(r.price_verified_rub || 0) > 0 && Number(r.price_prev_rub || 0) > 0 && Number(r.price_verified_rub || 0) < Number(r.price_prev_rub || 0))) return false;
if (storeFilterW205 !== "all" && !(Array.isArray(r.stores) && r.stores.some(s => s && String(s.url || "").toLowerCase().includes(storeFilterW205)))) return false;
if (w140Coat === "glossy" && !/gloss|глян|semi-gloss|trueblack|blackshield/i.test(String(r.coat || ""))) return false;
if (w140Coat === "matte" && !/mat|мат|aglr|glare free/i.test(String(r.coat || ""))) return false;
if (w140OledGen === "qdoled_gen34" && !/qd-oled/i.test(String(r.ptype || "") + " " + String(r.panel_gen || ""))) return false;
if (w140OledGen === "tandem_woled" && !/tandem/i.test(String(r.ptype || "") + " " + String(r.panel_gen || "") + " " + String(r.pmodel || ""))) return false;
if (w150Aspect !== "all") {
const asp = String(r.aspect || "") + " " + String(r.res || "") + " " + String(r.cat || "");
if (w150Aspect === "16:9" && /21:9|32:9|3440|5120x1440|5120x2160|ultrawide/i.test(asp)) return false;
if (w150Aspect === "21:9" && !/21:9|3440|5120x2160|uwqhd|ultrawide 21/i.test(asp)) return false;
if (w150Aspect === "32:9" && !/32:9|5120x1440|3840x1080|7680x2160|dqhd/i.test(asp)) return false;
}
if (onlyCompactPortable && !isCompactOrPortableMonitor(r)) return false;
if (onlyMacReady && !isMacReadyMonitor(r)) return false;
if (onlyUltraEyeCare && !isUltraEyeCareMonitor(r)) return false;
if (onlyLinuxReady && !isLinuxReadyMonitor(r)) return false;
if (onlyDp21Uhbr20 && !isDp21Uhbr20Ready(r)) return false;
if (onlyDaisyChain && !isDaisyChainReady(r)) return false;
if (onlyGoodSpk && !isGoodSpeakersMonitor(r)) return false;
if (onlyTrue10OrSensor && !isTrue10BitOrProximitySensor(r)) return false;
if (onlyNativeDualMode && !isNativeDualModeMonitor(r)) return false;
if (!matchPanelGenFilter(r, panelGenFilterVal)) return false;
if (!matchDeskDepthFilter(r, deskDepthFilterVal)) return false;
if (!matchPortComboFilter(r, portComboFilterVal)) return false;
if (!matchCoatingTypeFilter(r, coatingFilterVal)) return false;
if (!matchEyeSpectrumFilter(r, eyeSpecFilterVal)) return false;
if (!matchPsuTypeFilter(r, psuTypeFilterVal)) return false;
if (!matchHeightErgoFilter(r, heightErgoFilterVal)) return false;
if (!matchAudioTypeFilter(r, audioTypeFilterVal)) return false;
if (!matchGtgSpeedFilter(r, gtgSpeedFilterVal)) return false;
if (!matchReviewSourceFilter(r, revSourceFilterVal)) return false;
if (!matchStorePlatformFilter(r, storePlatFilterVal)) return false;
if (!matchUsbCPdWattFilter(r, usbCPdFilterVal)) return false;
if (onlyRetailPixelCheck && !hasRetailPixelCheckStore(r)) return false;
if (!matchVesaMountFilter(r, vesaMountFilterVal)) return false;
if (onlyBfiStrobe && !hasHardwareBfiStrobe(r)) return false;
if (!matchPipPbpModeFilter(r, pipPbpFilterVal)) return false;
if (onlySilentFanless && !isSilentFanlessMonitor(r)) return false;
if (!matchVideoBandwidthFilter(r, videoBwFilterVal)) return false;
if (onlyWideGamutPrint && !isWideGamutPrintAndCinemaMonitor(r)) return false;
if (onlyYear2026 && !isReleaseYear2026Monitor(r)) return false;
if (!matchCurvatureTypeFilter(r, curvatureFilterVal)) return false;
if (onlyBrightAntiGlare && !isBrightRoomAntiGlareMonitor(r)) return false;
if (!matchDimmingNightFilter(r, dimNightFilterVal)) return false;
if (onlyExtremeHz360 && !isExtremeHz360PlusMonitor(r)) return false;
if (!matchAspectRatioFilter(r, aspectFilterVal)) return false;
if (onlyBestBudget25k && !isBestBudget25kMonitor(r)) return false;
if (!matchConsoleReadyFilter(r, consoleReadyFilterVal)) return false;
if (onlyMacHidpiRetina && !isMacHidpiRetinaMonitor(r)) return false;
if (!matchLocalDimmingTierFilter(r, localDimTierFilterVal)) return false;
if (onlyHdr1000Plus && !isHdr1000PlusMonitor(r)) return false;
if (onlyWithNotes && !getUserNote(r.id)) return false;
if (onlyDjun && !isDjunReviewedMonitor(r)) return false;
if (!matchBetterNotPricierThanPinnedRef(r)) return false;
if (onlyInternalPsu && !isInternalPsuMonitor(r)) return false;
if (onlyExternalPsuBrick && !isExternalPsuBrickMonitor(r)) return false;
if (!matchArmWeightTierFilter(r, armWeightFilterVal)) return false;
if (!matchOsdControlTypeFilter(r, osdCtrlFilterVal)) return false;
if (!matchColorBitDepthFilter(r, colorBitDepthFilterVal)) return false;
if (!matchEmitterTypeFilter(r, emitterTypeFilterVal)) return false;
if (!matchStandBaseShapeFilter(r, standBaseShapeFilterVal)) return false;
if (!matchBundledCableFilter(r, bundledCableFilterVal)) return false;
if (!matchSimRigTierFilter(r, simRigTierFilterVal)) return false;
if (!matchSmartAutonomousFilter(r, smartAutonomousFilterVal)) return false;
if (!matchPortOrientationFilter(r, portOrientationFilterVal)) return false;
if (!matchDirectLinkTypeFilter(r, directLinkTypeFilterVal)) return false;
if (!matchWarrantyTierFilter(r, warrantyTierFilterVal)) return false;
if (!matchChassisColorFilter(r, chassisColorFilterVal)) return false;
if (!matchOsdSoftwareFilter(r, osdSoftwareFilterVal)) return false;
if (onlySelectedCompareOrFav && !compareIds.has(r.id) && !favoriteIds.has(r.id)) return false;
if (!matchDirectCompetitorTarget(r)) return false;
if (onlyWebcamMic && !hasWebcamOrMicMonitor(r)) return false;
if (activeTechTileKey && classifyMonitorTechBucket(r) !== activeTechTileKey) return false;
if (r.hand > maxHand) return false;
const onlyDirectRfW215 = Boolean(document.getElementById("chkFinderDirectRfOnlyW215") && document.getElementById("chkFinderDirectRfOnlyW215").checked);
if (onlyDirectRfW215 && !(Array.isArray(r.stores) && r.stores.length)) return false;
if (onlyRu && !r.is_ru) return false;
if (only2026 && String(r.year || "") !== "2026") return false;
if (onlyTrueHdr && !(String(r.ptype || "").toLowerCase().includes("oled") || (Number(r.zones) || 0) >= 300)) return false;
if (onlyReviewed && !String(r.rev_url || "").trim().startsWith("http")) return false;
if (only2025Plus && Number(r.year || 0) < 2025) return false;
if (onlyRgbStripe) {
const ptL = String(r.ptype || "").toLowerCase();
const isOled = ptL.includes("oled");
const isRgbOled = ptL.includes("rgb-stripe") || ptL.includes("rgb stripe");
if (isOled && !isRgbOled) return false;
}
if (only5kPlus && !/(5k|6k|8k|5120x2160|5120x2880|6016x3384)/i.test(String(r.res || ""))) return false;
if (onlyDualMode && !/(dual[- ]?mode|480\s*гц|480hz|320hz|330hz)/i.test(String(r.ptype || "") + " " + String(r.use || ""))) return false;
if (onlyDp21 && !/(dp\s*2\.1|displayport\s*2\.1)/i.test(String(r.ports || ""))) return false;
if (noTierE && r.tier.startsWith("E")) return false;
if (!checkMultiSet(r, "brand", catalogMultiState.brand)) return false;
if (!checkMultiSet(r, "res", catalogMultiState.res)) return false;
if (!checkMultiSet(r, "panel", catalogMultiState.panel)) return false;
if (!checkMultiSet(r, "diag", catalogMultiState.diag)) return false;
if (!checkMultiSet(r, "hz", catalogMultiState.hz)) return false;
if (!checkMultiSet(r, "tier", catalogMultiState.tier)) return false;
const hideCnDups = (document.getElementById("chkCatHideCnDuplicates") || {}).checked || false;
if (hideCnDups && !r.is_ru && hasRuRetailTwinInCatalog(r)) return false;
if (q) {
const genBadge = GEN_OFFICIAL_BADGE[r.panel_gen] || "";
const genAlias = r.panel_gen === "qd_oled_gen5" ? "5 поколение 5го поколения 5-е поколение gen 5 5th gen qd-oled qd oled rgb-stripe v-stripe" :
(r.panel_gen === "qd_oled_gen4" ? "4 поколение 4го поколения 4-е поколение gen 4 4th gen qd-oled qd oled" :
(r.panel_gen === "woled_gen4" ? "4 поколение 4го поколения 4-е поколение gen 4 4th gen woled tandem" : ""));
const hay = (r.brand + " " + (r.brand.toLowerCase() === "thunderobot" ? "thunderbot " : "") + r.model + " " + r.ptype + " " + r.pmodel + " " + genBadge + " " + genAlias + " " + r.subp + " " + r.coat + " " + r.res + " " + r.hz + " " + r.diag + " " + r.oem + " " + r.comm + " " + r.ports + " " + r.reg).toLowerCase();
const tokens = typeof normalizeSmartSearchTokens === "function" ? normalizeSmartSearchTokens(q) : q.split(/\s+/).filter(Boolean);
if (!tokens.every(tok => hay.includes(tok))) return false;
}
return true;
});
if (onlyWorkMac) filtered = filtered.filter(r => /(3840|5120|6016|4K|5K|6K)/i.test(String(r.res || "")) && (r.has_kvm || /(usb-c|type-c|thunderbolt|kvm)/i.test(String(r.ports || "") + " " + String(r.kvm || ""))));
if (onlyPriced) filtered = filtered.filter(r => Number(r.hand) > 0);
window.__lastCatalogFiltered = filtered;
const _expCsvBtn = document.getElementById("btnExportCatalogCsv"); if (_expCsvBtn) _expCsvBtn.textContent = `⬇ CSV (${filtered.length})`;
const _rstBtn = document.getElementById("btnResetFilters");
if (_rstBtn) {
let _activeFltCnt = 0;
if ((document.getElementById("fltSearch") || {}).value?.trim()) _activeFltCnt++;
if (Number((document.getElementById("fltCatMaxHand") || {}).value) > 0) _activeFltCnt++;
Object.values(catalogMultiState || {}).forEach(s => { if (s && s.size) _activeFltCnt += s.size; });
["chkCatOnlyRu","chkCatOnly2026","chkCatTrueHdr", "chkCatPricedOnly","chkCatDirectRfFirst","chkCatWorkMac", "chkCatOnlyPriced","chkCatOnlyDjun","chkCatOnlyFav","chkCatOnlyReviewed","chkCat2025Plus","chkCatRgbStripe","chkCat5kPlus","chkCatDualMode","chkCatDp21","chkCatNoDsc","chkCatActive2024Plus"].forEach(cid => { if ((document.getElementById(cid) || {}).checked) _activeFltCnt++; });
_rstBtn.textContent = _activeFltCnt > 0 ? `Сбросить (${_activeFltCnt})` : "Сбросить";
}
const _cntInfoEl = document.getElementById("lblShownInfo") || document.getElementById("lblCatShown");
if (_cntInfoEl) {
const _dRe = /(dns-shop\.ru\/product\/|citilink\.ru\/product\/|ozon\.ru\/product\/|market\.yandex\.ru\/(product|card)\/|wildberries\.ru\/catalog\/\d+\/detail|regard\.ru\/product\/|onlinetrade\.ru\/catalogue\/.+-p\d+\.html|mvideo\.ru\/products\/|eldorado\.ru\/cat\/detail\/)/i;
const _rfCnt = filtered.filter(x => Array.isArray(x.stores) && x.stores.some(s => s && _dRe.test(String(s.url || "")))).length;
const _rvCnt = filtered.filter(x => String(x.rev_url || "").startsWith("http")).length;
let _bd = document.getElementById("lblCatalogMetaBreakdown");
if (!_bd) {
_bd = document.createElement("span");
_bd.id = "lblCatalogMetaBreakdown";
_bd.className = "ml-2 text-[11px] opacity-75";
_cntInfoEl.appendChild(_bd);
}
_bd.textContent = `• с карточкой РФ: ${_rfCnt} • с обзором: ${_rvCnt}`;
}
if (activeHeaderCol) {
const dir = activeHeaderAsc ? 1 : -1;
filtered.sort((a, b) => {
if (activeHeaderCol === "hand") { const ah = (hasDirectStoreCard(a) && Number(a.hand) > 0) ? Number(a.hand) : (dir > 0 ? 1e12 : -1); const bh = (hasDirectStoreCard(b) && Number(b.hand) > 0) ? Number(b.hand) : (dir > 0 ? 1e12 : -1); return (ah - bh) * dir; }
if (activeHeaderCol === "gtg") return (a.gtg80 - b.gtg80) * dir;
if (activeHeaderCol === "hz") return (a.max_hz - b.max_hz) * dir;
if (activeHeaderCol === "zones") {
const az = a.zones >= 100000 ? 99999 : a.zones;
const bz = b.zones >= 100000 ? 99999 : b.zones;
return (az - bz) * dir;
}
if (activeHeaderCol === "cr") return (a.cr - b.cr) * dir;
if (activeHeaderCol === "hdr") return ((a.hdr || a.sdr_max) - (b.hdr || b.sdr_max)) * dir;
if (activeHeaderCol === "tier") return (tierRankValue(a.tier) - tierRankValue(b.tier)) * dir;
if (activeHeaderCol === "model") return a.model.localeCompare(b.model, "ru") * dir;
return 0;
});
}
const _selSortVal = (document.getElementById("selCatalogSort") || {}).value || "default";
const _directRfFirst = ((document.getElementById("chkCatDirectRfFirst") || {}).checked || _selSortVal === "direct_rf_first");
if (_directRfFirst) {
const _directRe = /(dns-shop\.ru\/product\/|citilink\.ru\/product\/|ozon\.ru\/product\/|market\.yandex\.ru\/(product|card)\/|wildberries\.ru\/catalog\/\d+\/detail|regard\.ru\/product\/|onlinetrade\.ru\/catalogue\/.+-p\d+\.html|mvideo\.ru\/products\/|eldorado\.ru\/cat\/detail\/)/i;
const _hasDirect = (m) => Array.isArray(m.stores) && m.stores.some(s => s && _directRe.test(String(s.url || "")));
filtered.sort((a, b) => (_hasDirect(b) ? 1 : 0) - (_hasDirect(a) ? 1 : 0));
}
if (_selSortVal === "stores_desc") {
filtered.sort((a, b) => ((Array.isArray(b.stores) ? b.stores.length : 0) - (Array.isArray(a.stores) ? a.stores.length : 0)));
}
if (_selSortVal === "verified_price_asc") {
filtered.sort((a, b) => {
const pa = Number(a.price_verified_rub || 0), pb = Number(b.price_verified_rub || 0);
if (pa > 0 && pb > 0) return pa - pb;
if (pa > 0) return -1;
if (pb > 0) return 1;
return 0;
});
}
if (_selSortVal === "verified_price_desc") {
filtered.sort((a, b) => {
const pa = Number(a.price_verified_rub || 0), pb = Number(b.price_verified_rub || 0);
if (pa > 0 && pb > 0) return pb - pa;
if (pa > 0) return -1;
if (pb > 0) return 1;
return 0;
});
}
document.querySelectorAll(".sort-th").forEach(th => {
const ind = th.querySelector(".sort-ind");
if (!ind) return;
if (th.dataset.sortCol === activeHeaderCol) {
ind.textContent = activeHeaderAsc ? "↑" : "↓";
ind.className = "sort-ind text-amber-300 font-bold";
} else {
ind.textContent = "↕";
ind.className = "sort-ind text-slate-400";
}
});
window._lastFilteredCatalog = filtered;
updateCollapsibleFilterDrawerBadges();
renderActiveFilterPillsBar();
renderFilteredCohortSummaryBar(filtered);
document.getElementById("lblFilteredCount").textContent = filtered.length;
const totEl = document.getElementById("lblTotalModels");
if (totEl) totEl.textContent = DB.catalog.length;
const actBrEl = document.getElementById("lblActiveBrands");
if (actBrEl) actBrEl.textContent = String(new Set(filtered.map(x => x.brand)).size);
const actSubEl = document.getElementById("lblActiveSubBrands");
if (actSubEl) {
const activeSubCnt = SUBBRAND_RULES.filter(([, , , fn]) => filtered.some(fn)).length;
actSubEl.textContent = String(activeSubCnt);
}
const rMode = (document.getElementById("selRenderMode") || {}).value || "virtual";
const sliceToRender = rMode === "virtual" ? filtered.slice(0, virtualRenderLimit) : filtered;
const vMoreBox = document.getElementById("divVirtualMore");
if (vMoreBox) {
if (rMode === "virtual" && sliceToRender.length < filtered.length) {
vMoreBox.classList.remove("hidden");
document.getElementById("lblVirtualStatus").textContent = `Отрисовано ${sliceToRender.length} из ${filtered.length} подходящих моделей`;
} else {
vMoreBox.classList.add("hidden");
}
}
const trHead = document.getElementById("trCatalogHead");
if (trHead) {
if (isLiteMode) {
trHead.innerHTML = `
<th class="p-2.5 border-b border-slate-700 w-14 text-center">№ / </th>
<th data-sort-col="model" class="sort-th p-2.5 border-b border-slate-700 cursor-pointer">1. Монитор и Назначение <span class="sort-ind text-slate-400"><svg class="winui-sort-ico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" style="display:inline-block;vertical-align:-2px;opacity:.65;margin-left:3px"><path d="M7 15l5 5 5-5"/><path d="M7 9l5-5 5 5"/></svg></span></th>
<th data-sort-col="hz" class="sort-th p-2.5 border-b border-slate-700 cursor-pointer">2. Экран, Разрешение и Частота <span class="sort-ind text-slate-400"><svg class="winui-sort-ico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" style="display:inline-block;vertical-align:-2px;opacity:.65;margin-left:3px"><path d="M7 15l5 5 5-5"/><path d="M7 9l5-5 5 5"/></svg></span></th>
<th data-sort-col="hdr" class="sort-th p-2.5 border-b border-slate-700 cursor-pointer">3. Матрица, Покрытие и Яркость <span class="sort-ind text-slate-400"><svg class="winui-sort-ico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" style="display:inline-block;vertical-align:-2px;opacity:.65;margin-left:3px"><path d="M7 15l5 5 5-5"/><path d="M7 9l5-5 5 5"/></svg></span></th>
<th class="p-2.5 border-b border-slate-700">4. Порты, Звук и Подставка</th>
<th data-sort-col="hand" class="sort-th p-2.5 border-b border-slate-700 cursor-pointer">5. Оценка и Цена в магазинах <span class="sort-ind text-slate-400"><svg class="winui-sort-ico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" style="display:inline-block;vertical-align:-2px;opacity:.65;margin-left:3px"><path d="M7 15l5 5 5-5"/><path d="M7 9l5-5 5 5"/></svg></span></th>`;
} else {
trHead.innerHTML = `
<th class="p-2.5 border-b border-slate-700 w-14 text-center">№ / Сравн.</th>
<th data-sort-col="model" class="sort-th p-2.5 border-b border-slate-700 cursor-pointer">Бренд, Модель и Регион [CN]↔[RU] <span class="sort-ind text-slate-400"><svg class="winui-sort-ico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" style="display:inline-block;vertical-align:-2px;opacity:.65;margin-left:3px"><path d="M7 15l5 5 5-5"/><path d="M7 9l5-5 5 5"/></svg></span></th>
<th data-sort-col="tier" class="sort-th p-2.5 border-b border-slate-700 cursor-pointer">Тир / Сценарий <span class="sort-ind text-slate-400"><svg class="winui-sort-ico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" style="display:inline-block;vertical-align:-2px;opacity:.65;margin-left:3px"><path d="M7 15l5 5 5-5"/><path d="M7 9l5-5 5 5"/></svg></span></th>
<th data-sort-col="hz" class="sort-th p-2.5 border-b border-slate-700 cursor-pointer">Экран и Герцовка <span class="sort-ind text-slate-400"><svg class="winui-sort-ico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" style="display:inline-block;vertical-align:-2px;opacity:.65;margin-left:3px"><path d="M7 15l5 5 5-5"/><path d="M7 9l5-5 5 5"/></svg></span></th>
<th data-sort-col="zones" class="sort-th p-2.5 border-b border-slate-700 cursor-pointer">Матрица, Покрытие и Зоны FALD <span class="sort-ind text-slate-400"><svg class="winui-sort-ico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" style="display:inline-block;vertical-align:-2px;opacity:.65;margin-left:3px"><path d="M7 15l5 5 5-5"/><path d="M7 9l5-5 5 5"/></svg></span></th>
<th data-sort-col="gtg" class="sort-th p-2.5 border-b border-slate-700 cursor-pointer">Отклик GtG / Разгон / Lag <span class="sort-ind text-slate-400"><svg class="winui-sort-ico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" style="display:inline-block;vertical-align:-2px;opacity:.65;margin-left:3px"><path d="M7 15l5 5 5-5"/><path d="M7 9l5-5 5 5"/></svg></span></th>
<th data-sort-col="cr" class="sort-th p-2.5 border-b border-slate-700 cursor-pointer">Контраст и HDR по окнам APL <span class="sort-ind text-slate-400"><svg class="winui-sort-ico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" style="display:inline-block;vertical-align:-2px;opacity:.65;margin-left:3px"><path d="M7 15l5 5 5-5"/><path d="M7 9l5-5 5 5"/></svg></span></th>
<th class="p-2.5 border-b border-slate-700">Колонки / KVM / Высота</th>
<th data-sort-col="hand" class="sort-th p-2.5 border-b border-slate-700 cursor-pointer">Цена «на руки» (с пошлиной РФ) и Магазины <span class="sort-ind text-slate-400"><svg class="winui-sort-ico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" style="display:inline-block;vertical-align:-2px;opacity:.65;margin-left:3px"><path d="M7 15l5 5 5-5"/><path d="M7 9l5-5 5 5"/></svg></span></th>`;
}
}
const tbody = document.getElementById("tblCatalogBody");
tbody.innerHTML = sliceToRender.map((r, rowIdx) => {
const tierBadge = r.tier.startsWith("S") ? "winui-tier-badge winui-tier-s" :
r.tier.startsWith("A") ? "winui-tier-badge winui-tier-a" :
r.tier.startsWith("B") ? "winui-tier-badge winui-tier-b" : "winui-tier-badge winui-tier-low";
const spkBadge = r.has_spk
? `<div class="text-emerald-800 font-semibold" title="${r.spk.replace(/"/g, '&quot;')}">${formatSpkShort(r.spk)}</div>`
: `<div class="text-slate-400" title="${r.spk.replace(/"/g, '&quot;')}">Только 3.5 мм</div>`;
const kvmBadge = r.has_kvm
? `<div class="text-blue-800 font-semibold mt-0.5">Есть KVM-хаб</div>`
: "";
const revLink = r.rev_url
? `<a href="${r.rev_url}" target="_blank" rel="noopener" class="text-blue-600 hover:underline block mt-1" title="Открыть обзор: ${r.rev_auth}">Обзор: ${String(r.rev_auth || "Ссылка").replace(/^Сайт:\s*/i, "")}</a>`
: "";
const regBadge = r.reg.includes("CN")
? `<span class="inline-block bg-amber-100 text-amber-900 text-[10px] font-bold px-1.5 py-0.5 rounded mt-0.5">${r.reg}</span>`
: `<span class="inline-block bg-sky-100 text-sky-900 text-[10px] font-semibold px-1.5 py-0.5 rounded mt-0.5">${r.reg}</span>`;
const checked = compareIds.has(r.id) ? "checked" : "";
const faldLagBadge = r.in_lag.includes("всего +")
? `<div class="text-emerald-800 text-[10px] font-semibold mt-0.5">FALD без буфера</div>`
: (r.in_lag.includes("буферизирует кадр") ? `<div class="text-amber-900 text-[10px] font-semibold mt-0.5">FALD +8.5..9.8 мс</div>` : "");
if (isLiteMode) {
const hasUsbC = String(r.ports || "").toUpperCase().includes("USB-C") || String(r.ports || "").toUpperCase().includes("THUNDERBOLT");
return `<tr class="hover:bg-slate-50 align-top">
<td class="p-2.5 text-center">
<div class="text-[10px] font-bold text-slate-400 mb-0.5">#${rowIdx + 1}</div>
<div class="flex items-center justify-center gap-1">
<input type="checkbox" data-cmp-id="${r.id}" class="cmp-chk w-4 h-4 accent-blue-600 cursor-pointer" title="К сравнению" ${checked} />
<button type="button" data-fav-id="${r.id}" class="fav-btn text-sm leading-none ${favoriteIds.has(r.id) ? 'text-amber-400' : 'text-slate-300 hover:text-amber-400'}">${favoriteIds.has(r.id) ? "" : ""}</button>
</div>
</td>
<td class="p-2.5">
<button data-mdl-id="${r.id}" class="mdl-open-btn font-bold text-blue-700 hover:underline text-left block text-xs">${r.brand} — ${r.model}</button>${Array.isArray(r.stores) && r.stores.length ? `<span class="winui-store-cnt-pill-w245 inline-block ml-1 px-1.5 py-0.5 rounded border border-blue-200 dark:border-blue-800 bg-blue-50 dark:bg-blue-950/60 text-blue-700 dark:text-blue-300 text-[9px] font-semibold align-middle" title="Прямые карточки РФ: ${r.stores.map(s => s.name).join(", ")}">${r.stores.length} маг.</span>` : ""}${r.rev_url ? `<span class="winui-rev-pill-w175 inline-block ml-1 px-1.5 py-0.5 rounded border border-slate-300 dark:border-slate-600 bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-200 text-[9px] font-semibold align-middle" title="Есть инструментальный обзор: ${r.rev_auth || "Обзор"}">${/rtings/i.test(String(r.rev_url || "") + " " + String(r.rev_auth || "")) ? "RTINGS" : (/tftcentral/i.test(String(r.rev_url || "") + " " + String(r.rev_auth || "")) ? "TFTCentral" : "Обзор")}</span>` : ""}
<div class="text-[11px] text-slate-600 mt-0.5">${r.use}</div>
<div class="text-[11px] text-slate-500 mt-0.5">${r.comm}</div>
</td>
<td class="p-2.5">
<div class="font-bold text-slate-900">${r.diag}" • ${r.res}</div>
<div class="text-indigo-700 font-bold mt-0.5">${r.hz} Гц <span class="text-slate-500 font-normal">(${r.gtg80} мс)</span></div>
</td>
<td class="p-2.5">
<div class="font-bold text-slate-900">${r.ptype}</div>
<div class="text-slate-600 text-[11px]">${r.coat}</div>
<div class="text-slate-600 text-[11px] mt-0.5">Яркость: <strong>${r.sdr_max} нит</strong> (HDR: <strong>${r.hdr} нит</strong>)</div>
</td>
<td class="p-2.5 text-[11px]">
${spkBadge}
<div class="text-slate-700 mt-0.5">${hasUsbC ? "Есть USB-C / Thunderbolt" : "HDMI / DisplayPort"}</div>
<div class="text-slate-500 mt-0.5">${r.ergo.split(",")[0]}</div>
</td>
<td class="p-2.5">
<div class="mb-1"><span class="inline-block font-bold px-2 py-0.5 rounded ${tierBadge}">Оценка: ${r.tier}</span></div>
${renderPriceAndDutyHtml(r)}
<div class="mt-1">${renderStoreBadges(r.stores, r.brand, r.model)}</div>
</td>
</tr>`;
}
return `<tr class="hover:bg-slate-50 align-top">
<td class="p-2.5 text-center">
<div class="text-[10px] font-bold text-slate-400 mb-0.5">#${rowIdx + 1}</div>
<div class="flex items-center justify-center gap-1">
<input type="checkbox" data-cmp-id="${r.id}" class="cmp-chk w-4 h-4 accent-blue-600 cursor-pointer" title="Добавить к сравнению" ${checked} />
<button type="button" data-fav-id="${r.id}" class="fav-btn text-sm leading-none ${favoriteIds.has(r.id) ? 'text-amber-400' : 'text-slate-300 hover:text-amber-400'}" title="В избранное">${favoriteIds.has(r.id) ? "" : ""}</button>
</div>
</td>
<td class="p-2.5">
<button data-mdl-id="${r.id}" class="mdl-open-btn font-bold text-blue-700 hover:underline text-left block leading-snug">${r.model}</button>
<div class="flex flex-wrap items-center gap-1.5 mt-1">${regBadge}<span class="text-slate-500 text-[11px]">${r.brand} • ${r.year} г.</span></div>
${typeof buildQuickSpecBadgesHtml === 'function' ? buildQuickSpecBadgesHtml(r) : ''}
${getUserNote(r.id) ? `<div class="mt-1 bg-amber-100 text-amber-950 border border-amber-300 px-1.5 py-0.5 rounded text-[10px] font-semibold">${getUserNote(r.id)}</div>` : ""}
</td>
<td class="p-2.5">
<div class="flex flex-wrap items-center gap-1">
<span class="inline-block font-bold px-2 py-0.5 rounded ${tierBadge}">${r.tier}</span>
<span class="inline-block bg-indigo-50 text-indigo-900 border border-indigo-200 text-[10px] font-extrabold px-1.5 py-0.5 rounded" title="Средний балл по 6 осям Инженерного Радара">${computeSixAxisRadarScores(r).avgScore}/100</span>
</div>
<div class="text-[11px] text-slate-600 mt-1">${r.use}</div>
</td>
<td class="p-2.5">
<div class="font-semibold">${r.diag}" • ${r.res}</div>
<div class="text-indigo-700 font-bold mt-0.5">${r.hz} Гц</div>
</td>
<td class="p-2.5">
<div class="font-semibold text-slate-900">${r.ptype}</div>
<div class="text-slate-600 text-[11px]">Матрица: <strong>${r.pmodel}</strong></div>
<div class="text-slate-500 text-[11px]">${r.coat} ${r.zones > 0 && r.zones < 100000 ? "• <strong>" + r.zones + " зон</strong>" : ""}</div>
</td>
<td class="p-2.5">
<div class="font-bold">${r.gtg80} мс (GtG 80%)</div>
<div class="text-slate-500 text-[11px]">GtG 100%: ${r.gtg100} мс</div>
<div class="text-teal-800 text-[11px] font-medium">OD: ${r.od}</div>
${faldLagBadge}
</td>
<td class="p-2.5">
<div>Контраст: <strong>${r.cr >= 100000 ? "∞:1 (OLED)" : r.cr + ":1"}</strong></div>
<div>SDR: <strong>${r.sdr_min}–${r.sdr_max} нит</strong></div>
<div class="text-[11px] text-amber-900 font-medium mt-0.5">HDR APL: ${r.hdr_apl}</div>
</td>
<td class="p-2.5 text-[11px]">
${spkBadge}
${kvmBadge}
<div class="text-slate-500 mt-0.5" title="${r.h_mm.replace(/"/g, '&quot;')}">${formatHeightShort(r.h_mm)}</div>
</td>
<td class="p-2.5">
${renderPriceAndDutyHtml(r)}
${buildDeltaAgainstPinnedReferenceHtml(r)}
<div>${renderStoreBadges(r.stores, r.brand, r.model)}</div>
${revLink}
</td>
</tr>`;
}).join("");
const gridWrap = document.getElementById("divCatalogGridContainer");
const tblWrap = document.getElementById("divCatalogTableWrap");
if (gridWrap && tblWrap) {
gridWrap.classList.toggle("hidden", !isCatalogGridView);
tblWrap.classList.toggle("hidden", isCatalogGridView);
if (isCatalogGridView) {
gridWrap.innerHTML = sliceToRender.map((r, rowIdx) => {
const ey = computeEyeSafeScore(r);
const gv = computeGpuAndCableVerdict(r);
const fp = computeGpuFpsAndUpscaling(r);
const checked = compareIds.has(r.id) ? "checked" : "";
return `<div class="bg-white dark:bg-slate-900 rounded-2xl border border-slate-200 dark:border-slate-700 p-3.5 shadow-sm flex flex-col justify-between space-y-2.5 text-xs">
<div class="space-y-1.5">
<div class="flex items-center justify-between gap-2">
<div class="flex items-center gap-1.5">
<span class="font-bold text-slate-400">#${rowIdx + 1}</span>
<input type="checkbox" data-cmp-id="${r.id}" class="cmp-chk w-4 h-4 accent-blue-600 cursor-pointer" title="К сравнению" ${checked} />
<button type="button" data-fav-id="${r.id}" class="fav-btn text-sm leading-none ${favoriteIds.has(r.id) ? 'text-amber-400' : 'text-slate-300'}">${favoriteIds.has(r.id) ? "" : ""}</button>
<span class="winui-tier-badge ${r.tier.startsWith('S')?'winui-tier-s':r.tier.startsWith('A')?'winui-tier-a':r.tier.startsWith('B')?'winui-tier-b':'winui-tier-low'} text-[11px]">Тир ${r.tier.split(" ")[0]}</span>
</div>
<button type="button" data-pvz-id="${r.id}" class="pvz-open-btn winui-store-btn" style="margin:0!important;padding:2px 8px!important;">ПВЗ</button>
</div>
<button type="button" data-mdl-id="${r.id}" class="mdl-open-btn font-extrabold text-blue-700 hover:underline text-left text-sm block">${r.brand} — ${r.model}</button>${r.rev_url ? `<span class="winui-rev-pill-w175 inline-block ml-1 px-1.5 py-0.5 rounded border border-slate-300 dark:border-slate-600 bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-200 text-[9px] font-semibold align-middle" title="Есть инструментальный обзор: ${r.rev_auth || "Обзор"}">${/rtings/i.test(String(r.rev_url || "") + " " + String(r.rev_auth || "")) ? "RTINGS" : (/tftcentral/i.test(String(r.rev_url || "") + " " + String(r.rev_auth || "")) ? "TFTCentral" : "Обзор")}</span>` : ""}
<div class="text-slate-500 text-[11px]">${r.reg} • ${r.year} г. • OEM: ${r.oem.split("|")[0]}</div>
<div class="grid grid-cols-2 gap-1.5 bg-slate-50 dark:bg-slate-800 p-2 rounded-xl border border-slate-200/80 dark:border-slate-700 text-[11px]">
<div><strong>Экран:</strong> ${r.diag}" ${r.res}</div>
<div><strong>Частота:</strong> <span class="text-indigo-700 font-bold">${r.hz} Гц</span> (${r.gtg80} мс)</div>
<div><strong>Матрица:</strong> ${r.ptype} (${r.pmodel})</div>
<div><strong>Яркость:</strong> SDR ${r.sdr_max} / HDR ${r.hdr} нит</div>
<div><strong>Покрытие:</strong> ${r.coat}</div>
<div><strong>Звук:</strong> ${r.has_spk ? "" + formatSpkShort(r.spk) : "Только 3.5 мм"}</div>
</div>
<div class="text-slate-700 dark:text-slate-300 text-[11px]"><strong>Для чего:</strong> ${r.use}</div>
<div class="text-slate-600 dark:text-slate-400 text-[11px]">${r.comm}</div>
<div class="flex flex-wrap gap-1 pt-0.5">
<span class="border text-[10px] font-semibold px-1.5 py-0.5 rounded ${ey.badgeCls}">Глаза: ${ey.score}/100</span>
<span class="border text-[10px] font-semibold px-1.5 py-0.5 rounded ${gv.badgeCls}">${gv.shortBadge} • ~${fp.espFps} FPS</span>
</div>
</div>
<div class="pt-2 border-t border-slate-100 dark:border-slate-800 space-y-1.5">
<div class="flex items-center justify-between gap-2">
<div>${renderPriceAndDutyHtml(r)}</div>
<button type="button" data-mdl-id="${r.id}" class="mdl-open-btn winui-store-btn" style="margin:0!important;padding:4px 10px!important;">Открыть карточку</button>
</div>
<div>${renderStoreBadges(r.stores, r.brand, r.model)}</div>
</div>
</div>`;
}).join("");
}
}
}
let virtualRenderLimit = 60;
document.getElementById("tblCatalogBody").addEventListener("click", e => {
const btn = e.target.closest(".mdl-open-btn");
if (btn) {
openModelModal(Number(btn.dataset.mdlId));
return;
}
const pvzBtn = e.target.closest(".pvz-open-btn");
if (pvzBtn) {
openPvzInspectionModal(Number(pvzBtn.dataset.pvzId));
return;
}
const briefBtn = e.target.closest(".btn-copy-row-brief");
if (briefBtn) {
copyRowBriefCard(Number(briefBtn.dataset.copyBriefId));
return;
}
const compBtn = e.target.closest(".btn-row-competitors");
if (compBtn) {
filterRowDirectCompetitors(Number(compBtn.dataset.compFilterId));
return;
}
const editPriceBtn = e.target.closest(".btn-edit-row-price");
if (editPriceBtn) {
promptQuickEditRowPrice(Number(editPriceBtn.dataset.editPriceId));
return;
}
const peekBtn = e.target.closest(".btn-inline-quick-peek");
if (peekBtn) {
const pid = Number(peekBtn.dataset.peekId);
if (expandedQuickPeekIds.has(pid)) expandedQuickPeekIds.delete(pid);
else expandedQuickPeekIds.add(pid);
renderCatalog();
return;
}
const pinBtn = e.target.closest(".btn-pin-reference-mdl");
if (pinBtn) {
setPinnedReferenceMonitor(Number(pinBtn.dataset.pinId));
return;
}
const noteBtn = e.target.closest(".btn-edit-row-note");
if (noteBtn) {
promptEditUserNoteForModel(Number(noteBtn.dataset.noteId));
return;
}
const favBtn = e.target.closest(".fav-btn");
if (favBtn) {
const fid = Number(favBtn.dataset.favId);
if (favoriteIds.has(fid)) favoriteIds.delete(fid);
else favoriteIds.add(fid);
saveFavorites();
renderCatalog();
return;
}
const syncBtn = e.target.closest(".btn-sync-single");
if (syncBtn) {
syncLivePriceForModelById(Number(syncBtn.dataset.syncPriceId), syncBtn);
}
});
function parsePriceFromHtmlText(rawText) {
if (!rawText) return null;
const jsonPrice = rawText.match(/"(?:price|lowPrice|finalPrice|salePrice)"\s*:\s*"?(\d{4,6})(?:\.\d+)?"?/i);
if (jsonPrice) {
const val = Number(jsonPrice[1]);
if (val >= 4500 && val <= 650000) return val;
}
const metaPrice = rawText.match(/itemprop=["']price["'][^>]*content=["'](\d{4,6})/i) ||
rawText.match(/property=["']product:price:amount["'][^>]*content=["'](\d{4,6})/i);
if (metaPrice) {
const val = Number(metaPrice[1]);
if (val >= 4500 && val <= 650000) return val;
}
const rubMatches = Array.from(rawText.matchAll(/(\d{1,3}(?:[\s\u00A0]\d{3})+)\s*₽/g));
for (const m of rubMatches) {
const val = Number(m[1].replace(/[\s\u00A0]/g, ""));
if (val >= 4500 && val <= 650000) return val;
}
return null;
}
async function fetchLivePriceFromUrl(url) {
const endpoints = [
`https://api.allorigins.win/raw?url=${encodeURIComponent(url)}`,
`https://r.jina.ai/${url}`,
];
for (const ep of endpoints) {
try {
const ctrl = new AbortController();
const timer = setTimeout(() => ctrl.abort(), 4500);
const resp = await fetch(ep, { signal: ctrl.signal });
clearTimeout(timer);
if (!resp.ok) continue;
const txt = await resp.text();
const parsed = parsePriceFromHtmlText(txt);
if (parsed) return parsed;
} catch (e) {}
}
return null;
}
function applyNewLivePriceToModel(r, newRub, sourceLabel) {
const rateEur = Number((document.getElementById("inpRateEur") || {}).value) || 105;
const rateUsd = Number((document.getElementById("inpRateUsd") || {}).value) || 94.5;
const rateCny = Number((document.getElementById("inpRateCny") || {}).value) || 13.2;
const limitEur = Number((document.getElementById("inpDutyLimitEur") || {}).value) || 200;
const dutyPct = Number((document.getElementById("inpDutyPct") || {}).value) || 15;
const thresholdRub = Math.round(rateEur * limitEur);
r.rub = newRub;
r._base_rub = newRub;
r.usd = Math.round(newRub / rateUsd);
r._base_usd = r.usd;
r.cny = Math.round(newRub / rateCny);
r._base_cny = r.cny;
const isDomesticStore = /(?:dns-shop|regard|citilink|onlinetrade|регард|ситилинк|онлайнтрейд)/i.test(String(sourceLabel || "") + " " + ((r.stores && r.stores[0] && r.stores[0].url) || ""));
const isCn = String(r.reg || "").includes("CN") && !r.is_ru && !isDomesticStore;
r.duty = (isCn && newRub > thresholdRub) ? Math.round((newRub - thresholdRub) * (dutyPct / 100)) : 0;
r.hand = r.rub + r.duty;
const now = new Date();
r._live_updated = `${String(now.getHours()).padStart(2, "0")}:${String(now.getMinutes()).padStart(2, "0")} (${sourceLabel})`;
DB.market_rf.forEach(m => {
const mb = m.model.split("[")[0].split("↔")[0].split("(")[0].trim().toLowerCase();
if (mb === r.model.toLowerCase() || r.model.toLowerCase().includes(mb)) {
m.rub = r.rub;
m._base_rub = r.rub;
m.duty = r.duty;
m.hand = r.hand;
}
});
DB.flagships.forEach(f => {
const fb = f.model.split("(")[0].trim().toLowerCase();
if (fb === r.model.toLowerCase()) {
f.rub = r.rub;
f.usd = r.usd;
}
});
try {
const saved = JSON.parse(localStorage.getItem("monitor_db_live_prices") || "{}");
saved[r.id] = { rub: r.rub, updated: r._live_updated };
localStorage.setItem("monitor_db_live_prices", JSON.stringify(saved));
} catch(e) {}
}
async function syncLivePriceForModelById(id, btnEl) {
const r = DB.catalog.find(x => x.id === id);
if (!r || !r.stores || !r.stores.length) return;
const primaryStore = r.stores[0];
if (btnEl) {
btnEl.textContent = "Запрос...";
btnEl.disabled = true;
}
showToast(`Запрос актуальной цены «${r.model}» по ссылке ${primaryStore.name}...`);
const liveRub = await fetchLivePriceFromUrl(primaryStore.url);
if (liveRub) {
applyNewLivePriceToModel(r, liveRub, primaryStore.name);
renderCatalog();
renderFinder();
renderMarket();
renderFlagships();
renderReferenceSheets();
showToast(`Цена «${r.model}» обновлена онлайн по ссылке: ${liveRub.toLocaleString("ru-RU")} ₽ (на руки: ${r.hand.toLocaleString("ru-RU")} ₽)`);
} else {
if (btnEl) {
btnEl.textContent = "По ссылке";
btnEl.disabled = false;
}
const manual = typeof window.prompt === "function"
? window.prompt(`Маркетплейс (${primaryStore.name}) защищен от авто-парсинга CORS/Captcha.
Ссылка: ${primaryStore.url}
Введите актуальную цену с витрины (₽) для автоматического пересчета пошлины и цены «на руки»:`, String(r.rub))
: null;
if (manual && !isNaN(Number(manual)) && Number(manual) >= 3000) {
applyNewLivePriceToModel(r, Math.round(Number(manual)), primaryStore.name);
renderCatalog();
renderFinder();
renderMarket();
renderFlagships();
renderReferenceSheets();
showToast(`Цена «${r.model}» пересчитана: ${r.rub.toLocaleString("ru-RU")} ₽ (пошлина: ${r.duty.toLocaleString("ru-RU")} ₽, на руки: ${r.hand.toLocaleString("ru-RU")} ₽)`);
}
}
}
function applyPricesLiveJsonObject(jsonObj, sourceTag = "prices_live.json") {
if (!jsonObj || !jsonObj.models) return 0;
let cnt = 0;
Object.entries(jsonObj.models).forEach(([idStr, item]) => {
const r = DB.catalog.find(x => x.id === Number(idStr) || x.model === item.model);
if (r && item.rub) {
if (item.min_rub) r.min_rub = Number(item.min_rub);
applyNewLivePriceToModel(r, Number(item.rub), sourceTag);
cnt++;
}
});
if (cnt > 0) {
renderCatalog();
renderFinder();
renderMarket();
renderFlagships();
renderReferenceSheets();
}
return cnt;
}
async function autoLoadExternalPricesLiveJson() {
try {
if (window.location && window.location.protocol && window.location.protocol.startsWith("http")) {
const resp = await fetch("./prices_live.json", { cache: "no-store" });
if (resp.ok) {
const data = await resp.json();
const cnt = applyPricesLiveJsonObject(data, "авто prices_live.json");
if (cnt > 0) showToast(`Автоматически подгружены актуальные цены из prices_live.json (${cnt} мод.)`);
}
}
} catch (e) {}
}
document.getElementById("btnSyncLivePrices").addEventListener("click", () => {
const m = document.getElementById("mdlLivePrices");
m.classList.remove("hidden");
m.classList.add("flex");
});
document.getElementById("btnCloseLivePrices").addEventListener("click", () => {
const m = document.getElementById("mdlLivePrices");
m.classList.add("hidden");
m.classList.remove("flex");
});
document.getElementById("btnRunBatchLiveSync").addEventListener("click", async () => {
const btn = document.getElementById("btnRunBatchLiveSync");
const candidates = DB.catalog.filter(hasDirectStoreCard).slice(0, 12);
btn.textContent = "Проверка витрин...";
btn.disabled = true;
showToast(`Запуск онлайн-проверки цен по прямым ссылкам (${candidates.length} витрин)...`);
let updatedCount = 0;
for (const r of candidates) {
const liveRub = await fetchLivePriceFromUrl(r.stores[0].url);
if (liveRub) {
applyNewLivePriceToModel(r, liveRub, r.stores[0].name);
updatedCount++;
}
}
btn.textContent = "Запустить онлайн-обновление по ссылкам";
btn.disabled = false;
renderCatalog();
renderFinder();
renderMarket();
renderFlagships();
renderReferenceSheets();
if (updatedCount > 0) {
showToast(`Онлайн-обновление завершено: актуализировано ${updatedCount} цен!`);
} else {
showToast("ℹ Для защиты от CORS используйте кнопку «По ссылке» у нужной модели или загрузите prices_live.json");
}
});
document.getElementById("btnDownloadPricesJson").addEventListener("click", () => {
const out = {
updated_at: new Date().toISOString(),
models: {}
};
DB.catalog.filter(hasDirectStoreCard).forEach(r => {
out.models[r.id] = {
model: r.model,
rub: r.rub,
min_rub: r.min_rub || Math.round(r.rub * 0.92),
store: r.stores[0].name,
url: r.stores[0].url
};
});
const blob = new Blob([JSON.stringify(out, null, 2)], { type: "application/json" });
const a = document.createElement("a");
a.href = URL.createObjectURL(blob);
a.download = "prices_live.json";
a.click();
showToast("Слепок цен prices_live.json сохранен");
});
document.getElementById("inpUploadPricesJson").addEventListener("change", e => {
const file = (e.target.files || [])[0];
if (!file) return;
const reader = new FileReader();
reader.onload = ev => {
try {
const parsed = JSON.parse(ev.target.result);
const cnt = applyPricesLiveJsonObject(parsed, "импорт JSON");
showToast(`Обновлено цен из файла prices_live.json: ${cnt}`);
} catch (err) {
showToast("Ошибка чтения JSON-файла цен");
}
};
reader.readAsText(file);
});
function linkifyMonitorListText(rawTxt) {
if (!rawTxt) return "";
return String(rawTxt).split(/,\s*|\s+↔\s+/).map((chunk, idx, arr) => {
const clean = chunk.trim();
const cid = resolveCatalogModelId(clean);
const sep = idx < arr.length - 1 ? ", " : "";
if (cid) {
return `<button type="button" data-open-mdl-id="${cid}" class="text-blue-700 hover:underline font-bold text-left">${clean}</button>${sep}`;
}
return `${clean}${sep}`;
}).join("");
}
function initGpuQuickModelSelect() {
const qSel = document.getElementById("selGpuQuickModel");
if (!qSel || (qSel.options && qSel.options.length > 0)) return;
const featured = [];
const seen = new Set();
DB.flagships.slice(0, 12).forEach(f => {
const cid = resolveCatalogModelId(f.model, f.cat_id);
const catItem = DB.catalog.find(x => x.id === cid);
if (catItem && !seen.has(catItem.id)) { seen.add(catItem.id); featured.push(catItem); }
});
DB.market_rf.slice(0, 18).forEach(m => {
const cid = resolveCatalogModelId(m.model, m.cat_id);
const catItem = DB.catalog.find(x => x.id === cid);
if (catItem && !seen.has(catItem.id)) { seen.add(catItem.id); featured.push(catItem); }
});
DB.catalog.slice(0, 50).forEach(c => {
if (!seen.has(c.id)) { seen.add(c.id); featured.push(c); }
});
qSel.innerHTML = featured.map(r => `<option value="${r.id}">${r.brand} — ${r.model} (${r.diag}" ${r.res} • ${r.max_hz} Гц)</option>`).join("");
}
function updateGpuCalcBarSummary() {
initGpuQuickModelSelect();
const gpuKey = (document.getElementById("selUserGpu") || {}).value || "rtx40";
const meta = GPU_PROFILES_META[gpuKey] || GPU_PROFILES_META.rtx40;
const hintBox = document.getElementById("divGpuSummaryHint");
const qBox = document.getElementById("divGpuQuickModelResult");
const qSel = document.getElementById("selGpuQuickModel");
let noDscCnt = 0, dscCnt = 0, limitedCnt = 0;
DB.catalog.forEach(r => {
let w = 2560, h = 1440;
const mRes = String(r.res || "").match(/(\d{3,4})\s*[xх×]\s*(\d{3,4})/i);
if (mRes) { w = Number(mRes[1]); h = Number(mRes[2]); }
else if (r.cat === "FHD") { w = 1920; h = 1080; }
else if (r.cat === "4K") { w = 3840; h = 2160; }
else if (r.cat === "UW") { w = 3440; h = 1440; }
else if (r.cat === "5K8K") { w = 5120; h = 2880; }
const hz = Number(r.max_hz) || 144;
const gbps = (w * h * hz * 30 * 1.07) / 1e9;
const portsStr = String(r.ports || "").toUpperCase();
const hasDp21 = portsStr.includes("DP 2.1") || portsStr.includes("DISPLAYPORT 2.1") || portsStr.includes("UHBR");
const hasHdmi21 = portsStr.includes("HDMI 2.1");
if (gpuKey === "console") {
if (hasHdmi21) noDscCnt++;
else limitedCnt++;
} else if (!meta.hasDsc) {
if (gbps <= 25.92) noDscCnt++;
else limitedCnt++;
} else if ((meta.hasDp21 && hasDp21 && gbps <= meta.maxDataGbps) || gbps <= 25.92 || (hasHdmi21 && gbps <= 42.6 && gpuKey !== "rtx20_rx6000")) {
noDscCnt++;
} else {
dscCnt++;
}
});
if (hintBox) {
hintBox.innerHTML = `
<div><strong>Активный видеоадаптер:</strong> ${meta.title}</div>
<div>• <strong>Видеовыходы карты:</strong> ${meta.ports}</div>
<div>• <strong>Рекомендуемый кабель:</strong> ${meta.cableRec}</div>
<div>• <strong>Статистика по всей базе (${DB.catalog.length} мод.) для «${meta.short}»:</strong> без сжатия DSC: <strong>${noDscCnt} мод.</strong> • через VESA DSC 1.2a: <strong>${dscCnt} мод.</strong>${limitedCnt > 0 ? ` • с лимитом частоты: <strong class="text-rose-700">${limitedCnt} мод.</strong>` : ""}</div>
`;
}
if (qBox && qSel) {
const selId = Number(qSel.value) || DB.catalog[0].id;
const r = DB.catalog.find(x => x.id === selId) || DB.catalog[0];
const gv = computeGpuAndCableVerdict(r);
const fp = computeGpuFpsAndUpscaling(r);
const c = computeDetailedCableAndDsc(r);
qBox.innerHTML = `
<div class="flex flex-wrap items-center justify-between gap-2 mb-1">
<div><strong>Тест совместимости:</strong> <button type="button" data-open-mdl-id="${r.id}" class="text-blue-700 hover:underline font-extrabold">${r.brand} ${r.model}</button> (${r.diag}" ${r.res} @ ${r.max_hz} Гц)</div>
<button type="button" data-open-mdl-id="${r.id}" class="bg-blue-600 hover:bg-blue-700 text-white font-bold px-2 py-0.5 rounded text-[10px]">Открыть полный паспорт →</button>
</div>
<div>• <strong>Поток видеосигнала 10-bit 4:4:4:</strong> <strong>${c.gbps10bit} Гбит/с</strong> (8-bit: ${c.gbps8bit} Гбит/с) • Порты монитора: ${r.ports}</div>
<div>• <strong>Вердикт для «${meta.short}»:</strong> <span class="font-bold">${gv.verdict}</span></div>
<div>• <strong>Прогноз FPS на «${meta.short}»:</strong> Киберспорт (CS2/Valorant): <strong>~${fp.espFps} FPS</strong> (${fp.utilEspPct}% от ${fp.hz} Гц) • ААА Натив: <strong>~${fp.aaaNatFps} FPS</strong> • ААА с DLSS/FSR: <strong>~${fp.aaaUpsFps} FPS</strong></div>
`;
}
}
document.getElementById("btnOpenGpuCalc").addEventListener("click", () => {
const bar = document.getElementById("divGpuCalcBar");
bar.classList.toggle("hidden");
if (!bar.classList.contains("hidden")) {
updateGpuCalcBarSummary();
}
});
document.getElementById("selUserGpu").addEventListener("change", () => {
updateGpuCalcBarSummary();
renderCatalog();
renderFinder();
if (currentTab === "compare") renderCompare();
const mdl = document.getElementById("mdlDetail");
if (mdl && !mdl.classList.contains("hidden") && currentModalModelId) {
openModelModal(currentModalModelId);
}
const gpuKey = (document.getElementById("selUserGpu") || {}).value || "rtx40";
const meta = GPU_PROFILES_META[gpuKey] || GPU_PROFILES_META.rtx40;
showToast(`Выбрана видеокарта «${meta.short}»: пересчитаны Гбит/с, DSC и FPS для всех ${DB.catalog.length} мониторов!`);
});
const selGpuQuickEl = document.getElementById("selGpuQuickModel");
if (selGpuQuickEl) {
selGpuQuickEl.addEventListener("change", updateGpuCalcBarSummary);
}
document.addEventListener("click", e => {
const openBtn = e.target.closest("[data-open-mdl-id]");
if (openBtn) {
openModelModal(Number(openBtn.dataset.openMdlId));
}
});
updateGpuCalcBarSummary();
let deferredPwaPrompt = null;
try {
const manifestObj = {
name: "monitor_full_database — База мониторов",
short_name: "Мониторы БД",
start_url: "./monitor_full_database.html",
display: "standalone",
background_color: "#0f172a",
theme_color: "#0f172a",
icons: [{
src: "data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><rect width='100' height='100' rx='20' fill='%231e293b'/><rect x='14' y='18' width='72' height='48' rx='6' fill='%2338bdf8'/><rect x='42' y='66' width='16' height='12' fill='%2394a3b8'/><rect x='28' y='78' width='44' height='6' rx='3' fill='%23e2e8f0'/></svg>",
sizes: "192x192",
type: "image/svg+xml"
}]
};
const mLink = document.getElementById("lnkPwaManifest");
if (mLink) {
mLink.href = "data:application/manifest+json;utf8," + encodeURIComponent(JSON.stringify(manifestObj));
}
if (window.addEventListener) {
window.addEventListener("beforeinstallprompt", e => {
e.preventDefault();
deferredPwaPrompt = e;
});
}
} catch (e) {}
document.getElementById("btnOpenPwaModal").addEventListener("click", () => {
const m = document.getElementById("mdlPwaGuide");
m.classList.remove("hidden");
m.classList.add("flex");
});
document.getElementById("btnClosePwaModal").addEventListener("click", () => {
const m = document.getElementById("mdlPwaGuide");
m.classList.add("hidden");
m.classList.remove("flex");
});
document.getElementById("btnTriggerNativePwaInstall").addEventListener("click", async () => {
if (deferredPwaPrompt) {
deferredPwaPrompt.prompt();
await deferredPwaPrompt.userChoice;
deferredPwaPrompt = null;
} else {
showToast("Используйте меню браузера «Установить приложение / На главный экран»");
}
});
autoLoadExternalPricesLiveJson();
const chkFavEl = document.getElementById("chkCatOnlyFav");
if (chkFavEl) chkFavEl.addEventListener("change", renderCatalog);
const chkEyeEl = document.getElementById("chkCatEyeSafe");
if (chkEyeEl) chkEyeEl.addEventListener("change", renderCatalog);
const chkCreatorEl = document.getElementById("chkCatCreator");
if (chkCreatorEl) chkCreatorEl.addEventListener("change", renderCatalog);
const chkConsoleEl = document.getElementById("chkCatConsole");
if (chkConsoleEl) chkConsoleEl.addEventListener("change", renderCatalog);
const chkWhiteEl = document.getElementById("chkCatWhiteBody");
if (chkWhiteEl) chkWhiteEl.addEventListener("change", renderCatalog);
const chkFlatEl = document.getElementById("chkCatFlatBase");
if (chkFlatEl) chkFlatEl.addEventListener("change", renderCatalog);
const chkNoLotEl = document.getElementById("chkCatNoLottery");
if (chkNoLotEl) chkNoLotEl.addEventListener("change", renderCatalog);
const chkCodingEl = document.getElementById("chkCatCoding");
if (chkCodingEl) chkCodingEl.addEventListener("change", renderCatalog);
const chkDirStoreEl = document.getElementById("chkCatDirectStore");
if (chkDirStoreEl) chkDirStoreEl.addEventListener("change", renderCatalog);
const chkNightDarkEl = document.getElementById("chkCatNightDark");
if (chkNightDarkEl) chkNightDarkEl.addEventListener("change", renderCatalog);
const chkDp21El = document.getElementById("chkCatDp21");
if (chkDp21El) chkDp21El.addEventListener("change", renderCatalog);
const chkCompactPortableEl = document.getElementById("chkCatCompactPortable");
if (chkCompactPortableEl) chkCompactPortableEl.addEventListener("change", renderCatalog);
const chkMacReadyEl = document.getElementById("chkCatMacReady");
if (chkMacReadyEl) chkMacReadyEl.addEventListener("change", renderCatalog);
const chkUltraEyeCareEl = document.getElementById("chkCatUltraEyeCare");
if (chkUltraEyeCareEl) chkUltraEyeCareEl.addEventListener("change", renderCatalog);
const chkLinuxReadyEl = document.getElementById("chkCatLinuxReady");
if (chkLinuxReadyEl) chkLinuxReadyEl.addEventListener("change", renderCatalog);
const chkDp21Uhbr20El = document.getElementById("chkCatDp21Uhbr20");
if (chkDp21Uhbr20El) chkDp21Uhbr20El.addEventListener("change", renderCatalog);
const chkDaisyChainEl = document.getElementById("chkCatDaisyChain");
if (chkDaisyChainEl) chkDaisyChainEl.addEventListener("change", renderCatalog);
const chkGoodSpk = document.getElementById("chkCatGoodSpeakers");
if (chkGoodSpk) chkGoodSpk.addEventListener("change", () => renderCatalog());
const btnGridToggle = document.getElementById("btnToggleCatalogGridView");
if (btnGridToggle) {
btnGridToggle.addEventListener("click", () => {
isCatalogGridView = !isCatalogGridView;
btnGridToggle.textContent = isCatalogGridView ? "Вид: Вернуть Таблицу" : "Вид: Таблица ↔ Плитка карточек";
renderCatalog();
});
}
const gridEl = document.getElementById("divCatalogGridContainer");
if (gridEl) {
gridEl.addEventListener("click", e => {
const btn = e.target.closest(".mdl-open-btn");
if (btn) { openModelModal(Number(btn.dataset.mdlId)); return; }
const pvzBtn = e.target.closest(".pvz-open-btn");
if (pvzBtn) { openPvzInspectionModal(Number(pvzBtn.dataset.pvzId)); return; }
const favBtn = e.target.closest(".fav-btn");
if (favBtn) {
const fid = Number(favBtn.dataset.favId);
if (favoriteIds.has(fid)) favoriteIds.delete(fid); else favoriteIds.add(fid);
saveFavorites(); renderCatalog();
}
});
gridEl.addEventListener("change", e => {
const chk = e.target.closest(".cmp-chk");
if (chk) {
const cid = Number(chk.dataset.cmpId);
if (chk.checked) {
if (compareIds.size >= 4) { chk.checked = false; showToast("В сравнение можно добавить до 4 моделей"); return; }
compareIds.add(cid);
} else { compareIds.delete(cid); }
renderCompare();
}
});
}
const chkDualReset = document.getElementById("chkCatNativeDualMode"); if (chkDualReset) chkDualReset.checked = false;
const chkHideCnReset = document.getElementById("chkCatHideCnDuplicates"); if (chkHideCnReset) chkHideCnReset.checked = false;
const selGenReset = document.getElementById("fltCatPanelGen"); if (selGenReset) selGenReset.value = "all";
const selDeskReset = document.getElementById("fltCatDeskDepth"); if (selDeskReset) selDeskReset.value = "all";
const selPortReset = document.getElementById("fltCatPortCombo"); if (selPortReset) selPortReset.value = "all";
const selCoatReset = document.getElementById("fltCatCoatingType"); if (selCoatReset) selCoatReset.value = "all";
const chkTrue10El = document.getElementById("chkCatTrue10BitOrSensor");
if (chkTrue10El) chkTrue10El.addEventListener("change", () => renderCatalog());
const chkIntPsuEl = document.getElementById("chkCatInternalPsu");
if (chkIntPsuEl) chkIntPsuEl.addEventListener("change", () => renderCatalog());
const chkWebcamEl = document.getElementById("chkCatWebcamMic");
if (chkWebcamEl) chkWebcamEl.addEventListener("change", () => renderCatalog());
const selFontSizeEl = document.getElementById("selCatalogFontSize");
if (selFontSizeEl) {
selFontSizeEl.addEventListener("change", () => {
const tbl = document.getElementById("tblCatalogMain");
if (!tbl) return;
tbl.classList.remove("cat-font-compact", "cat-font-large");
if (selFontSizeEl.value === "compact") tbl.classList.add("cat-font-compact");
else if (selFontSizeEl.value === "large") tbl.classList.add("cat-font-large");
});
}
const btnSharpFs = document.getElementById("btnLabSharpFullscreen");
const cnvSharp = document.getElementById("cnvLabSharpnessGeo");
if (btnSharpFs && cnvSharp) {
btnSharpFs.addEventListener("click", () => { try { if (cnvSharp.requestFullscreen) cnvSharp.requestFullscreen(); } catch(e) {} });
}
renderSharpnessAndSiemensCanvas();
const btnOpenShare = document.getElementById("btnOpenShareSelectionModal");
if (btnOpenShare) btnOpenShare.addEventListener("click", openShareSelectionModal);
const btnCloseShare = document.getElementById("btnCloseShareSelectionModal");
if (btnCloseShare) btnCloseShare.addEventListener("click", () => {
const m = document.getElementById("mdlShareSelection");
if (m) { m.classList.add("hidden"); m.classList.remove("flex"); }
});
const btnCopyShareUrl = document.getElementById("btnCopyShareUrlLink");
if (btnCopyShareUrl) btnCopyShareUrl.addEventListener("click", () => {
const v = (document.getElementById("inpShareUrlLink") || {}).value || "";
if (navigator.clipboard && v) navigator.clipboard.writeText(v);
showToast("Ссылка на вашу подборку скопирована в буфер обмена!");
});
const btnCopyShareCode = document.getElementById("btnCopyShareCode");
if (btnCopyShareCode) btnCopyShareCode.addEventListener("click", () => {
const v = (document.getElementById("txtSharePayloadCode") || {}).value || "";
if (navigator.clipboard && v) navigator.clipboard.writeText(v);
showToast("Код подборки скопирован в буфер обмена!");
});
const btnDlShareJson = document.getElementById("btnDownloadShareJson");
if (btnDlShareJson) btnDlShareJson.addEventListener("click", () => {
const v = (document.getElementById("txtSharePayloadCode") || {}).value || "{}";
const blob = new Blob([v], { type: "application/json;charset=utf-8" });
const a = document.createElement("a");
a.href = URL.createObjectURL(blob);
a.download = "monitor_selection_v17_35.json";
document.body.appendChild(a);
a.click();
a.remove();
showToast("Подборка сохранена в monitor_selection_v17_35.json");
});
const btnImpShare = document.getElementById("btnImportShareCode");
if (btnImpShare) btnImpShare.addEventListener("click", () => {
const v = (document.getElementById("txtSharePayloadCode") || {}).value || "";
if (decodeAndApplySelectionPayload(v)) {
const m = document.getElementById("mdlShareSelection");
if (m) { m.classList.add("hidden"); m.classList.remove("flex"); }
showToast("Персональная подборка успешно загружена!");
} else {
showToast("Не удалось распознать код подборки — проверьте формат JSON или ссылки");
}
});
if (typeof window !== "undefined" && window.location && window.location.hash && window.location.hash.startsWith("#share=")) {
decodeAndApplySelectionPayload(window.location.hash);
}
const btnMprtFs = document.getElementById("btnLabMprtFullscreen");
const cnvMprt = document.getElementById("cnvLabMprtPwm");
if (btnMprtFs && cnvMprt) {
btnMprtFs.addEventListener("click", () => { try { if (cnvMprt.requestFullscreen) cnvMprt.requestFullscreen(); } catch(e) {} });
}
if (typeof requestAnimationFrame === "function") {
const stepMprt = ts => {
const secT = document.getElementById("secTests");
const mPanel = document.getElementById("divLabPanel_mprt_pwm");
if (secT && !secT.classList.contains("hidden") && mPanel && !mPanel.classList.contains("hidden") && cnvMprt && cnvMprt.getContext) {
const ctx = cnvMprt.getContext("2d");
const mode = (document.getElementById("selLabMprtMode") || {}).value || "ruler";
ctx.fillStyle = "#000000";
ctx.fillRect(0, 0, cnvMprt.width, cnvMprt.height);
const xPos = (ts * 0.96) % cnvMprt.width;
if (mode === "ruler") {
ctx.fillStyle = "#38bdf8";
for (let i = 0; i < 16; i++) {
const rx = (xPos + i * 24) % cnvMprt.width;
ctx.fillRect(rx, 35, 2, 130);
}
ctx.fillStyle = "#facc15";
ctx.fillRect(xPos, 20, 4, 160);
ctx.fillStyle = "#ffffff";
ctx.font = "bold 12px Inter, sans-serif";
ctx.fillText("Следите взглядом за жёлтым маркером (960 пикс/с): слияние синих рисок показывает реальное время удержания кадра MPRT", 14, 200);
} else if (mode === "crosstalk") {
ctx.fillStyle = "#22c55e";
for (let row = 0; row < 3; row++) {
const ry = 22 + row * 64;
ctx.fillRect(xPos, ry, 18, 44);
ctx.fillStyle = "#94a3b8";
ctx.font = "bold 11px Inter, sans-serif";
ctx.fillText(row === 0 ? "Верхняя зона строба (Top)" : (row === 1 ? "Центральная зона строба (Center)" : "Нижняя зона строба (Bottom)"), 14, ry + 26);
ctx.fillStyle = "#22c55e";
}
} else {
ctx.fillStyle = "#ffffff";
for (let k = 0; k < 12; k++) {
const bx = (xPos + k * 80) % cnvMprt.width;
ctx.fillRect(bx, 10, 12, cnvMprt.height - 40);
}
ctx.fillStyle = "#f43f5e";
ctx.font = "bold 12px Inter, sans-serif";
ctx.fillText("Наведите камеру смартфона с выдержкой 1/4000 с на яркости 20%: при честном DC-Dimming полосы не распадаются на штрихи!", 14, 204);
}
}
requestAnimationFrame(stepMprt);
};
requestAnimationFrame(stepMprt);
}
const btnCoilFs = document.getElementById("btnLabCoilFullscreen");
const boxCoil = document.getElementById("divLabCoilWhineBox");
if (btnCoilFs && boxCoil) {
btnCoilFs.addEventListener("click", () => { try { if (boxCoil.requestFullscreen) boxCoil.requestFullscreen(); } catch(e) {} });
}
if (typeof requestAnimationFrame === "function") {
let vrrTick = 0;
const stepVrr = ts => {
const secT = document.getElementById("secTests");
const vrrPanel = document.getElementById("divLabPanel_vrr_coil");
const cnvV = document.getElementById("cnvLabVrrFlicker");
if (secT && !secT.classList.contains("hidden") && vrrPanel && !vrrPanel.classList.contains("hidden") && cnvV && cnvV.getContext) {
vrrTick++;
const mode = (document.getElementById("selLabVrrMode") || {}).value || "spikes";
if (mode === "spikes" && vrrTick % 9 === 0) {
const t0 = typeof performance !== "undefined" ? performance.now() : Date.now();
while (((typeof performance !== "undefined" ? performance.now() : Date.now()) - t0) < 14) {}
}
const ctx = cnvV.getContext("2d");
const grad = ctx.createLinearGradient(0, 0, cnvV.width, 0);
grad.addColorStop(0, "rgb(16,16,16)");
grad.addColorStop(0.5, "rgb(24,24,24)");
grad.addColorStop(1, "rgb(34,34,34)");
ctx.fillStyle = grad;
ctx.fillRect(0, 0, cnvV.width, cnvV.height);
const barX = (ts * 0.35) % cnvV.width;
ctx.fillStyle = "#38bdf8";
ctx.fillRect(barX, 15, 10, cnvV.height - 30);
ctx.fillStyle = "#e2e8f0";
ctx.font = "bold 12px Inter, sans-serif";
ctx.fillText("Тёмно-серый градиент RGB 16–34: следите, не подмигивает ли фон при скачках FPS", 14, 24);
}
requestAnimationFrame(stepVrr);
};
requestAnimationFrame(stepVrr);
}
function collectPvzInspectionState() {
const mdl = (document.getElementById("inpPvzRepModel") || {}).value || "Монитор (модель не указана)";
const sn = (document.getElementById("inpPvzRepSn") || {}).value || "Не указан";
const pcode = (document.getElementById("inpPvzRepPanelCode") || {}).value || "Не проверялся";
const notes = (document.getElementById("inpPvzRepNotes") || {}).value || "Замечаний нет";
const checks = [
{
id: "chkRepBoxIntact",
okText: "Пломбы коробки, геометрия корпуса и антибликовое покрытие без повреждений",
failText: "Нарушена заводская упаковка / обнаружены царапины или повреждения корпуса/покрытия"
},
{
id: "chkRepZeroDead",
okText: "Битые тёмные (Dead) и горящие яркие (Stuck) пиксели отсутствуют (0 шт. на всех заливках)",
failText: "Обнаружены дефектные (битые тёмные или горящие яркие) пиксели/субпиксели на матрице"
},
{
id: "chkRepNoBleed",
okText: "Критические угловые засветы (Bleed) и пыль/волоски под стеклом отсутствуют",
failText: "Выявлены сильные пятна пережатия рамки (Backlight Bleed) или инородные частицы/пыль под матрицей"
},
{
id: "chkRepGrey5Ok",
okText: "Однородность тёмно-серого поля 5% Grey и 50% Grey в норме (без грубого бандинга, DSE и тинта)",
failText: "Выявлена выраженная неоднородность экрана (вертикальные полосы 5% Grey, пятна DSE или цветовой тинт)"
},
{
id: "chkRepFullHzOk",
okText: "Монитор стабильно держит максимальную частоту (Гц) и 10-bit без миганий и пропуска кадров",
failText: "Сбои синхронизации на максимальной частоте (Гц), мигание экрана или пропуск кадров (Frame Skipping)"
},
{
id: "chkRepNoCoilWhine",
okText: "Высокочастотный писк дросселей (Coil Whine) и посторонний шум охлаждения отсутствуют",
failText: "Слышен паразитный высокочастотный писк дросселей (Coil Whine) или гул вентилятора/БП"
}
];
const detectedDefects = [];
const nonDetectedOk = [];
checks.forEach((c, idx) => {
const isOk = Boolean((document.getElementById(c.id) || {}).checked);
if (isOk) nonDetectedOk.push(`${idx + 1}. ${c.okText}`);
else detectedDefects.push(`${idx + 1}. ${c.failText}`);
});
return { mdl, sn, pcode, notes, detectedDefects, nonDetectedOk, dateStr: new Date().toLocaleString("ru-RU") };
}
function renderPvzLiveSummaryBox() {
const box = document.getElementById("divPvzReportLiveSummary");
if (!box) return;
const st = collectPvzInspectionState();
const hasDefects = st.detectedDefects.length > 0;
box.innerHTML = `
<div class="flex flex-wrap items-center justify-between gap-2 border-b border-slate-700 pb-2">
<span class="font-extrabold ${hasDefects ? 'text-rose-400' : 'text-emerald-400'}">
${hasDefects ? `Выявлено неисправностей: ${st.detectedDefects.length} из 6 (Рекомендуется отказ / замена)` : 'Неисправностей не выявлено (Все 6 пунктов проверки в норме)'}
</span>
<span class="text-[11px] text-slate-300">При нажатии «Печать» выводится только этот акт</span>
</div>
<div class="grid grid-cols-1 md:grid-cols-2 gap-3 pt-1">
<div class="bg-rose-950/50 border border-rose-700/70 rounded-lg p-2.5">
<div class="font-bold text-rose-300 mb-1">Выявленные неисправности (${st.detectedDefects.length}):</div>
${st.detectedDefects.length
? `<ul class="space-y-1 text-rose-100">${st.detectedDefects.map(d => `<li>• ${d}</li>`).join("")}</ul>`
: `<div class="text-emerald-300 font-semibold">Дефектов и отклонений не обнаружено.</div>`}
</div>
<div class="bg-emerald-950/40 border border-emerald-700/70 rounded-lg p-2.5">
<div class="font-bold text-emerald-300 mb-1">Не выявленные неисправности — Норма (${st.nonDetectedOk.length}):</div>
${st.nonDetectedOk.length
? `<ul class="space-y-1 text-emerald-100">${st.nonDetectedOk.map(ok => `<li>• ${ok}</li>`).join("")}</ul>`
: `<div class="text-rose-300 font-semibold">Ни один пункт не отмечен как исправный.</div>`}
</div>
</div>`;
}
function buildPvzInspectionReportText() {
const st = collectPvzInspectionState();
return [
"======================================================================",
"АКТ ОСМОТРА И ПРОВЕРКИ МОНИТОРА НА ВЫЯВЛЕННЫЕ / НЕ ВЫЯВЛЕННЫЕ НЕИСПРАВНОСТИ",
"======================================================================",
"Дата и время осмотра: " + st.dateStr,
"Модель монитора: " + st.mdl,
"Магазин / S/N: " + st.sn,
"Код матрицы и часы: " + st.pcode,
"----------------------------------------------------------------------",
"I. ВЫЯВЛЕННЫЕ НЕИСПРАВНОСТИ / ДЕФЕКТЫ (" + st.detectedDefects.length + "):",
...(st.detectedDefects.length ? st.detectedDefects.map(d => " [ДЕФЕКТ] " + d) : [" Неисправностей не выявлено."]),
"----------------------------------------------------------------------",
"II. НЕ ВЫЯВЛЕННЫЕ НЕИСПРАВНОСТИ / ПРОВЕРЕНО В НОРМЕ (" + st.nonDetectedOk.length + "):",
...(st.nonDetectedOk.length ? st.nonDetectedOk.map(o => " [НОРМА] " + o) : [" Нет пунктов без замечаний."]),
"----------------------------------------------------------------------",
"ИТОГОВОЕ ЗАКЛЮЧЕНИЕ: " + (st.detectedDefects.length > 0 ? "ОБНАРУЖЕНЫ НЕИСПРАВНОСТИ (" + st.detectedDefects.length + " п.) — ОТКАЗ ОТ ПРИЁМКИ / ЗАМЕНА" : "ЭКЗЕМПЛЯР ПОЛНОСТЬЮ ИСПРАВЕН — ПРИНЯТ БЕЗ ЗАМЕЧАНИЙ"),
"Дополнительные заметки: " + st.notes,
"======================================================================"
].join("\n");
}
function printPvzInspectionActOnly() {
const st = collectPvzInspectionState();
const printBox = document.getElementById("divPvzPrintOnlySheet");
if (!printBox) return;
const verdictText = st.detectedDefects.length > 0
? `ОБНАРУЖЕНЫ НЕИСПРАВНОСТИ (${st.detectedDefects.length} п.) — ОФОРМЛЕН ОТКАЗ / ТРЕБОВАНИЕ ЗАМЕНЫ`
: `НЕИСПРАВНОСТЕЙ НЕ ВЫЯВЛЕНО — ЭКЗЕМПЛЯР ИСПРАВЕН`;
const verdictColor = st.detectedDefects.length > 0 ? "#991b1b" : "#065f46";
const verdictBg = st.detectedDefects.length > 0 ? "#fef2f2" : "#ecfdf5";
printBox.innerHTML = `
<div style="max-width:760px; margin:0 auto; font-family:'Inter',Arial,sans-serif; color:#0f172a; line-height:1.45;">
<h1 style="font-size:18px; font-weight:800; margin:0 0 6px 0; border-bottom:2px solid #0f172a; padding-bottom:8px;">
АКТ ОСМОТРА МОНИТОРА (ВЫЯВЛЕННЫЕ И НЕ ВЫЯВЛЕННЫЕ НЕИСПРАВНОСТИ)
</h1>
<div style="display:grid; grid-template-columns:1fr 1fr; gap:8px; font-size:12px; margin:12px 0; background:#f8fafc; border:1px solid #cbd5e1; padding:10px; border-radius:8px;">
<div><strong>Модель монитора:</strong> ${st.mdl}</div>
<div><strong>Дата и время осмотра:</strong> ${st.dateStr}</div>
<div><strong>Магазин / ПВЗ и S/N:</strong> ${st.sn}</div>
<div><strong>Код матрицы и наработка:</strong> ${st.pcode}</div>
</div>
<div style="margin:12px 0; padding:10px 12px; border:2px solid ${verdictColor}; background:${verdictBg}; color:${verdictColor}; font-weight:800; font-size:13px; border-radius:8px;">
ИТОГОВОЕ ЗАКЛЮЧЕНИЕ: ${verdictText}
</div>
<div style="margin:14px 0; border:1.5px solid #dc2626; border-radius:8px; padding:12px;">
<div style="font-weight:800; font-size:13px; color:#991b1b; margin-bottom:6px;">
1. ВЫЯВЛЕННЫЕ НЕИСПРАВНОСТИ И ОТКЛОНЕНИЯ (${st.detectedDefects.length}):
</div>
${st.detectedDefects.length
? `<ul style="margin:0; padding-left:18px; font-size:12px; color:#7f1d1d;">${st.detectedDefects.map(d => `<li style="margin-bottom:4px;"><strong>[ВЫЯВЛЕНО]</strong> ${d}</li>`).join("")}</ul>`
: `<div style="font-size:12px; color:#065f46; font-weight:600;">Неисправностей не выявлено.</div>`}
</div>
<div style="margin:14px 0; border:1.5px solid #059669; border-radius:8px; padding:12px;">
<div style="font-weight:800; font-size:13px; color:#065f46; margin-bottom:6px;">
2. НЕ ВЫЯВЛЕННЫЕ НЕИСПРАВНОСТИ — ПРОВЕРЕНО В НОРМЕ (${st.nonDetectedOk.length}):
</div>
${st.nonDetectedOk.length
? `<ul style="margin:0; padding-left:18px; font-size:12px; color:#064e3b;">${st.nonDetectedOk.map(o => `<li style="margin-bottom:4px;"><strong>[НОРМА]</strong> ${o}</li>`).join("")}</ul>`
: `<div style="font-size:12px; color:#991b1b;">Нет пунктов без замечаний.</div>`}
</div>
<div style="margin:12px 0; font-size:12px; background:#f8fafc; border:1px solid #cbd5e1; padding:10px; border-radius:8px;">
<strong>Дополнительные комментарии и замеры:</strong> ${st.notes}
</div>
<div style="display:flex; justify-content:space-between; margin-top:24px; padding-top:12px; border-top:1px dashed #94a3b8; font-size:12px;">
<div>Подпись покупателя: _______________________</div>
<div>Сотрудник ПВЗ / Магазина: _______________________</div>
</div>
</div>`;
document.body.classList.add("printing-pvz-act");
const cleanupPrint = () => {
document.body.classList.remove("printing-pvz-act");
window.removeEventListener("afterprint", cleanupPrint);
};
window.addEventListener("afterprint", cleanupPrint);
try {
window.print();
} catch(e) {}
setTimeout(cleanupPrint, 1500);
}
["inpPvzRepModel", "inpPvzRepSn", "inpPvzRepPanelCode", "inpPvzRepNotes", "chkRepBoxIntact", "chkRepZeroDead", "chkRepNoBleed", "chkRepGrey5Ok", "chkRepFullHzOk", "chkRepNoCoilWhine"].forEach(id => {
const el = document.getElementById(id);
if (el) {
el.addEventListener("change", renderPvzLiveSummaryBox);
el.addEventListener("input", renderPvzLiveSummaryBox);
}
});
renderPvzLiveSummaryBox();
const btnDlRep = document.getElementById("btnDownloadPvzReportTxt");
if (btnDlRep) {
btnDlRep.addEventListener("click", () => {
const txt = buildPvzInspectionReportText();
const blob = new Blob([txt], { type: "text/plain;charset=utf-8" });
const a = document.createElement("a");
a.href = URL.createObjectURL(blob);
a.download = "pvz_monitor_inspection_report.txt";
document.body.appendChild(a);
a.click();
a.remove();
showToast("Акт осмотра (выявленные / не выявленные неисправности) сохранён в .txt");
});
}
const btnPrRep = document.getElementById("btnPrintPvzReport");
if (btnPrRep) {
btnPrRep.addEventListener("click", printPvzInspectionActOnly);
}
initBuiltInTestLab();
const _el_btnModalToggleQrCard = document.getElementById("btnModalToggleQrCard"); if (_el_btnModalToggleQrCard) _el_btnModalToggleQrCard.addEventListener("click", () => {
const qrBox = document.getElementById("divModalQrShareCard");
if (qrBox) {
qrBox.classList.toggle("hidden");
showToast("Мобильная карточка и QR-код для ПВЗ открыты!");
}
});
const _el_btnModalCopySocialPost = document.getElementById("btnModalCopySocialPost"); if (_el_btnModalCopySocialPost) _el_btnModalCopySocialPost.addEventListener("click", () => {
const r = DB.catalog.find(x => x.id === currentModalModelId);
if (!r) return;
const txt = generateSocialExpertPostText(r);
try { if (navigator.clipboard) navigator.clipboard.writeText(txt); } catch(e) {}
const blob = new Blob([txt], { type: "text/plain;charset=utf-8" });
const a = document.createElement("a");
a.href = URL.createObjectURL(blob);
a.download = `${r.model.replace(/[^a-zA-Z0-9_-]/g, "_")}_Expert_Review_Post.txt`;
a.click();
showToast("Готовый экспертный пост-разбор скопирован в буфер и сохранен в .TXT!");
});
function renderCommandPaletteResults() {
const q = (document.getElementById("inpCmdPalette").value || "").trim().toLowerCase();
const box = document.getElementById("divCmdPaletteResults");
const quickActions = [
{ title: "Запустить полноэкранный ПВЗ-Тестер экрана (11 режимов: Заливки, UFO, Градиенты, VRR)", act: "tester" },
{ title: "Открыть Мастер подбора монитора за 30 секунд (Топ-5 под ваши задачи)", act: "quiz" },
{ title: "Включить / выключить фильтр «Безопасен для глаз (DC + без KSF)»", act: "eyesafe" },
{ title: "Включить / выключить фильтр «Для цвета, фото и Mac (Creator ≥ 84)»", act: "creator" },
{ title: "Переключить светлую / тёмную тему оформления", act: "theme" },
{ title: "Скачать текущую выборку мониторов в таблицу CSV", act: "csv" },
];
let matchedModels = [];
if (q) {
matchedModels = DB.catalog.filter(r =>
(r.brand + " " + r.model + " " + r.pmodel + " " + r.oem + " " + r.res).toLowerCase().includes(q)
).slice(0, 12);
} else {
matchedModels = DB.catalog.slice(0, 6);
}
const panelCounts = new Map();
DB.catalog.forEach(r => {
const c = extractCleanCellCode(r.pmodel);
if (!q || c.toLowerCase().includes(q)) {
panelCounts.set(c, (panelCounts.get(c) || 0) + 1);
}
});
const topPanels = Array.from(panelCounts.entries()).sort((a, b) => b[1] - a[1]).slice(0, 6);
box.innerHTML = `
<div class="space-y-1">
<div class="font-bold text-slate-500 uppercase text-[10px]">Быстрые инженерные команды</div>
<div class="grid grid-cols-1 md:grid-cols-2 gap-1.5">
${quickActions.map(a => `<button type="button" data-cmd-act="${a.act}" class="cmd-act-btn text-left p-2 rounded-lg bg-slate-50 hover:bg-indigo-50 border border-slate-200 font-semibold text-slate-800 transition">${a.title}</button>`).join("")}
</div>
</div>
<div class="space-y-1 pt-2">
<div class="font-bold text-slate-500 uppercase text-[10px]">Поиск всех OEM-клонов по индексу матрицы [CELL]</div>
<div class="flex flex-wrap gap-1.5">
${topPanels.map(([pCode, cnt]) => `<button type="button" data-cmd-panel="${pCode.replace(/"/g, '&quot;')}" class="cmd-panel-btn bg-blue-50 hover:bg-blue-100 text-blue-900 border border-blue-200 px-2.5 py-1 rounded-lg font-bold transition">${pCode} (${cnt} мод.)</button>`).join("")}
</div>
</div>
<div class="space-y-1 pt-2">
<div class="font-bold text-slate-500 uppercase text-[10px]">Мониторы (${matchedModels.length} показано)</div>
<div class="space-y-1">
${matchedModels.map(r => `<button type="button" data-cmd-mdl="${r.id}" class="cmd-mdl-btn w-full text-left p-2 rounded-lg bg-white hover:bg-slate-50 border border-slate-200 flex items-center justify-between gap-2 transition">
<div><strong>${r.brand} — ${r.model}</strong> <span class="text-slate-500">(${r.diag}″ ${r.res} ${r.hz} Гц • ${extractCleanCellCode(r.pmodel)})</span></div>
<div class="font-bold text-emerald-800 whitespace-nowrap">${r.hand.toLocaleString("ru-RU")} ₽</div>
</button>`).join("")}
</div>
</div>
`;
box.querySelectorAll(".cmd-act-btn").forEach(btn => {
btn.addEventListener("click", () => {
const act = btn.dataset.cmdAct;
closeCommandPalette();
if (act === "tester") startOfflinePixelTester();
else if (act === "quiz") {
switchTab("catalog");
const qw = document.getElementById("divQuick30SecWizard");
if (qw && qw.scrollIntoView) qw.scrollIntoView({ behavior: "smooth" });
}
else if (act === "eyesafe") { const el = document.getElementById("chkCatEyeSafe"); el.checked = !el.checked; renderCatalog(); }
else if (act === "creator") { const el = document.getElementById("chkCatCreator"); el.checked = !el.checked; renderCatalog(); }
else if (act === "theme") document.getElementById("btnToggleTheme").click();
else if (act === "csv") document.getElementById("btnExportFilteredCsv").click();
});
});
box.querySelectorAll(".cmd-panel-btn").forEach(btn => {
btn.addEventListener("click", () => {
const p = btn.dataset.cmdPanel;
closeCommandPalette();
document.getElementById("fltSearch").value = p;
renderCatalog();
showToast(`Отфильтрованы все модели на матрице: ${p}`);
});
});
box.querySelectorAll(".cmd-mdl-btn").forEach(btn => {
btn.addEventListener("click", () => {
closeCommandPalette();
openModelModal(Number(btn.dataset.cmdMdl));
});
});
}
function openCommandPalette() {
const m = document.getElementById("mdlCommandPalette");
m.classList.remove("hidden");
m.classList.add("flex");
renderCommandPaletteResults();
try { document.getElementById("inpCmdPalette").focus(); } catch(e) {}
}
function closeCommandPalette() {
const m = document.getElementById("mdlCommandPalette");
m.classList.add("hidden");
m.classList.remove("flex");
}
const _btnExpProf = document.getElementById("btnExportUserProfileJson"); if (_btnExpProf) _btnExpProf.addEventListener("click", () => {
const payload = {
exportedAt: new Date().toISOString(),
favorites: Array.from(favoriteIds),
compare: Array.from(compareIds),
notes: userNotesMap
};
const blob = new Blob([JSON.stringify(payload, null, 2)], { type: "application/json;charset=utf-8" });
const a = document.createElement("a");
a.href = URL.createObjectURL(blob);
a.download = "monitor_db_user_profile_backup.json";
a.click();
showToast(`Профиль сохранен (Избранное: ${favoriteIds.size}, Заметки: ${Object.keys(userNotesMap).length})!`);
});
document.getElementById("inpImportUserProfileJson").addEventListener("change", e => {
const file = (e.target.files || [])[0];
if (!file) return;
const reader = new FileReader();
reader.onload = ev => {
try {
const data = JSON.parse(String(ev.target.result || "{}"));
if (Array.isArray(data.favorites)) {
favoriteIds.clear();
data.favorites.forEach(id => favoriteIds.add(Number(id)));
saveFavorites();
}
if (Array.isArray(data.compare)) {
compareIds.clear();
data.compare.slice(0, 4).forEach(id => compareIds.add(Number(id)));
updateCompareBadge();
}
if (data.notes && typeof data.notes === "object") {
Object.entries(data.notes).forEach(([k, v]) => {
if (v) userNotesMap[String(k)] = String(v);
});
saveUserNotesMap();
}
renderCatalog();
if (currentTab === "compare") renderCompare();
showToast("Персональный профиль (Избранное и Заметки) успешно импортирован!");
} catch (err) {
showToast("Ошибка чтения JSON-файла профиля");
}
};
reader.readAsText(file);
});
document.getElementById("btnOpenCmdPalette").addEventListener("click", openCommandPalette);
document.getElementById("btnCloseCmdPalette").addEventListener("click", closeCommandPalette);
document.getElementById("inpCmdPalette").addEventListener("input", renderCommandPaletteResults);
document.addEventListener("keydown", e => {
if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
e.preventDefault();
const m = document.getElementById("mdlCommandPalette");
if (m.classList.contains("hidden")) openCommandPalette();
else closeCommandPalette();
}
});
document.getElementById("btnExportFilteredCsv").addEventListener("click", () => {
const list = window._lastFilteredCatalog || DB.catalog;
if (!list.length) {
showToast("В текущей выборке нет моделей для экспорта");
return;
}
const hdr = ["Бренд", "Модель", "Год", "Тир", "Диагональ", "Разрешение", "Гц", "Матрица", "Модель панели", "Зоны FALD", "GtG 80% (мс)", "Яркость HDR (нит)", "Цена витрины (₽)", "Пошлина РФ (₽)", "Итого на руки (₽)", "Комфорт глаз (0-100)", "Сквозная задержка SDR (мс)", "Магазины РФ"];
const csvEscape = v => `"${String(v ?? "").replace(/"/g, '""')}"`;
const lines = [hdr.map(csvEscape).join(",")];
list.forEach(r => {
const ey = computeEyeSafeScore(r);
const lat = computeEndToEndSystemLatency(r);
lines.push([
r.brand, r.model, r.year, r.tier, r.diag, r.res, r.hz, r.ptype, r.pmodel, r.zones,
r.gtg80, r.hdr, r.rub, r.duty, r.hand, ey.score, lat.totalSdrMs, r.stores
].map(csvEscape).join(","));
});
const blob = new Blob(["\uFEFF" + lines.join("\r\n")], { type: "text/csv;charset=utf-8" });
const a = document.createElement("a");
a.href = URL.createObjectURL(blob);
a.download = `monitors_shortlist_${list.length}_models.csv`;
a.click();
showToast(`Выгружено ${list.length} моделей в CSV!`);
});
document.getElementById("btnCopyFilteredMd").addEventListener("click", () => {
const list = (window._lastFilteredCatalog || DB.catalog).slice(0, 10);
if (!list.length) {
showToast("В текущей выборке нет моделей");
return;
}
const mdLines = [
`### Подборка мониторов (Топ-${list.length} из ${ (window._lastFilteredCatalog || DB.catalog).length } найденных)`,
``,
`| Модель | Тир | Экран | Матрица и Зоны | GtG 80% | Сквозной лаг | Глаза | Итого на руки (с пошлиной) |`,
`| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |`
];
list.forEach(r => {
const ey = computeEyeSafeScore(r);
const lat = computeEndToEndSystemLatency(r);
const zStr = r.zones >= 100000 ? "OLED" : (r.zones > 0 ? `${r.zones} зон` : "Без FALD");
mdLines.push(`| **${r.brand} ${r.model}** | ${r.tier} | ${r.diag}″ ${r.res} ${r.hz}Гц | ${r.ptype} (${zStr}) | ${r.gtg80} мс | ${lat.totalSdrMs} мс | ${ey.score}/100 | **${r.hand.toLocaleString("ru-RU")} ₽** |`);
});
const mdText = mdLines.join("\n");
try { if (navigator.clipboard) navigator.clipboard.writeText(mdText); } catch(e) {}
const blob = new Blob([mdText], { type: "text/markdown;charset=utf-8" });
const a = document.createElement("a");
a.href = URL.createObjectURL(blob);
a.download = `monitors_top_${list.length}_shortlist.md`;
a.click();
showToast(`Таблица Топ-${list.length} скопирована в буфер и сохранена в .MD!`);
});
document.getElementById("btnModalPrintPassport").addEventListener("click", () => {
const r = DB.catalog.find(x => x.id === currentModalModelId);
if (!r) return;
const g = computePhysicalSizeAndRetina(r);
const c = computeDetailedCableAndDsc(r);
const h = computeHdrCalibrationSliders(r);
const lg = computePanelLongevityAndBurnIn(r);
const lat = computeEndToEndSystemLatency(r);
const srvEntry = DB.ref_sheets.service_menus.find(s => s.brand.toLowerCase() === r.brand.toLowerCase()) ||
{ howto: "Зажать джойстик вниз/вверх или кнопку Menu при включении питания (шасси OEM)." };
const passportHtml = `<!DOCTYPE html><html lang="ru"><head><meta charset="utf-8"><title>Паспорт монитора — ${r.brand} ${r.model}</title>
<style>
body { font-family: system-ui, -apple-system, sans-serif; color: #0f172a; margin: 18px; font-size: 12px; line-height: 1.45; }
h1 { font-size: 18px; margin: 0 0 4px 0; color: #1e1b4b; }
.sub { color: #475569; font-size: 11px; margin-bottom: 12px; }
.grid { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-bottom: 12px; }
.box { border: 1.5px solid #cbd5e1; border-radius: 8px; padding: 10px; background: #f8fafc; }
.box h3 { margin: 0 0 6px 0; font-size: 13px; color: #1e3a8a; }
.chk { margin: 5px 0; }
@media print { .no-print { display: none; } body { margin: 8px; } }
</style></head><body>
<div class="no-print" style="margin-bottom:12px; padding:8px 12px; background:#eef2ff; border:1px solid #6366f1; border-radius:8px; display:flex; justify-content:space-between; align-items:center;">
<span><strong>Печатный инженерный паспорт модели и шпаргалка для ПВЗ</strong></span>
<button onclick="window.print()" style="background:#4f46e5; color:#fff; border:none; padding:6px 14px; border-radius:6px; font-weight:bold; cursor:pointer;">Напечатать / Сохранить в PDF</button>
</div>
<h1>${r.brand} — ${r.model} (${r.year} г.) • Тир: ${r.tier}</h1>
<div class="sub">Экран: ${r.diag}″ (${g.widthCm}×${g.heightCm} см, ${g.ppi} PPI) • ${r.res} @ ${r.hz} Гц • Матрица [CELL]: <strong>${r.pmodel}</strong> (${r.ptype}) • Итого на руки: <strong>${r.hand.toLocaleString("ru-RU")} ₽</strong> (витрина ${r.rub.toLocaleString("ru-RU")} ₽, пошлина ${r.duty.toLocaleString("ru-RU")} ₽)</div>
<div class="grid">
<div class="box">
<h3>1. Сервисное меню и проверка в ПВЗ</h3>
<div><strong>Вход в Service Menu (${r.brand}):</strong> ${srvEntry.howto}</div>
<div class="chk"><strong>Шаг 1:</strong> Сверить строку Panel/CELL = <strong>${r.pmodel}</strong> и выставить ${r.max_hz} Гц.</div>
<div class="chk"><strong>Шаг 2:</strong> Проверить наработку Backlight Hours (норма: 0–5 часов).</div>
<div class="chk"><strong>Шаг 3:</strong> Прогнать заливки RGB, Чёрный, Белый и 5% Серый (Banding/DSE).</div>
<div class="chk"><strong>Шаг 4:</strong> Проверить отсутствие писка дросселей (Coil Whine) и работу зон (${r.zones >= 100000 ? "OLED" : r.zones + " зон"}).</div>
</div>
<div class="box">
<h3>2. Настройки OSD, HDR (Windows 11) и CRU (VRR)</h3>
<div>• <strong>Лучший разгон (Overdrive):</strong> <strong>${r.od}</strong> (GtG 80%: ${r.gtg80} мс, сквозной лаг SDR: ${lat.totalSdrMs} мс).</div>
<div>• <strong>Аудит sRGB:</strong> ${r.srgb_audit}</div>
<div>• <strong>Windows 11 HDR Calibration:</strong> Ползунок 1 (Min) = <strong>${h.minLum}</strong> | Ползунок 2 (Max) = <strong>${h.maxLum} нит</strong> | Ползунок 3 (Full Frame) = <strong>${h.fullFrameLum} нит</strong> | PS5 = <strong>${h.ps5Clicks} кликов</strong>.</div>
<div>• <strong>Профиль VRR и CRU:</strong> ${r.vrr}</div>
</div>
</div>
<div class="box">
<h3>3. Видеоинтерфейс, ресурс матрицы и комплектация</h3>
<div>• <strong>Поток сигнала и DSC:</strong> ${c.gbps10bit} Гбит/с (10-bit) — ${c.dscStatus}. Кабель: ${c.recCable}.</div>
<div>• <strong>Прогноз ресурса до T90:</strong> ~${lg.t90Hours.toLocaleString("ru-RU")} ч (~${lg.yearsAt8h} лет при 8 ч/день) — ${lg.burnInRisk}.</div>
<div>• <strong>Комплектация в коробке:</strong> ${r.box}</div>
</div>
</body></html>`;
const blob = new Blob([passportHtml], { type: "text/html;charset=utf-8" });
const url = URL.createObjectURL(blob);
const w = window.open ? window.open(url, "_blank") : null;
if (!w) {
const a = document.createElement("a");
a.href = url;
a.download = `${r.model.replace(/[^a-zA-Z0-9_-]/g, "_")}_Passport_PVZ.html`;
a.click();
}
showToast("Печатный А4-паспорт модели и чек-лист ПВЗ сформирован!");
});
const _el_btnModalDownloadSrgbLut = document.getElementById("btnModalDownloadSrgbLut"); if (_el_btnModalDownloadSrgbLut) _el_btnModalDownloadSrgbLut.addEventListener("click", () => {
const r = DB.catalog.find(x => x.id === currentModalModelId);
if (!r) return;
const txt = computeCie1931PrimariesAndLutText(r);
const blob = new Blob([txt], { type: "text/plain;charset=utf-8" });
const a = document.createElement("a");
a.href = URL.createObjectURL(blob);
a.download = `${r.model.replace(/[^a-zA-Z0-9_-]/g, "_")}_sRGB_CIE1931_Profile.txt`;
a.click();
showToast("Профиль координат CIE 1931 и sRGB Gamma 2.20 скачан!");
});
const _el_btnModalDownloadCru = document.getElementById("btnModalDownloadCru"); if (_el_btnModalDownloadCru) _el_btnModalDownloadCru.addEventListener("click", () => {
const r = DB.catalog.find(x => x.id === currentModalModelId);
if (!r) return;
const g = computePhysicalSizeAndRetina(r);
const gpu = computeGpuAndCableVerdict(r);
const sdrMin = Number(r.sdr_min) || 20;
const sdrMax = Number(r.sdr_max) || 350;
const target120Pct = Math.max(5, Math.min(95, Math.round(((125 - sdrMin) / Math.max(40, sdrMax - sdrMin)) * 100)));
const target160Pct = Math.max(10, Math.min(100, Math.round(((160 - sdrMin) / Math.max(40, sdrMax - sdrMin)) * 100)));
const txt = [
`====================================================================`,
`ИНЖЕНЕРНЫЙ ПРОФИЛЬ НАСТРОЙКИ OSD, CRU (VRR) И sRGB CLAMP`,
`Монитор: ${r.brand} — ${r.model} (${r.year} г.)`,
`Матрица: ${r.ptype} | ${r.pmodel}`,
`Экран: ${r.diag}" (${g.widthCm}x${g.heightCm} см) • ${r.res} • ${r.hz} Гц (${g.ppi} PPI)`,
`====================================================================`,
``,
`1. НАСТРОЙКА ЯРКОСТИ, БАЛАНСА БЕЛОГО (6500K) И ГАММЫ В МЕНЮ (OSD):`,
`- Вечер / темная комната (~120 нит): выставить Яркость в OSD = ~${target120Pct}%`,
`- День / светлая комната (~160 нит): выставить Яркость в OSD = ~${target160Pct}%`,
`- Контрастность: оставить заводское значение (50% или 70%) во избежание клиппинга белых полутонов`,
`- Гамма: 2.2 (режим Пользовательский / User / Custom)`,
`- Оптимальный разгон матрицы (Best Overdrive): ${r.od}`,
``,
`2. НАСТРОЙКА VRR (G-SYNC / FREESYNC) И УСТРАНЕНИЕ МЕРЦАНИЯ ЧЕРЕЗ CRU:`,
`- Паспортный профиль VRR: ${r.vrr}`,
`- Пошаговый рецепт для утилиты CRU (Custom Resolution Utility):`,
` 1) Запустите CRU.exe от имени администратора и выберите активный дисплей ${r.model}.`,
` 2) В блоке Extension Blocks откройте DisplayID 1.3/2.0 или CEA-861 -> Range Limits / FreeSync Range.`,
` 3) Измените нижнюю границу VRR с 48 Гц на 65 Гц (диапазон: 65 – ${r.max_hz} Гц).`,
` 4) Нажмите OK и запустите restart64.exe (драйвер видеокарты включит LFC раньше и уберет VRR Flicker на темных сценах).`,
``,
`3. УСТРАНЕНИЕ ПЕРЕНАСЫЩЕНИЯ ЦВЕТОВ В WINDOWS (sRGB CLAMP):`,
`- Цветовые охваты модели: ${r.srgb}% sRGB / ${r.argb}% Adobe RGB / ${r.dci}% DCI-P3`,
`- Аудит встроенного режима sRGB: ${r.srgb_audit}`,
`- Способ А (Windows 11): Параметры -> Система -> Дисплей -> Управление цветом -> Включить «Автоматическое управление цветом для приложений (ACM)».`,
`- Способ Б (NVIDIA): запустить утилиту novideo_srgb -> поставить галочку Clamped (Target: sRGB, Gamma 2.2).`,
``,
`4. ПОДКЛЮЧЕНИЕ К ВИДЕОКАРТЕ И ЭРГОНОМИКА СТОЛА:`,
`- Пропускная способность сигнала: ${gpu.gbps10bit} Гбит/с (${gpu.verdict})`,
`- Оптимальная дистанция от глаз (Retina): от ${g.retinaCm} см`,
`- Рекомендация по подставке/кронштейну: ${g.deskAdvice}. ${g.vesaArm}`,
`====================================================================`
].join("\r\n");
const blob = new Blob([txt], { type: "text/plain;charset=utf-8" });
const a = document.createElement("a");
a.href = URL.createObjectURL(blob);
a.download = `${r.model.replace(/[^a-zA-Z0-9_-]/g, "_")}_CRU_OSD_Config.txt`;
a.click();
showToast("Персональный конфиг CRU + OSD + sRGB скачан!");
});
const btnLiteEl = document.getElementById("btnToggleLiteMode");
if (btnLiteEl) btnLiteEl.addEventListener("click", () => toggleLiteMode());
const btnExitLiteBanner = document.getElementById("btnBannerExitLiteMode");
if (btnExitLiteBanner) btnExitLiteBanner.addEventListener("click", () => toggleLiteMode(false));
const selCurrEl = document.getElementById("selCurrencyDisplay");
if (selCurrEl) {
selCurrEl.value = activeCurrencyCode;
selCurrEl.addEventListener("change", () => {
activeCurrencyCode = selCurrEl.value || "RUB";
try { localStorage.setItem("mon_db_currency", activeCurrencyCode); } catch(e) {}
renderCatalog();
renderCompare();
if (currentModalModelId) {
const mdlEl = document.getElementById("mdlDetail");
if (mdlEl && !mdlEl.classList.contains("hidden")) openModelModal(currentModalModelId);
}
showToast(`Валюта цен переключена на: ${activeCurrencyCode}`);
});
}
const trHeadDel = document.getElementById("trCatalogHead");
if (trHeadDel) {
trHeadDel.addEventListener("click", e => {
const th = e.target.closest(".sort-th");
if (!th) return;
const col = th.dataset.sortCol;
if (!col) return;
if (activeHeaderCol === col) activeHeaderAsc = !activeHeaderAsc;
else {
activeHeaderCol = col;
activeHeaderAsc = col === "hand" || col === "gtg" || col === "model";
}
renderCatalog();
});
}
applyLiteModeUiState();
const btnExpCmpHtml = document.getElementById("btnExportCompareReportHtml");
if (btnExpCmpHtml) {
btnExpCmpHtml.addEventListener("click", () => {
const list = DB.catalog.filter(x => compareIds.has(x.id));
if (!list.length) {
showToast("Сначала добавьте 2–4 монитора к сравнению (кнопка Сравнить)");
return;
}
const rowsHtml = list.map(r => `<tr>
<td style="padding:8px;border:1px solid #cbd5e1;font-weight:bold">${r.brand} — ${r.model}</td>
<td style="padding:8px;border:1px solid #cbd5e1">${r.diag}" ${r.res} • ${r.hz} Гц</td>
<td style="padding:8px;border:1px solid #cbd5e1">${r.ptype} (${r.pmodel})</td>
<td style="padding:8px;border:1px solid #cbd5e1">SDR ${r.sdr_max} нит / HDR ${r.hdr} нит</td>
<td style="padding:8px;border:1px solid #cbd5e1">${r.ports}</td>
<td style="padding:8px;border:1px solid #cbd5e1;font-weight:bold">${r.hand.toLocaleString("ru-RU")} ₽</td>
<td style="padding:8px;border:1px solid #cbd5e1"><a href="${r.rev_url}" target="_blank">${r.rev_auth}</a></td>
</tr>`).join("");
const docHtml = `<!DOCTYPE html><html lang="ru"><head><meta charset="utf-8"><title>Сравнение мониторов (${list.length} шт.)</title></head><body style="font-family:system-ui,sans-serif;padding:24px;color:#0f172a">
<h1 style="font-size:20px;margin-bottom:12px">Инженерный отчёт сравнения мониторов (${list.length} мод.)</h1>
<table style="border-collapse:collapse;width:100%;font-size:13px">
<thead><tr style="background:#f1f5f9">
<th style="padding:8px;border:1px solid #cbd5e1;text-align:left">Модель</th>
<th style="padding:8px;border:1px solid #cbd5e1;text-align:left">Экран и Гц</th>
<th style="padding:8px;border:1px solid #cbd5e1;text-align:left">Матрица [CELL]</th>
<th style="padding:8px;border:1px solid #cbd5e1;text-align:left">Яркость SDR / HDR</th>
<th style="padding:8px;border:1px solid #cbd5e1;text-align:left">Порты</th>
<th style="padding:8px;border:1px solid #cbd5e1;text-align:left">Итого на руки</th>
<th style="padding:8px;border:1px solid #cbd5e1;text-align:left">Обзор</th>
</tr></thead>
<tbody>${rowsHtml}</tbody>
</table>
</body></html>`;
const blob = new Blob([docHtml], { type: "text/html;charset=utf-8" });
const a = document.createElement("a");
a.href = URL.createObjectURL(blob);
a.download = "monitor_comparison_report.html";
a.click();
showToast("Автономный HTML-отчёт сравнения сохранён!");
});
}
const btnCopyMdEl = document.getElementById("btnCopyCompareMarkdown");
if (btnCopyMdEl) {
btnCopyMdEl.addEventListener("click", () => {
const items = Array.from(compareIds).map(id => DB.catalog.find(x => x.id === id)).filter(Boolean);
if (!items.length) {
showToast("Сначала отметьте от 2 до 4 мониторов галочкой для сравнения");
return;
}
const mdHeader = "| Параметр | " + items.map(r => `**${r.model}**`).join(" | ") + " |";
const mdSep = "| :--- | " + items.map(() => ":---").join(" | ") + " |";
const mdRows = [
["Итоговая цена на руки (РФ)", r => `${r.hand.toLocaleString("ru-RU")} ₽ (витрина ${r.rub.toLocaleString("ru-RU")} ₽)`],
["Тир и назначение", r => `${r.tier} — ${r.use}`],
["Диагональ, Разрешение и PPI", r => { const g = computePhysicalSizeAndRetina(r); return `${r.diag}″ ${r.res} (${g.ppi} PPI, ${g.widthCm}×${g.heightCm} см)`; }],
["Частота и отклик GtG", r => `${r.hz} Гц • ${r.gtg80} мс (80%) / ${r.gtg100} мс (100%)`],
["Тип и модель матрицы", r => `${r.ptype} (${r.pmodel})`],
["Контраст и яркость SDR / HDR", r => `${r.cr}:1 • SDR ${r.sdr_min}–${r.sdr_max} нит • HDR пик ${r.hdr} нит (${r.hdr_apl})`],
["Цветовой охват", r => `${r.srgb}% sRGB / ${r.argb}% Adobe RGB / ${r.dci}% DCI-P3`],
["Порты, KVM и колонки", r => `${r.ports} | ${r.kvm} | ${r.spk}`],
["Эргономика и клиренс", r => `${r.ergo} (${r.h_mm})`],
].map(([label, fn]) => `| **${label}** | ` + items.map(r => String(fn(r)).replace(/\|/g, "/")).join(" | ") + " |");
const mdText = "### Сравнение мониторов\n\n" + [mdHeader, mdSep, ...mdRows].join("\n");
if (navigator.clipboard && navigator.clipboard.writeText) {
navigator.clipboard.writeText(mdText).then(() => {
showToast("Таблица сравнения скопирована в Markdown (готова к вставке в Telegram / Discord / Obsidian)!");
}).catch(() => {
showToast("Таблица сформирована");
});
}
});
}
const _btnExpCmpCard = document.getElementById("btnExportCompareCard"); if (_btnExpCmpCard) _btnExpCmpCard.addEventListener("click", () => {
const items = Array.from(compareIds).map(id => DB.catalog.find(x => x.id === id)).filter(Boolean);
if (!items.length) {
showToast("Сначала отметьте от 2 до 4 мониторов галочкой для сравнения");
return;
}
const cardHtml = `<!DOCTYPE html><html lang="ru"><head><meta charset="UTF-8"><title>Сравнение мониторов: ${items.map(x => x.model).join(" vs ")}</title>
<script src="https://cdn.tailwindcss.com/3.4.17"><\/script></head>
<body class="bg-slate-50 text-slate-900 p-6 font-sans">
<div class="max-w-6xl mx-auto space-y-4">
<div class="bg-slate-900 text-white p-4 rounded-xl flex items-center justify-between">
<div>
<h1 class="text-lg font-bold">Сравнение мониторов в лоб (monitor_full_database)</h1>
<p class="text-xs text-slate-300 mt-0.5">${items.map(x => x.model).join(" • ")}</p>
</div>
<button onclick="window.print()" class="bg-emerald-600 text-white text-xs font-bold px-3 py-1.5 rounded">Печать / Сохранить в PDF</button>
</div>
<div class="bg-white p-4 rounded-xl border border-slate-200 shadow-sm text-xs overflow-x-auto">
${document.getElementById("divCompareContent").innerHTML}
</div>
</div>
</body></html>`;
const blob = new Blob([cardHtml], { type: "text/html;charset=utf-8" });
const a = document.createElement("a");
a.href = URL.createObjectURL(blob);
a.download = "monitor_comparison_card.html";
a.click();
showToast("Карточка сравнения сохранена (можно отправить в чат или распечатать в PDF)");
});
function runMonitorSelectionQuiz() {
const use = document.getElementById("qzUse").value;
const light = document.getElementById("qzLight").value;
const desk = document.getElementById("qzDesk").value;
const gpu = document.getElementById("qzGpu").value;
const budget = Number(document.getElementById("qzBudget").value) || 40000;
let explain = [];
if (light === "bright") {
explain.push("Для яркой солнечной комнаты приоритет отдан Mini-LED (500–1000 нит на 100% окне без ABL) и 4th Gen Tandem WOLED / QuantumBlack (без фиолетового отлива черного)");
} else if (light === "dark") {
explain.push("Для полумрака и вечера максимальный балл получают OLED (абсолютный черный ∞:1 без ореолов) и многозонные Mini-LED HVA/IPS");
}
if (desk === "narrow") {
explain.push("Для узкого стола 50–60 см выбраны диагонали 24–27″ с комфортным PPI и компактной подставкой");
} else if (desk === "deep") {
explain.push("Для глубокого стола 80+ см повышены баллы у крупных 27–34″ моделей");
}
const candidates = DB.catalog.filter(r => r.hand <= budget && !r.tier.startsWith("D") && !r.tier.startsWith("F"));
const scored = candidates.map(r => {
let score = 0;
if (r.tier.startsWith("S")) score += 45;
else if (r.tier.startsWith("A")) score += 35;
else if (r.tier.startsWith("B")) score += 20;
if (hasDirectStoreCard(r)) score += 15;
const pt = r.ptype.toUpperCase();
const isOled = pt.includes("OLED");
const isMled = pt.includes("MINI-LED");
if (use === "esports") {
if (r.max_hz >= 240) score += 25;
if (r.max_hz >= 320) score += 15;
if (r.gtg80 <= 2.5) score += 20;
} else if (use === "hdr_aaa") {
if (isOled || isMled) score += 40;
if (r.hdr >= 1000) score += 15;
} else if (use === "work_code") {
if (!isOled) score += 30; // zero burn-in risk for 8h static IDE/tables
if (isMled) score += 20;
if (r.cat === "4K" || r.cat === "5K8K" || r.cat === "2K") score += 15;
} else if (use === "color_mac") {
if (!isOled || r.cat === "4K") score += 20;
if (r.has_kvm || String(r.ports).includes("USB-C")) score += 25;
if (r.cat === "4K" || r.cat === "5K8K") score += 25;
} else {
if (isMled || isOled) score += 25;
if (r.max_hz >= 180) score += 15;
}
if (light === "bright") {
if (isMled) score += 25;
if (pt.includes("WOLED") && pt.includes("TANDEM")) score += 20;
if (pt.includes("QD-OLED") && r.year < 2026) score -= 15;
} else if (light === "dark") {
if (isOled) score += 30;
else if (isMled) score += 20;
}
if (desk === "narrow") {
if (r.diag <= 27.1) score += 20;
else score -= 25;
} else if (desk === "std") {
if (r.diag >= 26.5 && r.diag <= 27.6) score += 20;
} else if (desk === "deep") {
if (r.diag >= 27.0) score += 20;
}
if (gpu === "entry") {
if (r.cat === "FHD") score += 25;
else if (r.cat === "2K") score += 10;
else score -= 20;
} else if (gpu === "mid") {
if (r.cat === "2K" || r.cat === "UW") score += 25;
} else if (gpu === "high") {
if (r.cat === "4K" || r.cat === "2K" || r.cat === "UW") score += 25;
} else if (gpu === "console") {
if (String(r.ports).includes("HDMI 2.1")) score += 25;
if (r.cat === "4K" || r.cat === "2K") score += 15;
}
return { r, score };
}).sort((a, b) => b.score - a.score || a.r.hand - b.r.hand);
document.getElementById("divQuizExplanation").innerHTML = explain.join(" • ") || "Алгоритм сопоставил отклик GtG, тип подсветки, плотность пикселей PPI и полную цену «на руки» с пошлиной РФ.";
const resBox = document.getElementById("divQuizResults");
const top5 = scored.slice(0, 6).map(x => x.r);
if (!top5.length) {
resBox.innerHTML = `<div class="col-span-2 p-4 bg-amber-50 border border-amber-200 rounded-xl">В выбранном бюджете моделей не найдено — попробуйте увеличить планку бюджета.</div>`;
return;
}
resBox.innerHTML = top5.map((r, i) => `
<div class="bg-slate-50 p-3 rounded-xl border border-slate-200 flex flex-col justify-between space-y-2">
<div>
<div class="flex items-center justify-between gap-1">
<span class="bg-rose-100 text-rose-900 font-bold px-2 py-0.5 rounded">Топ-${i + 1} • ${r.tier}</span>
<span class="text-[10px] font-semibold text-slate-600">${formatRegBadge(r.reg)}</span>
</div>
<button type="button" data-qz-mdl="${r.id}" class="qz-open-mdl font-bold text-sm text-blue-700 hover:underline mt-1 text-left block">${r.model}</button>
<div class="text-slate-700 mt-0.5">${r.diag}" • ${r.res} • <strong>${r.hz} Гц</strong> • GtG: <strong>${r.gtg80} мс</strong></div>
<div class="text-slate-800 text-[11px] mt-0.5">Матрица: <strong>${r.ptype}</strong> (${r.pmodel.split("[")[0].trim()})</div>
<div class="mt-1">${renderPriceAndDutyHtml(r)}</div>
</div>
<div class="pt-1.5 border-t border-slate-200 flex items-center justify-between gap-2">
<div>${renderStoreBadges(r.stores, r.brand, r.model)}</div>
</div>
</div>
`).join("");
resBox.querySelectorAll(".qz-open-mdl").forEach(btn => {
btn.addEventListener("click", () => {
document.getElementById("mdlQuizWizard").classList.add("hidden");
document.getElementById("mdlQuizWizard").classList.remove("flex");
openModelModal(Number(btn.dataset.qzMdl));
});
});
}
try {
const savedPrices = JSON.parse(localStorage.getItem("monitor_db_live_prices") || "{}");
Object.entries(savedPrices).forEach(([idStr, data]) => {
const r = DB.catalog.find(x => x.id === Number(idStr));
if (r && data && data.rub) {
applyNewLivePriceToModel(r, Number(data.rub), "кэш");
r._live_updated = data.updated;
}
});
} catch(e) {}
document.getElementById("tblCatalogBody").addEventListener("change", e => {
const chk = e.target.closest(".cmp-chk");
if (chk) {
const id = Number(chk.dataset.cmpId);
if (chk.checked) {
if (compareIds.size >= 4) {
chk.checked = false;
return;
}
compareIds.add(id);
} else {
compareIds.delete(id);
}
updateCompareBadge();
}
});
function renderFinder() {
const maxHand = Number(document.getElementById("fndMaxBudget").value);
const fndGenVal = (document.getElementById("fndPanelGen") || {}).value || "all";
const onlyRu = document.getElementById("fndOnlyRu").checked;
const noTierE = document.getElementById("fndNoTierE").checked;
const prefStores = document.getElementById("fndOnlyStores").checked;
let pool = DB.catalog.filter(r => {
if (r.hand > maxHand) return false;
if (!matchPanelGenFilter(r, fndGenVal)) return false;
if (onlyRu && !r.is_ru) return false;
if (noTierE && r.tier.startsWith("E")) return false;
if (!checkMultiSet(r, "res", finderState.res)) return false;
if (!checkMultiSet(r, "panel", finderState.panel)) return false;
if (!checkMultiSet(r, "diag", finderState.diag)) return false;
if (!checkMultiSet(r, "hz", finderState.hz)) return false;
if (!checkMultiSet(r, "tier", finderState.tier)) return false;
return true;
});
document.getElementById("lblFinderCnt").textContent = pool.length;
const spnFndRf = document.getElementById("spnFinderDirectRfCntW220");
if (spnFndRf) spnFndRf.textContent = pool.filter(r => Array.isArray(r.stores) && r.stores.length > 0).length;
window.__lastFinderFiltered = pool;
pool.sort((a, b) => {
if (prefStores) {
const aHas = hasDirectStoreCard(a) ? 0 : 1;
const bHas = hasDirectStoreCard(b) ? 0 : 1;
if (aHas !== bHas) return aHas - bHas;
}
if (tierRankValue(a.tier) !== tierRankValue(b.tier)) return tierRankValue(a.tier) - tierRankValue(b.tier);
return b.max_hz - a.max_hz;
});
const container = document.getElementById("divFinderResults");
if (!pool.length) {
container.innerHTML = '<div class="col-span-3 bg-white p-4 rounded-xl border border-slate-200 text-slate-600">По отмеченным галочкам моделей не найдено — отметьте дополнительные варианты или нажмите «Сбросить галочки».</div>';
return;
}
const fndLimit = Number((document.getElementById("fndLimitSel") || {}).value || 18);
container.innerHTML = pool.slice(0, fndLimit).map((r, i) => `
<div class="bg-white p-3.5 rounded-xl border border-slate-200 shadow-sm flex flex-col justify-between space-y-2">
<div>
<div class="flex items-center justify-between gap-1">
<span class="bg-emerald-100 text-emerald-900 font-bold px-2 py-0.5 rounded">#${i+1} • ${r.tier}</span>
<span class="text-[10px] font-semibold px-1.5 py-0.5 rounded bg-slate-100 text-slate-700" title="${r.reg.replace(/"/g, '&quot;')}">${formatRegBadge(r.reg)}</span>
</div>
<button data-fnd-id="${r.id}" class="fnd-open-btn font-bold text-sm text-blue-700 hover:underline mt-1.5 text-left block">${r.model}</button>
<div class="text-slate-600 mt-1">${r.diag}" • ${r.res} • <strong>${r.hz} Гц</strong> • GtG: <strong>${r.gtg80} мс</strong></div>
<div class="text-slate-800 mt-1">Матрица: <strong>${r.ptype}</strong> ${r.zones > 0 && r.zones < 100000 ? "(" + r.zones + " зон)" : ""}</div>
<div class="text-slate-700 mt-0.5 text-[11px]">Модуль: <strong>${r.pmodel}</strong></div>
<div class="text-amber-900 mt-0.5 text-[11px] font-medium">HDR APL: ${r.hdr_apl}</div>
${(Array.isArray(r.stores) && r.stores.length) ? `<div class="finder-direct-links-w205 flex flex-wrap gap-1 mt-1.5">${r.stores.slice(0, 4).map(s => `<a href="${String(s.url || "").replace(/"/g, "&quot;")}" target="_blank" rel="noopener noreferrer" class="winui-store-btn px-2 py-0.5 rounded border border-slate-300 dark:border-slate-600 bg-slate-50 dark:bg-slate-800 text-[10px] font-semibold text-blue-700 dark:text-sky-300 hover:underline">${String(s.name || "Магазин").replace(/</g, "&lt;")} ↗</a>`).join("")}</div>` : ""}
${(() => { const gv = computeGpuAndCableVerdict(r); const fp = computeGpuFpsAndUpscaling(r); return `<div class="mt-1 px-1.5 py-0.5 rounded border text-[10px] font-semibold ${gv.badgeCls}">${gv.shortBadge} • Киберспорт ~${fp.espFps} FPS / ААА ~${fp.aaaUpsFps} FPS</div>`; })()}
<div class="mt-1 text-[11px] text-emerald-700 dark:text-emerald-400 font-semibold">${(() => {
const reasons = [];
if (String(r.ptype || "").toLowerCase().includes("oled") || (Number(r.zones) || 0) >= 300) reasons.push("Настоящий HDR");
if (String(r.tier || "").startsWith("S")) reasons.push("Топ Тир S");
if ((Number(r.gtg80) || 99) <= 1.5) reasons.push("Быстрый отклик");
if (Array.isArray(r.stores) && r.stores.some(s => s && /\/product\//.test(String(s.url || "")))) reasons.push("Прямая карточка РФ");
if (String(r.rev_auth || "").toLowerCase().includes("джун")) reasons.push("Проверен Джуном");
return reasons.length ? "Почему подходит: " + reasons.slice(0, 3).join(" • ") : "";
})()}</div>
<div class="mt-1.5">${renderPriceAndDutyHtml(r)}</div>
</div>
<div class="pt-2 border-t border-slate-100">${renderStoreBadges(r.stores, r.brand, r.model)}</div>
</div>
`).join("");
container.querySelectorAll(".fnd-open-btn").forEach(btn => {
btn.addEventListener("click", () => openModelModal(Number(btn.dataset.fndId)));
});
}
function renderCompare() {
const box = document.getElementById("divCompareContent");
const items = Array.from(compareIds).map(id => DB.catalog.find(x => x.id === id)).filter(Boolean);
if (!items.length) {
box.innerHTML = `<div class="text-slate-600 py-6 text-center space-y-3">
<div>Список сравнения пуст. Отметьте от 2 до 4 мониторов галочкой на вкладке «1. Полная база» или запустите мгновенную битву флагманов:</div>
<div><button type="button" id="btnRandomSTierBattleEmpty" class="bg-emerald-600 hover:bg-emerald-500 text-white font-extrabold px-4 py-2 rounded-xl transition shadow-sm text-xs">Случайная битва 2 флагманов (S-Tier Battle)</button></div>
</div>`;
const btnRndEmpty = box.querySelector("#btnRandomSTierBattleEmpty");
if (btnRndEmpty) btnRndEmpty.addEventListener("click", launchRandomSTierBattle);
return;
}
let singleSuggestHtml = "";
if (items.length === 1) {
const base = items[0];
const baseHand = Number(base.hand) || 0;
const baseDiag = Number(base.diag) || 27;
const cands = DB.catalog
.filter(x => x.id !== base.id && x.cat === base.cat && (Number(x.hand) || 0) > 0)
.sort((a, b) => {
const da = Math.abs((Number(a.diag) || 27) - baseDiag) * 15000 + Math.abs((Number(a.hand) || 0) - baseHand);
const db = Math.abs((Number(b.diag) || 27) - baseDiag) * 15000 + Math.abs((Number(b.hand) || 0) - baseHand);
return da - db;
})
.slice(0, 3);
if (cands.length) {
singleSuggestHtml = `<div id="divCompareSingleSuggest" class="mb-3 p-3 rounded-xl border border-blue-200 dark:border-blue-800 bg-blue-50/60 dark:bg-slate-800/70">
<div class="text-xs font-bold text-slate-800 dark:text-slate-100 mb-2">Выбрана 1 модель — добавьте ближайших конкурентов по классу и бюджету в 1 клик:</div>
<div class="grid grid-cols-1 md:grid-cols-3 gap-2">` +
cands.map(c => `<div class="p-2 rounded-lg bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 flex flex-col justify-between gap-1.5 text-xs">
<div><div class="font-bold text-slate-900 dark:text-white">${c.brand} ${c.model}</div><div class="text-[11px] text-slate-500 dark:text-slate-400">${c.diag}" • ${c.res} • ${c.hz} Гц • ${(Number(c.hand) || 0).toLocaleString("ru-RU")} ₽</div></div>
${(Array.isArray(c.stores) && c.stores.length) ? `<div class="cmp-suggest-links-w235 flex flex-wrap gap-1">${c.stores.slice(0, 3).map(s => `<a href="${String(s.url || "").replace(/"/g, "&quot;")}" target="_blank" rel="noopener noreferrer" class="winui-store-btn px-1.5 py-0.5 rounded border border-slate-300 dark:border-slate-600 bg-slate-50 dark:bg-slate-800 text-[10px] font-semibold text-blue-700 dark:text-blue-300 hover:underline">${String(s.name || "Магазин").replace(/</g, "&lt;")}</a>`).join("")}</div>` : ""}
<button type="button" class="btn-add-cmp-cand bg-blue-600 hover:bg-blue-500 text-white text-[11px] font-bold px-2.5 py-1 rounded transition self-start" data-add-cmp-cand="${c.id}">+ Добавить в сравнение</button>
</div>`).join("") +
`</div></div>`;
}
}
const colors = ["#3b82f6", "#10b981", "#f59e0b", "#ec4899"];
const geoItems = items.map((it, idx) => ({ it, geo: computePhysicalSizeAndRetina(it), col: colors[idx % colors.length] }));
const maxW = Math.max(85, ...geoItems.map(x => x.geo.widthCm));
const maxH = Math.max(45, ...geoItems.map(x => x.geo.heightCm));
const scale = 2.6;
const svgW = Math.round(maxW * scale + 40);
const svgH = Math.round(maxH * scale + 35);
const bestPrice = items.reduce((a, b) => ((Number(b.hand) || 9e9) < (Number(a.hand) || 9e9) ? b : a), items[0]);
const bestHz = items.reduce((a, b) => ((Number(b.hz) || 0) > (Number(a.hz) || 0) ? b : a), items[0]);
const bestGtg = items.reduce((a, b) => ((Number(b.gtg80) || 99) < (Number(a.gtg80) || 99) ? b : a), items[0]);
const bestHdr = items.reduce((a, b) => ((Number(b.hdr) || 0) > (Number(a.hdr) || 0) ? b : a), items[0]);
const quickWinnersHtml = items.length >= 2 ? `<div id="divCompareQuickWinners" class="mb-3 p-3 rounded-xl bg-emerald-50/80 dark:bg-emerald-950/30 border border-emerald-200 dark:border-emerald-800 flex flex-wrap gap-2 text-xs">
<span class="font-bold text-emerald-900 dark:text-emerald-300">Лидеры сравнения:</span>
${typeof buildCompareScenarioVerdictW155 === "function" ? buildCompareScenarioVerdictW155(items) : ""}
<span>• Частота: <strong>${bestHz.model}</strong> (${bestHz.hz} Гц)</span>
<span>• Отклик: <strong>${bestGtg.model}</strong> (${bestGtg.gtg80} мс)</span>
<span>• HDR: <strong>${bestHdr.model}</strong> (${bestHdr.hdr || "—"} нит)</span>
<span class="ml-auto inline-flex items-center gap-1.5"><button type="button" id="btnToggleCompareDiffOnly" class="px-2.5 py-0.5 rounded bg-slate-800 hover:bg-slate-700 text-white font-bold text-[11px]">Только отличия</button><button type="button" id="btnCopyCompareChatSummary" class="px-2.5 py-0.5 rounded bg-emerald-700 hover:bg-emerald-600 text-white font-bold text-[11px]">Скопировать сравнение</button><button type="button" id="btnExportComparePng" class="px-2.5 py-0.5 rounded bg-blue-700 hover:bg-blue-600 text-white font-bold text-[11px]">PNG-карточка</button><button type="button" id="btnExportCompareMdW145" class="px-2.5 py-1 rounded-md text-xs font-semibold border border-slate-300 dark:border-slate-600 bg-white dark:bg-slate-800 text-slate-800 dark:text-slate-100 hover:border-blue-500 transition" title="Скопировать сравнение Markdown-таблицей">Markdown</button><button type="button" id="btnExportCompareCsvW145" class="px-2.5 py-1 rounded-md text-xs font-semibold border border-slate-300 dark:border-slate-600 bg-white dark:bg-slate-800 text-slate-800 dark:text-slate-100 hover:border-blue-500 transition" title="Скачать сравнение в CSV">CSV</button><button type="button" id="btnSwapCompareW170" class="px-2.5 py-1 rounded-md text-xs font-semibold border border-slate-300 dark:border-slate-600 bg-white dark:bg-slate-800 text-slate-800 dark:text-slate-100 hover:border-blue-500 transition" title="Сдвинуть порядок моделей, чтобы сменить базовый монитор">Сменить базу</button><button type="button" id="btnShareCompareUrlW165" class="px-2.5 py-1 rounded-md text-xs font-semibold border border-slate-300 dark:border-slate-600 bg-white dark:bg-slate-800 text-slate-800 dark:text-slate-100 hover:border-blue-500 transition" title="Скопировать прямую ссылку на это сравнение">Ссылка</button><button type="button" id="btnClearCompareW160" class="px-2.5 py-1 rounded-md text-xs font-semibold border border-slate-300 dark:border-slate-600 bg-white dark:bg-slate-800 text-slate-700 dark:text-slate-300 hover:border-rose-500 transition" title="Очистить список сравнения">Очистить</button></span>
</div>` : "";
const sizeSimHtml = `<div class="mb-4 p-3.5 rounded-xl bg-slate-50 border border-slate-200 space-y-2">
<div class="font-bold text-slate-900">Визуальное сопоставление физических габаритов экранов в масштабе (в сантиметрах и PPI, как на DisplayWars):</div>
<div class="grid grid-cols-1 lg:grid-cols-2 gap-3 items-center">
<div class="bg-white p-3 rounded-lg border border-slate-200 flex items-center justify-center">
<svg viewBox="0 0 ${svgW} ${svgH}" class="max-h-52 w-full">
${geoItems
.slice()
.sort((a, b) => (b.geo.widthCm * b.geo.heightCm) - (a.geo.widthCm * a.geo.heightCm))
.map(g => {
const rw = Math.round(g.geo.widthCm * scale);
const rh = Math.round(g.geo.heightCm * scale);
const rx = Math.round((svgW - rw) / 2);
const ry = Math.round(svgH - rh - 14);
return `<g>
<rect x="${rx}" y="${ry}" width="${rw}" height="${rh}" rx="4" fill="${g.col}" fill-opacity="0.16" stroke="${g.col}" stroke-width="2.5"></rect>
<text x="${rx + 6}" y="${ry + 14}" font-size="9.5" font-weight="700" fill="${g.col}">${g.it.diag}" (${g.geo.widthCm}×${g.geo.heightCm} см)</text>
</g>`;
}).join("")}
</svg>
</div>
<div class="space-y-1.5">
${geoItems.map(g => `<div class="flex flex-wrap items-center justify-between gap-2 p-2 rounded-lg bg-white border border-slate-200">
<div class="flex items-center gap-2">
<span class="inline-block w-3 h-3 rounded-sm" style="background-color: ${g.col};"></span>
<strong class="text-slate-900">${g.it.model}</strong>
</div>
<div class="text-slate-700 font-medium">${g.it.diag}" (${g.it.aspect || "16:9"}) • <strong>${g.geo.widthCm} × ${g.geo.heightCm} см</strong> • <strong>${g.geo.ppi} PPI</strong> (Retina от ${g.geo.retinaCm} см)</div>
</div>`).join("")}
</div>
</div>
</div>`;
let multiMonSetupHtml = "";
if (geoItems.length >= 2) {
const primary = geoItems[0];
const totalWidthLandscape = Number(geoItems.reduce((acc, g) => acc + g.geo.widthCm, 0).toFixed(1));
const pairAnalyses = geoItems.slice(1).map(sec => {
const diffHLand = Number(Math.abs(primary.geo.heightCm - sec.geo.heightCm).toFixed(1));
const diffHPortrait = Number(Math.abs(primary.geo.heightCm - sec.geo.widthCm).toFixed(1));
const diffPpiPct = Math.round((Math.abs(primary.geo.ppi - sec.geo.ppi) / primary.geo.ppi) * 100);
const ppiVerdict = diffPpiPct <= 6
? "Идеальное совпадение PPI (курсор и окна переходят между экранами без скачка размера)"
: (diffPpiPct <= 16 ? "ℹ Умеренная разница PPI (комфортно без масштабирования или с шагом 100%/125%)" : "Разный масштаб PPI (настройте независимый масштаб экранов в Windows 11 / macOS)");
const portraitTip = diffHPortrait <= 3.5
? `<strong>Идеальная пара в портретном режиме (90° Pivot):</strong> вертикальная высота ${sec.it.model} (${sec.geo.widthCm} см) почти вровень с высотой основного ${primary.it.model} (${primary.geo.heightCm} см, разница всего ${diffHPortrait} см)!`
: `По высоте в горизонте разница составляет <strong>${diffHLand} см</strong> (при повороте второго экрана вертикально 90° его высота составит ${sec.geo.widthCm} см).`;
return `<div class="p-2.5 rounded-lg bg-white border border-indigo-200 space-y-1 text-[11px]">
<div class="font-bold text-indigo-950">Связка: ${primary.it.model} (основной) + ${sec.it.model} (боковой)</div>
<div>• <strong>Совпадение высоты экранов:</strong> Δ = <strong>${diffHLand} см</strong> (${primary.geo.heightCm} см против ${sec.geo.heightCm} см). ${portraitTip}</div>
<div>• <strong>Переход курсора мыши и окон (Δ PPI = ${diffPpiPct}%):</strong> ${primary.geo.ppi} PPI ↔ ${sec.geo.ppi} PPI — ${ppiVerdict}.</div>
</div>`;
}).join("");
const vesaMultiArm = geoItems.length === 2
? "Двойной газлифт VESA 100×100 (например, NB F160 / H180 или ONKRON D201F до 9–12 кг на плечо)"
: "Тройной усиленный кронштейн VESA или комбинация одиночного + двойного газлифта (NB F160 + NB F80 для свободной разноски по ширине стола)";
multiMonSetupHtml = `<div class="mb-4 p-3.5 rounded-xl bg-indigo-50/60 border-2 border-indigo-300 space-y-2">
<div class="flex flex-wrap items-center justify-between gap-2">
<div class="font-bold text-indigo-950">+Планировщик мультимониторного сетапа (${geoItems.length} монитора на одном столе):</div>
<div class="text-xs font-bold bg-indigo-100 text-indigo-900 px-2.5 py-0.5 rounded">Суммарная ширина в ряд: ~${totalWidthLandscape} см (рекомендуется стол от ${Math.max(120, Math.ceil((totalWidthLandscape + 15) / 10) * 10)} см)</div>
</div>
<div class="grid grid-cols-1 md:grid-cols-2 gap-2">
${pairAnalyses}
</div>
<div class="text-[11px] text-slate-700 pt-1"><strong>Рекомендуемый кронштейн для сетапа:</strong> ${vesaMultiArm}.</div>
</div>`;
}
const basicCompareFields = [
["1. Бренд, Модель и Год", r => `<strong>${r.brand} — ${r.model}</strong> (${r.year} г.)`],
["2. Оценка (Тир) и Назначение", r => `<strong>${r.tier}</strong> — ${r.use}`],
["3. Диагональ и Разрешение", r => `<strong>${r.diag}"</strong> (${r.aspect || "16:9"}) • <strong>${r.res}</strong>`],
["4. Частота обновления и Отклик", r => `<strong>${r.hz} Гц</strong> • Отклик: <strong>${r.gtg80} мс</strong>`],
["5. Тип матрицы и Покрытие", r => `<strong>${r.ptype}</strong> • ${r.coat}`],
["6. Яркость (Днём / HDR) и Контраст", r => `SDR: <strong>${r.sdr_max} нит</strong> • HDR: <strong>${r.hdr} нит</strong> • Контраст: <strong>${r.cr >= 100000 ? "∞:1 (OLED)" : r.cr + ":1"}</strong>`],
["7. Цветовой охват и Защита глаз", r => `<strong>${r.srgb}% sRGB / ${r.dci}% DCI-P3</strong> • ${r.bit_pwm ? r.bit_pwm.split("|")[0] : "DC-Dimming"}`],
["8. Видеовходы и Звук (Колонки)", r => `${r.has_spk ? "" + formatSpkShort(r.spk) : "Только 3.5 мм"}<br/><span class="text-[11px] text-slate-600">${r.ports}</span>`],
["8b. Канал DP 2.1 / HDMI 2.1 и DSC", r => { const bw = computeBandwidthAndDscInfo(r); return bw.gbps10 ? `<strong>${bw.badge}</strong><br/><span class="text-[11px] opacity-80">${bw.gbps10} Гбит/с (10-бит) • ${bw.iface}</span>` : "—"; }],
["9. Подставка и Крепление VESA", r => `${r.ergo}`],
["9b. Кронштейн VESA и глубина стола", r => { const mV = String(r.ergo || "").match(/VESA\s*\d+\s*[xх×]\s*\d+/i); const vesaTxt = mV ? mV[0].toUpperCase() : "VESA 100×100"; const d = Number(r.diag) || 27; const depth = d >= 38 ? "от 75–85 см" : (d >= 31 ? "от 65–75 см" : "от 55–65 см"); const arm = d >= 34 ? "Усиленный газлифт (9–15 кг)" : "Стандартный газлифт (до 9 кг)"; return `<strong>${vesaTxt}</strong> • стол ${depth}<br/><span class="text-[11px] text-slate-600">${arm}</span>`; }],
["10. Итоговая цена и Магазины", r => `${renderPriceAndDutyHtml(r)}<div class="mt-1">${renderStoreBadges(r.stores, r.brand, r.model)}</div>`]
];
const baseItem = items.find(x => x.id === currentCompareBaselineId) || items[0];
const fmtDeltaVsBase = r => {
if (!baseItem || r.id === baseItem.id) return `<span class="bg-amber-100 text-amber-900 border border-amber-300 font-extrabold px-2 py-0.5 rounded text-[11px]">База сравнения (100%)</span>`;
const dRub = (r.hand || r.rub) - (baseItem.hand || baseItem.rub);
const dHz = (Number(r.max_hz) || 144) - (Number(baseItem.max_hz) || 144);
const dGtg = Number((Number(r.gtg80) - Number(baseItem.gtg80)).toFixed(2));
const dHdr = (Number(r.hdr) || Number(r.sdr_max)) - (Number(baseItem.hdr) || Number(baseItem.sdr_max));
const parts = [
dRub === 0 ? "0 ₽" : (dRub < 0 ? `<span class="text-emerald-700 font-bold">${dRub.toLocaleString("ru-RU")} ₽ выгоднее</span>` : `<span class="text-rose-700 font-bold">+${dRub.toLocaleString("ru-RU")} ₽ дороже</span>`),
dHz === 0 ? "0 Гц" : (dHz > 0 ? `<span class="text-emerald-700 font-bold">+${dHz} Гц</span>` : `<span class="text-slate-600">${dHz} Гц</span>`),
dGtg === 0 ? "0 мс" : (dGtg < 0 ? `<span class="text-emerald-700 font-bold">${dGtg} мс быстрее</span>` : `<span class="text-amber-800">+${dGtg} мс</span>`),
dHdr === 0 ? "0 нит" : (dHdr > 0 ? `<span class="text-emerald-700 font-bold">+${dHdr} нит ярче</span>` : `<span class="text-slate-600">${dHdr} нит</span>`)
];
return parts.join(" • ");
};
const proFields = [
["Бренд, Год и Регион", r => `${r.brand} (${r.year} г.) • ${r.reg}`],
["Отклонение от выбранной базы («" + (baseItem ? baseItem.model : "") + "»)", fmtDeltaVsBase],
["Официальное поколение матрицы (OLED / Mini-LED / LCD)", r => `<strong>${GEN_OFFICIAL_BADGE[r.panel_gen] || r.ptype}</strong>`],
["Конфигуратор сетапа «под ключ» (с кронштейном, кабелем и лампой)", r => { const tk = computeInteractiveTurnkeyOptions(r); return `<strong>${tk.totalRub.toLocaleString("ru-RU")} ₽</strong> (допы: +${tk.extrasRub.toLocaleString("ru-RU")} ₽ • вес ~${tk.headKg} кг)`; }],
["Стриминг на 2 ПК (Elgato HDMI 2.1 Passthrough) и PiP / PbP под OBS", r => { const st = computeDualPcStreamingAndCaptureCardAudit(r); return `${st.hasHdmi21 ? "HDMI 2.1 VRR Passthrough" : "DP + HDMI Clone"} • ${st.hasPipPbp ? "Есть PiP/PbP" : "1 экран"}`; }],
["Сертификаты VESA (DisplayHDR / True Black и ClearMR)", r => { const vc = computeVesaCertificationsAudit(r); return `<strong>${vc.hdrCert.split("(")[0]}</strong><br/>${vc.clearMrTier.split("(")[0]}`; }],
["Масштаб ОС (Windows 11 мм / macOS HiDPI) и Кронштейн VESA", r => { const sc = computeOsScalingAndHidpiVramAudit(r); const vm = computeVesaMountAndArmTorqueAudit(r); return `Масштаб: <strong>${sc.winRecScale}% (${sc.effW}×${sc.effH})</strong> • Вес: <strong>~${vm.headWeightKg} кг</strong> (момент ~${vm.effectiveTorqueKg} кг)`; }],
["Дневной контраст (при 150 люкс) и лампа ScreenBar", r => { const lx = computeRoomLuxAndScreenBarAudit(r, 150); return `Чёрный 150 лк: <strong>~${lx.ambientBlackNits} нит</strong> (контраст <strong>~${lx.perceivedCr.toLocaleString("ru-RU")}:1</strong>)`; }],
["Портативные консоли (Steam Deck / ROG Ally X) и Блок питания", r => { const hh = computeHandheldConsoleUsbCDockAudit(r); const ps = computePowerSupplyAndStandingDeskCableAudit(r); return `USB-C PD: <strong>${hh.pdWatts ? hh.pdWatts + " Вт" : "Через хаб"}</strong> • БП: <strong>${ps.isInternal ? "Встроенный (IEC C13)" : "Внешний блок"}</strong>`; }],
["Киберспорт Peeker\x27s Advantage (CS2 / Valorant) и Камера / ЦАП", r => { const ep = computeEsportsFrametimeAndPeekersAdvantageAudit(r); const cf = computeConferencingWebcamAndDacAudit(r); return `Кадр: <strong>${ep.frameMs} мс</strong> (+${ep.advVs60Ms} мс / ~${ep.earlyPixelsVs60} пикс. к 60Гц) • ${cf.hasCam ? "Есть камера" : "Без камеры"}`; }],
["Команды Linux Wayland (KDE Plasma 6 / Hyprland) и Рендер шрифтов", r => { const lnx = computeLinuxWaylandAndHyprlandCommandsAudit(r); return `Масштаб: <strong>${lnx.scaleDec}×</strong> • Шрифты: <strong>${lnx.fontRender.split(" ")[0]}</strong>`; }],
["Вердикт для выбранной видеокарты (GPU и кабель)", r => { const gv = computeGpuAndCableVerdict(r); return `<span class="px-1.5 py-0.5 rounded border font-semibold ${gv.badgeCls}">${gv.verdict}</span>`; }],
["Поток Гбит/с, статус сжатия DSC 1.2a и кабель", r => { const c = computeDetailedCableAndDsc(r); return `<strong>${c.gbps10bit} Гбит/с (10-bit)</strong> • ${c.dscStatus}`; }],
["Субпиксельная раскладка и Индекс комфорта глаз", r => { const sp = computeSubpixelAndClearType(r); const ey = computeEyeSafeScore(r); return `<strong>${sp.layoutName}</strong> (${sp.clarityScore})<br/><span class="text-teal-800 font-semibold">Комфорт глаз: ${ey.score}/100</span> (${ey.notes})`; }],
["Размер зоны FALD (мм) и Индекс анти-блуминга", r => { const f = computeFaldZoneGeometryAndBlooming(r); return `<strong>${f.zoneSizeMm}</strong> • Анти-блуминг: <strong>${f.haloScore}/100</strong> (${f.gridStr})`; }],
["Сквозная задержка «Клик → Фотон» (SDR / HDR FALD)", r => { const l = computeEndToEndSystemLatency(r); return `SDR: <strong>${l.totalSdrMs} мс</strong> • HDR FALD: <strong>${l.totalHdrFaldMs} мс</strong> (${l.esportsTier})`; }],
["Чёткость в движении (MPRT и эквивалентные Гц)", r => { const m = computeMotionClarityMprt(r); return `MPRT: <strong>~${m.effMprtNoBfi} мс</strong> (экв. <strong>~${m.equivLcdHz} Гц LCD</strong>)${m.hasStrobing ? `<br/><span class="text-emerald-800 font-semibold">С BFI/DyAc: ~${m.strobedMprtMs} мс (~${m.strobedEquivHz} Гц)</span>` : ""}`; }],
["Ползунки калибровки HDR (Windows 11 / PS5 / Xbox)", r => { const h = computeHdrCalibrationSliders(r); return `Win11 HDR: <strong>0 / ${h.maxLum} / ${h.fullFrameLum} нит</strong> • PS5: <strong>${h.ps5Clicks} кликов</strong>`; }],
["Индекс для работы с цветом, фото и Mac (Creator Score)", r => { const cr = computeCreatorColorScore(r); return `<strong>${cr.score}/100</strong> (${cr.notes})`; }],
["Прогноз ресурса до T90 и защита от выгорания", r => { const lg = computePanelLongevityAndBurnIn(r); return `<strong>${lg.score}/100</strong> (~${lg.t90Hours.toLocaleString("ru-RU")} ч / ~${lg.yearsAt8h} лет) • ${lg.burnInRisk}`; }],
["Угол обзора FOV° (65/80 см), масштаб ОС и окна", r => { const fv = computeFovAndWorkspace(r); return `FOV: <strong>${fv.fov65}° / ${fv.fov80}°</strong> • Масштаб ОС: <strong>${fv.scalePct}% (${fv.logW}×${fv.logH})</strong> • ${fv.windowsCnt}`; }],
["Прогноз FPS (Киберспорт / AAA с DLSS/FSR)", r => { const fp = computeGpuFpsAndUpscaling(r); return `Киберспорт: <strong>~${fp.espFps} FPS</strong> (${fp.utilEspPct}% от ${fp.hz}Гц) • AAA DLSS: <strong>~${fp.aaaUpsFps} FPS</strong>`; }],
["Воспринимаемый контраст при свете (0 / 50 / 250 люкс)", r => { const am = computeAmbientLightContrast(r); return `0 лк: <strong>${am.cr0LuxStr}</strong> • 50 лк: <strong>~${am.cr50.toLocaleString("ru-RU")}:1</strong> • Днём 250 лк: <strong>~${am.cr250.toLocaleString("ru-RU")}:1</strong>`; }],
["Поведение Overdrive при падении FPS (Max → 120 → 60 Гц)", r => { const vo = computeVariableOverdriveCurve(r); return `Max: <strong>${vo.gtgAtMax}</strong> • 120Гц: <strong>${vo.gtgAt120}</strong> • 60Гц: <strong>${vo.gtgAt60}</strong>`; }],
["Средний балл по 6 осям радара и Прирост к 60/144 Гц", r => { const rd = computeSixAxisRadarScores(r); const up = computeUpgradeFromLegacyMonitor(r); return `<strong>Радар: ${rd.avgScore}/100</strong> • В <strong>${up.vs60ClarityGain}×</strong> чётче 60Гц (в <strong>${up.vs144ClarityGain}×</strong> чётче 144Гц)`; }],
["Обновление прошивки (USB Firmware) и управление DDC/CI", r => { const fw = computeFirmwareAndScalerAudit(r); return `${fw.fwUpdateVerdict.split("(")[0].trim()} • <strong>Есть DDC/CI (Twinkle Tray)</strong>`; }],
["Остаточная цена на Авито (3 г.) и Чистый TCO в месяц", r => { const t = computeTcoAndResaleValue(r); return `Авито (3 г.): <strong>~${t.resaleRub3Yr.toLocaleString("ru-RU")} ₽ (${t.retentionPct}%)</strong> • Чистый TCO: <strong>~${t.netCostPerMonth} ₽/мес</strong>`; }],
["Смета полного сетапа «под ключ» (с кронштейном, кабелем и светом)", r => { const b = computeTurnkeySetupBundle(r); return `<strong>${b.totalBundleRub.toLocaleString("ru-RU")} ₽</strong> (монитор + ${b.armName.split("(")[0].trim()} + кабель 2м + ScreenBar)`; }],
["Цена со скидкой Ozon Карты / СБП (~ -4%) и пошлина", r => { const co = computeCustomsAndWalletOptimizer(r); return `По карте: <strong>~${co.cardTotalHandRub.toLocaleString("ru-RU")} ₽ на руки</strong> (экономия ~${co.totalSavedWithCard.toLocaleString("ru-RU")} ₽)`; }],
["Индекс для консолей PS5 / Xbox Series X (Console Score)", r => { const cn = computeConsoleReadinessScore(r); return `<strong>${cn.score}/100</strong> (${cn.notes})`; }],
["Скейлинг 1080p (Integer Scaling) и обрезка 24.5″ Crop", r => { const dm = computeDualModeAndCropSim(r); return `${dm.isNativeDual ? "<strong>Аппаратный Dual-Mode</strong> • " : ""}${dm.scalingMode.split(":")[0]}`; }],
["Блок питания, охлаждение и индекс тишины (0 дБ)", r => { const th = computeThermalPsuAndCoilWhine(r); return `<strong>Тишина: ${th.silenceScore}/100</strong> • ${th.psuType.split("(")[0].trim()}`; }],
["Углы обзора (Off-Axis 30° / 45°) и поведение по краям", r => { const oa = computeOffAxisViewingAngles(r); return `<strong>Углы: ${oa.angleScore}/100</strong> • 30°: ${oa.ret30.split("(")[0].trim()}`; }],
["Холодный старт (+18 °C) vs Прогрев матрицы (+34 °C)", r => { const cw = computeColdWarmupDrift(r); return `Старт: <strong>${cw.coldGtg}</strong> → Прогрев (${cw.warmupMin}): <strong>${cw.warmGtg}</strong>`; }],
["Оптимальная частота опроса мыши (Polling Rate) и DPI", r => { const mp = computeMousePollingRateSync(r); return `<strong>${mp.optPollHz}</strong> • Сенсор: <strong>${mp.recDpi.split("(")[0].trim()}</strong>`; }],
["Предсказуемость ревизии матрицы (Panel Lottery Audit)", r => { const pl = computePanelLotteryAudit(r); return `<strong>${pl.statusLabel}</strong> (${pl.score}/100)`; }],
["Индекс для программирования и текста 10+ ч (Coding Score)", r => { const cd = computeCodingOfficeScore(r); return `<strong>${cd.score}/100</strong> (${cd.notes})`; }],
["Формула Blur Busters (Лимит FPS для G-Sync + V-Sync)", r => { const dr = computeGpuDriverBlurBustersRecipe(r); return `Лимит: <strong>${dr.exactFpsCap} FPS</strong> (при ${dr.hz} Гц) • <strong>RGB 0–255</strong>`; }],
["Однородность поля (DSE, тинт ΔC и 5% Grey)", r => { const un = computeUniformityDseAndTintAudit(r); return `<strong>${un.score}/100</strong> • ${un.dseRisk.split("(")[0].trim()}`; }],
["Габариты заводской коробки (см) и Вес брутто (кг)", r => { const bx = computeBoxDimensionsAndLogistics(r); return `<strong>~${bx.boxLenCm}×${bx.boxHeightCm}×${bx.boxDepthCm} см</strong> • Брутто: <strong>~${bx.grossKg} кг</strong>`; }],
["Стриминг, карты захвата (Elgato) и PiP / PbP", r => { const st = computeStreamingAndCaptureAudit(r); return `${st.pipPbpVerdict.split(":")[0]} • ${st.keyLightVerdict.split(":")[0]}`; }],
["3D Цветовой объём (RGB Luminance / Белый пик)", r => { const cv = compute3dColorVolumeAndDilution(r); return `<strong>Объём: ${cv.volumeScore}/100</strong> • Чистый RGB: <strong>${cv.pRgb} нит (${cv.rgbRatioPct}%)</strong>`; }],
["Размер буквы (мм) и HiDPI скейлинг (Win11 / macOS)", r => { const hd = computeHiDpiAndFontHeightMm(r); return `Буква 10pt: <strong>~${hd.capHeightMm} мм</strong> (масштаб <strong>${hd.scalePct}%</strong> при ${hd.ppi} PPI)`; }],
["Исторический минимум цены и сезонность покупки", r => { const sc = computeSeasonalBuyCalendar(r); return `Мин. цена: <strong>~${sc.minRub.toLocaleString("ru-RU")} ₽</strong> (сейчас +${sc.diffFromMinPct}%)`; }],
["Аудио-тракт Lip-Sync (ЦАП 3.5 мм / PS5 / eARC)", r => { const au = computeAudioLipSyncAndDacAudit(r); return `Lip-Sync: <strong>~${au.dacLatencyMs} мс</strong> • ЦАП: <strong>~${au.snrDb} дБ SNR</strong> (${au.hasEarc ? "HDMI eARC + 3.5 мм" : "выход 3.5 мм"})`; }],
["Жёсткость подставки к раскачке стола (Wobble Score)", r => { const sw = computeStandWobbleStabilityAudit(r); return `<strong>${sw.wobbleScore}/100</strong> (затухание колебаний <strong>~${sw.dampTimeSec} с</strong>)`; }],
["Потребление видеопамяти (VRAM в ААА / RT+FG) и Площадь см²", r => { const vr = computeVramUsageAndGpuTierAudit(r); return `VRAM RT+FG: <strong>${vr.aaaRtFgGb}</strong> • Площадь: <strong>${vr.areaCm2.toLocaleString("ru-RU")} см²</strong> (${vr.vs24Pct >= 0 ? "+" + vr.vs24Pct : vr.vs24Pct}% к 24″)`; }],
["Пригодность: Figma / Фото и Печать CMYK / DaVinci Видео", r => { const pv = computePhotoVideoDesignSuiteAudit(r); return `Figma: <strong>${pv.figmaScore}</strong> • Фото/CMYK: <strong>${pv.photoPrintScore}</strong> • DaVinci: <strong>${pv.resolveVideoScore}/100</strong>`; }],
["Деление экрана PbP 50/50 (эквивалентная диагональ и см)", r => { const pp = computePipPbpSplitEquivalents(r); return `2 половинки по <strong>~${pp.halfDiagInch}″ (${pp.halfW}×${pp.fullH} см)</strong> • ${pp.pbpResStr}`; }],
["Чёткость в TAA / DLSS 4 (угловая плотность PPD) и Steam Deck", r => { const tc = computeTaaDlaaClarityAudit(r); const hh = computeHandheldAndMiniPcDockAudit(r); return `Чёткость TAA: <strong>${tc.taaScore}/100 (${tc.ppd65} PPD)</strong> • Консоли USB-C: <strong>${hh.pdWatts ? hh.pdWatts + "W PD" : "через HDMI-док"}</strong>`; }],
["Совместимость с Linux / Wayland / SteamOS и Ночной режим", r => { const lx = computeLinuxWaylandAndSteamosAudit(r); const nd = computeNightDarkRoomScore(r); return `Wayland: <strong>масштаб ${lx.scalePct}%</strong> • Ночь: <strong>${nd.score}/100 (мин. ${nd.sdrMin} нит)</strong>`; }],
["Поток 10-bit RGB 4:4:4 и Клиренс под саундбар", r => { const cb = computeChromaAndBitDepthGpuAudit(r); const sb = computeSoundbarAndSpeakerClearance(r); return `Поток: <strong>${cb.gbps} Гбит/с</strong> • Просвет под экраном: <strong>${sb.minClearMm}–${sb.maxClearMm} мм</strong>`; }],
["Нагрев экрана (SDR / HDR °C) и Целочисленный ретро-скейлинг", r => { const st = computeScreenSurfaceTempAudit(r); const rc = computeRetroConsolesAndCrtShaderAudit(r); return `Экран: <strong>~${st.sdrSurfaceC} °C / ~${st.hdrSurfaceC} °C</strong> • Ретро: <strong>${rc.intScaleMults}</strong>`; }],
["База для DLSS 4 MFG (×2/×3/×4) и Кино 24p Pulldown", r => { const mf = computeDlssMultiFrameGenAudit(r); const c24 = computeCinema24pJudderAudit(r); return `База FG ×2/×3: <strong>~${mf.baseFg2} / ~${mf.baseMfg3} FPS</strong> • Кино 24p: <strong>${c24.isExact24Multiple ? "Нативно кратно 24 Гц" : "Через VRR / 120 Гц"}</strong>`; }],
["Пробуждение из сна (Wake), CS2 4:3 Stretched и Зарядная станция 512 Вт·ч", r => { const wk = computeWakeFromSleepAndEdidAudit(r); const e43 = computeEsports43StretchedAudit(r); const ps = computePowerStationBackupRuntime(r); return `Wake: <strong>~${wk.wakeSec.split(" ")[0]} с</strong> • CS2 4:3: <strong>${e43.best43Res.split(" ")[0]}</strong> • EcoFlow 512 Вт·ч: <strong>~${ps.hrs512Eco} ч</strong>`; }],
["Прогрев зимой (+16°C), Масштаб macOS HiDPI и Запас яркости (5 лет)", r => { const ts = computeAmbientRoomTempSeasonAudit(r); const mc = computeAppleMacSiliconAudit(r); const ld = computeLuminanceAndWhitePointDecay(r); return `Прогрев: <strong>${ts.warmupMinutes}</strong> • Mac: <strong>${isMacReadyMonitor(r) ? "Идеален (PD/5K/P3)" : "Через DP/BetterDisplay"}</strong> • 5 лет: <strong>${ld.yr357Retention.split("•")[1].replace("Через 5 лет:", "").trim()}</strong>`; }],
["Глубина подставки (Стол), Удержание сети (Hold-Up) и Саундбар (eARC)", r => { const dk = computeDeskDepthAndMousepadClearance(r); const gv = computeGridVoltageAndSurgeAudit(r); const ea = computeHdmiEarcSoundbarPassThroughAudit(r); return `Опора: <strong>~${dk.standDepthMm} мм</strong> (стол ≥${dk.minDeskCm} см) • Hold-Up: <strong>${gv.holdUpMs.split(" ")[0]} мс</strong> • eARC: <strong>${ea.hasEarc ? "Да (HDMI eARC)" : "Через ПК / 3.5 мм"}</strong>`; }],
["Linux (Wayland / ddcutil), Кинокаденция 24p / 3D LUT и Класс кабеля", r => { const dv = computeDaVinciLutAndShadowDetailAudit(r); const eg = computeEyeglassPolarizerAndCoatAudit(r); return `Linux: <strong>${isLinuxReadyMonitor(r) ? "RGB-Stripe + ddcutil" : "Grayscale Fontconfig"}</strong> • Видео: <strong>${dv.hasHwLut ? "Аппаратный 3D LUT" : "24p Judder-Free"}</strong> • Очки: <strong>${eg.isCircular ? "Круговой поляриз." : "Линейный поляриз."}</strong>`; }],
["Лимит голов GPU (Multi-Monitor) и Дистанция Retina 20/20", r => { const mm = computeMultiMonitorSetupAndGpuHeadAudit(r); const rs = computeRetinaDistanceAndVisualAcuityAudit(r); return `GPU: <strong>${mm.headsUsed.split(" (")[0]}</strong> • Retina 20/20: <strong>от ${rs.retina2020Cm} см (${rs.ppdAt65Cm} PPD)</strong>`; }],
["ИБП (Пусковой ток) и Кромка под веб-камеру / Телесуфлёр", r => { const up = computeUpsSineWaveAndPowerRecoveryAudit(r); const wt = computeWebcamBezelLipAndTeleprompterAudit(r); return `ИБП: <strong>от ${up.upsVa} ВА (~${up.inrushAmps} А)</strong> • Рамка: <strong>${wt.bezelLipMm.split(" ")[0]} мм</strong>`; }],
["Связка с ноутбуком (Stacked Setup) и линии USB-C (4-Lane vs 2-Lane)", r => { const ls = computeVerticalLaptopStackAudit(r); const ul = computeUsbCLaneBandwidthSplitAudit(r); return `${ls.isPortable ? "Над ноутбуком" : "Штатно ~" + ls.stockMaxBottomCm + " см"} • ${ul.modeTitle.split(":")[0]}`; }],
["Твёрдость покрытия экрана (Защита от кошек/царапин 2H/3H/9H)", r => computePetChildSurfaceHardnessAudit(r).hardnessRating.split("(")[0]],
["Док Thunderbolt 4/5, Цепочка Daisy-Chain и Управление OSD", r => { const tb = computeThunderboltDockAndDaisyChainAudit(r); const oj = computeOsdJoystickRemoteAndPuckAudit(r); return `Daisy-Chain: <strong>${tb.hasDpOut || tb.hasTb4 ? "Да (DP Out / TB4)" : "Точка-Точка"}</strong> • Пульт/Софт: <strong>${oj.hasRemote ? "Пульт ДУ + " : ""}${oj.swApp.split(" (")[0]}</strong>`; }],
["Нейро-эргономика (Дизеринг FRC) и Смаз мишени (960 пикс/с)", r => { const fn = computeFrcDitheringAndNeuroErgonomicsAudit(r); const pb = computePursuitCameraMotionBlurAudit(r); return `Битность: <strong>${fn.isTrue10 ? "True 10-bit" : "8-bit / FRC"} (${fn.neuroScore}/100)</strong> • Смаз 960 пикс/с: <strong>${pb.blur960Px} пикс</strong>`; }],
["Энергопотребление, Тепловыделение и ИБП", r => { const p = computePowerThermalAndUps(r); return `SDR ~${p.sdrW} Вт / HDR ~${p.hdrW} Вт • <strong>${p.kwhYear} кВт·ч (~${p.rubYear} ₽/год)</strong> • Нагрев: ${p.btuHdr} БТЕ/ч • ИБП: <strong>${p.upsVa}</strong>`; }],
["Физические габариты (см), PPI и Retina-дистанция", r => { const g = computePhysicalSizeAndRetina(r); return `<strong>${g.widthCm} × ${g.heightCm} см</strong> • <strong>${g.ppi} PPI</strong> (шаг ${g.dotPitchMm} мм, Retina от ${g.retinaCm} см)`; }],
["Тир-грейд", r => r.tier],
["Сценарий использования", r => r.use],
["Диагональ и Разрешение", r => `${r.diag}" • ${r.res}`],
["Частота обновления", r => `${r.hz} Гц`],
["Тип и модель матрицы", r => `${r.ptype} — ${r.pmodel}`],
["Покрытие экрана", r => r.coat],
["Зоны затемнения", r => `${r.zones >= 100000 ? "Попиксельное (OLED)" : r.zones + " зон"}`],
["Отклик GtG 80% / 100%", r => `${r.gtg80} мс / ${r.gtg100} мс`],
["Лучший профиль Overdrive", r => r.od],
["Задержка скалера и алгоритма FALD", r => r.in_lag],
["Профиль VRR и рецепт CRU", r => r.vrr],
["Игровые функции OSD", r => r.osd],
["Контраст и Яркость SDR", r => `${r.cr >= 100000 ? "∞:1" : r.cr + ":1"} | SDR ${r.sdr_min}–${r.sdr_max} нит`],
["Яркость HDR по окнам APL и Цветовая яркость RGB", r => r.hdr_full],
["Цветовые охваты и Аудит sRGB Clamp", r => r.srgb_audit],
["Интерфейсы и мультиплексор USB-C", r => r.ports],
["Встроенные колонки", r => r.spk],
["KVM-переключатель и USB-хаб", r => r.kvm],
["Высота над столом (мм)", r => r.h_mm],
["Цена, Пошлина РФ «на руки» и Магазины", r => `${renderPriceAndDutyHtml(r)}<div class="mt-1">${renderStoreBadges(r.stores, r.brand, r.model)}</div>`],
];
let battleScoreboardHtml = "";
if (items.length >= 2) {
const scores = items.map(it => ({
it,
totalPts: 0,
espPts: 0,
hdrPts: 0,
valPts: 0,
lat: computeEndToEndSystemLatency(it).totalSdrMs,
mprt: computeMotionClarityMprt(it).effMprtNoBfi,
halo: computeFaldZoneGeometryAndBlooming(it).haloScore,
eye: computeEyeSafeScore(it).score,
creator: computeCreatorColorScore(it).score,
long: computePanelLongevityAndBurnIn(it).score,
dayCr: computeAmbientLightContrast(it).cr250,
sdrW: computePowerThermalAndUps(it).sdrW
}));
const awardMetric = (valFn, higherBetter, catType) => {
const vals = scores.map(s => valFn(s));
const bestVal = higherBetter ? Math.max(...vals) : Math.min(...vals);
scores.forEach(s => {
if (valFn(s) === bestVal) {
s.totalPts += 1;
if (catType === "esp") s.espPts += 1;
if (catType === "hdr") s.hdrPts += 1;
if (catType === "val") s.valPts += 1;
}
});
};
awardMetric(s => s.it.hand, false, "val"); // 1. Lowest price
awardMetric(s => s.it.max_hz, true, "esp"); // 2. Highest Hz
awardMetric(s => s.it.gtg80, false, "esp"); // 3. Fastest GtG 80%
awardMetric(s => s.lat, false, "esp"); // 4. Lowest End-to-End Latency
awardMetric(s => s.mprt, false, "esp"); // 5. Lowest MPRT Blur
awardMetric(s => s.halo, true, "hdr"); // 6. Best FALD/OLED Anti-Blooming
awardMetric(s => s.it.hdr || s.it.sdr_max, true, "hdr"); // 7. Highest HDR Peak
awardMetric(s => s.it.cr, true, "hdr"); // 8. Highest Native Contrast
awardMetric(s => s.dayCr, true, "hdr"); // 9. Highest Bright-Room 250 lux Contrast
awardMetric(s => s.creator, true, "val"); // 10. Highest Creator/Mac Score
awardMetric(s => s.eye, true, "val"); // 11. Highest Eye-Safe Comfort Score
awardMetric(s => s.long, true, "val"); // 12. Highest Longevity T90 Score
const overallWin = scores.slice().sort((a, b) => (b.totalPts - a.totalPts) || (a.it.hand - b.it.hand))[0];
const espWin = scores.slice().sort((a, b) => (b.espPts - a.espPts) || (a.lat - b.lat))[0];
const hdrWin = scores.slice().sort((a, b) => (b.hdrPts - a.hdrPts) || (b.halo - a.halo))[0];
const valWin = scores.slice().sort((a, b) => ((b.totalPts / Math.max(10, b.it.hand / 10000)) - (a.totalPts / Math.max(10, a.it.hand / 10000))))[0];
battleScoreboardHtml = `<div class="mb-4 p-3.5 rounded-xl bg-emerald-50/70 border-2 border-emerald-400 space-y-2.5 text-xs">
<div class="flex flex-wrap items-center justify-between gap-2">
<div class="font-bold text-sm text-emerald-950">Табло турнира: автоматическая битва выбранных мониторов по 12 инженерным метрикам</div>
<span class="bg-emerald-600 text-white font-bold px-2.5 py-0.5 rounded">Абсолютный лидер по очкам: ${overallWin.it.brand} ${overallWin.it.model} (${overallWin.totalPts} из 12 побед)</span>
</div>
<div class="grid grid-cols-2 md:grid-cols-4 gap-2">
${scores.map(s => `<div class="bg-white p-2.5 rounded-lg border ${s === overallWin ? 'border-2 border-emerald-500' : 'border-slate-200'} flex items-center justify-between gap-2">
<div>
<div class="font-bold text-slate-900">${s.it.model}</div>
<div class="text-[10px] text-slate-500">${Number(s.it.hand) > 0 ? s.it.hand.toLocaleString("ru-RU") + " ₽" : "Уточняется"} • ${s.it.tier.split(" ")[0]}</div>
</div>
<div class="text-sm font-extrabold text-emerald-700 whitespace-nowrap">${s.totalPts} / 12 </div>
</div>`).join("")}
</div>
<div class="grid grid-cols-1 md:grid-cols-3 gap-2 text-[11px] pt-1">
<div class="bg-white p-2 rounded-lg border border-emerald-200"><strong>Лучший для Киберспорта (Гц / GtG / Лаг):</strong> <strong>${espWin.it.brand} ${espWin.it.model}</strong> (сквозной лаг ${espWin.lat} мс, MPRT ${espWin.mprt} мс)</div>
<div class="bg-white p-2 rounded-lg border border-emerald-200"><strong>Лучший для HDR и Кино (Зоны / Свет):</strong> <strong>${hdrWin.it.brand} ${hdrWin.it.model}</strong> (анти-блуминг ${hdrWin.halo}/100, пик ${hdrWin.it.hdr} нит)</div>
<div class="bg-white p-2 rounded-lg border border-emerald-200"><strong>Лучший баланс «Цена / Очки»:</strong> <strong>${valWin.it.brand} ${valWin.it.model}</strong> (${valWin.it.hand.toLocaleString("ru-RU")} ₽ на руки)</div>
</div>
</div>`;
}
let multiRadarHtml = "";
if (geoItems.length >= 2) {
const cx = 135, cy = 92, maxR = 64;
const g50 = getRadarPolygonPoints([50, 50, 50, 50, 50, 50], cx, cy, maxR);
const g75 = getRadarPolygonPoints([75, 75, 75, 75, 75, 75], cx, cy, maxR);
const g100 = getRadarPolygonPoints([100, 100, 100, 100, 100, 100], cx, cy, maxR);
const axisLabels = [
[135, 16, "middle", "Киберспорт"],
[208, 54, "start", "HDR и Контраст"],
[208, 134, "start", "Цвет и Mac"],
[135, 174, "middle", "Комфорт глаз"],
[62, 134, "end", "Порты и Док"],
[62, 54, "end", "Ресурс и Выгода"],
];
const radItems = geoItems.map(g => ({ ...g, rad: computeSixAxisRadarScores(g.it) }));
multiRadarHtml = `<div class="mb-4 p-3.5 rounded-xl bg-slate-50 border border-slate-200 space-y-2 text-xs">
<div class="font-bold text-slate-900">Наложение 6-осевых радарных профилей сравниваемых мониторов («Паутина характеристик»):</div>
<div class="grid grid-cols-1 lg:grid-cols-2 gap-3 items-center">
<div class="bg-white p-3 rounded-lg border border-slate-200 flex items-center justify-center">
<svg viewBox="0 0 270 185" class="max-h-52 w-full overflow-visible">
<polygon points="${g100}" fill="none" stroke="#94a3b8" stroke-width="1" stroke-dasharray="2,2"/>
<polygon points="${g75}" fill="none" stroke="#cbd5e1" stroke-width="0.8"/>
<polygon points="${g50}" fill="none" stroke="#cbd5e1" stroke-width="0.8"/>
${radItems.map(ri => {
const pts = getRadarPolygonPoints(ri.rad.axes.map(a => a.val), cx, cy, maxR);
return `<polygon points="${pts}" fill="${ri.col}" fill-opacity="0.16" stroke="${ri.col}" stroke-width="2.4"/>`;
}).join("")}
${axisLabels.map(([lx, ly, anc, txt]) => `<text x="${lx}" y="${ly}" font-size="9" font-weight="700" fill="currentColor" text-anchor="${anc}">${txt}</text>`).join("")}
</svg>
</div>
<div class="space-y-1.5">
${radItems.map(ri => `<div class="p-2 rounded-lg bg-white border border-slate-200 flex flex-wrap items-center justify-between gap-2">
<div class="flex items-center gap-2">
<span class="inline-block w-3 h-3 rounded-sm" style="background-color: ${ri.col};"></span>
<strong>${ri.it.model}</strong>
</div>
<div class="text-[11px] text-slate-700">
Средний балл: <strong>${ri.rad.avgScore}/100</strong> (${ri.rad.axes.map(a => `${a.label.split(" ")[0]}${a.val}`).join(" • ")})
</div>
</div>`).join("")}
</div>
</div>
</div>`;
}
const rawFields = isLiteMode ? [
["Итоговая оценка (Тир-грейд)", r => `<strong>${r.tier}</strong>`],
["Для каких задач подходит", r => r.use],
["Диагональ, Разрешение и Чёткость", r => `<strong>${r.diag}" (${r.aspect || "16:9"}) • ${r.res}</strong>`],
["Частота обновления и Отклик в играх", r => `<strong>${r.hz} Гц</strong> • Реальный отклик: <strong>${r.gtg80} мс</strong>`],
["Тип матрицы и Покрытие экрана", r => `<strong>${r.ptype}</strong> • ${r.coat}`],
["Яркость (Днём SDR и Пик HDR)", r => `SDR: <strong>до ${r.sdr_max} нит</strong> • Пик HDR: <strong>${r.hdr} нит</strong> (${r.zones > 0 && r.zones < 100000 ? r.zones + " зон Mini-LED" : (r.zones >= 100000 ? "Попиксельный OLED" : "Без зон FALD")})`],
["Контрастность и Глубина чёрного", r => `<strong>${r.cr >= 100000 ? "∞:1 (Абсолютный чёрный OLED)" : r.cr + ":1"}</strong>`],
["Цветовой охват (sRGB / DCI-P3)", r => `<strong>${r.srgb}% sRGB / ${r.dci}% DCI-P3</strong>`],
["Защита глаз (Мерцание ШИМ и Синий свет)", r => { const ey = computeEyeSafeScore(r); return `<strong>${ey.score}/100</strong> (${r.bit_pwm.split("|")[1] || "DC-Dimming без ШИМ"})`; }],
["Порты, Ноутбук (USB-C) и Консоли (PS5 / Xbox)", r => `${r.ports}`],
["Встроенные динамики и Подставка", r => `${r.spk} • ${r.ergo.split("|")[0]}`],
["Совместимость с вашей видеокартой", r => { const gv = computeGpuAndCableVerdict(r); return `<span class="px-1.5 py-0.5 rounded border font-semibold ${gv.badgeCls}">${gv.verdict}</span>`; }],
["Итоговая цена «на руки» и Магазины РФ", r => `<strong>${formatCurrencyAmount(r.hand, r.usd, r.cny)}</strong><div class="mt-1">${renderStoreBadges(r.stores, r.brand, r.model)}</div>`]
] : proFields;
const diffOnly = (document.getElementById("chkCompareDiffOnly") || {}).checked || false;
const stripTags = s => String(s || "").replace(/<[^>]*>/g, "").replace(/\s+/g, " ").trim();
const filteredFields = rawFields.filter(([label, fn]) => {
if (!diffOnly || items.length < 2) return true;
const vals = items.map(it => stripTags(fn(it)));
return new Set(vals).size > 1;
});
const diffStatEl = document.getElementById("lblCompareDiffStat");
if (diffStatEl) {
diffStatEl.textContent = diffOnly && items.length >= 2
? `показано ${filteredFields.length} из ${rawFields.length} отличающихся`
: `все ${rawFields.length} строк`;
}
let compareAdvisorHtml = "";
if (!isLiteMode && items.length >= 1 && items.length < 4) {
const refM = baseItem || items[0];
const refHand = refM.hand || refM.rub || 30000;
const cheaperCand = DB.catalog
.filter(x => !compareIds.has(x.id) && x.cat === refM.cat && (x.hand || x.rub) <= refHand * 0.88 && (x.hand || x.rub) >= refHand * 0.55 && (x.tier.startsWith("S") || x.tier.startsWith("A")))
.sort((a, b) => (a.gtg80 - b.gtg80) || ((a.hand || a.rub) - (b.hand || b.rub)))[0];
const stepUpCand = DB.catalog
.filter(x => !compareIds.has(x.id) && x.cat === refM.cat && (x.hand || x.rub) >= refHand * 1.08 && (x.hand || x.rub) <= refHand * 1.35 && x.tier.startsWith("S"))
.sort((a, b) => (b.hdr - a.hdr) || (b.max_hz - a.max_hz))[0];
if (cheaperCand || stepUpCand) {
compareAdvisorHtml = `<div class="mb-4 p-3 rounded-xl bg-teal-50/70 border border-teal-300 flex flex-wrap items-center justify-between gap-2 text-xs">
<div class="font-bold text-teal-950">Советник сравнения (Альтернативы ±20% к «${refM.model}» для добавления ${items.length + 1}-м кандидатом):</div>
<div class="flex flex-wrap gap-2">
${cheaperCand ? `<button type="button" data-add-cmp-cand="${cheaperCand.id}" class="btn-add-cmp-cand bg-emerald-600 hover:bg-emerald-500 text-white font-bold px-2.5 py-1 rounded-lg transition">Дешевле: ${cheaperCand.model} (${(cheaperCand.hand || cheaperCand.rub).toLocaleString("ru-RU")} ₽ • ${cheaperCand.hz} Гц)</button>` : ""}
${stepUpCand ? `<button type="button" data-add-cmp-cand="${stepUpCand.id}" class="btn-add-cmp-cand bg-indigo-600 hover:bg-indigo-500 text-white font-bold px-2.5 py-1 rounded-lg transition">Шаг вверх: ${stepUpCand.model} (${(stepUpCand.hand || stepUpCand.rub).toLocaleString("ru-RU")} ₽ • ${stepUpCand.ptype.split("(")[0]})</button>` : ""}
</div>
</div>`;
}
}
const cmpExportToolbarHtml = `<div class="mb-3 p-2.5 rounded-xl bg-slate-100 border border-slate-300 flex flex-wrap items-center justify-between gap-2 text-xs">
<div class="font-bold text-slate-800">Экспорт и сохранение вашей сравнительной таблицы (${items.length} мон.):</div>
<div class="flex flex-wrap items-center gap-2">
<button type="button" id="btnRandomSTierBattle" class="bg-emerald-600 hover:bg-emerald-500 text-white font-bold px-3 py-1 rounded-lg transition shadow-sm" title="Загрузить в таблицу сравнения случайную пару топовых мониторов S-тира одного класса">Случайная битва 2 флагманов</button>
<button type="button" id="btnExportCompareHtml" class="bg-indigo-600 hover:bg-indigo-500 text-white font-bold px-3 py-1 rounded-lg transition shadow-sm">Скачать сравнение (.HTML)</button>
<button type="button" id="btnCopyCompareMarkdown" class="bg-slate-800 hover:bg-slate-700 text-amber-300 font-bold px-3 py-1 rounded-lg transition shadow-sm">Скопировать таблицу (Markdown для форумов / Telegram)</button>
</div>
</div>`;
const eightDiscHtml = cmpExportToolbarHtml + buildEightDisciplineScoreboardHtml(items);
const verdictHtml = (items.length >= 2 && typeof buildCompareVerdictHtml === "function") ? buildCompareVerdictHtml(items) : "";
box.innerHTML = singleSuggestHtml + verdictHtml + eightDiscHtml + (isLiteMode ? sizeSimHtml : (battleScoreboardHtml + compareAdvisorHtml + multiRadarHtml + sizeSimHtml + multiMonSetupHtml)) + `<table class="w-full border-collapse text-xs">
<thead>
<tr class="bg-slate-800 text-white">
<th class="p-2.5 w-48">Параметр</th>
${items.map(it => `<th class="p-2.5 space-y-1">
<button type="button" data-open-mdl-id="${it.id}" class="text-amber-300 hover:underline font-extrabold text-left block">${it.brand} ${it.model} </button>
<button type="button" data-pin-base-id="${it.id}" class="btn-pin-cmp-base px-2 py-0.5 rounded text-[10px] font-bold transition ${(baseItem && baseItem.id === it.id) ? 'bg-amber-400 text-slate-950' : 'bg-slate-700 hover:bg-slate-600 text-slate-200'}">${(baseItem && baseItem.id === it.id) ? 'База (100%)' : 'Сделать базой'}</button>
</th>`).join("")}
</tr>
</thead>
<tbody class="divide-y divide-slate-200">
${filteredFields.map(([label, fn]) => {
const renderedCells = items.map(it => fn(it));
const isRowDiff = items.length >= 2 && new Set(renderedCells.map(stripTags)).size > 1;
const winIds = computeRowWinnerIds(label, items);
const rowCls = diffOnly && isRowDiff ? "bg-amber-50/40 hover:bg-amber-50/80" : "hover:bg-slate-50";
return `<tr class="${rowCls}">
<td class="p-2.5 font-bold bg-slate-50 text-slate-700">${label}${diffOnly && isRowDiff ? ' <span class="text-[10px] text-amber-700 font-extrabold">≠</span>' : ''}</td>
${renderedCells.map((cHtml, cIdx) => {
const isWin = winIds.has(items[cIdx].id);
const winBadge = isWin ? ' <span class="inline-block ml-1 bg-emerald-600 text-white text-[10px] font-extrabold px-1.5 py-0.5 rounded shadow-sm">Лучший</span>' : '';
return `<td class="p-2.5 align-top wrap-anywhere ${isWin ? 'bg-emerald-50/40 dark:bg-emerald-950/30' : ''}">${cHtml}${winBadge}</td>`;
}).join("")}
</tr>`;
}).join("")}
</tbody>
</table>`;
box.querySelectorAll(".btn-add-cmp-cand").forEach(btn => {
btn.addEventListener("click", () => {
const cid = Number(btn.dataset.addCmpCand);
if (cid && compareIds.size < 4) {
compareIds.add(cid);
updateCompareBadge();
renderCompare();
renderCatalog();
}
});
});
const btnRndBattle = box.querySelector("#btnRandomSTierBattle");
if (btnRndBattle) btnRndBattle.addEventListener("click", launchRandomSTierBattle);
const btnExpHtml = box.querySelector("#btnExportCompareHtml");
if (btnExpHtml) btnExpHtml.addEventListener("click", exportComparisonTableHtml);
const btnCopyMd = box.querySelector("#btnCopyCompareMarkdown");
if (btnCopyMd) btnCopyMd.addEventListener("click", copyComparisonTableMarkdown);
box.querySelectorAll(".btn-pin-cmp-base").forEach(btn => {
btn.addEventListener("click", () => {
currentCompareBaselineId = Number(btn.dataset.pinBaseId);
renderCompare();
});
});
box.querySelectorAll("[data-open-mdl-id]").forEach(btn => {
btn.addEventListener("click", () => openModelModal(Number(btn.dataset.openMdlId)));
});
}
function renderMarket() {
const budgetBox = document.getElementById("divBudgetTopMatrix");
if (budgetBox) {
const brackets = [
{ title: "1. До 15 000 ₽ (Бюджетный вход FHD 180–200 Гц)", min: 0, max: 15000 },
{ title: "2. 15 000 – 25 000 ₽ (Народный QHD 180–240 Гц и FHD 240–300 Гц)", min: 15001, max: 25000 },
{ title: "3. 25 000 – 35 000 ₽ (Доступный Mini-LED QHD и скоростной 2K 240–320 Гц)", min: 25001, max: 35000 },
{ title: "4. 35 000 – 50 000 ₽ (Золотой стандарт Mini-LED 1152 зоны 2K/4K)", min: 35001, max: 50000 },
{ title: "5. 50 000 – 75 000 ₽ (Премиум QD-OLED / WOLED 240–360 Гц и 4K Mini-LED)", min: 50001, max: 75000 },
{ title: "6. 75 000 – 100 000 ₽ (Флагманский 4K 240 Гц OLED / 2K 480 Гц / 34″ OLED)", min: 75001, max: 100000 },
{ title: "7. 100 000 – 140 000 ₽ (Ультимативный Dual-Mode 4K 240/480 Гц и Pro Mini-LED)", min: 100001, max: 140000 },
{ title: "8. Свыше 140 000 ₽ (Референсные 32–49″ и 540–720 Гц Tandem OLED флагманы)", min: 140001, max: 9999999 },
];
const cardsHtml = brackets.map(b => {
const cands = DB.catalog
.filter(r => r.hand >= b.min && r.hand <= b.max && !r.tier.startsWith("E"))
.sort((x, y) => {
const tx = tierRankValue(x.tier), ty = tierRankValue(y.tier);
if (tx !== ty) return tx - ty;
const jx = String(x.rev_auth || "").includes("Джун") ? 0 : 1;
const jy = String(y.rev_auth || "").includes("Джун") ? 0 : 1;
if (jx !== jy) return jx - jy;
return (y.zones - x.zones) || (y.max_hz - x.max_hz);
})
.slice(0, 3);
return `<div class="bg-white border border-slate-200 rounded-xl p-3 shadow-sm space-y-1.5 flex flex-col justify-between">
<div class="space-y-1.5">
<div class="flex items-center justify-between gap-1 border-b border-slate-100 pb-1">
<div class="font-bold text-indigo-950 text-xs">${b.title}</div>
${cands.length >= 2 ? `<button type="button" data-bgt-ids="${cands.map(c => c.id).join(',')}" class="btn-compare-budget-top3 bg-indigo-600 hover:bg-indigo-500 text-white font-bold px-2 py-0.5 rounded text-[10px] whitespace-nowrap transition" title="Загрузить все 3 модели этого бюджета в таблицу сравнения в лоб">Сравнить топ-3</button>` : ""}
</div>
${cands.map((c, idx) => `<div class="flex items-center justify-between gap-2 text-[11px] py-0.5">
<div>
<span class="font-bold text-amber-600">#${idx + 1}</span>
<button type="button" data-bgt-mdl="${c.id}" class="bgt-open-mdl font-bold text-blue-700 hover:underline text-left">${c.brand} ${c.model}</button>
<span class="text-slate-500 text-[10px]">(${c.diag}″ ${c.res} ${c.hz}Гц • ${c.tier.split(" ")[0]})</span>
</div>
<div class="font-extrabold text-emerald-800 whitespace-nowrap">${c.hand.toLocaleString("ru-RU")} ₽</div>
</div>`).join("")}
</div>
</div>`;
}).join("");
budgetBox.innerHTML = `<div class="bg-indigo-50/70 border-2 border-indigo-300 rounded-2xl p-3.5 space-y-2.5 text-xs">
<div class="flex flex-wrap items-center justify-between gap-2">
<div class="font-bold text-sm text-indigo-950">Автоматический рейтинг «Топ-3 лучших монитора в 8 ценовых бюджетах РФ (на руки с пошлиной)»</div>
<div class="text-[11px] text-slate-600">Пересчитывается динамически при изменении курсов валют и цен (клик по модели открывает карточку)</div>
</div>
<div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-2.5">${cardsHtml}</div>
</div>`;
budgetBox.querySelectorAll(".bgt-open-mdl").forEach(btn => {
btn.addEventListener("click", () => openModelModal(Number(btn.dataset.bgtMdl)));
});
budgetBox.querySelectorAll(".btn-compare-budget-top3").forEach(btn => {
btn.addEventListener("click", () => {
const ids = String(btn.dataset.bgtIds || "").split(",").map(Number).filter(Boolean);
if (!ids.length) return;
compareIds.clear();
ids.slice(0, 4).forEach(id => compareIds.add(id));
updateCompareBadge();
switchTab("compare");
showToast(`Топ-${compareIds.size} лучших монитора выбранного бюджета загружены в сравнение!`);
});
});
}
const tbody = document.getElementById("tblMarketBody");
tbody.innerHTML = DB.market_rf.map(m => {
const dutyHtml = m.duty > 0
? `<div class="text-[11px] font-semibold text-amber-900 bg-amber-50 border border-amber-200 px-1.5 py-0.5 rounded mt-1">
+${m.duty.toLocaleString("ru-RU")} ₽ пошлина → <strong>${m.hand.toLocaleString("ru-RU")} ₽ на руки</strong>
</div>`
: `<div class="text-[10px] text-emerald-800 mt-0.5">${Number(m.hand) > 0 ? `Пошлина 0 ₽ (${m.hand.toLocaleString("ru-RU")} ₽ на руки)` : "Цена уточняется"}</div>`;
return `<tr class="hover:bg-slate-50 align-top">
<td class="p-2.5 font-bold">${m.idx}</td>
<td class="p-2.5 font-semibold text-slate-700">${m.seg}</td>
<td class="p-2.5 font-bold text-slate-900">${(() => {
const cid = resolveCatalogModelId(m.model, m.cat_id);
return cid ? `<button type="button" data-open-mdl-id="${cid}" data-mkt-mdl="${cid}" class="mkt-open-mdl text-blue-700 hover:underline text-left font-bold">${m.model}</button>` : m.model;
})()}</td>
<td class="p-2.5">${m.diag} • <strong>${m.hz}</strong></td>
<td class="p-2.5"><div><strong>${m.ptype}</strong></div><div class="text-slate-500 text-[11px]">${m.panel}</div></td>
<td class="p-2.5">${m.spk.startsWith("Да:") ? '<span class="text-emerald-800 font-semibold">' + m.spk + '</span>' : '<span class="text-slate-400">' + m.spk + '</span>'}</td>
<td class="p-2.5 whitespace-nowrap">
<div class="font-bold text-slate-900">${m.rub.toLocaleString("ru-RU")} ₽</div>
${dutyHtml}
</td>
<td class="p-2.5 text-slate-700">${m.comm}</td>
<td class="p-2.5">${renderStoreBadges(m.stores, m.brand, m.model)}</td>
</tr>`;
}).join("");
tbody.querySelectorAll(".mkt-open-mdl").forEach(btn => {
btn.addEventListener("click", () => openModelModal(Number(btn.dataset.mktMdl)));
});
document.getElementById("divExcludedMarket").innerHTML = DB.excluded_market.map(ex => {
const cid = resolveCatalogModelId(ex.model, ex.cat_id);
const nameBtn = cid
? `<button type="button" data-open-mdl-id="${cid}" class="font-bold text-blue-700 hover:underline text-left">${ex.idx}. ${ex.model}</button>`
: `<span class="font-bold text-slate-900">${ex.idx}. ${ex.model}</span>`;
return `
<div class="ex-card bg-white p-3 rounded-lg border border-slate-300 text-slate-900 shadow-sm flex flex-wrap items-center gap-2">
${nameBtn}
<span class="ex-badge bg-red-100 text-red-900 border border-red-300 font-bold px-2 py-0.5 rounded text-[11px]">${ex.price_lbl}</span>
<span class="text-slate-800 font-medium">— ${ex.reason}</span>
</div>`;
}).join("");
}
function renderFlagships() {
const flgBar = document.getElementById("divFlagshipsFilterBar");
const filteredFlagships = DB.flagships.filter(f => matchFlagshipClassFilter(f, activeFlagshipClassFilter));
if (flgBar) {
const classes = [
{ key: "all", label: `Все флагманы (${DB.flagships.length})` },
{ key: "oled_gen45", label: `OLED Gen 4/5 Tandem & RGB-Stripe (${DB.flagships.filter(f => matchFlagshipClassFilter(f, "oled_gen45")).length})` },
{ key: "miniled_pro", label: `Mini-LED 2304–9216 зон (${DB.flagships.filter(f => matchFlagshipClassFilter(f, "miniled_pro")).length})` },
{ key: "ultrawide_5k", label: `Ультраширокие 34″–57″ и 5K/8K (${DB.flagships.filter(f => matchFlagshipClassFilter(f, "ultrawide_5k")).length})` }
];
flgBar.innerHTML = `<div class="bg-white dark:bg-slate-900 border border-indigo-200 dark:border-slate-700 rounded-xl p-3 shadow-sm flex flex-wrap items-center justify-between gap-2 text-xs">
<div class="flex flex-wrap items-center gap-1.5">
<span class="font-extrabold text-indigo-950 dark:text-indigo-300 mr-1">Фильтр класса флагманов:</span>
${classes.map(c => `<button type="button" data-flg-cls="${c.key}" class="btn-flg-cls-filter px-2.5 py-1 rounded-lg font-bold transition ${activeFlagshipClassFilter === c.key ? 'bg-indigo-600 text-white shadow' : 'bg-slate-100 hover:bg-indigo-50 dark:bg-slate-800 text-slate-800 dark:text-slate-200 border border-slate-300 dark:border-slate-600'}">${c.label}</button>`).join("")}
</div>
<button type="button" id="btnCompareTop4Flagships" class="bg-emerald-600 hover:bg-emerald-500 text-white font-extrabold px-3 py-1.5 rounded-lg shadow transition">Сравнить топ-4 показанных флагмана в лоб</button>
</div>`;
flgBar.querySelectorAll(".btn-flg-cls-filter").forEach(btn => {
btn.addEventListener("click", () => {
activeFlagshipClassFilter = btn.dataset.flgCls;
renderFlagships();
});
});
const btnCmpFlg = document.getElementById("btnCompareTop4Flagships");
if (btnCmpFlg) {
btnCmpFlg.addEventListener("click", () => {
const cids = filteredFlagships.map(f => resolveCatalogModelId(f.model, f.cat_id)).filter(Boolean).slice(0, 4);
if (!cids.length) return;
compareIds.clear();
cids.forEach(id => compareIds.add(id));
updateCompareBadge();
switchTab("compare");
showToast(`Загружено ${compareIds.size} флагмана в таблицу сравнения!`);
});
}
}
const tbody = document.getElementById("tblFlagshipsBody");
tbody.innerHTML = filteredFlagships.map(f => {
const revHtml = f.rev_url
? `<a href="${f.rev_url}" target="_blank" rel="noopener" class="text-blue-600 hover:underline font-semibold block mt-1" title="Открыть обзор: ${f.rev_auth || "Тест"}">Обзор: ${String(f.rev_auth || "Тест").replace(/^Сайт:\s*/i, "")}</a>`
: "";
const cid = resolveCatalogModelId(f.model, f.cat_id);
const mdlHtml = cid
? `<button type="button" data-open-mdl-id="${cid}" data-flg-mdl="${cid}" class="flg-open-mdl text-blue-700 hover:underline text-left font-bold">${f.model}</button>`
: f.model;
return `<tr class="hover:bg-slate-50 align-top">
<td class="p-2.5 font-bold">${f.idx}</td>
<td class="p-2.5 font-semibold text-indigo-900">${f.cls}</td>
<td class="p-2.5 font-bold text-slate-900">${mdlHtml}</td>
<td class="p-2.5 bg-emerald-50 text-emerald-950 font-medium">${f.feat}</td>
<td class="p-2.5"><div><strong>${f.res_hz}</strong></div><div class="text-slate-500 text-[11px]">${f.coat}</div></td>
<td class="p-2.5 font-bold text-amber-900">${f.hdr_win}</td>
<td class="p-2.5">${f.spk.startsWith("Да:") ? '<span class="text-emerald-800 font-semibold">' + f.spk + '</span>' : '<span class="text-slate-400">' + f.spk + '</span>'}</td>
<td class="p-2.5">
<div class="font-bold whitespace-nowrap mb-1">${f.rub.toLocaleString("ru-RU")} ₽ ($${f.usd})</div>
<div>${renderStoreBadges(f.stores, f.brand, f.model)}</div>
${revHtml}
</td>
</tr>`;
}).join("");
tbody.querySelectorAll(".flg-open-mdl").forEach(btn => {
btn.addEventListener("click", () => openModelModal(Number(btn.dataset.flgMdl)));
});
const exFlgBox = document.getElementById("divExcludedFlagships");
if (exFlgBox && DB.excluded_flagships) {
exFlgBox.innerHTML = DB.excluded_flagships.map(ex => {
const cid = resolveCatalogModelId(ex.model, ex.cat_id);
const nameBtn = cid
? `<button type="button" data-open-mdl-id="${cid}" class="font-bold text-blue-700 hover:underline text-left">${ex.idx}. ${ex.model}</button>`
: `<span class="font-bold text-slate-900">${ex.idx}. ${ex.model}</span>`;
return `
<div class="ex-card bg-white p-3 rounded-lg border border-slate-300 text-slate-900 shadow-sm flex flex-wrap items-center gap-2">
${nameBtn}
<span class="ex-badge bg-red-100 text-red-900 border border-red-300 font-bold px-2 py-0.5 rounded text-[11px]">${ex.price_lbl}</span>
<span class="text-slate-800 font-medium">— ${ex.reason}</span>
</div>`;
}).join("");
}
}
function renderReferenceSheets() {
renderPanelGenerationsDirectory();
renderOemAndYearAnalyticsDashboard();
renderVisualOledMiniledInfographic();
document.getElementById("tblPanelDbBody").innerHTML = DB.ref_sheets.panel_db.map(p => {
const cleanTok = String(p.code || "").split("/")[0].split("(")[0].trim();
const cnt = DB.catalog.filter(r => (String(r.pmodel || "") + " " + String(r.ptype || "")).toLowerCase().includes(cleanTok.toLowerCase())).length;
return `<tr class="hover:bg-slate-50 align-top">
<td class="p-2.5">
<div class="font-bold text-blue-900">${p.code}</div>
<button type="button" data-jump-panel-q="${cleanTok.replace(/"/g, '&quot;')}" class="btn-jump-panel-code mt-1 bg-blue-600 hover:bg-blue-500 text-white text-[10px] font-bold px-2 py-0.5 rounded shadow-sm transition whitespace-nowrap">В базе (${cnt})</button>
</td>
<td class="p-2.5 font-semibold">${p.maker}</td>
<td class="p-2.5">${p.res_hz}</td>
<td class="p-2.5">${p.cr_feat}</td>
<td class="p-2.5 font-bold text-teal-800">${p.gtg} мс</td>
<td class="p-2.5 font-bold whitespace-nowrap">${p.price_range}</td>
<td class="p-2.5 font-medium text-slate-800">${linkifyMonitorListText(p.models)}</td>
<td class="p-2.5">
<div class="font-semibold text-emerald-900">${p.verdict}</div>
<div class="text-slate-500 text-[11px] mt-1">${p.spec}</div>
</td>
</tr>`;
}).join("");
document.querySelectorAll(".btn-jump-panel-code").forEach(btn => {
btn.addEventListener("click", () => jumpToCatalogWithQuery(btn.dataset.jumpPanelQ, `матрица ${btn.dataset.jumpPanelQ}`));
});
document.getElementById("tblOemMapBody").innerHTML = DB.ref_sheets.oem_map.map(o => {
const facTok = String(o.factory || "").split("(")[0].split("/")[0].trim();
const cnt = DB.catalog.filter(r => (String(r.oem || "") + " " + String(r.brand || "")).toLowerCase().includes(facTok.toLowerCase())).length;
return `<tr class="hover:bg-slate-50 align-top">
<td class="p-2.5 bg-indigo-50/60">
<div class="font-bold text-indigo-950">${o.factory}</div>
<button type="button" data-jump-oem-q="${facTok.replace(/"/g, '&quot;')}" class="btn-jump-oem-factory mt-1 bg-indigo-600 hover:bg-indigo-500 text-white text-[10px] font-bold px-2 py-0.5 rounded shadow-sm transition whitespace-nowrap">Модели завода (${cnt})</button>
</td>
<td class="p-2.5">${o.spec}</td>
<td class="p-2.5 font-medium">${o.brands}</td>
<td class="p-2.5 font-bold text-slate-900">${linkifyMonitorListText(o.clones)}</td>
<td class="p-2.5 text-slate-700">${o.srv}</td>
</tr>`;
}).join("");
document.querySelectorAll(".btn-jump-oem-factory").forEach(btn => {
btn.addEventListener("click", () => jumpToCatalogWithQuery(btn.dataset.jumpOemQ, `OEM-платформа ${btn.dataset.jumpOemQ}`));
});
const revPairs = DB.catalog.filter(r => r.is_rev_pair);
document.getElementById("tblRevisionsBody").innerHTML = revPairs.map(r => `<tr class="hover:bg-slate-50 align-top">
<td class="p-2.5">
<button data-rev-id="${r.id}" class="rev-open-btn font-bold text-blue-700 hover:underline text-left block">${r.model}</button>
<div class="text-slate-500 text-[11px]">${r.brand} • ${r.reg}</div>
<button type="button" data-cmp-rev-id="${r.id}" class="btn-compare-rev-pair mt-1 bg-indigo-50 hover:bg-indigo-100 text-indigo-900 border border-indigo-300 text-[10px] font-bold px-2 py-0.5 rounded transition">Сравнить ревизии в лоб</button>
</td>
<td class="p-2.5 font-bold">${r.tier} (${r.year} г.)</td>
<td class="p-2.5">${r.diag}" • ${r.res}<div class="font-bold text-indigo-700">${r.hz} Гц</div></td>
<td class="p-2.5 font-bold text-slate-900">${r.pmodel}<div class="text-slate-500 font-normal text-[11px]">${r.ptype}</div></td>
<td class="p-2.5">GtG 80%: <strong>${r.gtg80} мс</strong><div>Контраст: <strong>${r.cr}:1</strong></div></td>
<td class="p-2.5 text-slate-700">${r.comm}</td>
<td class="p-2.5">
${renderPriceAndDutyHtml(r)}
<div>${renderStoreBadges(r.stores, r.brand, r.model)}</div>
</td>
</tr>`).join("");
document.querySelectorAll(".rev-open-btn").forEach(btn => {
btn.addEventListener("click", () => openModelModal(Number(btn.dataset.revId)));
});
document.querySelectorAll(".btn-compare-rev-pair").forEach(btn => {
btn.addEventListener("click", () => compareRevisionPairInTab3(Number(btn.dataset.cmpRevId)));
});
document.getElementById("tblRedFlagsBody").innerHTML = DB.ref_sheets.red_flags.map(rf => {
const cid = resolveCatalogModelId(rf.model, rf.cat_id);
const rfNameHtml = cid
? `<button type="button" data-open-mdl-id="${cid}" class="font-bold text-blue-700 hover:underline text-left">${rf.model}</button>`
: rf.model;
return `<tr class="hover:bg-rose-50/40 align-top">
<td class="p-2.5 font-bold text-rose-950">${rfNameHtml}</td>
<td class="p-2.5"><span class="bg-rose-100 text-rose-900 font-bold px-2 py-0.5 rounded">${rf.tier}</span></td>
<td class="p-2.5 font-medium">${rf.panel}</td>
<td class="p-2.5 text-slate-800">${rf.defect}</td>
<td class="p-2.5 font-semibold text-emerald-900 bg-emerald-50/50">${rf.alt}</td>
</tr>`;
}).join("");
const srvBrandQ = ((document.getElementById("fltServiceMenuBrand") || {}).value || "").trim().toLowerCase();
document.getElementById("tblServiceMenusBody").innerHTML = DB.ref_sheets.service_menus
.filter(s => !srvBrandQ || (String(s.brand || "") + " " + String(s.howto || "")).toLowerCase().includes(srvBrandQ))
.map(s => `<tr class="hover:bg-slate-50 align-top">
<td class="p-3 font-bold">${s.idx}</td>
<td class="p-3 font-bold text-blue-950 bg-blue-50/50">${s.brand}</td>
<td class="p-3 text-slate-800 leading-relaxed whitespace-pre-line wrap-anywhere">${s.howto} <a href="#fnPvzChecklist" class="text-blue-600 font-bold hover:underline" title="См. единую сноску чек-листа проверки в ПВЗ из 4 шагов под таблицей">*</a></td>
<td class="p-3 wrap-anywhere">${s.url ? `<a href="${s.url}" target="_blank" rel="noopener" class="text-blue-600 font-semibold hover:underline">${s.label}</a>` : `<span class="text-slate-500 font-medium">${s.label}</span>`}</td>
</tr>`).join("");
const byBrandMap = new Map();
DB.catalog.forEach(r => {
if (!byBrandMap.has(r.brand)) byBrandMap.set(r.brand, []);
byBrandMap.get(r.brand).push(r);
});
const dynamicBrandRows = Array.from(byBrandMap.entries())
.sort((a, b) => b[1].length - a[1].length)
.map(([brand, list], i) => {
const total = list.length;
const y2026 = list.filter(x => Number(x.year) === 2026).length;
const y2025 = list.filter(x => Number(x.year) === 2025).length;
const y2324 = total - y2026 - y2025;
const gold = list.filter(x => !String(x.tier || "").startsWith("E")).length;
const oled = list.filter(x => String(x.ptype || "").toUpperCase().includes("OLED")).length;
const mled = list.filter(x => String(x.ptype || "").toUpperCase().includes("MINI-LED")).length;
const ips = list.filter(x => String(x.ptype || "").toUpperCase().includes("IPS") && !String(x.ptype || "").toUpperCase().includes("MINI-LED")).length;
const va = list.filter(x => (String(x.ptype || "").toUpperCase().includes("VA") || String(x.ptype || "").toUpperCase().includes("HVA")) && !String(x.ptype || "").toUpperCase().includes("MINI-LED") && !String(x.ptype || "").toUpperCase().includes("AHVA")).length;
const gtg = Number((list.reduce((s, x) => s + (Number(x.gtg80) || 0), 0) / total).toFixed(2));
const avg_hz = Math.round(list.reduce((s, x) => s + (Number(x.max_hz) || 0), 0) / total);
const max_hz = Math.max(...list.map(x => Number(x.max_hz) || 0));
const avg_rub = Math.round(list.reduce((s, x) => s + (Number(x.rub) || 0), 0) / total);
return { idx: i + 1, brand, total, y2026, y2025, y2324, gold, oled, mled, ips, va, gtg, avg_hz, max_hz, avg_rub };
});
document.getElementById("tblBrandSummaryBody").innerHTML = dynamicBrandRows
.filter(b => !srvBrandQ || String(b.brand || "").toLowerCase().includes(srvBrandQ))
.map(b => `<tr class="hover:bg-slate-50">
<td class="p-2.5 font-bold">${b.idx}</td>
<td class="p-2.5 font-bold text-slate-900">${b.brand}</td>
<td class="p-2.5 font-bold text-blue-800">${b.total}</td>
<td class="p-2.5">${b.y2026}</td>
<td class="p-2.5">${b.y2025}</td>
<td class="p-2.5">${b.y2324}</td>
<td class="p-2.5 font-semibold text-emerald-800">${b.gold}</td>
<td class="p-2.5">${b.oled}</td>
<td class="p-2.5">${b.mled}</td>
<td class="p-2.5">${b.ips}</td>
<td class="p-2.5">${b.va}</td>
<td class="p-2.5 font-bold">${b.gtg} мс</td>
<td class="p-2.5">${b.avg_hz} / <strong>${b.max_hz} Гц</strong></td>
<td class="p-2.5 font-bold whitespace-nowrap">${b.avg_rub.toLocaleString("ru-RU")} ₽</td>
</tr>`).join("");
document.getElementById("tblGuidePart1").innerHTML = DB.ref_sheets.guide_part1.map(g => `<tr class="hover:bg-slate-50 align-top">
<td class="p-2.5 font-bold bg-sky-50 text-sky-950">${g.crit}</td>
<td class="p-2.5 bg-blue-50/30">${g.qdoled}</td>
<td class="p-2.5 bg-indigo-50/30">${g.woled}</td>
<td class="p-2.5 bg-amber-50/30">${g.miniled_ips}</td>
<td class="p-2.5 bg-amber-50/30">${g.miniled_va}</td>
<td class="p-2.5 bg-emerald-50/50">
<div class="font-semibold text-emerald-950">${g.verdict}</div>
<a href="${g.src_url}" target="_blank" rel="noopener" class="inline-block mt-1.5 text-blue-700 font-bold hover:underline">${g.src_lbl}</a>
</td>
</tr>`).join("");
document.getElementById("tblGuidePart2").innerHTML = DB.ref_sheets.guide_part2.map(g => `<tr class="hover:bg-slate-50 align-top">
<td class="p-2.5 font-bold ${g.gen.startsWith('WOLED') ? 'bg-indigo-50 text-indigo-950' : 'bg-blue-50 text-blue-950'}">${g.gen}</td>
<td class="p-2.5 font-semibold whitespace-nowrap">${g.years}</td>
<td class="p-2.5">${g.stack}</td>
<td class="p-2.5 font-semibold bg-amber-50/50">${g.lum}</td>
<td class="p-2.5">${g.coat}</td>
<td class="p-2.5">
<div class="font-medium text-slate-900">${g.models}</div>
<a href="${g.url}" target="_blank" rel="noopener" class="inline-block mt-1 text-blue-700 font-semibold hover:underline">Первоисточник TFTCentral / RTINGS</a>
</td>
</tr>`).join("");
document.getElementById("divGuidePart3").innerHTML = DB.ref_sheets.guide_part3.map(s => `
<div class="bg-white p-4 rounded-xl border border-slate-200 shadow-sm space-y-2">
<div class="flex flex-wrap items-center justify-between gap-2">
<span class="font-bold text-blue-950 text-sm">${s.scenario}</span>
<span class="bg-emerald-100 text-emerald-900 font-bold px-2.5 py-0.5 rounded">${s.pick}</span>
</div>
<p class="text-slate-700 whitespace-pre-line">${s.why}</p>
<div class="bg-slate-50 p-2.5 rounded-lg border border-slate-200 font-medium text-slate-900 whitespace-pre-line">${s.models}</div>
<a href="${s.url}" target="_blank" rel="noopener" class="inline-block text-blue-600 font-semibold hover:underline">Открыть первоисточник</a>
</div>
`).join("");
document.getElementById("divTestTools").innerHTML = DB.ref_sheets.test_tools.map(t => `
<div class="bg-white p-4 rounded-xl border border-slate-200 shadow-sm flex flex-col justify-between space-y-2.5">
<div class="space-y-2">
<div class="flex items-start justify-between gap-2">
<span class="font-bold text-sm text-slate-900">#${t.idx}. ${t.name}</span>
${t.idx <= 8 ? '<span class="bg-blue-100 text-blue-900 text-[10px] font-bold px-2 py-0.5 rounded whitespace-nowrap">Серия TestUFO #1–8</span>' : ''}
</div>
<div class="text-slate-700"><strong>Что проверяет:</strong> ${t.phys}</div>
<div class="bg-slate-50 p-2.5 rounded-lg border border-slate-200 text-slate-800 whitespace-pre-line"><strong>Методика:</strong>\n${t.how}</div>
</div>
<div class="pt-1">
<a href="${t.url}" target="_blank" rel="noopener" class="inline-block bg-blue-600 hover:bg-blue-500 text-white font-semibold px-3 py-1.5 rounded-lg transition">Открыть тест / утилиту</a>
</div>
</div>
`).join("");
}
function formatEncyclopediaExampleHtml(rawEx) {
if (!rawEx) return "";
return String(rawEx).replace(/(https?:\/\/[^\s|]+)/g, url => {
let shortLbl = url;
if (shortLbl.length > 56) {
shortLbl = shortLbl.slice(0, 52) + "...";
}
return `<a href="${url}" target="_blank" rel="noopener" class="text-blue-600 hover:underline font-semibold break-all">${shortLbl}</a>`;
});
}
function renderEncyclopedia() {
const q = (document.getElementById("fltEncSearch").value || "").trim().toLowerCase();
const items = DB.ref_sheets.encyclopedia.filter(a => !q || (a.topic + " " + a.body + " " + a.example).toLowerCase().includes(q));
document.getElementById("divEncyclopediaCards").innerHTML = items.map(a => `
<div class="bg-white p-4 rounded-xl border border-slate-200 shadow-sm space-y-2 overflow-hidden">
<div class="font-bold text-sm text-blue-950 wrap-anywhere">#${a.idx}. ${a.topic}</div>
<div class="text-slate-700 leading-relaxed whitespace-pre-line wrap-anywhere">${a.body}</div>
<div class="bg-amber-50 border border-amber-200 p-2.5 rounded-lg text-amber-950 text-[11px] font-medium wrap-anywhere">${formatEncyclopediaExampleHtml(a.example)}</div>
</div>
`).join("");
}
let _lastPicksSubTab = "market";
let _lastRefSubTab = "panels_oem";
function switchTab(tabName) {
let resolved = tabName || "catalog";
if (resolved === "picks") resolved = _lastPicksSubTab;
if (resolved === "reference") resolved = _lastRefSubTab;
if (resolved === "market" || resolved === "flagships") _lastPicksSubTab = resolved;
if (["panels_oem", "revisions", "brands_srv", "encyclopedia"].includes(resolved)) _lastRefSubTab = resolved;
currentTab = resolved;
const parentTab = (resolved === "market" || resolved === "flagships")
? "picks"
: (["panels_oem", "revisions", "brands_srv", "encyclopedia"].includes(resolved) ? "reference" : resolved);
document.querySelectorAll(".tab-btn").forEach(b => {
const isAct = b.dataset.tab === parentTab;
b.classList.toggle("active", isAct);
b.classList.toggle("bg-blue-600", isAct);
b.classList.toggle("text-white", isAct);
b.classList.toggle("text-slate-300", !isAct);
});
const subPicks = document.getElementById("divSubTabsPicks");
if (subPicks) {
subPicks.classList.toggle("hidden", parentTab !== "picks");
subPicks.querySelectorAll(".subtab-pill").forEach(p => p.classList.toggle("active", p.dataset.subtab === resolved));
}
const subRef = document.getElementById("divSubTabsRef");
if (subRef) {
subRef.classList.toggle("hidden", parentTab !== "reference");
subRef.querySelectorAll(".subtab-pill").forEach(p => p.classList.toggle("active", p.dataset.subtab === resolved));
}
const mapSec = {
catalog: "secCatalog",
finder: "secFinder",
compare: "secCompare",
market: "secMarket",
flagships: "secFlagships",
panels_oem: "secPanelsOem",
revisions: "secRevisions",
brands_srv: "secBrandsSrv",
encyclopedia: "secEncyclopedia",
guide: "secGuide",
tests: "secTests",
};
Object.entries(mapSec).forEach(([k, secId]) => {
const el = document.getElementById(secId);
if (el) el.classList.toggle("hidden", k !== resolved);
});
if (resolved === "catalog") renderCatalog();
if (resolved === "finder") renderFinder();
if (resolved === "compare") renderCompare();
ensureTabRendered(resolved);
try {
if (typeof window !== "undefined" && window.history && window.history.replaceState && window.location) {
const curHash = (window.location.hash || "").replace(/^#/, "");
const sp = new URLSearchParams(curHash);
if (resolved && resolved !== "catalog") sp.set("tab", resolved);
else sp.delete("tab");
const nextHash = sp.toString();
const nextUrl = nextHash ? ("#" + nextHash) : (window.location.pathname + window.location.search);
if (window.location.hash !== (nextHash ? "#" + nextHash : "")) {
window.history.replaceState(null, "", nextUrl);
}
}
} catch(e) {}
}
document.querySelectorAll(".subtab-pill").forEach(btn => {
btn.addEventListener("click", () => switchTab(btn.dataset.subtab));
});
const _lazyTabRendered = { market: false, flagships: false, reference: false, encyclopedia: false };
function ensureTabRendered(tabName) {
if (tabName === "market" && !_lazyTabRendered.market) { _lazyTabRendered.market = true; renderMarket(); }
if (tabName === "flagships" && !_lazyTabRendered.flagships) { _lazyTabRendered.flagships = true; renderFlagships(); }
if ((tabName === "panels_oem" || tabName === "revisions" || tabName === "brands_srv" || tabName === "tests") && !_lazyTabRendered.reference) {
_lazyTabRendered.reference = true;
renderReferenceSheets();
}
if (tabName === "encyclopedia" && !_lazyTabRendered.encyclopedia) { _lazyTabRendered.encyclopedia = true; renderEncyclopedia(); }
}
window.ensureTabRendered = ensureTabRendered;
document.querySelectorAll(".tab-btn").forEach(btn => {
btn.addEventListener("click", () => switchTab(btn.dataset.tab));
});
document.getElementById("btnGoCompare").addEventListener("click", () => switchTab("compare"));
document.getElementById("btnClearCompare").addEventListener("click", () => {
compareIds.clear();
updateCompareBadge();
renderCompare();
});
document.getElementById("fltSearch").addEventListener("input", () => { virtualRenderLimit = 60; renderCatalog(); });
document.getElementById("fltCatMaxHand").addEventListener("change", renderCatalog);
document.getElementById("chkCatOnlyRu").addEventListener("change", renderCatalog);
document.getElementById("chkCatNoTierE").addEventListener("change", renderCatalog);
document.getElementById("fndMaxBudget").addEventListener("change", renderFinder);
const fndLimEl = document.getElementById("fndLimitSel");
if (fndLimEl) fndLimEl.addEventListener("change", renderFinder);
document.getElementById("fndOnlyRu").addEventListener("change", renderFinder);
document.getElementById("fndNoTierE").addEventListener("change", renderFinder);
document.getElementById("fndOnlyStores").addEventListener("change", renderFinder);
document.getElementById("fltEncSearch").addEventListener("input", renderEncyclopedia);
document.getElementById("btnResetFilters").addEventListener("click", () => {
document.getElementById("fltSearch").value = "";
document.getElementById("selCatalogSort").value = "default";
document.getElementById("fltCatMaxHand").value = "500000";
["fltCatPanelGen", "fltCatDeskDepth", "fltCatPortCombo", "fltCatCoatingType", "fltCatEyeSpectrum", "fltCatPsuType", "fltCatHeightErgo", "fltCatAudioType", "fltCatGtgSpeed", "fltCatReviewSource", "fltCatStorePlatform", "fltCatUsbCPdWatt", "fltCatVesaMount", "fltCatPipPbpMode", "fltCatVideoBandwidth", "fltCatCurvatureType", "fltCatDimmingNight", "fltCatAspectRatio", "fltCatConsoleReady", "fltCatLocalDimmingTier", "fltCatArmWeightTier", "fltCatOsdControlType", "fltCatColorBitDepth", "fltCatEmitterType", "fltCatStandBaseShape", "fltCatBundledCable", "fltCatSimRigTier", "fltCatSmartAutonomous", "fltCatPortOrientation", "fltCatDirectLinkType", "fltCatWarrantyTier", "fltCatChassisColor", "fltCatOsdSoftware"].forEach(sid => {
const sel = document.getElementById(sid);
if (sel) sel.value = "all";
});
document.getElementById("chkCatOnlyRu").checked = false;
document.getElementById("chkCatNoTierE").checked = false;
["chkCatFavorites", "chkCatOnlyFav", "chkCatRetailPixelCheck", "chkCatOnlyBfiStrobe", "chkCatSilentFanless", "chkCatWideGamutPrint", "chkCatOnly2026", "chkCatBrightRoomAntiGlare", "chkCatExtremeHz360Plus", "chkCatBestBudget25k", "chkCatMacHidpiRetina", "chkCatHdr1000Plus", "chkCatWithNotes", "chkCatOnlyDjun", "chkCatEyeSafe", "chkCatCreator", "chkCatConsole", "chkCatWhiteBody", "chkCatFlatBase", "chkCatNoLottery", "chkCatCoding", "chkCatDirectStore", "chkCatNightDark", "chkCatDp21", "chkCatCompactPortable", "chkCatMacReady", "chkCatUltraEyeCare", "chkCatLinuxReady", "chkCatDp21Uhbr20", "chkCatDaisyChain", "chkCatGoodSpeakers", "chkCatTrue10BitOrSensor", "chkCatInternalPsu", "chkCatExternalPsuBrick", "chkCatWebcamMic", "chkCatNativeDualMode"].forEach(cid => {
const el = document.getElementById(cid);
if (el) el.checked = false;
});
activeHeaderCol = "";
activeDirectCompetitorBaseId = null;
activeScenarioPresetKey = "";
activeFormFactorKey = "";
document.querySelectorAll(".ms-container").forEach(box => {
const k = box.dataset.ms;
catalogMultiState[k].clear();
box.querySelectorAll(".ms-chk").forEach(c => { c.checked = false; });
const lbl = box.querySelector(".ms-label");
lbl.textContent = MS_CONFIG[k].defaultLabel;
lbl.classList.remove("font-bold", "text-blue-600");
});
renderCatalog();
});
document.getElementById("btnResetFinder").addEventListener("click", () => {
Object.values(finderState).forEach(s => s.clear());
document.querySelectorAll(".fnd-chk").forEach(c => { c.checked = false; });
document.getElementById("fndMaxBudget").value = "500000";
const fndGenEl = document.getElementById("fndPanelGen"); if (fndGenEl) fndGenEl.value = "all";
document.getElementById("fndOnlyRu").checked = false;
document.getElementById("fndNoTierE").checked = false;
document.getElementById("fndOnlyStores").checked = false;
document.querySelectorAll("[data-fnd-preset]").forEach(b => b.classList.remove("is-active"));
const exEl = document.getElementById("fndPresetExplain"); if (exEl) { exEl.classList.remove("is-visible"); exEl.innerHTML = ""; }
renderFinder();
});
const FINDER_PRESETS = {
esports: {
label: "Киберспорт 24–25″ 360+ Гц",
why: "Минимальный инпут-лаг, 300–720+ Гц и компактная диагональ 24–25″ (вся мини-карта в поле зрения без поворота головы).",
res: [], panel: [], diag: ["D24", "D25"], hz: ["HZ360", "HZ400"], tier: ["S", "A"],
budget: "500000", gen: "all", onlyRu: false, noTierE: true, onlyStores: false,
},
oled4k: {
label: "4K OLED (ПК / PS5 / Xbox)",
why: "Бесконечный контраст, мгновенный отклик 0.03 мс GtG и высокая плотность 4K (140–166 PPI) для игр и консолей.",
res: ["4K", "DUAL"], panel: ["QDOLED", "WOLED"], diag: ["D27", "D32"], hz: ["HZ165", "HZ240", "HZ360", "HZDUAL"], tier: ["S", "A"],
budget: "500000", gen: "all", onlyRu: false, noTierE: false, onlyStores: false,
},
code4k5k: {
label: "Текст и код 4K / 5K",
why: "Классическая RGB-полоса IPS (140–218 PPI) без цветной каймы шрифтов в Windows и macOS, идеально для текста и IDE.",
res: ["4K", "5K8K"], panel: ["IPS", "IPS_BLACK", "MINIIPS"], diag: ["D27", "D32"], hz: [], tier: ["S", "A", "B"],
budget: "500000", gen: "all", onlyRu: false, noTierE: false, onlyStores: false,
},
miniled30k: {
label: "Mini-LED до 35к",
why: "Честный HDR с локальным затемнением FALD и высокой яркостью без риска выгорания и переплаты за OLED.",
res: [], panel: ["MINIIPS", "MINIVA"], diag: [], hz: [], tier: ["S", "A", "B"],
budget: "35000", gen: "all", onlyRu: false, noTierE: false, onlyStores: false,
},
uw34: {
label: "Ультраширик 34″",
why: "Формат 21:9 (3440×1440) заменяет два монитора в таблицах/монтаже и расширяет обзор в играх.",
res: ["UW"], panel: [], diag: ["D34"], hz: ["HZ165", "HZ200", "HZ240", "HZ360"], tier: ["S", "A", "B"],
budget: "500000", gen: "all", onlyRu: false, noTierE: false, onlyStores: false,
},
qhd27: {
label: "27″ QHD 240+ Гц до 50к",
why: "Оптимальный баланс чёткости 1440p и высокой герцовки 240+ Гц до 50 000 ₽ на руки для игр и повседневных задач.",
res: ["2K"], panel: [], diag: ["D27"], hz: ["HZ240", "HZ360", "HZ400"], tier: ["S", "A"],
budget: "50000", gen: "all", onlyRu: false, noTierE: true, onlyStores: false,
},
};
function applyFinderPreset(presetKey) {
const p = FINDER_PRESETS[presetKey];
if (!p) return;
["res", "panel", "diag", "hz", "tier"].forEach(k => {
finderState[k].clear();
(p[k] || []).forEach(v => finderState[k].add(v));
});
document.querySelectorAll(".fnd-chk").forEach(c => {
c.checked = finderState[c.dataset.fndKey]?.has(c.value) || false;
});
const bEl = document.getElementById("fndMaxBudget"); if (bEl) bEl.value = p.budget || "500000";
const gEl = document.getElementById("fndPanelGen"); if (gEl) gEl.value = p.gen || "all";
const ruEl = document.getElementById("fndOnlyRu"); if (ruEl) ruEl.checked = !!p.onlyRu;
const eEl = document.getElementById("fndNoTierE"); if (eEl) eEl.checked = !!p.noTierE;
const sEl = document.getElementById("fndOnlyStores"); if (sEl) sEl.checked = !!p.onlyStores;
document.querySelectorAll("[data-fnd-preset]").forEach(b => b.classList.toggle("is-active", b.dataset.fndPreset === presetKey));
const exEl = document.getElementById("fndPresetExplain");
if (exEl) {
exEl.innerHTML = `<span><strong>${p.label}:</strong> ${p.why}</span>`;
exEl.classList.add("is-visible");
}
renderFinder();
}
window.applyFinderPreset = applyFinderPreset;
document.querySelectorAll("[data-fnd-preset]").forEach(btn => {
btn.addEventListener("click", () => applyFinderPreset(btn.dataset.fndPreset));
});
document.getElementById("btnExportJson").addEventListener("click", () => {
const blob = new Blob([JSON.stringify(DB, null, 2)], {type: "application/json"});
const a = document.createElement("a");
a.href = URL.createObjectURL(blob);
a.download = "monitor_full_database.json";
a.click();
});
document.getElementById("btnExportCsv").addEventListener("click", () => {
const cols = ["brand", "model", "reg", "tier", "use", "diag", "res", "hz", "ptype", "pmodel", "coat", "gtg80", "sdr_max", "hdr", "hdr_apl", "spk", "kvm", "h_mm", "rub", "duty", "hand", "usd"];
const lines = [cols.join(",")];
DB.catalog.forEach(r => {
lines.push(cols.map(c => `"${String(r[c] ?? "").replace(/"/g, '""')}"`).join(","));
});
const blob = new Blob(["\uFEFF" + lines.join("\n")], {type: "text/csv;charset=utf-8"});
const a = document.createElement("a");
a.href = URL.createObjectURL(blob);
a.download = "monitor_full_database_web_export.csv";
a.click();
});
function rebuildBrandFilterDropdown() {
const bData = computeBrandOptions();
MS_CONFIG.brand.defaultLabel = "Все бренды";
MS_CONFIG.brand.options = bData.options;
const box = document.querySelector('.ms-container[data-ms="brand"]');
if (!box) return;
const lbl = box.querySelector(".ms-label");
const drop = box.querySelector(".ms-dropdown");
if (catalogMultiState.brand.size === 0) {
lbl.textContent = MS_CONFIG.brand.defaultLabel;
lbl.classList.remove("font-bold", "text-blue-600");
} else {
lbl.textContent = `Выбрано: ${catalogMultiState.brand.size}`;
}
const listEl = drop.querySelector(".ms-opts-list");
if (listEl) {
listEl.innerHTML = bData.options.map(([val, text]) => `
<label class="ms-opt-row flex items-center gap-2 px-1.5 py-1 rounded hover:bg-slate-50 cursor-pointer" data-opt-text="${text.toLowerCase().replace(/"/g, '&quot;')}">
<input type="checkbox" value="${val}" class="ms-chk accent-blue-600 w-3.5 h-3.5" ${catalogMultiState.brand.has(val) ? "checked" : ""} />
<span class="truncate" title="${text.replace(/"/g, '&quot;')}">${text}</span>
</label>
`).join("");
listEl.querySelectorAll(".ms-chk").forEach(chk => {
chk.addEventListener("change", () => {
if (chk.checked) catalogMultiState.brand.add(chk.value);
else catalogMultiState.brand.delete(chk.value);
lbl.textContent = catalogMultiState.brand.size === 0 ? MS_CONFIG.brand.defaultLabel : `Выбрано: ${catalogMultiState.brand.size}`;
renderCatalog();
syncStateToUrlHash();
});
});
}
}
function syncAllDynamicStats() {
const totalModels = DB.catalog.length;
const uniqueBrands = new Set(DB.catalog.map(r => r.brand)).size;
const revPairsCnt = DB.catalog.filter(r => r.is_rev_pair).length;
document.title = `monitor_full_database — База мониторов (${uniqueBrands} брендов, ${totalModels} моделей, 62 параметра)`;
const setTxt = (id, val) => { const el = document.getElementById(id); if (el) el.textContent = String(val); };
const activeSubBrandsTotal = SUBBRAND_RULES.filter(([, , , fn]) => DB.catalog.some(fn)).length;
setTxt("hdrBrandCount", uniqueBrands);
setTxt("hdrSubBrandCount", activeSubBrandsTotal);
setTxt("hdrTotalCount", totalModels);
saveFavorites();
setTxt("tabCatalogCount", totalModels);
setTxt("lblTotalModels", totalModels);
setTxt("lblMarketCount", DB.market_rf.length);
setTxt("lblFlagshipsCount", DB.flagships.length);
setTxt("lblRevisionsCount", revPairsCnt);
setTxt("lblSrvBrandsCount", uniqueBrands);
setTxt("lblPvzBrandsCount", uniqueBrands);
const optAll = document.getElementById("optFinderAll");
if (optAll) {
optAll.value = String(Math.max(1000, totalModels));
optAll.textContent = `Все подходящие (до ${totalModels})`;
}
rebuildBrandFilterDropdown();
}
function recalculateDutyAndCurrency() {
const rateEur = Number((document.getElementById("inpRateEur") || {}).value) || 105;
const rateUsd = Number((document.getElementById("inpRateUsd") || {}).value) || 94.5;
const rateCny = Number((document.getElementById("inpRateCny") || {}).value) || 13.2;
const limitEur = Number((document.getElementById("inpDutyLimitEur") || {}).value) || 200;
const dutyPct = Number((document.getElementById("inpDutyPct") || {}).value) || 15;
const recalcBase = (document.getElementById("chkRecalcBaseRub") || {}).checked || false;
const thresholdRub = Math.round(rateEur * limitEur);
const thrEl = document.getElementById("lblThresholdRub");
if (thrEl) thrEl.textContent = `${thresholdRub.toLocaleString("ru-RU")} ₽`;
const pctEl = document.getElementById("lblDutyPctInfo");
if (pctEl) pctEl.textContent = String(dutyPct);
DB.catalog.forEach(r => {
if (recalcBase && r._base_usd) {
r.rub = Math.round((r._base_usd * rateUsd) / 100) * 100;
} else if (r._base_rub) {
r.rub = r._base_rub;
}
r.usd = Math.round(r.rub / rateUsd);
r.cny = Math.round(r.rub / rateCny);
const isCn = String(r.reg || "").includes("CN") && !r.is_ru;
if (isCn && r.rub > thresholdRub) {
r.duty = Math.round((r.rub - thresholdRub) * (dutyPct / 100));
} else {
r.duty = 0;
}
r.hand = r.rub + r.duty;
});
DB.market_rf.forEach(m => {
if (recalcBase && m._base_rub) {
m.rub = Math.round((m._base_rub * (rateUsd / 94.5)) / 100) * 100;
} else if (m._base_rub) {
m.rub = m._base_rub;
}
const isCrossBorder = m.stores && m.stores.some(s => String(s.url || "").includes("ozon.ru"));
if (isCrossBorder && m.rub > thresholdRub) {
m.duty = Math.round((m.rub - thresholdRub) * (dutyPct / 100));
} else {
m.duty = 0;
}
m.hand = m.rub + m.duty;
});
renderCatalog();
renderFinder();
renderMarket();
renderReferenceSheets();
if (currentTab === "compare") renderCompare();
}
document.getElementById("btnToggleCalc").addEventListener("click", () => {
document.getElementById("divDutyCalcBar").classList.toggle("hidden");
});
["inpRateEur", "inpRateUsd", "inpRateCny", "inpDutyLimitEur", "inpDutyPct", "chkRecalcBaseRub"].forEach(id => {
const el = document.getElementById(id);
if (el) el.addEventListener("input", recalculateDutyAndCurrency);
});
document.getElementById("btnResetDutyCalc").addEventListener("click", () => {
document.getElementById("inpRateEur").value = "105";
document.getElementById("inpRateUsd").value = "94.5";
document.getElementById("inpRateCny").value = "13.2";
document.getElementById("inpDutyLimitEur").value = "200";
document.getElementById("inpDutyPct").value = "15";
document.getElementById("chkRecalcBaseRub").checked = false;
recalculateDutyAndCurrency();
showToast("Курсы валют и порог пошлины сброшены к эталонным значениям");
});
document.getElementById("selRenderMode").addEventListener("change", () => {
virtualRenderLimit = 100;
renderCatalog();
});
document.getElementById("btnLoadMoreRows").addEventListener("click", () => {
virtualRenderLimit += 100;
renderCatalog();
});
document.getElementById("btnLoadAllRows").addEventListener("click", () => {
virtualRenderLimit = DB.catalog.length + 1000;
renderCatalog();
});
try {
if (typeof IntersectionObserver !== "undefined") {
const vObserver = new IntersectionObserver(entries => {
entries.forEach(entry => {
if (entry.isIntersecting && currentTab === "catalog" && ((document.getElementById("selRenderMode") || {}).value || "virtual") === "virtual") {
virtualRenderLimit += 100;
renderCatalog();
}
});
}, { rootMargin: "240px" });
const vSentinel = document.getElementById("divVirtualMore");
if (vSentinel) vObserver.observe(vSentinel);
}
} catch (e) {}
function syncStateToUrlHash() {
try {
const params = new URLSearchParams();
if (currentTab && currentTab !== "catalog") params.set("tab", currentTab);
const q = document.getElementById("fltSearch").value.trim();
if (q) params.set("q", q);
Object.entries(catalogMultiState).forEach(([k, s]) => {
if (s.size > 0) params.set(k, Array.from(s).join(","));
});
if (compareIds.size > 0) params.set("cmp", Array.from(compareIds).join(","));
if ((document.getElementById("chkCatTrueHdr") || {}).checked) params.set("hdr", "1");
if ((document.getElementById("chkCatDirectRfFirst") || {}).checked) params.set("rf", "1");
if ((document.getElementById("chkCatWorkMac") || {}).checked) params.set("work", "1");
if ((document.getElementById("chkCatOnlyPriced") || {}).checked) params.set("priced", "1");
const hashStr = params.toString();
if (window.history && window.history.replaceState) {
window.history.replaceState(null, "", hashStr ? "#" + hashStr : window.location.pathname + window.location.search);
}
} catch(e) {}
}
function restoreStateFromUrlHash() {
try {
const rawHash = (window.location && window.location.hash ? window.location.hash.slice(1) : "");
if (!rawHash) return;
const params = new URLSearchParams(rawHash);
if (params.has("q")) document.getElementById("fltSearch").value = params.get("q");
["brand", "res", "panel", "diag", "hz", "tier"].forEach(k => {
if (params.has(k)) {
params.get(k).split(",").filter(Boolean).forEach(v => catalogMultiState[k].add(v));
}
});
if (params.has("cmp")) {
params.get("cmp").split(",").map(Number).filter(Boolean).slice(0, 4).forEach(id => compareIds.add(id));
updateCompareBadge();
}
if (params.has("tab")) {
switchTab(params.get("tab"));
}
if (params.has("oled") && params.get("oled") === "1") {
catalogMultiState.panel.add("OLED");
}
if (params.has("miniled") && params.get("miniled") === "1") {
catalogMultiState.panel.add("Mini-LED");
}
if (params.has("max")) {
const maxV = Number(params.get("max"));
const maxEl = document.getElementById("fltCatMaxHand");
if (maxEl && maxV > 0) maxEl.value = String(maxV);
}
if (params.has("ru") && params.get("ru") === "1") {
const ruEl = document.getElementById("chkCatOnlyRu");
if (ruEl) ruEl.checked = true;
}
if (params.has("2026") && params.get("2026") === "1") {
const yEl = document.getElementById("chkCatOnly2026");
if (yEl) yEl.checked = true;
}
if (params.has("reviewed") && params.get("reviewed") === "1") {
const rvEl = document.getElementById("chkCatOnlyReviewed");
if (rvEl) rvEl.checked = true;
}
if (params.has("hdr") && params.get("hdr") === "1") {
const hdrEl = document.getElementById("chkCatTrueHdr");
if (hdrEl) hdrEl.checked = true;
}
if (params.has("rf") && params.get("rf") === "1") {
const rfEl = document.getElementById("chkCatDirectRfFirst");
if (rfEl) rfEl.checked = true;
}
if (params.has("work") && params.get("work") === "1") {
const wkEl = document.getElementById("chkCatWorkMac");
if (wkEl) wkEl.checked = true;
}
if (params.has("priced") && params.get("priced") === "1") {
const prEl = document.getElementById("chkCatOnlyPriced");
if (prEl) prEl.checked = true;
}
const rawMdl = params.get("mdl") || params.get("model");
if (rawMdl) {
const mid = Number(rawMdl);
if (mid && DB.catalog.some(x => x.id === mid)) {
openModelModal(mid);
}
}
} catch(e) {}
}
const _btnShareUrl = document.getElementById("btnShareUrl"); if (_btnShareUrl) _btnShareUrl.addEventListener("click", () => {
syncStateToUrlHash();
const shareUrl = (window.location && window.location.href) ? window.location.href : "";
if (navigator.clipboard && navigator.clipboard.writeText) {
navigator.clipboard.writeText(shareUrl).then(() => showToast("Ссылка на текущую выборку и сравнение скопирована!"));
} else {
showToast("Ссылка сформирована в адресной строке браузера!");
}
});
document.getElementById("btnClosePvzModal").addEventListener("click", () => {
const m = document.getElementById("mdlPvzCard");
m.classList.add("hidden");
m.classList.remove("flex");
});
const _btnModalCmpTog = document.getElementById("btnModalCompareToggle");
if (_btnModalCmpTog) {
_btnModalCmpTog.addEventListener("click", () => {
if (!currentModalModelId) return;
if (compareIds.has(currentModalModelId)) {
compareIds.delete(currentModalModelId);
showToast("Убрано из сравнения");
} else {
if (compareIds.size >= 4) { showToast("В сравнении уже максимум 4 монитора"); return; }
compareIds.add(currentModalModelId);
showToast("Добавлено в сравнение (Вкладка 3)");
}
updateCompareBadge();
_btnModalCmpTog.textContent = compareIds.has(currentModalModelId) ? "В сравнении" : "Сравнить";
renderCatalog();
});
}
document.getElementById("btnModalOpenPvz").addEventListener("click", () => {
if (currentModalModelId) {
document.getElementById("mdlDetail").classList.add("hidden");
document.getElementById("mdlDetail").classList.remove("flex");
openPvzInspectionModal(currentModalModelId);
}
});
const selOffAxisMode = document.getElementById("selLabOffAxisMode");
if (selOffAxisMode) selOffAxisMode.addEventListener("change", drawLabOffAxisGlowCanvas);
const btnOffAxisFs = document.getElementById("btnLabOffAxisFullscreen");
if (btnOffAxisFs) {
btnOffAxisFs.addEventListener("click", () => {
const cnv = document.getElementById("cnvLabOffAxisGlow");
try { if (cnv && cnv.requestFullscreen) cnv.requestFullscreen(); } catch(e) {}
});
}
document.querySelectorAll('.lab-tool-btn[data-lab-tool="offaxis_glow"]').forEach(btn => {
btn.addEventListener("click", () => setTimeout(drawLabOffAxisGlowCanvas, 20));
});
drawLabOffAxisGlowCanvas();
const chkCmpDiff = document.getElementById("chkCompareDiffOnly");
if (chkCmpDiff) {
chkCmpDiff.addEventListener("change", () => renderCompare());
}
const chkDualModeEl = document.getElementById("chkCatNativeDualMode");
if (chkDualModeEl) {
chkDualModeEl.addEventListener("change", () => {
virtualRenderLimit = 100;
renderCatalog();
});
}
["fltCatPanelGen", "fltCatDeskDepth"].forEach(id => {
const el = document.getElementById(id);
if (el) {
el.addEventListener("change", () => {
virtualRenderLimit = 100;
renderCatalog();
});
}
});
const fndGenSel = document.getElementById("fndPanelGen");
if (fndGenSel) {
fndGenSel.addEventListener("change", () => renderFinder());
}
["selLabFontTheme", "selLabFontSize", "selLabFontWeight"].forEach(id => {
const el = document.getElementById(id);
if (el) el.addEventListener("change", renderLabIdeCleartypeBox);
});
document.querySelectorAll('.lab-tool-btn[data-lab-tool="ide_cleartype"]').forEach(btn => {
btn.addEventListener("click", () => setTimeout(renderLabIdeCleartypeBox, 20));
});
renderLabIdeCleartypeBox();
const chkHideCnEl = document.getElementById("chkCatHideCnDuplicates");
if (chkHideCnEl) {
chkHideCnEl.addEventListener("change", () => {
virtualRenderLimit = 100;
renderCatalog();
});
}
const selHdrClip = document.getElementById("selLabHdrClipTarget");
if (selHdrClip) selHdrClip.addEventListener("change", drawLabHdrClippingCanvas);
const btnHdrClipFs = document.getElementById("btnLabHdrClipFullscreen");
if (btnHdrClipFs) {
btnHdrClipFs.addEventListener("click", () => {
const cnv = document.getElementById("cnvLabHdrClipping");
try { if (cnv && cnv.requestFullscreen) cnv.requestFullscreen(); } catch(e) {}
});
}
document.querySelectorAll('.lab-tool-btn[data-lab-tool="hdr_clipping"]').forEach(btn => {
btn.addEventListener("click", () => setTimeout(drawLabHdrClippingCanvas, 20));
});
drawLabHdrClippingCanvas();
const selPortComboEl = document.getElementById("fltCatPortCombo");
if (selPortComboEl) {
selPortComboEl.addEventListener("change", () => {
virtualRenderLimit = 100;
renderCatalog();
});
}
const btnTsvCat = document.getElementById("btnCopyFilteredTsv");
if (btnTsvCat) {
btnTsvCat.addEventListener("click", () => {
const list = (window._lastFilteredCatalog && window._lastFilteredCatalog.length) ? window._lastFilteredCatalog.slice(0, 200) : DB.catalog.slice(0, 100);
copyMonitorsAsTsvToClipboard(list, "выборка каталога");
});
}
const btnTsvCmp = document.getElementById("btnCopyCompareTsv");
if (btnTsvCmp) {
btnTsvCmp.addEventListener("click", () => {
const items = Array.from(compareIds).map(id => DB.catalog.find(x => x.id === id)).filter(Boolean);
copyMonitorsAsTsvToClipboard(items, "список сравнения");
});
}
const selTintMode = document.getElementById("selLabTintMode");
if (selTintMode) selTintMode.addEventListener("change", drawLabTintD65Canvas);
const btnTintFs = document.getElementById("btnLabTintFullscreen");
if (btnTintFs) {
btnTintFs.addEventListener("click", () => {
const cnv = document.getElementById("cnvLabTintD65");
try { if (cnv && cnv.requestFullscreen) cnv.requestFullscreen(); } catch(e) {}
});
}
document.querySelectorAll('.lab-tool-btn[data-lab-tool="tint_d65"]').forEach(btn => {
btn.addEventListener("click", () => setTimeout(drawLabTintD65Canvas, 20));
});
drawLabTintD65Canvas();
const selCoatingEl = document.getElementById("fltCatCoatingType");
if (selCoatingEl) {
selCoatingEl.addEventListener("change", () => {
virtualRenderLimit = 100;
renderCatalog();
});
}
const btnModalSetupMemo = document.getElementById("btnModalCopySetupMemo");
if (btnModalSetupMemo) {
btnModalSetupMemo.addEventListener("click", () => {
const r = DB.catalog.find(x => x.id === currentModalModelId);
if (!r) return;
const txt = generatePersonalSetupMemoText(r);
try { if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(txt); } catch(e) {}
const blob = new Blob([txt], { type: "text/plain;charset=utf-8" });
const a = document.createElement("a");
a.href = URL.createObjectURL(blob);
a.download = `${r.model.replace(/[^a-zA-Z0-9_-]/g, "_")}_Setup_CheatSheet.txt`;
a.click();
showToast(`Персональная шпаргалка настройки «${r.model}» скопирована в буфер и сохранена в .txt!`);
});
}
const btnModalOfflineTest = document.getElementById("btnModalStartOfflineTest");
if (btnModalOfflineTest) {
btnModalOfflineTest.addEventListener("click", () => {
openFullscreenPatternTester(0);
});
}
["selLabKsfMode", "selLabKsfSpeed"].forEach(id => {
const el = document.getElementById(id);
if (el) el.addEventListener("change", drawLabKsfOverdriveCanvas);
});
const btnKsfFs = document.getElementById("btnLabKsfFullscreen");
if (btnKsfFs) {
btnKsfFs.addEventListener("click", () => {
const cnv = document.getElementById("cnvLabKsfOverdrive");
try { if (cnv && cnv.requestFullscreen) cnv.requestFullscreen(); } catch(e) {}
});
}
document.querySelectorAll('.lab-tool-btn[data-lab-tool="ksf_overdrive"]').forEach(btn => {
btn.addEventListener("click", () => {
if (ksfAnimFrameId) cancelAnimationFrame(ksfAnimFrameId);
const stepKsf = () => {
const panel = document.getElementById("divLabPanel_ksf_overdrive");
if (panel && !panel.classList.contains("hidden")) {
drawLabKsfOverdriveCanvas();
ksfAnimFrameId = requestAnimationFrame(stepKsf);
}
};
stepKsf();
});
});
drawLabKsfOverdriveCanvas();
const selEyeSpecEl = document.getElementById("fltCatEyeSpectrum");
if (selEyeSpecEl) {
selEyeSpecEl.addEventListener("change", () => {
virtualRenderLimit = 100;
renderCatalog();
});
}
const btnModalPinEl = document.getElementById("btnModalPinReference");
if (btnModalPinEl) {
btnModalPinEl.addEventListener("click", () => {
if (currentModalModelId) setPinnedReferenceMonitor(currentModalModelId);
});
}
["selLabFringingPattern", "selLabFringingZoom"].forEach(id => {
const el = document.getElementById(id);
if (el) el.addEventListener("change", drawLabSubpixelFringingCanvas);
});
const btnFringFs = document.getElementById("btnLabFringingFullscreen");
if (btnFringFs) {
btnFringFs.addEventListener("click", () => {
const cnv = document.getElementById("cnvLabSubpixelFringing");
try { if (cnv && cnv.requestFullscreen) cnv.requestFullscreen(); } catch(e) {}
});
}
document.querySelectorAll('.lab-tool-btn[data-lab-tool="subpixel_fringing"]').forEach(btn => {
btn.addEventListener("click", () => setTimeout(drawLabSubpixelFringingCanvas, 20));
});
drawLabSubpixelFringingCanvas();
renderPinnedReferenceBanner();
const selPsuTypeEl = document.getElementById("fltCatPsuType");
if (selPsuTypeEl) {
selPsuTypeEl.addEventListener("change", () => {
virtualRenderLimit = 100;
renderCatalog();
});
}
const selHzDivSpd = document.getElementById("selLabHzDivSpeed");
if (selHzDivSpd) selHzDivSpd.addEventListener("change", drawLabHzDividerCanvas);
const btnHzDivFs = document.getElementById("btnLabHzDivFullscreen");
if (btnHzDivFs) {
btnHzDivFs.addEventListener("click", () => {
const cnv = document.getElementById("cnvLabHzDivider");
try { if (cnv && cnv.requestFullscreen) cnv.requestFullscreen(); } catch(e) {}
});
}
document.querySelectorAll('.lab-tool-btn[data-lab-tool="hz_divider"]').forEach(btn => {
btn.addEventListener("click", () => {
if (hzDivAnimId) cancelAnimationFrame(hzDivAnimId);
const stepHzDiv = () => {
const panel = document.getElementById("divLabPanel_hz_divider");
if (panel && !panel.classList.contains("hidden")) {
drawLabHzDividerCanvas();
hzDivAnimId = requestAnimationFrame(stepHzDiv);
}
};
stepHzDiv();
});
});
drawLabHzDividerCanvas();
const selHeightErgoEl = document.getElementById("fltCatHeightErgo");
if (selHeightErgoEl) {
selHeightErgoEl.addEventListener("change", () => {
virtualRenderLimit = 100;
renderCatalog();
});
}
["selLabStrobeBg", "selLabStrobeSpeed"].forEach(id => {
const el = document.getElementById(id);
if (el) el.addEventListener("change", drawLabStrobeCrosstalkCanvas);
});
const btnStrobeFs = document.getElementById("btnLabStrobeFullscreen");
if (btnStrobeFs) {
btnStrobeFs.addEventListener("click", () => {
const cnv = document.getElementById("cnvLabStrobeCrosstalk");
try { if (cnv && cnv.requestFullscreen) cnv.requestFullscreen(); } catch(e) {}
});
}
document.querySelectorAll('.lab-tool-btn[data-lab-tool="strobe_crosstalk"]').forEach(btn => {
btn.addEventListener("click", () => {
if (strobeAnimId) cancelAnimationFrame(strobeAnimId);
const stepStrobe = () => {
const panel = document.getElementById("divLabPanel_strobe_crosstalk");
if (panel && !panel.classList.contains("hidden")) {
drawLabStrobeCrosstalkCanvas();
strobeAnimId = requestAnimationFrame(stepStrobe);
}
};
stepStrobe();
});
});
drawLabStrobeCrosstalkCanvas();
renderRecentlyViewedBar();
updateNotesCountBadge();
const selAudioTypeEl = document.getElementById("fltCatAudioType");
if (selAudioTypeEl) {
selAudioTypeEl.addEventListener("change", () => {
virtualRenderLimit = 100;
renderCatalog();
});
}
const chkWithNotesEl = document.getElementById("chkCatWithNotes");
if (chkWithNotesEl) {
chkWithNotesEl.addEventListener("change", () => {
virtualRenderLimit = 100;
renderCatalog();
});
}
const btnTrigFlash = document.getElementById("btnTriggerFlashbangTest");
if (btnTrigFlash) btnTrigFlash.addEventListener("click", triggerFlashbangTestSequence);
const cnvFlash = document.getElementById("cnvLabFlashbangFald");
if (cnvFlash) {
cnvFlash.addEventListener("click", e => {
if (flashbangState === "dark_target") {
const rect = cnvFlash.getBoundingClientRect();
const mx = ((e.clientX - rect.left) / Math.max(1, rect.width)) * cnvFlash.width;
const my = ((e.clientY - rect.top) / Math.max(1, rect.height)) * cnvFlash.height;
const dist = Math.hypot(mx - flashbangTarget.x, my - flashbangTarget.y);
const statusEl = document.getElementById("lblFlashbangStatus");
if (dist <= flashbangTarget.r + 3) {
const nowMs = typeof performance !== "undefined" ? performance.now() : Date.now();
flashbangLastRecoveryMs = Math.max(40, Math.round(nowMs - flashbangDarkStartMs));
flashbangLastMissPt = null;
flashbangState = "result";
drawLabFlashbangFaldCanvas();
showToast(`Точное попадание! Мишень после вспышки поражена за ${flashbangLastRecoveryMs} мс (промахов: ${flashbangMissCount})!`);
} else {
flashbangMissCount++;
flashbangLastMissPt = { x: Math.round(mx), y: Math.round(my) };
if (statusEl) {
statusEl.textContent = `Промах (отклонение ${Math.round(dist)} пикс. от центра мишени, промахов: ${flashbangMissCount})! Кликните точно внутрь круга!`;
}
drawLabFlashbangFaldCanvas();
showToast(`Мимо мишени (${Math.round(dist)} пикс. от центра)! Найдите тёмно-серый круг и кликните точно в него.`);
}
} else if (flashbangState !== "flashing") {
triggerFlashbangTestSequence();
}
});
}
const btnFlashFs = document.getElementById("btnLabFlashbangFullscreen");
if (btnFlashFs && cnvFlash) {
btnFlashFs.addEventListener("click", () => {
try { if (cnvFlash.requestFullscreen) cnvFlash.requestFullscreen(); } catch(e) {}
});
}
document.querySelectorAll('.lab-tool-btn[data-lab-tool="flashbang_fald"]').forEach(btn => {
btn.addEventListener("click", () => setTimeout(drawLabFlashbangFaldCanvas, 20));
});
drawLabFlashbangFaldCanvas();
const selGtgSpeedEl = document.getElementById("fltCatGtgSpeed");
if (selGtgSpeedEl) {
selGtgSpeedEl.addEventListener("change", () => {
virtualRenderLimit = 100;
renderCatalog();
});
}
const btnCopyDirectLinkEl = document.getElementById("btnModalCopyDirectLink");
if (btnCopyDirectLinkEl) {
btnCopyDirectLinkEl.addEventListener("click", () => {
if (!currentModalModelId) return;
const r = DB.catalog.find(x => x.id === currentModalModelId);
const hashStr = `mdl=${currentModalModelId}`;
try {
if (window.history && window.history.replaceState) {
window.history.replaceState(null, "", "#" + hashStr);
}
} catch(e) {}
const fullUrl = ((window.location && window.location.href) ? window.location.href.split("#")[0] : "") + "#" + hashStr;
try {
if (navigator.clipboard && navigator.clipboard.writeText) {
navigator.clipboard.writeText(fullUrl);
}
} catch(e) {}
showToast(`Прямая ссылка на паспорт «${r ? r.model : currentModalModelId}» (#${hashStr}) скопирована в буфер обмена!`);
});
}
const selJudderSpd = document.getElementById("selLabJudderSpeed");
if (selJudderSpd) selJudderSpd.addEventListener("change", drawLabCinemaJudderCanvas);
const btnJudderFs = document.getElementById("btnLabJudderFullscreen");
if (btnJudderFs) {
btnJudderFs.addEventListener("click", () => {
const cnv = document.getElementById("cnvLabCinemaJudder");
try { if (cnv && cnv.requestFullscreen) cnv.requestFullscreen(); } catch(e) {}
});
}
document.querySelectorAll('.lab-tool-btn[data-lab-tool="cinema_judder"]').forEach(btn => {
btn.addEventListener("click", () => {
if (judderAnimId) cancelAnimationFrame(judderAnimId);
const stepJudder = () => {
const panel = document.getElementById("divLabPanel_cinema_judder");
if (panel && !panel.classList.contains("hidden")) {
drawLabCinemaJudderCanvas();
judderAnimId = requestAnimationFrame(stepJudder);
}
};
stepJudder();
});
});
drawLabCinemaJudderCanvas();
updateDjunCountBadge();
const selRevSourceEl = document.getElementById("fltCatReviewSource");
if (selRevSourceEl) {
selRevSourceEl.addEventListener("change", () => {
virtualRenderLimit = 100;
renderCatalog();
});
}
const chkOnlyDjunEl = document.getElementById("chkCatOnlyDjun");
if (chkOnlyDjunEl) {
chkOnlyDjunEl.addEventListener("change", () => {
virtualRenderLimit = 100;
renderCatalog();
});
}
const fltSrvBrandEl = document.getElementById("fltServiceMenuBrand");
if (fltSrvBrandEl) {
fltSrvBrandEl.addEventListener("input", () => renderReferenceSheets());
}
const selPhotoBgEl = document.getElementById("selLabPhotoBg");
if (selPhotoBgEl) selPhotoBgEl.addEventListener("change", drawLabPixelGridPhotoCanvas);
const chkPhotoGridEl = document.getElementById("chkLabPhotoGrid");
if (chkPhotoGridEl) chkPhotoGridEl.addEventListener("change", drawLabPixelGridPhotoCanvas);
const btnClrPhotoM = document.getElementById("btnClearPhotoMarkers");
if (btnClrPhotoM) {
btnClrPhotoM.addEventListener("click", () => {
photoGridMarkers = [];
drawLabPixelGridPhotoCanvas();
});
}
const selStorePlatEl = document.getElementById("fltCatStorePlatform");
if (selStorePlatEl) {
selStorePlatEl.addEventListener("change", () => {
virtualRenderLimit = 100;
renderCatalog();
});
}
const selAblPctEl = document.getElementById("selLabAblWindowPct");
if (selAblPctEl) {
selAblPctEl.addEventListener("change", () => {
if (ablAutoTimer) { clearInterval(ablAutoTimer); ablAutoTimer = null; }
const bAuto = document.getElementById("btnLabAblAutoCycle");
if (bAuto) bAuto.textContent = "Авто-цикл ступеней APL";
drawLabAblWindowSizerCanvas();
});
}
updateRetailPixelCheckBadge();
updateBfiStrobeBadge();
updateSilentFanlessBadge();
updateWideGamutPrintBadge();
updateOnly2026Badge();
updateBrightRoomAntiGlareBadge();
updateExtremeHz360PlusBadge();
updateBestBudget25kBadge();
updateMacHidpiAndMacReadyBadges();
updateHdr1000PlusBadge();
updateCollapsibleFilterDrawerBadges();
const selRowDensityEl = document.getElementById("selCatalogRowDensity");
if (selRowDensityEl) {
selRowDensityEl.addEventListener("change", () => {
applyCatalogRowDensityMode();
renderCatalog();
});
}
const btnFloatTopEl = document.getElementById("btnFloatingBackToTop");
if (btnFloatTopEl) {
btnFloatTopEl.addEventListener("click", () => {
window.scrollTo({ top: 0, behavior: "smooth" });
});
window.addEventListener("scroll", () => {
const y = window.scrollY || document.documentElement.scrollTop || 0;
btnFloatTopEl.classList.toggle("hidden", y < 480);
}, { passive: true });
}
const selVaConeEl = document.getElementById("selLabVaConeMode");
if (selVaConeEl) {
selVaConeEl.addEventListener("change", drawLabVaGammaConeCanvas);
}
const cnvVaConeEl = document.getElementById("cnvLabVaGammaCone");
const btnVaConeFsEl = document.getElementById("btnLabVaConeFs");
if (btnVaConeFsEl && cnvVaConeEl) {
btnVaConeFsEl.addEventListener("click", () => {
try { if (cnvVaConeEl.requestFullscreen) cnvVaConeEl.requestFullscreen(); } catch(e) {}
});
}
if (cnvVaConeEl) {
cnvVaConeEl.addEventListener("click", () => {
const modes = ["five_point_cross", "gamma_rings", "plum_grid"];
const sel = document.getElementById("selLabVaConeMode");
if (sel) {
const idx = modes.indexOf(sel.value);
sel.value = modes[(idx + 1) % modes.length];
drawLabVaGammaConeCanvas();
}
});
}
document.querySelectorAll('.lab-tool-btn[data-lab-tool="va_gamma_cone"]').forEach(btn => {
btn.addEventListener("click", () => setTimeout(drawLabVaGammaConeCanvas, 20));
});
drawLabVaGammaConeCanvas();
renderActiveFilterPillsBar();
renderMultiMonitorSetupPlanner();
drawLabChroma444Canvas();
drawLabAudioStereoDacCanvas();
document.querySelectorAll(".lab-cat-filter-btn").forEach(btn => {
btn.addEventListener("click", () => {
applyLabCategoryFilter(btn.getAttribute("data-lab-cat") || "all");
});
});
const selChroma444El = document.getElementById("selLabChroma444Mode");
if (selChroma444El) {
selChroma444El.addEventListener("change", drawLabChroma444Canvas);
}
const cnvChroma444El = document.getElementById("cnvLabChroma444");
const btnChroma444FsEl = document.getElementById("btnLabChroma444Fs");
if (btnChroma444FsEl && cnvChroma444El) {
btnChroma444FsEl.addEventListener("click", () => {
try { if (cnvChroma444El.requestFullscreen) cnvChroma444El.requestFullscreen(); } catch(e) {}
});
}
if (cnvChroma444El) {
cnvChroma444El.addEventListener("click", () => {
const modes = ["chroma_text_pairs", "single_pixel_comb", "side_by_side_sim"];
const sel = document.getElementById("selLabChroma444Mode");
if (sel) {
const idx = modes.indexOf(sel.value);
sel.value = modes[(idx + 1) % modes.length];
drawLabChroma444Canvas();
}
});
}
document.querySelectorAll('.lab-tool-btn[data-lab-tool="chroma_444"]').forEach(btn => {
btn.addEventListener("click", () => setTimeout(drawLabChroma444Canvas, 20));
});
const btnOpenMultiMonEl = document.getElementById("btnOpenMultiMonCalc");
const divMultiMonBarEl = document.getElementById("divMultiMonitorPlannerBar");
const btnCloseMultiMonEl = document.getElementById("btnCloseMultiMonCalc");
if (btnOpenMultiMonEl && divMultiMonBarEl) {
btnOpenMultiMonEl.addEventListener("click", () => {
divMultiMonBarEl.classList.toggle("hidden");
if (!divMultiMonBarEl.classList.contains("hidden")) {
renderMultiMonitorSetupPlanner();
divMultiMonBarEl.scrollIntoView({ behavior: "smooth", block: "nearest" });
}
});
}
if (btnCloseMultiMonEl && divMultiMonBarEl) {
btnCloseMultiMonEl.addEventListener("click", () => {
divMultiMonBarEl.classList.add("hidden");
});
}
["selMultiMonMain", "selMultiMonSide", "selMultiMonCount", "selMultiMonDeskWidth"].forEach(id => {
const el = document.getElementById(id);
if (el) el.addEventListener("change", renderMultiMonitorSetupPlanner);
});
const selCurrViewEl = document.getElementById("selCatalogCurrencyView");
if (selCurrViewEl) {
selCurrViewEl.addEventListener("change", () => {
const v = selCurrViewEl.value;
const hdrCurr = document.getElementById("selCurrencyDisplay");
if (v === "usd_only") {
activeCurrencyCode = "USD";
if (hdrCurr) hdrCurr.value = "USD";
} else if (v === "cny_only") {
activeCurrencyCode = "CNY";
if (hdrCurr) hdrCurr.value = "CNY";
} else {
activeCurrencyCode = "RUB";
if (hdrCurr) hdrCurr.value = "RUB";
}
renderCatalog();
});
}
document.querySelectorAll(".btn-lab-audio-tone").forEach(btn => {
btn.addEventListener("click", () => {
playLabAudioTone(btn.getAttribute("data-audio-test") || "center");
});
});
const btnAudioStopEl = document.getElementById("btnLabAudioStop");
if (btnAudioStopEl) {
btnAudioStopEl.addEventListener("click", stopLabAudioTone);
}
document.querySelectorAll('.lab-tool-btn[data-lab-tool="audio_stereo_dac"]').forEach(btn => {
btn.addEventListener("click", () => setTimeout(drawLabAudioStereoDacCanvas, 20));
});
drawLabMousePollingSyncCanvas();
const selArmWeightEl = document.getElementById("fltCatArmWeightTier");
if (selArmWeightEl) {
selArmWeightEl.addEventListener("change", () => {
virtualRenderLimit = 100;
renderCatalog();
});
}
const chkExtPsuEl = document.getElementById("chkCatExternalPsuBrick");
if (chkExtPsuEl) {
chkExtPsuEl.addEventListener("change", () => {
virtualRenderLimit = 100;
renderCatalog();
});
}
const cnvMousePollEl = document.getElementById("cnvLabMousePollingSync");
if (cnvMousePollEl) {
cnvMousePollEl.addEventListener("pointermove", handleLabMousePollingMove);
}
const btnMousePollResetEl = document.getElementById("btnLabMousePollingReset");
if (btnMousePollResetEl) {
btnMousePollResetEl.addEventListener("click", resetLabMousePollingStats);
}
const btnMousePollFsEl = document.getElementById("btnLabMousePollingFs");
if (btnMousePollFsEl && cnvMousePollEl) {
btnMousePollFsEl.addEventListener("click", () => {
try { if (cnvMousePollEl.requestFullscreen) cnvMousePollEl.requestFullscreen(); } catch(e) {}
});
}
document.querySelectorAll('.lab-tool-btn[data-lab-tool="mouse_polling_sync"]').forEach(btn => {
btn.addEventListener("click", () => setTimeout(drawLabMousePollingSyncCanvas, 20));
});
renderCustomFilterPresetsBar();
drawLabCornerConvergenceCanvas();
const selOsdCtrlEl = document.getElementById("fltCatOsdControlType");
if (selOsdCtrlEl) {
selOsdCtrlEl.addEventListener("change", () => {
virtualRenderLimit = 100;
renderCatalog();
});
}
const selCornerConvEl = document.getElementById("selLabCornerConvMode");
if (selCornerConvEl) {
selCornerConvEl.addEventListener("change", drawLabCornerConvergenceCanvas);
}
const cnvCornerConvEl = document.getElementById("cnvLabCornerConvergence");
const btnCornerConvFsEl = document.getElementById("btnLabCornerConvFs");
if (btnCornerConvFsEl && cnvCornerConvEl) {
btnCornerConvFsEl.addEventListener("click", () => {
try { if (cnvCornerConvEl.requestFullscreen) cnvCornerConvEl.requestFullscreen(); } catch(e) {}
});
}
if (cnvCornerConvEl) {
cnvCornerConvEl.addEventListener("click", () => {
const modes = ["nine_zone_targets", "rgb_convergence", "edge_border_frame"];
const sel = document.getElementById("selLabCornerConvMode");
if (sel) {
const idx = modes.indexOf(sel.value);
sel.value = modes[(idx + 1) % modes.length];
drawLabCornerConvergenceCanvas();
}
});
}
document.querySelectorAll('.lab-tool-btn[data-lab-tool="corner_convergence"]').forEach(btn => {
btn.addEventListener("click", () => setTimeout(drawLabCornerConvergenceCanvas, 20));
});
renderTop10Awards2026Showcase();
drawLabDscHandshakeTimerCanvas();
const selBitDepthEl = document.getElementById("fltCatColorBitDepth");
if (selBitDepthEl) {
selBitDepthEl.addEventListener("change", () => {
virtualRenderLimit = 100;
renderCatalog();
});
}
const btnDscTrigEl = document.getElementById("btnLabDscTriggerSwitch");
const cnvDscEl = document.getElementById("cnvLabDscHandshakeTimer");
const btnDscClrEl = document.getElementById("btnLabDscClearLog");
if (btnDscTrigEl) {
btnDscTrigEl.addEventListener("click", triggerLabDscModeSwitchTest);
}
if (cnvDscEl) {
cnvDscEl.addEventListener("click", triggerLabDscModeSwitchTest);
}
if (btnDscClrEl) {
btnDscClrEl.addEventListener("click", () => {
dscSwitchHistory = [];
drawLabDscHandshakeTimerCanvas();
});
}
document.addEventListener("fullscreenchange", () => {
const panel = document.getElementById("divLabPanel_dsc_handshake_timer");
if (panel && !panel.classList.contains("hidden")) {
recordLabDscTransitionEvent(document.fullscreenElement ? "Вход Fullscreen" : "Выход в Окно");
}
});
document.addEventListener("visibilitychange", () => {
const panel = document.getElementById("divLabPanel_dsc_handshake_timer");
if (panel && !panel.classList.contains("hidden")) {
if (document.hidden) {
dscSwitchStartPerf = performance.now();
} else {
recordLabDscTransitionEvent("Возврат Alt+Tab");
}
}
});
document.querySelectorAll('.lab-tool-btn[data-lab-tool="dsc_handshake_timer"]').forEach(btn => {
btn.addEventListener("click", () => setTimeout(drawLabDscHandshakeTimerCanvas, 20));
});
drawLabCodeExcelThemesCanvas();
const selEmitterEl = document.getElementById("fltCatEmitterType");
if (selEmitterEl) {
selEmitterEl.addEventListener("change", () => {
virtualRenderLimit = 100;
renderCatalog();
});
}
const selCodeThemeEl = document.getElementById("selLabCodeTheme");
const selCodeFontEl = document.getElementById("selLabCodeFontSize");
const cnvCodeThemesEl = document.getElementById("cnvLabCodeExcelThemes");
const btnCodeThemesFsEl = document.getElementById("btnLabCodeThemesFs");
if (selCodeThemeEl) selCodeThemeEl.addEventListener("change", drawLabCodeExcelThemesCanvas);
if (selCodeFontEl) selCodeFontEl.addEventListener("change", drawLabCodeExcelThemesCanvas);
if (btnCodeThemesFsEl && cnvCodeThemesEl) {
btnCodeThemesFsEl.addEventListener("click", () => {
try { if (cnvCodeThemesEl.requestFullscreen) cnvCodeThemesEl.requestFullscreen(); } catch(e) {}
});
}
if (cnvCodeThemesEl) {
cnvCodeThemesEl.addEventListener("click", () => {
const themes = ["vscode_dark", "github_light", "solarized_dark", "matrix_term"];
const sel = document.getElementById("selLabCodeTheme");
if (sel) {
const idx = themes.indexOf(sel.value);
sel.value = themes[(idx + 1) % themes.length];
drawLabCodeExcelThemesCanvas();
}
});
}
document.querySelectorAll('.lab-tool-btn[data-lab-tool="code_excel_themes"]').forEach(btn => {
btn.addEventListener("click", () => setTimeout(drawLabCodeExcelThemesCanvas, 20));
});
drawLabAspectCropSimCanvas();
const selStandBaseEl = document.getElementById("fltCatStandBaseShape");
if (selStandBaseEl) {
selStandBaseEl.addEventListener("change", () => {
virtualRenderLimit = 100;
renderCatalog();
});
}
const selAspectModeEl = document.getElementById("selLabAspectCropMode");
const selAspectHostEl = document.getElementById("selLabAspectHostDiag");
const cnvAspectSimEl = document.getElementById("cnvLabAspectCropSim");
const btnAspectFsEl = document.getElementById("btnLabAspectCropFs");
if (selAspectModeEl) selAspectModeEl.addEventListener("change", drawLabAspectCropSimCanvas);
if (selAspectHostEl) selAspectHostEl.addEventListener("change", drawLabAspectCropSimCanvas);
if (btnAspectFsEl && cnvAspectSimEl) {
btnAspectFsEl.addEventListener("click", () => {
try { if (cnvAspectSimEl.requestFullscreen) cnvAspectSimEl.requestFullscreen(); } catch(e) {}
});
}
if (cnvAspectSimEl) {
cnvAspectSimEl.addEventListener("click", () => {
const modes = ["crop_245", "cs2_stretched", "cs2_blackbars", "uw_21_9", "dual_int4x", "native_16_9"];
const sel = document.getElementById("selLabAspectCropMode");
if (sel) {
const idx = modes.indexOf(sel.value);
sel.value = modes[(idx + 1) % modes.length];
drawLabAspectCropSimCanvas();
}
});
}
document.querySelectorAll('.lab-tool-btn[data-lab-tool="aspect_crop_sim"]').forEach(btn => {
btn.addEventListener("click", () => setTimeout(drawLabAspectCropSimCanvas, 20));
});
drawLabGlowBleedDetectorCanvas();
const selBundledCableEl = document.getElementById("fltCatBundledCable");
if (selBundledCableEl) {
selBundledCableEl.addEventListener("change", () => {
virtualRenderLimit = 100;
renderCatalog();
});
}
const btnSelOnlyEl = document.getElementById("btnToggleSelectedOnlyFilter");
if (btnSelOnlyEl) {
btnSelOnlyEl.addEventListener("click", toggleSelectedOnlyCatalogFilter);
}
const selGlowModeEl = document.getElementById("selLabGlowMode");
const cnvGlowEl = document.getElementById("cnvLabGlowBleedDetector");
const btnGlowFsEl = document.getElementById("btnLabGlowFs");
if (selGlowModeEl) selGlowModeEl.addEventListener("change", drawLabGlowBleedDetectorCanvas);
if (btnGlowFsEl && cnvGlowEl) {
btnGlowFsEl.addEventListener("click", () => {
try { if (cnvGlowEl.requestFullscreen) cnvGlowEl.requestFullscreen(); } catch(e) {}
});
}
if (cnvGlowEl) {
cnvGlowEl.addEventListener("click", () => {
const modes = ["pure_dark_grid", "sim_ips_glow", "sim_bezel_bleed"];
const sel = document.getElementById("selLabGlowMode");
if (sel) {
const idx = modes.indexOf(sel.value);
sel.value = modes[(idx + 1) % modes.length];
drawLabGlowBleedDetectorCanvas();
}
});
}
document.querySelectorAll('.lab-tool-btn[data-lab-tool="glow_bleed_detector"]').forEach(btn => {
btn.addEventListener("click", () => setTimeout(drawLabGlowBleedDetectorCanvas, 20));
});
drawLabHdrAplClippingCanvas();
const selSimRigTierEl = document.getElementById("fltCatSimRigTier");
if (selSimRigTierEl) {
selSimRigTierEl.addEventListener("change", () => {
virtualRenderLimit = 100;
renderCatalog();
});
}
const selHdrAplWinEl = document.getElementById("selLabHdrAplWindow");
const cnvHdrAplEl = document.getElementById("cnvLabHdrAplClipping");
const btnHdrAplFsEl = document.getElementById("btnLabHdrAplFs");
if (selHdrAplWinEl) selHdrAplWinEl.addEventListener("change", drawLabHdrAplClippingCanvas);
if (btnHdrAplFsEl && cnvHdrAplEl) {
btnHdrAplFsEl.addEventListener("click", () => {
try { if (cnvHdrAplEl.requestFullscreen) cnvHdrAplEl.requestFullscreen(); } catch(e) {}
});
}
if (cnvHdrAplEl) {
cnvHdrAplEl.addEventListener("click", () => {
const wins = ["1", "5", "10", "25", "50", "100"];
const sel = document.getElementById("selLabHdrAplWindow");
if (sel) {
const idx = wins.indexOf(sel.value);
sel.value = wins[(idx + 1) % wins.length];
drawLabHdrAplClippingCanvas();
}
});
}
document.querySelectorAll('.lab-tool-btn[data-lab-tool="hdr_apl_clipping"]').forEach(btn => {
btn.addEventListener("click", () => setTimeout(drawLabHdrAplClippingCanvas, 20));
});
drawLabSmoothPursuitTrainerCanvas();
const selSmartAutonEl = document.getElementById("fltCatSmartAutonomous");
if (selSmartAutonEl) {
selSmartAutonEl.addEventListener("change", () => {
virtualRenderLimit = 100;
renderCatalog();
});
}
const btnCopyFavMdEl = document.getElementById("btnCopyFavoritesMarkdown");
if (btnCopyFavMdEl) {
btnCopyFavMdEl.addEventListener("click", copyFavoritesListMarkdown);
}
const selPursuitSpdEl = document.getElementById("selLabPursuitSpeed");
const btnPursuitResetEl = document.getElementById("btnLabPursuitResetScore");
const cnvPursuitEl = document.getElementById("cnvLabSmoothPursuitTrainer");
const btnPursuitFsEl = document.getElementById("btnLabPursuitFs");
if (selPursuitSpdEl) selPursuitSpdEl.addEventListener("change", drawLabSmoothPursuitTrainerCanvas);
if (btnPursuitResetEl) {
btnPursuitResetEl.addEventListener("click", () => {
pursuitTotalFrames = 0;
pursuitHitFrames = 0;
showToast("Счётчик точности трекинга сброшен!");
});
}
if (btnPursuitFsEl && cnvPursuitEl) {
btnPursuitFsEl.addEventListener("click", () => {
try { if (cnvPursuitEl.requestFullscreen) cnvPursuitEl.requestFullscreen(); } catch(e) {}
});
}
if (cnvPursuitEl) {
cnvPursuitEl.addEventListener("mousemove", e => {
const rect = cnvPursuitEl.getBoundingClientRect();
if (rect.width > 0 && rect.height > 0) {
pursuitMouseX = ((e.clientX - rect.left) / rect.width) * cnvPursuitEl.width;
pursuitMouseY = ((e.clientY - rect.top) / rect.height) * cnvPursuitEl.height;
}
});
cnvPursuitEl.addEventListener("click", drawLabSmoothPursuitTrainerCanvas);
}
document.querySelectorAll('.lab-tool-btn[data-lab-tool="smooth_pursuit_trainer"]').forEach(btn => {
btn.addEventListener("click", () => setTimeout(drawLabSmoothPursuitTrainerCanvas, 20));
});
drawLabNineZoneTintCanvas();
function matchDirectLinkTypeFilter(r, dlVal) {
if (!dlVal || dlVal === "all") return true;
const stores = Array.isArray(r.stores) ? r.stores : [];
const urls = stores.map(s => String(s.url || "").toLowerCase());
const hasDnsProduct = urls.some(u => u.includes("dns-shop.ru/product/"));
const hasRetailRuDirect = urls.some(u =>
u.includes("dns-shop.ru/product/") ||
u.includes("regard.ru/product/") ||
u.includes("citilink.ru/product/") ||
u.includes("onlinetrade.ru/catalogue/")
);
const hasMarketplaceDirect = urls.some(u =>
u.includes("ozon.ru/product/") ||
u.includes("market.yandex.ru/") ||
u.includes("wildberries.ru/catalog/")
);
const hasAnyDirect = stores.length > 0 && urls.some(u => u.startsWith("http"));
if (dlVal === "dns_direct_card") return hasDnsProduct;
if (dlVal === "retail_ru_direct") return hasRetailRuDirect;
if (dlVal === "marketplace_direct") return hasMarketplaceDirect;
if (dlVal === "any_direct_card") return hasAnyDirect;
if (dlVal === "global_cn_nocard") return !hasAnyDirect;
return true;
}
function promptQuickEditRowPrice(id) {
const r = DB.catalog.find(x => x.id === id);
if (!r) return;
const dnsStore = (r.stores || []).find(s => String(s.url || "").includes("dns-shop.ru/product/"));
const storeHint = dnsStore
? `Прямая карточка ДНС: ${dnsStore.url}`
: ((r.stores && r.stores[0]) ? `Магазин: ${r.stores[0].name} (${r.stores[0].url})` : "Без привязки к рознице РФ (расчёт пошлины для CN/Global)");
const inputStr = window.prompt(
`Быстрая корректировка розничной цены для модели #${r.id} ${r.model}\n${storeHint}\n\nВведите актуальную цену в рублях (₽) — таможенная пошлина и итоговая сумма «на руки» пересчитаются автоматически (или введите 0 для сброса):`,
String(r.rub || 0)
);
if (inputStr === null) return;
const cleanNum = Number(String(inputStr).replace(/[^0-9.]/g, ""));
if (!Number.isFinite(cleanNum) || cleanNum <= 0) return;
const newRub = Math.round(cleanNum);
applyNewLivePriceToModel(r, newRub, dnsStore ? "ДНС вручную" : "вручную");
renderCatalog();
}
let labPixelWalkParity = 0;
let labPixelWalkAnimId = null;
let labPixelWalkDriftOffset = 0;
function drawLabPixelWalkInversionCanvas() {
const cnv = document.getElementById("cnvLabPixelWalkInversion");
if (!cnv) return;
const ctx = cnv.getContext("2d");
const w = cnv.width;
const h = cnv.height;
const patSel = (document.getElementById("selLabPixelWalkPattern") || {}).value || "checker_1x1";
const phaseSel = (document.getElementById("selLabPixelWalkPhase") || {}).value || "gray_127_0";
if (labPixelWalkAnimId) {
cancelAnimationFrame(labPixelWalkAnimId);
labPixelWalkAnimId = null;
}
const renderFrame = () => {
const imgData = ctx.createImageData(w, h);
const data = imgData.data;
const shift = (phaseSel === "drift_scroll") ? Math.floor(labPixelWalkDriftOffset) : labPixelWalkParity;
let hiR = 255, hiG = 255, hiB = 255;
let loR = 0, loG = 0, loB = 0;
let refR = 186, refG = 186, refB = 186; // ~2.2 gamma 50% luminance reference (~186 sRGB)
if (phaseSel === "dark_64_192") {
hiR = 192; hiG = 192; hiB = 192;
loR = 64; loG = 64; loB = 64;
refR = 142; refG = 142; refB = 142;
} else if (phaseSel === "green_magenta") {
hiR = 0; hiG = 235; hiB = 0;
loR = 235; loG = 0; loB = 235;
refR = 170; refG = 170; refB = 170;
}
const topHudH = 38;
const botHudH = 34;
for (let y = 0; y < h; y++) {
for (let x = 0; x < w; x++) {
const idx = (y * w + x) * 4;
if (y < topHudH || y >= h - botHudH) {
data[idx] = 15;
data[idx + 1] = 23;
data[idx + 2] = 42;
data[idx + 3] = 255;
continue;
}
let activePat = patSel;
if (patSel === "split_compare") {
const q = Math.floor((x / w) * 4);
if (q === 0) {
data[idx] = refR;
data[idx + 1] = refG;
data[idx + 2] = refB;
data[idx + 3] = 255;
continue;
} else if (q === 1) activePat = "checker_1x1";
else if (q === 2) activePat = "subpixel_v_stripe";
else activePat = "interlace_h_row";
}
let isHigh = false;
if (activePat === "checker_1x1") {
isHigh = ((x + y + shift) & 1) === 0;
} else if (activePat === "subpixel_v_stripe") {
isHigh = ((x + shift) & 1) === 0;
} else if (activePat === "interlace_h_row") {
isHigh = ((y + shift) & 1) === 0;
} else if (activePat === "dot_2h1v") {
isHigh = ((Math.floor((x + shift) / 2) + y) & 1) === 0;
}
if (isHigh) {
data[idx] = hiR;
data[idx + 1] = hiG;
data[idx + 2] = hiB;
} else {
data[idx] = loR;
data[idx + 1] = loG;
data[idx + 2] = loB;
}
data[idx + 3] = 255;
}
}
ctx.putImageData(imgData, 0, 0);
ctx.fillStyle = "#a7f3d0";
ctx.font = "bold 12px sans-serif";
ctx.fillText(`Стенд №42: Детектор Pixel Walk / Vcom Flicker — Паттерн: ${patSel} | Фаза: ${(shift & 1) ? "НЕЧЕТ (Odd)" : "ЧЁТ (Even)"}`, 14, 23);
if (patSel === "split_compare") {
const labels = [
"Зона 1: Референс 50% (Статика)",
"Зона 2: Шахматка 1×1 (Pixel Walk)",
"Зона 3: Колонки 1px (V-Stripe)",
"Зона 4: Строки 1px (Interlace)"
];
ctx.font = "bold 11px sans-serif";
for (let q = 0; q < 4; q++) {
const x0 = Math.round((w / 4) * q);
if (q > 0) {
ctx.strokeStyle = "#10b981";
ctx.lineWidth = 2;
ctx.beginPath();
ctx.moveTo(x0, topHudH);
ctx.lineTo(x0, h - botHudH);
ctx.stroke();
}
ctx.fillStyle = "rgba(15, 23, 42, 0.82)";
ctx.fillRect(x0 + 8, topHudH + 8, (w / 4) - 16, 22);
ctx.fillStyle = "#ecfdf5";
ctx.fillText(labels[q], x0 + 14, topHudH + 23);
}
}
ctx.fillStyle = "#cbd5e1";
ctx.font = "11px sans-serif";
ctx.fillText("Норма: паттерн выглядит ровным серым полем без дрожания. Брак Vcom / инверсии: заметное мерцание 30/60 Гц, зелёный/розовый отлив или бегущая сетка (клик по холсту меняет фазу).", 14, h - 12);
if (phaseSel === "drift_scroll") {
const panelEl = document.getElementById("divLabPanel_pixel_walk_inversion");
if (panelEl && !panelEl.classList.contains("hidden")) {
labPixelWalkDriftOffset += 0.15;
labPixelWalkAnimId = requestAnimationFrame(renderFrame);
}
}
};
renderFrame();
}
function matchWarrantyTierFilter(r, wtVal) {
if (!wtVal || wtVal === "all") return true;
const ptype = String(r.ptype || "").toUpperCase();
const brand = String(r.brand || "").toUpperCase();
const isOled = ptype.includes("OLED");
const stores = Array.isArray(r.stores) ? r.stores : [];
const urls = stores.map(s => String(s.url || "").toLowerCase());
const hasRetailRu = urls.some(u =>
u.includes("dns-shop.ru/product/") ||
u.includes("regard.ru/product/") ||
u.includes("citilink.ru/product/") ||
u.includes("onlinetrade.ru/catalogue/")
);
const isDnsOwnBrand = /(?:ARDOR|DEXP|KEYRON|ACELINE)/i.test(brand + " " + String(r.model || ""));
const is3yOledBrand = isOled && /(?:ASUS|MSI|GIGABYTE|DELL|ALIENWARE|SAMSUNG|LG|PHILIPS|AOC|CORSair|HYPERX)/i.test(brand);
if (wtVal === "oled_burnin_3y") return is3yOledBrand;
if (wtVal === "dns_own_brand_sc") return isDnsOwnBrand;
if (wtVal === "official_ru_retail") return hasRetailRu || isDnsOwnBrand;
if (wtVal === "crossborder_cn") return !hasRetailRu && !isDnsOwnBrand;
return true;
}
function exportUserPricesAndFavoritesJson() {
try {
const livePrices = JSON.parse(localStorage.getItem("monitor_db_live_prices") || "{}");
const favArr = Array.from(typeof favoriteIds !== "undefined" ? favoriteIds : []);
const cmpArr = Array.from(typeof compareIds !== "undefined" ? compareIds : []);
const payload = {
version: "",
exported_at: new Date().toISOString(),
total_catalog_models: DB.catalog.length,
custom_prices_count: Object.keys(livePrices).length,
live_prices: livePrices,
favorite_ids: favArr,
compare_ids: cmpArr
};
const blob = new Blob([JSON.stringify(payload, null, 2)], { type: "application/json;charset=utf-8" });
const url = URL.createObjectURL(blob);
const a = document.createElement("a");
a.href = url;
a.download = `monitor_db_user_prices_v17_71_${new Date().toISOString().slice(0, 10)}.json`;
document.body.appendChild(a);
a.click();
setTimeout(() => {
document.body.removeChild(a);
URL.revokeObjectURL(url);
}, 200);
} catch (err) {
alert("Не удалось экспортировать пользовательские цены: " + err.message);
}
}
function importUserPricesAndFavoritesJson(fileObj) {
if (!fileObj) return;
const reader = new FileReader();
reader.onload = (ev) => {
try {
const data = JSON.parse(String(ev.target.result || "{}"));
let appliedPrices = 0;
if (data.live_prices && typeof data.live_prices === "object") {
Object.entries(data.live_prices).forEach(([idStr, pInfo]) => {
const r = DB.catalog.find(x => x.id === Number(idStr));
if (r && pInfo && Number(pInfo.rub) > 0) {
applyNewLivePriceToModel(r, Number(pInfo.rub), "импорт JSON");
if (pInfo.updated) r._live_updated = pInfo.updated;
appliedPrices++;
}
});
}
if (Array.isArray(data.favorite_ids) && typeof favoriteIds !== "undefined") {
data.favorite_ids.forEach(fid => {
if (Number.isFinite(Number(fid))) favoriteIds.add(Number(fid));
});
try { localStorage.setItem("monitor_db_fav_ids", JSON.stringify(Array.from(favoriteIds))); } catch(e) {}
}
if (Array.isArray(data.compare_ids) && typeof compareIds !== "undefined") {
data.compare_ids.forEach(cid => {
if (Number.isFinite(Number(cid))) compareIds.add(Number(cid));
});
try { localStorage.setItem("monitor_db_compare_ids", JSON.stringify(Array.from(compareIds))); } catch(e) {}
}
renderCatalog();
if (typeof renderCompare === "function") renderCompare();
alert(`Импорт успешно завершён! Применено пользовательских цен: ${appliedPrices}, моделей в Избранном: ${typeof favoriteIds !== "undefined" ? favoriteIds.size : 0}.`);
} catch (err) {
alert("Ошибка чтения JSON-файла: " + err.message);
}
};
reader.readAsText(fileObj, "utf-8");
}
let labNearBlackShowOutlines = false;
function drawLabNearBlackCrushCanvas() {}
function buildFactoryServiceMenuGuideCardHtml(r) {
if (!r) return "";
const brand = String(r.brand || "").toUpperCase();
let comboTitle = "Универсальный метод OEM-скалеров Realtek / MStar (ARDOR / Titan Army / KTC / DEXP / Xiaomi)";
let stepsText = "1. Выключите монитор кнопкой питания. 2. Зажмите кнопку «M» (Меню) или наклон джойстика Влево/Вниз и, удерживая её, нажмите кнопку Включения. 3. Отпустите через 3 с и снова нажмите «Меню» — в углу появится техническое окно со строкой панели (например, BOE MV270QHM-NF5) и счётчиком Backlight Time (0h).";
if (brand.includes("LG")) {
comboTitle = "Скрытое сервисное меню LG UltraGear / UltraFine (Service Menu)";
stepsText = "1. Выключите монитор джойстиком. 2. Качните джойстик Влево 3 раза, затем Вправо 1 раз. 3. Включите монитор и откройте обычное меню Настроек — вместо стандартного OSD откроется инженерная таблица LG с графой «Total Power On Time» (должно быть 0–1 ч у нового экземпляра) и ревизией панели.";
} else if (brand.includes("SAMSUNG")) {
comboTitle = "Сервисный экран Samsung Odyssey (Control Stick Service Info)";
stepsText = "1. Включите монитор с активным видеосигналом. 2. Переведите яркость (Brightness) и контрастность (Contrast) ровно на значение «0» в меню. 3. Нажмите и удерживайте джойстик в положении Вниз (или Enter) в течение 5 секунд — появится сервисная карточка с графой «On Time: 0 Hr» и кодом матрицы.";
} else if (brand.includes("ASUS")) {
comboTitle = "Заводское меню ASUS ROG / TUF Gaming / ProArt (Factory Menu)";
stepsText = "1. Выключите монитор кнопкой питания. 2. Нажмите и удерживайте центральную кнопку джойстика (5-Way Controller) или вторую кнопку снизу и одновременно нажмите кнопку Включения. 3. В открывшемся меню выберите букву «F» — отобразится точная модель матрицы (AUO / BOE / LG / Samsung) и счётчик Backlight Hours.";
} else if (brand.includes("MSI")) {
comboTitle = "Инженерное меню MSI MPG / MAG / Optix (Navi Key Factory OSD)";
stepsText = "1. Выключите монитор кнопкой питания. 2. Зажмите джойстик Navi Key внутрь (или вниз) и, не отпуская, включите питание монитора. 3. После появления логотипа MSI откройте меню и перейдите на новую вкладку «F» в левом верхнем углу для проверки модели матрицы (LCM) и наработки подсветки.";
} else if (brand.includes("AOC") || brand.includes("PHILIPS")) {
comboTitle = "Сервисное меню AOC AGON / G-Series и Philips Evnia";
stepsText = "1. Выключите монитор кнопкой питания. 2. Зажмите крайнюю левую кнопку меню (или наклон джойстика влево) и включите монитор. 3. Откройте OSD — появится буква «F» (Factory Menu), где указана точная маркировка панели (TPM270 / BOE / CSOT) и время работы ламп подсветки.";
} else if (brand.includes("GIGABYTE")) {
comboTitle = "Сервисное меню GIGABYTE AORUS / M-Series / G-Series";
stepsText = "1. Выключите монитор. 2. Зажмите джойстик управления вверх (или влево) и нажмите кнопку питания, удерживая 4 секунды. 3. Нажмите джойстик для вызова OSD — в верхней части появится сервисный блок с наработкой часов (Time) и заводским кодом матрицы.";
} else if (brand.includes("BENQ")) {
comboTitle = "Сервисное меню BenQ ZOWIE / MOBIUZ / PD-Series";
stepsText = "1. Выключите монитор. 2. Зажмите 4-ю кнопку меню (рядом с кнопкой питания) и одновременно нажмите кнопку Включения. 3. После запуска нажмите 5-ю кнопку — откроется инженерная страница с версией скалера, вендором матрицы и счётчиком «Backlight On Time».";
} else if (brand.includes("ACER")) {
comboTitle = "Сервисное меню Acer Nitro / Predator";
stepsText = "1. Выключите монитор. 2. Зажмите верхнюю функциональную кнопку (Action Key 1) и включите питание. 3. После загрузки откройте меню и выберите иконку «F» в углу — вы увидите точный парт-номер установленной матрицы (Innolux / AUO / BOE) и счётчик часов работы.";
}
return `
<div class="mt-3 p-3.5 rounded-xl winui-info-callout">
<div class="flex flex-wrap items-center justify-between gap-2 mb-1.5">
<div class="font-extrabold text-teal-950 text-xs sm:text-sm flex items-center gap-1.5">
<span>Как проверить часы наработки (0 ч vs витрина) и точную матрицу в скрытом сервисном меню (Service OSD)</span>
</div>
<span class="px-2 py-0.5 rounded-full text-[10px] font-extrabold bg-teal-100 text-teal-900 border border-teal-400">Проверка в ПВЗ / ДНС за 15 сек</span>
</div>
<div class="text-[11px] font-bold text-teal-900 mb-1">${comboTitle}</div>
<p class="text-xs text-slate-700 leading-relaxed">${stepsText}</p>
<div class="mt-2 text-[11px] text-slate-600 bg-white border border-teal-200 rounded-lg px-2.5 py-1.5">
<b>На что смотреть в ДНС:</b> у абсолютно нового монитора со склада счётчик наработки (<span class="font-mono font-bold text-teal-900">Backlight Hours / Power On Time</span>) составляет <b>0–2 часа</b> (заводской прогон ОТК). Если счётчик показывает <b>150–1500+ часов</b> — перед вами витринный образец или возвратный монитор после 14-дневного теста!
</div>
</div>`;
}
function matchChassisColorFilter(r, ccVal) {
if (!ccVal || ccVal === "all") return true;
const hay = (String(r.model || "") + " " + String(r.reg || "") + " " + String(r.ergo || "") + " " + String(r.comm || "") + " " + String(r.osd || "")).toLowerCase();
const isWhite = /(?:white|ice|moonlight|белый|белом|белая|silver-white|-w|qrfw|qpw)/i.test(hay);
const isSilver = /(?:silver|серебр|алюмин|металл|g80sd|g60sd|g95sc|prodisplay|studio display|ultrasharp)/i.test(hay);
const hasRgb = /(?:ambiglow|mystic light|aura sync|rgb-подсветк|lightfx|sphere lighting|core lighting)/i.test(hay);
if (ccVal === "white_edition") return isWhite;
if (ccVal === "silver_metal") return isSilver;
if (ccVal === "rgb_gaming") return hasRgb;
if (ccVal === "stealth_black") return !isWhite && !isSilver;
return true;
}
function updateDnsDirectFilterButtonState() {
const btn = document.getElementById("btnQuickFilterDnsOnly");
const cntEl = document.getElementById("lblDnsDirectModelsCnt");
const selEl = document.getElementById("fltCatDirectLinkType");
if (cntEl && typeof DB !== "undefined" && Array.isArray(DB.catalog)) {
const dnsTotal = DB.catalog.filter(x => (x.stores || []).some(s => String(s.url || "").includes("dns-shop.ru/product/"))).length;
cntEl.textContent = String(dnsTotal);
}
if (btn && selEl) {
const isActive = selEl.value === "dns_direct_card";
btn.className = isActive
? "bg-orange-600 text-white border border-orange-700 px-2.5 py-0.5 rounded-lg font-extrabold shadow-xs transition"
: "bg-orange-50 hover:bg-orange-100 text-orange-950 border border-orange-300 px-2 py-0.5 rounded-lg font-bold transition";
}
}
let labFaldBloomMouseX = 480;
let labFaldBloomMouseY = 125;
let labFaldStarsEnabled = true;
let labFaldAnimId = null;
let labFaldScanPos = 0;
const labFaldStarCoords = Array.from({ length: 70 }, (_, idx) => ({
x: ((idx * 137 + 53) % 920) + 20,
y: ((idx * 89 + 41) % 166) + 42,
r: (idx % 3 === 0) ? 2 : 1,
b: 150 + (idx * 23) % 105
}));
function drawLabFaldCursorBloomCanvas() {}
function buildWin11HdrCalibrationAndAcmCardHtml(r) {
if (!r) return "";
const ptype = String(r.ptype || "").toUpperCase();
const isOled = ptype.includes("OLED");
const zones = Number(r.zones) || 0;
const isMiniLed = zones >= 96 || ptype.includes("MINI-LED") || ptype.includes("MINI LED");
const hdrPeak = Number(r.hdr) || Number(r.sdr_max) || 300;
const dci = Number(r.dci) || 78;
const slider1MinLum = (isOled || isMiniLed)
? "<b>0.000 нит</b> (ползунок до упора влево — абсолютный чёрный без свечения подложки)"
: "<b>0.050–0.120 нит</b> (остановите ползунок на шаге, где крест едва сливается с тёмно-серым фоном глобальной подсветки)";
const slider2PeakLum = (isOled || isMiniLed)
? `<b>${hdrPeak} нит</b> (выставьте ровно на паспортный пик ${hdrPeak} кд/м² в режиме TrueBlack / Peak 1000 без клиппинга)`
: `<b>${Math.max(300, hdrPeak)} нит</b> (для базового HDR без FALD лучше использовать SDR-режим, а в HDR выставить ${Math.max(300, hdrPeak)} нит)`;
const slider3FullFrame = isOled
? `<b>${Math.min(hdrPeak, 275)}–${Math.min(hdrPeak, 330)} нит</b> (учитывает срабатывание лимитера ABL на 100% белом поле OLED)`
: `<b>${hdrPeak} нит</b> (у ЖК-матриц без ABL полноэкранная яркость совпадает с пиковой ${hdrPeak} нит)`;
const acmAdvice = dci >= 88
? `Матрица обладает широким охватом (<b>${dci}% DCI-P3</b>). Чтобы кожа людей и иконки в Windows 11 SDR не были кислотно-перенасыщенными, либо включите режим <b>sRGB</b> в меню монитора, либо активируйте в Windows 11 (24H2+): <i>Параметры → Система → Дисплей → Управление цветом → Автоматическое управление цветом для приложений (ACM = Вкл)</i>.`
: `Матрица работает в близком к нативному охвате sRGB (~${dci}% DCI-P3) — цвета в SDR-приложениях и браузере отображаются натурально без дополнительной коррекции.`;
return `
<div class="mt-3 p-3.5 rounded-xl winui-info-callout">
<div class="flex flex-wrap items-center justify-between gap-2 mb-2">
<div class="font-extrabold text-sky-950 text-xs sm:text-sm flex items-center gap-1.5">
<span>Точные значения ползунков Windows 11 HDR Calibration и управление цветом (ACM) для ${r.model}</span>
</div>
<span class="px-2 py-0.5 rounded-full text-[10px] font-extrabold bg-sky-100 text-sky-900 border border-sky-300">Хоткей HDR: Win + Alt + B</span>
</div>
<div class="grid grid-cols-1 sm:grid-cols-3 gap-2 text-[11px] mb-2">
<div class="p-2 rounded-lg bg-white border border-sky-200">
<div class="font-bold text-sky-900">Ползунок 1: Мин. яркость (Black Level)</div>
<div class="text-slate-600 mt-0.5">${slider1MinLum}</div>
</div>
<div class="p-2 rounded-lg bg-white border border-sky-200">
<div class="font-bold text-sky-900">Ползунок 2: Пик яркости (Max Peak)</div>
<div class="text-slate-600 mt-0.5">${slider2PeakLum}</div>
</div>
<div class="p-2 rounded-lg bg-white border border-sky-200">
<div class="font-bold text-sky-900">Ползунок 3: Полный кадр (Full Frame)</div>
<div class="text-slate-600 mt-0.5">${slider3FullFrame}</div>
</div>
</div>
<div class="text-[11px] text-slate-700 bg-white border border-sky-200 rounded-lg px-2.5 py-1.5">
<b>Протокол защиты от перенасыщения SDR (Windows 11 ACM / sRGB Clamp):</b> ${acmAdvice}
</div>
</div>`;
}
function matchOsdSoftwareFilter(r, osdVal) {
if (!osdVal || osdVal === "all") return true;
const brand = String(r.brand || "").toUpperCase();
const hay = (String(r.osd || "") + " " + String(r.scaler_fw || "") + " " + String(r.comm || "") + " " + String(r.ports || "")).toLowerCase();
const hasVendorApp =
/(?:sidekick|gaming intelligence|displaywidget|onscreen control|g-menu|display manager|display kit|display pilot|control center|evnia precision)/i.test(hay) ||
/(?:GIGABYTE|MSI|ASUS|LG|AOC|DELL|ALIENWARE|BENQ|ACER|SAMSUNG|HUAWEI|LENOVO|HP)/i.test(brand);
const hasRemoteOrPuck = /(?:пульт|remote|s-switch|шайб|hotkey puck|tizen|webos|google tv)/i.test(hay);
const isEink = String(r.ptype || "").toUpperCase().includes("E-INK");
if (osdVal === "usb_vendor_app") return hasVendorApp && !isEink;
if (osdVal === "ddcci_twinkle") return !isEink && (Number(r.diag) || 27) >= 15;
if (osdVal === "hardware_remote_puck") return hasRemoteOrPuck;
return true;
}
let labSrgbP3ForceUnclamped = false;
function drawLabSrgbP3ClampCanvas() {
const cnv = document.getElementById("cnvLabSrgbP3Clamp");
if (!cnv) return;
const ctx = cnv.getContext("2d");
const w = cnv.width;
const h = cnv.height;
const sceneSel = (document.getElementById("selLabSrgbP3Scene") || {}).value || "skin_foliage";
ctx.fillStyle = "#0f172a";
ctx.fillRect(0, 0, w, h);
ctx.fillStyle = "#090d16";
ctx.fillRect(0, 0, w, 34);
ctx.fillRect(0, h - 30, w, 30);
ctx.fillStyle = "#f0abfc";
ctx.font = "bold 12px sans-serif";
ctx.fillText(`Стенд №45: Тест sRGB Clamp vs Wide-Gamut P3 (Контроль оттенков кожи и перенасыщения) — Режим: ${labSrgbP3ForceUnclamped ? "СИМУЛЯЦИЯ БЕЗ CLAMP (135% sRGB)" : "ЭТАЛОН sRGB (100%)"}`, 14, 21);
const swatches = (sceneSel === "memory_colors")
? [
{ name: "1. Портретная кожа (Warm Skin)", srgb: [216, 156, 132], unclamped: [248, 124, 96], desc: "Норма: мягкий бежево-персиковый. Брак без Clamp: кирпично-красный «солнечный ожог»." },
{ name: "2. Листва и трава (Natural Foliage)", srgb: [94, 148, 72], unclamped: [45, 198, 38], desc: "Норма: спокойный оливково-травяной. Брак без Clamp: ядовито-неоновый зелёный." },
{ name: "3. Дневное небо (Sky Blue)", srgb: [98, 138, 196], unclamped: [58, 118, 242], desc: "Норма: естественный небесно-голубой. Брак без Clamp: ультрамариновый синий." },
{ name: "4. Иконка YouTube / Red Primary", srgb: [220, 38, 38], unclamped: [255, 10, 20], desc: "Норма: насыщенный алый sRGB. Брак без Clamp: слепящий флуоресцентно-малиновый." }
]
: [
{ name: "1. Светлая кожа (ColorChecker #2)", srgb: [194, 150, 130], unclamped: [232, 118, 92], desc: "Эталон портретной ретуши: без sRGB Clamp уходит в красноту." },
{ name: "2. Тёмная кожа (ColorChecker #1)", srgb: [115, 82, 68], unclamped: [152, 60, 42], desc: "Глубокий коричнево-бежевый тон без бордового перекоса." },
{ name: "3. Оливковая листва (ColorChecker #4)", srgb: [87, 108, 67], unclamped: [46, 156, 34], desc: "Естественная хвоя и трава без радиоактивного зелёного свечения." },
{ name: "4. Индикатор P3 vs sRGB Red", srgb: [228, 52, 44], unclamped: [255, 12, 16], desc: "Разница между границей треугольника sRGB и вершиной DCI-P3." }
];
const padX = 18;
const topY = 42;
const cardW = Math.floor((w - padX * 2) / 4);
const cardH = h - 78;
swatches.forEach((sw, idx) => {
const x = padX + idx * cardW + 5;
const bw = cardW - 10;
ctx.fillStyle = "#1e293b";
ctx.fillRect(x, topY, bw, cardH);
if (sceneSel === "side_by_side_sim") {
const halfW = Math.floor((bw - 16) / 2);
ctx.fillStyle = `rgb(${sw.srgb[0]}, ${sw.srgb[1]}, ${sw.srgb[2]})`;
ctx.fillRect(x + 8, topY + 28, halfW, 92);
ctx.fillStyle = `rgb(${sw.unclamped[0]}, ${sw.unclamped[1]}, ${sw.unclamped[2]})`;
ctx.fillRect(x + 8 + halfW, topY + 28, halfW, 92);
ctx.fillStyle = "#0f172a";
ctx.font = "bold 10px sans-serif";
ctx.fillText("sRGB 100%", x + 14, topY + 44);
ctx.fillText("Без Clamp", x + 14 + halfW, topY + 44);
} else {
const rgb = labSrgbP3ForceUnclamped ? sw.unclamped : sw.srgb;
ctx.fillStyle = `rgb(${rgb[0]}, ${rgb[1]}, ${rgb[2]})`;
ctx.fillRect(x + 8, topY + 28, bw - 16, 92);
ctx.fillStyle = "rgba(15, 23, 42, 0.78)";
ctx.fillRect(x + 14, topY + 94, bw - 28, 20);
ctx.fillStyle = "#f8fafc";
ctx.font = "bold 10px monospace";
ctx.fillText(`RGB(${rgb[0]}, ${rgb[1]}, ${rgb[2]})`, x + 20, topY + 108);
}
ctx.fillStyle = "#f1f5f9";
ctx.font = "bold 11px sans-serif";
ctx.fillText(sw.name, x + 8, topY + 18);
ctx.fillStyle = "#cbd5e1";
ctx.font = "10px sans-serif";
const words = sw.desc.split(" ");
let line1 = "", line2 = "";
words.forEach(wd => {
if ((line1 + " " + wd).length <= 34) line1 += (line1 ? " " : "") + wd;
else line2 += (line2 ? " " : "") + wd;
});
ctx.fillText(line1, x + 8, topY + 136);
if (line2) ctx.fillText(line2.slice(0, 38), x + 8, topY + 150);
});
ctx.fillStyle = "#94a3b8";
ctx.font = "11px sans-serif";
ctx.fillText("Если на вашем мониторе уже в режиме «ЭТАЛОН sRGB» лица выглядят красноватыми — включите профиль sRGB в OSD или функцию ACM в Windows 11.", 14, h - 10);
}
const selOsdSoftwareEl = document.getElementById("fltCatOsdSoftware");
if (selOsdSoftwareEl) {
selOsdSoftwareEl.addEventListener("change", () => {
virtualRenderLimit = 100;
renderCatalog();
});
}
const selSrgbP3SceneEl = document.getElementById("selLabSrgbP3Scene");
if (selSrgbP3SceneEl) selSrgbP3SceneEl.addEventListener("change", drawLabSrgbP3ClampCanvas);
const btnSrgbP3SimEl = document.getElementById("btnLabSrgbP3ToggleSim");
if (btnSrgbP3SimEl) {
btnSrgbP3SimEl.addEventListener("click", () => {
labSrgbP3ForceUnclamped = !labSrgbP3ForceUnclamped;
drawLabSrgbP3ClampCanvas();
});
}
const cnvSrgbP3El = document.getElementById("cnvLabSrgbP3Clamp");
if (cnvSrgbP3El) {
cnvSrgbP3El.addEventListener("click", () => {
labSrgbP3ForceUnclamped = !labSrgbP3ForceUnclamped;
drawLabSrgbP3ClampCanvas();
});
}
document.querySelectorAll('.lab-tool-btn[data-lab-tool="srgb_p3_clamp"]').forEach(btn => {
btn.addEventListener("click", () => setTimeout(drawLabSrgbP3ClampCanvas, 20));
});
drawLabSrgbP3ClampCanvas();
const selChassisColorEl = document.getElementById("fltCatChassisColor");
if (selChassisColorEl) {
selChassisColorEl.addEventListener("change", () => {
virtualRenderLimit = 100;
renderCatalog();
});
}
const btnQuickDnsEl = document.getElementById("btnQuickFilterDnsOnly");
if (btnQuickDnsEl) {
btnQuickDnsEl.addEventListener("click", () => {
const selDl = document.getElementById("fltCatDirectLinkType");
if (selDl) {
selDl.value = (selDl.value === "dns_direct_card") ? "all" : "dns_direct_card";
virtualRenderLimit = 100;
renderCatalog();
}
});
}
const selFaldProbeEl = document.getElementById("selLabFaldBloomProbe");
if (selFaldProbeEl) selFaldProbeEl.addEventListener("change", drawLabFaldCursorBloomCanvas);
const selFaldGridEl = document.getElementById("selLabFaldBloomGrid");
if (selFaldGridEl) selFaldGridEl.addEventListener("change", drawLabFaldCursorBloomCanvas);
const btnFaldStarsEl = document.getElementById("btnLabFaldBloomStars");
if (btnFaldStarsEl) {
btnFaldStarsEl.addEventListener("click", () => {
labFaldStarsEnabled = !labFaldStarsEnabled;
drawLabFaldCursorBloomCanvas();
});
}
const cnvFaldBloomEl = document.getElementById("cnvLabFaldCursorBloom");
if (cnvFaldBloomEl) {
cnvFaldBloomEl.addEventListener("mousemove", (ev) => {
const rect = cnvFaldBloomEl.getBoundingClientRect();
labFaldBloomMouseX = ((ev.clientX - rect.left) / Math.max(1, rect.width)) * cnvFaldBloomEl.width;
labFaldBloomMouseY = ((ev.clientY - rect.top) / Math.max(1, rect.height)) * cnvFaldBloomEl.height;
if (((document.getElementById("selLabFaldBloomProbe") || {}).value) !== "cross_scan") {
drawLabFaldCursorBloomCanvas();
}
});
}
document.querySelectorAll('.lab-tool-btn[data-lab-tool="fald_cursor_bloom"]').forEach(btn => {
btn.addEventListener("click", () => setTimeout(drawLabFaldCursorBloomCanvas, 20));
});
drawLabFaldCursorBloomCanvas();
const selWarrantyTierEl = document.getElementById("fltCatWarrantyTier");
if (selWarrantyTierEl) {
selWarrantyTierEl.addEventListener("change", () => {
virtualRenderLimit = 100;
renderCatalog();
});
}
const btnExpPricesEl = document.getElementById("btnExportUserPricesJson");
if (btnExpPricesEl) {
btnExpPricesEl.addEventListener("click", exportUserPricesAndFavoritesJson);
}
const btnImpPricesEl = document.getElementById("btnImportUserPricesJson");
const inpImpPricesFileEl = document.getElementById("inpImportUserPricesFile");
if (btnImpPricesEl && inpImpPricesFileEl) {
btnImpPricesEl.addEventListener("click", () => inpImpPricesFileEl.click());
inpImpPricesFileEl.addEventListener("change", (ev) => {
const f = ev.target.files && ev.target.files[0];
if (f) importUserPricesAndFavoritesJson(f);
inpImpPricesFileEl.value = "";
});
}
const selNearBlackModeEl = document.getElementById("selLabNearBlackMode");
if (selNearBlackModeEl) selNearBlackModeEl.addEventListener("change", drawLabNearBlackCrushCanvas);
const selNearBlackBgEl = document.getElementById("selLabNearBlackBg");
if (selNearBlackBgEl) selNearBlackBgEl.addEventListener("change", drawLabNearBlackCrushCanvas);
const btnNearBlackBlinkEl = document.getElementById("btnLabNearBlackBlink");
if (btnNearBlackBlinkEl) {
btnNearBlackBlinkEl.addEventListener("click", () => {
labNearBlackShowOutlines = !labNearBlackShowOutlines;
drawLabNearBlackCrushCanvas();
});
}
const cnvNearBlackCrushEl = document.getElementById("cnvLabNearBlackCrush");
if (cnvNearBlackCrushEl) {
cnvNearBlackCrushEl.addEventListener("click", () => {
labNearBlackShowOutlines = !labNearBlackShowOutlines;
drawLabNearBlackCrushCanvas();
});
}
document.querySelectorAll('.lab-tool-btn[data-lab-tool="near_black_crush"]').forEach(btn => {
btn.addEventListener("click", () => setTimeout(drawLabNearBlackCrushCanvas, 20));
});
drawLabNearBlackCrushCanvas();
const selDirectLinkTypeEl = document.getElementById("fltCatDirectLinkType");
if (selDirectLinkTypeEl) {
selDirectLinkTypeEl.addEventListener("change", () => {
virtualRenderLimit = 100;
renderCatalog();
});
}
const selPixelWalkPatEl = document.getElementById("selLabPixelWalkPattern");
if (selPixelWalkPatEl) selPixelWalkPatEl.addEventListener("change", drawLabPixelWalkInversionCanvas);
const selPixelWalkPhaseEl = document.getElementById("selLabPixelWalkPhase");
if (selPixelWalkPhaseEl) selPixelWalkPhaseEl.addEventListener("change", drawLabPixelWalkInversionCanvas);
const btnPixelWalkInvEl = document.getElementById("btnLabPixelWalkInvertPhase");
if (btnPixelWalkInvEl) {
btnPixelWalkInvEl.addEventListener("click", () => {
labPixelWalkParity = (labPixelWalkParity + 1) & 1;
drawLabPixelWalkInversionCanvas();
});
}
const cnvPixelWalkEl = document.getElementById("cnvLabPixelWalkInversion");
if (cnvPixelWalkEl) {
cnvPixelWalkEl.addEventListener("click", () => {
labPixelWalkParity = (labPixelWalkParity + 1) & 1;
drawLabPixelWalkInversionCanvas();
});
}
document.querySelectorAll('.lab-tool-btn[data-lab-tool="pixel_walk_inversion"]').forEach(btn => {
btn.addEventListener("click", () => setTimeout(drawLabPixelWalkInversionCanvas, 20));
});
drawLabPixelWalkInversionCanvas();
const selPortOrientEl = document.getElementById("fltCatPortOrientation");
if (selPortOrientEl) {
selPortOrientEl.addEventListener("change", () => {
virtualRenderLimit = 100;
renderCatalog();
});
}
const btnCompactRowsEl = document.getElementById("btnToggleCompactRows");
if (btnCompactRowsEl) {
btnCompactRowsEl.addEventListener("click", toggleCatalogCompactRowDensity);
}
const selNineZoneModeEl = document.getElementById("selLabNineZoneMode");
const cnvNineZoneEl = document.getElementById("cnvLabNineZoneTint");
const btnNineZoneFsEl = document.getElementById("btnLabNineZoneFs");
if (selNineZoneModeEl) selNineZoneModeEl.addEventListener("change", drawLabNineZoneTintCanvas);
if (btnNineZoneFsEl && cnvNineZoneEl) {
btnNineZoneFsEl.addEventListener("click", () => {
try { if (cnvNineZoneEl.requestFullscreen) cnvNineZoneEl.requestFullscreen(); } catch(e) {}
});
}
if (cnvNineZoneEl) {
cnvNineZoneEl.addEventListener("click", () => {
const modes = ["pure_d65_patches", "grey_50_patches", "sim_pink_green"];
const sel = document.getElementById("selLabNineZoneMode");
if (sel) {
const idx = modes.indexOf(sel.value);
sel.value = modes[(idx + 1) % modes.length];
drawLabNineZoneTintCanvas();
}
});
}
document.querySelectorAll('.lab-tool-btn[data-lab-tool="nine_zone_tint"]').forEach(btn => {
btn.addEventListener("click", () => setTimeout(drawLabNineZoneTintCanvas, 20));
});
setTimeout(applyFilterStateFromUrlHashIfPresent, 60);
const selLdTierEl = document.getElementById("fltCatLocalDimmingTier");
if (selLdTierEl) {
selLdTierEl.addEventListener("change", () => {
virtualRenderLimit = 100;
renderCatalog();
});
}
const chkHdr1000El = document.getElementById("chkCatHdr1000Plus");
if (chkHdr1000El) {
chkHdr1000El.addEventListener("change", () => {
virtualRenderLimit = 100;
renderCatalog();
});
}
const btnShareFltUrlEl = document.getElementById("btnShareFilterStateUrl");
if (btnShareFltUrlEl) {
btnShareFltUrlEl.addEventListener("click", copyShareableFilterStateUrl);
}
const selColHueModeEl = document.getElementById("selLabColorHueMode");
if (selColHueModeEl) {
selColHueModeEl.addEventListener("change", drawLabColorBlindHueCanvas);
}
const btnColHueNewEl = document.getElementById("btnLabColorHueNew");
if (btnColHueNewEl) {
btnColHueNewEl.addEventListener("click", () => {
lab29Seed++;
drawLabColorBlindHueCanvas();
});
}
const cnvColHueEl = document.getElementById("cnvLabColorBlindHue");
const btnColHueFsEl = document.getElementById("btnLabColorHueFs");
if (btnColHueFsEl && cnvColHueEl) {
btnColHueFsEl.addEventListener("click", () => {
try { if (cnvColHueEl.requestFullscreen) cnvColHueEl.requestFullscreen(); } catch(e) {}
});
}
if (cnvColHueEl) {
cnvColHueEl.addEventListener("click", e => {
const mode = String((document.getElementById("selLabColorHueMode") || {}).value || "hue_grid_find");
if (mode === "hue_grid_find") {
const rect = cnvColHueEl.getBoundingClientRect();
const mx = ((e.clientX - rect.left) / Math.max(1, rect.width)) * cnvColHueEl.width;
const my = ((e.clientY - rect.top) / Math.max(1, rect.height)) * cnvColHueEl.height;
const cols = 8, rows = 3;
const cellW = Math.floor((cnvColHueEl.width - 48) / cols);
const cellH = Math.floor((cnvColHueEl.height - 52) / rows);
const c = Math.floor((mx - 24) / cellW);
const r = Math.floor((my - 36) / cellH);
if (r === lab29OddRow && c === lab29OddCol) {
lab29Score++;
lab29Seed++;
showToast(`Точно! Отличающийся оттенок найден (Серия: ${lab29Score})`);
} else {
lab29Score = 0;
lab29Seed++;
showToast("Промах! Сгенерирован новый цветовой паттерн.");
}
drawLabColorBlindHueCanvas();
} else {
lab29Seed++;
drawLabColorBlindHueCanvas();
}
});
}
document.querySelectorAll('.lab-tool-btn[data-lab-tool="color_blind_hue"]').forEach(btn => {
btn.addEventListener("click", () => setTimeout(drawLabColorBlindHueCanvas, 20));
});
drawLabColorBlindHueCanvas();
const selConsoleReadyEl = document.getElementById("fltCatConsoleReady");
if (selConsoleReadyEl) {
selConsoleReadyEl.addEventListener("change", () => {
virtualRenderLimit = 100;
renderCatalog();
});
}
const chkMacRetinaEl = document.getElementById("chkCatMacHidpiRetina");
if (chkMacRetinaEl) {
chkMacRetinaEl.addEventListener("change", () => {
virtualRenderLimit = 100;
renderCatalog();
});
}
const btnExpCsvEl = document.getElementById("btnExportFilteredCsv");
if (btnExpCsvEl) {
btnExpCsvEl.addEventListener("click", exportFilteredCohortToCsvFile);
}
const selAimModeEl = document.getElementById("selLabAimTrackMode");
if (selAimModeEl) {
selAimModeEl.addEventListener("change", () => {
resetLab28AimStats();
drawLabAimFrametimeCanvas();
startLab28AimFrametimeLoop();
});
}
const btnAimResetEl = document.getElementById("btnLabAimResetStats");
if (btnAimResetEl) {
btnAimResetEl.addEventListener("click", () => {
resetLab28AimStats();
showToast("Статистика точности трекинга и счётчик фризов сброшены.");
});
}
const cnvAimEl = document.getElementById("cnvLabAimFrametime");
const btnAimFsEl = document.getElementById("btnLabAimFs");
if (btnAimFsEl && cnvAimEl) {
btnAimFsEl.addEventListener("click", () => {
try { if (cnvAimEl.requestFullscreen) cnvAimEl.requestFullscreen(); } catch(e) {}
});
}
if (cnvAimEl) {
cnvAimEl.addEventListener("mousemove", e => {
const rect = cnvAimEl.getBoundingClientRect();
if (rect.width > 0 && rect.height > 0) {
lab28MouseX = ((e.clientX - rect.left) / rect.width) * cnvAimEl.width;
lab28MouseY = ((e.clientY - rect.top) / rect.height) * cnvAimEl.height;
}
});
cnvAimEl.addEventListener("click", () => {
const modes = ["strafe_fast", "lissajous_smooth", "micro_flick"];
const sel = document.getElementById("selLabAimTrackMode");
if (sel) {
const idx = modes.indexOf(sel.value);
sel.value = modes[(idx + 1) % modes.length];
resetLab28AimStats();
drawLabAimFrametimeCanvas();
startLab28AimFrametimeLoop();
}
});
}
document.querySelectorAll('.lab-tool-btn[data-lab-tool="aim_frametime"]').forEach(btn => {
btn.addEventListener("click", () => {
setTimeout(() => {
resetLab28AimStats();
drawLabAimFrametimeCanvas();
startLab28AimFrametimeLoop();
}, 20);
});
});
drawLabAimFrametimeCanvas();
const selAspectEl = document.getElementById("fltCatAspectRatio");
if (selAspectEl) {
selAspectEl.addEventListener("change", () => {
virtualRenderLimit = 100;
renderCatalog();
});
}
const chkBudget25kEl = document.getElementById("chkCatBestBudget25k");
if (chkBudget25kEl) {
chkBudget25kEl.addEventListener("change", () => {
virtualRenderLimit = 100;
renderCatalog();
});
}
const selPsuAplEl = document.getElementById("selLabPsuAplMode");
if (selPsuAplEl) {
selPsuAplEl.addEventListener("change", () => {
drawLabPsuAplTortureCanvas();
startLab27PsuAplLoop();
});
}
const btnPsuAplPauseEl = document.getElementById("btnLabPsuAplPause");
if (btnPsuAplPauseEl) {
btnPsuAplPauseEl.addEventListener("click", () => {
lab27PsuAplPaused = !lab27PsuAplPaused;
btnPsuAplPauseEl.textContent = lab27PsuAplPaused ? "Продолжить" : "Пауза / Старт";
if (!lab27PsuAplPaused) startLab27PsuAplLoop();
});
}
const cnvPsuAplEl = document.getElementById("cnvLabPsuAplTorture");
const btnPsuAplFsEl = document.getElementById("btnLabPsuAplFs");
if (btnPsuAplFsEl && cnvPsuAplEl) {
btnPsuAplFsEl.addEventListener("click", () => {
try { if (cnvPsuAplEl.requestFullscreen) cnvPsuAplEl.requestFullscreen(); } catch(e) {}
});
}
if (cnvPsuAplEl) {
cnvPsuAplEl.addEventListener("click", () => {
const modes = ["coil_hstripes", "apl_jump_cycle", "checker_dense", "split_static_ref"];
const sel = document.getElementById("selLabPsuAplMode");
if (sel) {
const idx = modes.indexOf(sel.value);
sel.value = modes[(idx + 1) % modes.length];
drawLabPsuAplTortureCanvas();
startLab27PsuAplLoop();
}
});
}
document.querySelectorAll('.lab-tool-btn[data-lab-tool="psu_apl_torture"]').forEach(btn => {
btn.addEventListener("click", () => {
setTimeout(() => {
drawLabPsuAplTortureCanvas();
startLab27PsuAplLoop();
}, 20);
});
});
drawLabPsuAplTortureCanvas();
const btnExpSingleHtmlEl = document.getElementById("btnModalExportSingleReportHtml");
if (btnExpSingleHtmlEl) {
btnExpSingleHtmlEl.addEventListener("click", () => {
const cur = DB.catalog.find(x => x.id === currentModalModelId);
if (!cur) return;
const docHtml = buildSingleMonitorPrintableHtmlDossier(cur);
const safeName = String(cur.model || "monitor").replace(/[^a-zA-Z0-9_-]+/g, "_");
const blob = new Blob([docHtml], { type: "text/html;charset=utf-8" });
const url = URL.createObjectURL(blob);
const a = document.createElement("a");
a.href = url;
a.download = `passport_${safeName}_id${cur.id}.html`;
document.body.appendChild(a);
a.click();
setTimeout(() => {
document.body.removeChild(a);
URL.revokeObjectURL(url);
}, 200);
showToast(`Автономный HTML-паспорт для ${cur.model} сохранён!`);
});
}
const selDimNightEl = document.getElementById("fltCatDimmingNight");
if (selDimNightEl) {
selDimNightEl.addEventListener("change", () => {
virtualRenderLimit = 100;
renderCatalog();
});
}
const chkExt360El = document.getElementById("chkCatExtremeHz360Plus");
if (chkExt360El) {
chkExt360El.addEventListener("change", () => {
virtualRenderLimit = 100;
renderCatalog();
});
}
const selNearBlackEl = document.getElementById("selLabNearBlackMode");
if (selNearBlackEl) {
selNearBlackEl.addEventListener("change", drawLabNearBlackBandingCanvas);
}
const cnvNearBlackEl = document.getElementById("cnvLabNearBlackBanding");
const btnNearBlackFsEl = document.getElementById("btnLabNearBlackFs");
if (btnNearBlackFsEl && cnvNearBlackEl) {
btnNearBlackFsEl.addEventListener("click", () => {
try { if (cnvNearBlackEl.requestFullscreen) cnvNearBlackEl.requestFullscreen(); } catch(e) {}
});
}
if (cnvNearBlackEl) {
cnvNearBlackEl.addEventListener("click", () => {
const modes = ["split_1_12", "grey_5", "grey_2", "grey_10"];
const sel = document.getElementById("selLabNearBlackMode");
if (sel) {
const idx = modes.indexOf(sel.value);
sel.value = modes[(idx + 1) % modes.length];
drawLabNearBlackBandingCanvas();
}
});
}
document.querySelectorAll('.lab-tool-btn[data-lab-tool="near_black_banding"]').forEach(btn => {
btn.addEventListener("click", () => setTimeout(drawLabNearBlackBandingCanvas, 20));
});
drawLabNearBlackBandingCanvas();
const btnPrevStEl = document.getElementById("btnLabPrevStand");
if (btnPrevStEl) {
btnPrevStEl.addEventListener("click", () => stepLabStandByDelta(-1));
}
const btnNextStEl = document.getElementById("btnLabNextStand");
if (btnNextStEl) {
btnNextStEl.addEventListener("click", () => stepLabStandByDelta(1));
}
const btnAutoTourEl = document.getElementById("btnLabAutoTour");
if (btnAutoTourEl) {
btnAutoTourEl.addEventListener("click", () => {
if (labAutoTourTimer) {
clearInterval(labAutoTourTimer);
labAutoTourTimer = null;
btnAutoTourEl.textContent = "Авто-тур по 45 стендам";
showToast("Авто-тур по стендам остановлен.");
} else {
btnAutoTourEl.textContent = "Стоп авто-тура";
showToast("Запущен авто-тур по всем 45 тестовым стендам (каждые 2.2 сек)!");
stepLabStandByDelta(1);
labAutoTourTimer = setInterval(() => {
stepLabStandByDelta(1);
}, 2200);
}
});
}
document.addEventListener("keydown", e => {
const secTests = document.getElementById("secTests");
if (!secTests || secTests.classList.contains("hidden")) return;
if (e.target && (e.target.tagName === "INPUT" || e.target.tagName === "TEXTAREA" || e.target.tagName === "SELECT")) return;
if (e.key === "[") { e.preventDefault(); stepLabStandByDelta(-1); }
else if (e.key === "]") { e.preventDefault(); stepLabStandByDelta(1); }
});
const selCurvatureEl = document.getElementById("fltCatCurvatureType");
if (selCurvatureEl) {
selCurvatureEl.addEventListener("change", () => {
virtualRenderLimit = 100;
renderCatalog();
});
}
const chkBrightAgEl = document.getElementById("chkCatBrightRoomAntiGlare");
if (chkBrightAgEl) {
chkBrightAgEl.addEventListener("change", () => {
virtualRenderLimit = 100;
renderCatalog();
});
}
const selStarModeEl = document.getElementById("selLabStarfieldMode");
if (selStarModeEl) {
selStarModeEl.addEventListener("change", () => drawLabFaldStarfieldCanvas());
}
const selStarDensEl = document.getElementById("selLabStarfieldDensity");
if (selStarDensEl) {
selStarDensEl.addEventListener("change", () => drawLabFaldStarfieldCanvas());
}
const cnvStarEl = document.getElementById("cnvLabFaldStarfield");
const btnStarFsEl = document.getElementById("btnLabStarfieldFs");
if (btnStarFsEl && cnvStarEl) {
btnStarFsEl.addEventListener("click", () => {
try { if (cnvStarEl.requestFullscreen) cnvStarEl.requestFullscreen(); } catch(e) {}
});
}
if (cnvStarEl) {
cnvStarEl.addEventListener("click", () => {
const modes = ["starfield_comet", "corner_jump", "subtitles_halo"];
const sel = document.getElementById("selLabStarfieldMode");
if (sel) {
const idx = modes.indexOf(sel.value);
sel.value = modes[(idx + 1) % modes.length];
drawLabFaldStarfieldCanvas();
}
});
}
document.querySelectorAll('.lab-tool-btn[data-lab-tool="fald_starfield"]').forEach(btn => {
btn.addEventListener("click", () => {
setTimeout(() => {
drawLabFaldStarfieldCanvas();
startLab25StarfieldLoop();
}, 20);
});
});
drawLabFaldStarfieldCanvas();
const btnCmpTwinsEl = document.getElementById("btnModalCompareAllTwins");
if (btnCmpTwinsEl) {
btnCmpTwinsEl.addEventListener("click", () => {
const cur = DB.catalog.find(x => x.id === currentModalModelId);
if (!cur) return;
const twins = findAllRevisionsAndRegionalTwins(cur);
if (!twins.length) {
const peer = findBestCheaperPeerMonitor(cur);
if (peer) twins.push(peer);
}
if (!twins.length) {
showToast("ℹДля этой модели не найдено других ревизий или клонов в базе.");
return;
}
compareIds.add(cur.id);
twins.forEach(t => compareIds.add(t.id));
updateCompareCount();
renderCatalog();
renderCompare();
const md = document.getElementById("mdlDetail");
if (md) { md.classList.add("hidden"); md.classList.remove("flex"); }
const tabBtn3 = document.querySelector('.tab-btn[data-target="secCompare"]') || document.querySelector('.tab-btn[data-tab="compare"]');
if (tabBtn3) tabBtn3.click();
showToast(`В сравнение добавлена модель ${cur.model} и её близнецы/ревизии (${twins.length} шт.)!`);
});
}
const selVideoBwEl = document.getElementById("fltCatVideoBandwidth");
if (selVideoBwEl) {
selVideoBwEl.addEventListener("change", () => {
virtualRenderLimit = 100;
renderCatalog();
});
}
const chkWideGamutEl = document.getElementById("chkCatWideGamutPrint");
if (chkWideGamutEl) {
chkWideGamutEl.addEventListener("change", () => {
virtualRenderLimit = 100;
renderCatalog();
});
}
const chkOnly2026El = document.getElementById("chkCatOnly2026");
if (chkOnly2026El) {
chkOnly2026El.addEventListener("change", () => {
virtualRenderLimit = 100;
renderCatalog();
});
}
const btnRandTopEl = document.getElementById("btnRandomTopMonitor");
if (btnRandTopEl) {
btnRandTopEl.addEventListener("click", () => {
const pool = (window._lastFilteredCatalog && window._lastFilteredCatalog.length)
? window._lastFilteredCatalog.filter(x => String(x.tier || "").startsWith("S"))
: DB.catalog.filter(x => String(x.tier || "").startsWith("S"));
const targetPool = pool.length ? pool : (window._lastFilteredCatalog && window._lastFilteredCatalog.length ? window._lastFilteredCatalog : DB.catalog);
const pick = targetPool[Math.floor(Math.random() * targetPool.length)];
if (pick) {
openModelModal(pick.id);
showToast(`Случайный топ-монитор: ${pick.brand} ${pick.model} (${pick.tier}, ${pick.hand.toLocaleString("ru-RU")} ₽)!`);
}
});
}
const selRulerDiagEl = document.getElementById("selLabRulerMyDiag");
if (selRulerDiagEl) {
selRulerDiagEl.addEventListener("change", drawLabRealSizeRulerCanvas);
}
const selRulerModeEl = document.getElementById("selLabRulerOverlay");
if (selRulerModeEl) {
selRulerModeEl.addEventListener("change", drawLabRealSizeRulerCanvas);
}
const cnvRulerEl = document.getElementById("cnvLabRealSizeRuler");
const btnRulerFsEl = document.getElementById("btnLabRulerFs");
if (btnRulerFsEl && cnvRulerEl) {
btnRulerFsEl.addEventListener("click", () => {
try { if (cnvRulerEl.requestFullscreen) cnvRulerEl.requestFullscreen(); } catch(e) {}
});
}
if (cnvRulerEl) {
cnvRulerEl.addEventListener("click", () => {
const modes = ["sizes_compare", "a4_card", "esports_24"];
const sel = document.getElementById("selLabRulerOverlay");
if (sel) {
const idx = modes.indexOf(sel.value);
sel.value = modes[(idx + 1) % modes.length];
drawLabRealSizeRulerCanvas();
}
});
}
document.querySelectorAll('.lab-tool-btn[data-lab-tool="real_size_ruler"]').forEach(btn => {
btn.addEventListener("click", () => setTimeout(drawLabRealSizeRulerCanvas, 20));
});
drawLabRealSizeRulerCanvas();
const selPipPbpEl = document.getElementById("fltCatPipPbpMode");
if (selPipPbpEl) {
selPipPbpEl.addEventListener("change", () => {
virtualRenderLimit = 100;
renderCatalog();
});
}
const chkSilentFanEl = document.getElementById("chkCatSilentFanless");
if (chkSilentFanEl) {
chkSilentFanEl.addEventListener("change", () => {
virtualRenderLimit = 100;
renderCatalog();
});
}
const selBitPalEl = document.getElementById("selLabBitRampPalette");
if (selBitPalEl) {
selBitPalEl.addEventListener("change", drawLabBitDepthRampCanvas);
}
const selBitQuantEl = document.getElementById("selLabBitQuantMode");
if (selBitQuantEl) {
selBitQuantEl.addEventListener("change", drawLabBitDepthRampCanvas);
}
const cnvBitRampEl = document.getElementById("cnvLabBitDepthRamp");
const btnBitRampFsEl = document.getElementById("btnLabBitRampFs");
if (btnBitRampFsEl && cnvBitRampEl) {
btnBitRampFsEl.addEventListener("click", () => {
try { if (cnvBitRampEl.requestFullscreen) cnvBitRampEl.requestFullscreen(); } catch(e) {}
});
}
if (cnvBitRampEl) {
cnvBitRampEl.addEventListener("click", () => {
const pals = ["night_sky", "sunset", "dark_fog", "emerald"];
const sel = document.getElementById("selLabBitRampPalette");
if (sel) {
const idx = pals.indexOf(sel.value);
sel.value = pals[(idx + 1) % pals.length];
drawLabBitDepthRampCanvas();
}
});
}
document.querySelectorAll('.lab-tool-btn[data-lab-tool="bit_depth_ramp"]').forEach(btn => {
btn.addEventListener("click", () => setTimeout(drawLabBitDepthRampCanvas, 20));
});
drawLabBitDepthRampCanvas();
const btnForumPostEl = document.getElementById("btnModalCopyForumPost");
if (btnForumPostEl) {
btnForumPostEl.addEventListener("click", () => {
const cur = DB.catalog.find(x => x.id === currentModalModelId);
if (!cur) return;
const postTxt = buildMonitorForumAndTelegramPostText(cur);
try {
if (navigator.clipboard && navigator.clipboard.writeText) {
navigator.clipboard.writeText(postTxt);
}
} catch(e) {}
showToast(`Карточка ${cur.brand} ${cur.model} (Markdown + BBCode для 4PDA / IXBT / TG) скопирована в буфер обмена!`);
});
}
const selVesaMountEl = document.getElementById("fltCatVesaMount");
if (selVesaMountEl) {
selVesaMountEl.addEventListener("change", () => {
virtualRenderLimit = 100;
renderCatalog();
});
}
const chkBfiStrobeEl = document.getElementById("chkCatOnlyBfiStrobe");
if (chkBfiStrobeEl) {
chkBfiStrobeEl.addEventListener("change", () => {
virtualRenderLimit = 100;
renderCatalog();
});
}
const btnReactStartEl = document.getElementById("btnLabReactionStart");
if (btnReactStartEl) {
btnReactStartEl.addEventListener("click", triggerLabReactionTestClick);
}
const btnReactResetEl = document.getElementById("btnLabReactionReset");
if (btnReactResetEl) {
btnReactResetEl.addEventListener("click", () => {
if (lab22ReactionTimer) { clearTimeout(lab22ReactionTimer); lab22ReactionTimer = null; }
lab22ReactionState = "idle";
lab22ReactionHistoryMs = [185];
drawLabReactionLagCanvas();
});
}
const cnvReactEl = document.getElementById("cnvLabReactionLag");
if (cnvReactEl) {
cnvReactEl.addEventListener("mousedown", triggerLabReactionTestClick);
}
const btnReactFsEl = document.getElementById("btnLabReactionFs");
if (btnReactFsEl && cnvReactEl) {
btnReactFsEl.addEventListener("click", () => {
try { if (cnvReactEl.requestFullscreen) cnvReactEl.requestFullscreen(); } catch(e) {}
});
}
document.querySelectorAll('.lab-tool-btn[data-lab-tool="reaction_lag"]').forEach(btn => {
btn.addEventListener("click", () => setTimeout(drawLabReactionLagCanvas, 20));
});
drawLabReactionLagCanvas();
const selUsbCPdEl = document.getElementById("fltCatUsbCPdWatt");
if (selUsbCPdEl) {
selUsbCPdEl.addEventListener("change", () => {
virtualRenderLimit = 100;
renderCatalog();
});
}
const chkRetailPixEl = document.getElementById("chkCatRetailPixelCheck");
if (chkRetailPixEl) {
chkRetailPixEl.addEventListener("change", () => {
virtualRenderLimit = 100;
renderCatalog();
});
}
const selFontScaleEl = document.getElementById("selLabFontScalePct");
if (selFontScaleEl) {
selFontScaleEl.addEventListener("change", drawLabFontScalingPpiCanvas);
}
const selSubpModeEl = document.getElementById("selLabSubpixelMode");
if (selSubpModeEl) {
selSubpModeEl.addEventListener("change", drawLabFontScalingPpiCanvas);
}
const btnFontFsEl = document.getElementById("btnLabFontScalingFs");
const cnvFontEl = document.getElementById("cnvLabFontScalingPpi");
if (btnFontFsEl && cnvFontEl) {
btnFontFsEl.addEventListener("click", () => {
try { if (cnvFontEl.requestFullscreen) cnvFontEl.requestFullscreen(); } catch(e) {}
});
}
if (cnvFontEl) {
cnvFontEl.addEventListener("click", () => {
const scales = ["100", "125", "150", "175", "200"];
const sel = document.getElementById("selLabFontScalePct");
if (sel) {
const curIdx = scales.indexOf(sel.value);
sel.value = scales[(curIdx + 1) % scales.length];
drawLabFontScalingPpiCanvas();
}
});
}
document.querySelectorAll('.lab-tool-btn[data-lab-tool="font_scaling_ppi"]').forEach(btn => {
btn.addEventListener("click", () => setTimeout(drawLabFontScalingPpiCanvas, 20));
});
drawLabFontScalingPpiCanvas();
const btnCmpCheaperEl = document.getElementById("btnModalCompareCheaperPeer");
if (btnCmpCheaperEl) {
btnCmpCheaperEl.addEventListener("click", () => {
const cur = DB.catalog.find(x => x.id === currentModalModelId);
if (!cur) return;
const peer = findBestCheaperPeerMonitor(cur);
if (!peer) {
showToast("ℹЭта модель уже является одной из самых доступных в своём классе разрешения и герцовки!");
return;
}
compareIds.add(cur.id);
compareIds.add(peer.id);
updateCompareCount();
renderCatalog();
renderCompare();
const _md = document.getElementById("mdlDetail"); if (_md) { _md.classList.add("hidden"); _md.classList.remove("flex"); }
const tabBtn3 = document.querySelector('.tab-btn[data-target="secCompare"]');
if (tabBtn3) tabBtn3.click();
const savedRub = Math.max(0, (Number(cur.hand) || 0) - (Number(peer.hand) || 0));
showToast(`В сравнение добавлен лучший доступный аналог: ${peer.brand} ${peer.model} (дешевле на ${savedRub.toLocaleString("ru-RU")} ₽)!`);
});
}
const btnAblAutoEl = document.getElementById("btnLabAblAutoCycle");
if (btnAblAutoEl) {
btnAblAutoEl.addEventListener("click", () => {
if (ablAutoTimer) {
clearInterval(ablAutoTimer);
ablAutoTimer = null;
btnAblAutoEl.textContent = "Авто-цикл ступеней APL";
} else {
btnAblAutoEl.textContent = "Остановить авто-цикл";
ablAutoTimer = setInterval(() => {
ablStepIdx = (ablStepIdx + 1) % ABL_STEP_SEQ.length;
const sel = document.getElementById("selLabAblWindowPct");
if (sel) sel.value = String(ABL_STEP_SEQ[ablStepIdx]);
drawLabAblWindowSizerCanvas();
}, 1200);
}
});
}
const btnAblFsEl = document.getElementById("btnLabAblFullscreen");
const cnvAblEl = document.getElementById("cnvLabAblWindowSizer");
if (btnAblFsEl && cnvAblEl) {
btnAblFsEl.addEventListener("click", () => {
try { if (cnvAblEl.requestFullscreen) cnvAblEl.requestFullscreen(); } catch(e) {}
});
}
if (cnvAblEl) {
cnvAblEl.addEventListener("click", () => {
ablStepIdx = (ablStepIdx + 1) % ABL_STEP_SEQ.length;
const sel = document.getElementById("selLabAblWindowPct");
if (sel) sel.value = String(ABL_STEP_SEQ[ablStepIdx]);
drawLabAblWindowSizerCanvas();
});
}
document.querySelectorAll('.lab-tool-btn[data-lab-tool="abl_window_sizer"]').forEach(btn => {
btn.addEventListener("click", () => setTimeout(drawLabAblWindowSizerCanvas, 20));
});
drawLabAblWindowSizerCanvas();
const btnExpCmpTxtEl = document.getElementById("btnExportCompareSummaryTxt");
if (btnExpCmpTxtEl) {
btnExpCmpTxtEl.addEventListener("click", () => {
const txt = buildCompareSummaryCheatSheetText();
if (!txt) {
showToast("Сначала отметьте 2–4 монитора галочкой «Сравнить» в каталоге");
return;
}
try {
if (navigator.clipboard && navigator.clipboard.writeText) {
navigator.clipboard.writeText(txt);
}
} catch(e) {}
const blob = new Blob(["\uFEFF" + txt], { type: "text/plain;charset=utf-8" });
const a = document.createElement("a");
a.href = URL.createObjectURL(blob);
a.download = "compare_monitors_cheatsheet.txt";
a.click();
showToast("Шпаргалка сравнения мониторов (.txt) скачана и скопирована в буфер обмена!");
});
}
const cnvPhotoGrid = document.getElementById("cnvLabPixelGridPhoto");
if (cnvPhotoGrid) {
cnvPhotoGrid.addEventListener("click", e => {
const rect = cnvPhotoGrid.getBoundingClientRect ? cnvPhotoGrid.getBoundingClientRect() : { left: 0, top: 0, width: 960, height: 250 };
const scaleX = cnvPhotoGrid.width / Math.max(1, rect.width || 960);
const scaleY = cnvPhotoGrid.height / Math.max(1, rect.height || 250);
const cx = Math.round(((e.clientX || 480) - (rect.left || 0)) * scaleX);
const cy = Math.round(((e.clientY || 125) - (rect.top || 0)) * scaleY);
const sector = getSectorCodeFromCoords(cx, cy, cnvPhotoGrid.width, cnvPhotoGrid.height);
photoGridMarkers.push({ x: cx, y: cy, sector });
drawLabPixelGridPhotoCanvas();
showToast(`Поставлен фокус-маркер #${photoGridMarkers.length} в секторе ${sector}`);
});
}
const btnPhotoFs = document.getElementById("btnLabPhotoFullscreen");
if (btnPhotoFs && cnvPhotoGrid) {
btnPhotoFs.addEventListener("click", () => {
try { if (cnvPhotoGrid.requestFullscreen) cnvPhotoGrid.requestFullscreen(); } catch(e) {}
});
}
document.querySelectorAll('.lab-tool-btn[data-lab-tool="pixel_grid_photo"]').forEach(btn => {
btn.addEventListener("click", () => setTimeout(drawLabPixelGridPhotoCanvas, 20));
});
drawLabPixelGridPhotoCanvas();
document.getElementById("btnOpenManageDb").addEventListener("click", () => {
const m = document.getElementById("mdlManageDb");
m.classList.remove("hidden");
m.classList.add("flex");
});
document.getElementById("btnCloseManageDb").addEventListener("click", () => {
const m = document.getElementById("mdlManageDb");
m.classList.add("hidden");
m.classList.remove("flex");
});
document.getElementById("btnAddModelSubmit").addEventListener("click", () => {
const brand = document.getElementById("addBrand").value.trim();
const model = document.getElementById("addModel").value.trim();
if (!brand || !model) {
showToast("Укажите бренд и название модели!");
return;
}
const diag = Number(document.getElementById("addDiag").value) || 27;
const [res, cat] = document.getElementById("addRes").value.split("|");
const hzNum = Number(document.getElementById("addHz").value) || 240;
const ptype = document.getElementById("addPtype").value;
const pmodel = document.getElementById("addPmodel").value.trim() || "Паспортная матрица";
const tier = document.getElementById("addTier").value;
const gtg80 = Number(document.getElementById("addGtg80").value) || 1.5;
const rub = Number(document.getElementById("addRub").value) || 30000;
const reg = document.getElementById("addReg").value;
const year = Number(document.getElementById("addYear").value) || 2026;
const isRu = !reg.includes("CN");
const isOled = ptype.toUpperCase().includes("OLED");
const newId = Math.max(0, ...DB.catalog.map(x => x.id)) + 1;
const newEntry = {
id: newId,
brand,
model,
reg,
is_ru: isRu,
oem: `Платформа ${brand} (Добавлено пользователем)`,
year,
rel_date: `${year}`,
ver: "1. Лабораторный замер / Пользовательская запись",
tier,
use: "Универсальный игровой и рабочий профиль",
diag,
aspect: cat === "UW" ? "21:9" : "16:9",
res,
cat,
hz: String(hzNum),
max_hz: hzNum,
gtg80,
gtg100: Number((gtg80 * 1.45).toFixed(2)),
gtg_desc: `~${gtg80} мс GtG 80%`,
temp_drift: isOled ? "Нулевой температурный дрейф (0%)" : "Стабильный температурный профиль",
od: isOled ? "Не требуется (нативный отклик OLED)" : "Средний уровень (Level 2 / Fast)",
in_lag: "Задержка скалера (Signal Processing Lag): ~0.8 мс | Задержка алгоритма FALD: +0.5 мс",
vrr: `Диапазон VRR: 48–${hzNum} Гц (LFC <48 Гц) | Рецепт CRU: 65–${hzNum} Гц`,
bfi: "Поддержка аппаратного стробирования / высокой герцовки",
osd: "Прицел, таймер, счетчик FPS, высветление теней",
ptype,
pmodel,
subp: "Стандартная четкая структура субпикселей",
coat: "Полуматовое / Антибликовое",
spec_eye: "Hardware Low Blue Light (без мерцания ШИМ)",
bit_pwm: "10-bit | DC Dimming (0 Гц ШИМ)",
has_ld: isOled ? "Да (Попиксельное OLED)" : (ptype.includes("Mini-LED") ? "Да (Ковровый Mini-LED FALD)" : "Нет (Edge-lit)"),
zones: isOled ? 3686400 : (ptype.includes("Mini-LED") ? 1152 : 0),
fald: "Стабильный алгоритм локального диммирования",
scaler_fw: "Современный скалер с поддержкой DDC/CI",
cr: isOled ? 1500000 : (ptype.includes("VA") ? 4000 : 1200),
sdr_min: 20,
sdr_max: isOled ? 300 : 450,
sdr_desc: "Комфортный диапазон яркости SDR",
hdr: isOled ? 1000 : (ptype.includes("Mini-LED") ? 1200 : 400),
hdr_apl: isOled ? "2%: 1000 | 10%: 480 | 100%: 300 | RGB: 520 нит" : "2%: 1100 | 10%: 1150 | 100%: 850 | RGB: 950 нит",
hdr_full: "Окна APL: 2%: 1000 нит | 10%: 500 нит | 100% (ABL): 300 нит | Цветовая яркость чистых RGB: 520 нит",
pq_abl: "Точное следование кривой PQ EOTF",
glow: "Минимальный угловой Glow",
unif: "Хорошая заводская равномерность поля",
srgb: 100,
argb: 92,
dci: 98,
srgb_audit: "100% sRGB / 98% DCI-P3 | Аудит sRGB Clamp: яркость открыта, честная гамма 2.2",
calib: "Заводская калибровка Avg ΔE < 1.8",
ports: "2x HDMI 2.1, 1x DP 1.4/2.1, аудиовыход 3.5 мм",
alttab: "Быстрое переключение Alt+Tab",
console: "PS5 / Xbox Series X: 120Hz VRR",
spk: "Нет встроенных колонок (Только 3.5 мм аудиовыход)",
has_spk: false,
kvm: "Встроенный хаб / опционально",
has_kvm: false,
ergo: "Полная эргономика (Высота, наклон, поворот, Pivot, VESA 100x100)",
h_mm: "Мин. ~50 мм – Макс. ~170 мм над столом",
pwr: "SDR: ~32 Вт | HDR Пик: ~75 Вт",
box: "Кабель DP, кабель питания, документация",
comm: "Пользовательская модель (добавлена через панель управления базой)",
risk: isRu ? "Локальная розница без таможенной пошлины" : "Заказ из-за рубежа (с расчетом таможенной пошлины >200€)",
rub,
_base_rub: rub,
_base_usd: Math.round(rub / 94.5),
_base_cny: Math.round(rub / 13.2),
duty: 0,
hand: rub,
usd: Math.round(rub / 94.5),
cny: Math.round(rub / 13.2),
stores: [],
rev_url: "",
rev_auth: "Нет обзора (Ожидается тест)",
is_rev_pair: false,
};
DB.catalog.unshift(newEntry);
recalculateDutyAndCurrency();
syncAllDynamicStats();
renderCatalog();
renderReferenceSheets();
document.getElementById("mdlManageDb").classList.add("hidden");
document.getElementById("mdlManageDb").classList.remove("flex");
showToast(`Добавлена модель «${brand} ${model}»! Всего: ${DB.catalog.length} моделей, ${new Set(DB.catalog.map(x => x.brand)).size} брендов`);
});
const _el_btnModalDeleteModel = document.getElementById("btnModalDeleteModel"); if (_el_btnModalDeleteModel) _el_btnModalDeleteModel.addEventListener("click", () => {
if (!currentModalModelId) return;
const idx = DB.catalog.findIndex(x => x.id === currentModalModelId);
if (idx === -1) return;
const removed = DB.catalog.splice(idx, 1)[0];
compareIds.delete(removed.id);
updateCompareBadge();
document.getElementById("mdlDetail").classList.add("hidden");
document.getElementById("mdlDetail").classList.remove("flex");
syncAllDynamicStats();
renderCatalog();
renderFinder();
renderReferenceSheets();
showToast(`Удалена модель «${removed.model}». Теперь в базе: ${DB.catalog.length} моделей и ${new Set(DB.catalog.map(x => x.brand)).size} брендов`);
});
document.getElementById("btnDeleteByBrand").addEventListener("click", () => {
const bName = document.getElementById("addBrand").value.trim();
if (!bName) {
showToast("Введите название бренда в поле «Бренд» сверху для удаления");
return;
}
const before = DB.catalog.length;
DB.catalog = DB.catalog.filter(r => r.brand.toLowerCase() !== bName.toLowerCase());
const removedCnt = before - DB.catalog.length;
if (removedCnt === 0) {
showToast(`Бренд «${bName}» не найден в базе`);
return;
}
catalogMultiState.brand.delete(bName);
syncAllDynamicStats();
renderCatalog();
renderFinder();
renderReferenceSheets();
showToast(`Удален бренд «${bName}» (${removedCnt} мод.). Теперь: ${ new Set(DB.catalog.map(x => x.brand)).size } брендов, ${DB.catalog.length} моделей`);
});
document.getElementById("btnResetFactoryDb").addEventListener("click", () => {
DB.catalog = JSON.parse(FACTORY_CATALOG_JSON);
DB.catalog.forEach(r => {
r._base_rub = r.rub;
r._base_usd = r.usd;
r._base_cny = r.cny;
});
syncAllDynamicStats();
recalculateDutyAndCurrency();
showToast(`↺ Восстановлена эталонная база: ${new Set(DB.catalog.map(x => x.brand)).size} брендов, ${DB.catalog.length} моделей`);
});
syncAllDynamicStats();
(function initWave40Features() {
try {
function updateCableCalc() {
const resEl = document.getElementById("selCableCalcRes");
const hzEl = document.getElementById("selCableCalcHz");
const bitEl = document.getElementById("selCableCalcBit");
const out = document.getElementById("divCableCalcResult");
if (!resEl || !hzEl || !bitEl || !out) return;
const [w, h] = resEl.value.split("x").map(Number);
const hz = Number(hzEl.value) || 240;
const bpc = Number(bitEl.value) || 10;
const gbps = (w * h * hz * bpc * 3 * 1.06) / 1e9;
const fmt = (cap, label) => {
if (gbps <= cap) return `<span class="px-2 py-0.5 rounded bg-emerald-100 dark:bg-emerald-950/60 text-emerald-900 dark:text-emerald-300 font-bold">${label} (без DSC)</span>`;
if (gbps <= cap * 2.8) return `<span class="px-2 py-0.5 rounded bg-amber-100 dark:bg-amber-950/60 text-amber-900 dark:text-amber-300 font-semibold">${label} (через DSC)</span>`;
return `<span class="px-2 py-0.5 rounded bg-rose-100 dark:bg-rose-950/60 text-rose-900 dark:text-rose-300">${label} (не хватит)</span>`;
};
out.innerHTML =
`<div>Требуемая полоса без сжатия: <strong class="text-blue-700 dark:text-sky-400">${gbps.toFixed(1)} Гбит/с</strong> (${w}×${h} @ ${hz} Гц, ${bpc}-bit RGB 4:4:4)</div>`
+ `<div class="flex flex-wrap gap-1.5 pt-1">`
+ fmt(25.92, "DP 1.4 (HBR3)")
+ fmt(42.6, "HDMI 2.1 (FRL6)")
+ fmt(52.22, "DP 2.1 (UHBR13.5 / DP54)")
+ fmt(77.37, "DP 2.1 (UHBR20 / DP80)")
+ `</div>`;
}
["selCableCalcRes", "selCableCalcHz", "selCableCalcBit"].forEach(id => {
const el = document.getElementById(id);
if (el) el.addEventListener("change", updateCableCalc);
});
updateCableCalc();
const REC_KEY = "mon_db_recent_5_v1";
function getRecentIds() {
try { return JSON.parse(localStorage.getItem(REC_KEY) || "[]").filter(Number); } catch(e) { return []; }
}
function renderRecentStrip() {
const box = document.getElementById("divRecentMonitorsStrip");
if (!box || typeof DB === "undefined" || !Array.isArray(DB.catalog)) return;
const ids = getRecentIds();
const items = ids.map(id => DB.catalog.find(x => x.id === id)).filter(Boolean).slice(0, 5);
if (!items.length) { box.classList.add("hidden"); return; }
box.classList.remove("hidden");
box.innerHTML = '<span class="font-bold text-slate-500 dark:text-slate-400 mr-1">Недавние:</span>'
+ items.map(r => `<span class="inline-flex items-center gap-1 px-2 py-0.5 rounded-lg bg-white dark:bg-slate-900 border border-slate-300 dark:border-slate-600"><button type="button" data-rec-open="${r.id}" class="font-semibold text-blue-700 dark:text-sky-400 hover:underline">${r.model}</button><button type="button" data-rec-cmp="${r.id}" class="text-[10px] opacity-75 hover:opacity-100" title="В сравнение"></button></span>`).join("")
+ '<button type="button" id="btnClearRecentStrip" class="ml-auto text-[11px] text-slate-500 hover:underline">Очистить</button>';
box.querySelectorAll("[data-rec-open]").forEach(b => b.addEventListener("click", () => openModelModal(Number(b.dataset.recOpen))));
box.querySelectorAll("[data-rec-cmp]").forEach(b => b.addEventListener("click", () => {
const cid = Number(b.dataset.recCmp);
if (compareIds.size < 4) { compareIds.add(cid); updateCompareBadge(); renderCatalog(); showToast("Добавлено в сравнение"); }
}));
const clr = document.getElementById("btnClearRecentStrip");
if (clr) clr.addEventListener("click", () => { try { localStorage.removeItem(REC_KEY); } catch(e) {} renderRecentStrip(); });
}
window.__recordRecentMonitor = function(id) {
if (!id) return;
const prev = getRecentIds().filter(x => x !== id);
prev.unshift(id);
try { localStorage.setItem(REC_KEY, JSON.stringify(prev.slice(0, 5))); } catch(e) {}
renderRecentStrip();
};
renderRecentStrip();
} catch(e) {}
})();
(function initWave34Features() {
try {
const fsBtn = document.getElementById("btnLabNativeFullscreen1to1");
let _fsOrigCanvas = null, _fsOrigW = 0, _fsOrigH = 0;
if (fsBtn) {
fsBtn.addEventListener("click", () => {
const panel = Array.from(document.querySelectorAll(".lab-tool-panel")).find(p => !p.classList.contains("hidden"));
const target = panel || document.getElementById("divBuiltInTestLab");
if (!target) return;
const cnv = target.querySelector("canvas");
if (cnv && !_fsOrigCanvas) {
_fsOrigCanvas = cnv; _fsOrigW = cnv.width; _fsOrigH = cnv.height;
const dpr = Math.min(2, window.devicePixelRatio || 1);
const nw = Math.min(3840, Math.max(1920, Math.round((window.screen ? window.screen.width : 1920) * dpr)));
const nh = Math.min(2160, Math.max(600, Math.round((window.screen ? window.screen.height : 1080) * dpr * 0.7)));
cnv.width = nw; cnv.height = nh;
if (typeof window.dispatchEvent === "function") window.dispatchEvent(new Event("resize"));
}
if (target.requestFullscreen) target.requestFullscreen().catch(() => {});
});
document.addEventListener("fullscreenchange", () => {
if (!document.fullscreenElement && _fsOrigCanvas) {
_fsOrigCanvas.width = _fsOrigW; _fsOrigCanvas.height = _fsOrigH;
_fsOrigCanvas = null;
}
});
}
const states = ["—", "OK", "Нюанс", "Брак"];
document.querySelectorAll(".pvz-verdict-pill").forEach(btn => {
btn.dataset.stateIdx = "0";
btn.addEventListener("click", () => {
const next = (Number(btn.dataset.stateIdx || 0) + 1) % states.length;
btn.dataset.stateIdx = String(next);
const shortLbl = btn.textContent.split(":")[0];
btn.textContent = shortLbl + ": " + states[next];
});
});
const btnAct = document.getElementById("btnCopyPvzVerdictAct");
if (btnAct) {
btnAct.addEventListener("click", () => {
const lines = ["Акт проверки монитора (monitor_full_database):"];
document.querySelectorAll(".pvz-verdict-pill").forEach(b => {
lines.push("- " + (b.dataset.pvzItem || b.textContent.split(":")[0]) + ": " + states[Number(b.dataset.stateIdx || 0)]);
});
const txt = lines.join("\n");
try { if (navigator.clipboard) navigator.clipboard.writeText(txt); } catch(e) {}
if (typeof showToast === "function") showToast("Акт проверки ПВЗ скопирован в буфер!");
});
}
function applyPicksQuickFilter() {
const bVal = (document.getElementById("selPicksBudget") || {}).value || "all";
const pVal = (document.getElementById("selPicksPanel") || {}).value || "all";
["tblMarketBody", "tblFlagshipsBody"].forEach(tid => {
const tb = document.getElementById(tid);
if (!tb) return;
Array.from(tb.querySelectorAll("tr")).forEach(tr => {
const txt = (tr.textContent || "").toLowerCase();
let okPanel = true;
if (pVal === "oled") okPanel = txt.includes("oled");
else if (pVal === "miniled") okPanel = txt.includes("mini-led") || txt.includes("miniled") || txt.includes("fald");
else if (pVal === "ips") okPanel = txt.includes("ips") && !txt.includes("oled");
else if (pVal === "va") okPanel = (txt.includes(" va") || txt.includes("hva")) && !txt.includes("oled");
let okBudget = true;
if (bVal !== "all") {
const pm = txt.match(/(\d[\d\s\u00a0]{3,7})\s*₽/);
const price = pm ? Number(pm[1].replace(/[^\d]/g, "")) : 0;
if (price > 0) {
if (bVal === "100001") okBudget = price >= 100000;
else okBudget = price <= Number(bVal);
}
}
tr.style.display = (okPanel && okBudget) ? "" : "none";
});
});
}
const sB = document.getElementById("selPicksBudget");
const sP = document.getElementById("selPicksPanel");
if (sB) sB.addEventListener("change", applyPicksQuickFilter);
if (sP) sP.addEventListener("change", applyPicksQuickFilter);
window.applyPicksQuickFilter = applyPicksQuickFilter;
} catch(e) {}
})();
(function initWave33Features() {
try {
const thEl = document.getElementById("chkCatTrueHdr");
const prEl = document.getElementById("chkCatPricedOnly");
const prCnt = document.getElementById("lblPricedOnlyCount");
if (prCnt && typeof DB !== "undefined" && Array.isArray(DB.catalog)) {
prCnt.textContent = String(DB.catalog.filter(r => hasDirectStoreCard(r) && (Number(r.hand) > 0 || Number(r.rub) > 0)).length);
}
if (prEl && !prEl.dataset.w106Bound) {
prEl.dataset.w106Bound = "1";
prEl.addEventListener("change", () => { if (typeof renderCatalog === "function") renderCatalog(); });
}
const thCnt = document.getElementById("lblTrueHdrCount");
if (thCnt && typeof DB !== "undefined" && Array.isArray(DB.catalog)) {
thCnt.textContent = String(DB.catalog.filter(r => String(r.ptype || "").toLowerCase().includes("oled") || (Number(r.zones) || 0) >= 300).length);
}
if (thEl) {
thEl.addEventListener("change", () => { virtualRenderLimit = 60; renderCatalog(); });
}
if (typeof window !== "undefined" && window.innerWidth > 0 && window.innerWidth < 768) {
let pref = null;
try { pref = localStorage.getItem("mon_db_view_mode"); } catch(e) {}
if (!pref && typeof isCatalogGridView !== "undefined" && !isCatalogGridView) {
isCatalogGridView = true;
}
}
} catch(e) {}
})();
buildFinderCheckboxesUI();
restoreStateFromUrlHash();
renderCatalog();
ensureTabRendered(currentTab);
