"""Spec2Need web app.  Run:  streamlit run app.py"""
import streamlit as st
from s2n.pipeline import Spec2Need

st.set_page_config(page_title="Spec2Need", page_icon="🛍️", layout="wide")


@st.cache_resource(show_spinner="Loading catalogue and models...")
def load():
    return Spec2Need()


@st.cache_resource(show_spinner="Loading the photo model (first time downloads it)...")
def load_vision(_app):
    from s2n.vision import VisionIdentifier
    return VisionIdentifier(_app.types, _app.cat.products)


app = load()

st.title("🛍️ Spec2Need")
st.caption("Tell us the problem. We find the thing. Demo data is made up unless you loaded your own catalogue.")

with st.sidebar:
    st.header("What matters to you?")
    st.caption("The What-If sliders. Results re-rank instantly.")
    w = {"price": st.slider("Low price", 0, 10, 3), "quality": st.slider("Star rating", 0, 10, 3),
         "reviews": st.slider("What reviewers say", 0, 10, 4), "match": st.slider("Fits my need", 0, 10, 3)}
    weights = w if sum(w.values()) else None
    budget = st.number_input("Hard budget limit (AED, 0 = none)", 0, 100000, 0, step=50)
    top_k = st.slider("How many results", 1, 6, 3)
    st.caption(f"Text matcher: {app.emb.name}")


def show(out):
    req = out["req"]
    c1, c2 = st.columns(2)
    c1.markdown("**Understood:** " + (f"budget AED {req.budget_max:.0f}" if req.budget_max else "no budget given")
                + (", priorities: " + ", ".join(req.priorities) if req.priorities else "") + f"  _(via {req.source})_")
    c2.markdown("**Product types we think fit:** " + ", ".join(f"{t} ({s:.0%})" for t, s in out["types"]))
    if out["removed"]:
        st.warning("Removed because they break your budget limit: " + ", ".join(out["removed"]))
    if not out["results"]:
        st.info("Nothing in the catalogue fits. Try raising the budget or describing the problem differently.")
        return
    for i, r in enumerate(out["results"], 1):
        with st.container(border=True):
            a, b = st.columns([3, 1])
            a.subheader(f"{i}. {r['name']}")
            a.caption(f"{r['type']}  |  AED {r['price']:.0f}  |  {r['rating']:.1f} stars")
            b.metric("Match score", f"{r['score']:.0%}")
            st.progress(min(max(r["score"], 0.0), 1.0))
            g, n = st.columns(2)
            g.markdown("**Why it fits**\n\n" + "\n".join(f"- {x}" for x in r["why"]))
            n.markdown("**Not so good**\n\n" + "\n".join(f"- {x}" for x in r["bad"]))
            for x in r["warn"]:
                st.warning(x)
            if r["aspects"]:
                with st.expander("What reviewers talk about"):
                    st.bar_chart({k: v["score"] for k, v in r["aspects"].items()})
            if r["url"]:
                st.link_button("Open product page", r["url"])


def say(out):
    if not out["results"]:
        return
    top = out["results"][0]
    text = f"I suggest the {top['name']}, a {top['type']}, for {top['price']:.0f} dirhams. " + top["why"][0]
    if st.session_state.get("speak"):
        from s2n.voice import speak
        mp3 = speak(text)
        st.audio(mp3, format="audio/mp3") if mp3 else st.caption("Spoken answer needs gTTS and internet.")


st.sidebar.checkbox("Read the top answer aloud", key="speak")
t1, t2, t3 = st.tabs(["⌨️ Type it", "📷 Take a photo", "🎤 Speak it"])

with t1:
    ex = st.selectbox("Try an example", ["", "my phone cable keeps breaking where it bends", "my back hurts when I sit at my desk, under AED 700",
                                         "my phone battery dies by evening", "I need a laptop for coding and carrying around campus under AED 3000"])
    q = st.text_input("Or describe your problem", value=ex)
    if q:
        out = app.recommend(q, weights, top_k, budget=budget or None)
        show(out)
        say(out)

with t2:
    st.write("Got an object you can't name, or want more of? Take or upload a photo.")
    img = st.camera_input("Camera") or st.file_uploader("...or upload a photo", type=["jpg", "jpeg", "png"])
    if img:
        try:
            from PIL import Image
            pic = Image.open(img).convert("RGB")
            vis = load_vision(app)
            guesses = vis.identify(pic, k=3)
            st.image(pic, width=240)
            st.markdown("**It looks like:** " + ", ".join(f"{t} ({p:.0%})" for t, p in guesses))
            pick = st.radio("Confirm what it is (the model can be wrong):", [t for t, _ in guesses] + ["something else"], horizontal=True)
            if pick == "something else":
                pick = st.selectbox("Pick the closest type", app.types)
            st.subheader(f"Buy more: {pick}")
            show(app.recommend("", weights, top_k, type_override=pick, budget=budget or None))
            sim = vis.similar_products(pic, 3)
            if sim:
                st.caption("Closest catalogue photos: " + ", ".join(f"{pid} ({s:.2f})" for pid, s in sim))
        except ImportError:
            st.error("Photo mode needs: pip install sentence-transformers torch  (see README, step 7)")

with t3:
    st.write("Say your problem out loud.")
    audio = st.audio_input("Record") if hasattr(st, "audio_input") else st.file_uploader("Upload a voice clip", type=["wav", "mp3", "m4a"])
    if audio:
        try:
            from s2n.voice import transcribe
            heard = transcribe(audio.getvalue())
            heard = st.text_input("We heard (edit if wrong):", value=heard)
            if heard:
                out = app.recommend(heard, weights, top_k, budget=budget or None)
                show(out)
                say(out)
        except ImportError:
            st.error("Voice mode needs: pip install faster-whisper gTTS  (see README, step 8)")
