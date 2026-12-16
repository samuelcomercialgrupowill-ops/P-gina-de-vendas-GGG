#!/usr/bin/env python3
"""Vozes próprias da Fábrica de Vídeos (grátis, roda no computador, sem crédito).

Uso:
  python voz.py lista
  python voz.py falar --voz masc-1 --emocao bravo --texto "Você está demitido." --saida fala.mp3
  python voz.py falar --voz fem-1 --arquivo roteiro.txt --saida voz.mp3
  python voz.py dialogo cena.json --saida cena.mp3      (cria também cena.tempos.json com o tempo de cada fala)

cena.json:
  {"falas": [
    {"voz": "masc-4", "emocao": "bravo",  "texto": "Você está demitido!", "nome": "Chefe"},
    {"voz": "masc-3", "emocao": "triste", "texto": "Mas eu fiz tudo certo...", "nome": "Lucas", "pausa": 0.6}
  ]}

Na primeira vez baixa o modelo Kokoro (~330 MB) do Hugging Face para ~/.cache/fabrica-voz.
Precisa de: pip install kokoro-onnx soundfile huggingface_hub  e  espeak-ng instalado.

Sotaque: as vozes usam só as bases brasileiras (pm_alex, pm_santa, pf_dora). O timbre de cada
personagem vem de tom (grave/agudo), velocidade e equalização, não de vozes em inglês.
Emoção: o modelo não "atua"; a emoção é feita com ritmo, tom, volume, pontuação e efeitos.
Para choro ou grito de verdade, use ElevenLabs v3 (custa crédito).
"""
import argparse, json, os, re, subprocess, sys, tempfile

REPO = "onnx-community/Kokoro-82M-v1.0-ONNX"
CACHE = os.path.expanduser(os.environ.get("FABRICA_VOZ_CACHE", "~/.cache/fabrica-voz"))

# mix: vozes-base brasileiras | tom: <1 grave, >1 agudo | vel: velocidade | eq: filtro ffmpeg de timbre
VOZES = {
    # Masculinas
    "masc-1": {"mix": {"pm_alex": 0.8, "pm_santa": 0.2}, "tom": 0.90, "vel": 0.92, "eq": "bass=g=3",
               "desc": "homem grave e calmo (parecida com o Will) - narrador, mentor"},
    "masc-2": {"mix": {"pm_santa": 0.7, "pm_alex": 0.3}, "tom": 0.95, "vel": 0.95, "eq": "",
               "desc": "homem adulto, firme - chefe, pai, apresentador"},
    "masc-3": {"mix": {"pm_alex": 1.0}, "tom": 1.06, "vel": 1.02, "eq": "",
               "desc": "rapaz jovem - protagonista, filho, estagiário"},
    "masc-4": {"mix": {"pm_santa": 1.0}, "tom": 0.84, "vel": 0.88, "eq": "bass=g=4",
               "desc": "homem bem grave e pesado - vilão, idoso, patrão"},
    # Femininas
    "fem-1": {"mix": {"pf_dora": 1.0}, "tom": 1.05, "vel": 0.90, "eq": "treble=g=-3,bass=g=1",
              "desc": "mulher doce e suave - mocinha, mãe carinhosa"},
    "fem-2": {"mix": {"pf_dora": 1.0}, "tom": 0.95, "vel": 0.93, "eq": "",
              "desc": "mulher madura e séria - narradora, chefe, advogada"},
    "fem-3": {"mix": {"pf_dora": 1.0}, "tom": 1.10, "vel": 1.04, "eq": "treble=g=1",
              "desc": "moça jovem e animada - amiga, irmã, influencer"},
    "fem-4": {"mix": {"pf_dora": 0.9, "pm_santa": 0.1}, "tom": 0.90, "vel": 0.88, "eq": "treble=g=-2",
              "desc": "senhora / mulher grave - avó, vilã, sogra"},
    # Extra
    "crianca": {"mix": {"pf_dora": 1.0}, "tom": 1.22, "vel": 1.0, "eq": "",
                "desc": "criança"},
}

# vel e tom multiplicam os da voz; fx = efeito ffmpeg; pont = como trocar a pontuação
EMOCOES = {
    "normal":  {"vel": 1.00, "tom": 1.00, "fx": "", "pont": None,
                "desc": "neutro"},
    "bravo":   {"vel": 1.10, "tom": 0.97, "fx": "volume=3dB,treble=g=2", "pont": "!",
                "desc": "rápido, forte, cortante"},
    "triste":  {"vel": 0.80, "tom": 0.96, "fx": "volume=-3dB,lowpass=f=7000", "pont": "...",
                "desc": "lento, baixo, abafado"},
    "animada": {"vel": 1.14, "tom": 1.06, "fx": "treble=g=2", "pont": "!",
                "desc": "rápido, agudo, pra cima"},
    "feliz":   {"vel": 1.05, "tom": 1.03, "fx": "treble=g=1", "pont": "!",
                "desc": "leve, sorridente"},
    "medo":    {"vel": 1.08, "tom": 1.05, "fx": "volume=-2dB", "pont": "...",
                "desc": "tremido, ofegante"},
    "sussurro": {"vel": 0.90, "tom": 1.00, "fx": "volume=-6dB,highpass=f=300,lowpass=f=4000", "pont": "...",
                 "desc": "baixinho, segredo, suspense"},
}

_k = None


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


def kokoro(st):
    global _k
    if _k is None:
        import numpy as np
        from kokoro_onnx import Kokoro
        base = os.path.join(CACHE, "base.npz")
        if not os.path.exists(base):
            np.savez(base, base=st)
        _k = Kokoro(baixar("onnx/model.onnx"), base)
    return _k


def pontuar(texto, pont):
    if not pont:
        return texto
    t = texto.strip()
    t = re.sub(r"[.!?…]+(\s|$)", pont + r"\1", t)
    if not re.search(r"[.!?…]$", t):
        t += pont
    return t


def gerar_wav(voz, texto, emocao="normal", velocidade=None):
    """Gera a fala e devolve o caminho de um WAV já com tom, timbre e emoção."""
    import soundfile as sf
    cfg, em = VOZES[voz], EMOCOES[emocao]
    st = estilo(cfg)
    vel = (velocidade or cfg["vel"]) * em["vel"]
    audio, sr = kokoro(st).create(pontuar(texto, em["pont"]), voice=st, speed=min(max(vel, 0.5), 2.0), lang="pt-br")
    bruto = tempfile.NamedTemporaryFile(suffix=".wav", delete=False).name
    sf.write(bruto, audio, sr)
    tom = cfg["tom"] * em["tom"]
    filtros = []
    if abs(tom - 1.0) > 1e-3:
        # rubberband com formantes preservados: muda o tom sem deixar a voz robótica ou tremida
        filtros += [f"rubberband=pitch={tom:.4f}:formant=preserved:pitchq=quality"]
    filtros += [f for f in (cfg["eq"], em["fx"]) if f]
    pronto = tempfile.NamedTemporaryFile(suffix=".wav", delete=False).name
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-i", bruto,
                    "-af", ",".join(filtros) if filtros else "anull", "-ar", "24000", "-ac", "1", pronto], check=True)
    os.unlink(bruto)
    return pronto


def duracao(arq):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", arq],
                       capture_output=True, text=True)
    return float(r.stdout.strip())


def finalizar(wav, saida, musica=None, vol_musica=0.22):
    """Normaliza a voz e, se tiver música, mistura por baixo abaixando sozinha quando alguém fala."""
    if not musica:
        subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-i", wav, "-af", "loudnorm=I=-16",
                        "-ar", "44100", saida], check=True)
        return
    d = duracao(wav) + 1.5
    fc = (f"[0:a]loudnorm=I=-16,aresample=44100,apad=pad_dur=1.5,asplit=2[v][sc];"
          f"[1:a]aresample=44100,volume={vol_musica},atrim=0:{d:.2f},afade=t=in:d=0.8,afade=t=out:st={d - 2:.2f}:d=2[m];"
          f"[m][sc]sidechaincompress=threshold=0.02:ratio=6:attack=30:release=500[duck];"
          f"[v][duck]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[out]")
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-i", wav, "-stream_loop", "-1", "-i", musica,
                    "-filter_complex", fc, "-map", "[out]", "-ar", "44100", saida], check=True)


def falar(voz, texto, saida, emocao="normal", velocidade=None, musica=None, vol_musica=0.22):
    wav = gerar_wav(voz, texto, emocao, velocidade)
    finalizar(wav, saida, musica, vol_musica)
    os.unlink(wav)
    print(saida)


def dialogo(cena, saida, musica=None, vol_musica=0.22):
    dados = json.load(open(cena, encoding="utf-8"))
    partes, tempos, t = [], [], 0.0
    silencios = []
    for i, f in enumerate(dados["falas"]):
        pausa = float(f.get("pausa", 0.35)) if i else 0.0
        if pausa > 0:
            s = tempfile.NamedTemporaryFile(suffix=".wav", delete=False).name
            subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-f", "lavfi", "-i",
                            "anullsrc=r=24000:cl=mono", "-t", f"{pausa}", s], check=True)
            partes.append(s); silencios.append(s); t += pausa
        w = gerar_wav(f["voz"], f["texto"], f.get("emocao", "normal"), f.get("velocidade"))
        d = duracao(w)
        tempos.append({"de": round(t, 2), "ate": round(t + d, 2), "nome": f.get("nome", ""), "voz": f["voz"],
                       "emocao": f.get("emocao", "normal"), "texto": f["texto"]})
        partes.append(w); t += d
    lista = tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False)
    for p in partes:
        lista.write(f"file '{p}'\n")
    lista.close()
    junto = tempfile.NamedTemporaryFile(suffix=".wav", delete=False).name
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lista.name,
                    "-c", "copy", junto], check=True)
    finalizar(junto, saida, musica, vol_musica)
    for p in partes + [lista.name, junto]:
        os.unlink(p)
    info = os.path.splitext(saida)[0] + ".tempos.json"
    json.dump({"falas": tempos, "falantes": [{"de": x["de"], "nome": x["nome"]} for x in tempos]},
              open(info, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(saida)
    print(info, "(use 'falantes' no legenda.falantes do roteiro.json)")


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("lista")
    f = sub.add_parser("falar")
    f.add_argument("--voz", required=True, choices=VOZES)
    f.add_argument("--emocao", default="normal", choices=EMOCOES)
    f.add_argument("--texto")
    f.add_argument("--arquivo")
    f.add_argument("--saida", required=True)
    f.add_argument("--velocidade", type=float)
    f.add_argument("--musica", help="mp3 de fundo (abaixa sozinho quando alguém fala)")
    f.add_argument("--volume-musica", type=float, default=0.22)
    d = sub.add_parser("dialogo")
    d.add_argument("cena")
    d.add_argument("--saida", required=True)
    d.add_argument("--musica", help="mp3 de fundo (abaixa sozinho quando alguém fala)")
    d.add_argument("--volume-musica", type=float, default=0.22)
    a = p.parse_args()
    if a.cmd == "lista":
        print("VOZES")
        for n, c in VOZES.items():
            print(f"  {n:8} {c['desc']}")
        print("EMOÇÕES")
        for n, c in EMOCOES.items():
            print(f"  {n:8} {c['desc']}")
    elif a.cmd == "falar":
        texto = a.texto or open(a.arquivo, encoding="utf-8").read()
        if not texto.strip():
            sys.exit("texto vazio")
        falar(a.voz, texto, a.saida, a.emocao, a.velocidade, a.musica, a.volume_musica)
    else:
        dialogo(a.cena, a.saida, a.musica, a.volume_musica)


if __name__ == "__main__":
    main()
