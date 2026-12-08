Regras de negócio
=================

Esta seção descreve as **regras que o BFF aplica** ao proxyar chamadas para o LOCUS-BACKEND.

Papel do BFF
------------

O BFF **não é a fonte da verdade** dos dados de servidores e unidades educacionais. Ele:

- Recebe o GET do frontend
- Repassa **todos** os query params ao LOCUS
- Devolve o **status HTTP** e o **corpo JSON** retornados pelo LOCUS
- Não persiste esses resultados em banco local

Configuração obrigatória do LOCUS
---------------------------------

Para os endpoints de proxy funcionarem:

1. ``LOCUS_API_URL`` precisa estar definido (URL base do LOCUS-BACKEND).
2. ``LOCUS_API_KEY`` deve conter a chave aceita pelo LOCUS.
3. ``API_KEY_HEADER`` define o nome do header (padrão: ``X-API-Key``).

Se ``LOCUS_API_URL`` estiver vazio, o cliente HTTP levanta erro e as views respondem:

- Status: ``503 Service Unavailable``
- Corpo: ``{"detail": "LOCUS_API_URL não configurado"}``

Repasse de query params
-----------------------

Todos os parâmetros da query string do frontend são encaminhados ao LOCUS.

Quando o Django entrega um ``QueryDict`` (múltiplos valores na mesma chave), o BFF **normaliza** os params:

- Um único valor → enviado como valor simples
- Vários valores na mesma chave → enviados como lista

Assim filtros do frontend (nome, código, paginação, etc.) chegam intactos ao LOCUS.

Endpoints e caminhos upstream
-----------------------------

.. list-table:: Mapeamento BFF → LOCUS
   :header-rows: 1
   :widths: 35 65

   * - Endpoint do BFF
     - Caminho no LOCUS
   * - ``GET /servidores-ativos/``
     - ``GET /api/v1/servidores-ativos/``
   * - ``GET /servidores-vacanciados/``
     - ``GET /api/v1/servidores-vacanciados/``
   * - ``GET /unidades-educacionais/``
     - ``GET /api/v1/unidades-educacionais/``

O BFF **não altera** o significado dos filtros: regras de negócio de listagem, ordenação e paginação ficam no LOCUS.

Resposta ao cliente
-------------------

- Em sucesso ou erro retornado pelo LOCUS, o BFF propaga o **mesmo status** e o JSON do corpo (quando houver conteúdo).
- Resposta sem corpo do LOCUS vira ``{}`` no BFF.
- Timeout padrão da chamada HTTP ao LOCUS: **30 segundos**.

Autenticação
------------

- O DRF está configurado com ``JWTStatelessUserAuthentication`` (SimpleJWT).
- A permissão padrão atual é ``AllowAny`` (o endpoint pode ser chamado sem usuário autenticado, salvo restrições futuras ou no gateway).
- A chave ``JWT_SIGNING_KEY`` deve ser a **mesma** usada pelos demais microsserviços do ambiente, para tokens emitidos em um serviço serem aceitos em outro.

Logs e proteção de segredos
---------------------------

Nas chamadas ao LOCUS, os logs registram URL, params, timeout e headers. O valor do header de API key é **mascarado** (apenas os três primeiros caracteres + ``****``), para não vazar a chave em arquivos de log.

Healthcheck
-----------

``GET /health`` responde ``{"status": "ok"}`` com status ``200``. Serve para probes de infraestrutura e não chama o LOCUS.
