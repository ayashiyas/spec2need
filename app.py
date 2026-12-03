"""Spec2Need web app.  Run:  streamlit run app.py"""
import time
import streamlit as st
from s2n import ui
from s2n.pipeline import Spec2Need

st.set_page_config(page_title="Spec2Need", page_icon="🛍️", layout="wide")
st.markdown(ui.CSS, unsafe_allow_html=True)


@st.cache_resource(show_spinner="Loading catalogue and models...")
def load():
    return Spec2Need()


@st.cache_resource(show_spinner="Loading the photo model (first time downloads it)...")
def load_vision(_app):
    from s2n.vision import VisionIdentifier
    return VisionIdentifier(_app.types, _app.cat.products)


app = load()
PRESETS = {"Balanced": (3, 3, 4, 3), "Cheapest": (9, 2, 2, 3), "Top rated": (2, 8, 3, 3),
           "Best reviews": (2, 3, 9, 3), "Best fit": (2, 2, 3, 9)}
KEYS = ("w_price", "w_quality", "w_reviews", "w_match")
for k, v in zip(KEYS, PRESETS["Balanced"]):
    st.session_state.setdefault(k, v)
st.session_state.setdefault("q", "")


def set_preset(vals):
    for k, v in zip(KEYS, vals):
        st.session_state[k] = v


def set_q(text):
    st.session_state["q"] = text


with st.sidebar:
    st.markdown(ui.sidebar_title(), unsafe_allow_html=True)
    st.caption("Presets, or drag the sliders. Results re-rank instantly (the What-If feature).")
    cols = st.columns(2)
    for i, (name, vals) in enumerate(PRESETS.items()):
        cols[i % 2].button(name, key=f"pre{i}", on_click=set_preset, args=(vals,), use_container_width=True)
    w = {"price": st.slider("💰 Low price", 0, 10, key="w_price"), "quality": st.slider("⭐ Star rating", 0, 10, key="w_quality"),
         "reviews": st.slider("💬 What reviewers say", 0, 10, key="w_reviews"), "match": st.slider("🎯 Fits my need", 0, 10, key="w_match")}
    weights = w if sum(w.values()) else None
    budget = st.number_input("🔒 Hard budget limit (AED, 0 = none)", 0, 100000, 0, step=50)
    top_k = st.slider("How many results", 1, 6, 3)
    st.checkbox("🔊 Read the top answer aloud", key="speak")
    st.caption(f"Text matcher: {app.emb.name}")

st.markdown(ui.hero(), unsafe_allow_html=True)


def is_new(sig):
    new = st.session_state.get("last_sig") != sig
    st.session_state["last_sig"] = sig
    return new


def thinking():
    ph = st.empty()
    for n in range(4):
        ph.markdown(ui.think(n), unsafe_allow_html=True)
        time.sleep(0.35)
    ph.markdown(ui.think(4), unsafe_allow_html=True)
    time.sleep(0.25)
    ph.empty()


def show(out, new=False):
    st.markdown(ui.understood(out["req"], out["types"]), unsafe_allow_html=True)
    if out["removed"]:
        st.warning("Removed because they break your budget limit: " + ", ".join(out["removed"]))
    if not out["results"]:
        st.markdown(ui.empty("Nothing in the catalogue fits. Try a higher budget, or describe the problem differently.", "🤷"), unsafe_allow_html=True)
        return
    if new:
        st.toast(f"Found {len(out['results'])} matches", icon="🎉")
        st.markdown(ui.confetti(), unsafe_allow_html=True)
    for i, r in enumerate(out["results"], 1):
        st.markdown(ui.card(i, r), unsafe_allow_html=True)


def say(out):
    if not out["results"] or not st.session_state.get("speak"):
        return
    top = out["results"][0]
    from s2n.voice import speak
    mp3 = speak(f"I suggest the {top['name']}, a {top['type']}, for {top['price']:.0f} dirhams. " + top["why"][0])
    st.audio(mp3, format="audio/mp3") if mp3 else st.caption("Spoken answers need gTTS and an internet connection.")


t1, t2, t3 = st.tabs(["⌨️ Type it", "📷 Take a photo", "🎤 Speak it"])

with t1:
    st.write("Try one:")
    ec = st.columns(len(ui.EXAMPLES))
    for i, ex in enumerate(ui.EXAMPLES):
        ec[i].button(ex, key=f"ex{i}", on_click=set_q, args=(ex,), use_container_width=True)
    q = st.text_input("Or describe your problem", key="q", placeholder="e.g. my child's school bag hurts her shoulders")
    if q.strip():
        new = is_new(("text", q, budget))
        if new:
            thinking()
        out = app.recommend(q, weights, top_k, budget=budget or None)
        show(out, new)
        say(out)
    else:
        st.markdown(ui.empty("Describe a problem above, or tap an example."), unsafe_allow_html=True)

with t2:
    st.write("Got an object you can't name, or want more of? Take or upload a photo.")
    img = st.camera_input("Camera") or st.file_uploader("...or upload a photo", type=["jpg", "jpeg", "png"])
    if img:
        try:
            from PIL import Image
            pic = Image.open(img).convert("RGB")
            vis = load_vision(app)
            guesses = vis.identify(pic, k=3)
            a, b = st.columns([1, 2])
            a.image(pic, use_container_width=True)
            b.markdown("**It looks like:**")
            b.markdown(ui.gbars(guesses), unsafe_allow_html=True)
            pick = st.radio("Confirm what it is (the model can be wrong):", [t for t, _ in guesses] + ["something else"], horizontal=True)
            if pick == "something else":
                pick = st.selectbox("Pick the closest type", app.types)
            st.subheader(f"Buy more: {pick}")
            show(app.recommend("", weights, top_k, type_override=pick, budget=budget or None), is_new(("photo", pick)))
            sim = vis.similar_products(pic, 3)
            if sim:
                st.caption("Closest catalogue photos: " + ", ".join(f"{pid} ({s:.2f})" for pid, s in sim))
        except ImportError:
            st.error("Photo mode needs: pip install sentence-transformers torch  (see README, step 7)")
    else:
        st.markdown(ui.empty("Take or upload a photo to begin.", "📷"), unsafe_allow_html=True)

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
                new = is_new(("voice", heard, budget))
                if new:
                    thinking()
                out = app.recommend(heard, weights, top_k, budget=budget or None)
                show(out, new)
                say(out)
        except ImportError:
            st.error("Voice mode needs: pip install faster-whisper gTTS  (see README, step 8)")
    else:
        st.caption("Tip: speak clearly and say what is going wrong, not the product name.")
