"""Structural audit of a declared ad sample, not independent source verification.

No network, classifier or production decision. Caller supplies reviewed evidence.
Counts always use unique literal ad IDs; ideas never enter the denominator.
"""
from copy import deepcopy
from urllib.parse import urlsplit


def literal(value):
    if not isinstance(value, str) or not value or value != value.strip():
        raise ValueError('Expected nonempty literal ID/text')
    return value


def reference(value):
    if not isinstance(value, str) or value != value.strip():
        raise ValueError('Expected source URL')
    parsed = urlsplit(value)
    if parsed.scheme not in ('https', 'http') or not parsed.netloc:
        raise ValueError('Expected source URL')
    return value


def normalize_observations(source):
    """Deduplicate identical records, reject conflicts; recompute all counts."""
    result = deepcopy(source)
    if result.get('sampling_unit') != 'unique_ad_id':
        raise ValueError('sampling_unit must be unique_ad_id; not ideas or people')
    scope = result.get('scope')
    if scope not in ('niche', 'cross_niche'):
        raise ValueError('Explicit niche or cross_niche scope required')
    if not isinstance(result.get('limitations'), list) or not result['limitations']:
        raise ValueError('Sample limitations required')
    for limit in result['limitations']:
        literal(limit)
    sample = {}
    for row in result['sample']:
        ident = literal(row['ad_id'])
        if row.get('verified') is not True or row.get('scope') != scope:
            raise ValueError('Only verified same-scope references belong in the sample')
        reference(row.get('reference'))
        if row.get('visual_verified') is True:
            reference(row.get('visual_reference'))
        if ident in sample and row != sample[ident]:
            raise ValueError('Conflicting duplicate ad; review before counting')
        sample[ident] = row
    result['sample'] = list(sample.values())
    ids = set()
    for pattern in result['patterns']:
        ident = literal(pattern['pattern_id'])
        if ident in ids:
            raise ValueError('Duplicate pattern ID')
        ids.add(ident)
        literal(pattern['label'])
        if pattern.get('dimension') not in ('angle', 'big_idea', 'hook', 'visual_format', 'proof', 'offer', 'mechanism'):
            raise ValueError('Unknown pattern dimension')
        refs = pattern['ad_ids']
        if not isinstance(refs, list) or not isinstance(pattern.get('unverified_ad_ids', []), list):
            raise ValueError('ad_ids must be lists')
        refs = refs + pattern.get('unverified_ad_ids', [])
        if not isinstance(refs, list) or any(literal(r) not in sample for r in refs):
            raise ValueError('Unresolved ad reference')
        refs = list(dict.fromkeys(refs))
        visual = pattern['dimension'] == 'visual_format'
        eligible = {key for key, row in sample.items() if not visual or row.get('visual_verified') is True}
        unknown = set(sample) - eligible
        # Retain supplied unverified classifications for audit, never as findings.
        pattern['unverified_ad_ids'] = [r for r in refs if r in unknown]
        pattern['ad_ids'] = [r for r in refs if r in eligible]
        pattern['count'] = len(pattern['ad_ids']) if eligible else None
        pattern['denominator'] = len(eligible)
        pattern['unknown_count'] = len(unknown)
        pattern['status'] = 'observed' if pattern['ad_ids'] else ('not_observed_in_sample' if eligible else 'unknown')
        pattern['sampling_unit'] = 'unique_ad_id'
        pattern['scope'] = scope
        pattern['references'] = [sample[r]['reference'] for r in pattern['ad_ids']]
    return result
