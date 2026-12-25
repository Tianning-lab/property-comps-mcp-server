"""Validated, bounded queries. No credentials or billing settings in user input."""
import json
import re
from pathlib import Path

EVENT = 'successful-query'
NOTICE = ('Recorded historical sales, not live listings or certified appraisals. '
          'Preserve currencies, dates, missing fields and source coverage. '
          'Returned rows are not the entire market. No automatic widening of filters.')


def parse_input(value):
    if value is None:
        value = {}
    if not isinstance(value, dict):
        raise ValueError('Input must be a JSON object.')
    unknown = set(value) - {'mode', 'market', 'location', 'months', 'limit'}
    if unknown:
        raise ValueError('Unknown input fields. Use the documented query schema.')
    mode = value.get('mode', 'sample')
    if mode not in ('sample', 'live'):
        raise ValueError('mode must be sample or live.')
    if mode == 'sample':
        return {'mode': 'sample'}
    market = value.get('market', 'uk')
    if market not in ('uk', 'dxb'):
        raise ValueError('Only England/Wales (uk) and Dubai (dxb) are enabled.')
    location = value.get('location', '')
    if not isinstance(location, str) or not 1 <= len(location.strip()) <= 200:
        raise ValueError('Provide a postcode or Dubai area, 1–200 characters.')
    location = location.strip()
    if any(ord(c) < 32 for c in location):
        raise ValueError('Location must not contain control characters.')
    if market == 'uk':
        location = location.upper().replace(' ', '')
        if not re.fullmatch(r'(?:GIR0AA|[A-Z]{1,2}[0-9][A-Z0-9]?[0-9][A-Z]{2})', location):
            raise ValueError('Provide a complete England/Wales postcode, for example SW1A1AA.')
    query = {'market': market, 'location': location}
    for field, default, maximum in [('months', 24, 360), ('limit', 10, 25)]:
        number = value.get(field, default)
        if type(number) is not int or not 1 <= number <= maximum:
            raise ValueError(f'{field} must be an integer from 1 to {maximum}.')
        query[field] = number
    return {'mode': mode, **query}


def validate_response(data, query):
    if not isinstance(data, dict) or data.get('error') or data.get('success') is False:
        raise ValueError('The property source did not return usable evidence.')
    rows = data.get('results')
    if not isinstance(rows, list) or any(not isinstance(row, dict) for row in rows):
        raise ValueError('The property source returned an unexpected results shape.')
    if len(rows) > query['limit']:
        raise ValueError('The source exceeded the requested record cap.')
    meta = data.get('_meta')
    if not isinstance(meta, dict) or meta.get('market') != query['market']:
        raise ValueError('Source market metadata is missing or does not match the query.')
    if meta.get('currency') != {'uk': 'GBP', 'dxb': 'AED'}[query['market']]:
        raise ValueError('Source currency is missing or unexpected.')
    return data


async def execute(value, fetch, emit, check_billing):
    parsed = parse_input(value)
    if parsed['mode'] == 'sample':
        data = json.loads((Path(__file__).parent.parent / 'sample.json').read_text(encoding='utf8'))
        envelope = {'mode': 'sample', 'market': 'uk', 'query': data['query_params'],
                    'returned_count': len(data['results']), 'notice': data['sample_notice'], 'data': data}
        await emit(envelope, None)
        return
    query = {k: v for k, v in parsed.items() if k != 'mode'}
    # Check configured pricing and budget before spending upstream resources.
    check_billing()
    data = validate_response(await fetch(query), query)
    envelope = {'mode': 'live', 'market': query['market'], 'query': query,
                'returned_count': len(data['results']), 'notice': NOTICE, 'data': data}
    # One envelope/event for one query, never one event for every sale record.
    await emit(envelope, EVENT)
