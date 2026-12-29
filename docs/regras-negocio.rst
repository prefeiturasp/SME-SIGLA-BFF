Regras de negócio
=================

Esta seção descreve as **regras que o BFF aplica** ao proxyar chamadas para o LOCUS-BACKEND e para os microsserviços do ALVO.

Papel do BFF
------------

O BFF **não é a fonte da verdade** dos dados de servidores. Ele:

- Recebe o GET do frontend na rota unificada de servidores
- Exige o parâmetro ``status`` (``ATIVO`` ou ``VACANCIADO``)
- Repassa a query (incluindo ``status``) ao LOCUS em ``/api/v1/servidores/``
- Expõe o detalhe e o PATCH de ``/api/v1/locus/servidores/{rf}/``
- Expõe ``POST /api/v1/locus/servidores/{rf}/reativar/`` (sem payload)
- Faz proxy de GET/POST do histórico de atualizações por RF
- Em falha de integração da listagem e do histórico, responde ``400``
  (não persiste dados em banco local)
- No detalhe, no PATCH e na reativação, repassa o status e o corpo HTTP
  do LOCUS

Configuração obrigatória do LOCUS
---------------------------------

Para os endpoints de proxy funcionarem:

1. ``LOCUS_API_URL`` precisa estar definido (URL base do LOCUS-BACKEND).
2. ``LOCUS_API_KEY`` deve conter a chave aceita pelo LOCUS.
3. ``API_KEY_HEADER`` define o nome do header (padrão: ``X-API-Key``).

Se ``LOCUS_API_URL`` estiver vazio ou a conexão com o LOCUS falhar, o service levanta ``LocusServiceError`` e a view responde:

- Status: ``400 Bad Request``
- Corpo: ``{"detail": "..."}`` com a mensagem do erro

Na listagem, HTTP ≥ 400 do LOCUS também vira ``400``. No detalhe, no PATCH e na reativação, o BFF devolve o mesmo status e o mesmo JSON do LOCUS.

Parâmetro ``status``
--------------------

Na rota ``GET /api/v1/locus/servidores/``:

- ``status`` é **obrigatório**
- Valores aceitos: ``ATIVO`` e ``VACANCIADO``
- Valor ausente ou inválido → ``400 Bad Request``
- O ``status`` **é** repassado ao LOCUS junto com os demais query params

Repasse de query params
-----------------------

Todos os parâmetros da query string do frontend, **incluindo** ``status``, são encaminhados ao LOCUS.

Quando o Django entrega um ``QueryDict`` (múltiplos valores na mesma chave), o BFF **normaliza** os params:

- Um único valor → enviado como valor simples
- Vários valores na mesma chave → enviados como lista

Assim filtros do frontend (busca, paginação, etc.) chegam intactos ao LOCUS.

Endpoints e caminhos upstream
-----------------------------

.. list-table:: Mapeamento BFF → LOCUS
   :header-rows: 1
   :widths: 50 50

   * - Endpoint do BFF
     - Caminho no LOCUS
   * - ``GET /api/v1/locus/servidores/?status=ATIVO|VACANCIADO``
     - ``GET /api/v1/servidores/?status=ATIVO|VACANCIADO``
   * - ``GET /api/v1/locus/servidores/opcoes/``
     - ``GET /api/v1/servidores/opcoes/``
   * - ``GET /api/v1/locus/servidores/{rf}/``
     - ``GET /api/v1/servidores/{rf}/``
   * - ``PATCH /api/v1/locus/servidores/{rf}/``
     - ``PATCH /api/v1/servidores/{rf}/``
   * - ``POST /api/v1/locus/servidores/{rf}/reativar/``
     - ``POST /api/v1/servidores/{rf}/reativar/``
   * - ``GET /api/v1/locus/servidores/{rf}/historico-atualizacoes/``
     - ``GET /api/v1/servidores/{rf}/historico-atualizacoes/``
   * - ``POST /api/v1/locus/servidores/{rf}/historico-atualizacoes/``
     - ``POST /api/v1/servidores/{rf}/historico-atualizacoes/``

O BFF **não altera** o significado dos filtros: regras de listagem, ordenação e paginação ficam no LOCUS.

Detalhe e PATCH
---------------

``GET`` e ``PATCH`` em ``/api/v1/locus/servidores/{rf}/`` identificam o servidor pelo registro funcional e chamam o mesmo RF no LOCUS.

- O corpo do PATCH é encaminhado sem transformação.
- Em sucesso, o JSON do LOCUS é devolvido ao frontend.
- Status do LOCUS como ``404``, ``400`` de validação por campo e ``409`` são repassados.

Reativação
----------

``POST /api/v1/locus/servidores/{rf}/reativar/`` não envia payload. O BFF
chama ``reativar_por_rf`` e o LOCUS em
``POST /api/v1/servidores/{rf}/reativar/``. Status e corpo do LOCUS
(incluindo ``400`` se o servidor já estiver ativo) são repassados.

Histórico de atualizações
-------------------------

Rotas aninhadas ao ``registro_funcional`` (RF) do servidor:

- ``GET`` — lista os históricos do servidor no LOCUS (método
  ``listar_historico_atualizacoes``).
- ``POST`` — cria um histórico; o body é repassado ao LOCUS (método
  ``criar_historico_atualizacao``). Em sucesso a view responde ``201``.

Exemplo de body do POST:

.. code-block:: json

   {
     "motivo": "Atualização de lotação",
     "data_documento": "2026-03-10",
     "documento": "Ofício nº 123/2026 — transferência de UE"
   }

O RF vem da URL; o body **não** precisa enviar o servidor. Validação de
campos e regras de domínio ficam no LOCUS.

Resposta ao cliente
-------------------

- Em sucesso na listagem de servidores, o BFF devolve o JSON do LOCUS
  (corpo vazio vira ``{}``; resposta não-dict também vira ``{}``).
- Em sucesso no detalhe, no PATCH e na reativação, devolve o JSON e o
  status do LOCUS.
- Em sucesso no GET de histórico, devolve a lista (corpo vazio vira ``[]``).
- Em sucesso no POST de histórico, devolve o objeto criado com ``201``
  (corpo vazio ou não-dict vira ``{}``).
- Em erro de conexão ou URL não configurada → ``400`` com ``LocusServiceError``.
- Na listagem, nas opções e no histórico, HTTP ≥ 400 do LOCUS também vira ``400``.
- Timeout padrão da chamada HTTP ao LOCUS: **30 segundos**.

Proxy ALVO (microsserviços)
---------------------------

As rotas do ALVO seguem o formato ``/api/v1/alvo/<microsserviço>/<recurso>/``
(concursos fica direto em ``/api/v1/alvo/concursos/``).
O ``<microsserviço>`` é o ``MS_PATH`` do serviço sem o prefixo ``ms-`` e o
``<recurso>`` é o mesmo caminho do microsserviço.

.. list-table:: Mapeamento BFF → MS-ProcessosConvocacao
   :header-rows: 1
   :widths: 55 45

   * - Endpoint do BFF
     - Caminho no microsserviço
   * - ``GET /api/v1/alvo/processos-convocacao/``
     - ``GET /api/v1/processos-convocacao/``
   * - ``GET /api/v1/alvo/processos-convocacao/filtros/``
     - ``GET /api/v1/processos-convocacao/filtros/``
   * - ``POST /api/v1/alvo/processos-convocacao/``
     - ``POST /api/v1/processos-convocacao/``
   * - ``GET /api/v1/alvo/processos-convocacao/{uuid}/``
     - ``GET /api/v1/processos-convocacao/{uuid}/``
   * - ``PATCH /api/v1/alvo/processos-convocacao/{uuid}/``
     - ``PATCH /api/v1/processos-convocacao/{uuid}/``
   * - ``PATCH /api/v1/alvo/processos-convocacao/{uuid}/passo/``
     - ``PATCH /api/v1/processos-convocacao/{uuid}/passo/``
   * - ``GET /api/v1/alvo/processos-convocacao/{uuid}/cargos/``
     - ``GET /api/v1/processos-convocacao/{uuid}/cargos/``
   * - ``POST /api/v1/alvo/processos-convocacao/{uuid}/cargos/``
     - ``POST /api/v1/processos-convocacao/{uuid}/cargos/``
   * - ``DELETE /api/v1/alvo/processos-convocacao/{uuid}/cargos/{cargo_uuid}/``
     - ``DELETE /api/v1/processos-convocacao/{uuid}/cargos/{cargo_uuid}/``

.. list-table:: Mapeamento BFF → MS-ProcessosConcursos
   :header-rows: 1
   :widths: 55 45

   * - Endpoint do BFF
     - Caminho no microsserviço
   * - ``GET /api/v1/alvo/concursos/``
     - ``GET /api/v1/concursos/``

.. list-table:: Mapeamento BFF → MS-Escolha
   :header-rows: 1
   :widths: 55 45

   * - Endpoint do BFF
     - Caminho no microsserviço
   * - ``GET /api/v1/alvo/escolha/vagas-escolas/``
     - ``GET /api/v1/vagas-escolas/``

.. list-table:: Mapeamento BFF → MS-Candidatos
   :header-rows: 1
   :widths: 55 45

   * - Endpoint do BFF
     - Caminho no microsserviço
   * - ``GET /api/v1/alvo/candidatos/habilitados/``
     - ``GET /api/v1/habilitados/``
   * - ``GET /api/v1/alvo/candidatos/habilitados/calculados/``
     - ``GET /api/v1/habilitados/calculados/``
   * - ``GET /api/v1/alvo/candidatos/habilitados/reposicao/``
     - ``GET /api/v1/habilitados/reposicao/``
   * - ``GET /api/v1/alvo/candidatos/habilitados/reconvocacao/``
     - ``GET /api/v1/habilitados/reconvocacao/``
   * - ``GET /api/v1/alvo/candidatos/habilitados/mandado-judicial/``
     - ``GET /api/v1/habilitados/mandado-judicial/``
   * - ``PATCH /api/v1/alvo/candidatos/habilitados/convocar/``
     - ``PATCH /api/v1/habilitados/convocar/``
   * - ``PATCH /api/v1/alvo/candidatos/habilitados/desconvocar/``
     - ``PATCH /api/v1/habilitados/desconvocar/``

Regras aplicadas pelo BFF:

- **Todos** os query params são repassados (``page``, ``page_size``,
  ``status``, ``concurso_uuid``, ``cargo_uuid``, ``data_convocacao_inicio``,
  ``data_convocacao_fim``, ``search``, ``ordering``, ``formato``...). A
  normalização de valores múltiplos é a mesma do LOCUS.
- O corpo de ``POST`` e ``PATCH`` é repassado como JSON, sem validação no
  BFF. Outro formato responde ``415`` e JSON malformado responde ``400``,
  sem chamar o microsserviço.
- O ``{uuid}`` precisa ser um UUID; outro valor responde ``404``.
- O ``PATCH`` do processo não altera o passo; use a rota ``passo/``.
- O **status HTTP e o corpo** do microsserviço são devolvidos sem alteração,
  inclusive em erro (``400`` de filtro inválido, ``403``, ``404`` de página
  inválida). Com ``formato=select`` a listagem devolve uma lista.
- ``204`` do microsserviço é devolvido sem corpo.
- Nas rotas do MS-Candidatos, os logs omitem os query params, o corpo das
  respostas de sucesso e o texto das falhas de conexão, porque trazem dados
  pessoais (nome, CPF).
- Falha de conexão, timeout, erro inesperado ou URL não configurada
  respondem ``400`` com ``{"detail": "..."}``.
- Os ``links`` de paginação (``next``/``previous``) vêm do microsserviço e
  apontam para o host dele; o frontend navega por ``page``.
- Cada microsserviço tem o seu par de variáveis ``<NOME>_API_URL`` (com o
  ``MS_PATH``) e ``<NOME>_API_KEY`` (o ``API_KEY`` configurado no serviço).
  O ``http_client`` do sigla-sdk acrescenta o JWT do usuário quando houver.
- Timeout padrão da chamada HTTP: **30 segundos**.

Os demais microsserviços do ALVO (importação de arquivos, agenda, usuários e relatórios) já têm o prefixo de rota,
o service e as variáveis configurados, mas ainda não expõem rotas.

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
