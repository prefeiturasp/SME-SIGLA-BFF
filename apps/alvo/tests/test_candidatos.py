"""Testes das rotas de candidatos do BFF."""

import json
import logging
from unittest.mock import patch

import pytest
import requests
from django.test import Client, override_settings
from drf_spectacular.generators import SchemaGenerator

BASE = "/api/v1/alvo/candidatos/habilitados/"
BASE_MS = "http://candidatos.test/api/v1/habilitados/"
UUID_CONCURSO = "6a1b2c3d-4e5f-4a6b-8c9d-0e1f2a3b4c5d"
UUID_PROCESSO = "3f1c2a9e-8b7d-4c6e-9f10-2a3b4c5d6e7f"
CORPO_MS = {"results": [{"nome": "Maria da Silva", "cpf": "12345678900"}]}

CANDIDATOS = override_settings(
    CANDIDATOS_API_URL="http://candidatos.test",
    CANDIDATOS_API_KEY="chave-candidatos",
)

# rota, ação nas mensagens de erro, operation_id
CONSULTAS = [
    ("", "listar candidatos habilitados", "listar"),
    ("calculados/", "calcular candidatos habilitados", "calculados"),
    ("reposicao/", "listar candidatos para reposição", "reposicao"),
    ("reconvocacao/", "listar candidatos para reconvocação", "reconvocacao"),
    (
        "mandado-judicial/",
        "listar candidatos com mandado judicial",
        "mandado_judicial",
    ),
]
ATUALIZACOES = [
    (
        "convocar/",
        "convocar candidatos",
        "convocar",
        {
            "concurso_uuid": UUID_CONCURSO,
            "processo_uuid": UUID_PROCESSO,
            "candidatos": ["c1", "c2"],
            "foi_convocado": True,
        },
    ),
    (
        "desconvocar/",
        "desconvocar candidatos",
        "desconvocar",
        {"codigo_cargo": "3310", "processo_uuid": UUID_PROCESSO},
    ),
]
ROTAS = [("get", *consulta, None) for consulta in CONSULTAS] + [
    ("patch", *atualizacao) for atualizacao in ATUALIZACOES
]
IDS = [rota[3] for rota in ROTAS]
TODAS = pytest.mark.parametrize(
    "metodo,rota,acao,operacao,corpo", ROTAS, ids=IDS
)


def _responder_com(mock_http, status_code, corpo):
    mock_http.return_value.status_code = status_code
    mock_http.return_value.content = b"{}"
    mock_http.return_value.json.return_value = corpo


def _chamar(metodo, rota, corpo):
    if metodo == "get":
        return Client().get(
            f"{BASE}{rota}",
            {"concurso_uuid": UUID_CONCURSO, "nome": "Maria da Silva"},
        )
    return Client().patch(
        f"{BASE}{rota}",
        data=json.dumps(corpo),
        content_type="application/json",
    )


@CANDIDATOS
@TODAS
def test_repassa_url_credencial_params_e_corpo(
    metodo, rota, acao, operacao, corpo
):
    with patch(f"alvo.services.http_client.{metodo}") as mock_http:
        _responder_com(mock_http, 200, CORPO_MS)
        response = _chamar(metodo, rota, corpo)

    assert response.status_code == 200
    assert response.json() == CORPO_MS
    args, kwargs = mock_http.call_args
    assert args[0] == f"{BASE_MS}{rota}"
    assert kwargs["headers"]["X-API-Key"] == "chave-candidatos"
    assert kwargs.get("json") == corpo
    if metodo == "get":
        assert kwargs["params"] == {
            "concurso_uuid": UUID_CONCURSO,
            "nome": "Maria da Silva",
        }


@CANDIDATOS
@TODAS
@pytest.mark.parametrize("status_code", [400, 403, 404, 500])
def test_repassa_status_e_corpo_de_erro(
    status_code, metodo, rota, acao, operacao, corpo
):
    with patch(f"alvo.services.http_client.{metodo}") as mock_http:
        _responder_com(mock_http, status_code, {"detail": "erro do MS"})
        response = _chamar(metodo, rota, corpo)

    assert response.status_code == status_code
    assert response.json() == {"detail": "erro do MS"}


@CANDIDATOS
@TODAS
def test_falha_de_conexao_retorna_400(metodo, rota, acao, operacao, corpo):
    with patch(f"alvo.services.http_client.{metodo}") as mock_http:
        mock_http.side_effect = requests.ConnectionError("offline")
        response = _chamar(metodo, rota, corpo)

    assert response.status_code == 400
    assert response.json() == {"detail": f"Erro ao {acao} no MS-Candidatos"}


@override_settings(CANDIDATOS_API_URL="")
@TODAS
def test_sem_url_do_ms_retorna_400(metodo, rota, acao, operacao, corpo):
    response = _chamar(metodo, rota, corpo)

    assert response.status_code == 400
    assert "MS-Candidatos" in response.json()["detail"]


@CANDIDATOS
@pytest.mark.parametrize("rota", ["convocar/", "desconvocar/"])
@pytest.mark.parametrize(
    "content_type,corpo,status_code",
    [
        ("application/x-www-form-urlencoded", "processo_uuid=1", 415),
        ("application/json", "{invalido}", 400),
    ],
    ids=["formulario", "json_invalido"],
)
@patch("alvo.services.http_client.patch")
def test_corpo_invalido_nao_chega_ao_ms(
    mock_patch, content_type, corpo, status_code, rota
):
    response = Client().patch(
        f"{BASE}{rota}", data=corpo, content_type=content_type
    )

    assert response.status_code == status_code
    mock_patch.assert_not_called()


@CANDIDATOS
@TODAS
@pytest.mark.parametrize("falha", [False, True], ids=["sucesso", "conexao"])
def test_log_nao_expoe_dados_de_candidatos(
    falha, metodo, rota, acao, operacao, corpo, caplog
):
    logger = logging.getLogger("alvo")
    logger.addHandler(caplog.handler)
    try:
        with patch(f"alvo.services.http_client.{metodo}") as mock_http:
            _responder_com(mock_http, 200, CORPO_MS)
            if falha:
                mock_http.side_effect = requests.ConnectionError(
                    "url: /habilitados/?nome=Maria da Silva&cpf=12345678900"
                )
            _chamar(metodo, rota, corpo)
    finally:
        logger.removeHandler(caplog.handler)

    assert f"{BASE}{rota}" in caplog.text
    assert "Maria" not in caplog.text
    assert "12345678900" not in caplog.text


@TODAS
def test_schema_documenta_habilitados(metodo, rota, acao, operacao, corpo):
    schema = SchemaGenerator().get_schema(request=None, public=True)

    documentada = schema["paths"][f"{BASE}{rota}"][metodo]

    assert documentada["operationId"] == (
        f"alvo_candidatos_habilitados_{operacao}"
    )
    assert documentada["tags"] == ["Candidatos habilitados"]
    assert ("requestBody" in documentada) is (metodo == "patch")
