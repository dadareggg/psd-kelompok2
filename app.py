"""Dashboard "Beli Lagi atau Beralih?" - Kelompok 2 (K1), Pengantar Sains Data.

Tata letak ala Power BI World Championship: sidebar gelap, kartu KPI, kotak
Key Insight bergambar di sisi kiri, semua muat dalam satu layar tanpa scroll.
Tema: palet dan font Sociolla (Playfair Display + Lato, pink-rose).

Semua ukuran memakai satuan rem yang mengikuti tinggi dan lebar jendela
browser, jadi tampilan otomatis menyesuaikan layar laptop maupun monitor.

Jalankan:  streamlit run app.py
"""
import base64
import html
import os
from functools import partial

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(
    page_title="Beli Lagi atau Beralih? | Dashboard Sociolla",
    page_icon="💗",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------- tema
PRIMARY = "#E23B5E"   # pink-merah khas Sociolla
DEEP = "#9E1F42"
DARK = "#2A1F22"
INK = "#241B1E"
MUTED = "#85787C"
LINE = "#EFE3E6"
BG = "#FBF7F6"
BLUSH = "#FDE9EE"
PINK2 = "#F4A6B7"
PLUM = "#6D4C9F"     # pasangan ungu untuk kelas "No" / seri kedua
PEACH = "#F08A5D"
TEAL = "#1F8A8A"
GOLD = "#B08A3E"
GREY = "#CFC3C7"
FONT = "Lato, sans-serif"

BELI_COLORS = {"Yes": PRIMARY, "Maybe": PINK2, "No": PLUM}
TIPE = ["Kombinasi", "Berminyak", "Sensitif", "Kering", "Normal"]
TIPE_COL = [PRIMARY, PEACH, PLUM, TEAL, GOLD]
KELUHAN = ["Kulit Kusam", "Jerawat", "Pori Besar", "Komedo",
           "Kantung Mata", "Flek", "Stretch Mark"]
LAMA = [("< 1 minggu", "&lt;1<br>mgg"), ("1 minggu - 1 bulan", "1-4<br>mgg"),
        ("1-3 bulan", "1-3<br>bln"), ("3-6 bulan", "3-6<br>bln"),
        ("6 bulan - 1 tahun", "6-12<br>bln"), ("> 1 tahun", "&gt;1<br>th")]
SHORT = {"Kepuasan Konsumen": "Kepuasan", "Durasi Penggunaan": "Durasi pakai",
         "Rekomendasi Produk": "Rekomendasi",
         "Niat Pembelian Ulang": "Niat beli ulang"}
PRETTY = {"rating": "Rating", "sub_rating_efektivitas": "Efektivitas",
          "sub_rating_kemasan": "Kemasan", "sub_rating_tekstur": "Tekstur",
          "sub_rating_kualitas_harga": "Kualitas harga",
          "harga_min": "Harga min", "harga_max": "Harga maks",
          "brand": "Brand", "skin_type_main": "Tipe kulit",
          "lama_penggunaan": "Lama pakai"}
_BASE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR, ASSET_DIR = os.path.join(_BASE, "data"), os.path.join(_BASE, "assets")
PAGES = ["Overview", "Di Balik Ulasan", "Modelling", "Jadi, Beli Lagi?"]
ICONS = [":material/dashboard:", ":material/bar_chart:", ":material/hub:",
         ":material/lightbulb:"]
FOTO = {PAGES[0]: ("foto_handuk.jpg", "center 85%"),
        PAGES[1]: ("foto_roller.jpg", "center 35%"),
        PAGES[2]: ("foto_air.jpg", "center 40%"),
        PAGES[3]: ("foto_produk.jpg", "center 55%")}

# Tinggi area konten = 100vh - CHROME. Baris kartu dihitung dari sisa tinggi.
CHROME = "8.6rem"
GAPR = "0.75rem"
ROW_VAR = {  # --row = tinggi satu baris kartu
    PAGES[0]: f"calc((100vh - {CHROME} - 6.4rem - 2 * {GAPR}) / 2)",
    PAGES[1]: f"calc((100vh - {CHROME} - {GAPR}) / 2)",
    PAGES[2]: f"calc((100vh - {CHROME} - {GAPR}) / 2)",
    PAGES[3]: f"calc((100vh - {CHROME} - 9rem - 2 * {GAPR}) / 2)",
}

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Lato:wght@300;400;700;900&family=Playfair+Display:ital,wght@0,500;0,600;0,700;1,500&display=swap');
__ROWS__
[class*="st-key-pg"] { --full:calc(100vh - __CHROME__); --third:calc((100vh - __CHROME__ - 2 * __GAP__) / 3); }
/* ---------- animasi masuk halaman ----------
   Kotak muncul satu per satu dari kiri ke kanan (urutan diatur lewat --ad),
   lalu grafik di dalamnya tumbuh dari pangkalnya (mulai pada --cd).
   Saat ganti tab atau filter, --ad = 0 dan --cd kecil, jadi hanya grafik
   yang tumbuh lagi tanpa menunggu. */
@keyframes boxIn { from { opacity:0; transform:translateY(.6rem); } to { opacity:1; transform:none; } }
@keyframes growX { from { transform:scaleX(0); } to { transform:scaleX(1); } }
@keyframes growY { from { transform:scaleY(0); } to { transform:scaleY(1); } }
@keyframes fadeIn { from { opacity:0; } to { opacity:1; } }
@keyframes spinIn { from { transform:rotate(-90deg) scale(.55); opacity:0; } to { transform:none; opacity:1; } }
[class*="st-key-card"], .kpi, .ins, .stat { animation:boxIn .32s ease-out var(--ad,0s) backwards; }
.hdr, .chips, .st-key-btn_prod { animation:fadeIn .3s ease-out backwards; }
/* elemen pengatur urutan animasi tidak memakan tempat */
[data-testid="stElementContainer"]:has(.adv) { display:none !important; }
/* hanya elemen tanpa atribut transform bawaan Plotly yang diberi transform */
[data-testid="stPlotlyChart"] .barlayer .point path { transform-box:fill-box; }
[class*="st-key-gh"] .barlayer .point path { transform-origin:left center;
  animation:growX .45s ease-out calc(var(--cd,.05s) + var(--i,0) * .02s) both; }
[class*="st-key-gv"] .barlayer .point path { transform-origin:center bottom;
  animation:growY .45s ease-out calc(var(--cd,.05s) + var(--i,0) * .02s) both; }
[data-testid="stPlotlyChart"] .barlayer .point:nth-child(2) { --i:1; }
[data-testid="stPlotlyChart"] .barlayer .point:nth-child(3) { --i:2; }
[data-testid="stPlotlyChart"] .barlayer .point:nth-child(4) { --i:3; }
[data-testid="stPlotlyChart"] .barlayer .point:nth-child(5) { --i:4; }
[data-testid="stPlotlyChart"] .barlayer .point:nth-child(6) { --i:5; }
[data-testid="stPlotlyChart"] .barlayer .point:nth-child(7) { --i:6; }
[data-testid="stPlotlyChart"] .barlayer .point:nth-child(n+8) { --i:7; }
/* titik, garis, donat, dan treemap cukup memudar per lapisan (satu animasi per
   grafik, bukan per titik), supaya browser tidak tersendat */
[data-testid="stPlotlyChart"] .scatterlayer,
[data-testid="stPlotlyChart"] .bartext,
[data-testid="stPlotlyChart"] .heatmaplayer,
[data-testid="stPlotlyChart"] .indicatorlayer,
[data-testid="stPlotlyChart"] .pielayer,
[data-testid="stPlotlyChart"] .treemaplayer {
  animation:fadeIn .35s ease-out calc(var(--cd,.05s) + .1s) both; }
.sbar { animation-delay:var(--cd,.05s) !important; animation-duration:.45s !important; }
.kring, .ring { animation:spinIn .4s cubic-bezier(.22,.8,.25,1) calc(var(--ad,0s) + .2s) both; }
.mbv { transform-origin:center bottom; animation:growY .4s ease-out calc(var(--ad,0s) + .1s) both; }
@media (prefers-reduced-motion: reduce) { [data-testid="stPlotlyChart"] *, [class*="st-key-card"], .kpi, .ins, .stat { animation:none !important; } }

/* pergantian halaman: konten baru muncul halus, konten lama tidak diredupkan */
@keyframes pageIn { from { opacity:0; transform:translateY(.6rem); } to { opacity:1; transform:none; } }
[data-stale="true"], .stale-element, [data-testid="stElementContainer"][data-stale="true"] {
  opacity:1 !important; transition:none !important; }
html { font-size: clamp(5px, min(1.9vh, 0.95vw), 22px) !important; }
html, body, .stApp, .stApp button, .stApp input { font-family:'Lato',sans-serif; }
.stApp { background:__BG__; color:__INK__; }
header[data-testid="stHeader"], footer, #MainMenu,
[data-testid="stToolbar"], [data-testid="stDecoration"],
[data-testid="stStatusWidget"] { display:none !important; }
[data-testid="stMain"], section.main { overflow:hidden !important; }
.block-container { padding:0.9rem 1.4rem 0 1.4rem !important; max-width:100% !important; }
.block-container [data-testid="stVerticalBlock"] { gap:__GAP__; }
[data-testid="stHorizontalBlock"] { gap:__GAP__ !important; }
[data-testid="stMarkdownContainer"] p { margin:0; }
/* Streamlit memberi margin-bawah -1rem untuk mengimbangi margin paragraf; margin itu sudah kita hapus */
[data-testid="stMarkdownContainer"] { margin-bottom:0 !important; }
[data-testid="stColumn"], [data-testid="column"] { min-width:0; }

/* ---------- sidebar ---------- */
section[data-testid="stSidebar"] { width:13.5rem !important; min-width:13.5rem !important;
  max-width:13.5rem !important;
  background:linear-gradient(185deg,#33252A 0%,#1B1315 100%); border-right:0; }
section[data-testid="stSidebar"] > div { background:transparent; width:13.5rem !important; }
[data-testid="stSidebarResizeHandle"], [data-testid="stSidebarHeader"] { display:none !important; }
section[data-testid="stSidebar"] [data-testid="stSidebarContent"] { padding:0 1rem; overflow:hidden; }
section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] { padding:0 !important; }
section[data-testid="stSidebar"] [data-testid="stVerticalBlock"] { gap:.35rem; }
section[data-testid="stSidebar"] label, section[data-testid="stSidebar"] label p {
  color:#E3D2D7 !important; font-size:.82rem !important; letter-spacing:.03em; }
.logo-wrap { padding:1.3rem 0 .2rem 0; }
.logo-wrap img { width:9.2rem; display:block; }
.logo-wrap .wm { font-family:'Playfair Display',serif; font-size:2rem; color:#fff; }
.logo-sub { color:__PINK2__; font-size:.68rem; letter-spacing:.18em; text-transform:uppercase;
  margin:.5rem 0 1.2rem 0; font-weight:700; }
section[data-testid="stSidebar"] .stButton button {
  width:100%; justify-content:flex-start; border:0; border-radius:.7rem;
  padding:.4rem .8rem; min-height:0; background:transparent; color:#F1E6E9; box-shadow:none; }
section[data-testid="stSidebar"] .stButton button p { font-size:.98rem !important; color:inherit !important; letter-spacing:0; }
section[data-testid="stSidebar"] .stButton button:hover { background:rgba(255,255,255,.08); color:#fff; }
/* ---------- menu halaman: tab Streamlit, pindah tanpa memuat ulang ---------- */
.nav-space { height:11.2rem; }
.st-key-nav [role="tablist"] { position:fixed !important; z-index:1000001; left:1rem; top:7.6rem;
  width:11.5rem; display:flex !important; flex-direction:column !important; gap:.35rem !important;
  overflow:visible !important; border:0 !important; box-shadow:none !important; }
.st-key-nav [role="tab"] { width:100%; height:2.3rem !important; justify-content:flex-start !important;
  padding:0 .8rem !important; margin:0 !important; border:0 !important; border-radius:.7rem;
  background:transparent; color:#F1E6E9 !important; cursor:pointer; }
.st-key-nav [role="tab"] p { font-size:.98rem !important; color:inherit !important; }
.st-key-nav [role="tab"]:hover { background:rgba(255,255,255,.08); }
.st-key-nav [role="tab"][aria-selected="true"] { background:__PRIMARY__; color:#fff !important; font-weight:700; }
.st-key-nav [data-baseweb="tab-highlight"], .st-key-nav [data-baseweb="tab-border"],
.st-key-nav .react-aria-SelectionIndicator { display:none !important; }
.st-key-nav [role="tabpanel"] { padding:0 !important; }
.fmock { display:none; opacity:.45; filter:blur(.6px); pointer-events:none; user-select:none; }
.fm-p { display:flex; flex-wrap:wrap; gap:.35rem; margin-bottom:.3rem; }
.fm-p span { padding:.2rem .7rem; border-radius:999px; background:#3C2D32; border:1px solid #58444B;
  color:#F1E6E9; font-size:.82rem; }
.fm-s { padding:.4rem .7rem; border-radius:.6rem; background:#3C2D32; border:1px solid #58444B;
  color:#B9A8AE; font-size:.84rem; }
.fm-b { margin-top:.6rem; padding:.4rem; text-align:center; border-radius:.7rem; border:1px solid #58444B;
  color:#F1E6E9; font-size:.9rem; }
/* halaman Modelling dan Jadi, Beli Lagi?: filter default, buram, tidak bisa dipencet */
.stApp:has(.st-key-nav [role="tab"]:nth-of-type(n+3)[aria-selected="true"]) .st-key-filter_on { display:none !important; }
.stApp:has(.st-key-nav [role="tab"]:nth-of-type(n+3)[aria-selected="true"]) .fmock { display:block; }
@media (max-width: 767px) {
  .nav-space { display:none; }
  .st-key-nav [role="tablist"] { position:static !important; width:100%; flex-direction:row !important;
    flex-wrap:wrap !important; background:#2A1F22; border-radius:.9rem; padding:.3rem !important; }
  .st-key-nav [role="tab"] { width:auto; }
}
.side-h { color:__PINK2__; font-size:.68rem; letter-spacing:.18em; text-transform:uppercase;
  font-weight:700; margin:1.2rem 0 .1rem 0; }
section[data-testid="stSidebar"] [data-baseweb="select"] > div {
  background:#3C2D32; border:1px solid #58444B; border-radius:.6rem; min-height:0; font-size:.84rem; }
section[data-testid="stSidebar"] [data-baseweb="select"] input,
section[data-testid="stSidebar"] [data-baseweb="select"] div { color:#fff; }
.side-l { color:#E3D2D7; font-size:.82rem; margin:.4rem 0 .1rem 0; }
section[data-testid="stSidebar"] [data-testid="stPills"] { gap:.35rem; }
section[data-testid="stSidebar"] [data-testid="stPills"] button { min-height:0; padding:.2rem .7rem; border-radius:999px;
  background:#3C2D32; border:1px solid #58444B; color:#F1E6E9; }
section[data-testid="stSidebar"] [data-testid="stPills"] button p { font-size:.82rem !important; color:inherit !important; }
section[data-testid="stSidebar"] [data-testid="stPills"] button[kind="pillsActive"],
section[data-testid="stSidebar"] [data-testid="stPills"] button[aria-checked="true"],
section[data-testid="stSidebar"] [data-testid="stPills"] button[data-testid="stBaseButton-pillsActive"] { background:__PRIMARY__; border-color:__PRIMARY__; color:#fff; }
.st-key-reset button { justify-content:center !important; border:1px solid #58444B !important; margin-top:.3rem; }
.st-key-reset button:disabled { opacity:.35; }
/* halaman tanpa filter: filter tampak agak buram dan tidak bisa dipencet */
.st-key-filter_off { opacity:.45; filter:blur(.6px); pointer-events:none; user-select:none; }
.how { margin-top:.9rem; padding:.7rem .8rem; border-radius:.8rem; background:rgba(255,255,255,.08);
  color:#F1E6E9; font-size:.78rem; line-height:1.4; }
.how b { color:__PINK2__; }
.src { color:#B9A8AE; font-size:.7rem; margin-top:.7rem; line-height:1.4; }

/* ---------- header ---------- */
.hdr { height:5.2rem; overflow:hidden; }
.ttl { font-family:'Playfair Display',serif; font-weight:700; font-size:3.2rem; line-height:1.08; color:__INK__; letter-spacing:-.01em; }
.ttl i { font-style:italic; font-weight:500; color:__PRIMARY__; padding-right:.06em;
  background:linear-gradient(100deg,__DEEP__ 0%,__PRIMARY__ 45%,#F47A97 100%); -webkit-background-clip:text; background-clip:text; -webkit-text-fill-color:transparent; }
.sub { color:__MUTED__; font-size:1.05rem; margin-top:.3rem; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.chips { display:flex; justify-content:flex-end; align-items:center; gap:.6rem; height:5rem; }
.chip { display:flex; flex-direction:column; justify-content:center; min-width:5.6rem; height:4.3rem; box-sizing:border-box;
  padding:.4rem 1rem; background:#fff; border:1px solid __LINE__; border-radius:1rem; line-height:1.15;
  font-size:.86rem; color:__MUTED__; box-shadow:0 1px 3px rgba(60,20,30,.05); }
.chip b { font-family:'Playfair Display',serif; font-size:1.7rem; font-weight:600; color:__PRIMARY__; line-height:1.1; }

/* ---------- kartu ---------- */
[class*="st-key-card"] {
  background:#fff !important; border:1px solid __LINE__ !important; border-radius:1.1rem !important;
  box-shadow:0 1px 3px rgba(60,20,30,.05); padding:.95rem 1.1rem .8rem 1.1rem !important;
  overflow:hidden !important; box-sizing:border-box; }
[class*="st-key-card"] { position:relative;
  transition:transform .6s cubic-bezier(.45,.05,.25,1), box-shadow .2s ease, border-color .2s ease; }
[class*="st-key-card"]:hover { box-shadow:0 10px 26px rgba(226,59,94,.14); border-color:__PINK2__ !important; }
.kpi { transition:box-shadow .2s ease, border-color .2s ease; }
.kpi:hover, .stat:hover { box-shadow:0 10px 26px rgba(226,59,94,.14); border-color:__PINK2__; }
.stat { transition:box-shadow .2s ease, border-color .2s ease; }
[class*="st-key-card"][data-testid="stVerticalBlock"],
[class*="st-key-card"] [data-testid="stVerticalBlock"] { gap:.25rem; }
[class*="st-key-cardr"], [class*="st-key-cardm"], [class*="st-key-cardq"], [class*="st-key-carde"], [class*="st-key-cardt"],
[data-testid="stLayoutWrapper"]:has(> [class*="st-key-cardr"]),
[data-testid="stLayoutWrapper"]:has(> [class*="st-key-cardm"]),
[data-testid="stLayoutWrapper"]:has(> [class*="st-key-cardq"]),
[data-testid="stLayoutWrapper"]:has(> [class*="st-key-carde"]),
[data-testid="stLayoutWrapper"]:has(> [class*="st-key-cardt"]) {
  height:var(--row) !important; flex:0 0 var(--row) !important; }
/* halaman Modelling: kartu potret (setinggi layar) dan kartu bertumpuk (sepertiga) */
[class*="st-key-cardp"], [data-testid="stLayoutWrapper"]:has(> [class*="st-key-cardp"]) {
  height:var(--full) !important; flex:0 0 var(--full) !important; }
[class*="st-key-cards"], [data-testid="stLayoutWrapper"]:has(> [class*="st-key-cards"]) {
  height:var(--third) !important; flex:0 0 var(--third) !important; }
[class*="st-key-cards"] { padding:.7rem .95rem .55rem .95rem !important; }
[class*="st-key-cards"] .chead { height:2.75rem; }
[class*="st-key-cards"] .cbar { margin-bottom:.3rem; }
[class*="st-key-cards"] .res { height:2.3rem; font-size:max(11px,.78rem); line-height:1.3; }
[class*="st-key-card"] > [data-testid="stElementContainer"] { flex-shrink:0 !important; }
/* grafik mengisi sisa ruang kartu, tidak pernah melebihi kartu */
[data-testid="stMain"] [class*="st-key-card"] > [data-testid="stElementContainer"]:has([data-testid="stPlotlyChart"]) {
  flex:1 1 0 !important; min-height:0 !important; height:auto !important; overflow:hidden !important; }
[data-testid="stMain"] [class*="st-key-card"] [data-testid="stPlotlyChart"] { height:100% !important; }
.chead { height:3.1rem; overflow:hidden; }
.cbar { width:1.7rem; height:.2rem; border-radius:.2rem; background:__PRIMARY__; margin-bottom:.4rem; }
.ct { font-family:'Playfair Display',serif; font-size:1.12rem; font-weight:700; color:__INK__; line-height:1.2;
  white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.cs { font-size:.84rem; color:__MUTED__; margin-top:.05rem; white-space:nowrap; overflow:hidden;
  text-overflow:ellipsis; }
.res { height:3rem; overflow:hidden; font-size:.84rem; line-height:1.35; color:__INK__; }
.res b { color:__PRIMARY__; }

/* kpi: klik untuk membalik kartu */
.kpi { position:relative; display:block; height:6.4rem; border:1px solid __LINE__; border-radius:1.1rem;
  background:linear-gradient(135deg,var(--t1) 0%,#fff 78%); box-sizing:border-box;
  box-shadow:0 1px 3px rgba(60,20,30,.05);
  transition:transform .6s cubic-bezier(.45,.05,.25,1), box-shadow .2s ease, border-color .2s ease; }
.kpi > summary { list-style:none; cursor:pointer; display:block; height:100%; box-sizing:border-box;
  padding:.8rem 1.1rem; border-radius:1.1rem; position:relative; overflow:hidden; }
.kpi > summary::-webkit-details-marker { display:none; }
.kpi .kf::before { content:""; position:absolute; left:0; top:.9rem; bottom:.9rem; width:.28rem;
  border-radius:0 .3rem .3rem 0; background:var(--t2); }
.kpi > summary:focus-visible { outline:2px solid __PRIMARY__; outline-offset:2px; }
.kpi .kl::after { content:"i"; display:inline-grid; place-items:center; width:.95rem; height:.95rem; margin-left:.35rem;
  border-radius:50%; border:1px solid var(--t2); color:var(--t2); font-size:.62rem; font-style:italic; vertical-align:.08rem; }
.kpi[open] { transform:perspective(900px) rotateY(180deg); border-color:var(--t2); }
.kpi .kf { transition:visibility 0s linear .3s; }
.kpi[open] .kf { visibility:hidden; }
.kpi .kb { position:absolute; inset:0; z-index:2; box-sizing:border-box; transform:rotateY(180deg);
  display:flex; flex-direction:column; justify-content:center; padding:.6rem 1rem; border-radius:1.1rem;
  background:#fff; font-size:max(11px,.8rem); line-height:1.35; color:__INK__;
  visibility:hidden; transition:visibility 0s linear .3s; }
.kpi[open] .kb { visibility:visible; }
.kpi .kb b { color:var(--t2); }
.kpi .kb .kbh { font-size:.7rem; font-weight:900; letter-spacing:.08em; text-transform:uppercase; color:var(--t2); margin-bottom:.2rem; }
@keyframes pop { from { opacity:0; transform:translateY(-4px); } to { opacity:1; transform:none; } }
.kpi.t0 { --t1:#FDE3EA; --t2:#E23B5E; } .kpi.t1 { --t1:#FFE8DA; --t2:#D9662F; }
.kpi.t2 { --t1:#EDE4F7; --t2:#6D4C9F; } .kpi.t3 { --t1:#D9F0EF; --t2:#1F8A8A; }
.kpi.t4 { --t1:#F6ECD3; --t2:#8A6A20; }
.kring { position:absolute; right:.9rem; top:.75rem; width:2.5rem; height:2.5rem; border-radius:50%; display:grid; place-items:center;
  background:conic-gradient(var(--t2) calc(var(--p) * 1%), rgba(255,255,255,.7) 0); }
.kring::after { content:""; width:1.75rem; height:1.75rem; border-radius:50%; background:#fff; }
.kl { font-size:.84rem; font-weight:700; color:__MUTED__;
  white-space:nowrap; }
.kico { position:absolute; right:.9rem; top:.8rem; width:2.1rem; height:2.1rem; border-radius:50%; background:rgba(255,255,255,.75);
  display:grid; place-items:center; }
.kico svg { width:1.15rem; height:1.15rem; }
.kv { font-family:'Playfair Display',serif; font-size:2rem; line-height:1.15; color:__INK__; margin-top:.1rem; }
.kv small { font-family:'Lato',sans-serif; font-size:.95rem; color:__MUTED__; margin-left:.2rem; }
.ks { font-size:.8rem; color:var(--t2); font-weight:700; white-space:nowrap; }

/* kotak insight bergambar */
.ins { position:relative; overflow:hidden; box-sizing:border-box; height:calc(100vh - __CHROME__);
  border-radius:1.4rem; padding:1.2rem 1.2rem 1.1rem 1.2rem; color:#fff; display:flex; flex-direction:column;
  background:linear-gradient(165deg,__DEEP__ 0%,#B82650 55%,__PRIMARY__ 100%); }
.ins > .ins-bg { position:absolute; inset:0; z-index:0; background-size:cover; opacity:.27; }
.ins > .ins-shade { position:absolute; inset:0; z-index:0;
  background:linear-gradient(180deg,rgba(110,15,45,.5) 0%,rgba(110,15,45,.12) 40%,rgba(70,8,30,.7) 100%); }
.ins > *:not(.ins-bg):not(.ins-shade) { position:relative; z-index:1; }
.tag { display:inline-block; align-self:flex-start; font-size:.8rem; font-weight:700; letter-spacing:.04em;
  padding:.3rem .7rem; border-radius:999px; background:rgba(255,255,255,.22); }
.ins-t { font-family:'Playfair Display',serif; font-weight:700; font-size:1.4rem; line-height:1.15; margin-top:.8rem; }
.ins-bigbox { margin-top:.9rem; padding:.75rem .95rem .8rem; border-radius:1rem; background:rgba(255,255,255,.15);
  border:1px solid rgba(255,255,255,.28); }
.ins-big { font-family:'Playfair Display',serif; font-weight:700; font-size:3.2rem; line-height:1; color:#fff; }
.ins-sub { font-size:max(12px,.95rem); line-height:1.3; color:#FFE9EE; margin-top:.35rem; }
.ins-how { display:flex; flex-direction:column; gap:.95rem; margin-top:1.1rem; }
.ins-pt { display:flex; gap:.7rem; align-items:flex-start; }
.ins-pt .dot { flex:none; width:.85rem; height:.85rem; border-radius:50%; background:#FFC2D0; margin-top:.28rem;
  box-shadow:0 0 0 .25rem rgba(255,255,255,.2); }
.ins-pt b { display:block; font-size:max(13px,1.08rem); font-weight:900; line-height:1.2; color:#fff; }
.ins-pt span:not(.dot) { display:block; font-size:max(12px,.95rem); line-height:1.35; margin-top:.15rem; color:#FFE9EE; }
/* key insight setengah tinggi (halaman Modelling, kanan bawah) */
.ins.half { height:var(--row); padding:.85rem 1rem .8rem; border-radius:1.1rem; }
.ins.half .tag { font-size:.72rem; padding:.22rem .6rem; }
.ins.half .ins-t { font-size:1.12rem; margin-top:.45rem; }
.ins.half .ins-bigbox { margin-top:.45rem; padding:.45rem .75rem .5rem; }
.ins.half .ins-big { font-size:2.2rem; }
.ins.half .ins-sub { font-size:max(11px,.8rem); margin-top:.2rem; }
.ins.half .ins-how { gap:.45rem; margin-top:.55rem; }
.ins.half .ins-pt { gap:.5rem; }
.ins.half .ins-pt .dot { width:.65rem; height:.65rem; margin-top:.22rem; }
.ins.half .ins-pt b { font-size:max(11.5px,.88rem); }
.ins.half .ins-pt span:not(.dot) { font-size:max(11px,.78rem); line-height:1.3; margin-top:.05rem; }
.ins-pill { margin-top:auto; font-size:max(12px,.92rem); line-height:1.35; font-weight:700; padding:.7rem .85rem;
  border-radius:.9rem; background:rgba(40,0,18,.42); }

/* kotak isian brand dan produk di kartu uji coba */
[class*="st-key-card"] [data-testid="stSelectbox"] label p { font-size:.8rem !important; font-weight:700; color:__MUTED__; }
[class*="st-key-card"] [data-testid="stSelectbox"] label { min-height:0; margin-bottom:.15rem; }
[class*="st-key-card"] [data-testid="stSelectbox"] [data-baseweb="select"] > div { min-height:2.3rem; border-radius:.7rem;
  border-color:__LINE__; background:#fff; font-size:.88rem; }
[class*="st-key-card"] [data-testid="stSelectbox"] [data-baseweb="select"] > div:hover { border-color:__PINK2__; }

/* kartu prediksi (potret) */
.pbig { margin:.5rem 0 .1rem; padding:.75rem 1rem; border-radius:1rem;
  background:linear-gradient(135deg,__BLUSH__ 0%,#fff 85%); border:1px solid __LINE__; }
.pbig-l { font-size:.78rem; font-weight:900; letter-spacing:.08em; text-transform:uppercase; color:__PRIMARY__; }
.pbig-v { font-family:'Playfair Display',serif; font-weight:700; font-size:3.4rem; line-height:1; color:__INK__; margin-top:.15rem; }
.pbig-v small { font-size:1.6rem; color:__MUTED__; margin-left:.1rem; }
.pbig-s { font-size:.82rem; color:__MUTED__; margin-top:.2rem; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.psec { font-size:.78rem; font-weight:700; color:__MUTED__; margin-top:.45rem; }
[class*="st-key-cardp"] [data-testid="stSelectbox"] { margin-bottom:.1rem; }

/* tabel prediksi beli lagi per produk */
.psum { margin:.2rem 0 .1rem; padding:.45rem .7rem .4rem; border-radius:.8rem; background:__BLUSH__; }
.psum-t { display:flex; align-items:baseline; gap:.6rem; margin-bottom:.3rem; font-size:max(11px,.84rem); }
.psum-t span { color:__MUTED__; font-size:max(10px,.74rem); white-space:nowrap; overflow:hidden; text-overflow:ellipsis; min-width:0; }
.psum .pleg { flex-wrap:wrap; row-gap:.1rem; } .psum .pleg em { font-size:max(10px,.7rem); }
.psum .pleg { margin:.3rem 0 0; }
/* tabel mengisi sisa tinggi kartu (judul, isian, dan ringkasan sekitar 14rem) */
[class*="st-key-card"] [data-testid="stDataFrameResizable"] { height:calc(var(--row) - 14.2rem) !important; min-height:6rem; }
[class*="st-key-cardp"] [data-testid="stDataFrameResizable"] { height:calc(var(--full) - 14.2rem) !important; }
/* tabel prediksi hanya bisa digulir ke atas-bawah */
[class*="st-key-cardp"] .dvn-scroller { overflow-x:hidden !important; }
[class*="st-key-card"] [data-testid="stDataFrame"] { height:auto !important; }
.ptab { max-height:calc(var(--row) - 9.3rem); overflow:auto; margin-top:.15rem; }
.ptab table { width:100%; border-collapse:collapse; table-layout:fixed; font-size:max(11px,.84rem); color:__INK__; }
.ptab th { position:sticky; top:0; z-index:1; background:#fff; text-align:left; font-weight:700; color:__MUTED__;
  font-size:max(10.5px,.76rem); padding:.3rem .4rem; border-bottom:1px solid __LINE__; }
.ptab th:nth-child(1) { width:34%; } .ptab th:nth-child(2) { width:11%; } .ptab th:nth-child(3) { width:10%; }
.ptab th:nth-child(5) { width:14%; }
.ptab.semua th:nth-child(1) { width:29%; } .ptab.semua th:nth-child(2) { width:14%; }
.ptab.semua th:nth-child(3) { width:9%; } .ptab.semua th:nth-child(4) { width:9%; }
.ptab.semua th:nth-child(5) { width:auto; } .ptab.semua th:nth-child(6) { width:12%; }
.ptab td { padding:.32rem .4rem; border-bottom:1px solid __LINE__; vertical-align:middle; }
.ptab .num { text-align:right; font-variant-numeric:tabular-nums; }
.ptab .pn1 { white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.ptab tr.tot td { background:__BLUSH__; font-weight:700; }
.ptab tbody tr:hover td { background:#FFF6F8; }
.pleg { display:flex; gap:.8rem; align-items:center; font-size:max(10.5px,.76rem); color:__MUTED__; margin-bottom:.15rem; }
.pleg span { display:flex; align-items:center; gap:.3rem; color:__INK__; }
.pleg i { width:.7rem; height:.7rem; border-radius:.2rem; display:inline-block; }
.pleg em { margin-left:auto; font-style:normal; }
.sbar { display:flex; height:1.05rem; border-radius:.35rem; overflow:hidden; background:__LINE__;
  transform-origin:left center; animation:growX 1s cubic-bezier(.22,.8,.25,1) both; }
.sbar i { display:flex; align-items:center; justify-content:center; height:100%; font-style:normal;
  font-size:max(9.5px,.68rem); font-weight:700; color:#fff; }
.sbar i + i { border-left:2px solid #fff; }

/* hasil tebakan model */
.pred { display:grid; grid-template-columns:repeat(3,1fr); gap:.55rem; margin:.35rem 0 .15rem; }
.pred .pt { border:1px solid __LINE__; border-radius:.9rem; padding:.4rem .65rem .5rem; background:#fff; }
.pred .pt.on { background:__BLUSH__; border-color:__PRIMARY__; }
.pred .pl { font-size:.8rem; color:__MUTED__; font-weight:700; }
.pred .pn { font-family:'Playfair Display',serif; font-weight:700; font-size:1.7rem; line-height:1.1; color:__INK__; }
.pred .pb { height:.32rem; border-radius:99px; background:__LINE__; margin-top:.3rem; overflow:hidden; }
.pred .pb i { display:block; height:100%; }

/* teks dalam kartu */
.bl { margin:.1rem 0 0 0; padding-left:1.05rem; font-size:max(11.5px,.9rem); line-height:1.38; color:__INK__; }
.bl li { margin-bottom:.35rem; } .bl b { color:__PRIMARY__; }
.goal { display:flex; gap:.6rem; align-items:center; margin-top:.3rem; font-size:max(11.5px,.92rem); line-height:1.3; }
.goal .n { flex:0 0 1.4rem; height:1.4rem; border-radius:50%; background:__BLUSH__; color:__PRIMARY__;
  font-weight:900; font-size:.82rem; display:flex; align-items:center; justify-content:center; }
.lead { font-size:max(11.5px,.92rem); line-height:1.4; margin-top:.1rem; }
.lead b { color:__PRIMARY__; }
.strip { display:flex; gap:.4rem; margin-top:.45rem; }
.strip div { flex:1; background:__BLUSH__; border-radius:.7rem; padding:.3rem .3rem; text-align:center;
  font-size:.68rem; letter-spacing:.04em; color:__MUTED__; text-transform:uppercase; }
.strip b { display:block; font-family:'Playfair Display',serif; font-size:1.15rem; letter-spacing:0;
  color:__PRIMARY__; text-transform:none; }
.flow { display:flex; flex-direction:column; gap:.35rem; margin-top:.1rem; position:relative; }
.step { display:flex; gap:.7rem; align-items:center; position:relative; }
.step:not(:last-child)::after { content:""; position:absolute; left:.78rem; top:1.9rem; height:.95rem; width:2px; background:__PINK2__; }
.step .n { flex:0 0 1.6rem; height:1.6rem; border-radius:50%; background:__PRIMARY__; color:#fff;
  font-weight:900; font-size:.82rem; display:flex; align-items:center; justify-content:center; }
.step .t { font-size:.82rem; line-height:1.25; } .step .t b { display:block; font-size:max(11.5px,.92rem); }
.step .t span { color:__MUTED__; }
.stat { height:9rem; background:#fff; border:1px solid __LINE__; border-radius:1.1rem; padding:.8rem 1.1rem;
  box-sizing:border-box; box-shadow:0 1px 3px rgba(60,20,30,.05); overflow:hidden; }
.stat .sb { overflow:hidden; display:flex; align-items:center; justify-content:space-between; gap:.7rem; margin-top:.2rem; }
.stat .st1 { flex:1; min-width:0; }
.stat .sv { font-family:'Playfair Display',serif; font-size:1.9rem; line-height:1.1; color:__PRIMARY__; }
.stat .sd { font-size:.8rem; line-height:1.25; margin-top:.15rem; color:__INK__; }
.sviz { flex:0 0 auto; display:flex; justify-content:center; }
.mbs.n3 { gap:.45rem; } .mbs.n3 .mb { width:2rem; }
.stat .ring { width:4.2rem; height:4.2rem; } .stat .ring span { width:3rem; height:3rem; font-size:1rem; }
.mbs { display:flex; gap:.7rem; align-items:flex-end; height:5.2rem; }
.mb { display:flex; flex-direction:column; justify-content:flex-end; align-items:center; height:100%; width:2.3rem; }
.mb b { font-size:max(10.5px,.74rem); color:__INK__; margin-bottom:.15rem; }
.mbv { width:100%; border-radius:.45rem .45rem .2rem .2rem; min-height:.25rem; }
.mb span { font-size:.7rem; color:__MUTED__; margin-top:.2rem; }
.dbw { width:9.5rem; display:flex; flex-direction:column; gap:.3rem; }
.db { display:flex; flex-direction:column; gap:.1rem; }
.db > span { font-size:.68rem; color:__MUTED__; font-weight:700; }
.dbt { display:flex; height:1.05rem; border-radius:.35rem; overflow:hidden; transform-origin:left center;
  animation:growX 1s cubic-bezier(.22,.8,.25,1) calc(var(--ad,0s) + .35s) both; }
.dbt i { display:flex; align-items:center; justify-content:center; font-style:normal; font-size:max(9.5px,.66rem);
  font-weight:700; color:#fff; }
.dbt i + i { border-left:2px solid #fff; }
.dbl { display:flex; gap:.5rem; font-size:.62rem; color:__MUTED__; }
.dbl span { display:flex; align-items:center; gap:.2rem; }
.dbl i { width:.55rem; height:.55rem; border-radius:.15rem; display:inline-block; }
.ring { width:4.8rem; height:4.8rem; border-radius:50%; display:grid; place-items:center;
  background:conic-gradient(__PRIMARY__ calc(var(--p) * 1%), __BLUSH__ 0); }
.ring span { width:3.5rem; height:3.5rem; border-radius:50%; background:#fff; display:grid; place-items:center;
  font-family:'Playfair Display',serif; font-size:1.1rem; color:__INK__; }

/* toggle: selalu satu baris, huruf mengecil kalau tidak muat */
[data-testid="stMain"] [data-testid="stElementContainer"]:has(> [data-testid="stButtonGroup"]) { width:100% !important; align-self:stretch !important; }
[data-testid="stMain"] [data-testid="stButtonGroup"] { container-type:inline-size; width:100%; }
[data-testid="stMain"] [data-testid="stButtonGroup"] [role="radiogroup"],
[data-testid="stMain"] [data-testid="stButtonGroup"] [role="toolbar"] { flex-wrap:nowrap !important; gap:.25rem !important; width:100%; }
[data-testid="stMain"] [data-testid="stButtonGroup"] button { flex:0 1 auto; min-width:0; min-height:0; padding:.14rem .45rem !important;
  border-radius:.55rem !important; background:#fff !important; border:1px solid __LINE__ !important; color:__INK__ !important; }
[data-testid="stMain"] [data-testid="stButtonGroup"] button p {
  font-size:.82rem !important; white-space:nowrap !important; overflow:hidden; text-overflow:ellipsis; color:inherit !important; }
[data-testid="stMain"] [data-testid="stButtonGroup"] button[aria-checked="true"],
[data-testid="stMain"] [data-testid="stButtonGroup"] button[aria-pressed="true"],
[data-testid="stMain"] [data-testid="stButtonGroup"] button[kind*="Active"] {
  background:__BLUSH__ !important; border-color:__PRIMARY__ !important; color:__PRIMARY__ !important; font-weight:700; }
[data-testid="stMain"] [data-testid="stButtonGroup"] button[aria-checked="true"] p { font-weight:700; }
[data-testid="stSegmentedControl"] { margin:.1rem 0 .25rem 0; }
[data-testid="stSegmentedControl"] button { padding:.12rem .6rem; min-height:0; background:#fff !important;
  border:1px solid __LINE__ !important; color:__INK__ !important; }
[data-testid="stSegmentedControl"] button p { color:inherit !important; }
[data-testid="stSegmentedControl"] button[kind="segmented_controlActive"],
[data-testid="stSegmentedControl"] button[aria-checked="true"],
[data-testid="stSegmentedControl"] button[data-testid="stBaseButton-segmented_controlActive"] {
  background:__BLUSH__ !important; border-color:__PRIMARY__ !important; color:__PRIMARY__ !important; }
[data-testid="stSegmentedControl"] button p { font-size:.82rem !important; }

/* ---------- keadaan kosong, tombol peringkat, pill ---------- */
.empty { margin-top:1rem; padding:1.4rem 1.6rem; background:#fff; border:1px dashed __PINK2__; border-radius:1.1rem; }
.empty-t { font-family:'Playfair Display',serif; font-size:1.4rem; font-weight:700; color:__INK__; }
.empty-s { margin-top:.4rem; font-size:.95rem; color:__MUTED__; line-height:1.45; max-width:34rem; }
[class*="st-key-reset_empty"] button { margin-top:.8rem; border:1px solid __PRIMARY__ !important; color:__PRIMARY__ !important; background:#fff !important; }
.st-key-btn_prod { padding-top:1.1rem; }
.st-key-btn_prod button { width:100%; background:__PRIMARY__ !important; color:#fff !important; border:0 !important; border-radius:.8rem;
  min-height:2.6rem; font-weight:700; box-shadow:0 6px 16px rgba(226,59,94,.25); }
.st-key-btn_prod button p { color:#fff !important; font-size:.92rem !important; }
.st-key-btn_prod button:hover { background:__DEEP__ !important; }
section[data-testid="stSidebar"] [data-testid="stPills"] button, section[data-testid="stSidebar"] [data-testid="stPills"] [role="button"] {
  background:#3C2D32 !important; border:1px solid #58444B !important; color:#F1E6E9 !important; }
section[data-testid="stSidebar"] [data-testid="stPills"] button[aria-checked="true"], section[data-testid="stSidebar"] [data-testid="stPills"] button[kind="pillsActive"],
section[data-testid="stSidebar"] [data-testid="stPills"] button[data-testid="stBaseButton-pillsActive"] {
  background:__PRIMARY__ !important; border-color:__PRIMARY__ !important; color:#fff !important; }
section[data-testid="stSidebar"] [data-baseweb="tag"] { max-width:100%; background:__PRIMARY__; font-size:.74rem; }

/* ---------- penjelasan kartu: klik judul, kartu berbalik ---------- */
.cd > summary { list-style:none; cursor:pointer; }
.cd > summary::-webkit-details-marker { display:none; }
.cd > summary .chead { position:relative; }
.cd > summary:hover .ct { color:__PRIMARY__; }
.cd > summary:focus-visible { outline:2px solid __PRIMARY__; outline-offset:3px; border-radius:.4rem; }
/* elemen di antara kartu dan sisi belakang tidak boleh jadi patokan posisi */
[class*="st-key-card"] :is([data-testid="stElementContainer"], [data-testid="stMarkdown"],
  [data-testid="stMarkdownContainer"], .element-container, .stMarkdown):has(.cd) { position:static !important; }
.cinfo { position:absolute; right:0; top:.45rem; width:1.25rem; height:1.25rem; border-radius:50%; display:grid; place-items:center;
  border:1px solid __PRIMARY__; color:__PRIMARY__; font-size:.78rem; font-style:italic; font-family:'Playfair Display',serif;
  background:#fff; transition:background .15s ease, color .15s ease; }
.cd > summary:hover .cinfo { background:__PRIMARY__; color:#fff; }
[class*="st-key-card"]:has(.cd[open]) { transform:perspective(1600px) rotateY(180deg); border-color:__PINK2__ !important; }
[class*="st-key-card"] > * { transition:visibility 0s linear .3s; }
[class*="st-key-card"]:has(.cd[open]) > * { visibility:hidden; }
.cback { position:absolute; inset:0; z-index:5; box-sizing:border-box; transform:rotateY(180deg);
  display:flex; flex-direction:column; gap:.55rem; padding:1.1rem 1.3rem; overflow:auto; border-radius:1.1rem;
  background:linear-gradient(160deg,#FFF3F6 0%,#fff 65%); color:__INK__; cursor:pointer;
  visibility:hidden; transition:visibility 0s linear .3s; }
.cd[open] .cback { visibility:visible; }
.cbt { font-family:'Playfair Display',serif; font-size:1.12rem; font-weight:700; line-height:1.2; }
.cbp { font-size:max(11.5px,.88rem); line-height:1.42; }
.cbp b { display:block; font-size:.7rem; font-weight:900; letter-spacing:.08em; text-transform:uppercase; color:__PRIMARY__; margin-bottom:.05rem; }
.chint { margin-top:auto; color:__MUTED__; font-size:.74rem; }

/* ---------- responsif (titik putus: 1279, 1023, 767, 560 px) ---------- */
@media (max-width: 1279px), (max-height: 560px) {
  html { font-size:clamp(13px, 0.9vw + 6px, 16px) !important; }
  [class*="st-key-pg"] { --row:27rem !important; --full:40rem !important; --third:25rem !important; }
  [data-testid="stMain"], section.main { overflow-y:auto !important; overflow-x:hidden !important; }
  .block-container { padding:1rem 1.2rem 3rem 1.2rem !important; }
  [data-testid="stHorizontalBlock"] { flex-wrap:wrap !important; }
  [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] { flex:1 1 18rem !important; min-width:min(100%,18rem) !important; }
  [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:has(.ins) { flex:1 1 100% !important; }
  [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:has(.kpi) { flex:1 1 10rem !important; min-width:min(100%,10rem) !important; }
  [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:has(.stat) { flex:1 1 15rem !important; }
  .hdr { height:auto; } .sub { white-space:normal; }
  .chips { height:auto; justify-content:flex-start; flex-wrap:wrap; margin-bottom:.5rem; }
  .ins, .ins.half { height:auto; min-height:0; }
  .ins-pill { margin-top:1rem; }
  .pred { grid-template-columns:1fr; }
  .ct, .cs { white-space:normal; }
  .chead { height:auto; min-height:3.1rem; }
  [data-testid="stSegmentedControl"] button, section[data-testid="stSidebar"] [data-testid="stPills"] button { min-height:2.3rem; }
  .stApp button, .stApp [role="button"] { touch-action:manipulation; }
}
@media (max-width: 1023px) {
  .ttl { font-size:2.6rem; }
  [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] { flex:1 1 20rem !important; }
  .ins-how { display:grid; grid-template-columns:repeat(auto-fit,minmax(15rem,1fr)); gap:1rem; }
}
@media (max-width: 767px) {
  .block-container { padding:.8rem 1rem 3rem 1rem !important; }
  .ttl { font-size:2.1rem; }
  [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] { flex:1 1 100% !important; min-width:100% !important; }
  [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:has(.kpi) { flex:1 1 calc(50% - .5rem) !important; min-width:calc(50% - .5rem) !important; }
  [class*="st-key-pg"] { --row:28rem !important; }
}
@media (max-width: 560px) {
  .chip { min-width:0; flex:1; padding:.4rem .6rem; }
  .kpi .kv { font-size:1.7rem; } .kring { display:none; }
}
@media (prefers-reduced-motion: reduce) {
  * { transition:none !important; animation:none !important; }
}
.stApp button:focus-visible, .stApp summary:focus-visible { outline:2px solid __PRIMARY__ !important; outline-offset:2px; }
</style>
"""
CSS = CSS.replace("__ROWS__", "\n".join(
    f".st-key-pg{i} {{ --row: {ROW_VAR[p]}; }}" for i, p in enumerate(PAGES)))
for k, v in {"__BG__": BG, "__INK__": INK, "__GAP__": GAPR, "__CHROME__": CHROME,
             "__PINK2__": PINK2, "__PRIMARY__": PRIMARY, "__MUTED__": MUTED,
             "__LINE__": LINE, "__DEEP__": DEEP, "__BLUSH__": BLUSH}.items():
    CSS = CSS.replace(k, v)


# ---------------------------------------------------------------- helpers
def fmt(x, d=1):
    return f"{x:.{d}f}".replace(".", ",")


def idn(n):
    return f"{int(n):,}".replace(",", ".")


def esc(s):
    return html.escape(str(s))


@st.cache_data(show_spinner=False)
def _read(path, mtime):
    return pd.read_csv(path)


def load_csv(name):
    p = os.path.join(DATA_DIR, name)
    return _read(p, os.path.getmtime(p)).copy() if os.path.exists(p) else None


@st.cache_data(show_spinner=False)
def img_b64(name):
    p = os.path.join(ASSET_DIR, name)
    if not os.path.exists(p):
        return None
    with open(p, "rb") as f:
        return base64.b64encode(f.read()).decode()


def pct_yes(s):
    return float((s == "Yes").mean() * 100) if len(s) else float("nan")


def safe(x, d=0):
    return "-" if x != x else fmt(x, d)


_n = [0]
_c = [0]


def mix(c1, c2, t):
    """Campur dua warna hex; t=0 memberi c1, t=1 memberi c2."""
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    t = max(0.0, min(1.0, t))
    return "#%02x%02x%02x" % tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def ramp(values, lo=PINK2, hi=PRIMARY):
    """Warna per nilai: makin besar makin pekat."""
    vmin, vmax = min(values), max(values)
    span = (vmax - vmin) or 1
    return [mix(lo, hi, 0.2 + 0.8 * (v - vmin) / span) for v in values]


def sel_points(ev):
    """Titik yang diklik pengguna pada grafik (kosong jika belum ada)."""
    try:
        return list(ev["selection"]["points"])
    except Exception:
        try:
            return list(ev.selection.points)
        except Exception:
            return []


def plot(fig, legend=None, margin=None, key=None, select=None):
    # select: None, "rerun", atau fungsi yang dipanggil saat titik diklik.
    # Tinggi grafik diatur CSS (mengisi sisa ruang kartu).
    fig.update_layout(
        height=260, margin=margin or dict(l=2, r=10, t=4, b=2),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family=FONT, size=12, color=INK), bargap=0.3,
        legend=dict(orientation="h", yanchor="bottom", y=1.0, xanchor="left",
                    x=0, font=dict(size=12, color=INK)),
        legend_title_text="",
        hoverlabel=dict(bgcolor="white", bordercolor=PINK2,
                        font=dict(family=FONT, color=INK, size=13)))
    fig.update_xaxes(zeroline=False, tickfont=dict(size=12, color=INK),
                     linecolor=LINE, automargin=True)
    fig.update_yaxes(zeroline=False, tickfont=dict(size=12, color=INK),
                     automargin=True)
    try:  # sudut batang membulat (Plotly 5.24 ke atas); versi lama melewatinya
        fig.update_traces(marker_cornerradius=6, selector=dict(type="bar"))
    except Exception:
        pass
    if legend:
        fig.update_layout(legend=legend)
    _n[0] += 1
    # awalan key menentukan arah animasi tumbuh: gh = batang mendatar,
    # gv = batang tegak/lainnya (lihat CSS "grafik tumbuh")
    if not key:
        datar = any(getattr(t, "orientation", None) == "h" for t in fig.data)
        key = f"{'gh' if datar else 'gv'}_pc{_n[0]}"
    kw = {"config": {"displayModeBar": False}, "key": key, "theme": None}
    modes = [dict(on_select=select, selection_mode="points"), {}] if select \
        else [{}]
    for sm in modes:
        for extra in ({"width": "stretch"}, {"use_container_width": True}, {}):
            try:
                return st.plotly_chart(fig, **kw, **sm, **extra)
            except TypeError:
                continue
    return None


ANIM = {"i": 0}


def next_ad():
    """Jeda animasi masuk untuk kotak berikutnya (urutan kiri ke kanan,
    atas ke bawah). Bila bukan saat masuk halaman, jedanya nol."""
    d = 0.03 + ANIM["i"] * 0.03
    ANIM["i"] += 1
    return d


def ad_style(d):
    return f'style="--ad:{d:.2f}s;--cd:{(d + 0.12) if d else 0.05:.2f}s"'


def card(kind):
    """kind: r = kartu grafik, t = grafik + toggle, e = grafik + satu baris
    keterangan, m = kartu model (toggle + keterangan), q = halaman 4."""
    _c[0] += 1
    key = f"card{kind}{_c[0]}"
    d = next_ad()
    st.markdown(f'<style class="adv">.st-key-{key} {{ --ad:{d:.2f}s; '
                f'--cd:{(d + 0.12) if d else 0.05:.2f}s; }}</style>'
                '<span class="adv"></span>', unsafe_allow_html=True)
    for kw in ({"border": True, "key": key}, {"border": True}):
        try:
            return st.container(**kw)
        except TypeError:
            continue


def card_head(title, sub="", ins=None):
    """Judul kartu. Kalau ada `ins` (daftar pasangan label dan teks), judul
    bisa diklik dan kartu berbalik menampilkan penjelasan singkat."""
    head = (f'<div class="chead"><div class="cbar"></div>'
            f'<div class="ct">{title}</div><div class="cs">{sub}</div>'
            + ('<span class="cinfo">i</span>' if ins else '') + '</div>')
    if not ins:
        st.markdown(head, unsafe_allow_html=True)
        return
    paras = "".join(f'<div class="cbp"><b>{a}</b>{b}</div>' for a, b in ins)
    st.markdown(
        f'<details class="cd"><summary>{head}<div class="cback">'
        f'<div class="cbt">{title}</div>{paras}'
        f'<div class="chint">Klik kartu untuk membalik kembali</div></div>'
        f'</summary></details>', unsafe_allow_html=True)


def result(txt):
    st.markdown(f'<div class="res">{txt}</div>', unsafe_allow_html=True)


TOGGLE_CSS = []


def tab_now(key, options):
    """Tab yang sedang aktif, dibaca sebelum tombol tab digambar, supaya
    penjelasan di balik kartu bisa mengikuti tab."""
    v = st.session_state.get(key)
    return v if v in options else options[0]


def toggle(options, key):
    """Tombol tab. Ukuran huruf dihitung dari lebar kartu dan panjang label,
    jadi semua tab selalu muat dalam satu baris."""
    n, huruf = len(options), sum(len(o) for o in options)
    ruang = n * 1.05 + (n - 1) * 0.25
    TOGGLE_CSS.append(
        f"[data-testid=\"stMain\"] .st-key-{key} [data-testid=\"stButtonGroup\"] "
        f"button p {{ font-size:max(8px, min(.82rem, "
        f"calc((100cqi - {ruang:.2f}rem) / {huruf * 0.5:.2f}))) !important; }}")
    try:
        v = st.segmented_control("Tampilan", options, default=options[0],
                                 key=key, label_visibility="collapsed")
    except Exception:
        v = st.radio("Tampilan", options, horizontal=True, key=key,
                     label_visibility="collapsed")
    return v or options[0]


ICON = {  # ikon sederhana untuk kartu KPI (viewBox 24x24)
    "chat": "M4 4h16a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H9l-5 4v-4a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2z",
    "box": "M12 2l9 4.5v9L12 20l-9-4.5v-9L12 2zm0 2.4L6.2 7.3 12 10.2l5.8-2.9L12 4.4zM5 9.2v5.1l6 3V12.2L5 9.2zm14 0l-6 3v5.1l6-3V9.2z",
    "heart": "M12 21s-8-5.3-8-11a4.5 4.5 0 0 1 8-2.8A4.5 4.5 0 0 1 20 10c0 5.7-8 11-8 11z",
    "star": "M12 2l3 6.3 6.9.9-5 4.8 1.3 6.9L12 17.6l-6.2 3.3 1.3-6.9-5-4.8 6.9-.9L12 2z",
    "thumb": "M2 10h4v11H2V10zm6 11V10l4-8c1.6 0 2.6 1.1 2.3 2.6L13.6 9H20a2 2 0 0 1 2 2.3l-1.4 8a2 2 0 0 1-2 1.7H8z",
}


def kpi(col, label, value, unit, sub, icon="heart", tone=0, desc="", pct=None):
    """Kartu KPI: klik untuk membalik kartu dan membaca penjelasan angkanya."""
    vis = (f'<div class="kring" style="--p:{max(0, min(100, pct)):.0f}"></div>'
           if pct is not None else
           f'<div class="kico"><svg viewBox="0 0 24 24" fill="currentColor" '
           f'style="color:var(--t2)"><path d="{ICON[icon]}"/></svg></div>')
    back = (f'<div class="kb"><div class="kbh">{label}</div>{desc}</div>'
            if desc else "")
    col.markdown(
        f'<details class="kpi t{tone}" {ad_style(next_ad())}><summary><div class="kf">{vis}'
        f'<div class="kl">{label}</div>'
        f'<div class="kv">{value}<small>{unit}</small></div>'
        f'<div class="ks">{sub}</div></div>{back}</summary></details>',
        unsafe_allow_html=True)


def insight(page, title, big, bigsub, points, pill=None, half=False):
    """Kotak Key Insight berbentuk infografis: angka besar, tiga poin pendek."""
    foto, pos = FOTO[page]
    b64 = img_b64(foto)
    bg = (f'<div class="ins-bg" style="background-image:url(data:image/jpeg;'
          f'base64,{b64});background-position:{pos}"></div>' if b64 else "")
    items = "".join(f'<div class="ins-pt"><span class="dot"></span><div>'
                    f'<b>{h}</b><span>{t}</span></div></div>'
                    for h, t in points)
    st.markdown(
        f'<div class="ins{" half" if half else ""}" {ad_style(next_ad())}>{bg}<div class="ins-shade"></div>'
        f'<div class="tag">Key insight</div>'
        f'<div class="ins-t">{title}</div>'
        f'<div class="ins-bigbox"><div class="ins-big">{big}</div>'
        f'<div class="ins-sub">{bigsub}</div></div>'
        f'<div class="ins-how">{items}</div></div>', unsafe_allow_html=True)


def stat_card(col, label, big, desc, visual):
    col.markdown(
        f'<div class="stat" {ad_style(next_ad())}><div class="kl">{label}</div><div class="sb">'
        f'<div class="st1"><div class="sv">{big}</div>'
        f'<div class="sd">{desc}</div></div>'
        f'<div class="sviz">{visual}</div></div></div>',
        unsafe_allow_html=True)


def minibars(items):
    """items: [(label, nilai 0-1, warna, teks)] jadi batang kecil bergambar."""
    cols = "".join(
        f'<div class="mb"><b>{t}</b><div class="mbv" style="height:'
        f'{max(v, 0.04) * 62:.0f}%;background:{c}"></div>'
        f'<span>{lab}</span></div>' for lab, v, c, t in items)
    return f'<div class="mbs n{len(items)}">{cols}</div>'


def duabar(items):
    """Dua batang 100%: porsi Yes dan porsi Maybe + No per kelompok."""
    rows = "".join(
        f'<div class="db"><span>{lab}</span><div class="dbt">'
        f'<i style="width:{v:.1f}%;background:{PRIMARY}">'
        f'{f"{v:.0f}%" if v >= 18 else ""}</i>'
        f'<i style="width:{100 - v:.1f}%;background:{GREY};color:{INK}">'
        f'{f"{100 - v:.0f}%" if 100 - v >= 18 else ""}</i></div></div>'
        for lab, v in items)
    leg = (f'<div class="dbl"><span><i style="background:{PRIMARY}"></i>Yes'
           f'</span><span><i style="background:{GREY}"></i>Maybe + No</span>'
           '</div>')
    return f'<div class="dbw">{rows}{leg}</div>'


def ring(pct, text):
    return (f'<div class="ring" style="--p:{pct:.0f}"><span>{text}</span>'
            '</div>')


def hbar(labels, values, color=None, text=None, colors=None, key=None,
         select=None, hover=None):
    """Bar horizontal dengan warna bergradasi; data urut naik."""
    text = text or [f"{v:.0f}%" for v in values]
    fig = go.Figure(go.Bar(
        x=values, y=labels, orientation="h",
        marker_color=colors or ramp(values), text=text,
        textposition="outside", cliponaxis=False,
        textfont=dict(size=12, color=INK),
        customdata=hover or [""] * len(values),
        hovertemplate="%{y}: %{text}<br>%{customdata}<extra></extra>"))
    fig.update_xaxes(visible=False, range=[0, max(values) * 1.3])
    fig.update_yaxes(dtick=1)
    return plot(fig, key=key, select=select)


def lolli(labels, values, colors=None, text=None, vmax=None, size=15,
          hover=None):
    """Lollipop horizontal: batang tipis dengan titik di ujungnya."""
    text = text or [f"{v:.0f}%" for v in values]
    colors = colors or ramp(values)
    # teks kursor: kalau ada `hover`, tampilkan itu saja setelah nama
    tmpl = ("%{y}<br>%{customdata}<extra></extra>" if hover and hover[0].startswith(
        "Skor relatif") else "%{y}: %{text}<br>%{customdata}<extra></extra>")
    fig = go.Figure()
    fig.add_bar(x=values, y=labels, orientation="h", width=0.12,
                marker_color=colors, hoverinfo="skip", showlegend=False)
    fig.add_scatter(
        x=values, y=labels, mode="markers+text", text=text,
        textposition="middle right", textfont=dict(size=12, color=INK),
        cliponaxis=False, showlegend=False,
        marker=dict(size=size, color=colors, line=dict(color="#fff", width=2.5)),
        customdata=hover or [""] * len(values),
        hovertemplate=tmpl)
    fig.update_xaxes(visible=False, range=[0, (vmax or max(values)) * 1.3])
    fig.update_yaxes(dtick=1)
    plot(fig)


def donut(labels, values, colors, center=None, pull=None):
    tot = float(sum(values)) or 1.0
    labels = [f"{l}  {v / tot * 100:.0f}%" for l, v in zip(labels, values)]
    fig = go.Figure(go.Pie(
        labels=labels, values=values, hole=0.68, sort=False,
        pull=pull or 0,
        title=dict(text=center or "", position="middle center",
                   font=dict(size=13, color=INK)),
        domain=dict(x=[0, 0.56], y=[0, 1]),
        marker=dict(colors=colors, line=dict(color="#fff", width=3)),
        textinfo="none",
        hovertemplate="%{label}<br>%{value:,} ulasan<extra></extra>"))
    plot(fig, legend=dict(orientation="v", x=0.62, xanchor="left", y=0.5,
                          yanchor="middle", font=dict(size=12)))


def gauge(value):
    fig = go.Figure(go.Indicator(
        mode="gauge+number", value=value,
        number=dict(suffix="%", font=dict(size=38, family="Playfair Display, serif",
                                          color=INK)),
        gauge=dict(axis=dict(range=[0, 100], tickvals=[0, 50, 100], tickwidth=0,
                             tickfont=dict(size=11, color=MUTED)),
                   bar=dict(color=PRIMARY, thickness=0.32), bgcolor=BLUSH,
                   borderwidth=0)))
    plot(fig, margin=dict(l=24, r=24, t=18, b=0))


def treemap(labels, values, scale=None):
    fig = go.Figure(go.Treemap(
        labels=labels, parents=[""] * len(labels), values=values,
        marker=dict(colors=values, line=dict(width=3, color="#fff"),
                    colorscale=scale or [[0, BLUSH], [0.5, PINK2],
                                         [1, "#EE6F8B"]]),
        texttemplate="<b>%{label}</b><br>%{value:.0f}%",
        textfont=dict(size=13, color=INK), pathbar=dict(visible=False),
        hovertemplate="%{label}: %{value:.1f}% ulasan<extra></extra>"))
    plot(fig, margin=dict(l=0, r=0, t=0, b=0))


LAMA_ORD = {"< 1 minggu": 1, "1 minggu - 1 bulan": 2, "1-3 bulan": 3,
            "3-6 bulan": 4, "6 bulan - 1 tahun": 5, "> 1 tahun": 6}
BELI_ORD = {"No": 0, "Maybe": 1, "Yes": 2}


def efek_hubungan(d):
    """Korelasi Spearman (r) tiap peubah dengan niat beli ulang.
    Niat beli ulang diberi kode No 0, Maybe 1, Yes 2. Lama pakai diberi urutan
    1 sampai 6, rekomendasi 0 atau 1. Harga min dan harga maks digabung jadi
    satu baris (diambil yang korelasinya lebih kuat)."""
    yr = d["beli_lagi"].map(BELI_ORD).astype(float).rank()

    def sp(x):
        x = pd.Series(x, index=d.index).astype(float)
        if x.nunique() < 2 or yr.nunique() < 2:
            return 0.0
        r = x.rank().corr(yr)
        return 0.0 if pd.isna(r) else float(r)

    rows, harga = [], []
    for col, nama in [("rating", "Rating"),
                      ("sub_rating_efektivitas", "Efektivitas"),
                      ("sub_rating_kemasan", "Kemasan"),
                      ("sub_rating_tekstur", "Tekstur"),
                      ("sub_rating_kualitas_harga", "Kualitas harga"),
                      ("harga_min", "Harga"),
                      ("harga_max", "Harga")]:
        (harga if nama == "Harga" else rows).append((nama, sp(d[col])))
    rows.append(max(harga, key=lambda t: abs(t[1])))
    rows.append(("Rekomendasi", sp((d["rekomendasi"] == "Yes").astype(int))))
    rows.append(("Lama pakai", sp(d["lama_penggunaan"].map(LAMA_ORD))))
    out = pd.DataFrame(rows, columns=["Peubah", "r"])
    out["abs"] = out["r"].abs()
    return out.sort_values("abs").reset_index(drop=True)


def tier_harga(d):
    """Persen ingin beli lagi per tiga tingkat harga (batas dari seluruh
    data: sepertiga termurah, tengah, termahal; harga = rata-rata min-maks)."""
    h_all = (df_all["harga_min"] + df_all["harga_max"]) / 2
    b1, b2 = h_all.quantile([1 / 3, 2 / 3])
    h = (d["harga_min"] + d["harga_max"]) / 2
    t = np.where(h <= b1, "Murah", np.where(h <= b2, "Sedang", "Mahal"))
    return {k_: pct_yes(d.loc[t == k_, "beli_lagi"])
            for k_ in ["Murah", "Sedang", "Mahal"]}


def r_of(ef, nama):
    return float(ef.loc[ef["Peubah"] == nama, "r"].iloc[0])


def kekuatan(r):
    """Label kekuatan korelasi (patokan Cohen: 0,1 lemah, 0,3 sedang, 0,5 kuat)."""
    a = abs(round(r, 2))
    return ("hampir nol" if a < 0.1 else "lemah" if a < 0.3
            else "sedang" if a < 0.5 else "kuat")


def chart_efek(d, size=15):
    """Satu ukuran saja: korelasi Spearman r. Panjang batang = besar r."""
    ef = efek_hubungan(d)
    warna = [GREY if a < 0.1 else PINK2 if a < 0.3 else PRIMARY
             for a in ef["abs"].round(2)]
    lolli(ef["Peubah"].tolist(), ef["abs"].round(3).tolist(),
          text=[f"{fmt(r_, 2)} · {kekuatan(r_)}" for r_ in ef["r"]],
          colors=warna, size=size, vmax=0.7,
          hover=[f"Korelasi Spearman r = {fmt(r_, 2)} ({kekuatan(r_)})"
                 for r_ in ef["r"]])
    return ef


def load_klas():
    return (load_csv("klasifikasi_metrics.csv"),
            load_csv("confusion_matrix.csv"),
            load_csv("feature_importance.csv"))


def klas_summary(km, cmx):
    rows = []
    for nama in km["Analisis"].unique():
        c_ = cmx[cmx["Analisis"] == nama]
        tot = c_["Jumlah"].sum()
        akt = c_.groupby("Aktual")["Jumlah"].sum()
        acc = c_.loc[c_["Prediksi"] == c_["Aktual"], "Jumlah"].sum() / tot
        rows.append(dict(analisis=nama, acc=acc * 100,
                         nir=akt.max() / tot * 100))
    return pd.DataFrame(rows)


def skor_penting(fim):
    """Skor kepentingan peubah untuk niat beli ulang, urut naik. Kolom Skor
    adalah skala relatif (peubah teratas = 100) supaya mudah dibaca; kolom
    Importance tetap angka asli dari model kelompok."""
    f = fim[fim["Analisis"] == "Niat Pembelian Ulang"].copy()
    f["Nama"] = f["Variabel"].map(PRETTY).fillna(f["Variabel"])
    f["Skor"] = f["Importance"] / f["Importance"].max() * 100
    return f.sort_values("Importance")


def hover_penting(f):
    return [f"Skor relatif {s_:.0f} dari 100 · skor asli model {fmt(a)}"
            for s_, a in zip(f["Skor"], f["Importance"])]


# ---------------------------------------------------------------- data
# Data tidak punya kolom jenis produk, jadi dikelompokkan dari kata di nama produk.
JENIS_RULES = [
    ("Pembersih wajah", ("remover", "wipes", "tissue", "micellar", "cleanser",
                         "cleansing", "foam")),
    ("Perawatan bibir", ("lip", "balm")),
    ("Masker & pad", ("mask", "pad")),
    ("Jerawat, pori & eksfoliasi", ("patch", "clay stick", "peeling")),
    ("Tabir surya", ("sun", "uv", "spf")),
    ("Toner & mist", ("toner", "priming water")),
    ("Serum & essence", ("serum", "ampoule", "essence", "booster")),
    ("Pelembap", ("cream", "creme", "moistur", "lotion", "ointment")),
]


def jenis_produk(nama):
    n = str(nama).lower()
    for label, kata in JENIS_RULES:
        if any(k in n for k in kata):
            return label
    return "Lainnya"



@st.cache_resource(show_spinner=False)
def _data_utama(mtime):
    """Data utama dibaca dan disiapkan sekali saja, lalu dipakai ulang di setiap
    pergantian halaman tanpa disalin (lebih cepat). Jangan diubah di tempat."""
    d = pd.read_csv(os.path.join(DATA_DIR, "data_bersih.csv"))
    d["jenis"] = d["nama_produk"].map(jenis_produk)
    return d


_p_utama = os.path.join(DATA_DIR, "data_bersih.csv")
df_all = _data_utama(os.path.getmtime(_p_utama)) if os.path.exists(_p_utama) \
    else None
if df_all is None:
    st.error("File `data/data_bersih.csv` belum ada.")
    st.stop()

JENIS = sorted(df_all["jenis"].unique())

page = PAGES[0]  # diganti oleh tampilkan() saat tiap halaman digambar
# CSS sama persis di setiap halaman, jadi browser tidak perlu menggambar ulang
st.markdown(CSS, unsafe_allow_html=True)


def reset_filters():
    st.session_state["f_tipe"] = []
    st.session_state["f_brand"] = []
    st.session_state["f_jenis"] = []
    st.session_state["reset_n"] = st.session_state.get("reset_n", 0) + 1


def pick_brand(chart_key):
    """Klik batang brand di grafik = jadikan filter brand."""
    pts = sel_points(st.session_state.get(chart_key))
    if pts:
        lab = pts[0].get("y")
        if lab:
            st.session_state["f_brand"] = [lab]
            st.session_state["_penuh"] = True


def reset_dari_halaman():
    reset_filters()
    st.session_state["_penuh"] = True


# ---------------------------------------------------------------- sidebar
with st.sidebar:
    lg = img_b64("logo_sociolla_putih_pink.png") or img_b64(
        "logo_sociolla_putih.png")
    logo_html = (f'<img src="data:image/png;base64,{lg}" alt="sociolla">'
                 if lg else '<div class="wm">sociolla</div>')
    st.markdown(f'<div class="logo-wrap">{logo_html}</div>'
                '<div class="logo-sub">Analisis ulasan skincare</div>',
                unsafe_allow_html=True)
    # tempat kosong untuk menu halaman (tab yang ditempel di sini lewat CSS)
    st.markdown('<div class="nav-space"></div>'
                '<div class="side-h">Filter data</div>',
                unsafe_allow_html=True)
    with st.container(key="filter_on"):
        st.session_state.setdefault("f_tipe", [])
        st.session_state.setdefault("f_brand", [])
        st.session_state.setdefault("f_jenis", [])
        st.markdown('<div class="side-l">Tipe kulit</div>', unsafe_allow_html=True)
        try:
            pilih_tipe = st.pills("Tipe kulit", TIPE, selection_mode="multi",
                                  key="f_tipe", label_visibility="collapsed")
        except Exception:
            pilih_tipe = st.multiselect("Tipe kulit", TIPE, placeholder="Semua",
                                        key="f_tipe")
        pilih_tipe = list(pilih_tipe or [])
        # pilihan brand dan jenis saling menyesuaikan, supaya tidak ada kombinasi kosong
        _sj = [j for j in st.session_state.get("f_jenis", []) if j in JENIS]
        _all_b = sorted(df_all["brand"].unique())
        _bopt = (sorted(df_all[df_all["jenis"].isin(_sj)]["brand"].unique())
                 if _sj else _all_b)
        _sb = [b for b in st.session_state.get("f_brand", []) if b in _bopt]
        _jopt = (sorted(df_all[df_all["brand"].isin(_sb)]["jenis"].unique())
                 if _sb else JENIS)
        _sj = [j for j in _sj if j in _jopt]
        st.session_state["f_brand"], st.session_state["f_jenis"] = _sb, _sj
        pilih_brand = st.multiselect("Brand", _bopt, placeholder="Semua",
                                     key="f_brand")
        pilih_jenis = st.multiselect("Jenis produk", _jopt, placeholder="Semua",
                                     key="f_jenis")
        st.button("Hapus filter", key="reset", on_click=reset_filters,
                  disabled=not (pilih_tipe or pilih_brand or pilih_jenis))
    # tiruan filter dalam keadaan default; hanya tampil di halaman tanpa filter
    chip = "".join(f"<span>{t}</span>" for t in TIPE)
    st.markdown(
        f'<div class="fmock" aria-hidden="true"><div class="side-l">Tipe kulit'
        f'</div><div class="fm-p">{chip}</div><div class="side-l">Brand</div>'
        '<div class="fm-s">Semua</div><div class="side-l">Jenis produk</div>'
        '<div class="fm-s">Semua</div><div class="fm-b">Hapus filter</div></div>',
        unsafe_allow_html=True)
    st.markdown(
        '<div class="src">Sumber: sociolla.com (web scraping)<br>'
        'Kelompok 2 (K1) · Pengantar Sains Data</div>',
        unsafe_allow_html=True)

df = df_all
if pilih_tipe:
    df = df[df[[f"tipe_{t}" for t in pilih_tipe]].sum(axis=1) > 0]
if pilih_brand:
    df = df[df["brand"].isin(pilih_brand)]
if pilih_jenis:
    df = df[df["jenis"].isin(pilih_jenis)]
filtered = bool(pilih_tipe or pilih_brand or pilih_jenis)
# data untuk grafik brand: tidak difilter brand, supaya brand lain tetap bisa diklik
df_t = df_all
if pilih_tipe:
    df_t = df_t[df_t[[f"tipe_{t}" for t in pilih_tipe]].sum(axis=1) > 0]
if pilih_jenis:
    df_t = df_t[df_t["jenis"].isin(pilih_jenis)]
reset_n = st.session_state.get("reset_n", 0)


def sertakan_pilihan(urut, semua, pilihan, n=8):
    """Ambil n teratas dari `urut` (sudah urut turun), pastikan semua brand di
    `pilihan` ikut (nilainya dari `semua`), lalu urutkan naik untuk grafik."""
    pilih = [b for b in pilihan if b in semua.index][:n]
    lain = [b for b in urut.index if b not in pilih][:n - len(pilih)]
    return semua.reindex(pilih + lain).sort_values()


def empty_state():
    st.markdown(
        '<div class="empty"><div class="empty-t">Belum ada ulasan untuk '
        'kombinasi filter ini</div><div class="empty-s">Pilihan di sidebar '
        'tidak saling bertemu di data. Hapus salah satu filter untuk melihat '
        'grafiknya lagi.</div></div>', unsafe_allow_html=True)
    st.button("Hapus semua filter", key=f"reset_empty_{PAGES.index(page)}",
              on_click=reset_dari_halaman)


def tampil_produk():
    d = df
    if len(d) == 0:
        st.info("Belum ada ulasan untuk kombinasi filter ini.")
        return
    urut = toggle(["Paling banyak beli lagi", "Paling banyak diulas"], "t_prod")
    g = d.groupby(["nama_produk", "brand", "jenis"]).agg(
        ulasan=("beli_lagi", "size"), beli=("beli_lagi", pct_yes),
        rating=("rating", "mean")).reset_index()
    if urut.startswith("Paling banyak beli"):
        g = g[g["ulasan"] >= 30].sort_values(["beli", "ulasan"],
                                             ascending=False)
    else:
        g = g.sort_values(["ulasan", "beli"], ascending=False)
    g = g.head(15).reset_index(drop=True)
    g.insert(0, "No", g.index + 1)
    g.columns = ["No", "Produk", "Brand", "Jenis produk", "Ulasan",
                 "Beli lagi (%)", "Rating"]
    cfg = {}
    try:
        cfg = {"Beli lagi (%)": st.column_config.ProgressColumn(
                   "Beli lagi (%)", min_value=0, max_value=100, format="%.0f%%"),
               "Rating": st.column_config.NumberColumn("Rating",
                                                       format="%.2f")}
    except Exception:
        pass
    for kw in ({"width": "stretch"}, {"use_container_width": True}, {}):
        try:
            st.dataframe(g, hide_index=True, column_config=cfg, **kw)
            break
        except TypeError:
            continue
    st.caption("Ulasan dikumpulkan sekitar 60 per produk, jadi jumlah ulasan "
               "belum menggambarkan seberapa laris sebuah produk. Peringkat "
               "beli lagi hanya memuat produk dengan minimal 30 ulasan. "
               "Daftar mengikuti filter di sidebar.")


def buka_produk():
    dlg = getattr(st, "dialog", None) or getattr(st, "experimental_dialog",
                                                  None)
    if dlg:
        dlg("Peringkat produk", width="large")(tampil_produk)()
    else:
        with st.expander("Peringkat produk", expanded=True):
            tampil_produk()


def header(title, sub):
    a, b, c = st.columns([3, 2.3, 1.1])
    a.markdown(f'<div class="hdr"><div class="ttl">{title}</div>'
               f'<div class="sub">{sub}</div></div>', unsafe_allow_html=True)
    src = df if (filtered and page in PAGES[:2]) else df_all
    nama = "ulasan terpilih" if src is df and filtered and page in PAGES[:2] \
        else "ulasan"
    chips = (f'<div class="chip"><b>{idn(len(src))}</b>{nama}</div>'
             f'<div class="chip"><b>{src["nama_produk"].nunique()}</b>produk</div>'
             f'<div class="chip"><b>{src["brand"].nunique()}</b>brand</div>')
    b.markdown(f'<div class="chips">{chips}</div>', unsafe_allow_html=True)
    if page == PAGES[0]:
        with c:
            if st.button("Peringkat produk", key="btn_prod"):
                buka_produk()


# ================================================================ HALAMAN 1
def page_overview():
    header("Beli Lagi <i>atau</i> Beralih?",
           "Apa yang membuat orang membeli skincare yang sama lagi, "
           "dilihat dari ulasan Sociolla")
    if len(df) == 0:
        empty_state()
        return
    n, p_yes = len(df), pct_yes(df["beli_lagi"])
    p_no = (df["beli_lagi"] == "No").mean() * 100
    p_mb = (df["beli_lagi"] == "Maybe").mean() * 100
    p_rec = pct_yes(df["rekomendasi"])
    cl, cr = st.columns([1.25, 3], gap="small")
    with cl:
        tsum = {t: int(df[f"tipe_{t}"].sum()) for t in TIPE}
        tipe_top = max(tsum, key=tsum.get)
        kel_r = sorted(KELUHAN, key=lambda k_: -df["keluhan_" + k_.replace(
            " ", "_")].mean())[:2]
        insight(PAGES[0], "Siapa yang menulis ulasan, dan puaskah mereka?",
                f"{fmt(p_yes, 0)}%", "reviewer ingin membeli lagi",
                [("Mayoritas puas",
                  f"Rating rata-rata {fmt(df['rating'].mean(), 2)} dari 5"),
                 (f"Kulit {tipe_top.lower()} terbanyak",
                  f"Keluhan utama: {kel_r[0].lower()} dan {kel_r[1].lower()}"),
                 (f"{fmt(p_mb + p_no, 0)}% ragu atau tidak",
                  "Kelompok kecil ini yang dicari tahu di halaman berikutnya")])
    with cr:
        k = st.columns(5, gap="small")
        kpi(k[0], "Ulasan", idn(n), "", "dari 11.401 data mentah", "chat", 0,
            "Ulasan bersih yang dipakai. Dari <b>11.401</b> ulasan mentah, "
            "yang kosong, ganda, atau tidak lengkap dibuang.")
        kpi(k[1], "Produk", idn(df["nama_produk"].nunique()), "",
            f"{df['brand'].nunique()} brand", "box", 1,
            f"Produk berbeda dari <b>{df['brand'].nunique()}</b> brand. "
            "Ikut berubah saat filter dipakai.")
        kpi(k[2], "Ingin beli lagi", fmt(p_yes, 0), "%",
            f"Maybe {fmt(p_mb, 0)}% · No {fmt(p_no, 0)}%", "heart", 2,
            "Persen reviewer yang menjawab <b>Yes</b> akan membeli lagi. "
            "Ini yang dicari penjelasnya.", pct=p_yes)
        kpi(k[3], "Rating rata-rata", fmt(df["rating"].mean(), 2), "/5",
            f"median {fmt(df['rating'].median(), 1)}", "star", 3,
            "Rata-rata bintang 1 sampai 5. Tinggi di hampir semua produk, "
            "jadi kurang membedakan.", pct=df["rating"].mean() / 5 * 100)
        kpi(k[4], "Rekomendasi", fmt(p_rec, 0), "%",
            f"tidak: {fmt(100 - p_rec, 0)}%", "thumb", 4,
            "Persen reviewer yang merekomendasikan produknya. Sejalan "
            "dengan niat beli ulang.", pct=p_rec)

        kel_bl = {k_: pct_yes(df.loc[df["keluhan_" + k_.replace(" ", "_")] == 1,
                                       "beli_lagi"]) for k_ in KELUHAN}
        kel_bl = {k_: v_ for k_, v_ in kel_bl.items() if v_ == v_}
        gbr = df_t.groupby("brand")["beli_lagi"].agg([pct_yes, "size"])
        gbr = gbr[gbr["size"] >= 30].sort_values("pct_yes", ascending=False)
        r1 = st.columns([1.3, 1, 1.15], gap="small")
        with r1[0]:
            with card("r"):
                card_head("Latar belakang dan tujuan",
                          "Kenapa analisis ini dibuat")
                st.markdown(
                    '<div class="lead">Cocok di kulit mereka belum tentu '
                    'cocok di kulit kita. Kami mencari apa yang membuat '
                    'orang <b>membeli lagi</b>.</div>'
                    '<div class="goal"><div class="n">1</div><div>Mengenal '
                    'reviewer dan produknya</div></div>'
                    '<div class="goal"><div class="n">2</div><div>Mencari '
                    'faktor yang mendorong beli ulang</div></div>'
                    '<div class="goal"><div class="n">3</div><div>Membangun '
                    'model dan menyusun saran</div></div>'
                    '<div class="strip"><div><b>11.401</b>ulasan mentah</div>'
                    f'<div><b>{idn(len(df_all))}</b>ulasan bersih</div>'
                    f'<div><b>{df_all["nama_produk"].nunique()}</b>produk'
                    '</div></div>', unsafe_allow_html=True)
        with r1[1]:
            with card("r"):
                card_head("Tipe kulit reviewer",
                          "Satu reviewer bisa punya lebih dari satu",
                          ins=[
                    ("Cara baca", "Makin besar irisan, makin banyak reviewer dengan tipe kulit itu. Satu orang bisa punya lebih dari satu tipe."),
                    ("Temuan", f"Reviewer terbanyak berkulit {tipe_top.lower()}, jadi hasil paling mewakili kelompok ini."),
                    ("Saran", "Klik tipe kulit di sidebar untuk melihat dashboard dari sudut pandang satu kelompok.")])
                donut(TIPE, [tsum[t] for t in TIPE], TIPE_COL,
                      center=f"<b>{idn(n)}</b><br>ulasan",
                      pull=[0.07 if t in pilih_tipe else 0 for t in TIPE])
        with r1[2]:
            with card("t"):
                card_head("Keluhan kulit", "Dari 7 keluhan yang dicatat",
                          ins={
                    "Disebut": [
                        ("Cara baca", "Persen ulasan yang menyebut tiap keluhan kulit."),
                        ("Temuan", f"{kel_r[0]} dan {kel_r[1].lower()} paling sering disebut, jadi ini kebutuhan terbesar reviewer."),
                        ("Saran", "Jadikan keluhan teratas sebagai kategori utama di rekomendasi dan pencarian produk.")],
                    "Ingin beli lagi": [
                        ("Cara baca", "Dari reviewer yang punya keluhan itu, berapa persen yang ingin membeli lagi."),
                        ("Temuan", (f"Tertinggi pada keluhan {max(kel_bl, key=kel_bl.get).lower()}, terendah pada {min(kel_bl, key=kel_bl.get).lower()}." if kel_bl else "Belum ada data untuk filter ini.")),
                        ("Saran", "Keluhan dengan beli ulang terendah menandakan produk yang ada belum menjawab kebutuhan itu.")],
                    }[tab_now("t_kel", ["Disebut", "Ingin beli lagi"])])
                v = toggle(["Disebut", "Ingin beli lagi"], "t_kel")
                rows = []
                for k_ in KELUHAN:
                    col = "keluhan_" + k_.replace(" ", "_")
                    if v == "Disebut":
                        val = df[col].mean() * 100
                    else:
                        val = pct_yes(df.loc[df[col] == 1, "beli_lagi"])
                    rows.append((k_, 0.0 if val != val else val))
                rows.sort(key=lambda t: t[1])
                lolli([a for a, _ in rows], [b for _, b in rows],
                      vmax=100 if v != "Disebut" else None)

        r2 = st.columns([1.3, 1, 1.15], gap="small")
        with r2[0]:
            with card("t"):
                card_head("Brand paling banyak diulas",
                          "Klik batang untuk memfilter brand",
                          ins={
                    "Jumlah ulasan": [
                        ("Cara baca", "Jumlah ulasan per brand. Brand yang difilter selalu tampil dan berwarna pekat. Klik batang untuk memfilter."),
                        ("Catatan", "Ulasan dikumpulkan sekitar 60 per produk, jadi angka ini lebih mencerminkan banyaknya produk, bukan seberapa laris brand."),
                        ("Saran", "Untuk membandingkan brand, pakai tab Ingin beli lagi.")],
                    "Ingin beli lagi": [
                        ("Cara baca", "Persen reviewer yang ingin membeli lagi per brand (minimal 30 ulasan). Arahkan kursor untuk melihat jenis produk terkuatnya."),
                        ("Temuan", (f"Tertinggi: {gbr.index[0]} ({gbr['pct_yes'].iloc[0]:.0f}%)." if len(gbr) else "Belum ada brand dengan 30 ulasan.")),
                        ("Saran", "Bandingkan brand pada jenis produk yang sama lewat filter Jenis produk.")],
                    }[tab_now("t_brand", ["Jumlah ulasan", "Ingin beli lagi"])])

                v = toggle(["Jumlah ulasan", "Ingin beli lagi"], "t_brand")
                if v == "Jumlah ulasan":
                    nilai = df_t["brand"].value_counts()
                    calon = nilai
                else:
                    g = df_t.groupby("brand")["beli_lagi"].agg(
                        [pct_yes, "size"])
                    nilai = g["pct_yes"].round(0)
                    calon = nilai[g["size"] >= 30]
                # brand yang difilter selalu ikut tampil, menggantikan
                # brand peringkat terbawah kalau tidak masuk 8 besar
                br = sertakan_pilihan(calon.sort_values(ascending=False),
                                      nilai, pilih_brand)
                labs, vals = br.index.tolist(), br.values.tolist()
                txt = ([idn(x) for x in vals] if v == "Jumlah ulasan"
                       else [f"{x:.0f}%" for x in vals])
                pal = ramp(vals)
                if pilih_brand:
                    pal = [c if b_ in pilih_brand else "#F2D3DA"
                           for b_, c in zip(labs, pal)]
                ck = f"gh_brand_{reset_n}_{v[:3]}"
                bj = (df_t.groupby(["brand", "jenis"])["beli_lagi"]
                      .agg([pct_yes, "size"]).reset_index())
                bj = bj[bj["size"] >= 20].sort_values(
                    "pct_yes", ascending=False).drop_duplicates(
                    "brand").set_index("brand")
                hov = [f"Paling kuat di {bj.loc[b_, 'jenis']} "
                       f"({bj.loc[b_, 'pct_yes']:.0f}% beli lagi)"
                       if b_ in bj.index else "" for b_ in labs]
                hbar(labs, vals, text=txt, colors=pal, key=ck,
                     select=partial(pick_brand, ck), hover=hov)
        with r2[1]:
            with card("e"):
                card_head("Niat beli ulang", "Ulasan yang menjawab Yes",
                          ins=[
                    ("Cara baca", "Persen reviewer yang menjawab akan membeli lagi."),
                    ("Temuan", f"{fmt(p_yes, 0)}% tergolong tinggi karena penulis ulasan umumnya sudah cocok dengan produknya."),
                    ("Saran", "Anggap angka ini batas atas loyalitas. Kelompok yang ragu adalah peluang terbesar.")])
                gauge(round(p_yes, 1))
                result(f"Dari {idn(n)} ulasan, Maybe {fmt(p_mb, 0)}% dan "
                       f"No {fmt(p_no, 0)}%.")
        with r2[2]:
            with card("e"):
                card_head("Sentimen ulasan", "Dari kata positif dan negatif",
                          ins=[
                    ("Cara baca", "Tiap ulasan digolongkan positif, netral, atau negatif dari kata-katanya."),
                    ("Temuan", "Mayoritas positif, sejalan dengan rating yang tinggi."),
                    ("Saran", "Baca ulasan negatif untuk menemukan penyebab ketidakpuasan.")])
                sm = (df["label_sentimen"].value_counts(normalize=True) * 100
                      ).reindex(["Positif", "Netral", "Negatif"]).fillna(0)
                fig = go.Figure()
                for lab, col, tc in [("Positif", PRIMARY, "#fff"),
                                     ("Netral", PINK2, INK),
                                     ("Negatif", PLUM, "#fff")]:
                    val = float(sm[lab])
                    fig.add_bar(
                        x=[val], y=[""], orientation="h", name=lab,
                        marker_color=col,
                        text=[f"{val:.0f}%" if val >= 8 else ""],
                        textposition="inside", insidetextanchor="middle",
                        textfont=dict(color=tc, size=14),
                        hovertemplate=f"{lab}: {val:.1f}%<extra></extra>")
                fig.update_layout(barmode="stack", bargap=0.2)
                fig.update_xaxes(visible=False, range=[0, 100])
                fig.update_yaxes(visible=False)
                plot(fig)
                result("Skornya dihitung dari kata positif dan negatif di "
                       "teks ulasan, jadi ini pembanding untuk rating.")


# ================================================================ HALAMAN 2
VAR_CMP = {"Rating": "rating", "Efektivitas": "sub_rating_efektivitas",
           "Tekstur": "sub_rating_tekstur", "Kemasan": "sub_rating_kemasan",
           "Kualitas harga": "sub_rating_kualitas_harga"}


def page_eda():
    header("Di Balik <i>Ulasan</i>",
           "Dari data mentah sampai pola awal, lengkap dengan hal yang "
           "berkorelasi dengan beli ulang")
    if len(df) == 0:
        empty_state()
        return
    sel = load_csv("seleksi_peubah.csv")
    rec_y = pct_yes(df.loc[df["rekomendasi"] == "Yes", "beli_lagi"])
    rec_n = pct_yes(df.loc[df["rekomendasi"] == "No", "beli_lagi"])
    ef = efek_hubungan(df)
    r_h, r_rat = r_of(ef, "Harga"), r_of(ef, "Rating")
    r_eff = r_of(ef, "Efektivitas")
    nsig = int(sel["signifikan"].sum()) if sel is not None else 7
    ntot = len(sel) if sel is not None else 9
    lama_y = pct_yes(df.loc[df["lama_penggunaan"] == "> 1 tahun", "beli_lagi"])
    baru = (df["lama_penggunaan"] == "< 1 minggu").mean() * 100
    gj_all = df.groupby("jenis")["beli_lagi"].agg([pct_yes, "size"]
                                                  ).sort_values("pct_yes")
    jarak = {}
    for nm_, c_ in VAR_CMP.items():
        mu_ = df.groupby("beli_lagi")[c_].mean()
        jarak[nm_] = (float(mu_.get("Yes", np.nan)), float(mu_.get("No", np.nan)))
    lebar = max(jarak, key=lambda k_: (jarak[k_][0] - jarak[k_][1])
                if jarak[k_][1] == jarak[k_][1] else -9)
    kw_pos = kata_sentimen(df[df["label_sentimen"] == "Positif"]["review_final"])
    kw_neg = kata_sentimen(df[df["label_sentimen"] == "Negatif"]["review_final"])
    th = tier_harga(df)

    cl, cr = st.columns([1.25, 3], gap="small")
    with cl:
        insight(PAGES[1], "Apa yang bikin orang beli lagi?",
                f"{safe(rec_y)}%",
                f"reviewer yang merekomendasikan ingin beli lagi. Yang tidak "
                f"merekomendasikan hanya {safe(rec_n)}%",
                [("Yang puas dengan hasilnya, kembali membeli",
                  "Reviewer yang menilai rating dan efektivitas tinggi paling "
                  "sering berniat beli lagi"),
                 ("Harga bukan pembeda",
                  f"Produk murah {safe(th['Murah'])}%, sedang "
                  f"{safe(th['Sedang'])}%, mahal {safe(th['Mahal'])}% ingin "
                  "beli lagi"),
                 ("Pemakai lama paling setia",
                  f"Di atas setahun, {safe(lama_y)}% ingin beli lagi")])
    with cr:
        r1 = st.columns([1.15, 1.25, 1], gap="small")
        with r1[0]:
            with card("r"):
                card_head("Alur preprocessing", "Dari scraping sampai siap "
                          "dianalisis")
                steps = [
                    ("Scraping Sociolla", "11.401 ulasan skincare"),
                    ("Pembersihan data", f"jadi {idn(len(df_all))} ulasan "
                     f"dari {df_all['nama_produk'].nunique()} produk"),
                    ("Pecah kolom", "tipe kulit dan keluhan jadi 0/1"),
                    ("Rapikan teks", "hitung skor sentimen"),
                    ("Seleksi peubah", f"{nsig} dari {ntot} lolos uji "
                     "ANOVA/Chi-square"),
                ]
                items = "".join(
                    f'<div class="step"><div class="n">{i}</div><div class="t">'
                    f'<b>{a}</b><span>{b}</span></div></div>'
                    for i, (a, b) in enumerate(steps, 1))
                st.markdown(f'<div class="flow">{items}</div>',
                            unsafe_allow_html=True)
        with r1[1]:
            with card("r"):
                card_head("Korelasi dengan niat beli ulang", "Korelasi Spearman r, dari 0 (tidak berkorelasi) sampai 1",
                          ins=[
                    ("Angka di batang", "Korelasi Spearman r, nilainya -1 sampai 1. Makin panjang batang, makin kuat korelasinya dengan niat beli ulang. Tanda minus berarti arahnya terbalik."),
                    ("Cara hitung", "1) Beri kode niat beli ulang: No 0, Maybe 1, Yes 2. 2) Urutkan semua ulasan dan beri peringkat, untuk niat beli ulang dan untuk peubahnya (misal rating). 3) Hitung korelasi dari kedua peringkat itu. Hasilnya r."),
                    ("Patokan", "Di bawah 0,1 hampir nol; 0,1 sampai 0,3 lemah; 0,3 sampai 0,5 sedang; 0,5 ke atas kuat."),
                    ("Temuan", f"Rating ({fmt(r_rat, 2)}) dan efektivitas ({fmt(r_eff, 2)}) berkorelasi paling kuat. Harga hampir nol ({fmt(r_h, 2)})."),
                    ("Ingat", "Korelasi hanya menunjukkan dua hal bergerak bersama, bukan bahwa yang satu menyebabkan yang lain.")])
                chart_efek(df, size=13)
        with r1[2]:
            with card("t"):
                card_head("Rekomendasi dan beli ulang",
                          "% niat beli lagi per kelompok",
                          ins={
                    "Rekomendasi": [
                        ("Cara baca", "Tiap batang berjumlah 100%: porsi Yes, Maybe, dan No pada reviewer yang merekomendasikan produk dan yang tidak."),
                        ("Temuan", f"Yang merekomendasikan, {safe(rec_y)}% ingin beli lagi. Yang tidak merekomendasikan, hanya {safe(rec_n)}%."),
                        ("Catatan", "Rekomendasi dan niat beli ulang hampir mengukur hal yang sama, yaitu rasa puas.")],
                    "Jenis produk": [
                        ("Cara baca", "Persen reviewer yang ingin beli lagi per jenis produk. Arahkan kursor untuk melihat jumlah ulasan."),
                        ("Temuan", (f"Tertinggi {gj_all.index[-1].lower()} ({gj_all['pct_yes'].iloc[-1]:.0f}%), terendah {gj_all.index[0].lower()} ({gj_all['pct_yes'].iloc[0]:.0f}%). Selisihnya kecil." if len(gj_all) else "Belum ada data.")),
                        ("Saran", "Jenis produk bukan pembeda utama. Bandingkan brand di dalam satu jenis produk.")],
                    "Brand per jenis": [
                        ("Cara baca", "Kombinasi brand dan jenis produk dengan persen beli ulang tertinggi (minimal 30 ulasan)."),
                        ("Saran", "Kombinasi teratas layak ditampilkan lebih dulu di kategori jenis produknya.")],
                    }[tab_now("t_rek", ["Rekomendasi", "Jenis produk", "Brand per jenis"])])
                v = toggle(["Rekomendasi", "Jenis produk", "Brand per jenis"],
                           "t_rek")
                if v == "Rekomendasi":
                    ct = (pd.crosstab(df["rekomendasi"], df["beli_lagi"],
                                      normalize="index") * 100)
                    fig = go.Figure()
                    for cls in ["Yes", "Maybe", "No"]:
                        if cls in ct.columns:
                            fig.add_bar(
                                name=cls, x=["Merekomendasikan" if i == "Yes"
                                             else "Tidak" for i in ct.index],
                                y=ct[cls].tolist(),
                                marker_color=BELI_COLORS[cls],
                                text=[f"{cls} {v_:.0f}%" if v_ >= 8 else ""
                                      for v_ in ct[cls]],
                                textposition="inside",
                                insidetextanchor="middle",
                                textfont=dict(color="#fff" if cls != "Maybe"
                                              else INK, size=13),
                                hovertemplate="%{x}: %{y:.1f}%<extra>" + cls
                                + "</extra>")
                    fig.update_layout(barmode="stack", bargap=0.3,
                                      showlegend=False)
                    fig.update_yaxes(visible=False)
                    plot(fig)
                elif v == "Jenis produk":
                    gj = df.groupby("jenis")["beli_lagi"].agg(
                        [pct_yes, "size"]).sort_values("pct_yes")
                    lolli(gj.index.tolist(), gj["pct_yes"].round(0).tolist(),
                          text=[f"{a_:.0f}%" for a_ in gj["pct_yes"]],
                          hover=[f"{idn(b_)} ulasan" for b_ in gj["size"]],
                          vmax=100, size=12)
                else:
                    gb = df.groupby(["brand", "jenis"])["beli_lagi"].agg(
                        [pct_yes, "size"]).reset_index()
                    gb = gb[gb["size"] >= 30].sort_values("pct_yes").tail(8)
                    if len(gb):
                        lolli((gb["brand"] + " · " + gb["jenis"]).tolist(),
                              gb["pct_yes"].round(0).tolist(),
                              text=[f"{a_:.0f}%" for a_ in gb["pct_yes"]],
                              vmax=100, size=12)
                    else:
                        st.caption("Belum ada kombinasi dengan 30 ulasan.")
        r2 = st.columns([1.15, 1.25, 1], gap="small")
        with r2[0]:
            with card("t"):
                card_head("Lama pemakaian", "Makin lama, makin yakin?",
                          ins={
                    "% ingin beli lagi": [
                        ("Cara baca", "Persen reviewer yang ingin beli lagi untuk tiap lama pemakaian."),
                        ("Temuan", f"Pemakai di atas setahun {safe(lama_y)}% ingin beli lagi, tertinggi dari semua kelompok."),
                        ("Catatan", "Kelompok di atas setahun kecil, jadi angkanya kurang stabil.")],
                    "Jumlah ulasan": [
                        ("Cara baca", "Banyaknya ulasan untuk tiap lama pemakaian."),
                        ("Temuan", f"{fmt(baru, 0)}% ulasan ditulis pemakai di bawah seminggu, jadi data lebih banyak berisi kesan awal."),
                        ("Saran", "Ajak pembeli menulis ulasan lagi setelah beberapa bulan.")],
                    }[tab_now("t_lama", ["% ingin beli lagi", "Jumlah ulasan"])])
                v = toggle(["% ingin beli lagi", "Jumlah ulasan"], "t_lama")
                if v.startswith("%"):
                    g = df.groupby("lama_penggunaan")["beli_lagi"].apply(
                        pct_yes)
                else:
                    g = df["lama_penggunaan"].value_counts()
                lab = [s for k_, s in LAMA if k_ in g.index]
                val = [float(g[k_]) for k_, s in LAMA if k_ in g.index]
                if v.startswith("%"):
                    fig = go.Figure(go.Scatter(
                        x=lab, y=val, mode="lines+markers+text",
                        text=[f"{x:.0f}%" for x in val],
                        textposition="top center", cliponaxis=False,
                        textfont=dict(size=12, color=INK),
                        fill="tozeroy", fillcolor="rgba(226,59,94,0.13)",
                        line=dict(color=PRIMARY, width=3, shape="spline"),
                        marker=dict(size=10, color=PRIMARY,
                                    line=dict(color="#fff", width=2)),
                        hovertemplate="%{x}: %{y:.1f}%<extra></extra>"))
                    fig.update_yaxes(visible=False, range=[70, 102])
                    fig.update_xaxes(tickangle=0, tickfont=dict(size=11))
                else:
                    fig = go.Figure(go.Bar(
                        x=lab, y=val, marker_color=ramp(val),
                        text=[idn(x) for x in val], textposition="outside",
                        cliponaxis=False, textfont=dict(size=12, color=INK),
                        hovertemplate="%{x}: %{y:,} ulasan<extra></extra>"))
                    fig.update_yaxes(visible=False, range=[0, max(val) * 1.2])
                    fig.update_xaxes(tickangle=0, tickfont=dict(size=11))
                plot(fig)
        with r2[1]:
            with card("t"):
                card_head("Bandingkan skor tiap kelompok", "Rata-rata bintang (1-5) per kelompok",
                          ins=(lambda v_: [
                    ("Cara baca", f"Rata-rata bintang {v_.lower()} (1 sampai 5) dari reviewer yang menjawab Yes, Maybe, dan No."),
                    ("Temuan", f"Kelompok Yes memberi {fmt(jarak[v_][0], 2)}, kelompok No {fmt(jarak[v_][1], 2)}: selisih {fmt(jarak[v_][0] - jarak[v_][1], 2)} bintang." if jarak[v_][1] == jarak[v_][1] else "Belum ada reviewer No pada filter ini."),
                    ("Bandingkan", f"Selisih terlebar ada pada {lebar.lower()}. Penilaian dengan selisih lebar paling membedakan pembeli setia.")])(tab_now("t_cmp", list(VAR_CMP))))
                v = toggle(list(VAR_CMP), "t_cmp")
                mu = df.groupby("beli_lagi")[VAR_CMP[v]].mean()
                orde = [x for x in ["No", "Maybe", "Yes"] if x in mu.index]
                vals = [float(mu[o]) for o in orde]
                cols = [BELI_COLORS[o] for o in orde]
                fig = go.Figure()
                fig.add_bar(x=orde, y=vals, width=0.1, marker_color=cols,
                            hoverinfo="skip", showlegend=False)
                fig.add_scatter(
                    x=orde, y=vals, mode="markers+text",
                    text=[fmt(a, 2) for a in vals],
                    textposition="middle center",
                    textfont=dict(size=12, color=["#fff" if o != "Maybe"
                                                  else INK for o in orde]),
                    marker=dict(size=36, color=cols,
                                line=dict(color="#fff", width=3)),
                    showlegend=False,
                    hovertemplate="%{x}: %{y:.2f}<extra></extra>")
                fig.update_yaxes(visible=False,
                                 range=[min(vals) - 0.6, 5.25])
                plot(fig)
        with r2[2]:
            with card("t"):
                card_head("Kata yang sering muncul",
                          "% ulasan bersentimen itu yang memuatnya",
                          ins={
                    "Sentimen positif": [
                        ("Cara baca", "Persen ulasan positif yang memuat tiap kata. Kata umum seperti kulit dan pakai tidak dihitung."),
                        ("Temuan", "Paling sering: " + ", ".join(kw_pos.index[:3]) + "." if len(kw_pos) else "Belum ada ulasan positif."),
                        ("Saran", "Pakai kata-kata ini di deskripsi produk dan materi promosi.")],
                    "Sentimen negatif": [
                        ("Cara baca", "Persen ulasan negatif yang memuat tiap kata. Kata umum seperti kulit dan pakai tidak dihitung."),
                        ("Temuan", "Paling sering: " + ", ".join(kw_neg.index[:3]) + "." if len(kw_neg) else "Belum ada ulasan negatif."),
                        ("Saran", "Kata-kata ini menunjukkan keluhan yang perlu dibenahi brand.")],
                    }[tab_now("t_kata", ["Sentimen positif", "Sentimen negatif"])])
                v = toggle(["Sentimen positif", "Sentimen negatif"], "t_kata")
                lab = "Positif" if v.endswith("positif") else "Negatif"
                kw = kata_sentimen(df[df["label_sentimen"] == lab]["review_final"])
                if len(kw):
                    treemap(kw.index.tolist(), kw.round(1).tolist(),
                            scale=None if lab == "Positif" else
                            [[0, "#EFE8F6"], [0.5, "#C7B3E3"], [1, "#9C7FC9"]])
                else:
                    st.caption("Belum ada ulasan dengan sentimen ini.")


KATA_UMUM = set("""kulit bikin pakai pake pakainya dipakai memakai wajah muka produk produknya
udah sudah beli coba skin it pas langsung banget bgt aja juga yg dan ini itu kalau kalo
jadi buat sih the and is my i to so of for this a tp tapi lebih masih sama nya gak ga
nggak engga tidak ada sangat karena krn sampai sampe untuk utk dengan dgn di ke dari
yang aku saya enak agak lagi emang memang bisa jd kayak kaya kek lumayan pakai,
bener benar banget, abis habis hari setelah sebelum pas.""".replace(",", " ").replace(".", " ").split())
SAMAKAN = {"lembab": "lembap", "lembut": "lembut"}


@st.cache_data(show_spinner=False, max_entries=32)
def kata_sentimen(teks, n=10):
    """Persen ulasan yang memuat tiap kata (satu kata dihitung sekali per
    ulasan), setelah kata umum dibuang."""
    hitung = {}
    teks = teks.fillna("")
    for t in teks:
        for w in {SAMAKAN.get(x, x) for x in str(t).lower().split()}:
            if len(w) > 2 and w not in KATA_UMUM:
                hitung[w] = hitung.get(w, 0) + 1
    if not len(teks):
        return pd.Series(dtype=float)
    return (pd.Series(hitung, dtype=float) / len(teks) * 100
            ).sort_values(ascending=False).head(n)


# ================================================================ model & faktor
RF_FITUR = [("sub_rating_efektivitas", "Efektivitas"),
            ("sub_rating_tekstur", "Tekstur"),
            ("sub_rating_kualitas_harga", "Kualitas harga"),
            ("sub_rating_kemasan", "Kemasan"),
            ("lama_ord", "Lama pakai")]
LAMA_LABEL = list(LAMA_ORD)


@st.cache_resource(show_spinner=False)
def latih_model():
    """Random Forest standar, dilatih ulang di dashboard supaya bisa dicoba
    langsung. Data dibagi 80% latih dan 20% uji (stratified, seed tetap)."""
    try:
        from sklearn.ensemble import RandomForestClassifier
        from sklearn.model_selection import train_test_split
    except Exception:
        return None
    d = df_all.copy()
    d["lama_ord"] = d["lama_penggunaan"].map(LAMA_ORD)
    cols = [c for c, _ in RF_FITUR]
    d = d.dropna(subset=cols)
    xtr, xte, ytr, yte = train_test_split(
        d[cols], d["beli_lagi"], test_size=0.2, stratify=d["beli_lagi"],
        random_state=42)
    m = RandomForestClassifier(n_estimators=200, min_samples_leaf=5,
                               random_state=42, n_jobs=2).fit(xtr, ytr)
    m.n_jobs = 1  # prediksi cukup satu inti, hemat memori di server kecil
    p = m.predict(xte)
    rec = {k_: float(((p == k_) & (yte == k_)).sum() / max((yte == k_).sum(), 1))
           for k_ in ["Yes", "Maybe", "No"]}
    return dict(model=m, cols=cols, classes=list(m.classes_),
                acc=float((p == yte).mean() * 100),
                nir=float(yte.value_counts(normalize=True).max() * 100),
                recall=rec,
                n_tr=len(xtr), n_te=len(xte))


@st.cache_resource(show_spinner=False)
def analisis_faktor():
    """Analisis faktor (rotasi varimax). Jumlah faktor dari aturan Kaiser
    (eigenvalue di atas 1). Faktor dinamai dari peubah yang muatannya paling
    besar. Harga diubah ke logaritma, niat beli ulang diberi kode No 0,
    Maybe 1, Yes 2, rekomendasi 0 atau 1. Rating tidak dimasukkan karena hanya
    rata-rata dari empat sub-rating."""
    try:
        from sklearn.decomposition import FactorAnalysis
    except Exception:
        return None
    d = df_all
    Z = pd.DataFrame({
        "Efektivitas": d["sub_rating_efektivitas"],
        "Tekstur": d["sub_rating_tekstur"],
        "Kualitas harga": d["sub_rating_kualitas_harga"],
        "Kemasan": d["sub_rating_kemasan"],
        "Harga minimum": np.log(d["harga_min"]),
        "Harga maksimum": np.log(d["harga_max"]),
        "Rekomendasi": (d["rekomendasi"] == "Yes").astype(float),
        "Niat beli ulang": d["beli_lagi"].map(BELI_ORD).astype(float)})
    Zs = ((Z - Z.mean()) / Z.std()).values
    n, p = Zs.shape
    R = np.corrcoef(Zs.T)
    eig = np.sort(np.linalg.eigvalsh(R))[::-1]
    rinv = np.linalg.inv(R)
    sd = np.sqrt(np.diag(rinv))
    part = -rinv / np.outer(sd, sd)
    np.fill_diagonal(part, 0)
    r0 = R.copy()
    np.fill_diagonal(r0, 0)
    kmo = float((r0 ** 2).sum() / ((r0 ** 2).sum() + (part ** 2).sum()))
    k = max(int((eig > 1).sum()), 1)
    fa = FactorAnalysis(n_components=k, rotation="varimax",
                        random_state=0).fit(Zs)
    L = fa.components_.T.copy()
    sc = fa.transform(Zs)
    for j in range(k):
        if L[:, j].sum() < 0:
            L[:, j] *= -1
            sc[:, j] *= -1
    var = (L ** 2).sum(axis=0) / p * 100
    urut = np.argsort(-var)
    L, sc, var = L[:, urut], sc[:, urut], var[urut]
    # penamaan: tiap peubah masuk ke faktor tempat muatannya paling besar
    kolom = list(Z.columns)
    anggota = {j: [kolom[i] for i in range(p)
                   if int(np.argmax(np.abs(L[i]))) == j
                   and abs(L[i, j]) >= 0.5] for j in range(k)}
    harga = {"Harga minimum", "Harga maksimum"}
    puas = {"Efektivitas", "Tekstur", "Kualitas harga", "Kemasan",
            "Rekomendasi", "Niat beli ulang"}
    nama = []
    for j in range(k):
        a = set(anggota[j])
        if a and a <= harga:
            nama.append("Level harga")
        elif a and len(a & puas) >= len(a) / 2:
            nama.append("Kepuasan produk")
        else:
            nama.append(f"Faktor {j + 1}")
    label = [f"Faktor {j + 1}: {nm}" for j, nm in enumerate(nama)]
    skor = pd.DataFrame(sc, columns=label)
    skor["beli_lagi"] = d["beli_lagi"].values
    return dict(eig=eig.tolist(), kmo=kmo, k=k, nama=nama, label=label,
                var=var.tolist(), anggota=anggota,
                muatan=pd.DataFrame(L, index=kolom, columns=label),
                skor=skor)


@st.cache_resource(show_spinner=False)
def prediksi_semua(_rf):
    """Peluang Yes, Maybe, No untuk setiap ulasan, dihitung sekali saja."""
    x = df_all.assign(lama_ord=df_all["lama_penggunaan"].map(LAMA_ORD))[
        _rf["cols"]]
    ok = x.notna().all(axis=1)
    pr = pd.DataFrame(_rf["model"].predict_proba(x[ok]),
                      columns=_rf["classes"], index=x.index[ok])
    out = df_all.loc[ok, ["brand", "nama_produk", "rating"]].join(pr)
    return out


def _bar_prediksi(yes, maybe, no):
    """Batang 100% bertumpuk: Yes, Maybe, No (dalam persen)."""
    seg = "".join(
        f'<i style="width:{v:.2f}%;background:{c}" title="{k_} {v:.0f}%">'
        f'{f"{v:.0f}%" if v >= 14 else ""}</i>'
        for k_, v, c in [("Yes", yes, BELI_COLORS["Yes"]),
                         ("Maybe", maybe, BELI_COLORS["Maybe"]),
                         ("No", no, BELI_COLORS["No"])])
    return f'<div class="sbar">{seg}</div>'


SEMUA_BRAND = "Semua brand"
TABEL_H = 210  # tinggi tabel prediksi (piksel); sisa kartu untuk isian


def _isi_prediksi(rf):
    """Brand (atau semua brand) dan produk (opsional). Ringkasan selalu di
    atas; tabel di bawahnya bisa diurutkan dengan klik judul kolom (klik
    sekali urut turun/naik, klik lagi untuk membalik)."""
    hitung = df_all["brand"].value_counts()
    brands = [SEMUA_BRAND] + sorted(hitung.index)
    a, b = st.columns([1, 1.7], gap="small")
    with a:
        brand = st.selectbox("Brand", brands, index=0, key="demo_brand")
    semua = brand == SEMUA_BRAND
    sumber = df_all if semua else df_all[df_all["brand"] == brand]
    prods = sorted(sumber["nama_produk"].unique())
    with b:
        kw = dict(index=None, placeholder="Semua produk",
                  key=f"demo_prod_{brand}")
        try:
            produk = st.selectbox("Produk (opsional)", prods, **kw)
        except TypeError:
            produk = st.selectbox("Produk (opsional)",
                                  ["Semua produk"] + prods, key=kw["key"])
            produk = None if produk == "Semua produk" else produk
    pa = prediksi_semua(rf)
    d = pa if semua else pa[pa["brand"] == brand]
    if len(d) == 0:
        result("Belum ada ulasan lengkap untuk pilihan ini.")
        return
    g = d.groupby(["nama_produk", "brand"]).agg(
        n=("rating", "size"), rating=("rating", "mean"),
        Yes=("Yes", "mean"), Maybe=("Maybe", "mean"),
        No=("No", "mean")).reset_index()
    if produk:
        g = g[g["nama_produk"] == produk]
    jml = len(g)
    g = g.sort_values("n", ascending=False).head(100)
    # ringkasan: selalu di atas, tidak ikut diurutkan
    y, m, n_ = (d["Yes"].mean() * 100, d["Maybe"].mean() * 100,
                d["No"].mean() * 100)
    judul = "Semua brand" if semua else esc(brand)
    info = (f"100 dari {idn(jml)} produk" if jml > 100
            else f"{idn(jml)} produk")
    leg = "".join(f'<span><i style="background:{BELI_COLORS[k_]}"></i>{k_}'
                  f'</span>' for k_ in ["Yes", "Maybe", "No"])
    st.markdown(
        f'<div class="psum"><div class="psum-t"><b>{judul}</b>'
        f'<span>{idn(len(d))} ulasan · rating {fmt(d["rating"].mean(), 2)}'
        f' · Maybe + No {fmt(m + n_, 1)}%</span></div>'
        f'{_bar_prediksi(y, m, n_)}<div class="pleg">{leg}<em>{info} · '
        f'klik judul kolom untuk mengurutkan</em></div></div>',
        unsafe_allow_html=True)
    tb = pd.DataFrame({
        "Produk": g["nama_produk"].values,
        "Brand": g["brand"].values,
        "Ulasan": g["n"].values,
        "Rating": g["rating"].round(2).values,
        "Yes (%)": (g["Yes"] * 100).round(1).values})
    # lebar kolom tetap supaya tabel tidak perlu digeser ke kanan-kiri
    cfg = {}
    try:
        cc = st.column_config
        # Streamlit versi baru menerima lebar dalam piksel; total dibuat
        # lebih kecil dari kartu, sisanya dibagi rata oleh Streamlit.
        try:
            ver = tuple(int(x) for x in st.__version__.split(".")[:2])
        except Exception:
            ver = (0, 0)
        piksel = (150, 80, 54, 52, 88)
        for lebar in ((piksel,) if ver >= (1, 50) else ()) + (
                ("medium", "small", "small", "small", "small"),):
            try:
                cfg = {"Produk": cc.TextColumn("Produk", width=lebar[0]),
                       "Brand": cc.TextColumn("Brand", width=lebar[1]),
                       "Ulasan": cc.NumberColumn("Ulasan", format="%d",
                                                 width=lebar[2]),
                       "Rating": cc.NumberColumn("Rating", format="%.2f",
                                                 width=lebar[3]),
                       "Yes (%)": cc.ProgressColumn(
                           "Peluang Yes", min_value=0, max_value=100,
                           format="%.0f%%", width=lebar[4])}
                break
            except Exception:
                continue
    except Exception:
        pass
    for kw2 in ({"width": "stretch"}, {"use_container_width": True}, {}):
        try:
            st.dataframe(tb, hide_index=True, column_config=cfg,
                         height=TABEL_H, **kw2)
            break
        except TypeError:
            continue


def kartu_prediksi(rf):
    # fragment: mengganti brand atau produk hanya memuat ulang kartu ini,
    # bukan seluruh halaman, jadi terasa lebih cepat
    frag = getattr(st, "fragment", None)
    (frag(_isi_prediksi) if frag else _isi_prediksi)(rf)


# ================================================================ HALAMAN 3
def page_model():
    header("Apa Kata <i>Modelnya</i>?",
           "Coba prediksi beli lagi per produk, lalu lihat faktor "
           "tersembunyi di balik penilaian")
    km, cmx, fim = load_klas()
    rules = load_csv("rules.csv")
    ks = klas_summary(km, cmx)
    r4 = ks[ks["analisis"] == "Niat Pembelian Ulang"].iloc[0]
    rc0 = km[km["Analisis"] == "Niat Pembelian Ulang"].set_index(
        "Kelas")["Recall"]
    fa = analisis_faktor()
    rf = latih_model()
    if fa is not None:
        nm_f = " dan ".join(n_.lower() for n_ in fa["nama"])
        sebut = "; ".join(f"Faktor {j + 1} = <b>{n_}</b>"
                          for j, n_ in enumerate(fa["nama"]))
    else:
        nm_f, sebut = "kepuasan produk dan level harga", ""

    # kiri: prediksi (potret) | tengah: klasifikasi + analisis faktor |
    # kanan: association rules + key insight
    c1, c2, c3 = st.columns([1.6, 1, 1], gap="small")
    with c1:
        with card("p"):
            card_head("Akankah Pembeli Kembali?",
                      "Prediksi beli lagi per produk",
                      ins=[
                ("Cara pakai", "Pilih Semua brand atau satu brand, lalu produk kalau perlu. Klik judul kolom untuk mengurutkan, klik lagi untuk membalik urutan. Untuk semua brand, tabel memuat 100 produk dengan ulasan terbanyak."),
                ("Cara baca", "Kotak pink di atas adalah ringkasan pilihanmu: batangnya menunjukkan porsi peluang Yes, Maybe, dan No. Di tabel, Peluang Yes adalah rata-rata peluang pembeli produk itu kembali membeli: makin kecil, makin perlu diperhatikan."),
                ("Cara kerja", f"Random Forest 200 pohon membaca efektivitas, tekstur, kualitas harga, kemasan, dan lama pakai tiap ulasan, lalu peluangnya dirata-ratakan per produk. Akurasi uji {fmt(rf['acc'], 0)}% (tebakan 'semua Yes' {fmt(rf['nir'], 0)}%)." if rf else "Random Forest 200 pohon, dilatih 80% data dan diuji 20%.")])
            if rf is None:
                result("Prediksi butuh paket <b>scikit-learn</b>. "
                       "Jalankan <code>pip install -r requirements.txt"
                       "</code>.")
            else:
                kartu_prediksi(rf)
    with c2:
        with card("m"):
            penting = tab_now("t_klas", ["Matriks", "Peubah penting"]) != "Matriks"
            card_head("Akurasi Klasifikasi",
                      "Skor relatif, teratas = 100 (bukan persen)" if penting
                      else "Seberapa sering tebakan model benar",
                      ins={
                "Matriks": [
                    ("Cara baca", "Baris adalah jawaban asli reviewer, kolom adalah tebakan model Random Forest. Kotak diagonal berisi tebakan yang benar."),
                    ("Temuan", f"Akurasi {fmt(r4['acc'], 0)}%, hanya sedikit di atas tebakan 'semua Yes' ({fmt(r4['nir'], 0)}%). Yes dikenali {rc0['Yes'] * 100:.0f}%, tetapi Maybe {rc0['Maybe'] * 100:.0f}% dan No {rc0['No'] * 100:.0f}%."),
                    ("Kenapa", "Hampir semua reviewer menjawab Yes, jadi model jarang belajar mengenali yang ragu atau tidak mau.")],
                "Peubah penting": [
                    ("Arti angka", "Skor kepentingan peubah menurut model Random Forest, tanpa satuan. Diskalakan sendiri: peubah teratas = 100, lainnya dibandingkan dengannya. Skor 50 berarti setengah skor teratas, bukan 50% pengaruh atau akurasi."),
                    ("Cara baca", "Makin panjang batang, makin besar peran peubah itu dalam tebakan model."),
                    ("Catatan", "Harga dan brand ikut tinggi karena nilainya sangat beragam, jadi bisa tampak lebih penting bagi model. Ini cara kerja model, belum tentu alasan pembeli kembali."),
                    ("Saran", "Pakai model sebagai petunjuk arah, bukan alat prediksi.")],
                }[tab_now("t_klas", ["Matriks", "Peubah penting"])])
            v = toggle(["Matriks", "Peubah penting"], "t_klas")
            if v == "Peubah penting":
                f4 = skor_penting(fim).tail(8)
                lolli(f4["Nama"].tolist(), f4["Skor"].round(1).tolist(),
                      text=[f"{a:.0f}" for a in f4["Skor"]], size=11,
                      hover=hover_penting(f4))
                top = f4.iloc[::-1]["Nama"].head(3).tolist()
                result(f"Teratas: <b>{top[0]}</b>, <b>{top[1]}</b>, dan "
                       f"<b>{top[2]}</b>. Angka adalah skor relatif "
                       "terhadap peubah teratas.")
            else:
                k4 = cmx[cmx["Analisis"] == "Niat Pembelian Ulang"]
                kls = ["No", "Maybe", "Yes"]
                pv = k4.pivot_table(index="Aktual", columns="Prediksi",
                                    values="Jumlah", aggfunc="sum",
                                    fill_value=0).reindex(
                    index=kls, columns=kls, fill_value=0)
                norm = pv.div(pv.sum(axis=1).replace(0, 1), axis=0)
                fig = go.Figure(go.Heatmap(
                    z=norm.values, x=kls, y=kls, text=pv.values,
                    texttemplate="%{text}", showscale=False,
                    colorscale=[[0, BLUSH], [1, PRIMARY]], xgap=4, ygap=4,
                    textfont=dict(size=12),
                    hovertemplate="Aktual %{y}, prediksi %{x}: "
                    "%{text}<extra></extra>"))
                fig.update_yaxes(autorange="reversed", title="Aktual")
                fig.update_xaxes(title="Prediksi")
                plot(fig)
                result(f"Akurasi <b>{fmt(r4['acc'], 0)}%</b> (semua Yes "
                       f"{fmt(r4['nir'], 0)}%). Benar: Yes "
                       f"{rc0['Yes'] * 100:.0f}%, Maybe "
                       f"{rc0['Maybe'] * 100:.0f}%, No {rc0['No'] * 100:.0f}%.")
        # ---------------- analisis faktor
        with card("m"):
            card_head("Analisis faktor", "Faktor tersembunyi di balik penilaian",
                      ins={
                "Berapa faktor": [
                    ("Cara baca", "Tiap batang adalah eigenvalue satu calon faktor. Faktor di atas garis titik-titik (eigenvalue 1) dipertahankan."),
                    ("Temuan", (f"{fa['k']} faktor dipertahankan dan bersama menjelaskan {fmt(sum(fa['var']), 0)}% keragaman. KMO {fmt(fa['kmo'], 2)}, jadi data layak dianalisis." if fa else "")),
                    ("Hasil", sebut + ".")],
                "Muatan": [
                    ("Cara baca", "Muatan menunjukkan seberapa kuat tiap penilaian membentuk sebuah faktor. Makin dekat 1, makin kuat."),
                    ("Hasil", "Efektivitas, tekstur, kualitas harga, kemasan, rekomendasi, dan niat beli ulang condong ke Faktor 1, jadi dinamai Kepuasan produk. Harga minimum dan maksimum condong ke Faktor 2, jadi dinamai Level harga."),
                    ("Artinya", "Niat beli ulang ikut kepuasan, bukan harga.")],
                "Skor ulasan": [
                    ("Cara baca", "Tiap titik adalah satu ulasan. Mendatar: skor Faktor 1 (kepuasan). Tegak: skor Faktor 2 (level harga)."),
                    ("Temuan", "Ulasan No berkumpul di kiri (kepuasan rendah). Naik turun menurut harga tidak memisahkan Yes, Maybe, dan No."),
                    ("Saran", "Tingkatkan kepuasan. Harga tidak ikut menggerakkan niat beli ulang.")],
                }[tab_now("t_fa", ["Berapa faktor", "Muatan", "Skor ulasan"])])
            if fa is None:
                result("Analisis faktor butuh paket <b>scikit-learn</b>.")
            else:
                v = toggle(["Berapa faktor", "Muatan", "Skor ulasan"],
                           "t_fa")
                if v == "Berapa faktor":
                    ev = fa["eig"]
                    x = [f"F{i + 1}" for i in range(len(ev))]
                    fig = go.Figure(go.Bar(
                        x=x, y=[round(e, 2) for e in ev],
                        marker_color=[PRIMARY if e > 1 else GREY
                                      for e in ev],
                        text=[fmt(e, 1) for e in ev],
                        textposition="outside", cliponaxis=False,
                        hovertemplate="%{x}: eigenvalue %{y}"
                        "<extra></extra>"))
                    fig.add_hline(y=1, line_dash="dot", line_color=MUTED)
                    fig.update_yaxes(visible=False,
                                     range=[0, max(ev) * 1.25])
                    plot(fig)
                    result(f"<b>{fa['k']} faktor</b> punya eigenvalue di "
                           f"atas 1: {sebut}. KMO {fmt(fa['kmo'], 2)}, "
                           "data layak dianalisis.")
                elif v == "Muatan":
                    mu = fa["muatan"].copy()
                    mu = mu.sort_values(mu.columns[0])
                    fig = go.Figure()
                    for j, nm_ in enumerate(fa["label"]):
                        fig.add_bar(
                            name=nm_, y=mu.index, x=mu[nm_].round(2),
                            orientation="h",
                            marker_color=[PRIMARY, PLUM, TEAL][j % 3],
                            hovertemplate="%{y}, " + nm_ +
                            ": %{x}<extra></extra>")
                    fig.update_layout(barmode="group", bargap=0.25)
                    fig.update_yaxes(dtick=1, tickfont=dict(size=11,
                                                            color=INK))
                    fig.update_xaxes(range=[-0.25, 1.0], showgrid=True,
                                     gridcolor=LINE, title="Muatan faktor")
                    plot(fig)
                    result(sebut + ". Efektivitas sampai niat beli ulang "
                           "condong ke faktor 1, harga ke faktor 2.")
                else:
                    sk = fa["skor"]
                    sk = sk if len(sk) <= 600 else sk.sample(
                        600, random_state=1)
                    fig = go.Figure()
                    for cls in ["Yes", "Maybe", "No"]:
                        s_ = sk[sk["beli_lagi"] == cls]
                        fig.add_scatter(
                            x=s_[fa["label"][0]], y=s_[fa["label"][1]],
                            mode="markers", name=cls,
                            marker=dict(size=5, opacity=0.55,
                                        color=BELI_COLORS[cls]),
                            hovertemplate=cls + "<extra></extra>")
                    fig.update_xaxes(title=fa["label"][0], showgrid=True,
                                     gridcolor=LINE)
                    fig.update_yaxes(title=fa["label"][1], showgrid=True,
                                     gridcolor=LINE)
                    plot(fig)
                    result("Ulasan No bergeser ke kiri (kepuasan rendah), "
                           "sedangkan naik turun menurut harga tidak "
                           "membedakan Yes, Maybe, dan No.")
    with c3:
        # ---------------- association
        with card("m"):
            card_head("Association rules", "Pola yang sering muncul bersamaan",
                      ins={
                "Kata bersamaan": [
                    ("Cara baca", "Pasangan kata yang sering muncul dalam satu ulasan. Lift 1 berarti kebetulan, makin besar makin kuat."),
                    ("Saran", "Pasangan terkuat cocok sebagai bahan konten edukasi atau ide bundling produk.")],
                "Pemicu tidak puas": [
                    ("Cara baca", "Hal di kiri panah sering diikuti ketidakpuasan di kanan panah. Lift makin besar, makin kuat polanya."),
                    ("Saran", "Pemicu teratas adalah keluhan yang paling perlu dibenahi brand.")],
                "Tier harga": [
                    ("Cara baca", "Kata yang khas untuk tiap tingkat harga. Lift makin besar, makin khas kata itu untuk tingkat harganya."),
                    ("Saran", "Pakai kata khas ini untuk menyesuaikan pesan promosi dengan segmen harga.")],
                }[tab_now("t_assoc", ["Kata bersamaan", "Pemicu tidak puas", "Tier harga"])])
            AN = {"Kata bersamaan": "A_kata_bersamaan",
                  "Pemicu tidak puas": "C_pemicu_ketidakpuasan",
                  "Tier harga": "D_tier_harga"}
            v = toggle(list(AN), "t_assoc")
            r = rules[rules["analisis"] == AN[v]].sort_values(
                "lift", ascending=False).head(5)
            sep = " → " if v != "Kata bersamaan" else " + "
            t = r.iloc[::-1]
            cc = PLUM if v != "Kata bersamaan" else PRIMARY
            lolli((t["lhs_label"].astype(str) + sep
                   + t["rhs_label"].astype(str)).tolist(),
                  t["lift"].round(1).tolist(), colors=[cc] * len(t),
                  text=[fmt(x, 1) for x in t["lift"]], size=13)
            t0 = r.iloc[0]
            result(f"Terkuat: <b>{esc(t0['lhs_label'])}</b> dan "
                   f"<b>{esc(t0['rhs_label'])}</b> (lift {fmt(t0['lift'])}"
                   "). Lift di atas 1 berarti muncul bersama lebih "
                   "sering dari kebetulan.")
        insight(PAGES[2], "Apa kata model?",
                f"{fmt(r4['acc'], 0)}% vs {fmt(r4['nir'], 0)}%",
                "akurasi model dibanding tebakan 'semua Yes'",
                [("Hanya unggul tipis",
                  f"Selisih {fmt(r4['acc'] - r4['nir'], 1)} poin dari tebakan "
                  "'semua Yes'"),
                 ("Kelas kecil sulit ditebak",
                  f"No dikenali {rc0['No'] * 100:.0f}%, Maybe "
                  f"{rc0['Maybe'] * 100:.0f}%"),
                 (f"Ada {fa['k'] if fa else 2} faktor tersembunyi",
                  f"{nm_f.capitalize()}. Niat beli ulang ikut kepuasan")], half=True)


# ================================================================ HALAMAN 4
def page_insight():
    header("Jadi, <i>Beli Lagi</i>?",
           "Temuan, kesimpulan, dan saran dari seluruh data")
    d = df_all
    rec_y = pct_yes(d.loc[d["rekomendasi"] == "Yes", "beli_lagi"])
    rec_n = pct_yes(d.loc[d["rekomendasi"] == "No", "beli_lagi"])
    lama_y = pct_yes(d.loc[d["lama_penggunaan"] == "> 1 tahun", "beli_lagi"])
    baru = (d["lama_penggunaan"] == "< 1 minggu").mean() * 100
    ef = efek_hubungan(d)
    r_h, r_rat = r_of(ef, "Harga"), r_of(ef, "Rating")
    r_eff = r_of(ef, "Efektivitas")
    km, cmx, fim = load_klas()
    r4 = klas_summary(km, cmx).query("analisis == 'Niat Pembelian Ulang'"
                                     ).iloc[0]
    th = tier_harga(d)
    f4 = skor_penting(fim)
    puas_top = [n_ for n_ in f4["Nama"][::-1]
                if n_ not in ("Brand", "Harga min", "Harga maks",
                              "Tipe kulit")][:2]
    # brand untuk Sociolla: % beli ulang dari brand dengan minimal 100 ulasan
    gb = d.groupby("brand")["beli_lagi"].agg([pct_yes, "size"])
    gb = gb[gb["size"] >= 100].sort_values("pct_yes", ascending=False)
    unggul = gb.head(3)
    pantau = gb[gb["size"] >= 300].tail(2)

    cl, cr = st.columns([1.25, 3], gap="small")
    with cl:
        insight(PAGES[3], "Kenapa orang beli lagi?", "Rasa puas",
                "yang paling sejalan dengan niat beli ulang",
                [("Yang merekomendasikan, kembali membeli",
                  f"{fmt(rec_y, 0)}% dari mereka ingin beli lagi, sementara "
                  f"yang tidak merekomendasikan hanya {fmt(rec_n, 0)}%"),
                 ("Hasil produk paling diperhatikan",
                  "Efektivitas dan rating paling berperan saat model "
                  "menebak siapa yang kembali"),
                 ("Harga bukan pembeda",
                  f"Murah {fmt(th['Murah'], 0)}%, sedang {fmt(th['Sedang'], 0)}%, "
                  f"mahal {fmt(th['Mahal'], 0)}% ingin beli lagi")])
    with cr:
        s = st.columns(3, gap="small")
        stat_card(s[0], "Rekomendasi",
                  f"{fmt(rec_y, 0)}% vs {fmt(rec_n, 0)}%",
                  "ingin beli lagi: yang merekomendasikan vs tidak",
                  minibars([("Ya", rec_y / 100, PRIMARY, f"{rec_y:.0f}%"),
                            ("Tidak", rec_n / 100, PLUM, f"{rec_n:.0f}%")]))
        stat_card(s[1], "Lama pakai", f"{fmt(lama_y, 0)}%",
                  "pemakai di atas setahun ingin beli lagi",
                  ring(lama_y, f"{lama_y:.0f}%"))
        stat_card(s[2], "Harga", "Sama saja",
                  "% ingin beli lagi per tingkat harga",
                  minibars([(k_, th[k_] / 100, PRIMARY if k_ == "Murah"
                             else PINK2 if k_ == "Sedang" else PLUM,
                             f"{th[k_]:.0f}%") for k_ in th]))
        mid = st.columns([1.15, 1], gap="small")
        with mid[0]:
            with card("q"):
                card_head("Faktor penentu beli ulang",
                          "Skor relatif Random Forest, teratas = 100 (bukan persen)",
                          ins=[
                    ("Arti angka", "Skor kepentingan peubah, tanpa satuan, diskalakan sendiri: teratas = 100. Bukan persen pengaruh atau akurasi."),
                    ("Cara baca", "Makin panjang batang, makin besar peran peubah itu dalam menebak apakah pembeli kembali. Sama dengan tab Peubah penting di Modelling."),
                    ("Temuan", f"{puas_top[0]} dan {puas_top[1].lower()} paling berperan di model."),
                    ("Catatan", f"Harga dan brand ikut tinggi karena nilainya sangat beragam, sehingga bisa tampak lebih penting bagi model. Persen beli ulang produk murah, sedang, dan mahal hampir sama ({th['Murah']:.0f}%, {th['Sedang']:.0f}%, {th['Mahal']:.0f}%)."),
                    ("Saran", "Fokus pada hasil produk, bukan harga.")])
                lolli(f4["Nama"].tolist(), f4["Skor"].round(1).tolist(),
                      text=[f"{a:.0f}" for a in f4["Skor"]],
                      colors=[PRIMARY] * len(f4), size=10,
                      hover=hover_penting(f4))
        with mid[1]:
            with card("q"):
                card_head("Kesimpulan", "Menjawab tujuan proyek")
                st.markdown(
                    '<ul class="bl">'
                    '<li>Beli ulang didorong rasa puas: rekomendasi, rating, '
                    'dan efektivitas. Harga tidak ikut menentukan.</li>'
                    '<li>Analisis faktor menemukan dua faktor, kepuasan dan '
                    'level harga. Niat beli ulang ikut kepuasan.</li>'
                    f'<li>Model hanya unggul tipis dari tebakan mayoritas '
                    f'({fmt(r4["acc"], 0)}% vs {fmt(r4["nir"], 0)}%).</li>'
                    '</ul>', unsafe_allow_html=True)
        bot = st.columns(3, gap="small")
        with bot[0]:
            with card("q"):
                card_head("Saran untuk brand", "Apa yang membuat pembeli kembali")
                st.markdown(
                    '<ul class="bl">'
                    '<li><b>Efektivitas</b> paling menentukan beli ulang: '
                    'tonjolkan hasil produk.</li>'
                    f'<li>Harga bukan pembeda (murah {fmt(th["Murah"], 0)}%, '
                    f'mahal {fmt(th["Mahal"], 0)}% beli lagi): bersaing '
                    'lewat kualitas.</li>'
                    f'<li><b>{fmt(rec_y, 0)}%</b> yang merekomendasikan '
                    'kembali membeli: dorong ulasan dan rekomendasi.</li>'
                    '</ul>', unsafe_allow_html=True)
        with bot[1]:
            with card("q"):
                card_head("Saran untuk Sociolla", "Brand yang ditampilkan lebih dulu")
                top3 = ", ".join(f"<b>{esc(b_)}</b> ({r_:.0f}%)"
                                 for b_, r_ in unggul["pct_yes"].items())
                pt = " dan ".join(f"<b>{esc(b_)}</b>" for b_ in pantau.index)
                st.markdown(
                    '<ul class="bl">'
                    f'<li>Tampilkan dulu {top3}: beli ulang tertinggi.</li>'
                    '<li>Urutkan brand menurut % beli ulang, bukan jumlah '
                    'ulasan.</li>'
                    f'<li>Pantau {pt}: ulasan banyak, beli ulang lebih '
                    'rendah.</li></ul>',
                    unsafe_allow_html=True)
        with bot[2]:
            with card("q"):
                card_head("Hal yang perlu diingat", "Supaya hasil dibaca "
                          "dengan pas")
                st.markdown(
                    '<ul class="bl">'
                    f'<li>{fmt(baru, 0)}% ulasan berasal dari pemakai di '
                    'bawah seminggu.</li>'
                    '<li>Yes sekitar 85%, jadi datanya timpang.</li>'
                    '<li>Sentimen masih sederhana dan datanya hanya dari '
                    'satu platform.</li></ul>',
                    unsafe_allow_html=True)


# Keempat halaman digambar sekaligus di dalam tab, jadi pindah halaman terjadi
# di browser saja (instan, tanpa menjalankan ulang aplikasi). Tiap halaman
# dibungkus fragment supaya ganti tab grafik hanya memuat ulang halaman itu.
FUNGSI = (page_overview, page_eda, page_model, page_insight)


@st.fragment
def tampilkan(ix):
    global page
    if st.session_state.pop("_penuh", False):
        st.rerun()  # filter diubah dari dalam halaman: sidebar ikut diperbarui
    page = PAGES[ix]
    # nomor kartu, grafik, dan urutan animasi tetap per halaman
    _c[0] = _n[0] = ix * 100
    ANIM["i"] = 0
    TOGGLE_CSS.clear()
    with st.container(key=f"pg{ix}"):
        FUNGSI[ix]()
    # ukuran huruf tombol tab grafik, ditaruh bersama halamannya
    if TOGGLE_CSS:
        st.markdown('<style class="adv">' + "\n".join(TOGGLE_CSS)
                    + '</style><span class="adv"></span>',
                    unsafe_allow_html=True)


st.session_state.pop("_penuh", None)
with st.container(key="nav"):
    tabs = st.tabs([f"{ic} {p}" for ic, p in zip(ICONS, PAGES)])
for _i, _tab in enumerate(tabs):
    with _tab:
        tampilkan(_i)
