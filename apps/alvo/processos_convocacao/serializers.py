"""Corpos das rotas de processos de convocação, para o OpenAPI.

Não validam no BFF: a validação é do MS-ProcessosConvocacao.
"""

from rest_framework import serializers


class AtualizacaoProcessoConvocacaoSerializer(serializers.Serializer):
    """Dados editáveis de um processo de convocação."""

    concurso_uuid = serializers.UUIDField(help_text="UUID do concurso.")
    concurso_nome = serializers.CharField(help_text="Nome do concurso.")
    descricao = serializers.CharField(help_text="Descrição do processo.")
    tipo_escolha = serializers.CharField(
        required=False,
        help_text=(
            "NOVA_AUTORIZACAO, REPOSICAO, RECONVOCAO ou MANDADO_JUDICIAL."
        ),
    )
    status = serializers.CharField(
        required=False,
        help_text="PENDENTE, EM_ANDAMENTO, FINALIZADO ou CANCELADO.",
    )
    data_convocacao = serializers.DateTimeField(
        required=False, help_text="Data e hora da convocação."
    )
    data_corte_vagas = serializers.DateTimeField(
        required=False, help_text="Data e hora de corte das vagas."
    )


class CriacaoProcessoConvocacaoSerializer(
    AtualizacaoProcessoConvocacaoSerializer
):
    """Dados para criar um processo de convocação."""

    passo = serializers.IntegerField(
        required=False,
        min_value=1,
        max_value=4,
        help_text="Etapa do fluxo de criação; o padrão é 1.",
    )


class PassoProcessoConvocacaoSerializer(serializers.Serializer):
    """Etapa do fluxo de criação em que o processo está."""

    passo = serializers.IntegerField(
        min_value=1, max_value=4, help_text="Etapa de 1 a 4."
    )


class CargoDoProcessoSerializer(serializers.Serializer):
    """Cargo a criar ou a atualizar no processo."""

    uuid = serializers.UUIDField(
        required=False,
        allow_null=True,
        help_text="UUID do vínculo existente; omita para criar um novo.",
    )
    cargo_uuid = serializers.UUIDField(help_text="UUID do cargo.")
    cargo_nome = serializers.CharField(help_text="Nome do cargo.")
    cargo_codigo = serializers.IntegerField(
        required=False, help_text="Código do cargo."
    )
    vagas = serializers.IntegerField(
        required=False, help_text="Total de vagas do cargo."
    )
    candidatos_geral = serializers.IntegerField(
        required=False, help_text="Candidatos da lista geral."
    )
    candidatos_pcd = serializers.IntegerField(
        required=False, help_text="Candidatos da lista PCD."
    )
    candidatos_nna = serializers.IntegerField(
        required=False, help_text="Candidatos da lista NNA."
    )
    total_candidatos = serializers.IntegerField(
        required=False, help_text="Total de candidatos do cargo."
    )
    candidatos_uuids = serializers.ListField(
        child=serializers.CharField(),
        required=False,
        help_text="UUIDs dos candidatos convocados para o cargo.",
    )


class CargosDoProcessoSerializer(serializers.Serializer):
    """Lista completa de cargos do processo e percentuais de reserva."""

    porcentagem_nna = serializers.FloatField(
        required=False, help_text="Fração reservada a NNA, de 0 a 1."
    )
    porcentagem_pcd = serializers.FloatField(
        required=False, help_text="Fração reservada a PCD, de 0 a 1."
    )
    cargos = CargoDoProcessoSerializer(
        many=True,
        help_text="Cargos do processo; os que não vierem são removidos.",
    )
