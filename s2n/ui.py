"""HTML pieces for the Streamlit app. Pure functions: data in, HTML string out. Look and feel lives in assets/style.css."""
import base64
import html
from functools import lru_cache
from pathlib import Path
from . import site

ASSETS = Path(__file__).resolve().parent.parent / "assets"
e = html.escape


def h(s):
    """Collapse to one line so Markdown never turns indented HTML into a code block."""
    return "".join(line.strip() for line in s.splitlines())


def css():
    return "<style>" + (ASSETS / "style.css").read_text(encoding="utf-8") + "</style>"


ICON_CART = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="square"><path d="M2 3h3l2.5 12h11L21 7H6"/><circle cx="9" cy="20" r="1.6" fill="currentColor"/><circle cx="18" cy="20" r="1.6" fill="currentColor"/></svg>'
ICON_MAIL = '<svg viewBox="0 0 24 24" fill="none" stroke="#121212" stroke-width="2.4"><rect x="3" y="5" width="18" height="14"/><path d="M3 6l9 7 9-7"/></svg>'
ICON_UP = '<svg viewBox="0 0 24 24" fill="none" stroke="#121212" stroke-width="2.6"><path d="M12 20V5M5 11l7-7 7 7"/></svg>'
ICON_LINK = '<svg viewBox="0 0 24 24" fill="none" stroke="#121212" stroke-width="2.4"><path d="M10 14a4 4 0 0 0 5.6 0l3-3a4 4 0 0 0-5.6-5.6l-1 1M14 10a4 4 0 0 0-5.6 0l-3 3a4 4 0 0 0 5.6 5.6l1-1"/></svg>'
ICON_MIC = '<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.4"><rect x="9" y="2" width="6" height="12" rx="3"/><path d="M5 11a7 7 0 0 0 14 0M12 18v4"/></svg>'
LOGO = '<svg viewBox="0 0 32 32"><polygon points="2,28 16,4 30,28" fill="#fff"/><polygon points="9,28 16,16 23,28" fill="#121212"/></svg>'
MEMPHIS = '<svg class="mp" viewBox="0 0 130 60"><polygon points="4,56 34,6 64,56" fill="#121212"/><g fill="none" stroke="#121212" stroke-width="2.5"><polygon points="78,54 96,22 114,54"/><polygon points="96,56 108,36 120,56"/></g><g fill="#121212"><circle cx="76" cy="10" r="3"/><circle cx="90" cy="10" r="3"/><circle cx="104" cy="10" r="3"/></g></svg>'


def header(cart_count):
    links = "".join(f'<a class="nv" href="#{i}">{e(n)}</a>' for n, i in site.NAV)
    menu = "".join(f'<a href="#{i}">{e(n)}</a>' for n, i in site.NAV)
    pop = " pop" if cart_count else ""
    return h(f"""<div class="hd"><div class="hd-l"><details class="menu"><summary aria-label="Menu"><i></i><i></i><i></i></summary><div class="mnu">{menu}</div></details>
<a class="brand" href="#home">{LOGO}{e(site.BRAND)}</a></div>
<div class="hd-r">{links}<a class="cart" href="#cart" aria-label="Cart">{ICON_CART}<b class="{pop}">{cart_count}</b></a></div></div>""")


@lru_cache(maxsize=1)
def _hero_visual():
    for ext, mime in (("jpg", "jpeg"), ("jpeg", "jpeg"), ("png", "png")):
        p = ASSETS / f"hero.{ext}"
        if p.exists():
            b64 = base64.b64encode(p.read_bytes()).decode()
            return f'<img alt="" src="data:image/{mime};base64,{b64}"><div class="acc-t"></div>'
    return (ASSETS / "hero.svg").read_text(encoding="utf-8")


def hero():
    return h(f"""<div class="anchor" id="home"></div><div class="fb hero"><div class="h-l">
<div class="h-title" role="heading" aria-level="1"><span class="hollow">From need</span><span class="solid">to product</span></div>
<div class="h-sub">Your problem. The exact match.</div>
<p class="h-p">Describe what is going wrong, snap a photo of the thing, or just say it. Spec2Need works out what kind of product solves it, checks real products against your budget and their reviews, and shows exact matches with honest reasons.</p>
<div class="btns"><a class="btn" href="#recommender">Find my match</a><a class="btn ghost" href="#how">See more</a></div>
<div class="sl"><span>01 &nbsp;Say the problem</span><span>02 &nbsp;We find the product type</span><span>03 &nbsp;Pick with proof</span></div>
<div class="dots"><i></i><i></i><i></i></div></div><div class="h-r">{_hero_visual()}</div></div>""")


def section_head(eyebrow, hollow, solid, anchor):
    return h(f"""<div class="anchor" id="{anchor}"></div><div class="sect"><div class="shw"><div><p class="eyebrow">{e(eyebrow)}</p>
<div class="sh" role="heading" aria-level="2"><span class="hollow">{e(hollow)}</span> {e(solid)}</div></div>{MEMPHIS}</div></div>""")


def how():
    cells = "".join(f'<div class="how"><div class="n">{n}</div><div class="ht">{e(t)}</div><p>{e(p)}</p></div>' for n, t, p in site.HOW)
    return h(f'<div class="anchor" id="how"></div><div class="hows">{cells}</div>')


def think(n, labels=("Listening to you", "Thinking of products that fix it", "Reading what people say", "Writing the reasons")):
    rows = "".join(f'<div class="stp {"done" if i < n else "now" if i == n else ""}">{"&#10003;" if i < n else "&#9679;"} {l}</div>' for i, l in enumerate(labels))
    return h(f'<div class="think">{rows}</div>')


def understood(req, types):
    c = [f'<span class="chip k">Budget AED {req.budget_max:.0f}</span>' if req.budget_max else '<span class="chip">No budget given</span>']
    c += [f'<span class="chip">Cares about {e(p)}</span>' for p in req.priorities]
    c += [f'<span class="chip b">{e(t)} {s:.0%}</span>' for t, s in types]
    return h(f'<div class="chips">{"".join(c)}</div>')


@lru_cache(maxsize=256)
def _data_uri(path):
    p = Path(path)
    if path and p.is_file() and p.stat().st_size < 1_500_000:
        return f"data:image/{'png' if p.suffix.lower() == '.png' else 'jpeg'};base64," + base64.b64encode(p.read_bytes()).decode()
    return None


def stars(r):
    n = max(0, min(5, round(r)))
    return "\u2605" * n + "\u2606" * (5 - n)


def product_card(i, r):
    pct = round(max(0, min(1, r["score"])) * 100)
    uri = _data_uri(str(r.get("image") or ""))
    img = f'<img alt="" src="{uri}">' if uri else f'<div class="pc-ph v{i % 3}"><b>{e(r["name"][:1].upper())}</b></div>'
    best = '<span class="pc-best">BEST MATCH</span>' if i == 1 else ""
    good = "".join(f"<li>{e(x)}</li>" for x in r["why"])
    bad = "".join(f"<li>{e(x)}</li>" for x in r["bad"])
    warn = "".join(f'<div class="pc-warn">\u2691 {e(x)}</div>' for x in r["warn"])
    asp = "".join(f'<div class="ar">{e(a)}<div><i style="width:{round((d["score"] + 1) / 2 * 100)}%"></i></div></div>'
                  for a, d in sorted(r["aspects"].items(), key=lambda kv: -kv[1]["score"]))
    asp = f'<div class="pc-asp"><div class="h4">Reviewers say</div>{asp}</div>' if asp else ""
    link = f'<p><a href="{e(r["url"])}" target="_blank" rel="noopener">Product page \u2197</a></p>' if str(r.get("url", "")).startswith("http") else ""
    return h(f"""<div class="pc"><div class="pc-img"><span class="pc-rank">{i:02d}</span>{best}{img}</div>
<div class="pc-type">{e(r["type"])}</div><div class="pc-title" role="heading" aria-level="3">{e(r["name"])}</div>
<div class="pc-row"><span class="pc-price">AED {r["price"]:.0f}</span><span class="pc-stars"><s>{stars(r["rating"])}</s> {r["rating"]:.1f}</span></div>
<div class="pc-match"><span>{pct}% MATCH</span><div class="pc-bar"><i style="width:{pct}%"></i></div></div>
<div class="h4">Why it fits</div><ul class="g">{good}</ul><div class="h4">Not so good</div><ul class="n">{bad}</ul>{warn}{asp}{link}</div>""")


def gbars(guesses):
    rows = "".join(f'<div class="gb"><span>{e(t)}</span><div><i style="width:{p * 100:.0f}%"></i></div><span>{p:.0%}</span></div>' for t, p in guesses)
    return h(f"<div>{rows}</div>")


def empty(msg):
    return h(f'<div class="empty"><svg viewBox="0 0 64 64"><polygon points="32,6 58,56 6,56" fill="none" stroke="#121212" stroke-width="4"/><circle cx="32" cy="40" r="6" fill="#121212"/></svg>{e(msg)}</div>')


def mic():
    return f'<div class="mic">{ICON_MIC}</div>'


def bubble(text):
    return h(f'<div class="bubble">{e(text)}</div>')


def cart_row(name, qty, price):
    return h(f'<div class="crow"><div>{e(name)} <span>x{qty}</span></div><span>AED {price * qty:,.0f}</span></div>')


def cart_total(total):
    return h(f'<div class="ctot"><span>Total (demo)</span><span>AED {total:,.0f}</span></div>')


def contact():
    team = " &middot; ".join(e(t) for t in site.TEAM)
    return h(f"""<div class="anchor" id="contact"></div><div class="contact"><div><div class="ht">Say hello</div><p>Questions, ideas, or a product we should add to the catalogue?</p>
<p><a href="mailto:{e(site.EMAIL)}">{e(site.EMAIL)}</a></p></div><div><div class="ht">The team</div><p>{team}</p>
<p>An AI/ML mini project. Product data may be made up for the demo. Prices change, so check the store before you buy.</p></div></div>""")


def footer():
    return h(f"""<div class="fb ft"><span>{e(site.SITE_URL)}</span><div class="ics">
<a class="ic" href="mailto:{e(site.EMAIL)}" aria-label="Email">{ICON_MAIL}</a><a class="ic" href="{e(site.GITHUB)}" target="_blank" rel="noopener" aria-label="Project link">{ICON_LINK}</a><a class="ic" href="#home" aria-label="Back to top">{ICON_UP}</a></div></div>""")
