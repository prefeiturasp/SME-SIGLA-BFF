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

É onde ficam os **módulos de negócio**. Cada subpasta é um app Django com responsabilidade bem definida. O ``settings`` adiciona ``apps/`` ao ``sys.path``, então os pacotes são importados como ``core``, ``locus`` e ``alvo`` (não ``apps.core``).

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

**O que faz:** É o **coração** do BFF. Faz proxy das consultas de servidores
e do histórico de atualizações para o LOCUS-BACKEND.

**Para que serve:**

- Expor a rota unificada ``/api/v1/locus/servidores/?status=ATIVO|VACANCIADO``
- Expor ``GET /api/v1/locus/servidores/opcoes/``
- Expor o detalhe e o PATCH ``/api/v1/locus/servidores/{rf}/``
- Expor ``POST /api/v1/locus/servidores/{rf}/reativar/``
- Expor ``GET``/``POST`` em ``/api/v1/locus/servidores/{rf}/historico-atualizacoes/``
- Repassar ``status`` e demais query params ao LOCUS
- Autenticar no LOCUS com API key e JWT do usuário (via ``http_client`` do sigla-sdk)

**Principais partes internas:**

.. list-table:: Módulos do app locus
   :header-rows: 1
   :widths: 40 60

   * - Subpasta / arquivo
     - Função
   * - ``urls.py``
     - Agrega rotas de servidores
   * - ``servidores/urls.py``
     - Rotas de listagem, opções, detalhe por RF, reativação e histórico
   * - ``servidores/views.py``
     - ``ServidoresViewSet`` (``list``, ``retrieve``, ``partial_update``
       + actions ``opcoes``, ``reativar`` e ``historico-atualizacoes``)
   * - ``servidores/services.py``
     - ``ServidoresService`` (``listar``, ``listar_opcoes``, ``buscar_por_rf``,
       ``atualizar_por_rf``, ``reativar_por_rf``,
       ``listar_historico_atualizacoes``, ``criar_historico_atualizacao``)
   * - ``servidores/exceptions.py``
     - ``LocusServiceError``
   * - ``tests/``
     - Testes do proxy de servidores e histórico

**Exemplos:**

- Listagem: ``GET /api/v1/locus/servidores/?status=ATIVO&search=Ana`` →
  LOCUS ``GET /api/v1/servidores/`` com os mesmos params.
- Detalhe/PATCH: ``GET|PATCH /api/v1/locus/servidores/{rf}/`` →
  LOCUS ``/api/v1/servidores/{rf}/``.
- Reativar: ``POST /api/v1/locus/servidores/{rf}/reativar/`` →
  LOCUS ``POST /api/v1/servidores/{rf}/reativar/``.
- Histórico: ``GET|POST /api/v1/locus/servidores/{rf}/historico-atualizacoes/`` →
  LOCUS ``/api/v1/servidores/{rf}/historico-atualizacoes/``.

``apps/alvo/``
~~~~~~~~~~~~~~

**O que faz:** Faz proxy das rotas do frontend ALVO para os microsserviços
do ALVO. Há uma subpasta por microsserviço, montada em
``/api/v1/alvo/<microsserviço>/``
(concursos fica direto em ``/api/v1/alvo/concursos/``).

**Para que serve:**

- Expor ``/api/v1/alvo/processos-convocacao/`` (listagem, filtros,
  criação, detalhe, edição, passo e cargos)
- Expor ``GET /api/v1/alvo/escolha/vagas-escolas/``
- Expor ``/api/v1/alvo/candidatos/habilitados/`` (buscas, convocar e
  desconvocar)
- Expor ``GET /api/v1/alvo/concursos/``
- Repassar todos os query params e devolver o status e o corpo do
  microsserviço
- Autenticar em cada microsserviço com a sua API key e o JWT do usuário
  (via ``http_client`` do sigla-sdk)

**Principais partes internas:**

.. list-table:: Módulos do app alvo
   :header-rows: 1
   :widths: 40 60

   * - Subpasta / arquivo
     - Função
   * - ``urls.py``
     - Monta um prefixo ``alvo/<microsserviço>/`` por microsserviço
   * - ``services.py``
     - ``AlvoService``: base que lê ``<NOME>_API_URL``/``<NOME>_API_KEY``
       do settings e repassa a chamada (``_repassar``)
   * - ``views.py``
     - ``responder_do_ms``: devolve a resposta do microsserviço e converte
       falhas em ``400``
   * - ``exceptions.py``
     - ``AlvoServiceError`` (base das exceções de cada microsserviço)
   * - ``<microsserviço>/``
     - ``exceptions.py``, ``services.py``, ``urls.py`` e ``views.py``
   * - ``processos_convocacao/views.py``
     - ``ProcessosConvocacaoViewSet`` (``list``, ``retrieve``, ``create``,
       ``partial_update`` + actions ``filtros``, ``passo`` e ``cargos``;
       lookup por ``uuid``)
   * - ``processos_convocacao/serializers.py``
     - Corpos das escritas, só para o OpenAPI
   * - ``concurso/views.py``
     - ``ConcursosViewSet`` (``list``)
   * - ``escolha/views.py``
     - ``VagasEscolasViewSet`` (``list``)
   * - ``candidatos/views.py``
     - ``HabilitadosViewSet`` (``list`` + buscas por tipo de escolha,
       ``convocar`` e ``desconvocar``)
   * - ``tests/``
     - Testes da base, da estrutura, de concursos e de processos de
       convocação

.. list-table:: Microsserviços do ALVO
   :header-rows: 1
   :widths: 22 22 28 28

   * - Microsserviço
     - Pasta
     - Prefixo no BFF
     - Variáveis
   * - MS-ProcessosConvocacao
     - ``processos_convocacao``
     - ``alvo/processos-convocacao/``
     - ``PROCESSOS_CONVOCACAO_API_URL``/``_API_KEY``
   * - MS-ProcessosConcursos
     - ``concurso``
     - ``alvo/``
     - ``CONCURSOS_API_URL``/``_API_KEY``
   * - MS-Candidatos
     - ``candidatos``
     - ``alvo/candidatos/``
     - ``CANDIDATOS_API_URL``/``_API_KEY``
   * - MS-ImportaArquivos
     - ``importa_arquivos``
     - ``alvo/importa-arquivos/``
     - ``IMPORTACAO_ARQUIVOS_API_URL``/``_API_KEY``
   * - MS-Escolha
     - ``escolha``
     - ``alvo/escolha/``
     - ``ESCOLHAS_API_URL``/``_API_KEY``
   * - MS-Agenda
     - ``agenda``
     - ``alvo/agenda/``
     - ``AGENDA_API_URL``/``_API_KEY``
   * - MS-AdminUsuarios
     - ``admin_usuarios``
     - ``alvo/admin-usuarios/``
     - ``ADMIN_USUARIOS_API_URL``/``_API_KEY``
   * - MS-Relatorios
     - ``relatorios``
     - ``alvo/relatorios/``
     - ``RELATORIOS_API_URL``/``_API_KEY``

Por enquanto só ``processos_convocacao`` e ``concurso`` expõem
rotas; nas demais pastas o ``urls.py`` está vazio e o service já está
configurado.

**Exemplo:** ``GET /api/v1/alvo/processos-convocacao/?page=1&page_size=10``
→ MS-ProcessosConvocacao ``GET /api/v1/processos-convocacao/?page=1&page_size=10``.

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
     - Apps, CORS, JWT, LOCUS, microsserviços do ALVO, Elastic APM, logging JSON (sigla-sdk)
   * - ``settings_test.py``
     - Configuração usada pelos testes automatizados
   * - ``urls.py``
     - Inclui rotas de ``core``, ``locus`` e ``alvo``; fora de ``local``, prefixa com ``MS_PATH`` (padrão ``/sme-sigla-bff``)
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
- ``GET /api/v1/locus/servidores/opcoes/`` — Proxy das opções dos campos de seleção no LOCUS
- ``GET /api/v1/locus/servidores/{rf}/`` — Proxy do detalhe do servidor no LOCUS
- ``PATCH /api/v1/locus/servidores/{rf}/`` — Proxy da atualização parcial no LOCUS
- ``POST /api/v1/locus/servidores/{rf}/reativar/`` — Proxy da reativação no LOCUS
- ``GET /api/v1/locus/servidores/{rf}/historico-atualizacoes/`` — Lista históricos do servidor
- ``POST /api/v1/locus/servidores/{rf}/historico-atualizacoes/`` — Cria histórico do servidor
- ``GET /api/v1/alvo/processos-convocacao/`` — Proxy da listagem de processos de convocação
- ``GET /api/v1/alvo/processos-convocacao/filtros/`` — Proxy dos filtros da listagem
- ``POST /api/v1/alvo/processos-convocacao/`` — Proxy da criação de processo
- ``GET /api/v1/alvo/processos-convocacao/{uuid}/`` — Proxy do detalhe
- ``PATCH /api/v1/alvo/processos-convocacao/{uuid}/`` — Proxy da edição
- ``PATCH /api/v1/alvo/processos-convocacao/{uuid}/passo/`` — Proxy do passo
- ``GET /api/v1/alvo/concursos/`` — Proxy da listagem de concursos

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
