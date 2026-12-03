"""Look and feel: CSS, animations and HTML pieces for the Streamlit app. No business logic here."""
import html
import random

e = html.escape


def h(s):
    """Collapse to one line so Markdown never turns indented HTML into a code block."""
    return "".join(line.strip() for line in s.splitlines())


CSS = h("""<style>
@import url('https://fonts.googleapis.com/css2?family=Bungee&family=Nunito+Sans:wght@400;700;800&display=swap');
@property --p{syntax:'<number>';inherits:false;initial-value:0}
:root{--ink:#14111F;--pink:#FF3D8B;--cyan:#19D3F0;--lime:#B6F23A;--vio:#8A5CFF;--sun:#FFD21F}
.stApp{background:#FFF4B8 radial-gradient(rgba(20,17,31,.12) 2.5px,transparent 2.5px) 0 0/26px 26px;font-family:'Nunito Sans',system-ui,sans-serif;color:var(--ink)}
[data-testid="stHeader"]{background:transparent}
#MainMenu,footer,.stAppDeployButton{visibility:hidden}
.block-container{max-width:1100px;padding-top:1.2rem}
[data-testid="stSidebar"]{background:#fff;border-right:4px solid var(--ink)}
.stApp h1,.stApp h2,.stApp h3{font-family:'Bungee','Arial Black',sans-serif;font-weight:400;color:var(--ink)}
.stButton>button{border:3px solid var(--ink);border-radius:12px;font-weight:800;background:#fff;color:var(--ink);box-shadow:4px 4px 0 var(--ink);transition:transform .15s,box-shadow .15s}
.stButton>button:hover{transform:translate(-2px,-2px) rotate(-1deg);box-shadow:6px 6px 0 var(--pink);border-color:var(--ink);color:var(--ink)}
.stButton>button:active{transform:scale(.96)}
.stTextInput input,[data-testid="stNumberInputContainer"]{border:3px solid var(--ink);border-radius:12px;background:#fff;color:var(--ink);font-weight:700}
.stTextInput input:focus{box-shadow:5px 5px 0 var(--vio);border-color:var(--ink)}
[data-baseweb="tab-list"]{gap:.5rem}
[data-baseweb="tab-highlight"],[data-baseweb="tab-border"],[data-testid="stTabs"] [role="tablist"]>div[aria-hidden="true"]{display:none!important}.stButton>button p{white-space:normal;line-height:1.25}
[data-baseweb="tab"],button[role="tab"],[data-testid="stTab"]{border:3px solid var(--ink)!important;border-radius:99px;background:#fff;font-weight:800;padding:.3rem 1.1rem;height:auto}
[data-baseweb="tab"][aria-selected="true"],button[role="tab"][aria-selected="true"],[data-testid="stTab"][aria-selected="true"]{background:var(--vio)!important}[role="tablist"]{border:0!important;box-shadow:none!important}[data-testid="stTab"]::after,[role="tablist"]::after{display:none!important}
[data-baseweb="tab"][aria-selected="true"] p,button[role="tab"][aria-selected="true"] p,[data-testid="stTab"][aria-selected="true"] p,[data-testid="stTab"][aria-selected="true"]{color:#fff!important}
.hero{position:relative;padding:.5rem 0 .2rem}
.hero h1{font-size:clamp(2rem,6vw,3.6rem);line-height:1.08;margin:0;text-shadow:3px 3px 0 var(--pink),6px 6px 0 var(--cyan)}
.hero p{max-width:60ch;font-size:1.1rem;font-weight:700;margin:.8rem 0 0}
.stk{position:absolute;font-size:2.6rem;animation:flt 5s ease-in-out infinite alternate;pointer-events:none}
.s1{right:4%;top:0}.s2{right:18%;top:48%;animation-delay:1s}.s3{right:2%;top:55%;animation-delay:.5s}
@keyframes flt{from{transform:translateY(-8px) rotate(-12deg)}to{transform:translateY(12px) rotate(14deg)}}
.tapewrap{overflow:hidden;padding:.8rem 0 .4rem}
.tape{background:var(--ink);color:var(--sun);border-block:4px solid var(--ink);transform:rotate(-1.2deg);font:400 .95rem 'Bungee',sans-serif;overflow:hidden}
.tk{display:flex;width:max-content;animation:mq 30s linear infinite}
.tk span{white-space:nowrap;padding:.35rem 1.3rem}.tk span::after{content:" \\2726";color:var(--pink)}
@keyframes mq{to{transform:translateX(-50%)}}
.think{display:grid;gap:.5rem;margin:.6rem 0}
.stp{display:flex;gap:.7rem;align-items:center;background:#fff;border:3px solid var(--ink);border-radius:14px;padding:.55rem .9rem;font-weight:800;opacity:.35;animation:pop .4s ease both}
.stp.done{opacity:1;background:var(--lime)}.stp.now{opacity:1;background:var(--sun);animation:pls .5s ease-in-out infinite alternate}
@keyframes pop{from{transform:translateX(-14px)}to{transform:none}}
@keyframes pls{to{transform:scale(1.03) rotate(.5deg)}}
.chips{display:flex;flex-wrap:wrap;gap:.4rem;margin:.4rem 0 1rem}
.chip{background:#fff;border:3px solid var(--ink);border-radius:99px;padding:.15rem .8rem;font-weight:800;font-size:.9rem;animation:fup .5s ease both}
.chip.t{background:var(--cyan)}.chip.w{background:var(--pink)}
.rc{position:relative;background:#fff;border:3px solid var(--ink);border-radius:20px;box-shadow:7px 7px 0 var(--ink);padding:1.1rem 1.2rem;margin:1.2rem 0;animation:fup .7s cubic-bezier(.3,1.4,.5,1) both;transition:transform .2s,box-shadow .2s}
.rc:hover{transform:translate(-3px,-3px);box-shadow:11px 11px 0 var(--ink)}
@keyframes fup{from{opacity:0;transform:translateY(28px) rotate(1.5deg)}to{opacity:1;transform:none}}
.ribbon{position:absolute;top:-14px;left:18px;background:var(--lime);border:3px solid var(--ink);border-radius:99px;padding:.05rem .8rem;font:400 .8rem 'Bungee',sans-serif;animation:wig 1s ease-in-out infinite alternate}
@keyframes wig{from{transform:rotate(-3deg)}to{transform:rotate(3deg) scale(1.05)}}
.top{display:flex;gap:.9rem;align-items:center}
.rank{flex:none;width:2.6rem;height:2.6rem;border-radius:50%;background:var(--sun);border:3px solid var(--ink);display:grid;place-items:center;font:400 1.2rem 'Bungee',sans-serif}
.ttl{flex:1;min-width:0}.ttl h3{margin:0;font-size:1.25rem}
.meta{display:flex;flex-wrap:wrap;gap:.4rem;align-items:center;margin-top:.2rem;font-weight:800}
.pill{background:var(--vio);color:#fff;border-radius:99px;padding:.05rem .7rem;font-size:.82rem}
.stars{color:#E8A400;letter-spacing:1px}
.ring{--p:0;flex:none;width:68px;height:68px;border-radius:50%;background:conic-gradient(var(--pink) calc(var(--p)*1%),#E6E2F5 0);display:grid;place-items:center;animation:fill 1.1s ease both}
@keyframes fill{from{--p:0}}
.ring b{width:50px;height:50px;border-radius:50%;background:#fff;display:grid;place-items:center;font:400 .95rem 'Bungee',sans-serif}
.price{margin:.7rem 0 .4rem}
.tag{display:inline-block;background:var(--sun);border:3px solid var(--ink);padding:.15rem 1rem .15rem .8rem;font:400 1rem 'Bungee',sans-serif;clip-path:polygon(0 0,100% 0,calc(100% - 12px) 50%,100% 100%,0 100%);border-radius:6px 0 0 6px}
.cols{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:1rem;margin-top:.5rem}
.cols h4,.asp h4{margin:0 0 .3rem;font:800 .95rem 'Nunito Sans',sans-serif}
.cols ul{margin:0;padding:0;list-style:none}
.cols li{padding:.18rem 0 .18rem 1.5rem;position:relative;font-size:.95rem}
.good li::before{content:"\\2714";position:absolute;left:0;color:#0B8F6A;font-weight:900}
.bad li::before{content:"\\26A0";position:absolute;left:0;color:#D98200}
.warn{background:var(--pink);border:3px solid var(--ink);border-radius:12px;padding:.5rem .8rem;margin-top:.7rem;font-weight:700;font-size:.9rem}
.asp{margin-top:.9rem}
.arow{display:grid;grid-template-columns:5.5rem 1fr 5.5rem;gap:.5rem;align-items:center;font-size:.85rem;font-weight:800;margin:.15rem 0}
.bar{height:14px;border:3px solid var(--ink);border-radius:8px;overflow:hidden;background:#fff}
.bar i{display:block;height:100%;transform-origin:left;animation:grow .9s cubic-bezier(.3,1.3,.5,1) both}
@keyframes grow{from{transform:scaleX(0)}}
.lk{display:inline-block;margin-top:.8rem;background:var(--ink);color:#fff!important;text-decoration:none;font-weight:800;border-radius:10px;padding:.35rem 1rem}
.empty{text-align:center;padding:2.2rem 1rem;font-weight:800;font-size:1.1rem}
.empty .big{font-size:3.4rem;display:block;animation:flt 3s ease-in-out infinite alternate}
.mic{width:90px;height:90px;border-radius:50%;background:var(--pink);border:4px solid var(--ink);display:grid;place-items:center;font-size:2.4rem;margin:.8rem auto;position:relative}
.mic::before,.mic::after{content:"";position:absolute;inset:-4px;border-radius:50%;border:4px solid var(--pink);animation:ring 1.8s ease-out infinite}
.mic::after{animation-delay:.9s}
@keyframes ring{from{transform:scale(1);opacity:.8}to{transform:scale(1.9);opacity:0}}
.bubble{background:#fff;border:3px solid var(--ink);border-radius:18px 18px 18px 4px;padding:.6rem 1rem;font-weight:700;margin:.6rem 0;animation:fup .5s ease both}
.gbar{display:grid;grid-template-columns:11rem 1fr 3.2rem;gap:.6rem;align-items:center;font-weight:800;margin:.25rem 0}
.sbh{background:var(--pink);border:3px solid var(--ink);border-radius:14px;padding:.5rem .8rem;font:400 1.1rem 'Bungee',sans-serif;box-shadow:4px 4px 0 var(--ink);margin-bottom:.5rem}
.conf{position:fixed;top:40vh;font-size:1.6rem;pointer-events:none;z-index:9999;animation:pop2 1.5s ease-out forwards}
@keyframes pop2{from{opacity:1;transform:translate(0,0) scale(.6)}to{opacity:0;transform:translate(var(--dx),var(--dy)) rotate(260deg) scale(1.3)}}
@media (max-width:640px){.gbar{grid-template-columns:7rem 1fr 3rem}.stk{display:none}}
@media (prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
</style>""")

EXAMPLES = ["my phone cable keeps breaking where it bends", "my back hurts when I sit at my desk",
            "my phone battery dies by evening", "I need a laptop for coding and campus under AED 3000"]
TAPE = ["MY CABLE KEEPS BREAKING \u279c BRAIDED CABLE", "BACK HURTS \u279c ERGONOMIC CHAIR",
        "PHONE DIES \u279c POWER BANK", "EYES HURT AT NIGHT \u279c DESK LAMP", "DORM TOO NOISY \u279c ANC HEADPHONES"]


def hero():
    t = "".join(f"<span>{e(x)}</span>" for x in TAPE * 2)
    return h(f"""<div class="hero"><span class="stk s1">\U0001F6CD\ufe0f</span><span class="stk s2">\U0001F4A1</span><span class="stk s3">\u2B50</span>
<h1>Tell us the problem.<br>We find the thing.</h1>
<p>You don't need to know what it's called. Type it, snap a photo, or just say it.</p></div>
<div class="tapewrap"><div class="tape"><div class="tk">{t}</div></div></div>""")


def think(n, labels=("\U0001F3A4 Listening to you", "\U0001F50E Thinking of things that fix it", "\U0001F4D6 Reading what people say", "\U0001F4AC Writing the reasons")):
    rows = "".join(f'<div class="stp {"done" if i < n else "now" if i == n else ""}">{l}</div>' for i, l in enumerate(labels))
    return h(f'<div class="think">{rows}</div>')


def understood(req, types):
    c = []
    c.append(f'<span class="chip">\U0001F4B0 Budget AED {req.budget_max:.0f}</span>' if req.budget_max else '<span class="chip">\U0001F4B0 No budget given</span>')
    c += [f'<span class="chip w">\u2764 {e(p)}</span>' for p in req.priorities]
    c += [f'<span class="chip t">\U0001F3F7 {e(t)} {s:.0%}</span>' for t, s in types]
    return h(f'<div class="chips">{"".join(c)}</div>')


def stars(r):
    n = max(0, min(5, round(r)))
    return "\u2605" * n + "\u2606" * (5 - n)


def aspects_html(asp):
    rows = []
    for a, d in sorted(asp.items(), key=lambda kv: -kv[1]["score"]):
        pct = round((d["score"] + 1) / 2 * 100)
        col = "var(--lime)" if d["score"] >= .25 else "var(--pink)" if d["score"] <= -.1 else "var(--sun)"
        rows.append(f'<div class="arow"><span>{e(a)}</span><div class="bar"><i style="width:{pct}%;background:{col}"></i></div><span>{d["n"]} mentions</span></div>')
    return "".join(rows)


def card(i, r):
    pct = round(max(0, min(1, r["score"])) * 100)
    ribbon = '<span class="ribbon">BEST FOR YOU</span>' if i == 1 else ""
    good = "".join(f"<li>{e(x)}</li>" for x in r["why"])
    bad = "".join(f"<li>{e(x)}</li>" for x in r["bad"])
    warn = "".join(f'<div class="warn">\U0001F6A9 {e(x)}</div>' for x in r["warn"])
    asp = f'<div class="asp"><h4>What reviewers talk about</h4>{aspects_html(r["aspects"])}</div>' if r["aspects"] else ""
    link = f'<a class="lk" href="{e(r["url"])}" target="_blank" rel="noopener">Open product page \u2197</a>' if str(r["url"]).startswith("http") else ""
    return h(f"""<div class="rc" style="animation-delay:{(i - 1) * 0.15:.2f}s">{ribbon}
<div class="top"><div class="rank">{i}</div><div class="ttl"><h3>{e(r["name"])}</h3>
<div class="meta"><span class="pill">{e(r["type"])}</span><span class="stars">{stars(r["rating"])}</span><span>{r["rating"]:.1f}</span></div></div>
<div class="ring" style="--p:{pct}"><b>{pct}%</b></div></div>
<div class="price"><span class="tag">AED {r["price"]:.0f}</span></div>
<div class="cols"><div class="good"><h4>Why it fits</h4><ul>{good}</ul></div><div class="bad"><h4>Not so good</h4><ul>{bad}</ul></div></div>
{warn}{asp}{link}</div>""")


def gbars(guesses):
    rows = "".join(f'<div class="gbar"><span>{e(t)}</span><div class="bar"><i style="width:{p * 100:.0f}%;background:var(--vio)"></i></div><span>{p:.0%}</span></div>' for t, p in guesses)
    return h(f"<div>{rows}</div>")


def empty(msg, emoji="\U0001F50E"):
    return h(f'<div class="empty"><span class="big">{emoji}</span>{e(msg)}</div>')


def mic():
    return '<div class="mic">\U0001F3A4</div>'


def bubble(text):
    return h(f'<div class="bubble">\U0001F4AC {e(text)}</div>')


def sidebar_title():
    return '<div class="sbh">What matters to you?</div>'


def confetti():
    r = random.Random()
    bits = "".join(f'<span class="conf" style="left:{r.uniform(10, 90):.0f}%;--dx:{r.uniform(-90, 90):.0f}px;--dy:{r.uniform(-170, -40):.0f}px;animation-delay:{r.uniform(0, .3):.2f}s">{x}</span>'
                   for x in ("\u2728", "\U0001F389", "\u2B50", "\U0001F4A1", "\U0001F6CD\ufe0f") * 4)
    return h(bits)
