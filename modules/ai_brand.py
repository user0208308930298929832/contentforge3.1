
import os, json
from typing import Dict, Any, List
from openai import OpenAI

def _client():
    key = os.getenv("OPENAI_API_KEY")
    if not key: raise RuntimeError("Falta OPENAI_API_KEY")
    return OpenAI(api_key=key)

def _chat_json(system, user, model):
    cli = _client()
    r = cli.chat.completions.create(
        model=model, temperature=0.4,
        messages=[{"role":"system","content":system},{"role":"user","content":user}],
        response_format={"type":"json_object"}
    )
    return json.loads(r.choices[0].message.content)

def brand_voice_dna(samples:List[Dict[str,Any]], model:str)->Dict[str,Any]:
    sys = ("És um analista de copy. Extrai o DNA de voz (tom, ritmo, emoção, vocabulário, frases típicas). "
           "Responde JSON {tone:string, rhythm:string, emotion:string, vocabulary:[string], phrases:[string]}")
    joined = "\n\n".join([f"- {s.get('caption','')}" for s in samples[:3]])
    usr = f"Legenda(s) para analisar:\n{joined}"
    return _chat_json(sys, usr, model)

def virality_score(item:Dict[str,Any], model:str)->Dict[str,Any]:
    sys = ("Calcula score de viralidade (0-100) para um post PT-PT com base em título, emoção, clareza, CTA e hashtags. "
           "Devolve JSON {score:int, reasons:[string], improvements:[string]}")
    text = f"IDEIA: {item.get('idea','')}\nCAPTION: {item.get('caption','')}\nHASHTAGS: {' '.join(item.get('hashtags',[]))}\nCTA: {item.get('cta','')}"
    return _chat_json(sys, text, model)
