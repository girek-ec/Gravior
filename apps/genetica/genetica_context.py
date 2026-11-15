"""Contexto GE-03 de GRAVIOR: pestañas técnicas agrupadas por línea genética.
Guardar en apps/genetica/genetica_context.py e importar desde la vista existente.
No modifica modelos, registros ni migraciones.
"""
from collections import defaultdict
from .models import GeneticLine, GeneticTechnicalSection, GeneticTechnicalItem


def get_genetic_line_blocks():
    """Devuelve bloques ordenados, filtrados y seguros por línea genética."""
    lines = list(GeneticLine.objects.filter(is_active=True).order_by("order", "pk"))
    if not lines:
        return []

    blocks_by_line = {line.pk: {"line": line, "tabs": []} for line in lines}
    sections = list(
        GeneticTechnicalSection.objects.filter(
            is_active=True, genetic_line_id__in=blocks_by_line
        ).order_by("order", "pk")
    )
    if not sections:
        return []

    sections_by_id = {section.pk: section for section in sections}
    entries_by_section = defaultdict(list)
    entries = (
        GeneticTechnicalItem.objects.filter(
            is_active=True, section_id__in=sections_by_id
        )
        .select_related("document")
        .order_by("order", "pk")
    )
    for item in entries:
        section = sections_by_id[item.section_id]
        document = item.document
        # No publicar documentos desactivados o asociados a otra línea genética.
        item.public_document_url = None
        if (
            document is not None
            and document.is_active
            and document.genetic_line_id == section.genetic_line_id
            and document.file
        ):
            item.public_document_url = document.file.url
        entries_by_section[item.section_id].append(item)

    for section in sections:
        blocks_by_line[section.genetic_line_id]["tabs"].append({
            "tab": section,
            "entries": entries_by_section.get(section.pk, []),
        })
    return [block for block in blocks_by_line.values() if block["tabs"]]
