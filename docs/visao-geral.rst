Visão geral
===========

O que é este módulo?
--------------------

O **SME-SIGLA-BFF** (Backend for Frontend) é a camada intermediária que os frontends da SIGLA usam para consultar dados de **servidores** e **unidades educacionais** mantidos no **LOCUS-BACKEND**.

Em termos simples: o frontend não fala direto com o LOCUS. Ele chama o BFF; o BFF autentica a chamada ao LOCUS com API key, **repassa os filtros** (query params) e devolve a resposta — status e corpo — sem guardar esses dados em banco próprio.

Para que serve?
---------------

O sistema permite que a equipe e os frontends da SIGLA:

- **Consultem servidores ativos** cadastrados no LOCUS
- **Consultem servidores vacanciados** no LOCUS
- **Consultem unidades educacionais** no LOCUS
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
     - Consome os endpoints de servidores e unidades educacionais
   * - **LOCUS-BACKEND**
     - Fonte da verdade dos dados de servidores e unidades
   * - **Demais microsserviços SIGLA**
     - Compartilham o mesmo padrão de JWT (``JWT_SIGNING_KEY``)

O BFF é a **porta de entrada** dos frontends para dados do LOCUS, isolando credenciais e contratos HTTP.

Exemplo prático do dia a dia
----------------------------

Imagine o seguinte cenário:

1. Um analista abre a tela de consulta de **servidores ativos** no frontend.
2. O frontend envia ``GET /servidores-ativos/?nome=Maria`` para o BFF (com JWT, se aplicável).
3. O BFF monta a chamada ao LOCUS em ``/api/v1/servidores-ativos/`` com os mesmos params e o header de API key.
4. O LOCUS responde com a lista filtrada; o BFF **devolve o mesmo status e corpo**.
5. Se a URL do LOCUS não estiver configurada, o BFF responde ``503`` avisando que o serviço upstream não está disponível.

Fluxo resumido
--------------

.. code-block:: text

   Frontend
      |
      |  GET /servidores-ativos/?...
      |  GET /servidores-vacanciados/?...
      |  GET /unidades-educacionais/?...
      v
   SME-SIGLA-BFF
      |
      |  LocusClient + API key
      |  (headers mascarados nos logs)
      v
   LOCUS-BACKEND
      /api/v1/servidores-ativos/
      /api/v1/servidores-vacanciados/
      /api/v1/unidades-educacionais/

Tecnologias utilizadas (referência rápida)
------------------------------------------

Para quem precisa de contexto técnico sem entrar no código:

- **Django** — framework web que estrutura o projeto
- **Django REST Framework** — expõe a API consumida pelo frontend
- **SimpleJWT** — autenticação JWT alinhada aos demais microsserviços
- **requests** — cliente HTTP para o LOCUS-BACKEND
- **django-cors-headers** — liberação de origem para os frontends
- **python-dotenv** — leitura de variáveis de ambiente
