
import streamlit as st

def header(credits:int, user_name:str):
    c1,c2 = st.columns([0.8,0.2])
    with c1:
        st.markdown(
            "<div style='display:flex;gap:10px;align-items:center'>"
            "<img src='app://assets/logo.svg' height='28'/>"
            "<div style='font-weight:700;font-size:18px'> ContentForge 4.0 — Ultimate Value</div>"
            "</div>", unsafe_allow_html=True)
    with c2:
        st.markdown(f"<div style='text-align:right'>Utilizador: <b>{user_name}</b><br/>Créditos: <b>{credits}</b></div>", unsafe_allow_html=True)

def card(title:str, body_html:str=""):
    st.markdown(f"<div style='background:#fff;border:1px solid #E5E7EB;border-radius:18px;padding:16px;margin:6px 0'><div style='font-weight:600;margin-bottom:6px'>{title}</div>{body_html}</div>", unsafe_allow_html=True)

def badge(text:str):
    return f"<span style='background:#E6F0FF;border:1px solid #cfe0ff;border-radius:10px;padding:2px 8px;margin:2px;display:inline-block'>{text}</span>"
