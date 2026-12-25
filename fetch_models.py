"""Build-time only. Verify each executable and model before use."""
import hashlib
from pathlib import Path
from urllib.request import urlopen
from shutil import copyfileobj


def fetch(url, name, digest):
    path = Path(name)
    path.parent.mkdir(exist_ok=True, parents=True)
    from time import sleep
    from urllib.error import HTTPError, URLError
    for attempt in range(5):
        try:
            with urlopen(url, timeout=120) as response, path.open("wb") as output:
                copyfileobj(response, output)
            break
        except (URLError, TimeoutError, ConnectionError) as exc:
            if attempt == 4 or (isinstance(exc, HTTPError) and exc.code < 500 and exc.code != 429):
                raise
            sleep(2 ** (attempt + 1))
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

    disaster = "AIDISASTERMANAGEMENT/11218e93957434414d7017d1af6db5a6797b9de2"
    vasuli = "financial-payment-recovery/e0572ee256e8d40fa601f20f3dd1f66f36462860"
    for repo, name, digest in [
        (disaster, "app/disaster_api.py", "ccb1246ee491b70f052023093896b42cc8b6cc50eab60b8a975ec5630e4fd121"),
        (disaster, "docs/weights.bin", "aacdd29ab82421558779eed9682eccdf721b58fd4f696cb2a926ff345935526d"),
        (disaster, "docs/model.json", "2703341d106b7aad8c339ec2dbae89f7164cbc398433fd25473645a4fc504035"),
        (vasuli, "risk_detector/ensemble.json", "434c3a66824e1bffd2f05d9720779d0bdb9c636cbe057ef12f2553d9b793bd8b"),
        (vasuli, "risk_detector/vasuli_api.py", "9c292fb68e36010929dcd00593877dfe09984ce0b053ed1c416a909914555f04"),
    ]:
        fetch(f"https://raw.githubusercontent.com/devcode-X/{repo}/{name}", "extensions/" + name, digest)
