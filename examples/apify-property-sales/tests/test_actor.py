import copy
import json
import unittest
from decimal import Decimal
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

import jsonschema

from src.core import EVENT, execute, parse_input
from src.__main__ import check_billing, emit

ROOT = Path(__file__).resolve().parents[1]


class ActorTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.fetch = AsyncMock(return_value={'results': [{'price': 123}], '_meta': {'market': 'uk', 'currency': 'GBP'}})
        self.emit = AsyncMock()
        self.billing = lambda: None
        self.query = {'mode': 'live', 'market': 'uk', 'location': 'SW1A 1AA', 'limit': 3}

    async def test_sample_never_fetches_or_charges_and_matches_schema(self):
        await execute({'mode': 'sample', 'market': 'dxb', 'location': 'Dubai Marina'}, self.fetch, self.emit, self.billing)
        self.fetch.assert_not_called()
        envelope, event = self.emit.call_args.args
        self.assertIsNone(event)
        self.assertEqual(envelope['market'], 'uk')
        self.assertEqual(envelope['data']['_meta']['data_through'], '2026-10-30')
        schema = json.loads((ROOT / '.actor/dataset_schema.json').read_text())['fields']
        jsonschema.validate(envelope, schema)

    async def test_one_event_for_whole_query_preserves_all_metadata(self):
        self.fetch.return_value['results'] = [{'price': 1}, {'price': None}]
        self.fetch.return_value['_meta']['scope'] = 'returned_rows'
        await execute(self.query, self.fetch, self.emit, self.billing)
        self.fetch.assert_awaited_once_with({'market': 'uk', 'location': 'SW1A1AA', 'months': 24, 'limit': 3})
        self.emit.assert_awaited_once()
        envelope, event = self.emit.call_args.args
        self.assertEqual(event, EVENT)
        self.assertEqual(envelope['data'], self.fetch.return_value)
        self.assertEqual(envelope['returned_count'], 2)

    async def test_valid_zero_match_query_is_success(self):
        self.fetch.return_value['results'] = []
        await execute(self.query, self.fetch, self.emit, self.billing)
        self.assertEqual(self.emit.call_args.args[0]['returned_count'], 0)
        self.assertEqual(self.emit.call_args.args[1], EVENT)

    async def test_invalid_inputs_never_fetch_or_bill(self):
        for override in [{'limit': 26}, {'limit': True}, {'months': 0}, {'months': 2.5},
                         {'market': 'nyc'}, {'location': 'London'}, {'location': 'SW1A1AA\nX'},
                         {'url': 'https://example.com'}, {'token': 'secret'}, {'mode': 'other'}]:
            with self.subTest(override=override), self.assertRaises(ValueError):
                await execute({**self.query, **override}, self.fetch, self.emit, self.billing)
        self.fetch.assert_not_called()
        self.emit.assert_not_called()

    async def test_upstream_error_or_bad_shape_never_emits_or_charges(self):
        for response in [None, [], {'error': 'unavailable'}, {'results': 'bad'},
                         {'results': [], '_meta': {'market': 'dxb', 'currency': 'AED'}},
                         {'results': [], '_meta': {'market': 'uk', 'currency': 'USD'}},
                         {'results': [{}]*4, '_meta': {'market': 'uk', 'currency': 'GBP'}}]:
            self.fetch.return_value = response
            with self.subTest(response=response), self.assertRaises(ValueError):
                await execute(self.query, self.fetch, self.emit, self.billing)
        self.fetch.side_effect = TimeoutError('upstream')
        with self.assertRaises(TimeoutError):
            await execute(self.query, self.fetch, self.emit, self.billing)
        self.emit.assert_not_called()

    async def test_budget_failure_prevents_source_request(self):
        def no_budget():
            raise ValueError('No budget')
        with self.assertRaises(ValueError):
            await execute(self.query, self.fetch, self.emit, no_budget)
        self.fetch.assert_not_called()

    async def test_dubai_preserves_source_specific_fields(self):
        original = {'results': [{'actual_worth': 300000, 'sale_date': '2026-01-01'}],
                    '_meta': {'market': 'dxb', 'currency': 'AED', 'data_through': '2026-02-01'}}
        self.fetch.return_value = copy.deepcopy(original)
        await execute({'mode': 'live', 'market': 'dxb', 'location': 'Dubai Marina'}, self.fetch, self.emit, self.billing)
        self.assertEqual(self.emit.call_args.args[0]['data'], original)

    async def test_emit_uses_one_sdk_envelope_and_detects_unpaid_event(self):
        push = AsyncMock(return_value=SimpleNamespace(charged_count=1))
        with patch('src.__main__.Actor.push_data', push):
            await emit({'data': {'results': [{}, {}]}}, EVENT)
            push.assert_awaited_once_with({'data': {'results': [{}, {}]}}, charged_event_name=EVENT)
            push.return_value = SimpleNamespace(charged_count=0)
            with self.assertRaises(ValueError):
                await emit({'data': {}}, EVENT)


class BillingTests(unittest.TestCase):
    def test_rejects_missing_event_wrong_price_extra_fees_and_no_budget(self):
        for ppe, prices, remaining in [(False, {}, 1), (True, {}, 1),
                                      (True, {EVENT: Decimal('.02')}, 1),
                                      (True, {EVENT: Decimal('.01'), 'apify-actor-start': Decimal('.01')}, 1),
                                      (True, {EVENT: Decimal('.01')}, 0)]:
            info = SimpleNamespace(is_pay_per_event=ppe, per_event_prices=prices)
            manager = SimpleNamespace(get_pricing_info=lambda: info, calculate_max_event_charge_count_within_limit=lambda name: remaining)
            with patch('src.__main__.Actor.get_charging_manager', return_value=manager), self.assertRaises(ValueError):
                check_billing()

    def test_approved_pricing_allows_live_query(self):
        info = SimpleNamespace(is_pay_per_event=True, per_event_prices={EVENT: Decimal('.01')})
        manager = SimpleNamespace(get_pricing_info=lambda: info, calculate_max_event_charge_count_within_limit=lambda name: 1)
        with patch('src.__main__.Actor.get_charging_manager', return_value=manager):
            check_billing()

    def test_examples_validate_against_input_schema(self):
        schema = json.loads((ROOT / '.actor/input_schema.json').read_text())
        for value in [{'mode': 'sample'}, {'mode': 'live', 'market': 'uk', 'location': 'SW1A1AA'},
                      {'mode': 'live', 'market': 'dxb', 'location': 'Dubai Marina', 'limit': 25}]:
            jsonschema.validate(value, schema)
            parse_input(value)


if __name__ == '__main__':
    unittest.main()
