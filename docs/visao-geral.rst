Visão geral
===========

O que é este módulo?
--------------------

O **SME-SIGLA-BFF** (Backend for Frontend) é a camada intermediária que os frontends da SIGLA usam para consultar dados de **servidores** mantidos no **LOCUS-BACKEND** e dados de **processos de convocação** mantidos nos **microsserviços do ALVO**.

Em termos simples: o frontend não fala direto com o LOCUS. Ele chama o BFF; o BFF autentica a chamada ao LOCUS com API key (e repassa o JWT do usuário quando houver), **repassa os filtros** (query params) e devolve a resposta — sem guardar esses dados em banco próprio.

Para que serve?
---------------

O sistema permite que a equipe e os frontends da SIGLA:

- **Consultem servidores ativos ou vacanciados** no LOCUS por uma rota unificada
- **Abram e atualizem o cadastro** de um servidor pelo registro funcional
- **Reativem um servidor vacanciado** pelo RF
- **Consultem e registrem o histórico de atualizações** de um servidor pelo RF
- **Listem processos de convocação e os filtros da listagem** no MS-ProcessosConvocacao
- **Reusem a autenticação JWT** já adotada nos demais microsserviços
- **Mantenham a API key do LOCUS** apenas no backend (não no navegador)
- **Verifiquem a saúde do serviço** via ``/health``

Onde ele se encaixa no ecossistema SIGLA?
-----------------------------------------

Este módulo **não trabalha sozinho**. Ele se integra com outros sistemas:

.. list-table:: Integrações do ecossistema
   :header-rows: 1
   :widths: 30 70

   * - Sistema
     - Papel no fluxo do BFF
   * - **Frontend SIGLA / LOCUS**
     - Consome os endpoints de servidores e histórico de atualizações
   * - **LOCUS-BACKEND**
     - Fonte da verdade dos dados de servidores e históricos
   * - **Microsserviços do ALVO**
     - Fonte da verdade dos processos de convocação, concursos, candidatos, escolhas, agenda e relatórios
   * - **Demais microsserviços SIGLA**
     - Compartilham o mesmo padrão de JWT (``JWT_SIGNING_KEY``) e do ``sigla-sdk``

O BFF é a **porta de entrada** dos frontends para dados do LOCUS, isolando credenciais e contratos HTTP.

Exemplo prático do dia a dia
----------------------------

Imagine o seguinte cenário:

1. Um analista abre a tela de consulta de **servidores ativos** no frontend.
2. O frontend envia ``GET /api/v1/locus/servidores/?status=ATIVO&search=Maria`` para o BFF (com JWT, se aplicável).
3. O BFF monta a chamada ao LOCUS em ``/api/v1/servidores/`` com os mesmos query params (incluindo ``status``), a API key e o JWT do usuário (via ``http_client`` do sigla-sdk).
4. O LOCUS responde com a lista filtrada; em sucesso o BFF devolve o JSON.
5. Ao registrar uma atualização cadastral, o frontend envia
   ``POST /api/v1/locus/servidores/{rf}/historico-atualizacoes/``; o BFF
   repassa o body ao LOCUS e devolve ``201`` em sucesso.
6. Para reativar um vacanciado, o frontend envia
   ``POST /api/v1/locus/servidores/{rf}/reativar/`` sem payload; o BFF
   chama o LOCUS e devolve o status e o corpo.
7. Se a listagem ou o histórico falharem no LOCUS (URL ausente, conexão ou
   HTTP de erro), o BFF responde ``400``. No detalhe, no PATCH e na
   reativação, o BFF devolve o status e o corpo do LOCUS.

Fluxo resumido
--------------

.. code-block:: text

   Frontend
      |
      |  GET  /api/v1/locus/servidores/?status=ATIVO|VACANCIADO&...
      |  GET|PATCH /api/v1/locus/servidores/{rf}/
      |  POST /api/v1/locus/servidores/{rf}/reativar/
      |  GET  /api/v1/locus/servidores/{rf}/historico-atualizacoes/
      |  POST /api/v1/locus/servidores/{rf}/historico-atualizacoes/
      v
   SME-SIGLA-BFF
      |
      |  http_client (sigla-sdk) + X-API-Key + JWT
      |  → LOCUS GET  /api/v1/servidores/?status=...&...
      |  → LOCUS GET|PATCH /api/v1/servidores/{rf}/
      |  → LOCUS POST /api/v1/servidores/{rf}/reativar/
      |  → LOCUS GET  /api/v1/servidores/{rf}/historico-atualizacoes/
      |  → LOCUS POST /api/v1/servidores/{rf}/historico-atualizacoes/
      v
   LOCUS-BACKEND

Tecnologias utilizadas (referência rápida)
------------------------------------------

Para quem precisa de contexto técnico sem entrar no código:

- **Django** — framework web que estrutura o projeto
- **Django REST Framework** — expõe a API consumida pelo frontend
- **SimpleJWT** — autenticação JWT alinhada aos demais microsserviços
- **sigla-sdk** — ``http_client``, correlation id e repasse do JWT
- **elastic-apm** — observabilidade no padrão dos demais MS
- **django-cors-headers** — liberação de origem para os frontends
- **python-dotenv** — leitura de variáveis de ambiente
