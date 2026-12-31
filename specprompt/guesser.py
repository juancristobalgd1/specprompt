"""El adivino: un modelo pequeño que completa el prompt a medias y da su confianza."""
import json
import re

from openai import OpenAI

from .config import API_KEY, BASE_URL, SMALL_MODEL

GUESS_SYSTEM = (
    "Eres un predictor de prompts. Te doy lo que el usuario lleva escrito hasta ahora, "
    "sin enviar. Completa el mensaje tal como lo terminaria el y da tu confianza de 0 a 1 "
    "en que esa es la frase completa final. Responde SOLO JSON valido: "
    '{"completion": "<mensaje completo, lo escrito + lo que falta>", "confidence": 0.0}'
)


class ApiGuesser:
    def __init__(self, model: str = SMALL_MODEL):
        self.model = model
        self.client = OpenAI(base_url=BASE_URL, api_key=API_KEY or "sk-no-key")

    def __call__(self, partial: str) -> dict:
        r = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": GUESS_SYSTEM},
                {"role": "user", "content": partial},
            ],
            temperature=0.0,
            max_tokens=200,
        )
        text = r.choices[0].message.content or ""
        return parse_guess(text)


def parse_guess(text: str) -> dict:
    try:
        d = json.loads(text)
    except json.JSONDecodeError:
        m = re.search(r"\{.*\}", text, re.S)
        if not m:
            return {"completion": "", "confidence": 0.0}
        try:
            d = json.loads(m.group(0))
        except json.JSONDecodeError:
            return {"completion": "", "confidence": 0.0}
    try:
        conf = max(0.0, min(1.0, float(d.get("confidence", 0.0))))
    except (TypeError, ValueError):
        conf = 0.0
    return {"completion": str(d.get("completion", "")), "confidence": conf}
