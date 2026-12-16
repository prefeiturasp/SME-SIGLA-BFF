Estrutura do projeto
====================

Esta seção explica **cada pasta do repositório** e o papel de cada módulo dentro de ``apps/``.

Visão da árvore principal
-------------------------

.. code-block:: text

   SME-SIGLA-BFF/
   ├── apps/              # Módulos de negócio (Django apps)
   ├── config/            # Configurações do projeto Django
   ├── docs/              # Documentação Sphinx (este material)
   ├── requirements/      # Dependências Python por ambiente
   ├── manage.py          # Ponto de entrada do Django
   ├── Dockerfile         # Imagem Docker da API
   ├── docker-compose.yml # Ambiente local (API)
   └── Makefile           # Comandos úteis de desenvolvimento

Pasta ``apps/``
---------------

É onde ficam os **módulos de negócio**. Cada subpasta é um app Django com responsabilidade bem definida. O ``settings`` adiciona ``apps/`` ao ``sys.path``, então os pacotes são importados como ``core`` e ``locus`` (não ``apps.core``).

``apps/core/``
~~~~~~~~~~~~~~

**O que faz:** Fornece utilitários e endpoints transversais do BFF.

**Para que serve:**

- Healthcheck (``GET /health``)
- Mascaramento de API key e Authorization em logs HTTP (``mascarar_headers``)

**Principais partes internas:**

.. list-table:: Módulos do app core
   :header-rows: 1
   :widths: 35 65

   * - Subpasta / arquivo
     - Função
   * - ``views.py``
     - View ``health``
   * - ``urls.py``
     - Rota ``/health``
   * - ``http_log.py``
     - Utilitário ``mascarar_headers``
   * - ``tests/``
     - Testes de health e mascaramento

**Analogia:** É a "caixa de ferramentas" comum — saúde do serviço e cuidado com segredos nos logs.

``apps/locus/``
~~~~~~~~~~~~~~~

**O que faz:** É o **coração** do BFF. Faz proxy das consultas de servidores para o LOCUS-BACKEND.

**Para que serve:**

- Expor a rota unificada ``/api/v1/locus/servidores/?status=ATIVO|VACANCIADO``
- Traduzir ``status`` para o path correspondente no LOCUS
- Autenticar no LOCUS com API key e JWT do usuário (via ``http_client`` do sigla-sdk)

**Principais partes internas:**

.. list-table:: Módulos do app locus
   :header-rows: 1
   :widths: 40 60

   * - Subpasta / arquivo
     - Função
   * - ``urls.py``
     - Agrega rotas de servidores
   * - ``servidores/``
     - Views, services, exceptions e urls
   * - ``tests/``
     - Testes do proxy de servidores

**Exemplo:** O frontend chama ``GET /api/v1/locus/servidores/?status=ATIVO&search=Ana``; o service remove ``status``, monta o path ``/api/v1/servidores-ativos/`` no LOCUS e executa o GET com ``http_client``.

Pasta ``config/``
-----------------

**O que faz:** Configurações centrais do projeto Django.

**Para que serve:**

.. list-table:: Arquivos de configuração
   :header-rows: 1
   :widths: 25 75

   * - Arquivo
     - Função
   * - ``settings.py``
     - Apps, CORS, JWT, LOCUS, Elastic APM, logging JSON (sigla-sdk)
   * - ``settings_test.py``
     - Configuração usada pelos testes automatizados
   * - ``urls.py``
     - Inclui rotas de ``core`` e ``locus``; fora de ``local``, prefixa com ``MS_PATH`` (padrão ``/sme-sigla-bff``)
   * - ``wsgi.py``
     - Ponto de entrada para servidores de produção (Gunicorn)

**Exemplo:** As variáveis ``LOCUS_API_URL`` e ``LOCUS_API_KEY`` em ``settings.py`` dizem ao BFF onde está o LOCUS e como se autenticar.

Pasta ``requirements/``
-----------------------

**O que faz:** Lista as **dependências Python** do projeto, separadas por ambiente.

**Para que serve:**

.. list-table:: Arquivos de dependências
   :header-rows: 1
   :widths: 25 75

   * - Arquivo
     - Conteúdo
   * - ``base.txt``
     - Dependências essenciais (Django, DRF, JWT, CORS, sigla-sdk, elastic-apm)
   * - ``local.txt``
     - Desenvolvimento (pytest, ruff, Sphinx)
   * - ``production.txt``
     - Produção (gunicorn)

Pasta ``docs/``
---------------

**O que faz:** Contém esta documentação em formato reStructuredText (``.rst``) e a configuração do Sphinx.

**Para que serve:** Gerar o site HTML de documentação com ``make docs`` ou ``sphinx-build``.

Arquivos na raiz
----------------

.. list-table:: Arquivos na raiz do projeto
   :header-rows: 1
   :widths: 25 75

   * - Arquivo
     - Função
   * - ``manage.py``
     - Comando Django (servidor, checks, etc.)
   * - ``docker-compose.yml``
     - Sobe a API na porta 8001
   * - ``Dockerfile``
     - Constrói a imagem Docker da API (Gunicorn)
   * - ``Makefile``
     - Atalhos: testes, lint, cobertura e documentação
   * - ``README.md``
     - Visão técnica rápida e instruções de execução
   * - ``env.example``
     - Modelo das variáveis de ambiente

API — endpoints principais (referência)
---------------------------------------

- ``GET /health`` — Healthcheck
- ``GET /api/v1/locus/servidores/?status=ATIVO`` — Proxy para servidores ativos no LOCUS
- ``GET /api/v1/locus/servidores/?status=VACANCIADO`` — Proxy para servidores vacanciados no LOCUS

Comandos úteis
--------------

.. list-table:: Comandos do Makefile
   :header-rows: 1
   :widths: 25 75

   * - Comando
     - Finalidade
   * - ``make install``
     - Instala ``requirements/local.txt``
   * - ``make runserver``
     - Sobe o servidor de desenvolvimento
   * - ``make test``
     - Executa a suíte de testes
   * - ``make coverage``
     - Testes com relatório de cobertura
   * - ``make lint`` / ``make format``
     - Verifica ou formata o código com Ruff
   * - ``make docs``
     - Gera a documentação HTML (Sphinx)
