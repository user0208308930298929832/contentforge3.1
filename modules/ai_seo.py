
import os, json
from openai import OpenAI

def _client():
    key = os.getenv("OPENAI_API_KEY")
    if not key: raise RuntimeError("Falta OPENAI_API_KEY")
    return OpenAI(api_key=key)

def seo_bundle(topic:str, model:str):
    cli = _client()
    sys = ("És consultor SEO PT-PT. Responde JSON {keywords:[string], meta:string, titles:[string]} com 10 keywords.")
    r = cli.chat.completions.create(
        model=model, temperature=0.5,
        messages=[{"role":"system","content":sys},{"role":"user","content":f"Tópico: {topic}"}],
        response_format={"type":"json_object"}
    )
    return json.loads(r.choices[0].message.content)

def niche_radar(niche:str, model:str):
    cli = _client()
    sys = ("Identifica 5 oportunidades de conteúdo no nicho com alto interesse e baixa competição. "
           "Responde JSON {opportunities:[{topic:string,why:string}]}")
    r = cli.chat.completions.create(
        model=model, temperature=0.6,
        messages=[{"role":"system","content":sys},{"role":"user","content":f"Nicho: {niche}"}],
        response_format={"type":"json_object"}
    )
    import json as _json
    return _json.loads(r.choices[0].message.content)
