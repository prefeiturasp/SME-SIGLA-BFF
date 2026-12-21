# SME-SIGLA-BFF

Backend for Frontend (BFF) Django da SIGLA. Expõe endpoints consumidos pelos frontends e faz **proxy** das consultas de servidores e histórico de atualizações para o **LOCUS-BACKEND**, sem persistir esses dados localmente.

## Funcionalidades

### Healthcheck
- `GET /health` — verificação de saúde do serviço

### Proxy LOCUS (servidores)
- `GET /api/v1/locus/servidores/?status=ATIVO` — lista servidores ativos no LOCUS
- `GET /api/v1/locus/servidores/?status=VACANCIADO` — lista servidores vacanciados no LOCUS
- `GET /api/v1/locus/servidores/{rf}/` — detalhe do servidor no LOCUS
- `PATCH /api/v1/locus/servidores/{rf}/` — atualização parcial do servidor no LOCUS
- `status` é obrigatório (`ATIVO` ou `VACANCIADO`) e é repassado ao LOCUS
- Demais **query params** (`search`, `page`, etc.) também são encaminhados

### Proxy LOCUS (histórico de atualizações)
- `GET /api/v1/locus/servidores/{rf}/historico-atualizacoes/` — lista históricos do servidor
- `POST /api/v1/locus/servidores/{rf}/historico-atualizacoes/` — cria histórico (responde `201`)
- Body do POST: `motivo`, `data_documento`, `documento`

### Segurança e observabilidade
- Autenticação JWT (SimpleJWT / `JWTStatelessUserAuthentication`)
- Repasse do JWT ao LOCUS via `sigla_sdk` (`CorrelationIdMiddleware` + `http_client`)
- Chamadas ao LOCUS com API key (`X-API-Key`) + JWT do usuário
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
      +-- /api/v1/locus/servidores/{rf}/
      +-- /api/v1/locus/servidores/{rf}/historico-atualizacoes/
      +-- /api/schema/
      +-- /api/docs/
```

O BFF **não possui banco de dados próprio** para o domínio LOCUS: as views orquestram o `ServidoresService`, que usa o `http_client` do sigla-sdk para chamar o LOCUS.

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

## Endpoints

| Método | Caminho | Upstream LOCUS |
|---|---|---|
| `GET` | `/health` | — |
| `GET` | `/api/v1/locus/servidores/?status=ATIVO` | `/api/v1/servidores/?status=ATIVO` |
| `GET` | `/api/v1/locus/servidores/?status=VACANCIADO` | `/api/v1/servidores/?status=VACANCIADO` |
| `GET` | `/api/v1/locus/servidores/{rf}/` | `/api/v1/servidores/{rf}/` |
| `PATCH` | `/api/v1/locus/servidores/{rf}/` | `/api/v1/servidores/{rf}/` |
| `GET` | `/api/v1/locus/servidores/{rf}/historico-atualizacoes/` | `/api/v1/servidores/{rf}/historico-atualizacoes/` |
| `POST` | `/api/v1/locus/servidores/{rf}/historico-atualizacoes/` | `/api/v1/servidores/{rf}/historico-atualizacoes/` |
| `GET` | `/api/schema/` | — |
| `GET` | `/api/docs/` | — |

Na listagem, se a chamada ao LOCUS falhar (URL ausente, conexão ou HTTP ≥ 400), o BFF responde `400`. No detalhe e no PATCH, falha de conexão ou URL ausente também responde `400`; status HTTP do LOCUS (incluindo `404`, `400` de validação e `409`) é repassado com o corpo original.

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
│   └── locus/                # proxy para o LOCUS-BACKEND
│       └── servidores/       # service/views com http_client do sigla-sdk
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
