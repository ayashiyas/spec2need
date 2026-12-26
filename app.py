"""Spec2Need web app.  Run:  streamlit run app.py
Layout lives here, looks live in assets/style.css + s2n/ui.py, text/tags live in s2n/site.py, logic lives in s2n/."""
import time
import streamlit as st
from s2n import cart, site, tools_ui, ui
from s2n.config import DATA
from s2n.pipeline import Spec2Need

st.set_page_config(page_title="Spec2Need", page_icon="▲", layout="wide", initial_sidebar_state="collapsed")
st.markdown(ui.css(), unsafe_allow_html=True)
st.caption("Demo project: review points include sample data and are not all verified buyer reviews.")


@st.cache_resource(show_spinner="Loading catalogue and models...")
def load(stamp):  # stamp changes when a data file changes, so new prices show up
    return Spec2Need()


@st.cache_resource(show_spinner="Loading the photo model (first time downloads it)...")
def load_vision(_app):
    from s2n.vision import VisionIdentifier
    return VisionIdentifier(_app.types, _app.cat.products)


app = load(tuple(p.stat().st_mtime for p in sorted(DATA.glob("*.[cj]s*"))))
prof = tools_ui.profile()
PRESETS = {"Balanced": (3, 3, 4, 3), "Cheapest": (9, 2, 2, 3), "Top rated": (2, 8, 3, 3), "Best reviews": (2, 3, 9, 3), "Best fit": (2, 2, 3, 9)}
KEYS = ("w_price", "w_quality", "w_reviews", "w_match")
for k, v in zip(KEYS, PRESETS["Balanced"]):
    st.session_state.setdefault(k, v)
for k, v in (("q", ""), ("go", False), ("browse", None)):
    st.session_state.setdefault(k, v)


def set_preset(vals):
    for k, v in zip(KEYS, vals):
        st.session_state[k] = v


def set_example(text):
    st.session_state.update(q=text, go=True)


def go():
    st.session_state["go"] = True


def is_new(sig):
    new = st.session_state.get("last_sig") != sig
    st.session_state["last_sig"] = sig
    return new


def thinking():
    ph = st.empty()
    for n in range(4):
        ph.markdown(ui.think(n), unsafe_allow_html=True)
        time.sleep(0.3)
    ph.empty()


def grid(results, ctx):
    for start in range(0, len(results), 3):
        cols = st.columns(3)
        for col, (i, r) in zip(cols, list(enumerate(results, 1))[start:start + 3]):
            with col, st.container(border=True, key=f"card_{ctx}_{r['product_id']}"):
                st.markdown(ui.product_card(i, r), unsafe_allow_html=True)
                st.button("Add to cart", key=f"add_{ctx}_{r['product_id']}", type="primary", on_click=cart.add, args=(r,), use_container_width=True)
                tools_ui.actions(r, ctx)


def show(out, ctx):
    st.markdown(ui.understood(out["req"], out["types"]), unsafe_allow_html=True)
    if out["removed"]:
        st.warning("Removed because they break your budget limit: " + ", ".join(out["removed"]))
    if out.get("unfit"):
        st.info("Hidden because they do not fit your devices: " + ", ".join(out["unfit"]))
    if not out["results"]:
        st.markdown(ui.empty("Nothing fits. Try a higher budget or describe it differently."), unsafe_allow_html=True)
        return
    grid(out["results"], ctx)


def say(out):
    if not out["results"] or not st.session_state.get("speak"):
        return
    top = out["results"][0]
    from s2n.voice import speak
    mp3 = speak(f"I suggest the {top['name']}, a {top['type']}, for {top['price']:.0f} dirhams. " + top["why"][0])
    st.audio(mp3, format="audio/mp3") if mp3 else st.caption("Spoken answers need gTTS and an internet connection.")


# ---------------------------------------------------------------- page
st.markdown(ui.header(cart.count()), unsafe_allow_html=True)
if msg := st.session_state.pop("toast", None):
    st.toast(msg, icon="🛒")
st.markdown(ui.hero(), unsafe_allow_html=True)
tools_ui.show_alerts(app)
st.markdown(ui.how(), unsafe_allow_html=True)
st.markdown(ui.section_head("The recommender", "Tell us", "what you need", "recommender"), unsafe_allow_html=True)

with st.expander("Fine-tune the ranking (What-If)"):
    st.caption("Pick a preset or drag the sliders. Results re-rank instantly.")
    pc = st.columns(len(PRESETS))
    for i, (name, vals) in enumerate(PRESETS.items()):
        pc[i].button(name, key=f"pre{i}", on_click=set_preset, args=(vals,), use_container_width=True)
    s1, s2 = st.columns(2)
    w = {"price": s1.slider("Low price", 0, 10, key="w_price"), "quality": s1.slider("Star rating", 0, 10, key="w_quality"),
         "reviews": s2.slider("What reviewers say", 0, 10, key="w_reviews"), "match": s2.slider("Fits my need", 0, 10, key="w_match")}
    weights = w if sum(w.values()) else None
    b1, b2, b3 = st.columns(3)
    manual_budget = b1.number_input("Hard budget limit (AED, 0 = none)", 0, 100000, 0, step=50)
    top_k = b2.slider("How many results", 1, 6, 3)
    b3.checkbox("Read the top answer aloud", key="speak")
    st.caption(f"Text matcher: {app.emb.name}")

t1, t2, t3 = st.tabs(["Type it", "Take a photo", "Speak it"])

with t1:
    st.text_input("What's the problem?", key="q", placeholder="e.g. my child's school bag hurts her shoulders")
    ec = st.columns(len(site.EXAMPLES))
    for i, ex in enumerate(site.EXAMPLES):
        ec[i].button(ex, key=f"ex{i}", on_click=set_example, args=(ex,), use_container_width=True)
    budget_tag = st.pills("Budget", list(site.BUDGETS), selection_mode="single", key="tag_budget")
    uses = st.pills("Use", list(site.USES), selection_mode="multi", key="tag_use") or []
    styles = st.pills("Style", list(site.STYLES), selection_mode="multi", key="tag_style") or []
    st.button("Find my match", type="primary", on_click=go)
    query = " ".join([st.session_state["q"].strip()] + [site.USES[u] for u in uses] + [site.STYLES[s] for s in styles]).strip()
    budget = site.BUDGETS.get(budget_tag) or manual_budget or None
    if st.session_state["go"] and query:
        new = is_new(("text", query, budget))
        if new:
            thinking()
        out = app.recommend(query, weights, top_k, budget=budget, profile=prof)
        show(out, "text")
        say(out)
    else:
        st.markdown(ui.empty("Describe a problem, pick a few tags, then press Find my match."), unsafe_allow_html=True)

with t2:
    st.write("Got an object you can't name, or want more of? Take or upload a photo.")
    img = st.camera_input("Camera") or st.file_uploader("...or upload a photo", type=["jpg", "jpeg", "png"])
    if img:
        try:
            from PIL import Image
            pic = Image.open(img).convert("RGB")
            guesses = load_vision(app).identify(pic, k=3)
            a, b = st.columns([1, 2])
            a.image(pic, use_container_width=True)
            b.markdown("**It looks like:**")
            b.markdown(ui.gbars(guesses), unsafe_allow_html=True)
            pick = st.radio("Confirm what it is (the model can be wrong):", [t for t, _ in guesses] + ["something else"], horizontal=True)
            if pick == "something else":
                pick = st.selectbox("Pick the closest type", app.types)
            st.subheader(f"Buy more: {pick}")
            show(app.recommend("", weights, top_k, type_override=pick, budget=manual_budget or None, profile=prof), "photo")
            sim = load_vision(app).similar_products(pic, 3)
            if sim:
                st.caption("Closest catalogue photos: " + ", ".join(f"{pid} ({s:.2f})" for pid, s in sim))
        except ImportError:
            st.error("Photo mode needs: pip install sentence-transformers torch  (see README, step 7)")
    else:
        st.markdown(ui.empty("Take or upload a photo to begin."), unsafe_allow_html=True)

with t3:
    st.markdown(ui.mic(), unsafe_allow_html=True)
    audio = st.audio_input("Press and say your problem") if hasattr(st, "audio_input") else st.file_uploader("Upload a voice clip", type=["wav", "mp3", "m4a"])
    if audio:
        try:
            from s2n.voice import transcribe
            heard = transcribe(audio.getvalue())
            st.markdown(ui.bubble(heard or "(nothing heard)"), unsafe_allow_html=True)
            heard = st.text_input("Fix it if we heard wrong:", value=heard)
            if heard:
                if is_new(("voice", heard, manual_budget)):
                    thinking()
                out = app.recommend(heard, weights, top_k, budget=manual_budget or None, profile=prof)
                show(out, "voice")
                say(out)
        except ImportError:
            st.error("Voice mode needs: pip install faster-whisper gTTS  (see README, step 8)")
    else:
        st.caption("Tip: say what is going wrong, not the product name.")

# ---------------------------------------------------------------- smart tools
tools_ui.section(app)

# ---------------------------------------------------------------- cart
st.markdown(ui.section_head("Your picks", "Shopping", "cart", "cart"), unsafe_allow_html=True)
if cart.items():
    for pid, it in list(cart.items().items()):
        c1, c2 = st.columns([6, 1])
        c1.markdown(ui.cart_row(it["name"], it["qty"], it["price"]), unsafe_allow_html=True)
        c2.button("Remove", key=f"rm_{pid}", on_click=cart.remove, args=(pid,), use_container_width=True)
    st.markdown(ui.cart_total(cart.total()), unsafe_allow_html=True)
    k1, k2 = st.columns(2)
    k1.button("Clear cart", on_click=cart.clear, use_container_width=True)
    k2.button("Checkout (demo only)", type="primary", disabled=True, use_container_width=True)
    st.caption("This is a demo cart. Spec2Need helps you choose, then you buy from the store. No payments here.")
else:
    st.markdown(ui.empty("Your cart is empty. Add a match above."), unsafe_allow_html=True)

# ---------------------------------------------------------------- categories
st.markdown(ui.section_head("Browse the catalogue", "Shop by", "category", "categories"), unsafe_allow_html=True)
counts = app.cat.products.product_type.value_counts()
for start in range(0, len(app.types), 4):
    cols = st.columns(4)
    for col, t in zip(cols, app.types[start:start + 4]):
        col.button(f"{t} ({counts.get(t, 0)})", key=f"cat_{t}", on_click=lambda t=t: st.session_state.update(browse=t), use_container_width=True)
if st.session_state["browse"]:
    sel = st.session_state["browse"]
    st.subheader(sel)
    grid(app.recommend("", weights, 6, type_override=sel, profile=prof)["results"], "browse")
    st.button("Close category", on_click=lambda: st.session_state.update(browse=None))

st.markdown(ui.contact(), unsafe_allow_html=True)
st.markdown(ui.footer(), unsafe_allow_html=True)
