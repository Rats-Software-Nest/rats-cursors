# Decisões e arquitetura

## Direção aprovada

A conversa [Definição de cursor desktop](https://chatgpt.com/c/6b271e8e-0cc4-83e8-aea8-cddab89fe2b0) registra em 20/12/2026 a aprovação para produzir o catálogo de 52 cursores em oito grupos no estilo Oreo-inspired. A assinatura é a gota assimétrica sem haste, com volume em carvão e contorno arredondado creme. Dourado sinaliza processamento. A margem de referência é 4 unidades. Na 0.1.0, os contornos tinham 2 unidades e os símbolos internos, 3, sujeitos a correção óptica.

Em 21/12/2026, o mantenedor confirmou nesta sessão as quatro variantes do [PR #2](https://github.com/Rats-Software-Nest/rats-cursors/pull/2): Charcoal e Cream, cada uma para destros e canhotos.

Em 24/12/2026, o mantenedor escolheu, entre as prévias comparadas em 24 px, o contorno reforçado com desenho simplificado para tamanhos pequenos e as cores da marca:

- Carvão `#28211C` e creme `#EBDBB2`, os mesmos `fundo` e `texto` do rats Original v1. O dourado `#D79921` foi mantido.
- Contorno de 3,75 unidades, cerca de 1,4 px em 24 px. As formas foram reduzidas a 94% para preservar a margem.
- Distintivos maiores e invertidos, com fundo creme e símbolo carvão. `background-task` passa de oito para seis pontos. As barras de `row-resize`, `col-resize`, `cross`, `crosshair` e `crop` ficam mais largas.

## Contrato implementado

- `catalog.json` contém o tamanho da grade, a sequência dos grupos e o catálogo ordenado. Cada entrada registra ID numérico, grupo, nome canônico, título e hotspot inteiro.
- `cursors/` contém as fontes vetoriais. Cada SVG é autocontido e repete o hotspot nos atributos `data-hotspot-x` e `data-hotspot-y`. As fontes de processamento são quadros estáticos.
- `small/` contém os desenhos simplificados de 16 e 24 px, só para os cursores cujo detalhe se perde nesses tamanhos. Cada um repete o título e o hotspot do catálogo. Os demais tamanhos usam `cursors/`.
- `scripts/` valida o contrato, gera a prancha e compila Xcursor. Os metadados `data-role` nos SVGs marcam os elementos espelháveis, os distintivos e os elementos animados. A paleta e a orientação são aplicadas durante a geração.
- A rasterização converte a grade vetorial em PNG. O hotspot de um elemento espelhado tem coordenada horizontal `64 - x`. Cada coordenada é escalada pelo tamanho dividido por 64 e arredondada para o inteiro mais próximo, com metades para cima.
- A libXcursor relê os binários após a compilação. A validação compara dimensões, ordem, hotspots, máscaras alfa e duração dos quadros animados. Os arquivos .tar.gz preservam os aliases como links relativos.
- `docs/` é compilado com Sphinx e MyST. O workflow documenta o desenvolvimento em `develop/` e reserva `v<versão>/` para publicações estáveis a partir de `main`.

A compilação entrega quatro variantes vetoriais, temas Xcursor multiescala e pacotes de desenvolvimento. A integração com `rats-assets`, `rats-theme`, `rats-input`, `rats-config`, `rats-widgets` e `rats-desktop` segue para etapas posteriores.

## Revisão visual

O mantenedor aceitou a especificação textual como referência para integrar o catálogo inicial. [PR #1](https://github.com/Rats-Software-Nest/rats-cursors/pull/1)
