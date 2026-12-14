"""Configuração do Sphinx para o SME-SIGLA-BFF."""

project = "SME-SIGLA-BFF"
author = "SME - SIGLA"
copyright = "2026, SME - SIGLA"

extensions: list[str] = []

templates_path = ["_templates"]
exclude_patterns = ["_build", "Thumbs.db", ".DS_Store"]

language = "pt_BR"

html_theme = "alabaster"

html_theme_options = {
    "description": (
        "Documentação do Backend for Frontend (BFF) da SIGLA."
    ),
    "github_button": False,
}
