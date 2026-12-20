# Decisões e arquitetura

## Direção aprovada

A conversa [Definição de cursor desktop](https://chatgpt.com/c/6b271e8e-0cc4-83e8-aea8-cddab89fe2b0) registra em 20/12/2026 a aprovação para produzir o catálogo de 52 cursores em oito grupos no estilo Oreo-inspired. A assinatura é a gota assimétrica sem haste, com volume em carvão e contorno arredondado creme. Dourado sinaliza processamento. A margem de referência é 4 unidades, com contornos de 2 e símbolos internos de 3 sujeitos a correção óptica.

## Contrato implementado

- `catalog.json` contém o tamanho da grade, a sequência dos grupos e o catálogo ordenado. Cada entrada registra ID numérico, grupo, nome canônico, título e hotspot inteiro.
- `cursors/` contém as fontes vetoriais. Cada SVG é autocontido e repete o hotspot nos atributos `data-hotspot-x` e `data-hotspot-y`. As fontes de processamento são quadros estáticos.
- `scripts/` valida o contrato e gera a prancha. As falhas de validação identificam o arquivo e a propriedade pertinente.
- `docs/` é compilado com Sphinx e MyST. O workflow documenta o desenvolvimento em `develop/` e reserva `v<versão>/` para publicações estáveis a partir de `main`.

O recorte atual entrega apenas o material-fonte. A conversa registra variantes, aliases, exportação e integração com `rats-assets`, `rats-theme`, `rats-input`, `rats-config`, `rats-widgets` e `rats-desktop` como etapas posteriores.

## Revisão visual

A conversa recuperada trouxe a especificação textual e os estudos de processamento. A comparação direta com a imagem da última prancha aprovada aguarda acesso à imagem original.
