"""Demo: simula el tecleo, adivina, precalcula y mide la latencia al enviar."""
import argparse
import os
import sys
import time

from .engine import SpecEngine
from .mock import MockCompleter, MockGuesser


def type_out(text: str, engine: SpecEngine, ms_per_char: int, t0: float):
    partial = ""
    last_shown = None
    for ch in text:
        partial += ch
        time.sleep(ms_per_char / 1000)
        g = engine.on_keystroke(partial)
        if g and g['completion'] != last_shown:
            print(f"  t={time.monotonic()-t0:5.2f}s  letra '{ch}' -> adivinanza '{g['completion']}' "
                  f"(conf {g['confidence']:.2f}) -> lanzando modelo grande en background")
            last_shown = g['completion']
    return partial



def main():
    ap = argparse.ArgumentParser(description="specprompt: ejecucion especulativa de prompts")
    ap.add_argument("prompt", nargs="?", default="weather in new york city")
    ap.add_argument("--mock", action="store_true", help="correr sin clave ni red")
    args = ap.parse_args()
    T0 = time.monotonic()

    if args.mock:
        guesser, completer = MockGuesser(), MockCompleter()
    else:
        from .guesser import ApiGuesser
        from .config import BIG_MODEL
        from openai import OpenAI
        from .config import API_KEY, BASE_URL
        client = OpenAI(base_url=BASE_URL, api_key=API_KEY or "sk-no-key")
        guesser = ApiGuesser()

        def completer(prompt: str) -> str:
            r = client.chat.completions.create(
                model=BIG_MODEL,
                messages=[{"role": "user", "content": prompt}],
            )
            return r.choices[0].message.content or ""

    engine = SpecEngine(guesser, completer)
    wpm = int(os.environ.get("SPECPROMPT_WPM", "600"))
    ms_per_char = max(10, int(60000 / (wpm * 5)))  # ~5 caracteres por palabra

    print(f"escribiendo: '{args.prompt}' ({ms_per_char} ms/letra)")
    typed = type_out(args.prompt, engine, ms_per_char, T0)

    print(f"  t={time.monotonic()-T0:5.2f}s  [ENVIAR]")
    answer, m = engine.on_send(typed)
    mode = {"hit": "especulativa, respuesta YA lista", "hit-late": "especulativa, esperando al grande",
            "miss": "sin adivinanza, llamada normal"}[m["mode"]]
    print(f"  respuesta en {m['latency_s']}s ({mode})")
    print(f"\n{answer}\n")
    print("sesion:", engine.session_stats())


if __name__ == "__main__":
    main()
