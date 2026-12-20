# Contribuição e validação

Use Python 3.12 no Linux. A renderização precisa da biblioteca Cairo do sistema, disponível no Ubuntu no pacote `libcairo2`. Use o arquivo local da Monaspice Xe Nerd Font Mono para reproduzir os rótulos da prancha.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt -r docs/requirements.txt
python scripts/validate.py
python scripts/board.py --font "$(fc-match -f '%{file}' 'MonaspiceXe Nerd Font Mono')"
sphinx-build -W --keep-going -b html docs docs/_build/html
```

O validador compara os SVGs com o catálogo e verifica a grade, a paleta, os hotspots, as margens e os desenhos distintos nos sete tamanhos definidos para a família. Após mudar um desenho, abra a prancha e confira a função, a orientação e a legibilidade de cada item editado. O relatório de falha indica a propriedade que precisa de correção.

Abra PR para `develop` a partir do worktree de implementação. Revise o diff e confira os checks **Catálogo SVG** e **Documentação** antes do merge. A política vigente do ecossistema permite revisão pelo próprio autor.
