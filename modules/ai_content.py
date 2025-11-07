
import os, json
from typing import Dict, Any, List
from openai import OpenAI

def _client() -> OpenAI:
    key = os.getenv("OPENAI_API_KEY")
    if not key: raise RuntimeError("Falta OPENAI_API_KEY")
    return OpenAI(api_key=key)

def _chat_json(system: str, user: str, model: str) -> Dict[str, Any]:
    cli = _client()
    r = cli.chat.completions.create(
        model=model, temperature=0.7,
        messages=[{"role":"system","content":system},{"role":"user","content":user}],
        response_format={"type":"json_object"}
    )
    txt = r.choices[0].message.content
    try:
        return json.loads(txt)
    except Exception:
        s, e = txt.find("{"), txt.rfind("}")
        if s!=-1 and e!=-1 and e>s:
            return json.loads(txt[s:e+1])
        raise RuntimeError("Resposta não-JSON do modelo.")

def generate_all(niche:str, objective:str, tone:str, lang:str, platforms:List[str], count:int, model:str) -> Dict[str, Any]:
    system = (
        "És um estratega de social media PT-PT. Responde SEMPRE em JSON: "
        "{shorts:[{platform,idea,caption,hashtags[],cta}],carousels:[{title,bullets[]}],blogs:[{title,outline[]}]} "
        "Legenda curta <= 300 caracteres; 15 hashtags relevantes; CTA persuasivo."
    )
    user = (
        f"Nicho: {niche}\nObjetivo: {objective}\nTom: {tone}\nIdioma: {lang}\n"
        f"Plataformas: {', '.join(platforms)}\nQuantidade por plataforma: {count}"
    )
    return _chat_json(system, user, model)

def generate_plan(niche:str, objective:str, tone:str, lang:str, platforms:List[str], model:str) -> Dict[str, Any]:
    system = ("Gera um plano semanal PT-PT. Responde JSON {items:[{day,platform,idea,caption,hashtags[],cta}]}. "
              "Sete entradas: Segunda..Domingo. Legendas curtas.")
    user = f"Nicho: {niche}\nObjetivo: {objective}\nTom: {tone}\nIdioma: {lang}\nPlataformas: {', '.join(platforms)}"
    return _chat_json(system, user, model)

def reuse_text(text:str, platforms:List[str], tone:str, lang:str, model:str) -> Dict[str, Any]:
    system = ("Transforma o texto em posts curtos PT-PT com 15 hashtags. "
              "Responde JSON {items:[{platform,idea,caption,hashtags[],cta}]}")
    user = f"Texto base:\n{text}\nPlataformas: {', '.join(platforms)} • Tom: {tone} • Língua: {lang}"
    return _chat_json(system, user, model)
