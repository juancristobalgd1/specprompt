import os

API_KEY = os.environ.get("OPENROUTER_API_KEY", "")
BASE_URL = os.environ.get("SPECPROMPT_BASE_URL", "https://openrouter.ai/api/v1")
SMALL_MODEL = os.environ.get("SPECPROMPT_SMALL_MODEL", "qwen/qwen3-0.6b")
BIG_MODEL = os.environ.get("SPECPROMPT_BIG_MODEL", "qwen/qwen4-35b-a3b")
THRESHOLD = float(os.environ.get("SPECPROMPT_THRESHOLD", "0.75"))
MOCK = os.environ.get("SPECPROMPT_MOCK", "") == "1"
