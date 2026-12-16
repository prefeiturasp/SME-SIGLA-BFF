Regras de negócio
=================

Esta seção descreve as **regras que o BFF aplica** ao proxyar chamadas para o LOCUS-BACKEND.

Papel do BFF
------------

O BFF **não é a fonte da verdade** dos dados de servidores. Ele:

- Recebe o GET do frontend na rota unificada de servidores
- Exige o parâmetro ``status`` (``ATIVO`` ou ``VACANCIADO``)
- Repassa os demais query params ao LOCUS (sem enviar ``status``)
- Chama o caminho correto no LOCUS conforme o ``status``
- Em falha de integração, responde ``500`` (não persiste dados em banco local)

Configuração obrigatória do LOCUS
---------------------------------

Para os endpoints de proxy funcionarem:

1. ``LOCUS_API_URL`` precisa estar definido (URL base do LOCUS-BACKEND).
2. ``LOCUS_API_KEY`` deve conter a chave aceita pelo LOCUS.
3. ``API_KEY_HEADER`` define o nome do header (padrão: ``X-API-Key``).

Se ``LOCUS_API_URL`` estiver vazio ou a chamada ao LOCUS falhar, o service levanta ``LocusServiceError`` e a view responde:

- Status: ``500 Internal Server Error``
- Corpo: ``{"detail": "..."}`` com a mensagem do erro

Parâmetro ``status``
--------------------

Na rota ``GET /api/v1/locus/servidores/``:

- ``status`` é **obrigatório**
- Valores aceitos: ``ATIVO`` e ``VACANCIADO``
- Valor ausente ou inválido → ``400 Bad Request``
- O ``status`` **não** é repassado ao LOCUS; o BFF só o usa para escolher o path upstream

Repasse de query params
-----------------------

Todos os parâmetros da query string do frontend, **exceto** ``status``, são encaminhados ao LOCUS.

Quando o Django entrega um ``QueryDict`` (múltiplos valores na mesma chave), o BFF **normaliza** os params:

- Um único valor → enviado como valor simples
- Vários valores na mesma chave → enviados como lista

Assim filtros do frontend (busca, paginação, etc.) chegam intactos ao LOCUS.

Endpoints e caminhos upstream
-----------------------------

A API pública do BFF é única. O LOCUS ainda expõe paths separados; o BFF traduz:

.. list-table:: Mapeamento BFF → LOCUS
   :header-rows: 1
   :widths: 45 55

   * - Endpoint do BFF
     - Caminho no LOCUS
   * - ``GET /api/v1/locus/servidores/?status=ATIVO``
     - ``GET /api/v1/servidores-ativos/``
   * - ``GET /api/v1/locus/servidores/?status=VACANCIADO``
     - ``GET /api/v1/servidores-vacanciados/``

O BFF **não altera** o significado dos filtros restantes: regras de listagem, ordenação e paginação ficam no LOCUS.

Resposta ao cliente
-------------------

- Em sucesso, o BFF devolve o JSON retornado pelo LOCUS (corpo vazio vira ``{}``).
- Em erro de conexão, HTTP ≥ 400 do LOCUS ou URL não configurada → ``500`` com ``LocusServiceError``.
- Timeout padrão da chamada HTTP ao LOCUS: **30 segundos**.

Autenticação
------------

- O DRF está configurado com ``JWTStatelessUserAuthentication`` (SimpleJWT).
- A permissão padrão atual é ``AllowAny`` (o endpoint pode ser chamado sem usuário autenticado, salvo restrições futuras ou no gateway).
- Quando o frontend envia ``Authorization: Bearer <token>``, o ``CorrelationIdMiddleware`` do sigla-sdk guarda o header e o ``http_client`` o repassa ao LOCUS, junto com a ``X-API-Key``.
- A chave ``JWT_SIGNING_KEY`` deve ser a **mesma** usada pelos demais microsserviços do ambiente.

Logs e proteção de segredos
---------------------------

Nas chamadas ao LOCUS, os logs registram correlation id, URL, params, timeout, status e headers. Valores de API key e ``Authorization`` são **mascarados** (três primeiros caracteres + ``****``). Os logs seguem o formatter JSON do sigla-sdk, no padrão dos demais microsserviços.

Healthcheck
-----------

``GET /health`` responde ``{"status": "ok"}`` com status ``200``. Serve para probes de infraestrutura e não chama o LOCUS.
