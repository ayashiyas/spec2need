"""Streamlit screens for the five shopping tools. Logic lives in budget/alternatives/watch/memory/timing."""
import datetime
import pandas as pd
import streamlit as st
from . import alternatives, budget, cart, memory, ui, watch
from .extract import extract_rules

ICON = {"buy": "🟢", "wait": "🟠", "fair": "🔵", "unknown": "⚪"}


def profile():
    if "profile" not in st.session_state:
        st.session_state["profile"] = memory.load()
    return st.session_state["profile"]


def track(r):
    p = profile()
    watch.add(p, r["product_id"], r["price"])
    memory.save(p)
    st.session_state["toast"] = f"Watching price: {r['name']}"


def untrack(pid):
    watch.remove(profile(), pid)
    memory.save(profile())


def bought(r):
    memory.bought(profile(), r, datetime.date.today().isoformat())
    memory.save(profile())
    st.session_state["toast"] = f"Remembered: you own {r['name']}" + ("" if profile()["consent"] else " (this session only)")


def timing_line(r):
    t = r["timing"]
    st.caption(f"{ICON[t['verdict']]} **{t['label']}.** {t['text']}")


def actions(r, ctx):
    """Timing advice + track / own buttons, used under every product."""
    timing_line(r)
    a, b = st.columns(2)
    watched = r["product_id"] in profile()["watch"]
    a.button("Tracking ✓" if watched else "Track price", key=f"trk_{ctx}_{r['product_id']}", disabled=watched,
             on_click=track, args=(r,), use_container_width=True)
    b.button("I own this", key=f"own_{ctx}_{r['product_id']}", on_click=bought, args=(r,), use_container_width=True)


def show_alerts(app):
    for a in watch.alerts(profile(), app.cat.products):
        extra = " Your target price is reached." if a["target_hit"] else ""
        st.success(f"Price drop: {a['name']} was AED {a['was']:.0f}, now AED {a['now']:.0f}.{extra}")


def row(r, ctx, extra=()):
    with st.container(border=True):
        a, b = st.columns([3, 1])
        a.markdown(f"**{r['name']}**  \n{r['type']} · ★ {r['rating']:.1f}")
        b.markdown(f"**AED {r['price']:,.0f}**")
        for line in extra:
            st.write(line)
        actions(r, ctx)
        st.button("Add to cart", key=f"cart_{ctx}_{r['product_id']}", on_click=cart.add, args=(r,))


def setup_tab(app):
    if not app.setups:
        st.info("No data/setups.json yet.")
        return
    text = st.text_input("What do you want to build?", placeholder="I want a gaming setup, my total budget is AED 4,000")
    found = budget.detect(text, app.setups)
    names = list(app.setups)
    c1, c2 = st.columns(2)
    name = c1.selectbox("Setup", names, index=names.index(found) if found else 0)
    typed = extract_rules(text).budget_max
    total = c2.number_input("Total budget (AED)", 50, 100000, int(min(max(typed or 4000, 50), 100000)), step=50)
    if typed and int(typed) != total:
        st.caption(f"Using AED {total:,} from the box.")
    if not st.toggle("Build my setup", key="build_on"):
        return
    out = budget.build(app, name, total, profile())
    if out["owned"]:
        st.info("Skipped, you already own: " + ", ".join(out["owned"]))
    if not out["items"]:
        st.warning("Nothing fits this budget.")
        return
    m1, m2 = st.columns(2)
    m1.metric("Total", f"AED {out['total']:,.0f}")
    m2.metric("Left over", f"AED {out['left']:,.0f}")
    if out["missed"]:
        st.warning("Could not fit: " + ", ".join(out["missed"]))
    if out["unavailable"]:
        st.caption("Not in the catalogue (or does not fit your devices): " + ", ".join(out["unavailable"]))
    for r in out["items"]:
        alt = alternatives.find(app, ref_id=r["product_id"], profile=profile(), limit=1)["items"]
        extra = [f"Cheaper option: {alt[0]['name']} (save AED {alt[0]['saves']:,.0f}). You give up: {', '.join(alt[0]['loses'])}."] if alt else []
        row(r, "set", extra)
    st.button("Add whole setup to cart", type="primary", on_click=lambda items=out["items"]: [cart.add(i) for i in items])


def alternative_tab(app):
    want = st.text_input("What do you want?", placeholder="I want a Dyson Airwrap but my budget is AED 500")
    pick = st.selectbox("...or pick a product from the catalogue", ["(use my words above)"] + list(app.cat.products.name))
    req = extract_rules(want)
    cap = st.number_input("My budget (AED, 0 = any)", 0, 100000, int(min(req.budget_max or 0, 100000)), step=50)
    ref_id = typ = None
    if pick != "(use my words above)":
        ref_id = app.cat.products[app.cat.products.name == pick].product_id.iloc[0]
    elif want.strip():
        guess, score = app.matcher.match(want, k=1)[0]
        if score <= 0:
            st.warning("I do not know that kind of product yet. Pick one from the catalogue.")
            return
        options = [guess] + [t for t in app.types if t != guess]
        typ = st.selectbox("Kind of product (check this)", options, key=f"alt_type_{guess}")
    else:
        return
    out = alternatives.find(app, ref_id=ref_id, type_name=typ, budget=cap or None, profile=profile())
    if not out["ref"]:
        st.warning("No products of this kind.")
        return
    ref = out["ref"]
    feats = f" It has: {', '.join(ref['features'])}." if ref["features"] else ""
    st.info(f"Compared with {ref['name']} (AED {ref['price']:,.0f}), "
            + ("the product you picked." if ref_id else "the top-priced one of this kind in our catalogue, not the brand you named.") + feats)
    if not out["items"]:
        st.warning("No cheaper one of the same kind fits.")
    for r in out["items"]:
        keeps = [f"Keeps: {', '.join(r['keeps'])}"] if r["keeps"] else []
        row(r, "alt", keeps + [f"You give up: {', '.join(r['loses'])}", f"You save AED {r['saves']:,.0f}"])
    if out["other_fixes"]:
        st.markdown("**A different kind of fix (not a like-for-like swap)**")
        for r in out["other_fixes"]:
            row(r, "fix")


def watch_tab(app):
    p = profile()
    if not p["watch"]:
        st.info("No tracked products. Press 'Track price' on any product.")
        return
    prods = app.cat.products
    for pid, w in list(p["watch"].items()):
        hit = prods[prods.product_id == pid]
        if hit.empty:
            continue
        r = app.card(hit.iloc[0].to_dict())
        with st.container(border=True):
            st.markdown(f"**{r['name']}**: AED {r['price']:,.0f} now, AED {w['price_then']:,.0f} when you started")
            target = st.number_input("Alert me at or below (AED, 0 = any drop)", 0.0, 100000.0, float(w.get("target") or 0), key=f"tg_{pid}")
            if (target or None) != w.get("target"):
                w["target"] = target or None
                memory.save(p)
                st.rerun()
            timing_line(r)
            h = app.history[app.history.product_id == pid]
            if len(h) > 1:
                st.line_chart(pd.DataFrame({"AED": h.price_aed.values}, index=h.date), height=180)
            st.button("Stop tracking", key=f"un_{pid}", on_click=untrack, args=(pid,))
    st.caption("Alerts appear here when you open the app. There are no emails or phone pushes.")


def memory_tab(app):
    p = profile()
    consent = st.checkbox("Remember me on this computer", value=p["consent"], disabled=not memory.disk_allowed(),
                          help="Saved in user_data/profile.json. Untick to delete the file.")
    if consent != p["consent"]:
        p["consent"] = consent
        memory.save(p)
    if not consent:
        st.caption("Without permission, everything is forgotten when you close the page.")
    changed = False
    for key, label, options in (("devices", "Devices I have", list(app.devices)),
                                ("owned_types", "Things I already own (setups skip these)", app.types),
                                ("priorities", "What I care about", ["price", "quality", "durability", "portability", "comfort"])):
        val = st.multiselect(label, options, default=[v for v in p[key] if v in options])
        if val != [v for v in p[key] if v in options]:
            p[key], changed = val, True
    if changed:
        memory.save(p)
        st.rerun()
    if p["purchases"]:
        st.markdown("**Purchases**")
        st.dataframe(pd.DataFrame(p["purchases"])[["date", "name", "price"]], hide_index=True, use_container_width=True)
    st.button("Forget everything", on_click=memory.forget, args=(p,))


def section(app):
    st.markdown(ui.section_head("Smart shopping", "Decide", "better", "tools"), unsafe_allow_html=True)
    a, b, c, d = st.tabs(["Build a setup", "Find cheaper", "Price watch", "My memory"])
    with a:
        setup_tab(app)
    with b:
        alternative_tab(app)
    with c:
        watch_tab(app)
    with d:
        memory_tab(app)
