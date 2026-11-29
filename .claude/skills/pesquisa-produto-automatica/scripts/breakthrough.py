"""Contrato aditivo de pesquisa. Gates são de revisão, nunca autorização de publicação."""
from copy import deepcopy


def normalizar_breakthrough(data):
    """Valida IDs/referências; preserva literais e campos desconhecidos do produtor."""
    result = deepcopy(data)
    if result.get('schema_version') != '2.0':
        raise ValueError('breakthrough.schema_version deve ser 2.0')
    ids = set()
    for collection, key in [('evidencias', 'evidence_id'), ('claims', 'claim_id'), ('decisoes', 'decision_id')]:
        for row in result.setdefault(collection, []):
            ident = row.get(key)
            if not isinstance(ident, str) or not ident or ident != ident.strip() or ident in ids:
                raise ValueError(f'ID ausente, duplicado ou não literal: {ident!r}')
            ids.add(ident)
    evidence_ids = {r['evidence_id'] for r in result['evidencias']}
    claim_ids = {r['claim_id'] for r in result['claims']}
    for claim in result['claims']:
        support = claim.get('suporte', [])
        if not isinstance(support, list) or any(not isinstance(doc, str) for doc in support):
            raise ValueError('suporte deve ser lista de documentos identificados por texto')
        unknown = {'', 'n/v', 'unknown', 'desconhecido', 'n/a', 'none', 'null', 'to be defined'}
        identified = [doc for doc in support if doc.strip().casefold() not in unknown]
        claim['gate'] = 'pendente_revisao_documental' if identified else 'bloqueado_sem_suporte'
        claim.setdefault('mecanismo', 'n/v')
    for decision in result['decisoes']:
        for field in ('a_favor', 'contra'):
            refs = decision.setdefault(field, [])
            if not isinstance(refs, list) or any(ref not in evidence_ids | claim_ids for ref in refs):
                raise ValueError(f'Referência não resolvida em {decision["decision_id"]}.{field}')
        claim_refs = decision.get('claim_ids', [])
        if not isinstance(claim_refs, list) or any(ref not in claim_ids for ref in claim_refs):
            raise ValueError('claim_ids não resolvidos')
        decision['gate'] = 'revisar_contraprova' if decision['contra'] else 'hipotese_pendente'
        for field in ('consciencia', 'sofisticacao', 'hipotese_rival', 'efeito_escrita', 'proximo_dado'):
            decision.setdefault(field, 'n/v')
    if 'research_observations' in result:
        from research_observations import normalize_observations
        result['research_observations'] = normalize_observations(result['research_observations'])
    from research_observations import literal
    patterns = {p['pattern_id'] for p in result.get('research_observations', {}).get('patterns', [])}
    hypothesis_ids = set()
    for hypothesis in result.get('hypotheses', []):
        ident = literal(hypothesis['hypothesis_id'])
        if ident in hypothesis_ids or hypothesis.get('status') not in ('suggested', 'investigate', 'blocked'):
            raise ValueError('Hypothesis needs unique ID and explicit draft status')
        hypothesis_ids.add(ident)
        if any(key in hypothesis for key in ('count', 'denominator', 'frequency')):
            raise ValueError('Hypotheses are not observed frequencies')
        refs = hypothesis.get('observation_ids', [])
        if not isinstance(refs, list) or any(literal(ref) not in patterns for ref in refs):
            raise ValueError('Unresolved observation reference')
    decisions = result.get('author_decisions', {})
    if not isinstance(decisions, dict):
        raise ValueError('author_decisions must be an object')
    if decisions:
        if decisions.get('status') != 'confirmed_by_author':
            raise ValueError('Unconfirmed suggestions belong in hypotheses, not author_decisions')
        literal(decisions.get('source'))
    return result
