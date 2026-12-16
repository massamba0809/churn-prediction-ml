"""Design system de l'application : couleurs, CSS, composants HTML et thème des graphiques.

Palette inspirée de la charte Orange (orange #FF7900, noir, gris, couleurs d'appoint). Aucun logo ni nom
de marque n'est reproduit : l'application est un projet pédagogique indépendant.

Règles d'accessibilité retenues : texte noir sur orange (contraste 6,9:1), orange jamais utilisé comme
couleur de petit texte sur fond blanc, animations désactivées si ``prefers-reduced-motion``.
"""
from __future__ import annotations

import html as _html
from textwrap import dedent

import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st

ORANGE = "#FF7900"
BLACK = "#000000"
GREY_900, GREY_700, GREY_500, GREY_300, GREY_100 = "#333333", "#595959", "#8F8F8F", "#CCCCCC", "#F4F4F4"
BLUE, GREEN, YELLOW, PINK, PURPLE, RED = "#4BB4E6", "#32C832", "#FFD200", "#FFB4E6", "#A885D8", "#CD3C14"
FONT = '"Helvetica Neue", Helvetica, Arial, sans-serif'

CSS = """
:root{
  --orange:#FF7900; --orange-dark:#E86E00; --orange-soft:#FFF1E5; --black:#000; --white:#fff;
  --g100:#F4F4F4; --g200:#EEEEEE; --g300:#CCCCCC; --g500:#8F8F8F; --g700:#595959; --g900:#333;
  --blue:#4BB4E6; --green:#32C832; --yellow:#FFD200; --red:#CD3C14; --purple:#A885D8; --pink:#FFB4E6;
  --radius:20px; --ease:cubic-bezier(.22,1,.36,1);
  --shadow-1:0 1px 2px rgba(0,0,0,.05),0 4px 14px rgba(0,0,0,.06);
  --shadow-2:0 2px 6px rgba(0,0,0,.06),0 18px 40px rgba(0,0,0,.12);
}
html,body,[data-testid="stApp"]{font-family:"Helvetica Neue",Helvetica,Arial,sans-serif;color:var(--black)}
[data-testid="stApp"] *:not([data-testid="stIconMaterial"]):not([class*="material"]){font-family:"Helvetica Neue",Helvetica,Arial,sans-serif}
[data-testid="stApp"]{background:
  radial-gradient(900px 500px at 100% -10%,rgba(255,121,0,.10),transparent 60%),
  radial-gradient(700px 400px at -10% 30%,rgba(75,180,230,.08),transparent 60%),#F6F6F6}
header[data-testid="stHeader"],[data-testid="stToolbar"],[data-testid="stDecoration"],
[data-testid="stSidebar"],[data-testid="stSidebarCollapsedControl"],footer,#MainMenu{display:none!important}
[data-testid="stMainBlockContainer"]{max-width:1240px;padding:18px 28px 110px}
@media (max-width:760px){[data-testid="stMainBlockContainer"]{padding:12px 14px 110px}}
h1,h2,h3,h4{font-family:inherit;letter-spacing:-.02em;color:var(--black)}
p,li,label,span{font-family:inherit}
a{color:inherit}

/* ---------- animations ---------- */
@keyframes fadeUp{from{opacity:0;transform:translateY(22px)}to{opacity:1;transform:none}}
@keyframes floaty{0%,100%{transform:translateY(0) rotate(var(--r,0deg))}50%{transform:translateY(-14px) rotate(var(--r,0deg))}}
@keyframes drift{0%,100%{transform:translate(0,0) scale(1)}50%{transform:translate(18px,-22px) scale(1.06)}}
@keyframes gaugeFill{from{stroke-dasharray:0 100}}
@keyframes grow{from{transform:scaleX(0)}to{transform:scaleX(1)}}
@keyframes pop{0%{transform:scale(.6);opacity:0}70%{transform:scale(1.08)}100%{transform:scale(1);opacity:1}}
@keyframes pulse{0%{box-shadow:0 0 0 0 rgba(255,121,0,.55)}100%{box-shadow:0 0 0 18px rgba(255,121,0,0)}}
@keyframes shine{from{background-position:-200% 0}to{background-position:200% 0}}
@keyframes countUp{from{--n:0}}
@property --n{syntax:'<integer>';initial-value:0;inherits:false}
.reveal{animation:fadeUp .7s var(--ease) both;animation-delay:calc(var(--d,0)*90ms)}

/* ---------- barre de navigation flottante ---------- */
.st-key-topnav{position:sticky;top:12px;z-index:1000;margin-bottom:22px;padding:8px 10px 8px 18px;
  background:rgba(0,0,0,.88);backdrop-filter:saturate(1.4) blur(14px);-webkit-backdrop-filter:saturate(1.4) blur(14px);
  border-radius:20px;box-shadow:0 10px 34px rgba(0,0,0,.28);border:1px solid rgba(255,255,255,.08);
  animation:fadeUp .6s var(--ease) both}
.st-key-topnav [data-testid="stHorizontalBlock"]{align-items:center;gap:.25rem}
.brand{display:flex;align-items:center;gap:12px;color:#fff;font-weight:700;font-size:17px;letter-spacing:-.01em;white-space:nowrap}
.brand-mark{width:30px;height:30px;background:var(--orange);display:grid;place-items:center;border-radius:6px;
  color:#000;font-weight:800;font-size:13px;transition:transform .5s var(--ease)}
.brand:hover .brand-mark{transform:rotate(90deg)}
.brand small{display:block;font-weight:400;font-size:11px;color:#bdbdbd;letter-spacing:.02em;margin-top:-2px}
.st-key-topnav [data-testid="stPageLink-NavLink"]{border-radius:12px;padding:9px 14px;justify-content:center;background:transparent;
  transition:background .25s var(--ease),transform .25s var(--ease);position:relative}
.st-key-topnav [data-testid="stPageLink-NavLink"] p{color:#E8E8E8;font-weight:600;font-size:14.5px;white-space:nowrap;transition:color .2s}
.st-key-topnav [data-testid="stPageLink-NavLink"]:hover{background:rgba(255,255,255,.14);transform:translateY(-1px)}
.st-key-topnav [data-testid="stPageLink-NavLink"]:hover p{color:#fff}
.st-key-topnav .st-key-nav_active [data-testid="stPageLink-NavLink"]{background:var(--orange)}
.st-key-topnav .st-key-nav_active [data-testid="stPageLink-NavLink"] p{color:#000;font-weight:800}
@media (max-width:900px){.brand small{display:none}.st-key-topnav [data-testid="stPageLink-NavLink"]{padding:8px 8px}
  .st-key-topnav [data-testid="stPageLink-NavLink"] p{font-size:13px}}

/* ---------- bouton d'action flottant ---------- */
.st-key-fab{position:fixed;right:28px;bottom:28px;z-index:1001;width:auto!important}
.st-key-fab [data-testid="stPageLink-NavLink"]{background:var(--orange);color:#000;border-radius:999px;padding:14px 22px;
  box-shadow:0 12px 30px rgba(255,121,0,.45),0 2px 6px rgba(0,0,0,.2);transition:transform .35s var(--ease),box-shadow .35s,background .25s;
  animation:pulse 2.4s ease-out 1.2s 3}
.st-key-fab [data-testid="stPageLink-NavLink"] p{font-weight:700;color:#000}
.st-key-fab [data-testid="stPageLink-NavLink"]:hover{transform:translateY(-4px) scale(1.04);background:#000;color:#fff;
  box-shadow:0 18px 40px rgba(0,0,0,.35)}
.st-key-fab [data-testid="stPageLink-NavLink"]:hover p{color:#fff}
@media (max-width:760px){.st-key-fab{right:14px;bottom:14px}}

/* ---------- hero ---------- */
.st-key-hero{position:relative;overflow:hidden;background:#000;border-radius:28px;padding:54px 56px 48px;color:#fff;min-height:520px;
  box-shadow:var(--shadow-2);animation:fadeUp .8s var(--ease) both}
.st-key-hero::before{content:"";position:absolute;inset:0;background:
  radial-gradient(520px 340px at 85% 20%,rgba(255,121,0,.55),transparent 65%),
  radial-gradient(420px 300px at 10% 110%,rgba(75,180,230,.28),transparent 65%);pointer-events:none}
.st-key-hero>*{position:relative;z-index:2}
.st-key-hero [data-testid="stElementContainer"]:has(.float-stack),.st-key-hero [data-testid="stElementContainer"]:has(.float-stack) *:not(.float-stack):not(.float-stack *){position:static}
.eyebrow{display:inline-flex;align-items:center;gap:8px;font-size:12.5px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;
  color:#000;background:var(--orange);padding:6px 12px;border-radius:6px}
.hero-title{font-size:clamp(34px,5vw,60px);line-height:1.04;font-weight:800;color:#fff!important;margin:18px 0 14px;max-width:700px}
.hero-title em{font-style:normal;color:var(--orange);position:relative;white-space:nowrap}
.hero-sub{font-size:clamp(16px,1.6vw,19px);line-height:1.55;color:#d6d6d6;max-width:560px;margin-bottom:26px}
.blob{position:absolute;border-radius:50%;filter:blur(2px);opacity:.9;animation:drift 9s ease-in-out infinite;z-index:1;pointer-events:none}
.blob.b1{width:180px;height:180px;right:-50px;top:-40px;background:var(--orange)}
.blob.b2{width:70px;height:70px;right:34%;bottom:26px;background:var(--blue);animation-duration:7s;animation-delay:-2s}
.blob.b3{width:26px;height:26px;right:46%;top:44px;background:var(--yellow);animation-duration:6s;animation-delay:-4s}
.float-stack{position:absolute;right:46px;top:50%;transform:translateY(-50%);width:290px;z-index:3;display:flex;flex-direction:column;gap:14px}
.fcard{background:rgba(255,255,255,.96);color:#000;border-radius:18px;padding:16px 18px;box-shadow:0 18px 40px rgba(0,0,0,.35);
  animation:floaty 6s ease-in-out infinite;animation-delay:calc(var(--i,0)*-1.6s);transition:transform .4s var(--ease)}
.fcard:nth-child(2){margin-left:34px;--r:1.2deg}.fcard:nth-child(1){--r:-1.2deg}.fcard:nth-child(3){--r:.8deg}
.fcard .k{font-size:12px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:var(--g700)}
.fcard .v{font-size:30px;font-weight:800;letter-spacing:-.03em;line-height:1.1;margin-top:2px}
.fcard .v b{color:var(--orange)}
.fcard .s{font-size:13px;color:var(--g700);margin-top:2px}
@media (max-width:1050px){.float-stack{display:none}.st-key-hero{padding:34px 24px}}
.st-key-hero [data-testid="stPageLink-NavLink"]{border-radius:12px;padding:13px 22px;background:var(--orange);color:#000;
  justify-content:center;transition:transform .3s var(--ease),background .25s,box-shadow .3s}
.st-key-hero [data-testid="stPageLink-NavLink"] p{font-weight:700;color:#000;font-size:15.5px}
.st-key-hero [data-testid="stPageLink-NavLink"]:hover{transform:translateY(-3px);box-shadow:0 12px 28px rgba(255,121,0,.5);background:#fff}
.st-key-hero [data-testid="stHorizontalBlock"]{max-width:640px}
.st-key-hero [data-testid="stPageLink-NavLink"] p{white-space:nowrap}
.st-key-hero .st-key-hero-ghost [data-testid="stPageLink-NavLink"]{background:transparent;border:1.5px solid rgba(255,255,255,.5)}
.st-key-hero .st-key-hero-ghost [data-testid="stPageLink-NavLink"] p{color:#fff}
.st-key-hero .st-key-hero-ghost [data-testid="stPageLink-NavLink"]:hover{background:#fff;border-color:#fff}
.st-key-hero .st-key-hero-ghost [data-testid="stPageLink-NavLink"]:hover p{color:#000}

/* ---------- cartes ---------- */
.card{background:#fff;border-radius:var(--radius);padding:24px;box-shadow:var(--shadow-1);border:1px solid rgba(0,0,0,.04);
  transition:transform .4s var(--ease),box-shadow .4s var(--ease);height:100%}
.card.lift:hover{transform:translateY(-6px);box-shadow:var(--shadow-2)}
.card .h3{font-size:20px;margin:14px 0 8px;font-weight:800;letter-spacing:-.01em;line-height:1.2}
.card p{color:var(--g700);font-size:15px;line-height:1.55;margin:0}
.ico{width:48px;height:48px;border-radius:14px;display:grid;place-items:center;font-size:24px;background:var(--orange-soft);
  transition:transform .5s var(--ease),background .3s}
.card.lift:hover .ico{transform:rotate(-8deg) scale(1.1);background:var(--orange)}
.step-n{width:38px;height:38px;border-radius:50%;background:#000;color:#fff;display:grid;place-items:center;font-weight:800;
  font-size:16px;margin-bottom:12px}
.section-title{display:flex;align-items:baseline;gap:14px;margin:40px 0 18px}
.section-title .h2{font-size:clamp(24px,3vw,32px);font-weight:800;color:#000;line-height:1.1;letter-spacing:-.02em}
.section-title .sub{color:var(--g700);font-size:15px}
.section-title::before{content:"";width:34px;height:6px;background:var(--orange);border-radius:3px;align-self:center;
  transform-origin:left;animation:grow .8s var(--ease) both}
.page-head{margin:6px 0 22px}
.page-head .h1{font-size:clamp(30px,4vw,44px);font-weight:800;margin:0 0 6px;letter-spacing:-.03em;line-height:1.05}
.page-head p{color:var(--g700);font-size:17px;margin:0;max-width:760px}

/* ---------- KPI ---------- */
.kpi{background:#fff;border-radius:var(--radius);padding:20px 22px;box-shadow:var(--shadow-1);border:1px solid rgba(0,0,0,.04);
  position:relative;overflow:hidden;transition:transform .35s var(--ease),box-shadow .35s;height:100%}
.kpi:hover{transform:translateY(-4px);box-shadow:var(--shadow-2)}
.kpi::after{content:"";position:absolute;left:0;top:0;bottom:0;width:5px;background:var(--accent,var(--orange))}
.kpi .k{font-size:12.5px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:var(--g700)}
.kpi .v{font-size:clamp(24px,2.5vw,36px);font-weight:800;letter-spacing:-.03em;margin-top:6px;line-height:1.05;white-space:nowrap}
.kpi .s{font-size:13.5px;color:var(--g700);margin-top:6px}
.count{--n:var(--v);counter-reset:n var(--n);animation:countUp 1.3s var(--ease) both}
.count::after{content:counter(n)}
.sr-only{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}

/* ---------- jauge de risque ---------- */
.result{background:#fff;border-radius:24px;padding:22px 24px 26px;box-shadow:var(--shadow-2);border:1px solid rgba(0,0,0,.05);
  position:relative;overflow:hidden}
.result::before{content:"";position:absolute;left:0;right:0;top:0;height:6px;background:var(--lvl,var(--orange))}
.result .head{font-size:12.5px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:var(--g700)}
.gauge{position:relative;width:100%;max-width:340px;margin:8px auto 0}
.gauge svg{width:100%;height:auto;overflow:visible}
.gauge .track{stroke:var(--g200)}
.gauge .fill{animation:gaugeFill 1.4s var(--ease) both;transition:stroke-dasharray .9s var(--ease)}
.gauge .needle{transition:all .9s var(--ease)}
.gauge .center{position:absolute;left:0;right:0;bottom:2px;text-align:center}
.gauge .num{font-size:64px;font-weight:800;letter-spacing:-.05em;line-height:1}
.gauge .unit{font-size:13px;color:var(--g700);font-weight:600}
.pill{display:inline-flex;align-items:center;gap:8px;font-weight:800;font-size:15px;padding:7px 16px;border-radius:999px;
  background:var(--lvl,var(--orange));color:#000;animation:pop .6s var(--ease) both}
.pill i{width:9px;height:9px;border-radius:50%;background:#000;display:inline-block}
.verdict{text-align:center;margin-top:8px}
.verdict p{color:var(--g700);margin:10px 0 0;font-size:15px}
.legend-note{font-size:12.5px;color:var(--g700);text-align:center;margin-top:12px;line-height:1.45}
.action{display:flex;gap:14px;align-items:flex-start;padding:14px 16px;border-radius:14px;background:var(--g100);margin-top:10px;
  transition:transform .3s var(--ease),background .3s;animation:fadeUp .6s var(--ease) both;animation-delay:calc(var(--d,0)*100ms)}
.action:hover{transform:translateX(6px);background:var(--orange-soft)}
.action .n{flex:none;width:28px;height:28px;border-radius:50%;background:#000;color:#fff;display:grid;place-items:center;font-weight:800;font-size:13px}
.action b{display:block;font-size:15px}.action span{font-size:13.5px;color:var(--g700)}
.chip{display:inline-block;padding:4px 10px;border-radius:999px;font-size:12.5px;font-weight:700;background:var(--g200);margin:2px 4px 2px 0}
.chip.warn{background:var(--orange-soft);color:#7a3a00}
.tip{background:var(--orange-soft);border-left:5px solid var(--orange);padding:14px 18px;border-radius:0 14px 14px 0;font-size:14.5px;line-height:1.5}
.sticky-anchor{display:none}
[data-testid="stColumn"]:has(.sticky-anchor){position:sticky;top:96px;align-self:flex-start}
@media (max-width:900px){[data-testid="stColumn"]:has(.sticky-anchor){position:static}}
@media (max-width:640px){[data-testid="stHorizontalBlock"]:has(>[data-testid="stColumn"] .sticky-anchor){flex-direction:column-reverse}}

/* ---------- widgets Streamlit ---------- */
[data-testid="stBaseButton-primary"],[data-testid="stBaseButton-secondary"],[data-testid="stDownloadButton"] button{
  border-radius:12px;font-weight:700;padding:.55rem 1.1rem;transition:transform .25s var(--ease),box-shadow .25s,background .2s,color .2s;
  border:1.5px solid #000}
[data-testid="stBaseButton-primary"]{background:var(--orange);color:#000;border-color:var(--orange)}
[data-testid="stBaseButton-primary"]:hover{background:#000;color:#fff;border-color:#000;transform:translateY(-2px);box-shadow:0 10px 22px rgba(0,0,0,.2)}
[data-testid="stBaseButton-secondary"],[data-testid="stDownloadButton"] button{background:#fff;color:#000}
[data-testid="stBaseButton-secondary"]:hover,[data-testid="stDownloadButton"] button:hover{background:#000;color:#fff;border-color:#000;transform:translateY(-2px)}
[data-baseweb="tab-list"]{gap:6px}
[data-baseweb="tab"]{font-weight:700;border-radius:10px 10px 0 0;padding:10px 16px;transition:background .2s}
[data-baseweb="tab"]:hover{background:rgba(255,121,0,.1)}
[data-baseweb="tab-highlight"]{background:var(--orange)!important;height:4px!important;border-radius:2px;transition:all .35s var(--ease)}
[data-baseweb="select"]>div,[data-baseweb="input"]>div,[data-baseweb="base-input"]{border-radius:12px!important}
[data-testid="stExpander"]{border-radius:16px;border:1px solid rgba(0,0,0,.08);background:#fff;box-shadow:var(--shadow-1)}
[data-testid="stFileUploaderDropzone"]{border-radius:18px;border:2px dashed var(--g300);background:#fff;transition:all .3s var(--ease)}
[data-testid="stFileUploaderDropzone"]:hover{border-color:var(--orange);background:var(--orange-soft)}
[data-testid="stDataFrame"]{border-radius:16px;overflow:hidden;box-shadow:var(--shadow-1)}
[data-testid="stPlotlyChart"]{background:#fff;border-radius:var(--radius);padding:0;box-shadow:var(--shadow-1);outline:1px solid rgba(0,0,0,.04);overflow:hidden}
.panel{background:#fff;border-radius:var(--radius);padding:6px 6px 0;box-shadow:var(--shadow-1)}
.st-key-controls{background:#fff;border-radius:var(--radius);padding:18px 20px 8px;box-shadow:var(--shadow-1);border:1px solid rgba(0,0,0,.04)}
.st-key-form_card{background:#fff;border-radius:var(--radius);padding:14px 20px 12px;box-shadow:var(--shadow-1);border:1px solid rgba(0,0,0,.04)}
[data-testid="stToast"]{border-radius:14px}
.footer{margin-top:60px;padding-top:22px;border-top:1px solid var(--g300);color:var(--g700);font-size:13px;line-height:1.6}

@media (max-width:760px){
  .st-key-topnav{padding:6px 8px;top:8px;border-radius:16px}
  .st-key-topnav [data-testid="stHorizontalBlock"]{flex-wrap:nowrap!important;overflow-x:auto;gap:2px!important;scrollbar-width:none}
  .st-key-topnav [data-testid="stHorizontalBlock"]::-webkit-scrollbar{display:none}
  .st-key-topnav [data-testid="stColumn"]{width:auto!important;flex:0 0 auto!important;min-width:0!important}
  .brand>div:last-child{display:none}
  .st-key-topnav [data-testid="stPageLink-NavLink"]{padding:8px 10px}
  .section-title{flex-wrap:wrap;row-gap:4px}.section-title .sub{flex-basis:100%;padding-left:48px}
  .st-key-fab [data-testid="stPageLink-NavLink"]{padding:12px 16px}
}
@media (prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important}}
"""


def inject_css() -> None:
    st.markdown(f"<style>{CSS}</style>", unsafe_allow_html=True)


def html(markup: str) -> None:
    """Affiche du HTML : les indentations sont retirées pour éviter qu'elles soient lues comme du code Markdown."""
    cleaned = "\n".join(line.strip() for line in dedent(markup).strip().splitlines())
    st.markdown(cleaned, unsafe_allow_html=True)


def esc(text) -> str:
    return _html.escape(str(text))


def fmt_int(n: float) -> str:
    return f"{n:,.0f}".replace(",", " ")


def fmt_pct(x: float, digits: int = 0) -> str:
    return f"{x * 100:.{digits}f} %".replace(".", ",")


def fmt_money(x: float) -> str:
    return f"{x:,.0f} €".replace(",", " ")


# ---------------------------------------------------------------- composants
def section_title(title: str, subtitle: str = "") -> None:
    html(f'<div class="section-title reveal"><div class="h2" role="heading" aria-level="2">{esc(title)}</div><div class="sub">{esc(subtitle)}</div></div>')


def page_head(title: str, subtitle: str) -> None:
    html(f'<div class="page-head reveal"><div class="h1" role="heading" aria-level="1">{esc(title)}</div><p>{esc(subtitle)}</p></div>')


def kpi(label: str, value: str, sub: str = "", accent: str = ORANGE, delay: int = 0, count: float | None = None) -> str:
    """Carte indicateur. Si ``count`` est donné (entier), la valeur s'anime de 0 à ``count``."""
    if count is not None and abs(count) >= 1000:      # les compteurs CSS ne groupent pas les milliers
        value, count = fmt_int(count) + value, None
    if count is not None:
        shown = f'<span class="count" style="--v:{int(round(count))}" aria-hidden="true"></span>{value}'
        shown += f'<span class="sr-only">{int(round(count))}</span>'
    else:
        shown = value
    return (f'<div class="kpi reveal" style="--accent:{accent};--d:{delay}"><div class="k">{esc(label)}</div>'
            f'<div class="v">{shown}</div><div class="s">{sub}</div></div>')


def icon_card(icon: str, title: str, text: str, delay: int = 0) -> str:
    return (f'<div class="card lift reveal" style="--d:{delay}"><div class="ico" aria-hidden="true">{icon}</div>'
            f'<div class="h3" role="heading" aria-level="3">{esc(title)}</div><p>{esc(text)}</p></div>')


def step_card(n: int, title: str, text: str, delay: int = 0) -> str:
    return (f'<div class="card reveal" style="--d:{delay}"><div class="step-n">{n}</div>'
            f'<div class="h3" role="heading" aria-level="3" style="margin-top:0">{esc(title)}</div><p>{esc(text)}</p></div>')


def risk_gauge(score: float, threshold: float, level_name: str, level_color: str, message: str) -> str:
    """Jauge semi-circulaire animée avec repère du seuil de décision."""
    import math
    pct = max(0.0, min(1.0, score)) * 100
    ang = math.pi * (1 - threshold)
    x1, y1 = 110 + 84 * math.cos(ang), 110 - 84 * math.sin(ang)
    x2, y2 = 110 + 104 * math.cos(ang), 110 - 104 * math.sin(ang)
    return f"""
    <div class="result reveal" style="--lvl:{level_color}">
      <div class="head">Indice de risque de départ</div>
      <div class="gauge" role="img" aria-label="Indice de risque {pct:.0f} sur 100, niveau {esc(level_name)}">
        <svg viewBox="0 0 220 124">
          <defs><linearGradient id="gg" gradientUnits="userSpaceOnUse" x1="20" y1="0" x2="200" y2="0">
            <stop offset="0" stop-color="#32C832"/><stop offset=".45" stop-color="#FFD200"/>
            <stop offset=".75" stop-color="#FF7900"/><stop offset="1" stop-color="#CD3C14"/></linearGradient></defs>
          <path class="track" d="M20 110 A90 90 0 0 1 200 110" pathLength="100" fill="none" stroke-width="18" stroke-linecap="round"/>
          <path class="fill" d="M20 110 A90 90 0 0 1 200 110" pathLength="100" fill="none" stroke="url(#gg)" stroke-width="18"
                stroke-linecap="round" stroke-dasharray="{pct:.1f} 100"/>
          <line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#000" stroke-width="3" stroke-linecap="round"/>
          <text x="{110 + 66 * math.cos(ang):.1f}" y="{113 - 66 * math.sin(ang):.1f}" font-size="9" font-weight="700"
                text-anchor="middle" fill="#333">seuil</text>
        </svg>
        <div class="center"><div class="num"><span class="count" style="--v:{pct:.0f}" aria-hidden="true"></span><span class="sr-only">{pct:.0f}</span></div>
          <div class="unit">sur 100</div></div>
      </div>
      <div class="verdict"><span class="pill"><i></i>Risque {esc(level_name.lower())}</span><p>{esc(message)}</p></div>
      <div class="legend-note">Repère noir : seuil de décision ({threshold * 100:.0f}/100). Indice de classement et non probabilité réelle : le modèle surestime volontairement le risque.</div>
    </div>"""


def action_item(n: int, title: str, detail: str) -> str:
    return f'<div class="action" style="--d:{n}"><div class="n">{n}</div><div><b>{esc(title)}</b><span>{esc(detail)}</span></div></div>'


def footer() -> None:
    html("""<div class="footer">Projet pédagogique de prédiction du churn (jeu de données IBM Telco Customer Churn, 2018). Les couleurs
    s'inspirent de la charte Orange à des fins de démonstration : cette application n'est pas un produit Orange et n'en
    reproduit ni le logo ni le nom commercial. Les scores sont des aides à la décision, pas des certitudes.</div>""")


# ---------------------------------------------------------------- graphiques
def _template() -> go.layout.Template:
    return go.layout.Template(layout=go.Layout(
        font=dict(family=FONT, size=13, color="#000"),
        colorway=[ORANGE, "#000000", BLUE, GREEN, PURPLE, YELLOW, PINK],
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=20, r=24, t=70, b=20, pad=4),
        title=dict(font=dict(size=16, family=FONT), x=0.025, xanchor="left", y=0.97, yanchor="top"),
        xaxis=dict(gridcolor="#EEEEEE", zerolinecolor="#CCCCCC", linecolor="#CCCCCC"),
        yaxis=dict(gridcolor="#EEEEEE", zerolinecolor="#CCCCCC", linecolor="#CCCCCC"),
        hoverlabel=dict(bgcolor="#000", font=dict(color="#fff", family=FONT, size=13), bordercolor="#000"),
        legend=dict(orientation="h", x=0, xanchor="left", y=1.0, yanchor="bottom", bgcolor="rgba(0,0,0,0)", font=dict(size=12)),
        transition=dict(duration=500, easing="cubic-in-out")))


pio.templates["orange"] = _template()
pio.templates.default = "orange"


def plot(fig: go.Figure, height: int = 360, key: str | None = None) -> None:
    fig.update_layout(height=height)
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False}, key=key)
