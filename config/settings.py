"""Django settings do SME-SIGLA-BFF."""

import os
import sys
from datetime import timedelta
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

DJANGO_ENVIRONMENT = os.environ.get("DJANGO_ENVIRONMENT", "local")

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
]

MIDDLEWARE = [
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "locus.middleware.RepasseTokenLocusMiddleware",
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

DESCRICAO_API = """
API do **BFF** da SIGLA (SME-SP). Expõe as consultas de servidores
consumidas pelos frontends e faz proxy para o LOCUS-BACKEND, sem
persistir esses dados localmente.

## Autenticação

Envie o token **JWT** emitido pelo microsserviço de usuários no header
`Authorization: Bearer <token>`. As rotas atendem chamadas sem
credencial, mas uma credencial **inválida** é recusada.

Quando o JWT estiver presente, o BFF o repassa ao LOCUS-BACKEND no
mesmo header `Authorization`, junto com a `X-API-Key` de serviço.

## Endpoints

- `GET /health`: verificação de saúde do serviço.
- `GET /api/v1/locus/servidores/?status=ATIVO`: lista servidores
  ativos (proxy para `/api/v1/servidores-ativos/` no LOCUS).
- `GET /api/v1/locus/servidores/?status=VACANCIADO`: lista
  servidores vacanciados (proxy para
  `/api/v1/servidores-vacanciados/` no LOCUS).
- `GET /api/v1/locus/servidores-ativos/`: alias legado de ativos.
- `GET /api/v1/locus/servidores-vacanciados/`: alias legado de
  vacanciados.

O parâmetro `status` é obrigatório na rota unificada (`ATIVO` ou
`VACANCIADO`) e não é repassado ao LOCUS. Os demais query params
são encaminhados.

## Erros

- **400** com detalhe sobre `status` ausente ou inválido.
- **503** com `{"detail": "LOCUS_API_URL não configurado"}`: URL do
  LOCUS ausente.
- Demais status e corpos são os devolvidos pelo LOCUS-BACKEND.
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
                "Consulta de servidores via proxy para o LOCUS-BACKEND. "
                "Use status=ATIVO ou status=VACANCIADO."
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
