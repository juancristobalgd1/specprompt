# specprompt

Prototipo del truco del vídeo de Karsten Palmer ("tengo 17 años y hice que la IA respondiera al instante"): **ejecución especulativa de prompts**.

## La idea

1. Mientras el usuario escribe, un modelo pequeño (SLM) adivina cómo va a terminar el prompt y su confianza (0-1).
2. Cuando la confianza cruza un umbral, el motor lanza el modelo grande (LLM) **en segundo plano** con el prompt adivinado.
3. Si el usuario pulsa enviar y lo escrito coincide con lo adivinado, la respuesta ya está calculada: latencia percibida ~milisegundos.
4. Si no coincide, se cae a una llamada normal (y los tokens del intento especulativo se pierden).

Corresponde a las pizarras del vídeo: SEND (el input), MODEL (slm en el móvil + llm), GUESS (curva de confianza mientras escribes), y el "6 ms" es la latencia que queda *después* de enviar, no la del modelo.

Aviso honesto: el vídeo es una tesis en pizarra, sin demo ni benchmark. Este repo es la prueba de concepto jugable, no una réplica de su sistema.

## Requisitos

- Python 3.10+
- Un endpoint compatible con la API de OpenAI: OpenRouter (`OPENROUTER_API_KEY`), o un `llama-server` local en el Mac (`SPECPROMPT_BASE_URL=http://localhost:8080/v1`), u Ollama (`http://localhost:11434/v1`).

## Probar sin ninguna clave (mock)

```bash
pip install -r requirements.txt
python -m specprompt.demo --mock
```

Simula tecleo letra a letra sobre frases conocidas, lanza el "modelo grande" falso (con retardo simulado) y te enseña la línea de tiempo: cuándo adivinó, cuándo lanzó el grande, y la latencia real al pulsar enviar (0.00x s si acertó).

## Ejemplo

Salida de la demo en modo mock con `SPECPROMPT_WPM=50` (tecleo lento, como una persona):

![Salida de la demo de specprompt](docs/demo.png)

La clave esta en la linea verde: el adivino cruzo el umbral a mitad del tecleo, el modelo grande corrio en background y al pulsar ENVIAR la respuesta ya estaba lista. Si el adivino falla, la demo te lo dice (`miss`) y paga la llamada normal.

## Probar con modelos de verdad

```bash
export OPENROUTER_API_KEY=sk-...
export SPECPROMPT_SMALL_MODEL=qwen/qwen3-0.6b   # el adivino
export SPECPROMPT_BIG_MODEL=qwen/qwen4-35b-a3b  # el que responde
python -m specprompt.demo "weather in new york city"
```

O contra llama.cpp en local:

```bash
export SPECPROMPT_BASE_URL=http://localhost:8080/v1
export SPECPROMPT_SMALL_MODEL=local-small
export SPECPROMPT_BIG_MODEL=local-big
python -m specprompt.demo
```

Variables: `SPECPROMPT_THRESHOLD` (0-1, por defecto 0.75), `SPECPROMPT_WPM` (velocidad del tecleo simulado).

## Métricas que imprime

- `hit`: la adivinanza acertó y la respuesta estaba lista al enviar.
- `miss`: no acertó; se paga la llamada normal y se apunta el intento desperdiciado.
- Latencia al enviar, número de adivinanzas lanzadas y tasa de acierto de la sesión.

## Prior art

La ejecución especulativa de prompts es prima de la decodificación especulativa (Leviathan et al., 2023), que especula *tokens de la respuesta* con un modelo borrador; aquí se especula *el prompt entero* antes de que exista. Mismo trade-off: cuanto más barato el adivino y más predecible el humano, más gana.

Idea original: @KarstenPalmer (post del 29 dic 2026). Repo de prueba por Juan Cristobal.
