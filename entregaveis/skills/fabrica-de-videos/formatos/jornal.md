# Jornal / Telejornal com âncora

**O que é:** um apresentador de jornal (gerado por IA) dá uma notícia na bancada, com tarja embaixo, como num telejornal. Serve para notícia do nicho, novidade, alerta ou notícia inventada de humor (deixando claro que é ficção).

## Estrutura (20 a 40 s)
1. **Vinheta (0–2 s):** batida de jornal + tarja "URGENTE" ou "PLANTÃO".
2. **Manchete (2–6 s):** o âncora olha para a câmera e diz a notícia numa frase.
3. **Detalhes (6–25 s):** 2 ou 3 cortes para imagens da notícia (cenas geradas), voz do âncora por cima.
4. **Volta ao âncora (25–35 s):** opinião ou o que isso muda para quem assiste.
5. **Fechamento:** "Siga para mais notícias" + vinheta.

## Como gerar
- **Âncora:** gere uma pessoa fictícia (terno, bancada de estúdio, telão azul atrás). Nunca use rosto de jornalista real nem logo de emissora.
- **Boca mexendo:** a fala do âncora com lip-sync (fal.ai `minimax/h3-max/lip-sync/image-to-video`).
- **Tarja:** use `titulo` com o texto da manchete em caixa alta; `estilo.posicao_legenda` 0.30.
- **Voz:** séria e firme, ritmo de jornal (velocidade 1.05).
- **Notícia real:** confira a fonte antes; notícia inventada só como humor e com aviso "ficção".

## Exemplo de frase
> "Faz um jornal com âncora anunciando: 'URGENTE: editores de vídeo estão sendo substituídos por uma fábrica de vídeos com IA'."

## Copy suja (passa pelo `copy/orquestrador.md`)
**Ganchos prontos:**
- "URGENTE: editores estão sendo trocados por IA."
- "Plantão: um vídeo pronto com uma frase só."
- "A notícia que o seu chefe não quer que você veja."

**Texto na tela:** PLANTÃO · URGENTE

**CTA:** Segue pra não ficar sabendo por último.
