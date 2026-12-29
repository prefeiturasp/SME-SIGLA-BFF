# SME-SIGLA-BFF

Backend for Frontend (BFF) Django da SIGLA. Expõe endpoints consumidos pelos frontends e faz **proxy** das consultas de servidores e histórico de atualizações para o **LOCUS-BACKEND** e dos concursos e processos de convocação para os **microsserviços do ALVO**, sem persistir esses dados localmente.

## Funcionalidades

### Healthcheck
- `GET /health` — verificação de saúde do serviço

### Proxy LOCUS (servidores)
- `GET /api/v1/locus/servidores/?status=ATIVO` — lista servidores ativos no LOCUS
- `GET /api/v1/locus/servidores/?status=VACANCIADO` — lista servidores vacanciados no LOCUS
- `GET /api/v1/locus/servidores/opcoes/` — opções dos campos de seleção do servidor
- `GET /api/v1/locus/servidores/{rf}/` — detalhe do servidor no LOCUS
- `PATCH /api/v1/locus/servidores/{rf}/` — atualização parcial do servidor no LOCUS
- `POST /api/v1/locus/servidores/{rf}/reativar/` — reativa o servidor no LOCUS (sem payload)
- Na listagem, `status` é obrigatório (`ATIVO` ou `VACANCIADO`) e é repassado ao LOCUS
- Demais **query params** (`search`, `page`, etc.) também são encaminhados

### Proxy LOCUS (histórico de atualizações)
- `GET /api/v1/locus/servidores/{rf}/historico-atualizacoes/` — lista históricos do servidor
- `POST /api/v1/locus/servidores/{rf}/historico-atualizacoes/` — cria histórico (responde `201`)
- Body do POST: `motivo`, `data_documento`, `documento`

### Proxy ALVO (processos de convocação)
- `GET /api/v1/alvo/processos-convocacao/` — lista processos de convocação no MS-ProcessosConvocacao
- `GET /api/v1/alvo/processos-convocacao/filtros/` — filtros da listagem (concursos, cargos e tipos de escolha)
- `POST /api/v1/alvo/processos-convocacao/` — cria um processo de convocação
- `GET /api/v1/alvo/processos-convocacao/{uuid}/` — detalhe do processo
- `PATCH /api/v1/alvo/processos-convocacao/{uuid}/` — atualização parcial do processo
- `PATCH /api/v1/alvo/processos-convocacao/{uuid}/passo/` — atualiza o passo do fluxo de criação
- `GET`/`POST /api/v1/alvo/processos-convocacao/{uuid}/cargos/` — lista e salva os cargos do processo (a lista enviada substitui a atual)
- `DELETE /api/v1/alvo/processos-convocacao/{uuid}/cargos/{cargo_uuid}/` — exclui um cargo do processo
- O corpo de `POST` e `PATCH` é JSON (outro formato responde `415`) e é validado pelo microsserviço

### Proxy ALVO (concursos)
- `GET /api/v1/alvo/concursos/` — lista concursos no MS-ProcessosConcursos (`formato=select`, `status`, `situacao__in`...)

- `GET /api/v1/alvo/concursos/{uuid}/`, `POST /api/v1/alvo/concursos/`, `PATCH /api/v1/alvo/concursos/{uuid}/`
- `GET /api/v1/alvo/cargos/` e `GET /api/v1/alvo/cargos/autorizacoes-publicadas/`
- `GET`/`POST /api/v1/alvo/autorizacoes-publicadas/`, `PATCH`/`DELETE .../{uuid}/`

### Proxy ALVO (escolha de vagas)
- `GET /api/v1/alvo/escolha/vagas-escolas/` — vagas das escolas no MS-Escolha (`processo_uuid`, `cargo_codigo`...)

### Proxy ALVO (candidatos)
- `GET /api/v1/alvo/candidatos/habilitados/` — candidatos habilitados no MS-Candidatos
- `GET .../habilitados/calculados/`, `reposicao/`, `reconvocacao/` e `mandado-judicial/` — candidatos por tipo de escolha
- `PATCH .../habilitados/convocar/` e `desconvocar/` — convoca e desconvoca candidatos
- Os logs dessas rotas omitem query params e respostas, por conterem dados pessoais

### Regras comuns do ALVO
- Formato das rotas do ALVO: `/api/v1/alvo/<microsserviço>/<recurso>/` (concursos fica direto em `/api/v1/alvo/concursos/`)
- **Todos** os query params são encaminhados
- O status HTTP e o corpo do microsserviço são repassados, inclusive em erro; falha de conexão ou URL não configurada responde `400`
- Os demais microsserviços do ALVO (importação de arquivos, agenda, usuários e relatórios) já têm pasta, service e variáveis configurados, ainda sem rotas

### Segurança e observabilidade
- Autenticação JWT (SimpleJWT / `JWTStatelessUserAuthentication`)
- Repasse do JWT ao LOCUS via `sigla_sdk` (`CorrelationIdMiddleware` + `http_client`)
- Chamadas ao LOCUS e aos microsserviços do ALVO com API key (`X-API-Key`) + JWT do usuário
- Elastic APM e correlation id no padrão dos demais microsserviços

## Arquitetura

```
Frontend SIGLA
      |
      v
 SME-SIGLA-BFF  ----GET/POST + query params---->  LOCUS-BACKEND
      |                                              /api/v1/...
      +-- /health
      +-- /api/v1/locus/servidores/?status=ATIVO|VACANCIADO
      +-- /api/v1/locus/servidores/opcoes/
      +-- /api/v1/locus/servidores/{rf}/
      +-- /api/v1/locus/servidores/{rf}/reativar/
      +-- /api/v1/locus/servidores/{rf}/historico-atualizacoes/
      +-- /api/v1/alvo/processos-convocacao/[filtros/ | {uuid}/ | {uuid}/passo/ | {uuid}/cargos/]
      +-- /api/v1/alvo/concursos/
      +-- /api/v1/alvo/escolha/vagas-escolas/
      +-- /api/v1/alvo/candidatos/habilitados/
      +-- /api/schema/
      +-- /api/docs/
```

O BFF **não possui banco de dados próprio**: as views orquestram o `ServidoresService` (LOCUS) e os services do app `alvo`, que usam o `http_client` do sigla-sdk para chamar os outros serviços.

## Tecnologias

- **Django 5.2** — framework web
- **Django REST Framework** — API REST
- **djangorestframework-simplejwt** — autenticação JWT
- **drf-spectacular** — schema OpenAPI e Swagger UI
- **django-cors-headers** — CORS para frontends
- **requests** — cliente HTTP para o LOCUS-BACKEND
- **python-dotenv** — variáveis de ambiente
- **Gunicorn** — servidor WSGI em produção

## Como executar

### 1. Configuração do ambiente

```bash
# Clonar o repositório
git clone <repository-url>
cd SME-SIGLA-BFF

# Criar ambiente virtual
python -m venv .venv
source .venv/bin/activate  # Linux/Mac

# Instalar dependências de desenvolvimento
pip install -r requirements/local.txt
```

### 2. Variáveis de ambiente

```bash
cp env.example .env
# Editar SECRET_KEY, JWT_SIGNING_KEY, LOCUS_API_URL, LOCUS_API_KEY, etc.
```

### 3. Servidor de desenvolvimento

```bash
python manage.py runserver
# ou
make runserver
```

### 4. Docker

```bash
docker-compose up -d --build
```

A API fica em `http://localhost:8001`.

## Variáveis de ambiente

| Variável | Descrição |
|---|---|
| `SECRET_KEY` | Chave secreta do Django |
| `DEBUG` | Modo debug (`True`/`False`) |
| `ALLOWED_HOSTS` | Hosts permitidos (separados por vírgula) |
| `DJANGO_ENVIRONMENT` | Ambiente (`local`, etc.) |
| `MS_PATH` | Prefixo de path no gateway (padrão: `/sme-sigla-bff`; aplicado quando `DJANGO_ENVIRONMENT` não é `local`) |
| `JWT_SIGNING_KEY` | Chave de assinatura JWT (mesma dos demais microsserviços) |
| `LOCUS_API_URL` | URL base do LOCUS-BACKEND |
| `LOCUS_API_KEY` | API key para autenticar no LOCUS |
| `API_KEY_HEADER` | Nome do header da API key (padrão: `X-API-Key`) |
| `PROCESSOS_CONVOCACAO_API_URL` / `_API_KEY` | URL base (com o `MS_PATH`) e API key do MS-ProcessosConvocacao |
| `CONCURSOS_API_URL` / `_API_KEY` | MS-ProcessosConcursos |
| `CANDIDATOS_API_URL` / `_API_KEY` | MS-Candidatos |
| `IMPORTACAO_ARQUIVOS_API_URL` / `_API_KEY` | MS-ImportaArquivos |
| `ESCOLHAS_API_URL` / `_API_KEY` | MS-Escolha |
| `AGENDA_API_URL` / `_API_KEY` | MS-Agenda |
| `ADMIN_USUARIOS_API_URL` / `_API_KEY` | MS-AdminUsuarios |
| `RELATORIOS_API_URL` / `_API_KEY` | MS-Relatorios |

## Endpoints

| Método | Caminho | Upstream LOCUS |
|---|---|---|
| `GET` | `/health` | — |
| `GET` | `/api/v1/locus/servidores/?status=ATIVO` | `/api/v1/servidores/?status=ATIVO` |
| `GET` | `/api/v1/locus/servidores/?status=VACANCIADO` | `/api/v1/servidores/?status=VACANCIADO` |
| `GET` | `/api/v1/locus/servidores/opcoes/` | `/api/v1/servidores/opcoes/` |
| `GET` | `/api/v1/locus/servidores/{rf}/` | `/api/v1/servidores/{rf}/` |
| `PATCH` | `/api/v1/locus/servidores/{rf}/` | `/api/v1/servidores/{rf}/` |
| `POST` | `/api/v1/locus/servidores/{rf}/reativar/` | `/api/v1/servidores/{rf}/reativar/` |
| `GET` | `/api/v1/locus/servidores/{rf}/historico-atualizacoes/` | `/api/v1/servidores/{rf}/historico-atualizacoes/` |
| `POST` | `/api/v1/locus/servidores/{rf}/historico-atualizacoes/` | `/api/v1/servidores/{rf}/historico-atualizacoes/` |
| `GET` | `/api/v1/alvo/processos-convocacao/` | MS-ProcessosConvocacao `/api/v1/processos-convocacao/` |
| `GET` | `/api/v1/alvo/processos-convocacao/filtros/` | MS-ProcessosConvocacao `/api/v1/processos-convocacao/filtros/` |
| `POST` | `/api/v1/alvo/processos-convocacao/` | MS-ProcessosConvocacao `/api/v1/processos-convocacao/` |
| `GET` | `/api/v1/alvo/processos-convocacao/{uuid}/` | MS-ProcessosConvocacao `/api/v1/processos-convocacao/{uuid}/` |
| `PATCH` | `/api/v1/alvo/processos-convocacao/{uuid}/` | MS-ProcessosConvocacao `/api/v1/processos-convocacao/{uuid}/` |
| `PATCH` | `/api/v1/alvo/processos-convocacao/{uuid}/passo/` | MS-ProcessosConvocacao `/api/v1/processos-convocacao/{uuid}/passo/` |
| `GET` | `/api/v1/alvo/concursos/` | MS-ProcessosConcursos `/api/v1/concursos/` |
| `GET` | `/api/v1/alvo/processos-convocacao/{uuid}/cargos/` | MS-ProcessosConvocacao `/api/v1/processos-convocacao/{uuid}/cargos/` |
| `POST` | `/api/v1/alvo/processos-convocacao/{uuid}/cargos/` | MS-ProcessosConvocacao `/api/v1/processos-convocacao/{uuid}/cargos/` |
| `DELETE` | `/api/v1/alvo/processos-convocacao/{uuid}/cargos/{cargo_uuid}/` | MS-ProcessosConvocacao `/api/v1/processos-convocacao/{uuid}/cargos/{cargo_uuid}/` |
| `GET` | `/api/v1/alvo/escolha/vagas-escolas/` | MS-Escolha `/api/v1/vagas-escolas/` |
| `GET` | `/api/v1/alvo/candidatos/habilitados/` | MS-Candidatos `/api/v1/habilitados/` |
| `GET` | `/api/v1/alvo/candidatos/habilitados/calculados/` | MS-Candidatos `/api/v1/habilitados/calculados/` |
| `GET` | `/api/v1/alvo/candidatos/habilitados/reposicao/` | MS-Candidatos `/api/v1/habilitados/reposicao/` |
| `GET` | `/api/v1/alvo/candidatos/habilitados/reconvocacao/` | MS-Candidatos `/api/v1/habilitados/reconvocacao/` |
| `GET` | `/api/v1/alvo/candidatos/habilitados/mandado-judicial/` | MS-Candidatos `/api/v1/habilitados/mandado-judicial/` |
| `PATCH` | `/api/v1/alvo/candidatos/habilitados/convocar/` | MS-Candidatos `/api/v1/habilitados/convocar/` |
| `PATCH` | `/api/v1/alvo/candidatos/habilitados/desconvocar/` | MS-Candidatos `/api/v1/habilitados/desconvocar/` |
| `GET` | `/api/schema/` | — |
| `GET` | `/api/docs/` | — |

Na listagem e nas opções, se a chamada ao LOCUS falhar (URL ausente, conexão ou HTTP ≥ 400), o BFF responde `400`. No detalhe, no PATCH e na reativação, falha de conexão ou URL ausente também responde `400`; status HTTP do LOCUS (incluindo `404`, `400` de validação e `409`) é repassado com o corpo original. Nas rotas do ALVO, o status e o corpo do microsserviço são sempre repassados; só falha de conexão, erro inesperado ou URL ausente respondem `400`.

## Testes, lint e documentação

```bash
make test        # pytest
make coverage    # cobertura HTML em htmlcov/
make lint        # ruff check + format check
make format      # ruff auto-fix + format
make docs        # gera docs Sphinx em docs/_build/html/
```

Abra `docs/_build/html/index.html` após `make docs`.

## Estrutura do projeto

```
SME-SIGLA-BFF/
├── apps/
│   ├── core/                 # healthcheck e utilitários (ex.: mascarar_headers)
│   ├── locus/                # proxy para o LOCUS-BACKEND
│   │   └── servidores/       # service/views com http_client do sigla-sdk
│   └── alvo/                 # proxy para os microsserviços do ALVO
│       ├── services.py       # AlvoService: base de proxy
│       ├── views.py          # responder_do_ms: resposta e erros do proxy
│       ├── processos_convocacao/   # listagem, filtros, detalhe e escrita
│       ├── concurso/    # listagem de concursos
│       ├── candidatos/   # candidatos habilitados
│       ├── escolha/      # vagas das escolas
│       └── importa_arquivos/, agenda/,
│           admin_usuarios/, relatorios/  # estrutura inicial
├── config/                   # settings, urls, wsgi
├── docs/                     # documentação Sphinx
├── requirements/             # base / local / production
├── docker-compose.yml
├── Dockerfile
├── env.example
├── Makefile
└── manage.py
```

## Licença

Este projeto está sob a licença MIT. Veja o arquivo `LICENSE` para mais detalhes.
