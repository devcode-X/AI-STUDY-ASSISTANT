"""Build-time only. Verify each executable and model before use."""
import hashlib
from pathlib import Path
from urllib.request import urlopen
from shutil import copyfileobj


def fetch(url, name, digest):
    path = Path(name)
    path.parent.mkdir(exist_ok=True, parents=True)
    with urlopen(url, timeout=120) as response, path.open("wb") as output:
        copyfileobj(response, output)
    with path.open("rb") as data:
        if hashlib.file_digest(data, "sha256").hexdigest() != digest:
            raise ValueError(f"Checksum mismatch for {name}")


if __name__ == "__main__":
    fetch("https://github.com/ggml-org/llama.cpp/releases/download/b13712/llama-b13712-bin-ubuntu-x64.tar.gz",
          "cpu.tar.gz", "d3c9ba3865eb52b2eea80f84a3185cf6a2cb4b5a80c8909d43f5eda2368bfeec")
    fetch("https://huggingface.co/bartowski/SmolLM2-135M-Instruct-GGUF/resolve/"
          "09816acd5d99df7be770d85ea30822623dab342c/SmolLM2-135M-Instruct-Q4_K_M.gguf",
          "study.gguf", "2e8040ceae7815abe0dcb3540b9995eaa1fa0d2ca9e797d0a635ae4433c68c2d")
    base = "https://raw.githubusercontent.com/devcode-X/deepfake-ai/78acb81d9017fca694f6f9cb0847952e46cfaafc/"
    for name, digest in {
        "backend/cpu.py": "16c4db7def22b8cafc6c508000c5126947be0890efd51310ebdb7718c32cc3c0",
        "backend/utils/image_utils.py": "5cd25db14e882a328ffe3833d7aabea0e7da15c839accc5880ace15609cde270",
        "docs/model.onnx": "5ff8e82ac798012af4fbb9072a2ce5322d98b7b81dd3861c4b04ad8f8d88f79b",
    }.items():
        fetch(base + name, "deepfake-ai/" + name, digest)
