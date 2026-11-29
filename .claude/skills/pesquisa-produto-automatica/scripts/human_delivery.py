"""Offline presentation helpers. No AI, research, copywriting or remote writes.

Input is a human-reviewed editorial classification, NOT automatically inferred
from format/narrator/hook. Renderers never approve claims or publication.
"""
import re

INTERNAL = re.compile(
    r'\b(?:concept_id|decision_ids?|claim_ids?|pattern_id|observation_ids?|research_observations|author_decisions)\b|'
    r'\b(?:VOC|EV|CL|D)-[A-Za-z0-9]+|'
    r'\b(?:spreadsheet|planilha|see sheet|Voz do cliente|Mapa para escrever)\b|'
    r'\b[A-Z]{1,3}[1-9][0-9]*:[A-Z]{1,3}[1-9][0-9]*\b|'
    r'\b(?:cell|célula|sheet|aba)\s+[A-Z]{1,3}[1-9][0-9]*\b', re.I)


def menu_rows(source):
    """Observed sample first; legacy families are labeled hypotheses, not data."""
    if 'research_observations' in source:
        from breakthrough import normalizar_breakthrough
        obs = normalizar_breakthrough(source)['research_observations']
        return [(p['label'], p['dimension'],
                 f"{p['count']}/{p['denominator']} unique ads" if p['count'] is not None else 'unknown',
                 f"{p['status']} / {p['scope']}" + (
                     f"; unknown visual: {p['unknown_count']}" if p['dimension'] == 'visual_format' else ''),
                 '\n'.join(p['references'])) for p in obs['patterns']]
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
             f"Hypothesis only: {f['status']} / {f['review']}",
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
    observed = 'research_observations' in source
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
        texto(guide, 'A3', 'Leia VOC e padrões observados → examine referências de outros nichos → escolha conceito/formato/produção → solicite hipótese de teste e brief.')
        texto(guide, 'A4', 'Verde: leitura humana. Azul: fontes preservadas. Amarelo: autoria.')
        texto(guide, 'A5', 'Nenhuma IA roda nas células. Selecionar não atualiza mapa, brief ou documento externo.')
        menu = wb[names[1]]
        texto(menu, 'A3', 'Escolha exclusiva do autor (opcional):')
        menu['B3'].fill = PatternFill('solid', fgColor='FFFFF2CC')
        texto(menu, 'A1', 'Padrões observados na amostra' if observed else 'Hipóteses editoriais — não frequências observadas')
        headers = ('Padrão', 'Dimensão', 'Frequência na amostra', 'Status / escopo', 'Referências') if observed else ('Família sugerida', 'Argumento', 'Base da hipótese', 'Status / revisão', 'Ideias, não anúncios')
        for col, header in enumerate(headers, 1):
            texto(menu, menu.cell(4, col).coordinate, header)
        for number, row in enumerate(rows, 5):
            for col, value in enumerate(row, 1):
                texto(menu, menu.cell(number, col).coordinate, value)
        if rows and not observed:
            dv = DataValidation(type='list', formula1=f"'Ângulos para escolher'!$A$5:$A${4 + len(rows)}", allow_blank=True)
            dv.errorStyle = 'stop'; dv.showErrorMessage = True
            menu.add_data_validation(dv); dv.add('B3')
        texto(wb[names[2]], 'A3', 'Síntese de pesquisa; consciência proposta, não decisão autoral. Não inferir produção.')
        for row, (key, value) in enumerate(source.get('research_summary', {}).items(), 5):
            texto(wb[names[2]], f'A{row}', key)
            texto(wb[names[2]], f'B{row}', value)
        if observed:
            texto(guide, 'A7', '\n'.join(source['research_observations']['limitations']))
        texto(wb[names[3]], 'A3', 'Produção pendente de decisão autoral explícita. Pesquisa pode ser preenchida sem definir produção.')
        texto(wb[names[3]], 'A4', 'Evidência → escolha do autor → hipótese de teste. Não escolher espelho, narrador ou formato e depois justificar; sem copy autoral.')
        wb.save(output)
    finally:
        wb.close()


def render_external_brief(sections, *, author_decisions=None, internal_identifiers=()):
    """Render supplied English strategic prose; never generate author copy.

Private internal_identifiers are rejected as literal tokens, never rendered.
Markers enforce only structural reasoning. Human review must check English,
source fidelity, concrete rationale and unsupported claims; regex is not QA.
"""
    from breakthrough import normalizar_breakthrough
    from research_observations import literal
    decisions = normalizar_breakthrough({'schema_version': '2.0', 'author_decisions': author_decisions})['author_decisions']
    unknown_choices = {'n/v', 'unknown', 'to be defined', 'n/a', 'pendente',
                       'pending', 'desconhecido', 'none', 'null', 'tbd', 'a definir'}
    for field in ('concept', 'format', 'production', 'source'):
        if literal(decisions.get(field)).casefold() in unknown_choices:
            raise ValueError('Explicit author choice required: ' + field)
    for title in ('Psychology', 'Production', 'CTA'):
        if not isinstance(sections.get(title), str) or not sections[title].strip():
            raise ValueError('Missing section: ' + title)
    text = '\n\n'.join(f'## {title}\n\n{sections[title]}' for title in ('Psychology', 'Production', 'CTA')) + '\n'
    if INTERNAL.search(text) or any(
            re.search(r'(?<!\w)' + re.escape(literal(ident)) + r'(?!\w)', text, re.I)
            for ident in internal_identifiers):
        raise ValueError('Internal navigation belongs in the private audit map')
    for marker in ('Observation:', 'Hypothesis:', 'Choice:'):
        if marker not in sections['Psychology']:
            raise ValueError('Psychology needs observation, hypothesis and choice')
    psychology = sections['Psychology']
    if not psychology.index('Observation:') < psychology.index('Choice:') < psychology.index('Hypothesis:'):
        raise ValueError('Required order: observation → author choice → test hypothesis')
    if 'Test:' not in text:
        raise ValueError('Explicit proposed test required')
    return text
