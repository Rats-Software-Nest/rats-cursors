# Contribuição e validação

Use Python 3.12 no Linux. A renderização e a compilação Xcursor usam `libcairo2`, `libxcursor1` e `x11-apps` no Ubuntu. Use o arquivo local da Monaspice Xe Nerd Font Mono para reproduzir os rótulos da prancha.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt -r docs/requirements.txt
python scripts/validate.py
PYTHONPATH=scripts python -m unittest discover -s tests
python scripts/xcursor.py
python scripts/xcursor.py --static --output dist/xcursor-static
python scripts/board.py --font "$(fc-match -f '%{file}' 'MonaspiceXe Nerd Font Mono')"
sphinx-build -W --keep-going -b html docs docs/_build/html
```

O validador compara os SVGs com o catálogo e verifica a grade, a paleta, os hotspots, as margens e os desenhos distintos nos sete tamanhos definidos para a família. Se o cursor tiver uma versão em `small/`, atualize os dois arquivos. Após mudar um desenho, abra a prancha e confira a função, a orientação e a legibilidade de cada item editado. O relatório de falha identifica a propriedade que precisa de correção. A compilação relê com libXcursor os sete tamanhos de cada cursor para verificar dimensões, ordem, hotspots, transparência e, em animações, duração dos quadros.

Abra PR para `develop` a partir do worktree de implementação. Revise o diff e confira os checks **Catálogo SVG** e **Documentação** antes do merge. A política vigente do ecossistema permite revisão pelo próprio autor.

## Publicar uma versão estável

Registre o número em `VERSION` e a seção correspondente em `docs/changelog.md`. Promova `develop` para `main` por PR com os checks obrigatórios. O workflow **Release** compila os quatro pacotes, verifica os arquivos enviados ao rascunho e publica a tag no commit promovido. **Distribution** baixa os arquivos publicados e confere os hashes.

Uma nova execução pode completar um rascunho com o mesmo commit e com arquivos idênticos. Se um arquivo divergir ou a tag apontar para outro commit, a execução interrompe a publicação para revisão do mantenedor.
