"""Motor especulativo: adivina el prompt mientras se escribe y precalcula la respuesta."""
import re
import time
from concurrent.futures import ThreadPoolExecutor, Future
from typing import Callable, Optional

from .config import THRESHOLD


def normalize(s: str) -> str:
    s = s.strip().lower().rstrip(".,!?¿¡ ")
    return re.sub(r"\s+", " ", s)


class SpecEngine:
    """guess(partial) -> {completion, confidence}; completer(prompt) -> respuesta."""

    def __init__(
        self,
        guesser: Callable[[str], dict],
        completer: Callable[[str], str],
        threshold: float = THRESHOLD,
    ):
        self.guesser = guesser
        self.completer = completer
        self.threshold = threshold
        self.pool = ThreadPoolExecutor(max_workers=1)
        self.pending: Optional[Future] = None
        self.pending_guess: Optional[str] = None
        self.guesses_fired = 0
        self.misses = 0

    def on_keystroke(self, partial: str) -> Optional[dict]:
        """Se llama con lo escrito hasta ahora. Devuelve la adivinanza si disparó el precalculo."""
        g = self.guesser(partial)
        completion = normalize(g.get("completion", ""))
        if not completion or g["confidence"] < self.threshold:
            return None
        if self.pending is not None and completion == self.pending_guess:
            return g  # mismo prompt, ya en marcha
        if self.pending is not None and not self.pending.done():
            self.misses += 1  # el intento anterior se desperdicia
        self.pending_guess = completion
        self.pending = self.pool.submit(self.completer, g["completion"])
        self.guesses_fired += 1
        return g

    def on_send(self, typed: str) -> tuple[str, dict]:
        """El usuario pulso enviar. Devuelve (respuesta, metricas)."""
        t0 = time.perf_counter()
        typed_n = normalize(typed)
        if self.pending is not None and typed_n == self.pending_guess:
            ready_before_send = self.pending.done()
            answer = self.pending.result()
            latency = time.perf_counter() - t0
            return answer, {
                "mode": "hit" if ready_before_send else "hit-late",
                "latency_s": round(latency, 4),
                "guess": self.pending_guess,
            }
        if self.pending is not None:
            self.misses += 1
        answer = self.completer(typed)
        return answer, {
            "mode": "miss",
            "latency_s": round(time.perf_counter() - t0, 4),
            "guess": self.pending_guess,
        }

    def session_stats(self) -> dict:
        hits = max(self.guesses_fired - self.misses, 0)
        rate = hits / self.guesses_fired if self.guesses_fired else 0.0
        return {
            "adivinanzas_lanzadas": self.guesses_fired,
            "aciertos": hits,
            "intentos_desperdiciados": self.misses,
            "tasa_acierto": round(rate, 2),
        }
