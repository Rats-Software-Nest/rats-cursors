from pathlib import Path

project = "rats-cursors"
release = (Path(__file__).resolve().parents[1] / "VERSION").read_text(encoding="utf-8").strip()
language = "pt_BR"
extensions = ["myst_parser"]
html_theme = "alabaster"
html_static_path = ["_static"]
html_css_files = ["rats-original.css"]
templates_path = ["_templates"]
exclude_patterns = ["_build"]
