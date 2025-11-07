
import os, json, base64
from datetime import date
from typing import Dict, Any

import streamlit as st
from modules.ui_theme import header, card, badge
from modules.ai_content import generate_all, generate_plan, reuse_text
from modules.ai_image import suggest_prompt, generate_image_b64
from modules.ai_brand import brand_voice_dna, virality_score
from modules.ai_seo import seo_bundle, niche_radar
from modules.ai_performance import simulate
from modules.exporter import export_csv_bytes, export_txt_bytes, export_pdf_bytes
from modules.assistant import ask

st.set_page_config(page_title="ContentForge 4.0 — Ultimate Value", layout="wide")
MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

# Session
if "user" not in st.session_state: st.session_state.user = None
if "credits" not in st.session_state: st.session_state.credits = 20
if "credit_day" not in st.session_state: st.session_state.credit_day = str(date.today())
if "contents" not in st.session_state: st.session_state.contents = None
if "plan" not in st.session_state: st.session_state.plan = []
if "seo" not in st.session_state: st.session_state.seo = None
if "visuals" not in st.session_state: st.session_state.visuals = []
if "voice_dna" not in st.session_state: st.session_state.voice_dna = None
if "virality" not in st.session_state: st.session_state.virality = []

if st.session_state.credit_day != str(date.today()):
    st.session_state.credits = 20
    st.session_state.credit_day = str(date.today())

def need_credits(cost:int)->bool:
    if st.session_state.credits < cost:
        st.error("Sem créditos suficientes.")
        return False
    st.session_state.credits -= cost
    return True

def login_screen():
    st.image("assets/logo.svg", width=220)
    st.markdown("#### O teu estúdio inteligente de conteúdo — Gera, planeia e otimiza o que vende.")
    email = st.text_input("Email (sessão local)")
    name = st.text_input("Nome / Marca")
    if st.button("Entrar"):
        if not email or "@" not in email:
            st.error("Introduz um email válido."); return
        st.session_state.user = {"email":email.strip().lower(),"name":name or "Utilizador"}
        st.experimental_rerun()

if not st.session_state.user:
    login_screen(); st.stop()

# Header
header(st.session_state.credits, st.session_state.user["name"])
st.caption(f"Modelo: **{MODEL}** • Sessão local (sem base de dados) • Powered by OpenAI")

# Sidebar
with st.sidebar:
    st.markdown("### Parâmetros")
    niche = st.text_input("Nicho/Tema", "moda")
    objective = st.selectbox("Objetivo", ["vender","atrair","educar","inspirar"], index=0)
    tone = st.selectbox("Tom", ["neutro","motivacional","formal","casual","inspirador","técnico"], index=1)
    lang = st.selectbox("Idioma", ["pt-PT","en","es"], index=0)
    platforms = st.multiselect("Plataformas", ["instagram","tiktok","linkedin","blog","newsletter"], default=["instagram","tiktok"])
    count = st.slider("Nº ideias por plataforma", 1, 10, 3)
    st.markdown("---")
    style = st.selectbox("Estilo visual de marca", ["minimal clean","luxury","modern tech","playful","fitness gritty"], index=0)
    st.markdown("---")
    if st.button("Sair da sessão"):
        for k in list(st.session_state.keys()):
            if k not in ("credit_day",):
                st.session_state.pop(k, None)
        st.experimental_rerun()

# Tabs
t1, t2, t3, t4, t5, t6 = st.tabs(["🧠 Conteúdo", "🎨 Imagem", "🔍 SEO & Nicho", "📈 Performance", "🤖 Assistente", "📤 Exportar"])

with t1:
    st.markdown("### Geração de Conteúdo")
    c1, c2, c3, c4, c5 = st.columns(5)
    with c1: gen_click = st.button("Gerar conteúdo (–1)")
    with c2: reuse_click = st.button("Reaproveitar texto (–1)")
    with c3: plan_click = st.button("Plano semanal (–1)")
    with c4: dna_click = st.button("Brand Voice DNA (–1)")
    with c5: clear_click = st.button("Limpar")

    if gen_click and need_credits(1):
        with st.spinner("A gerar conteúdos..."):
            st.session_state.contents = generate_all(niche, objective, tone, lang, platforms, count, MODEL)
            scores = []
            for s in st.session_state.contents.get("shorts", [])[:3]:
                scores.append(virality_score(s, MODEL))
            st.session_state.virality = scores
        st.success("Conteúdo gerado.")

    txt = st.text_area("Cola um texto para reaproveitar", height=120)
    if reuse_click and need_credits(1):
        if txt.strip():
            res = reuse_text(txt, platforms, tone, lang, MODEL)
            base = st.session_state.contents or {"shorts":[], "carousels":[], "blogs":[]}
            base["shorts"] += res.get("items", [])
            st.session_state.contents = base
            st.success("Adicionado aos shorts.")
        else:
            st.warning("Cola algum texto primeiro.")

    if plan_click and need_credits(1):
        st.session_state.plan = generate_plan(niche, objective, tone, lang, platforms, MODEL).get("items", [])
        st.success("Plano semanal pronto.")

    if dna_click and need_credits(1):
        samples = (st.session_state.contents or {}).get("shorts", [])[:3]
        if samples:
            st.session_state.voice_dna = brand_voice_dna(samples, MODEL)
            st.success("DNA de voz gerado.")
        else:
            st.warning("Gera conteúdo primeiro para podermos analisar a tua voz de marca.")

    if clear_click:
        st.session_state.contents = None; st.session_state.plan = []; st.session_state.voice_dna = None; st.session_state.virality = []

    if st.session_state.contents:
        st.markdown("#### Shorts (Reels/TikTok/LinkedIn)")
        for i, s in enumerate(st.session_state.contents.get("shorts", [])[:200]):
            hashtags_html = " ".join([badge('#'+h) for h in s.get("hashtags", [])])
            html = (
                f"<b>{i+1}. [{s.get('platform','').upper()}]</b> — {s.get('idea','')}<br>"
                f"<span style='color:#475569'>{s.get('caption','')}</span><br>"
                f"<div style='margin:.3rem 0'>{hashtags_html}</div>"
                f"<span><b>CTA:</b> {s.get('cta','')}</span>"
            )
            card("Post", html)

        st.markdown("#### Carrosséis (IG)")
        for c in st.session_state.contents.get("carousels", []):
            bullets = "".join([f"<li>{b}</li>" for b in c.get("bullets", [])])
            card(c.get("title",""), f"<ul>{bullets}</ul>")

        st.markdown("#### Blogs")
        for b in st.session_state.contents.get("blogs", []):
            outline = "".join([f"<li>{o}</li>" for o in b.get("outline", [])])
            card(b.get("title",""), f"<ul>{outline}</ul>")

    if st.session_state.plan:
        st.markdown("### Plano semanal")
        for it in st.session_state.plan:
            tags = " ".join([badge('#'+h) for h in it.get("hashtags", [])])
            body = f"<i>{it.get('day','')}</i> — <b>{it.get('platform','').upper()}</b><br>{it.get('idea','')}<br>{tags}<br><b>CTA:</b> {it.get('cta','')}"
            card("Publicação", body)

    if st.session_state.voice_dna:
        dna = st.session_state.voice_dna
        body = "<br>".join([
            f"<b>Tom:</b> {dna.get('tone','')}",
            f"<b>Ritmo:</b> {dna.get('rhythm','')}",
            f"<b>Emoção:</b> {dna.get('emotion','')}",
            "<b>Vocabulário:</b> " + ", ".join(dna.get("vocabulary", [])),
            "<b>Frases:</b> " + "; ".join(dna.get("phrases", [])),
        ])
        card("Brand Voice DNA", body)

    if st.session_state.virality:
        st.markdown("### AI Virality Engine")
        for i, v in enumerate(st.session_state.virality, 1):
            body = f"<b>Score:</b> {v.get('score',0)} / 100<br>" +                    "<b>Razões:</b><ul>" + "".join([f"<li>{r}</li>" for r in v.get('reasons',[])]) + "</ul>" +                    "<b>Melhorias:</b><ul>" + "".join([f"<li>{r}</li>" for r in v.get('improvements',[])]) + "</ul>"
            card(f"Post #{i}", body)

with t2:
    st.markdown("### Imagem IA")
    copy = st.text_area("Copy base (para sugerir prompt)", height=100)
    c1,c2,c3 = st.columns([0.4,0.35,0.25])
    with c1: suggest = st.button("Sugerir prompt (–1)")
    with c2: gen = st.button("Gerar imagem (–2)")
    with c3: size = st.selectbox("Tamanho", ["1024x1024","1024x576","576x1024"], index=0)

    if suggest and need_credits(1):
        st.session_state.last_prompt = suggest_prompt(niche, tone, style, copy, MODEL)
        st.success("Prompt sugerido.")
    st.text_input("Prompt final", value=st.session_state.get("last_prompt",""), key="prompt_final")

    if gen and need_credits(2):
        pr = st.session_state.get("prompt_final","").strip()
        if not pr: st.warning("Gera ou escreve um prompt primeiro.")
        else:
            b64 = generate_image_b64(pr, size=size)
            st.session_state.visuals.append(b64)
            st.success("Imagem gerada.")

    if st.session_state.visuals:
        st.markdown("#### Resultados")
        for idx, b64 in enumerate(st.session_state.visuals[-6:][::-1], 1):
            st.image(base64.b64decode(b64), caption=f"Imagem IA #{idx}")
        st.download_button("Descarregar última (PNG)",
                           base64.b64decode(st.session_state.visuals[-1]),
                           file_name="contentforge_image.png", mime="image/png")

with t3:
    st.markdown("### SEO & Nicho")
    topic = st.text_input("Tópico/chave", niche)
    c1,c2 = st.columns(2)
    with c1:
        if st.button("Gerar SEO (–1)") and need_credits(1):
            st.session_state.seo = seo_bundle(topic, MODEL)
            st.success("SEO pronto.")
    with c2:
        if st.button("Nicho Radar (–1)") and need_credits(1):
            st.session_state.radar = niche_radar(niche, MODEL)
            st.success("Radar pronto.")

    if st.session_state.get("seo"):
        seo = st.session_state.seo
        tags = " ".join([badge('#'+k) for k in seo.get("keywords", [])])
        card("Keywords", f"<div>{tags}</div>")
        card("Meta", f"<div style='color:#475569'>{seo.get('meta','')}</div>")
        card("Títulos", "<ul>"+ "".join([f"<li>{t}</li>" for t in seo.get("titles", [])]) + "</ul>")

    if st.session_state.get("radar"):
        ops = st.session_state.radar.get("opportunities", [])
        body = "<ul>" + "".join([f"<li><b>{o.get('topic')}</b> — {o.get('why')}</li>" for o in ops]) + "</ul>"
        card("Oportunidades de Conteúdo", body)

with t4:
    st.markdown("### Performance (simulação)")
    shorts_n = len((st.session_state.contents or {}).get("shorts", []))
    imgs_n = len(st.session_state.visuals)
    weekly = max(1, len(st.session_state.plan) or 3)
    perf = simulate(shorts_n, imgs_n, weekly)
    body = (f"<b>Engajamento estimado:</b> +{perf['engagement_pct']}%<br>"
            f"<b>CTR previsto:</b> {perf['ctr_pct']}%<br>"
            f"<b>Alcance mensal estimado:</b> {perf['reach']:,}".replace(",", "."))
    card("Impacto IA", body)

with t5:
    st.markdown("### Assistente de Marca (IA)")
    q = st.text_input("Pergunta/ordem")
    if st.button("Perguntar (–1)") and need_credits(1):
        if q.strip():
            st.session_state.assistant_ans = ask(q, MODEL)
            st.success("Feito.")
    if st.session_state.get("assistant_ans"):
        card("Resposta", f"<div style='color:#111827'>{st.session_state.assistant_ans}</div>")

with t6:
    st.markdown("### Exportar")
    if not st.session_state.contents:
        st.info("Gera algum conteúdo para poderes exportar.")
    else:
        colA,colB,colC = st.columns(3)
        with colA:
            st.download_button("Exportar CSV", export_csv_bytes(st.session_state.contents),
                               file_name="contentforge_export.csv", mime="text/csv")
        with colB:
            st.download_button("Exportar TXT/MD", export_txt_bytes(st.session_state.contents),
                               file_name="contentforge_export.txt", mime="text/plain")
        with colC:
            st.download_button("Exportar PDF", export_pdf_bytes(st.session_state.contents, "ContentForge 4.0 Report"),
                               file_name="contentforge_report.pdf", mime="application/pdf")

st.markdown("<hr/>", unsafe_allow_html=True)
st.caption("© 2025 ContentForge — Ultimate Value • Streamlit-only • Sessão local (sem BD).")
