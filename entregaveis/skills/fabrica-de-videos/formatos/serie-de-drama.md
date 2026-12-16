# Série de Drama ⭐ (formato top)

**O que é:** uma série em episódios de 30 a 60 s, com os mesmos personagens em todos. Cada episódio termina num suspense que obriga a pessoa a seguir o perfil para ver o próximo. É o formato que mais segura seguidor.

## Estrutura (30 a 60 s por episódio, 5 a 10 episódios)
1. **Recapitulação (0–3 s):** "No episódio anterior..." com 2 cortes rápidos do episódio passado (pule no episódio 1).
2. **Gancho (3–6 s):** a frase mais forte do episódio, dita com raiva, choro ou choque.
3. **Conflito (6–25 s):** 1 cena por fala, closes nos rostos, diálogo curto. Um segredo, uma traição ou uma dívida move a história.
4. **Virada (25–45 s):** alguém descobre algo, entra alguém novo ou uma mentira cai.
5. **Cliffhanger (últimos 3 s):** porta abre, celular toca, alguém diz um nome. Corte seco + cartela "EP. 2 AMANHÃ".

## Como gerar
- **Bíblia da série (antes de tudo):** escreva nome, idade, jeito de falar e roupa de cada personagem e o arco dos episódios (o que acontece em cada um). Mostre ao usuário e espere o ok.
- **Personagens fixos:** gere 1 imagem de referência de cada personagem (rosto de frente, fundo neutro, estilo realista de novela ou 3D) e use essa imagem em TODAS as cenas para o rosto não mudar entre episódios. Guarde numa pasta `elenco/`.
- **Falas com boca mexendo:** nas cenas de close use lip-sync (fal.ai `minimax/h3-max/lip-sync/image-to-video` ou `fal-ai/kling-video/ai-avatar/v2/standard`) com a voz do personagem. Nas cenas sem fala anime a imagem (H3 Max Turbo, mais barato).
- **Vozes:** uma voz fixa por personagem, a mesma em todos os episódios. Anote o ID de cada voz na bíblia.
- **Legenda:** `falantes` com o nome de cada personagem; `final` com "EP. X AMANHÃ" ou "PARTE 2".
- **Música:** trilha de suspense baixa (volume 0.3) e uma batida forte no cliffhanger.
- **Custo por episódio de 45 s (fal.ai):** cerca de R$ 8 a R$ 15. Diga o valor antes de gerar.
- **Título do episódio** no começo: `titulo` com "EP. 1 · O SEGREDO".

## Exemplo de frase
> "Faz uma série de drama de 5 episódios: uma faxineira descobre que o patrão milionário é o pai que abandonou ela. Episódio 1 termina quando ela acha a foto dela criança na gaveta dele."

## Copy suja (passa pelo `copy/orquestrador.md`)
**Ganchos prontos:**
- "Ela limpava a casa do homem que abandonou ela."
- "No episódio de hoje, a mentira de 20 anos cai."
- "Ele não sabia quem era a faxineira. Até hoje."

**Texto na tela:** EP. 1 · O SEGREDO DA GAVETA

**CTA:** Segue pra ver o EP. 2 amanhã. Ele vai descobrir.
