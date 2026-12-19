from pathlib import Path

import app
from huggingface_hub import snapshot_download

ROOT = Path(__file__).resolve().parents[1]

if __name__ == "__main__":
    snapshot_download(
        repo_id="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
        local_dir=str(ROOT / "models" / "plant-encoder"),
        allow_patterns=["*.json", "*.safetensors", "*.txt", "*.model", "README.md"],
    )
    print("Model downloaded to models/plant-encoder")