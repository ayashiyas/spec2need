"""Tiny demo cart kept in Streamlit session state. No payments: checkout is out of scope."""
import streamlit as st


def _cart():
    return st.session_state.setdefault("cart", {})


def add(r):
    c = _cart()
    if r["product_id"] in c:
        c[r["product_id"]]["qty"] += 1
    else:
        c[r["product_id"]] = {"name": r["name"], "price": r["price"], "qty": 1}
    st.session_state["toast"] = f"Added to cart: {r['name']}"


def remove(pid):
    _cart().pop(pid, None)


def clear():
    _cart().clear()


def items():
    return _cart()


def count():
    return sum(i["qty"] for i in _cart().values())


def total():
    return sum(i["qty"] * i["price"] for i in _cart().values())
