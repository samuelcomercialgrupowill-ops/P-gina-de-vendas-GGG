#!/usr/bin/env python3
"""Vozes próprias da Fábrica de Vídeos (grátis, roda no computador, sem crédito).

Uso:
  python voz.py lista
  python voz.py falar --voz masc-1 --texto "Ninguém vem te salvar." --saida voz.mp3
  python voz.py falar --voz fem-2 --arquivo roteiro.txt --saida voz.mp3 --velocidade 0.95

Na primeira vez baixa o modelo Kokoro (~330 MB) do Hugging Face para ~/.cache/fabrica-voz.
Precisa de: pip install kokoro-onnx soundfile huggingface_hub  e  espeak-ng instalado.
"""
import argparse, os, subprocess, sys, tempfile

REPO = "onnx-community/Kokoro-82M-v1.0-ONNX"
CACHE = os.path.expanduser(os.environ.get("FABRICA_VOZ_CACHE", "~/.cache/fabrica-voz"))

# Cada voz é uma mistura de vozes-base + ajuste de grave (tom < 1 = mais grave).
VOZES = {
    # Masculinas (parecidas com o Will: grave, calma, séria)
    "masc-1": {"mix": {"pm_alex": 0.7, "am_onyx": 0.3}, "tom": 0.92, "vel": 0.92, "desc": "grave e encorpada"},
    "masc-2": {"mix": {"pm_alex": 0.65, "bm_george": 0.35}, "tom": 0.92, "vel": 0.92, "desc": "grave, timbre de narrador"},
    "masc-3": {"mix": {"pm_alex": 0.5, "pm_santa": 0.25, "am_onyx": 0.25}, "tom": 0.92, "vel": 0.92, "desc": "bem grave, mistura de 3"},
    "masc-4": {"mix": {"pm_alex": 1.0}, "tom": 1.0, "vel": 0.92, "desc": "brasileira original, natural"},
    # Femininas
    "fem-1": {"mix": {"pf_dora": 1.0}, "tom": 1.0, "vel": 0.95, "desc": "brasileira original, natural"},
    "fem-2": {"mix": {"pf_dora": 0.7, "af_heart": 0.3}, "tom": 1.0, "vel": 0.95, "desc": "suave e acolhedora"},
    "fem-3": {"mix": {"pf_dora": 0.65, "bf_emma": 0.35}, "tom": 0.96, "vel": 0.93, "desc": "séria e elegante, narradora"},
    "fem-4": {"mix": {"pf_dora": 0.6, "af_bella": 0.4}, "tom": 1.0, "vel": 1.0, "desc": "jovem e animada"},
}


def baixar(nome):
    from huggingface_hub import hf_hub_download
    return hf_hub_download(REPO, nome, local_dir=CACHE)


def estilo(cfg):
    import numpy as np
    total = 0
    for base, peso in cfg["mix"].items():
        v = np.fromfile(baixar(f"voices/{base}.bin"), dtype=np.float32).reshape(-1, 1, 256)
        total = total + peso * v
    return total


def falar(voz, texto, saida, velocidade=None):
    import numpy as np, soundfile as sf
    from kokoro_onnx import Kokoro
    cfg = VOZES[voz]
    modelo = baixar("onnx/model.onnx")
    st = estilo(cfg)
    tmpv = os.path.join(CACHE, "base.npz")
    if not os.path.exists(tmpv):
        np.savez(tmpv, base=st)
    k = Kokoro(modelo, tmpv)
    audio, sr = k.create(texto, voice=st, speed=velocidade or cfg["vel"], lang="pt-br")
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as t:
        sf.write(t.name, audio, sr)
    tom = cfg["tom"]
    af = f"asetrate={sr}*{tom},aresample={sr},atempo={1/tom:.5f}," if tom != 1.0 else ""
    af += "loudnorm=I=-16"
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-i", t.name, "-af", af, saida], check=True)
    os.unlink(t.name)
    print(saida)


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("lista")
    f = sub.add_parser("falar")
    f.add_argument("--voz", required=True, choices=VOZES)
    f.add_argument("--texto")
    f.add_argument("--arquivo")
    f.add_argument("--saida", required=True)
    f.add_argument("--velocidade", type=float)
    a = p.parse_args()
    if a.cmd == "lista":
        for n, c in VOZES.items():
            print(f"{n:8} {c['desc']}")
        return
    texto = a.texto or open(a.arquivo, encoding="utf-8").read()
    if not texto.strip():
        sys.exit("texto vazio")
    falar(a.voz, texto, a.saida, a.velocidade)


if __name__ == "__main__":
    main()
