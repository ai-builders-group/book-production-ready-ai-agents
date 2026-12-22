# file: model_config.py
"""The models that every script uses. Change them here, or set the variables in your .env file.

OpenRouter retires models. Run `python check_models.py` to see whether these are still offered.
"""

import os

from dotenv import load_dotenv

load_dotenv()

MODEL = os.getenv("AGENT_MODEL") or "mistralai/mistral-small-2603"
# 03_run_evaluation.py compares MODEL with this one.
COMPARISON_MODEL = os.getenv("COMPARISON_MODEL") or "qwen/qwen3.8-flash"


def require_api_key():
    """Stop with a clear message if .env is missing or still holds the template's placeholder."""
    key = os.getenv("OPENROUTER_API_KEY", "")
    if not key or key.endswith("..."):
        raise SystemExit(
            "OPENROUTER_API_KEY is not set. Copy .env.template to .env and add your key."
        )
