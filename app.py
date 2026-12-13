import ast, base64, hashlib, html, json, os, re, textwrap, time, urllib.error, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
import kagglehub

st.set_page_config(page_title="Movie Business Intelligence", page_icon="🎬", layout="wide")
# tema gelap diatur dari sini, jadi tidak perlu config.toml
THEME = {"theme.base": "dark", "theme.primaryColor": "#6366f1", "theme.backgroundColor": "#0b1020",
         "theme.secondaryBackgroundColor": "#111631", "theme.textColor": "#e8eaff"}
if any(st.get_option(k) != v for k, v in THEME.items()):
    for k, v in THEME.items():
        st._config.set_option(k, v)
    st.rerun()

PIE = ["#3b82f6", "#8b5cf6", "#f59e0b", "#10b981", "#ec4899", "#94a3b8"]

st.markdown("""<style>
.stApp{background:radial-gradient(circle at 20% 0,#1b1038 0,#0b1020 45%)}
.block-container{padding-top:1rem;max-width:1600px}
[data-testid=stHeader]{background:transparent}
[data-testid=stSidebar]{background:#0d1226;border-right:1px solid #1f2650}
[data-testid=stSidebar] div[role=radiogroup]{gap:6px}
[data-testid=stSidebar] div[role=radiogroup] label{padding:11px 14px;border-radius:12px;width:100%;font-weight:600;color:#c7cbf5}
[data-testid=stSidebar] div[role=radiogroup] label>div:first-child{display:none}
[data-testid=stSidebar] div[role=radiogroup] label *{color:#c7cbf5 !important}
[data-testid=stSidebar] label p,[data-testid=stSidebar] [data-testid=stWidgetLabel] *{color:#c7cbf5 !important}
[data-testid=stExpander]{background:#10152e;border:1px solid #232a52;border-radius:14px}
[data-testid=stExpander] summary{background:#10152e;color:#fff !important;border-radius:14px}
[data-testid=stExpander] summary *{color:#fff !important}
[data-testid=stSidebar] div[role=radiogroup] label:has(input:checked){background:linear-gradient(90deg,#3b3fd1,#5b4be0);color:#fff}
[data-testid=stSidebar] div[role=radiogroup] label:has(input:checked) *{color:#fff !important}
[data-testid=stVerticalBlockBorderWrapper]{background:#10152e;border-radius:18px;border:1px solid #232a52}
.hero{position:relative;height:170px;border-radius:22px;overflow:hidden;background:#0b1020;border:1px solid #232a52;display:flex;align-items:center;gap:22px;padding:0 28px;margin-bottom:14px}
.hero .posters{position:absolute;right:0;top:0;height:100%;display:flex}
.hero .posters img{height:100%;width:114px;object-fit:cover;opacity:.9}
.hero .fade{position:absolute;inset:0;background:linear-gradient(90deg,#0b1020 38%,rgba(11,16,32,.2) 80%)}
.hero .z{position:relative;z-index:2}
.h1{font-size:40px;font-weight:800;color:#fff;line-height:1.1}.h2{font-size:22px;color:#c7cbf5}
.clap{font-size:70px}
.dp{position:absolute;right:20px;top:18px;z-index:3;background:#10152ecc;border:1px solid #2c3566;color:#fff;border-radius:12px;padding:8px 16px;font-weight:600}
.kpi{border-radius:18px;padding:16px 18px;display:flex;align-items:center;gap:14px;color:#fff;border:1px solid}
.k1{background:linear-gradient(135deg,#2a1b5e,#1c1347);border-color:#5b3fd1}
.k2{background:linear-gradient(135deg,#0f3a6b,#0b2447);border-color:#1d6fd1}
.k3{background:linear-gradient(135deg,#6b4a0f,#3d2a08);border-color:#d19a1d}
.k4{background:linear-gradient(135deg,#0f5b45,#093a2c);border-color:#1dd1a1}
.kpi{height:112px;overflow:hidden}.kpi .e{font-size:38px}.kpi small{font-size:14px;color:#e8eaff;font-weight:600;white-space:nowrap}.kpi .v{font-size:26px;font-weight:800;line-height:1.15;white-space:nowrap}
.up{color:#4ade80;font-size:14px;font-weight:700}.dn{color:#f87171;font-size:14px;font-weight:700}
.sec{display:flex;gap:10px;align-items:center;margin-bottom:8px;color:#fff;font-size:19px;font-weight:700}
.row{display:flex;align-items:center;gap:10px;padding:6px 0;color:#e8eaff;font-size:13.5px}
.row .n{width:14px;color:#9aa3d6}
.row img,.row .ph{width:34px;height:46px;border-radius:5px;object-fit:cover;background:#1b2250;display:flex;align-items:center;justify-content:center;flex:none}
.row img.lg,.row .lg{width:40px;height:30px;object-fit:contain;background:#fff;border-radius:6px;padding:2px}
.row .l{width:34%;flex:none;line-height:1.2}.row .bw{flex:1;background:#1b2250;border-radius:6px;height:9px}
.row .b{height:9px;border-radius:6px;background:linear-gradient(90deg,#2563eb,#38bdf8)}.row .m{width:68px;text-align:right;font-weight:700}
.rt{display:flex;align-items:center;gap:10px;padding:7px 0;border-bottom:1px solid #1d2450;color:#e8eaff;font-size:13.5px}
.rt img,.rt .ph{width:30px;height:42px;border-radius:5px;object-fit:cover;background:#1b2250;flex:none}.rt b{margin-left:auto;color:#fff}
.leg{display:flex;align-items:center;gap:8px;color:#e8eaff;font-size:13.5px;margin:7px 0}.leg i{width:11px;height:11px;border-radius:50%}.leg b{margin-left:auto}
.ins{display:flex;gap:14px;align-items:center;background:#10152e;border:1px solid #232a52;border-radius:18px;padding:16px 20px;color:#e8eaff;font-size:14.5px}
.ins2{background:linear-gradient(135deg,#2a1b7e,#1c1360);border:1px solid #4b3fd1;border-radius:18px;padding:16px 20px;color:#fff;font-size:13px;font-weight:600;height:100%}
.promo{margin-top:30px;text-align:center;font-size:54px}.promo div{font-size:17px;font-style:italic;color:#fbbf24;font-weight:700}
.pg{display:grid;grid-template-columns:repeat(6,1fr);gap:12px}.pg div{background:#10152e;border:1px solid #232a52;border-radius:12px;overflow:hidden;color:#e8eaff;font-size:12px}
[data-testid=stWidgetLabel] *{color:#c7cbf5 !important}
.pg img{width:100%;aspect-ratio:2/3;object-fit:cover}.pg span{display:block;padding:6px 8px}
</style>""", unsafe_allow_html=True)

# ---------------- data ----------------
def keep(key, options):
    ok = set(options)
    st.session_state[key] = [x for x in st.session_state.get(key, []) if x in ok]
    return key

def names(s):
    try:
        return [x["name"] for x in ast.literal_eval(s)]
    except Exception:
        return []

@st.cache_data(show_spinner="Mengunduh & memproses dataset The Movies (Kaggle)...")
def load():
    path = kagglehub.dataset_download("rounakbanik/the-movies-dataset")
    m = pd.read_csv(os.path.join(path, "movies_metadata.csv"), low_memory=False)
    m["id"] = pd.to_numeric(m["id"], errors="coerce")
    m = m.dropna(subset=["id"]).drop_duplicates("id")
    for c in ["budget", "revenue", "vote_average", "vote_count", "runtime", "popularity"]:
        m[c] = pd.to_numeric(m[c], errors="coerce")
    m["year"] = pd.to_datetime(m["release_date"], errors="coerce").dt.year
    m = m.dropna(subset=["year", "title"]); m["year"] = m["year"].astype(int)
    m["genre_list"] = m["genres"].map(names)
    m["company_list"] = m["production_companies"].map(names)
    return m

# ---------- GAMBAR: diunduh dari Wikipedia (server-side), di-embed base64, disimpan di img_cache/ ----------
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "img_cache")
os.makedirs(CACHE, exist_ok=True)
UA = {"User-Agent": "MovieBI-Streamlit/1.0 (educational dashboard; python-urllib)"}
norm = lambda x: re.sub(r"[^a-z0-9]+", " ", str(x).lower()).strip()

@st.cache_resource
def fail_memo():
    return {}
MEMO = fail_memo()

def _get(url, timeout=10, tries=3):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout) as r:
                return r.read(), r.headers.get_content_type()
        except urllib.error.HTTPError as e:
            if e.code == 429:
                time.sleep(1.5 * (i + 1)); continue
            return None, None
        except Exception:                      # jaringan putus/timeout -> jangan buang waktu, tandai offline 60 detik
            MEMO["offline"] = time.time()
            return None, None
    return None, None

def _json(url):
    b, _ = _get(url)
    try:
        return json.loads(b) if b else {}
    except Exception:
        return {}

def _search(lang, q, limit=6):
    u = (f"https://{lang}.wikipedia.org/w/api.php?action=query&format=json&generator=search&gsrlimit={limit}"
         f"&gsrsearch={urllib.parse.quote(q)}&prop=pageimages&piprop=thumbnail&pithumbsize=300&pilicense=any")
    pg = _json(u).get("query", {}).get("pages", {}).values()
    return [(p["title"], p["thumbnail"]["source"]) for p in sorted(pg, key=lambda p: p.get("index", 99)) if "thumbnail" in p]

def _summary(lang, cand):
    j = _json(f"https://{lang}.wikipedia.org/api/rest_v1/page/summary/" + urllib.parse.quote(cand.replace(" ", "_"), safe=""))
    if j.get("type") == "disambiguation":
        return None
    return (j.get("thumbnail") or {}).get("source") or (j.get("originalimage") or {}).get("source")

def _commons(q):
    u = ("https://commons.wikimedia.org/w/api.php?action=query&format=json&generator=search&gsrnamespace=6&gsrlimit=3"
         f"&gsrsearch={urllib.parse.quote(q)}&prop=imageinfo&iiprop=url&iiurlwidth=300")
    for p in sorted(_json(u).get("query", {}).get("pages", {}).values(), key=lambda p: p.get("index", 99)):
        ii = (p.get("imageinfo") or [{}])[0]
        if ii.get("thumburl"):
            return ii["thumburl"]

def find_url(kind, title, year):
    """Cari terus: search EN/ID dgn banyak variasi query -> REST summary -> Wikimedia Commons."""
    t = norm(title); weak = None
    if kind == "movie":
        qs = [f"{title} {year} film", f"{title} ({year} film)", f"{title} film", title]
    else:
        qs = [title, f"{title} (company)", f"{title} film studio", f"{title} logo"]
    for lang in ("en", "id"):
        for q in qs:
            c = _search(lang, q)
            m = [(a, b) for a, b in c if t in norm(a) or norm(a) in t]
            if m:
                m.sort(key=lambda x: -(2 * (str(year) in x[0]) + ("film" in x[0].lower())) if kind == "movie" else 0)
                return m[0][1]
            if c and not weak:
                weak = c[0][1]
    cands = ([f"{title} ({year} film)", f"{title} (film)", title] if kind == "movie" else [f"{title} (company)", title])
    for lang in ("en", "id"):
        for cnd in cands:
            u = _summary(lang, cnd)
            if u:
                return u
    return _commons(f"{title} film poster" if kind == "movie" else f"{title} logo") or weak

def placeholder(title, kind):
    w, h = (200, 300) if kind == "movie" else (160, 100)
    lines = textwrap.wrap(str(title), 14 if kind == "movie" else 16)[:4] or [""]
    y0 = h / 2 - (len(lines) - 1) * 10
    tx = "".join(f'<text x="{w/2}" y="{y0 + i*20}" text-anchor="middle" font-family="Arial" font-size="15" font-weight="700" '
                 f'fill="#fff">{html.escape(l)}</text>' for i, l in enumerate(lines))
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}"><defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">'
           f'<stop offset="0" stop-color="#4338ca"/><stop offset="1" stop-color="#1e1b4b"/></linearGradient></defs>'
           f'<rect width="100%" height="100%" fill="url(#g)"/>{tx}</svg>')
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()

def img_uri(kind, title, year=None):
    key = hashlib.md5(f"{kind}|{title}|{year}".encode()).hexdigest()
    fp = os.path.join(CACHE, key + ".txt")
    if os.path.exists(fp):
        return open(fp).read()
    memo = MEMO
    if time.time() - memo.get("offline", 0) < 60 or time.time() - memo.get((kind, title, year), 0) < 600:      # gagal baru-baru ini -> coba lagi nanti
        return placeholder(title, kind)
    url = find_url(kind, title, year)
    if url:
        b, ct = _get(url)
        if b and ct and ct.startswith("image/"):
            uri = f"data:{ct};base64,{base64.b64encode(b).decode()}"
            open(fp, "w").write(uri)
            return uri
    memo[(kind, title, year)] = time.time()
    return placeholder(title, kind)

def prefetch(items):
    with ThreadPoolExecutor(4) as ex:
        return list(ex.map(lambda a: img_uri(*a), items))

def posters(df):
    df = df.copy()
    df["poster"] = prefetch([("movie", r.title, r.year) for r in df.itertuples()]) if len(df) else []
    return df

def im(url, emoji="🎬", cls=""):
    return f'<img class="{cls}" src="{url}">' if isinstance(url, str) and url else f'<div class="ph {cls}">{emoji}</div>'

raw = load()

# ---------------- sidebar ----------------
st.sidebar.markdown("<div style='font-size:26px;font-weight:800;color:#fff;padding:4px'>🎬 CineBI</div>", unsafe_allow_html=True)
page = st.sidebar.radio("Menu", ["🏠  Overview", "🎞️  Movies", "🎭  Genres", "🏢  Production Companies", "💡  Insights"],
                        label_visibility="collapsed")
base = raw
with st.sidebar.expander("🔎 Filter & Ringkasan", expanded=True):
    only_rev = st.checkbox("Hanya film dengan data revenue > 0", True)
    if only_rev:
        base = base[base["revenue"] > 0]
    y0, y1 = int(base["year"].min()), int(base["year"].max())
    a, b = st.session_state.get("yr", (2010, y1))
    a, b = min(max(a, y0), y1), min(max(b, y0), y1)
    st.session_state["yr"] = (a, b)
    yr = st.slider("Tahun rilis", y0, y1, key="yr")
    genres = sorted({g for l in base["genre_list"] for g in l})
    sg = st.multiselect("Genre", genres, key=keep("sg", genres))
    topc = (base.explode("company_list").groupby("company_list")["revenue"].sum().sort_values(ascending=False).index.tolist())
    sc = st.multiselect("Production company", topc, key=keep("sc", topc))
    langs = base["original_language"].value_counts().index.tolist()
    sl = st.multiselect("Bahasa asli", langs, key=keep("sl", langs))
    rr = st.slider("Rentang rating", 0.0, 10.0, (0.0, 10.0), 0.1)
    mv = st.slider("Minimum vote", 0, 5000, 0, 50)
    qt = st.text_input("Cari judul")
d = base[base["year"].between(*yr) & base["vote_average"].between(*rr) & (base["vote_count"].fillna(0) >= mv)]
if sg: d = d[d["genre_list"].map(lambda l: bool(set(l) & set(sg)))]
if sc: d = d[d["company_list"].map(lambda l: bool(set(l) & set(sc)))]
if sl: d = d[d["original_language"].isin(sl)]
if qt: d = d[d["title"].str.contains(qt.strip(), case=False, na=False, regex=False)]
st.sidebar.caption(f"📌 {len(d):,} film · ${d['revenue'].sum()/1e9:.1f}B revenue".replace(",", "."))
st.sidebar.download_button("⬇️ Export data", d.drop(columns=["genre_list", "company_list"]).to_csv(index=False).encode(),
                           "movies_filtered.csv", "text/csv")
st.sidebar.markdown('<div class="promo">🍿<div>Movies<br>Make the World<br>Dream</div></div>', unsafe_allow_html=True)

if d.empty:
    st.warning("Tidak ada film yang cocok dengan filter. Longgarkan filter di sidebar.")
    st.stop()

# ---------------- helpers ----------------
def usd(v, dec=1):
    return f"${v/1e9:.{dec}f}B" if v >= 1e9 else f"${v/1e6:.1f}M" if v >= 1e6 else f"${v:,.0f}"

def style(f, h=300):
    f.update_layout(template="plotly_dark", margin=dict(l=10, r=10, t=10, b=10), paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)", height=h, font=dict(color="#e8eaff"))
    axis = dict(gridcolor="#232a52", tickfont=dict(color="#c7cbf5"), title_font=dict(color="#e8eaff"))
    f.update_xaxes(**axis); f.update_yaxes(**axis)
    f.update_layout(legend_font_color="#e8eaff", coloraxis_colorbar=dict(tickfont=dict(color="#c7cbf5"), title_font=dict(color="#e8eaff")))
    return f

def sec(icon, t):
    st.markdown(f'<div class="sec"><span>{icon}</span>{t}</div>', unsafe_allow_html=True)

def box(fn):
    with st.container(border=True):
        fn()

yearly = d.groupby("year").agg(rev=("revenue", "sum"), bud=("budget", "sum"), n=("id", "size"), rat=("vote_average", "mean"))
gen = d.explode("genre_list").dropna(subset=["genre_list"]).groupby("genre_list").agg(
    rev=("revenue", "sum"), bud=("budget", "sum"), n=("id", "size"), rat=("vote_average", "mean")).sort_values("rev", ascending=False)
com = d.explode("company_list").dropna(subset=["company_list"]).groupby("company_list").agg(
    rev=("revenue", "sum"), n=("id", "size"), rat=("vote_average", "mean")).sort_values("rev", ascending=False)
if sg: gen = gen[gen.index.isin(sg)]
if sc: com = com[com.index.isin(sc)]
thr = max(mv, 500)
rated = d[d["vote_count"] >= thr]
rated = (rated if len(rated) >= 5 else d[d["vote_count"] >= mv]).nlargest(10, "vote_average")

def spark(vals, color):
    v = np.array(vals, float)
    if len(v) < 2: return ""
    r = (v.max() - v.min()) or 1
    pts = " ".join(f"{i*110/(len(v)-1):.1f},{38-(x-v.min())/r*32:.1f}" for i, x in enumerate(v))
    return (f'<svg width="110" height="42" style="margin-left:auto"><polygon points="0,42 {pts} 110,42" fill="{color}" opacity=".18"/>'
            f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="2"/></svg>')

def kpis():
    partial = len(yearly) > 2 and yearly["n"].iloc[-1] < 0.6 * yearly["n"].iloc[-2]   # tahun terakhir belum lengkap
    defs = [("k1", "🎟️", "Total Revenue", usd(d["revenue"].sum()), yearly["rev"], "#a78bfa", "pct"),
            ("k2", "🎬", "Total Movies", f"{len(d):,}".replace(",", "."), yearly["n"], "#38bdf8", "pct"),
            ("k3", "⭐", "Average Rating", f"{d['vote_average'].mean():.1f} / 10", yearly["rat"], "#fbbf24", "abs"),
            ("k4", "💰", "Total Budget", usd(d["budget"].sum()), yearly["bud"], "#34d399", "pct")]
    for col, (c, e, t, v, s, color, mode) in zip(st.columns(4), defs):
        dl = ""
        s2 = s.iloc[:-1] if partial else s
        if len(s2) > 1 and s2.iloc[-2]:
            x = (s2.iloc[-1] / s2.iloc[-2] - 1) * 100 if mode == "pct" else s2.iloc[-1] - s2.iloc[-2]
            txt = f"{x:+.1f}%" if mode == "pct" else f"{x:+.1f}"
            dl = f'<div class="{"up" if x >= 0 else "dn"}">{"▲" if x >= 0 else "▼"} {txt}</div>'
        col.markdown(f'<div class="kpi {c}"><div class="e">{e}</div><div><small>{t}</small><div class="v">{v}</div>{dl}</div>'
                     f'{spark(s.values, color)}</div>', unsafe_allow_html=True)
    st.write("")

def hero():
    top = posters(d.nlargest(5, "revenue"))
    pics = "".join(f'<img src="{u}">' for u in top["poster"])
    st.markdown(f'<div class="hero"><div class="posters">{pics}</div><div class="fade"></div><div class="clap z">🎬</div>'
                f'<div class="z"><div class="h1">Movie Business Intelligence</div><div class="h2">Box Office Performance &amp; Insights</div></div>'
                f'<div class="dp">📅 {yr[0]} - {yr[1]}</div></div>', unsafe_allow_html=True)

def trend():
    sec("📊", "Revenue Trend")
    f = go.Figure()
    f.add_scatter(x=yearly.index, y=yearly["rev"] / 1e9, name="Revenue", mode="lines+markers", fill="tozeroy",
                  line=dict(color="#38bdf8", width=2), fillcolor="rgba(56,189,248,.15)")
    f.add_scatter(x=yearly.index, y=yearly["bud"] / 1e9, name="Budget", mode="lines+markers", fill="tozeroy",
                  line=dict(color="#8b5cf6", width=2), fillcolor="rgba(139,92,246,.15)")
    f.update_yaxes(ticksuffix="B"); f.update_layout(legend=dict(orientation="h", y=1.12, x=.6))
    st.plotly_chart(style(f, 290), width="stretch")

def bars(items, logo=False):
    if not items: return '<small>Data tidak tersedia</small>'
    mx = max(i[2] for i in items) or 1
    return "".join(f'<div class="row"><span class="n">{k+1}</span>{i[0]}<span class="l">{i[1]}</span>'
                   f'<div class="bw"><div class="b" style="width:{i[2]/mx*100:.0f}%"></div></div><span class="m">{i[3]}</span></div>'
                   for k, i in enumerate(items))

def top5():
    sec("🏆", "Top 5 Movies by Revenue")
    t = posters(d.nlargest(5, "revenue"))
    st.markdown(bars([(im(r.poster), r.title, r.revenue, usd(r.revenue, 2)) for r in t.itertuples()]), unsafe_allow_html=True)

def pie():
    sec("📈", "Revenue by Genre")
    if gen.empty: return
    t = gen["rev"].head(5)
    if len(gen) > 5: t.loc["Others"] = gen["rev"].iloc[5:].sum()
    if not t.sum(): return
    pct = t / t.sum() * 100
    a, b = st.columns([1.2, 1])
    f = go.Figure(go.Pie(labels=t.index, values=t.values, marker=dict(colors=PIE, line=dict(color="#10152e", width=2)),
                         textinfo="percent", textposition="inside", textfont=dict(size=12, color="#fff"), sort=False, insidetextorientation="horizontal"))
    f.update_layout(showlegend=False)
    a.plotly_chart(style(f, 270), width="stretch")
    b.markdown("".join(f'<div class="leg"><i style="background:{PIE[i]}"></i>{k}<b>{v:.1f}%</b></div>'
                       for i, (k, v) in enumerate(pct.items())), unsafe_allow_html=True)

def companies(n=5):
    sec("🏢", "Top Production Companies")
    t = com.head(n)
    logos = prefetch([("company", k, None) for k in t.index])
    st.markdown(bars([(im(u, "🏢", "lg"), k, r.rev, usd(r.rev)) for (k, r), u in zip(t.iterrows(), logos)]), unsafe_allow_html=True)

def rating_range():
    sec("⭐", "Movies by Rating Range")
    x = d[d["vote_count"] > 0]["vote_average"]
    lab = ["< 6.0", "6.0–6.9", "7.0–7.9", "8.0–8.9", "9.0–10"]
    t = (pd.cut(x, [-1, 5.95, 6.95, 7.95, 8.95, 11], labels=lab).value_counts(normalize=True) * 100).sort_values(ascending=False)
    f = go.Figure(go.Bar(x=t.index.astype(str), y=t.values, text=[f"{v:.1f}%" for v in t.values], textposition="outside", textfont=dict(color="#e8eaff"),
                         marker=dict(color=t.values, colorscale=[[0, "#6d4aff"], [1, "#a78bfa"]])))
    f.update_yaxes(ticksuffix="%", range=[0, max(t.max() * 1.2, 1)])
    st.plotly_chart(style(f, 270), width="stretch")

def toprated(n=5):
    sec("👑", "Top Movies by Rating")
    t = posters(rated.head(n))
    st.markdown("".join(f'<div class="rt"><span style="width:14px;color:#9aa3d6">{i+1}</span>{im(r.poster)}<span>{r.title}</span>'
                        f'<b>⭐ {r.vote_average:.1f}</b></div>' for i, r in enumerate(t.itertuples())), unsafe_allow_html=True)

def insight_text():
    if gen.empty or com.empty or rated.empty:
        return 'Data genre/studio tidak tersedia untuk filter ini.'
    g, c, m = gen.index[0], com.index[0], rated.iloc[0]
    return (f"Total pendapatan film periode {yr[0]}–{yr[1]} mencapai <b>{usd(d['revenue'].sum())}</b>, dengan "
            f"<b>{g}</b> sebagai genre paling menguntungkan. <b>{c}</b> menjadi studio dengan pendapatan tertinggi, "
            f"dan film dengan rating terbaik adalah <b>{m['title']}</b> ({m['vote_average']:.1f}).")

def insights_bar():
    a, b = st.columns([4, 1.1])
    a.markdown(f'<div class="ins"><span style="font-size:28px">💡</span><b style="color:#fff">Key Insights:</b>'
               f'<span>{insight_text()}</span></div>', unsafe_allow_html=True)
    b.markdown('<div class="ins2">📈 Film berkualitas dengan cerita kuat tetap menjadi kunci kesuksesan di box office.</div>',
               unsafe_allow_html=True)

if page.endswith("Overview"):
    need = [("movie", r.title, r.year) for r in d.nlargest(5, "revenue").itertuples()]
    need += [("movie", r.title, r.year) for r in rated.head(5).itertuples()]
    need += [("company", k, None) for k in com.head(5).index]
    with st.spinner("Mengunduh gambar film dari Wikipedia (pertama kali saja, lalu disimpan di folder img_cache)..."):
        prefetch(need)
hero()
# ---------------- pages ----------------
if page.endswith("Overview"):
    kpis()
    a, b, c = st.columns([1.25, 1.1, 0.95])
    with a: box(trend)
    with b: box(top5)
    with c: box(pie)
    a, b, c = st.columns([1.05, 1.0, 0.9])
    with a: box(companies)
    with b: box(rating_range)
    with c: box(toprated)
    st.write(""); insights_bar()

elif page.endswith("Movies"):
    kpis()
    srt = st.selectbox("Urutkan berdasarkan", ["revenue", "vote_average", "budget", "popularity", "year"])
    pool, keys = d, [srt, "revenue"]
    if srt == "vote_average":
        voted = d[d["vote_count"] >= thr]
        pool, keys = (voted if len(voted) >= 5 else d), [srt, "vote_count"]
    ordered = pool.sort_values(list(dict.fromkeys(keys)), ascending=False)
    t = posters(ordered.head(12))
    st.markdown('<div class="pg">' + "".join(f'<div>{im(r.poster)}<span><b>{r.title}</b><br>{r.year} · ⭐ {r.vote_average:.1f}<br>{usd(r.revenue)}</span></div>'
                for r in t.itertuples()) + "</div>", unsafe_allow_html=True)
    st.write("")
    tb = ordered.head(300)[["title", "year", "genre_list", "revenue", "budget", "vote_average", "vote_count"]].copy()
    tb["genre_list"] = tb["genre_list"].map(", ".join)
    st.dataframe(tb, hide_index=True, width="stretch",
                 column_config={"revenue": st.column_config.NumberColumn("Revenue", format="$%d"),
                                "budget": st.column_config.NumberColumn("Budget", format="$%d")})

elif page.endswith("Genres"):
    a, b = st.columns(2)
    with a:
        with st.container(border=True):
            sec("📈", "Revenue by Genre")
            f = px.bar(gen.reset_index(), x="genre_list", y="rev", color="rev", color_continuous_scale=["#4338ca", "#38bdf8"])
            st.plotly_chart(style(f, 320), width="stretch")
    with b:
        with st.container(border=True):
            sec("⭐", "Rata-rata Rating per Genre")
            f = px.bar(gen.sort_values("rat").reset_index(), x="rat", y="genre_list", orientation="h",
                       color_discrete_sequence=["#8b5cf6"])
            st.plotly_chart(style(f, 320), width="stretch")
    g2 = gen.assign(ROI=gen["rev"] / gen["bud"].replace(0, np.nan)).reset_index()
    st.dataframe(g2.rename(columns={"genre_list": "Genre", "rev": "Revenue", "bud": "Budget", "n": "Film", "rat": "Rating"}),
                 hide_index=True, width="stretch")

elif page.endswith("Production Companies"):
    with st.container(border=True):
        companies(10)
    t = com.head(30).reset_index().rename(columns={"company_list": "Studio", "rev": "Revenue", "n": "Film", "rat": "Rating"})
    st.dataframe(t, hide_index=True, width="stretch")

elif page.endswith("Insights"):
    insights_bar(); st.write("")
    a, b = st.columns(2)
    s = d[(d["budget"] > 1e5) & (d["revenue"] > 1e5)]
    with a:
        with st.container(border=True):
            sec("💸", "Budget vs Revenue")
            if len(s):
                f = px.scatter(s.sample(min(3000, len(s)), random_state=1), x="budget", y="revenue", hover_name="title",
                               log_x=True, log_y=True, opacity=.55, color_discrete_sequence=["#38bdf8"])
                st.plotly_chart(style(f, 330), width="stretch")
    with b:
        with st.container(border=True):
            sec("🚀", "ROI Tertinggi (budget ≥ $1M)")
            r = d[d["budget"] >= 1e6].assign(ROI=lambda x: x["revenue"] / x["budget"]).nlargest(10, "ROI")
            f = px.bar(r.iloc[::-1], x="ROI", y="title", orientation="h", color_discrete_sequence=["#10b981"])
            st.plotly_chart(style(f, 330), width="stretch")
    if len(s):
        st.info(f"📌 Korelasi budget–revenue: **{s['budget'].corr(s['revenue']):.2f}** · korelasi rating–revenue: "
                f"**{d['vote_average'].corr(d['revenue']):.2f}** · rata-rata durasi: **{d['runtime'].mean():.0f} menit**.")