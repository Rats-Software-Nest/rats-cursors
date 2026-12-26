# Usar e conferir as fontes

Obtenha o catálogo no [repositório rats-cursors](https://github.com/Rats-Software-Nest/rats-cursors). Abra um SVG em `cursors/<grupo>/<identificador>.svg` em um navegador ou editor vetorial. Para 16 e 24 px, use o arquivo de mesmo nome em `small/<grupo>/` quando ele existir. O identificador, grupo e hotspot constam no [catálogo](../reference/catalog.md).

A prancha exibe cada fonte em 64 px e, ao lado, em 24 px sobre fundos escuro e claro. O par numérico indica o hotspot na grade original, com origem no canto superior esquerdo. Para aproximar um hotspot num raster de lado diferente, multiplique cada coordenada pelo lado em pixels dividido por 64, arredonde e confira o alinhamento.

![52 cursores organizados nos oito grupos, com hotspot e amostras em fundos escuro e claro](../_static/prancha.png)

O [guia Xcursor](xcursor.md) descreve os pacotes instaláveis e como ativá-los no desktop. A integração com o rats-desktop permanece uma etapa própria.
