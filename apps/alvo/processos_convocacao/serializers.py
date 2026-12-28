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
