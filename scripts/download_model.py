"""Download Qwen3.5-2B GGUF model from HuggingFace."""
from __future__ import annotations

from pathlib import Path

REPO_ID = "unsloth/Qwen3.5-2B-GGUF"
GGUF_FILENAME = "Qwen3.5-2B-Q4_K_M.gguf"
MODEL_DIR = Path(__file__).resolve().parent.parent / "models"
MODEL_FILENAME = "qwen-2b.gguf"
MODEL_URL = f"https://huggingface.co/{REPO_ID}/resolve/main/{GGUF_FILENAME}"


def download() -> None:
    MODEL_DIR.mkdir(exist_ok=True)
    dest = MODEL_DIR / MODEL_FILENAME

    if dest.exists():
        size_mb = dest.stat().st_size / (1024 * 1024)
        print(f"Model already exists: {dest} ({size_mb:.0f} MB)")
        return

    print(f"Downloading Qwen3.5-2B Q4_K_M (~1.3 GB)...")
    print(f"From: {REPO_ID}")

    try:
        from huggingface_hub import hf_hub_download

        path = hf_hub_download(
            repo_id=REPO_ID,
            filename=GGUF_FILENAME,
            local_dir=str(MODEL_DIR),
            local_dir_use_symlinks=False,
        )
        downloaded = Path(path)
        if downloaded.name != MODEL_FILENAME:
            downloaded.rename(dest)
        print(f"Done: {dest} ({dest.stat().st_size / (1024 * 1024):.0f} MB)")

    except ImportError:
        print("huggingface_hub not found, using urllib (slower)...")
        import urllib.request

        def _progress(block_num: int, block_size: int, total_size: int) -> None:
            done = block_num * block_size
            if total_size > 0:
                pct = min(100, done * 100 // total_size)
                mb = done / (1024 * 1024)
                total_mb = total_size / (1024 * 1024)
                print(f"\r  {mb:.0f}/{total_mb:.0f} MB ({pct}%)", end="", flush=True)

        urllib.request.urlretrieve(MODEL_URL, str(dest), reporthook=_progress)
        print(f"\nDone: {dest} ({dest.stat().st_size / (1024 * 1024):.0f} MB)")


if __name__ == "__main__":
    download()
