
import os
from openai import OpenAI

def ask(prompt:str, model:str)->str:
    key = os.getenv("OPENAI_API_KEY")
    if not key: raise RuntimeError("Falta OPENAI_API_KEY")
    cli = OpenAI(api_key=key)
    r = cli.chat.completions.create(
        model=model, temperature=0.6,
        messages=[{"role":"system","content":"És o CMO pessoal do utilizador. Responde claro e objetivo em PT-PT."},
                  {"role":"user","content":prompt}]
    )
    return r.choices[0].message.content.strip()
