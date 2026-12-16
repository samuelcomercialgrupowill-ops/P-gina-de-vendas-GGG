# Podcast com Personagens de IA

**O que é:** dois apresentadores fictícios num estúdio de podcast (microfones, luz neon) conversando sobre um tema polêmico do nicho. Parece corte de podcast, mas é tudo gerado e sem direito autoral de terceiro.

## Estrutura (30 a 60 s)
1. **Frase polêmica (0–4 s):** um apresentador solta a opinião forte.
2. **Reação (4–8 s):** o outro discorda ou se espanta.
3. **Debate (8–45 s):** troca rápida de argumentos, close em quem fala.
4. **Frase de efeito (45–55 s):** a conclusão que vira corte.
5. **Chamada:** "Você concorda?"

## Como gerar
- **Apresentadores:** 2 pessoas fictícias (nunca rosto de podcaster real), 1 referência de cada no mesmo estúdio.
- **Boca mexendo:** lip-sync em cada fala (fal.ai `minimax/h3-max/lip-sync` ou Kling avatar).
- **Vozes:** diálogo num arquivo só, uma voz por apresentador.
- **Legenda:** estilo corte (`palavras_por_bloco` 3, `falantes` com os nomes).
- **Sem split-screen:** alterne o close de quem fala.

## Exemplo de frase
> "Faz um podcast com dois apresentadores de IA discutindo se editor de vídeo vai acabar."
