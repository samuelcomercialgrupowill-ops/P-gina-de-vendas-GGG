# Engenharia reversa: 9 vídeos do Instagram

## Os 7 formatos

| # | Formato | Exemplo | Duração | CTA |
|---|---|---|---|---|
| 1 | **Provocação + tipografia animada** (o espectador é ofendido de leve, depois vem a promessa) | DgXuUu1yMAk "Fica aí sentado" | 53s | Comenta PROMPT + segue |
| 2 | **Preço na cara** (anúncio que abre com o preço e mostra o passo a passo em tela de app) | DfkozepAPO1 "R$97 Máquina de Criativos" | 30s | Toca em Saiba mais |
| 3 | **Desqualificação** ("se isso já te trava, não é pra você") | DfBSy_CAQGX "R$60 por criativo" | 52s | Saiba mais |
| 4 | **Bastidores do fluxo** (o resultado bonito primeiro, depois como foi feito: prompt → código → vídeo) | DbTxeqsBWST (Claude Code + Remotion, estilo Vox) | 75s | Comenta VOX |
| 5 | **Barra de prompt ao vivo** (mostra uma animação e troca o que está nela digitando um comando) | Det3bEqtRh2 (Higgsfield MCP + Claude) | 54s | Comenta VOX |
| 6 | **Micro-história editorial** (fato curioso em 9s, visual de colagem em papel, CTA fixo no rodapé) | DgHsv1EBOg- "Her novel…" | 10s | Comenta CLAUDE |
| 7 | **Aula de termos** (cada efeito é mostrado no instante em que é falado). **É o que mais viraliza** | DgYcC5wt-PO "termos de motion" | 54s | Salva + comenta |
| 7b | **"Feito sem After Effects"** (iPhone 3D, código na tela, tudo sincronizado com a batida). **Viralizando** | DfEfhA5xW71 (Claude + Blender) | 47s | Comenta UGOKI |
| – | Anúncio institucional com animação de interface de app (calculadora) | DeKsH6xP0JH | 22s | Calcule agora |

**O que todos têm em comum:** voz de IA firme, tela escura com UMA cor de destaque (vermelho, verde neon ou amarelo), elemento novo a cada 0,8–2s, um efeito sonoro em cada movimento e o CTA "comenta PALAVRA" com resposta automática no direct.

## Comandos de animação (os termos que tiram a cara de amador)

Esses comandos estão no DgYcC5wt-PO. O DeKsH6xP0JH não mostra nenhum prompt: é só um anúncio de calculadora.

**Movimento**
- **Easing (ease in-out):** o objeto acelera e freia, como um objeto de verdade.
- **Motion blur:** rastro que mostra velocidade.
- **Pullback:** a câmera começa colada num detalhe e recua até revelar tudo.
- **Parallax:** camadas em velocidades diferentes, o que cria profundidade.

**Transições**
- **Match cut:** a forma de uma cena continua na próxima (círculo vira botão).
- **Track matte:** o texto vira janela para outra cena.
- **Wipe:** uma cena empurra a outra.
- **Glitch:** o corte picota para marcar a virada.

**Texto**
- **Mask reveal:** a palavra surge de trás de uma linha.
- **Split text:** palavra por palavra, no tempo da voz (vem da transcrição com o tempo de cada palavra).

**Acabamento**
- **Grain:** tira a cara de digital.
- **Glow:** destaca o que importa.
- **SFX:** um som em cada movimento.

### Prompt pronto (para colar no Claude)
```
Anima esse roteiro em vídeo vertical 1080x1920, fundo preto com grid sutil e UMA cor de destaque (#FF6A3D).
Sincroniza cada palavra-chave com o tempo exato da narração (split text).
Movimento: ease in-out em tudo, motion blur nos movimentos rápidos, parallax em 3 camadas.
Transições entre cenas: match cut quando a forma continuar, wipe ou glitch nas viradas.
Texto: mask reveal nos títulos, palavra-chave com glow.
Acabamento: grain leve no vídeo todo, um whoosh/click/pop em cada elemento que entra.
Nenhuma cena parada por mais de 1 segundo.
```

## Como usar cada formato no Corte Pronto

1. **Provocação** ("Fica aí rolando o feed enquanto alguém posta o corte da live que você assistiu"). Combina com o quiz ("a conta que ninguém faz").
2. **Preço na cara** ("R$37. Cola o link da live e a IA corta, legenda e edita"). Checklist animado.
3. **Desqualificação** ("Se você não tem 30 minutos por dia, esse vídeo não é pra você").
4. **Bastidores** (o corte pronto primeiro, depois: link → transcrição → corte → legenda).
5. **Barra de prompt** (o Bônus 4: digita "legenda amarela, zoom quando ele grita" e o vídeo muda na hora).
6. **Micro-história** (10s: "Esse corte de 40s deu 2 milhões de views. Ninguém abriu o CapCut"). Comenta CORTE.
7. **Aula de termos** ("5 efeitos que todo corte viral usa", com zoom, legenda palavra por palavra e SFX demonstrados). Gera salvamento, que é o sinal mais forte do algoritmo.
