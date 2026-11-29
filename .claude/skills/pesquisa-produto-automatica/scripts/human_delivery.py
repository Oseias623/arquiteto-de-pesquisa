"""Offline presentation helpers. No AI, research, copywriting or remote writes.

Input is a human-reviewed editorial classification, NOT automatically inferred
from format/narrator/hook. Renderers never approve claims or publication.
"""
import re

INTERNAL = re.compile(
    r'\b(?:VOC|EV|CL|D)-[A-Za-z0-9]+|\b(?:concept_id|decision_ids?|claim_ids?)\b|'
    r'\b(?:spreadsheet|planilha|see sheet|Voz do cliente|Mapa para escrever)\b|'
    r'\b[A-Z]{1,3}[1-9][0-9]*:[A-Z]{1,3}[1-9][0-9]*\b|'
    r'\b(?:cell|célula|sheet|aba)\s+[A-Z]{1,3}[1-9][0-9]*\b', re.I)


def menu_rows(source):
    """One readable row per supplied family, not per execution idea."""
    families = source['families']
    lookup = {}
    for family in families:
        ident = family['id']
        if not isinstance(ident, str) or not ident or ident != ident.strip() or ident in lookup:
            raise ValueError('Family ID missing or duplicate')
        if family['status'] not in ('proposed', 'investigate', 'blocked'):
            raise ValueError('Status is not an editorial gate')
        if family['review'] not in ('pending', 'independent_reviewed'):
            raise ValueError('Independent review status required')
        if not isinstance(family['evidence'], list) or not family['evidence']:
            raise ValueError('Evidence prose required')
        lookup[ident] = []
    ids = set()
    for idea in source['ideas']:
        if idea['id'] in ids or idea['family'] not in lookup:
            raise ValueError('Duplicate idea or unresolved family')
        ids.add(idea['id'])
        if not isinstance(idea['enabled'], bool):
            raise ValueError('enabled must be explicit boolean')
        lookup[idea['family']].append(idea)
    return [(f['name'], f['argument'], '\n'.join(f['evidence']),
             f"{f['status']} / {f['review']}",
             f"{sum(i['enabled'] for i in lookup[f['id']])} active executions; "
             f"{len(lookup[f['id']])} classified ideas") for f in families]


def build_human_layer(base, output, source):
    """Add a generic human navigation shell to a NEW local XLSX only.

    Existing human tabs are rejected, not overwritten. Map/brief are honest
    placeholders until the author requests a source-grounded synthesis.
    """
    from pathlib import Path
    from openpyxl import load_workbook
    from openpyxl.styles import PatternFill
    from openpyxl.worksheet.datavalidation import DataValidation
    from montar_planilha import texto, preservar_roundtrip
    names = ['COMECE AQUI', 'Ângulos para escolher', 'Mapa para escrever', 'Brief do anúncio']
    base, output = Path(base), Path(output)
    if base.suffix.lower() != '.xlsx' or output.suffix.lower() != '.xlsx':
        raise ValueError('Only XLSX is supported')
    if base.resolve() == output.resolve() or output.exists():
        raise ValueError('A new output is required')
    rows = menu_rows(source)
    wb = load_workbook(base)
    try:
        if any(name in wb.sheetnames for name in names):
            raise ValueError('Human layer already exists; review manually')
        preservar_roundtrip(wb)
        for ws in wb:
            ws.sheet_properties.tabColor = '1E3863'
        for index, name in enumerate(names):
            ws = wb.create_sheet(name, index)
            ws.sheet_properties.tabColor = '38761D'
            ws.freeze_panes = 'A5'
            for col in 'ABCDE':
                ws.column_dimensions[col].width = 35
            texto(ws, 'A1', name)
        guide = wb[names[0]]
        texto(guide, 'A3', 'Escolha uma família → consulte o mapa → solicite o brief externo.')
        texto(guide, 'A4', 'Verde: leitura humana. Azul: fontes preservadas. Amarelo: autoria.')
        texto(guide, 'A5', 'Nenhuma IA roda nas células. Selecionar não atualiza mapa, brief ou documento externo.')
        menu = wb[names[1]]
        texto(menu, 'A3', 'Escolha exclusiva do autor (opcional):')
        menu['B3'].fill = PatternFill('solid', fgColor='FFFFF2CC')
        for col, header in enumerate(('Família', 'Argumento', 'Achados', 'Status / revisão', 'Execuções'), 1):
            texto(menu, menu.cell(4, col).coordinate, header)
        for number, row in enumerate(rows, 5):
            for col, value in enumerate(row, 1):
                texto(menu, menu.cell(number, col).coordinate, value)
        if rows:
            dv = DataValidation(type='list', formula1=f"'Ângulos para escolher'!$A$5:$A${4 + len(rows)}", allow_blank=True)
            dv.errorStyle = 'stop'; dv.showErrorMessage = True
            menu.add_data_validation(dv); dv.add('B3')
        texto(wb[names[2]], 'A3', 'Mapa interno pendente: recuperar evidências e contraprovas da família escolhida; não inferir escolha.')
        texto(wb[names[3]], 'A3', 'Apoio interno, não brief externo. Solicite síntese em inglês: Psychology → Production → CTA.')
        texto(wb[names[3]], 'A4', 'Explicar observação → hipótese → escolha → teste. Não redigir hooks, body ou CTA autoral.')
        wb.save(output)
    finally:
        wb.close()


def render_external_brief(sections):
    """Render supplied English strategic prose; never generate author copy.

Markers enforce only structural reasoning. Human review must check English,
source fidelity, concrete rationale and unsupported claims; regex is not QA.
"""
    for title in ('Psychology', 'Production', 'CTA'):
        if not isinstance(sections.get(title), str) or not sections[title].strip():
            raise ValueError('Missing section: ' + title)
    text = '\n\n'.join(f'## {title}\n\n{sections[title]}' for title in ('Psychology', 'Production', 'CTA')) + '\n'
    if INTERNAL.search(text):
        raise ValueError('Internal navigation belongs in the private audit map')
    for marker in ('Observation:', 'Hypothesis:', 'Choice:'):
        if marker not in sections['Psychology']:
            raise ValueError('Psychology needs observation, hypothesis and choice')
    if 'Test:' not in text:
        raise ValueError('Explicit proposed test required')
    return text
