
import os
from openai import OpenAI

def _client():
    key = os.getenv("OPENAI_API_KEY")
    if not key: raise RuntimeError("Falta OPENAI_API_KEY")
    return OpenAI(api_key=key)

def suggest_prompt(niche:str, tone:str, style:str, copy:str, model:str)->str:
    cli = _client()
    r = cli.chat.completions.create(
        model=model, temperature=0.6,
        messages=[
            {"role":"system","content":"És diretor de arte. Gera UM prompt de imagem curto e claro (<=180 car.). Responde só o prompt."},
            {"role":"user","content":f"Nicho:{niche}\nTom:{tone}\nEstilo:{style}\nCopy:{copy}"}
        ],
    )
    return r.choices[0].message.content.strip()

def generate_image_b64(prompt:str, size:str="1024x1024")->str:
    cli = _client()
    model = os.getenv("OPENAI_IMAGE_MODEL", "gpt-image-1")
    res = cli.images.generate(model=model, prompt=prompt, size=size)
    return res.data[0].b64_json
