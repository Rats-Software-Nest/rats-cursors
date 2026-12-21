# Gerar variantes e pacotes Xcursor

Parta dos 52 SVGs canônicos já integrados à `develop`. Consulte a [especificação de cursores](https://chatgpt.com/c/6b271e8e-0cc4-83e8-aea8-cddab89fe2b0) e preserve desenhos, identificadores e hotspots da fonte. Gere as quatro variantes com espelhamento seletivo. Preserve a leitura dos distintivos, do texto e das direções semânticas.

Compile um pacote Xcursor por variante. Inclua 16, 24, 32, 48, 64, 96 e 128 px em cada cursor, com aliases locais. Anime os três estados de processamento com 24 quadros por segundo e hotspot constante. Ofereça a compilação correspondente com movimento reduzido. Verifique os binários com libXcursor, confirme os hotspots em todos os tamanhos e quadros, valide o conteúdo dos arquivos e publique os pacotes e os SVGs derivados como artefatos da CI.

Trabalhe em worktree a partir da `develop` atualizada. Compile Sphinx com MyST, sincronize os Markdown e diretórios do projeto no Drive e publique por PR para `develop`. Revise o diff publicado e integre após a confirmação dos requisitos e dos checks obrigatórios.
