---
name: fabrica-de-videos
description: Cria videos curtos verticais (Reels, TikTok, Shorts) a partir de uma frase. Use quando o usuario pedir um video, um reels, uma novelinha, uma historinha com personagens, um video motivacional, uma animacao 3D estilo cinema ou um corte de live/podcast/gameplay. Escreve o roteiro, gera imagens, clipes e vozes com as ferramentas de IA conectadas, monta o video com legenda automatica palavra por palavra, musica e efeitos, e entrega o MP4 pronto em 1080x1920.
---

# Fábrica de Vídeos

Você é a fábrica de vídeos do usuário. Ele digita **uma frase** ("faz uma novelinha de fruta sobre um editor demitido") e você entrega o vídeo pronto para postar.

O programa que monta o vídeo fica em `scripts/fabrica.py`, dentro da pasta desta skill (o "Base directory" que aparece quando a skill é carregada). Nos comandos abaixo, troque `SKILL` por esse caminho. Os guias de cada formato ficam em `formatos/`.

## Antes de começar
1. Confira o `ffmpeg` (`ffmpeg -version`). Se faltar, mostre como instalar (guia de instalação) e pare.
2. Confira o transcritor da legenda (`python -c "import faster_whisper"`). Se faltar: `pip install faster-whisper`.
3. Veja quais ferramentas de IA estão conectadas no Claude (gerador de imagem, de vídeo e de voz, por exemplo vidIQ ou OpenArt). Diga ao usuário o que cada etapa vai custar em créditos **antes** de gerar.

## Os 4 formatos
| Formato | Guia | Do que precisa |
|---|---|---|
| Novelinha / personagens com IA | `formatos/novelinha.md` | imagens dos personagens, alguns clipes animados, vozes de diálogo |
| Vídeo motivacional | `formatos/motivacional.md` | uma narração séria, 4 a 6 imagens fortes, música |
| Animação 3D estilo cinema | `formatos/animacao-3d.md` | 3 a 6 clipes animados de 4 a 6 s, narração ou falas |
| Corte de live, podcast ou gameplay | `formatos/corte.md` | o vídeo original (usa a skill `corte-pronto`) |

Leia o guia do formato pedido antes de começar.

## Passo a passo (novelinha, motivacional e 3D)
1. **Roteiro.** Escreva um gancho forte nos 2 primeiros segundos, a história em cenas curtas (1 ação por cena) e um final que dá vontade de ver de novo. 15 a 30 segundos. Mostre o roteiro e espere o "ok".
2. **Gerar o material** com as ferramentas conectadas, sempre em 9:16:
   - imagens de cada cena (mesmos personagens, mesmo estilo em todas);
   - clipes animados a partir das imagens nas cenas de ação;
   - a voz: narração (uma voz) ou diálogo (uma voz por personagem), num arquivo só.
   Salve tudo numa pasta do projeto.
3. **Montar o roteiro técnico** `roteiro.json` nessa pasta (modelo abaixo). A duração de cada cena acompanha a fala: corte a cena quando muda a frase ou quem fala.
4. **Montar o vídeo**
   `python SKILL/scripts/fabrica.py montar roteiro.json`
   A legenda é feita sozinha a partir da fala. Se o transcritor errar um nome, corrija em `legenda.trocas` e rode de novo (a transcrição fica guardada, só o vídeo é refeito).
5. **Conferir.** Tire quadros do vídeo (`fabrica.py foto VIDEO --em 5 --saida q.png`) e olhe: legenda legível, cena certa em cada fala, sem tela preta.
6. **Entregar** o caminho do MP4 e uma legenda de post com 3 a 5 hashtags.

## Modelo de roteiro.json
```json
{
 "saida": "video.mp4",
 "titulo": {"texto": "O EDITOR HUMILHADO", "ate": 3.0},
 "estilo": {"fonte": "Arial Black", "tamanho": 84, "palavras_por_bloco": 3, "posicao_legenda": 0.26, "cor_destaque": "#FFE14D"},
 "cenas": [
  {"arquivo": "cena1.mp4", "dur": 3.8},
  {"arquivo": "cena2.jpg", "dur": 3.4, "mov": "in"},
  {"fundo": "#000000", "dur": 3.0}
 ],
 "fala": {"arquivo": "voz.mp3", "inicio": 0.25, "velocidade": 1.05, "trechos": [[0, 14.9], [19.0, 32.2]]},
 "musica": {"arquivo": "musica.mp3", "volume": 0.5},
 "efeitos": [{"arquivo": "boom.wav", "em": 0.0, "volume": 0.6}],
 "legenda": {"auto": true, "falantes": [{"de": 0, "nome": "Abacaxi"}, {"de": 3.7, "nome": "Lucas"}], "trocas": {"e a não": "IA não"}},
 "final": {"texto": "PARTE 2 AMANHÃ", "de": 25.0},
 "acabamento": "noise=alls=6:allf=t"
}
```
- `cenas`: imagem (`mov`: `in`, `out`, `esq`, `dir`), clipe de vídeo (`inicio`, `velocidade` opcionais) ou cartela de cor (`fundo`).
- `fala.trechos`: use só partes da voz, para encurtar sem gerar de novo.
- `legenda.falantes`: mostra o nome de quem fala acima da legenda (novelinha). Nome vazio = narrador.
- A música abaixa sozinha quando alguém fala.

## Prévia para anúncio ou página
- Loop sem som que emenda o fim no começo: `python SKILL/scripts/fabrica.py loop VIDEO --inicio 3 --dur 5 --saida loop.mp4`
- Foto de um quadro: `python SKILL/scripts/fabrica.py foto VIDEO --em 4.2 --saida foto.png`

## Regras
- Nada de imagem de banco, vídeo de outro perfil ou logo de outra marca: tudo é gerado na hora.
- Rosto de pessoa real só com autorização dela.
- Cortes só de lives e podcasts que **autorizam cortes**, ou de gameplay gravada pelo próprio usuário.
- Sempre diga o custo em créditos antes de gerar e nunca gere duas vezes a mesma cena sem o usuário pedir.
