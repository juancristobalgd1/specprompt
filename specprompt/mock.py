"""Modo sin red: adivinanza por prefijos conocidos y un 'modelo grande' falso con retardo."""
import time

from .engine import normalize

PHRASES = [
    ("weather in new york city", "En Nueva York ahora: 4 grados, nublado, viento 15 km/h. (respuesta simulada del modelo grande)"),
    ("nvidia stock price", "NVDA simulada: 172,40 USD, +1,8% hoy. (respuesta simulada)"),
    ("translate hola to english", '"Hola" en ingles es "hello". (respuesta simulada)'),
    ("cuantos anos tiene el universo", "El universo tiene unos 13.800 millones de anos. (respuesta simulada)"),
]


class MockGuesser:
    """Confianza que crece con la proporcion del prompt ya escrito."""

    def __call__(self, partial: str) -> dict:
        p = normalize(partial)
        best = None
        for phrase, _ in PHRASES:
            if phrase.startswith(p) and p:
                frac = len(p) / len(phrase)
                if best is None or frac > best[1]:
                    best = (phrase, frac)
        if best is None:
            return {"completion": "", "confidence": 0.0}
        phrase, frac = best
        return {"completion": phrase, "confidence": min(1.0, frac ** 0.5)}


class MockCompleter:
    """Simula 2 s de latencia de LLM para que el ahorro se vea."""

    def __call__(self, prompt: str) -> str:
        time.sleep(2.0)
        for phrase, answer in PHRASES:
            if normalize(prompt) == phrase:
                return answer
        return "(respuesta simulada para: " + prompt + ")"
