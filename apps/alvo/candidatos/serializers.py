"""Corpos das rotas de candidatos, para o OpenAPI.

Não validam no BFF: a validação é do MS-Candidatos.
"""

from rest_framework import serializers


class ConvocacaoCandidatosSerializer(serializers.Serializer):
    """Candidatos a marcar como convocados em um processo."""

    concurso_uuid = serializers.UUIDField(help_text="UUID do concurso.")
    processo_uuid = serializers.UUIDField(
        help_text="UUID do processo de convocação."
    )
    candidatos = serializers.ListField(
        child=serializers.CharField(),
        help_text="UUIDs dos candidatos a convocar.",
    )
    foi_convocado = serializers.BooleanField(
        required=False, help_text="Enviado pelo frontend como verdadeiro."
    )


class DesconvocacaoCandidatosSerializer(serializers.Serializer):
    """Processo e cargo cujos candidatos deixam de estar convocados."""

    processo_uuid = serializers.UUIDField(
        help_text="UUID do processo de convocação."
    )
    codigo_cargo = serializers.CharField(
        required=False,
        help_text="Código do cargo; sem ele, vale para todo o processo.",
    )
