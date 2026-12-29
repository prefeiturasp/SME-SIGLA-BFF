"""Django settings do SME-SIGLA-BFF."""

import os
import sys
from datetime import timedelta
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

DJANGO_ENVIRONMENT = os.environ.get("DJANGO_ENVIRONMENT", "local")
AMBIENTE_APLICACAO = os.environ.get("AMBIENTE_APLICACAO", DJANGO_ENVIRONMENT)

BASE_DIR = Path(__file__).resolve().parent.parent

sys.path.insert(0, os.path.join(BASE_DIR, "apps"))

SECRET_KEY = os.environ.get(
    "SECRET_KEY", "django-insecure-your-secret-key-here"
)
DEBUG = os.environ.get("DEBUG", "True").lower() == "true"
ALLOWED_HOSTS = os.environ.get(
    "ALLOWED_HOSTS", "localhost,127.0.0.1,0.0.0.0"
).split(",")

INSTALLED_APPS = [
    "elasticapm.contrib.django",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.staticfiles",
    # Third-party
    "corsheaders",
    "rest_framework",
    "drf_spectacular",
    # Local
    "core",
    "locus",
    "alvo",
]

MIDDLEWARE = [
    "elasticapm.contrib.django.middleware.TracingMiddleware",
    "sigla_sdk.middlewares.CorrelationIdMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

LANGUAGE_CODE = "pt-br"
TIME_ZONE = "America/Sao_Paulo"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"

CORS_ALLOW_ALL_ORIGINS = True
CORS_ALLOW_CREDENTIALS = True

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        (
            "rest_framework_simplejwt.authentication."
            "JWTStatelessUserAuthentication"
        ),
    ],
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.AllowAny",
    ],
    "UNAUTHENTICATED_USER": None,
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
}

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "json": {
            "()": "sigla_sdk.logging.json_formatter.CustomJsonFormatter",
            "format": (
                "%(levelname)s %(asctime)s %(module)s %(filename)s "
                "%(lineno)d %(funcName)s %(message)s"
            ),
        },
    },
    "handlers": {
        "console": {
            "level": "DEBUG",
            "class": "logging.StreamHandler",
            "formatter": "json",
        },
        "elasticapm": {
            "level": "DEBUG",
            "class": "elasticapm.contrib.django.handlers.LoggingHandler",
        },
    },
    "loggers": {
        "django": {
            "handlers": ["console", "elasticapm"],
            "level": "INFO",
            "propagate": False,
        },
        "locus": {
            "handlers": ["console", "elasticapm"],
            "level": "DEBUG",
            "propagate": False,
        },
        "alvo": {
            "handlers": ["console", "elasticapm"],
            "level": "DEBUG",
            "propagate": False,
        },
        "core": {
            "handlers": ["console", "elasticapm"],
            "level": "DEBUG",
            "propagate": False,
        },
        "django.request_logger": {
            "handlers": ["console", "elasticapm"],
            "level": "INFO",
            "propagate": False,
        },
        "django.server": {
            "handlers": ["console", "elasticapm"],
            "level": "ERROR",
            "propagate": False,
        },
        "elasticapm.errors": {
            "level": "ERROR",
            "handlers": ["console"],
            "propagate": False,
        },
        "elasticapm.logging": {
            "level": "INFO",
            "handlers": ["console"],
            "propagate": False,
        },
    },
}

ELASTIC_APM = {
    "SERVICE_NAME": os.environ.get(
        "ELASTIC_APM_SERVICE_NAME", "SME-SIGLA-BFF"
    ),
    "SECRET_TOKEN": os.environ.get("ELASTIC_APM_SECRET_TOKEN", ""),
    "SERVER_URL": os.environ.get(
        "ELASTIC_APM_SERVER_URL", "http://localhost:8200"
    ),
    "SERVER_TIMEOUT": os.environ.get("ELASTIC_APM_SERVER_TIMEOUT", "35s"),
    "ENVIRONMENT": os.environ.get(
        "ELASTIC_APM_ENVIRONMENT", AMBIENTE_APLICACAO
    ),
    "ENABLED": os.environ.get("ELASTIC_APM_ENABLED", "0") == "1",
    "DEBUG": os.environ.get("ELASTIC_APM_DEBUG", "0") == "1",
    "TRANSACTION_SAMPLE_RATE": float(
        os.environ.get("ELASTIC_APM_TRANSACTION_SAMPLE_RATE", "0.3")
    ),
    "DJANGO_TRANSACTION_NAME_FROM_ROUTE": True,
    "CAPTURE_BODY": os.environ.get("ELASTIC_APM_CAPTURE_BODY", "off"),
    "CAPTURE_HEADERS": os.environ.get("ELASTIC_APM_CAPTURE_HEADERS", "0")
    == "1",
    "SANITIZE_FIELD_NAMES": [
        "password",
        "passwd",
        "secret",
        "token",
        "authorization",
        "api_key",
        "x-api-key",
        "cookie",
    ],
}

DESCRICAO_API = """
API do **BFF** da SIGLA (SME-SP). Expõe as consultas consumidas pelos
frontends e faz proxy para o LOCUS-BACKEND e para os microsserviços do
ALVO, sem persistir esses dados localmente.

## Autenticação

Envie o token **JWT** emitido pelo microsserviço de usuários no header
`Authorization: Bearer <token>`. As rotas atendem chamadas sem
credencial, mas uma credencial **inválida** é recusada.

Quando o JWT estiver presente, o `CorrelationIdMiddleware` do sigla-sdk
guarda o token e o `http_client` o repassa ao LOCUS-BACKEND e aos
microsserviços do ALVO, junto com a `X-API-Key` de serviço de cada um.

## Endpoints

- `GET /health`: verificação de saúde do serviço.
- `GET /api/v1/locus/servidores/?status=ATIVO`: lista servidores
  ativos (proxy para `/api/v1/servidores/?status=ATIVO` no LOCUS).
- `GET /api/v1/locus/servidores/?status=VACANCIADO`: lista
  servidores vacanciados (proxy para
  `/api/v1/servidores/?status=VACANCIADO` no LOCUS).
- `GET /api/v1/locus/servidores/opcoes/`: opções dos campos de
  seleção (proxy para `/api/v1/servidores/opcoes/` no LOCUS).
- `GET /api/v1/locus/servidores/{rf}/`: detalhe do servidor
  (proxy para `/api/v1/servidores/{rf}/` no LOCUS).
- `PATCH /api/v1/locus/servidores/{rf}/`: atualização parcial
  (proxy para `/api/v1/servidores/{rf}/` no LOCUS).
- `POST /api/v1/locus/servidores/{rf}/reativar/`: reativa o servidor
  (proxy para `/api/v1/servidores/{rf}/reativar/` no LOCUS).
- `GET /api/v1/locus/servidores/{rf}/historico-atualizacoes/`:
  lista históricos do servidor.
- `POST /api/v1/locus/servidores/{rf}/historico-atualizacoes/`:
  cria histórico do servidor.
- `GET /api/v1/alvo/processos-convocacao/`:
  lista processos de convocação (proxy para
  `/api/v1/processos-convocacao/` no MS-ProcessosConvocacao).
- `GET /api/v1/alvo/processos-convocacao/filtros/`:
  filtros da listagem (proxy para
  `/api/v1/processos-convocacao/filtros/` no MS-ProcessosConvocacao).
- `POST /api/v1/alvo/processos-convocacao/`:
  cria um processo de convocação.
- `GET /api/v1/alvo/processos-convocacao/{uuid}/`:
  detalhe do processo.
- `PATCH /api/v1/alvo/processos-convocacao/{uuid}/`:
  atualização parcial do processo.
- `PATCH /api/v1/alvo/processos-convocacao/{uuid}/passo/`:
  atualiza o passo do fluxo de criação.
- `GET` e `POST /api/v1/alvo/processos-convocacao/{uuid}/cargos/`:
  lista e salva os cargos do processo.
- `DELETE /api/v1/alvo/processos-convocacao/{uuid}/cargos/{cargo_uuid}/`:
  exclui um cargo do processo.
- `GET /api/v1/alvo/escolha/vagas-escolas/`:
  lista vagas das escolas (proxy para `/api/v1/vagas-escolas/` no
  MS-Escolha).
- `GET /api/v1/alvo/candidatos/habilitados/` e as variações
  `calculados/`, `reposicao/`, `reconvocacao/` e `mandado-judicial/`:
  buscam candidatos (proxy para `/api/v1/habilitados/` no MS-Candidatos).
- `PATCH /api/v1/alvo/candidatos/habilitados/convocar/` e
  `PATCH /api/v1/alvo/candidatos/habilitados/desconvocar/`:
  convocam e desconvocam candidatos.
- `GET /api/v1/alvo/concursos/`:
  lista concursos (proxy para `/api/v1/concursos/` no
  MS-ProcessosConcursos).

As rotas do ALVO seguem o formato `/api/v1/alvo/<microsserviço>/<recurso>/`
(concursos fica direto em `/api/v1/alvo/concursos/`)
e repassam todos os query params ao microsserviço.

O parâmetro `status` é obrigatório (`ATIVO` ou `VACANCIADO`) e é
repassado ao LOCUS junto com os demais query params.

## Erros

- **400** com detalhe sobre `status` ausente ou inválido.
- **400** quando a listagem, as opções ou o histórico falham no LOCUS
  (conexão ou HTTP de erro).
- No detalhe, no PATCH e na reativação, falha de conexão responde
  **400**; o status HTTP do LOCUS é repassado com o corpo original.
- Nas rotas do ALVO, o status HTTP e o corpo do microsserviço são
  repassados; falha de conexão ou URL não configurada responde **400**.
"""

SPECTACULAR_SETTINGS = {
    "TITLE": "SIGLA BFF API",
    "DESCRIPTION": DESCRICAO_API,
    "VERSION": "1.0.0",
    "SERVE_INCLUDE_SCHEMA": False,
    "TAGS": [
        {
            "name": "Servidores",
            "description": (
                "Consulta e atualização de servidores via proxy para o "
                "LOCUS-BACKEND. Na listagem use status=ATIVO ou "
                "status=VACANCIADO."
            ),
        },
        {
            "name": "Processos de convocação",
            "description": (
                "Listagem, filtros, detalhe, criação, edição, passo e "
                "cargos de processos de convocação via proxy para o "
                "MS-ProcessosConvocacao."
            ),
        },
        {
            "name": "Concursos",
            "description": (
                "Listagem de concursos via proxy para o "
                "MS-ProcessosConcursos."
            ),
        },
        {
            "name": "Escolha de vagas",
            "description": "Vagas das escolas via proxy para o MS-Escolha.",
        },
        {
            "name": "Candidatos habilitados",
            "description": (
                "Busca, convocação e desconvocação de candidatos via proxy "
                "para o MS-Candidatos."
            ),
        },
    ],
    "APPEND_COMPONENTS": {
        "securitySchemes": {
            "jwtAuth": {
                "type": "http",
                "scheme": "bearer",
                "bearerFormat": "JWT",
                "description": (
                    "Token JWT emitido pelo microsserviço de usuários do "
                    "SIGLA, enviado em `Authorization: Bearer <token>`."
                ),
            },
        }
    },
}

JWT_SIGNING_KEY = os.environ.get(
    "JWT_SIGNING_KEY",
    os.environ.get("SECRET_KEY", "fallback-só-dev"),
)

SIMPLE_JWT = {
    "SIGNING_KEY": JWT_SIGNING_KEY,
    "ALGORITHM": "HS256",
    "ACCESS_TOKEN_LIFETIME": timedelta(minutes=1440),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=7),
    "AUTH_HEADER_TYPES": ("Bearer",),
}

# LOCUS-BACKEND
LOCUS_API_URL = os.environ.get("LOCUS_API_URL", "").rstrip("/")
LOCUS_API_KEY = os.environ.get("LOCUS_API_KEY", "")
API_KEY_HEADER = os.environ.get("API_KEY_HEADER", "X-API-Key")

# ALVO (microsserviços). As URLs incluem o MS_PATH de cada serviço.
PROCESSOS_CONVOCACAO_API_URL = os.environ.get(
    "PROCESSOS_CONVOCACAO_API_URL", ""
).rstrip("/")
PROCESSOS_CONVOCACAO_API_KEY = os.environ.get(
    "PROCESSOS_CONVOCACAO_API_KEY", ""
)
CONCURSOS_API_URL = os.environ.get("CONCURSOS_API_URL", "").rstrip("/")
CONCURSOS_API_KEY = os.environ.get("CONCURSOS_API_KEY", "")
CANDIDATOS_API_URL = os.environ.get("CANDIDATOS_API_URL", "").rstrip("/")
CANDIDATOS_API_KEY = os.environ.get("CANDIDATOS_API_KEY", "")
IMPORTACAO_ARQUIVOS_API_URL = os.environ.get(
    "IMPORTACAO_ARQUIVOS_API_URL", ""
).rstrip("/")
IMPORTACAO_ARQUIVOS_API_KEY = os.environ.get("IMPORTACAO_ARQUIVOS_API_KEY", "")
ESCOLHAS_API_URL = os.environ.get("ESCOLHAS_API_URL", "").rstrip("/")
ESCOLHAS_API_KEY = os.environ.get("ESCOLHAS_API_KEY", "")
AGENDA_API_URL = os.environ.get("AGENDA_API_URL", "").rstrip("/")
AGENDA_API_KEY = os.environ.get("AGENDA_API_KEY", "")
ADMIN_USUARIOS_API_URL = os.environ.get("ADMIN_USUARIOS_API_URL", "").rstrip(
    "/"
)
ADMIN_USUARIOS_API_KEY = os.environ.get("ADMIN_USUARIOS_API_KEY", "")
RELATORIOS_API_URL = os.environ.get("RELATORIOS_API_URL", "").rstrip("/")
RELATORIOS_API_KEY = os.environ.get("RELATORIOS_API_KEY", "")
