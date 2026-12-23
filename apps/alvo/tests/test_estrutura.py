"""Testes da estrutura base dos microsserviços do ALVO no BFF."""

from importlib import import_module

import pytest
from alvo import urls as alvo_urls
from alvo.exceptions import AlvoServiceError
from django.conf import settings
from django.test import override_settings
from django.urls import reverse

MICROSSERVICOS = [
    (
        "processos_convocacao",
        "processos-convocacao",
        "ProcessosConvocacaoService",
        "ProcessosConvocacaoServiceError",
        "PROCESSOS_CONVOCACAO",
        "MS-ProcessosConvocacao",
    ),
    (
        "processos_concursos",
        "processos-concursos",
        "ProcessosConcursosService",
        "ProcessosConcursosServiceError",
        "CONCURSOS",
        "MS-ProcessosConcursos",
    ),
    (
        "candidatos",
        "candidatos",
        "CandidatosService",
        "CandidatosServiceError",
        "CANDIDATOS",
        "MS-Candidatos",
    ),
    (
        "importa_arquivos",
        "importa-arquivos",
        "ImportaArquivosService",
        "ImportaArquivosServiceError",
        "IMPORTACAO_ARQUIVOS",
        "MS-ImportaArquivos",
    ),
    (
        "escolha",
        "escolha",
        "EscolhaService",
        "EscolhaServiceError",
        "ESCOLHAS",
        "MS-Escolha",
    ),
    (
        "agenda",
        "agenda",
        "AgendaService",
        "AgendaServiceError",
        "AGENDA",
        "MS-Agenda",
    ),
    (
        "admin_usuarios",
        "admin-usuarios",
        "AdminUsuariosService",
        "AdminUsuariosServiceError",
        "ADMIN_USUARIOS",
        "MS-AdminUsuarios",
    ),
    (
        "relatorios",
        "relatorios",
        "RelatoriosService",
        "RelatoriosServiceError",
        "RELATORIOS",
        "MS-Relatorios",
    ),
]
IDS = [pasta for pasta, *_ in MICROSSERVICOS]


@pytest.mark.parametrize(
    "pasta,_prefixo,nome_service,nome_erro,variavel,nome_ms",
    MICROSSERVICOS,
    ids=IDS,
)
def test_service_le_url_e_api_key_do_proprio_setting(
    pasta, _prefixo, nome_service, nome_erro, variavel, nome_ms
):
    servicos = import_module(f"alvo.{pasta}.services")
    excecoes = import_module(f"alvo.{pasta}.exceptions")
    configuracao = {
        f"{variavel}_API_URL": f"http://{pasta}.test/",
        f"{variavel}_API_KEY": f"chave-{pasta}",
    }

    with override_settings(**configuracao):
        servico = getattr(servicos, nome_service)()

    erro = getattr(excecoes, nome_erro)
    assert nome_ms == servico.NOME_SERVICO
    assert servico.base_url == f"http://{pasta}.test"
    assert servico.headers["X-API-Key"] == f"chave-{pasta}"
    assert servico.erro is erro
    assert issubclass(erro, AlvoServiceError)


@pytest.mark.parametrize(
    "pasta,_prefixo,_nome_service,_nome_erro,variavel,_nome_ms",
    MICROSSERVICOS,
    ids=IDS,
)
def test_settings_declara_url_e_api_key(
    pasta, _prefixo, _nome_service, _nome_erro, variavel, _nome_ms
):
    url = getattr(settings, f"{variavel}_API_URL")
    api_key = getattr(settings, f"{variavel}_API_KEY")

    assert isinstance(url, str)
    assert not url.endswith("/")
    assert isinstance(api_key, str)


def test_urls_do_alvo_montam_um_prefixo_por_microsservico():
    montados = {
        str(rota.pattern): rota.urlconf_name.__name__
        for rota in alvo_urls.urlpatterns
    }

    assert montados == {
        f"alvo/{prefixo}/": f"alvo.{pasta}.urls"
        for pasta, prefixo, *_ in MICROSSERVICOS
    }


def test_rotas_do_alvo_ficam_sob_api_v1():
    assert reverse("processos-convocacao-list") == (
        "/api/v1/alvo/processos-convocacao/"
    )
    assert reverse("concursos-list") == (
        "/api/v1/alvo/processos-concursos/concursos/"
    )
