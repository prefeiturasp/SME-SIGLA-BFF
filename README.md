# SME-SIGLA-BFF

Backend for Frontend (BFF) Django da SIGLA. Expõe endpoints consumidos pelos frontends e faz **proxy** das consultas de servidores para o **LOCUS-BACKEND**, sem persistir esses dados localmente.

## Funcionalidades

### Healthcheck
- `GET /health` — verificação de saúde do serviço

### Proxy LOCUS (servidores)
- `GET /api/v1/locus/servidores/?status=ATIVO` — lista servidores ativos no LOCUS
- `GET /api/v1/locus/servidores/?status=VACANCIADO` — lista servidores vacanciados no LOCUS
- `status` é obrigatório (`ATIVO` ou `VACANCIADO`) e não é repassado ao LOCUS
- Demais **query params** (`search`, `page`, etc.) são encaminhados
- Rotas legadas: `/servidores-ativos/` e `/servidores-vacanciados/`

### Segurança e observabilidade
- Autenticação JWT (SimpleJWT / `JWTStatelessUserAuthentication`)
- Chamadas ao LOCUS autenticadas com API key (`X-API-Key` por padrão)
- Mascaramento da API key nos logs HTTP

## Arquitetura

```
Frontend SIGLA
      |
      v
 SME-SIGLA-BFF  ----GET + query params---->  LOCUS-BACKEND
      |                                         /api/v1/...
      +-- /health
      +-- /api/v1/locus/servidores/?status=ATIVO|VACANCIADO
      +-- /api/schema/
      +-- /api/docs/
```

O BFF **não possui banco de dados próprio** para o domínio LOCUS: as views orquestram o `LocusClient`, que encaminha o GET e devolve status e corpo da resposta upstream.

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
| `GET` | `/api/v1/locus/servidores/?status=ATIVO` | `/api/v1/servidores-ativos/` |
| `GET` | `/api/v1/locus/servidores/?status=VACANCIADO` | `/api/v1/servidores-vacanciados/` |
| `GET` | `/api/v1/locus/servidores-ativos/` | `/api/v1/servidores-ativos/` (legado) |
| `GET` | `/api/v1/locus/servidores-vacanciados/` | `/api/v1/servidores-vacanciados/` (legado) |
| `GET` | `/api/schema/` | — |
| `GET` | `/api/docs/` | — |

Se `LOCUS_API_URL` não estiver configurado, os endpoints de proxy respondem `503` com `{"detail": "LOCUS_API_URL não configurado"}`.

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
│       ├── clients.py        # LocusClient (HTTP)
│       └── servidores/       # ativos e vacanciados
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
