# Compilar e instalar Xcursor

Cada variante é um tema Linux separado. Cada um dos 52 binários canônicos contém as imagens de 16, 24, 32, 48, 64, 96 e 128 px. O tamanho de referência do tema é 24 px.

| Variante | Nome do tema | Lateralidade |
| --- | --- | --- |
| Charcoal | `rats-original-charcoal` | Destros |
| Cream | `rats-original-cream` | Destros |
| Charcoal Left | `rats-original-charcoal-left` | Canhotos |
| Cream Left | `rats-original-cream-left` | Canhotos |

Charcoal usa carvão como preenchimento e creme como contorno. Cream troca esses dois papéis. O dourado dos cursores de processamento é preservado. As versões para canhotos espelham ponteiros, mãos e ferramentas marcados no SVG e reposicionam os distintivos. Setas direcionais, texto, rotação e a leitura dos símbolos dos distintivos mantêm seu sentido.

## Gerar os pacotes

Instale Python 3.12, Cairo, libXcursor e `xcursorgen`. Em Ubuntu, os pacotes de sistema são `libcairo2`, `libxcursor1` e `x11-apps`. O formato de entrada do compilador aceita um hotspot e um atraso por quadro. [Manual de xcursorgen no Ubuntu](https://manpages.ubuntu.com/manpages/noble/man1/xcursorgen.1.html)

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/xcursor.py
python scripts/xcursor.py --static --output dist/xcursor-static
```

Use um caminho novo em `--output` para recompilar. Em cada saída, `svg/` contém os 208 SVGs derivados e, em `small/`, os desenhos simplificados de cada variante, `themes/` contém os temas compilados e `packages/` reúne os quatro arquivos `.tar.gz` e o manifesto `SHA256SUMS`.

Na compilação padrão, `wait`, `progress` e `background-task` usam 24 quadros por tamanho, com um ciclo de 1.000 ms e hotspot fixo. A opção `--static` usa uma imagem por tamanho em todos os cursores e fornece os mesmos quatro temas para movimento reduzido. Escolha o pacote animado ou estático de cada variante para instalar.

Os artefatos `xcursor-pacotes`, `xcursor-pacotes-estaticos` e `xcursor-variantes-svg` ficam disponíveis nas [execuções de CI](https://github.com/Rats-Software-Nest/rats-cursors/actions/workflows/ci.yml).

## Instalar no perfil do usuário

O caminho da instalação precisa fazer parte da busca da libXcursor. No GNOME/X11 verificado, o diretório de temas do usuário é `~/.icons`. Verifique os pacotes na pasta que contém `SHA256SUMS` e extraia o tema desejado:

```sh
cd dist/xcursor/packages
sha256sum -c SHA256SUMS
mkdir -p "$HOME/.icons"
tar -xzf rats-original-charcoal.tar.gz -C "$HOME/.icons"
```

Selecione **rats Original Charcoal** na configuração de cursores do ambiente gráfico. Em uma sessão GNOME, o comando equivalente para tema e tamanho é:

```sh
gsettings set org.gnome.desktop.interface cursor-theme 'rats-original-charcoal'
gsettings set org.gnome.desktop.interface cursor-size 24
```

Se o tema já estiver em `~/.local/share/icons` e o X11 exibir uma seta genérica, adicione em `~/.icons` um link para a pasta do tema e selecione-o de novo. Reabra aplicativos que continuarem exibindo o cursor anterior.

Os aliases legados do tema apontam para os binários canônicos dentro de `cursors/`. Preserve os links simbólicos ao copiar um tema instalado. O tema declara Adwaita como herança para nomes ausentes.
