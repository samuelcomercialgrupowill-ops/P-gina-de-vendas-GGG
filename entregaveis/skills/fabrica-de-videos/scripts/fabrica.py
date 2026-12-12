#!/usr/bin/env python3
"""
Fabrica de Videos - monta videos verticais (1080x1920) prontos para postar.

Comandos:
  montar   ROTEIRO.json            -> junta cenas (imagens e clipes), fala, musica, efeitos e legenda automatica
  legendar VIDEO --saida X.mp4     -> coloca legenda automatica (palavra por palavra) num video que ja tem fala
  loop     VIDEO --inicio --dur    -> recorta um trecho sem audio que emenda o fim com o comeco (previa em loop)
  foto     VIDEO --em SEGUNDOS     -> exporta um quadro do video em PNG

O formato "corte de live/podcast/gameplay" usa a skill corte-pronto (fica ao lado desta pasta).

Requisitos: Python 3.9+, ffmpeg e, para a legenda automatica: pip install faster-whisper
"""
import argparse, json, os, shutil, subprocess, sys, tempfile, time

W, H, FPS = 1080, 1920, 30

ESTILO = {
    "fonte": "Arial Black",
    "tamanho": 84,
    "cor_texto": "#FFFFFF",
    "cor_destaque": "#FFE14D",
    "cor_contorno": "#000000",
    "contorno": 7,
    "sombra": 3,
    "maiusculas": True,
    "palavras_por_bloco": 3,
    "posicao_legenda": 0.26,
    "pop": True,
    "titulo_cor": "#FFFFFF",
    "titulo_fundo": "#E8222E",
    "nome_tamanho": 46
}


# ----------------------------------------------------------------- utilidades
def precisa(prog):
    if not shutil.which(prog):
        sys.exit(f"[erro] '{prog}' nao encontrado. Instale o ffmpeg e tente de novo.")


def roda(cmd, msg=None):
    r = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
    if r.returncode != 0:
        sys.exit(f"[erro] {msg or 'ffmpeg falhou'}:\n" + r.stderr[-1500:])


def duracao(arq):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", arq],
                       capture_output=True, text=True)
    return float(r.stdout.strip() or 0)


def ass_tempo(t):
    t = max(0.0, t)
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def ass_cor(hexa, alpha=0):
    hexa = hexa.lstrip("#")
    return f"&H{alpha:02X}{hexa[4:6]}{hexa[2:4]}{hexa[0:2]}".upper()


def caminho(base, arq):
    return arq if os.path.isabs(arq) else os.path.join(base, arq)


def ff_path(p):
    return p.replace("\\", "/").replace(":", "\\:").replace("'", "\\'")


# ----------------------------------------------------------------- transcricao
def transcrever(audio, idioma="pt", modelo="small"):
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        sys.exit("[erro] Falta o transcritor. Rode: pip install faster-whisper")
    print(f"  transcrevendo a fala para a legenda (modelo {modelo})...")
    m = WhisperModel(modelo, device="auto", compute_type="auto")
    # o ffmpeg le o audio (funciona com qualquer formato e evita erro de versao do leitor do whisper)
    import numpy as np
    bruto = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", audio, "-f", "s16le", "-ac", "1", "-ar", "16000", "-"],
                           capture_output=True).stdout
    som = np.frombuffer(bruto, np.int16).astype(np.float32) / 32768.0
    segs, _ = m.transcribe(som, language=idioma, word_timestamps=True, vad_filter=False)
    palavras = []
    for s in segs:
        for w in (s.words or []):
            if w.word.strip():
                palavras.append({"i": round(w.start, 2), "f": round(w.end, 2), "p": w.word.strip()})
    return palavras


def corrigir(palavras, trocas):
    """trocas: {"errado": "certo"} para nomes e girias que o transcritor erra.
    Aceita mais de uma palavra: {"e a nao": "IA nao"}."""
    if not trocas:
        return palavras
    limpa = lambda t: t.strip(".,!?…").lower()
    for errado, certo in trocas.items():
        alvo = [limpa(x) for x in errado.split()]
        novo = certo.split()
        k = 0
        while k + len(alvo) <= len(palavras):
            if [limpa(w["p"]) for w in palavras[k:k + len(alvo)]] == alvo:
                pont = palavras[k + len(alvo) - 1]["p"][len(limpa(palavras[k + len(alvo) - 1]["p"])):] \
                    if palavras[k + len(alvo) - 1]["p"].lower().startswith(alvo[-1]) else ""
                grupo = palavras[k:k + len(alvo)]
                ini, fim = grupo[0]["i"], grupo[-1]["f"]
                passo = (fim - ini) / max(1, len(novo))
                trocadas = [{"i": round(ini + j * passo, 2), "f": round(ini + (j + 1) * passo, 2), "p": t} for j, t in enumerate(novo)]
                trocadas[-1]["p"] += pont
                palavras[k:k + len(alvo)] = trocadas
                k += len(novo)
            else:
                k += 1
    return palavras


# ----------------------------------------------------------------- legenda (ASS)
def gerar_ass(palavras, e, titulo=None, falantes=None, final=None, dur=None):
    margem = int(H * e["posicao_legenda"])
    cab = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Leg,{e['fonte']},{e['tamanho']},{ass_cor(e['cor_texto'])},{ass_cor(e['cor_destaque'])},{ass_cor(e['cor_contorno'])},&H64000000,-1,0,0,0,100,100,0,0,1,{e['contorno']},{e['sombra']},2,60,60,{margem},1
Style: Nome,{e['fonte']},{e['nome_tamanho']},&H00000000,&H00000000,{ass_cor('#FFD23F')},{ass_cor('#FFD23F')},-1,0,0,0,100,100,1,0,3,10,0,2,60,60,{margem + int(e['tamanho'] * 1.55)},1
Style: Tit,{e['fonte']},66,{ass_cor(e['titulo_cor'])},{ass_cor(e['titulo_cor'])},{ass_cor(e['titulo_fundo'])},{ass_cor(e['titulo_fundo'])},-1,0,0,0,100,100,0,0,3,20,0,8,80,80,190,1
Style: Fim,{e['fonte']},92,{ass_cor('#FFFFFF')},{ass_cor('#FFFFFF')},{ass_cor('#000000')},&H64000000,-1,0,0,0,100,100,0,0,1,8,4,5,80,80,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = []
    if titulo and titulo.get("texto"):
        ev.append(f"Dialogue: 2,{ass_tempo(0)},{ass_tempo(titulo.get('ate', 3))},Tit,,0,0,0,,"
                  "{\\fad(120,200)}" + titulo["texto"])
    n = max(1, int(e["palavras_por_bloco"]))
    dest = ass_cor(e["cor_destaque"])
    # blocos: quebra tambem em pontuacao forte e em pausas longas
    blocos, atual = [], []
    for k, w in enumerate(palavras):
        atual.append(w)
        prox = palavras[k + 1] if k + 1 < len(palavras) else None
        fim_frase = w["p"][-1:] in ".!?…"
        pausa = prox is not None and prox["i"] - w["f"] > 0.45
        if len(atual) >= n or fim_frase or pausa or prox is None:
            blocos.append(atual); atual = []
    for b, bloco in enumerate(blocos):
        fim_bloco = bloco[-1]["f"] + 0.15
        if b + 1 < len(blocos):
            fim_bloco = min(fim_bloco + 0.25, blocos[b + 1][0]["i"])
        for k, w in enumerate(bloco):
            ini = w["i"]
            fim = bloco[k + 1]["i"] if k + 1 < len(bloco) else fim_bloco
            partes = []
            for j, x in enumerate(bloco):
                p = x["p"].upper() if e["maiusculas"] else x["p"]
                partes.append("{\\c" + dest + "}" + p + "{\\r}" if j == k else p)
            pop = "{\\fscx82\\fscy82\\t(0,90,\\fscx100\\fscy100)}" if (e["pop"] and k == 0) else ""
            ev.append(f"Dialogue: 1,{ass_tempo(ini)},{ass_tempo(fim)},Leg,,0,0,0,,{pop}{' '.join(partes)}")
        if falantes:
            nome = None
            for f in falantes:
                if f["de"] <= bloco[0]["i"] + 0.05:
                    nome = f["nome"]
            if nome:
                ev.append(f"Dialogue: 1,{ass_tempo(bloco[0]['i'])},{ass_tempo(fim_bloco)},Nome,,0,0,0,,{nome.upper()}")
    if final and final.get("texto") and dur:
        ev.append(f"Dialogue: 3,{ass_tempo(final.get('de', dur - 2.5))},{ass_tempo(dur)},Fim,,0,0,0,,"
                  "{\\fad(150,0)\\fscx85\\fscy85\\t(0,120,\\fscx100\\fscy100)}" + final["texto"].replace("/", "\\N"))
    return cab + "\n".join(ev) + "\n"


# ----------------------------------------------------------------- cenas
def render_cena(c, base, d, saida):
    n = max(1, int(round(d * FPS)))
    if c.get("fundo"):
        # cartela de cor (ex.: fundo preto para frase de impacto), com luz suave e grao de filme
        cor = c["fundo"].lstrip("#")
        vf = f"vignette=PI/4,noise=alls=8,eq=brightness=0.02,setsar=1"
        roda(["ffmpeg", "-nostdin", "-y", "-f", "lavfi", "-i", f"color=c=0x{cor}:s={W}x{H}:r={FPS}:d={d:.3f}",
              "-vf", vf, "-frames:v", str(n), "-c:v", "libx264", "-preset", "medium", "-crf", "14", "-pix_fmt", "yuv420p", saida],
             "nao consegui criar a cartela")
        return
    src = caminho(base, c["arquivo"])
    if not os.path.exists(src):
        sys.exit(f"[erro] arquivo da cena nao encontrado: {src}")
    n = max(1, int(round(d * FPS)))
    ext = os.path.splitext(src)[1].lower()
    cor = c.get("cor", "")
    extra = ("," + cor) if cor else ""
    if ext in (".jpg", ".jpeg", ".png", ".webp"):
        mov = c.get("mov", "in")
        zi, zf = (1.0, 1.14) if mov in ("in", "esq", "dir") else (1.14, 1.0)
        z = f"{zi}+({zf - zi})*on/{n}"
        if mov == "esq":
            x = f"(iw-iw/zoom)*(1-on/{n})"
        elif mov == "dir":
            x = f"(iw-iw/zoom)*on/{n}"
        else:
            x = "iw/2-(iw/zoom/2)"
        vf = (f"scale={W * 2}:{H * 2}:force_original_aspect_ratio=increase,crop={W * 2}:{H * 2},"
              f"zoompan=z='{z}':x='{x}':y='ih/2-(ih/zoom/2)':d={n}:s={W}x{H}:fps={FPS}{extra},setsar=1")
        cmd = ["ffmpeg", "-nostdin", "-y", "-loop", "1", "-i", src, "-vf", vf, "-frames:v", str(n)]
    else:
        ini = float(c.get("inicio", 0))
        vel = float(c.get("velocidade", 1.0))
        vf = (f"setpts=PTS/{vel},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},"
              f"tpad=stop_mode=clone:stop_duration=30,trim=0:{d:.3f},setpts=PTS-STARTPTS{extra},setsar=1")
        cmd = ["ffmpeg", "-nostdin", "-y", "-ss", str(ini), "-i", src, "-vf", vf, "-an", "-frames:v", str(n)]
    cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", "14", "-pix_fmt", "yuv420p", saida]
    roda(cmd, f"nao consegui preparar a cena {c['arquivo']}")


# ----------------------------------------------------------------- montar
def cmd_montar(a):
    precisa("ffmpeg")
    t0 = time.time()
    with open(a.roteiro, encoding="utf-8") as f:
        r = json.load(f)
    base = os.path.dirname(os.path.abspath(a.roteiro))
    e = dict(ESTILO); e.update(r.get("estilo", {}))
    cenas = r["cenas"]
    dur = round(sum(float(c["dur"]) for c in cenas), 3)
    saida = caminho(base, a.saida or r.get("saida", "video.mp4"))
    tmp = tempfile.mkdtemp(prefix="fabrica_")
    print(f"Montando {os.path.basename(saida)}: {len(cenas)} cenas, {dur:.1f}s")

    # 1) cenas
    partes = []
    for k, c in enumerate(cenas):
        p = os.path.join(tmp, f"cena{k:02d}.mp4")
        print(f"  cena {k + 1}/{len(cenas)}: {c.get('arquivo') or 'cartela ' + c.get('fundo', '')} ({float(c['dur']):.1f}s)")
        render_cena(c, base, float(c["dur"]), p)
        partes.append(p)
    lista = os.path.join(tmp, "lista.txt")
    with open(lista, "w") as f:
        f.write("".join(f"file '{p}'\n" for p in partes))
    video = os.path.join(tmp, "base.mp4")
    roda(["ffmpeg", "-nostdin", "-y", "-f", "concat", "-safe", "0", "-i", lista, "-c", "copy", video])

    # 2) audio: fala + musica (abaixa sozinha quando tem fala) + efeitos
    fala = r.get("fala")
    fala_wav = None
    ent, fl, mix = [], [], []
    if fala:
        vel = float(fala.get("velocidade", 1.0)); atraso = float(fala.get("inicio", 0.0))
        # "trechos": [[ini, fim], ...] usa so essas partes da fala (para encurtar o video)
        trechos = fala.get("trechos") or [[0, None]]
        fala_wav = os.path.join(tmp, "fala.wav")
        pedacos = []
        for k, (ti, tf) in enumerate(trechos):
            pedacos.append(f"[0:a]atrim={ti}" + (f":{tf}" if tf is not None else "") + f",asetpts=PTS-STARTPTS[t{k}]")
        filtro = ";".join(pedacos) + ";" + "".join(f"[t{k}]" for k in range(len(trechos))) + f"concat=n={len(trechos)}:v=0:a=1"
        if abs(vel - 1) > 0.001:
            filtro += f",atempo={vel}"
        filtro += f",adelay={int(atraso * 1000)}:all=1,apad,atrim=0:{dur},volume={fala.get('volume', 1.0)}[f]"
        roda(["ffmpeg", "-nostdin", "-y", "-i", caminho(base, fala["arquivo"]), "-filter_complex", filtro, "-map", "[f]",
              "-ar", "48000", "-ac", "2", fala_wav], "nao consegui preparar a fala")
        ent += ["-i", fala_wav]
        fl.append("[1:a]asplit=2[vo][sc]"); mix.append("[vo]")
    idx = 1 + (1 if fala else 0)
    mus = r.get("musica")
    if mus:
        ent += ["-stream_loop", "-1", "-i", caminho(base, mus["arquivo"])]
        fl.append(f"[{idx}:a]atrim=0:{dur},volume={mus.get('volume', 0.5)},afade=t=in:d=0.4,afade=t=out:st={max(0, dur - 1.5)}:d=1.5[m0]")
        if fala:
            fl.append("[m0][sc]sidechaincompress=threshold=0.03:ratio=5:attack=20:release=300[m1]"); mix.append("[m1]")
        else:
            mix.append("[m0]")
        idx += 1
    elif fala:
        fl.append("[sc]anullsink")
    for k, ef in enumerate(r.get("efeitos", [])):
        ent += ["-i", caminho(base, ef["arquivo"])]
        d = int(float(ef["em"]) * 1000)
        corte = f"atrim=0:{ef['dur']},afade=t=out:st={max(0, float(ef['dur']) - 0.6)}:d=0.6," if ef.get("dur") else ""
        fl.append(f"[{idx}:a]{corte}volume={ef.get('volume', 0.6)},adelay={d}:all=1[e{k}]"); mix.append(f"[e{k}]"); idx += 1

    # 3) legenda automatica a partir da fala
    leg = r.get("legenda", {"auto": True})
    palavras = []
    if fala_wav and leg.get("auto", True):
        cache = saida + ".palavras.json"
        if os.path.exists(cache) and not a.retranscrever:
            palavras = json.load(open(cache, encoding="utf-8"))
        else:
            palavras = transcrever(fala_wav, r.get("idioma", "pt"), a.modelo)
            json.dump(palavras, open(cache, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
        palavras = corrigir(palavras, leg.get("trocas"))
    ass = os.path.join(tmp, "leg.ass")
    with open(ass, "w", encoding="utf-8") as f:
        f.write(gerar_ass(palavras, e, r.get("titulo"), leg.get("falantes"), r.get("final"), dur))

    # 4) render final
    fl_v = f"[0:v]ass='{ff_path(ass)}'"
    grade = r.get("acabamento", "")
    if grade:
        fl_v += "," + grade
    fl_v += "[v]"
    filtros = [fl_v] + fl
    mapa = ["-map", "[v]"]
    if mix:
        filtros.append("".join(mix) + f"amix=inputs={len(mix)}:duration=longest:normalize=0,atrim=0:{dur},"
                       "loudnorm=I=-14:TP=-1.2:LRA=9[a]")
        mapa += ["-map", "[a]"]
    cmd = ["ffmpeg", "-nostdin", "-y", "-i", video] + ent + ["-filter_complex", ";".join(filtros)] + mapa + [
        "-t", str(dur), "-c:v", "libx264", "-preset", "slow", "-crf", "15", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart", saida]
    print("  juntando tudo (video, legenda, fala, musica e efeitos)...")
    roda(cmd, "nao consegui gerar o video final")
    shutil.rmtree(tmp, ignore_errors=True)
    print(f"Pronto: {saida}  ({dur:.1f}s, {W}x{H}) em {time.time() - t0:.0f}s")


# ----------------------------------------------------------------- legendar
def cmd_legendar(a):
    precisa("ffmpeg")
    e = dict(ESTILO)
    if a.estilo:
        e.update(json.load(open(a.estilo, encoding="utf-8")))
    tmp = tempfile.mkdtemp(prefix="fabrica_")
    wav = os.path.join(tmp, "a.wav")
    roda(["ffmpeg", "-nostdin", "-y", "-i", a.video, "-vn", "-ac", "1", "-ar", "16000", wav], "o video nao tem audio")
    palavras = transcrever(wav, a.idioma, a.modelo)
    ass = os.path.join(tmp, "leg.ass")
    open(ass, "w", encoding="utf-8").write(gerar_ass(palavras, e, {"texto": a.titulo} if a.titulo else None))
    vf = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},ass='{ff_path(ass)}'"
    roda(["ffmpeg", "-nostdin", "-y", "-i", a.video, "-vf", vf, "-c:v", "libx264", "-preset", "slow", "-crf", "15",
          "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", a.saida])
    shutil.rmtree(tmp, ignore_errors=True)
    print(f"Pronto: {a.saida}")


# ----------------------------------------------------------------- loop e foto
def cmd_loop(a):
    precisa("ffmpeg")
    ini, d, x = float(a.inicio), float(a.dur), float(a.emenda)
    # pega d+x segundos; os ultimos x segundos se dissolvem no comeco -> o fim emenda no inicio sem pulo
    vf = (f"[0:v]trim={ini}:{ini + d + x},setpts=PTS-STARTPTS,fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},split[a][b];"
          f"[a]trim=0:{d},setpts=PTS-STARTPTS[corpo];"
          f"[b]trim={d}:{d + x},setpts=PTS-STARTPTS[cauda];"
          f"[corpo]split[c1][c2];[c1]trim=0:{x},setpts=PTS-STARTPTS[cab];[c2]trim={x}:{d},setpts=PTS-STARTPTS[meio];"
          f"[cauda][cab]xfade=transition=fade:duration={x}:offset=0[junta];"
          f"[junta]trim=0:{x},setpts=PTS-STARTPTS[j2];[j2][meio]concat=n=2:v=1:a=0[v]") if x > 0 else \
         (f"[0:v]trim={ini}:{ini + d},setpts=PTS-STARTPTS,fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}[v]")
    roda(["ffmpeg", "-nostdin", "-y", "-i", a.video, "-filter_complex", vf, "-map", "[v]", "-an",
          "-c:v", "libx264", "-profile:v", "high", "-preset", "slow", "-crf", "15", "-pix_fmt", "yuv420p",
          "-movflags", "+faststart", a.saida])
    print(f"Pronto: {a.saida}  (loop de {d:.1f}s, sem audio)")


def cmd_foto(a):
    precisa("ffmpeg")
    roda(["ffmpeg", "-nostdin", "-y", "-ss", str(a.em), "-i", a.video, "-frames:v", "1", a.saida])
    print(f"Pronto: {a.saida}")


def main():
    p = argparse.ArgumentParser(description="Fabrica de Videos")
    sp = p.add_subparsers(dest="cmd", required=True)
    m = sp.add_parser("montar"); m.add_argument("roteiro"); m.add_argument("--saida"); m.add_argument("--modelo", default="small")
    m.add_argument("--retranscrever", action="store_true")
    l = sp.add_parser("legendar"); l.add_argument("video"); l.add_argument("--saida", required=True); l.add_argument("--estilo")
    l.add_argument("--titulo"); l.add_argument("--idioma", default="pt"); l.add_argument("--modelo", default="small")
    o = sp.add_parser("loop"); o.add_argument("video"); o.add_argument("--inicio", required=True); o.add_argument("--dur", required=True)
    o.add_argument("--emenda", default="0.5"); o.add_argument("--saida", required=True)
    f = sp.add_parser("foto"); f.add_argument("video"); f.add_argument("--em", required=True); f.add_argument("--saida", required=True)
    a = p.parse_args()
    {"montar": cmd_montar, "legendar": cmd_legendar, "loop": cmd_loop, "foto": cmd_foto}[a.cmd](a)


if __name__ == "__main__":
    main()
