# Instruções do rats-cursors

Consulte o AGENTS.md do ecossistema rats e o [registro de decisões](docs/architecture/decisoes.md). Em um clone independente, use a [documentação do projeto](docs/index.md).

Trabalhe em worktree separado, com branch de implementação baseada em `origin/develop`. Publique via PR para `develop` e revise o diff do commit candidato. A integração exige os checks de catálogo e documentação, com zero aprovações de terceiros. Promova versões estáveis para `main` por PR aprovado.

Ao editar um cursor, preserve o identificador e mantenha o hotspot no SVG e em `catalog.json`. Valide o catálogo, regenere a prancha e compile a documentação conforme as [instruções de contribuição](docs/development/contributing.md). Salve prompts de implementação em `prompts/` e sincronize os Markdown e diretórios com o Drive do ecossistema.
