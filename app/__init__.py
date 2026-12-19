import os
from pathlib import Path

_CACHE = Path(__file__).resolve().parents[1] / "cache" / "huggingface"
os.environ["HF_HOME"] = str(_CACHE)
os.environ["HF_HUB_CACHE"] = str(_CACHE / "hub")
