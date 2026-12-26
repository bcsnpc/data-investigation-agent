"""Typed filter compilation. No model, native query or current-clock fallback."""
import unittest
from copy import deepcopy
from investigator.adapters.ticket_scope_filters import predicate, compose, date_column
from investigator.adapters.intake_candidate_scope import compile_scope, FilterColumnNeedsInput
import test_ticket_target_confirmation as target_tests


class FilterShapes(unittest.TestCase):
    def setUp(self):
        helper = target_tests.TargetConfirmationTests()
        self.factory, self.intake, self.native, self.f = helper.fixture()
        self.addCleanup(helper.doCleanups)
        self.column = deepcopy(next(a for a in self.f.model['context']['model_assets']
                           if a['kind'] == 'SemanticColumn' and a['name'] == 'Region'))
        self.column.update(id='test-filter-column',name='Filter column')
        self.f.model['context']['model_assets'].append(self.column)

    def query(self, filters):
        return compile_scope(self.f.model, self.f.measure['id'], self.f.visual['id'],
                             filters, ticket_scope=True)['query']

    def test_single_list_and_different_columns_preserve_all_predicates(self):
        key = self.column['id']
        self.assertIn('TREATAS', self.query([predicate(key, 'North')]))
        self.assertIn('BLANK()', self.query([predicate(key, None)]))
        self.assertIn('"South"', self.query([predicate(key, ['North', 'South'])]))
        other = deepcopy(self.column); other.update(id=key+'other', name='Other')
        self.f.model['context']['model_assets'].append(other)
        query = self.query([predicate(key, 'North'), predicate(other['id'], 'South')])
        self.assertIn('[Filter column]', query); self.assertIn('[Other]', query)
        self.assertIn('"North"', query); self.assertIn('"South"', query)

    def test_between_and_same_column_conjunction(self):
        self.column['metadata']['dataType'] = 'int64'
        key = self.column['id']
        query = self.query([predicate(key, {'between':[2, 8]}), predicate(key, [3, 7])])
        self.assertIn('>=2', query); self.assertIn('<=8', query)
        self.assertIn('TREATAS({3,7}', query)
        self.column['metadata']['dataType']='double'
        self.assertIn('<=8.5',self.query([predicate(key,{'between':[2,8.5]})]))

    def test_date_range_includes_entire_last_day_for_timestamps_and_iso_text(self):
        for typ in ('dateTime', 'string'):
            self.column['metadata']['dataType'] = typ
            query = self.query([predicate(self.column['id'], {'from':'2024-02-28','to':'2024-02-29'}, calendar=True)])
            self.assertIn('>=DATE(2024,2,28)', query)
            self.assertIn('<DATE(2024,3,1)', query)
            self.assertEqual('DATEVALUE(' in query, typ == 'string')

    def test_relative_dates_are_anchored_and_never_volatile(self):
        self.column['metadata']['dataType'] = 'dateTime'
        query = self.query([predicate(self.column['id'], {'relative_date':{
            'anchor':'2024-03-01','unit':'day','count':3,'direction':'past'}})])
        self.assertIn('DATE(2024,2,28)', query); self.assertNotIn('TODAY', query)
        with self.assertRaisesRegex(ValueError, 'SAVED_ANCHOR'):
            predicate(self.column['id'], {'relative_date':{'unit':'day','count':3,'direction':'past'}})
        for unit in ('week','month','year'):
            for direction in ('past','future'):
                query=self.query([predicate(self.column['id'],{'relative_date':{
                    'anchor':'2024-03-01','unit':unit,'count':1,'direction':direction}})])
                self.assertIn('KEEPFILTERS',query);self.assertNotIn('TODAY',query)

    def test_invalid_unknown_or_reversed_shapes_fail_closed(self):
        for value in ({'from':'2024-03-01','to':'2024-02-01'}, {'between':[1]}, {'not':'North'}):
            with self.assertRaises(ValueError): predicate(self.column['id'], value, calendar='from' in value)
        with self.assertRaises(ValueError): compose([{'field_id':'x','operator':'OR','values':[1]}])
        self.column['metadata']['dataType']='int64'
        with self.assertRaisesRegex(ValueError,'RENDER_DATE_COLUMN_TYPE'):
            self.query([predicate(self.column['id'],{'from':'2024-02-01','to':'2024-02-02'},calendar=True)])

    def test_multiple_date_columns_never_pick_first(self):
        self.column['metadata']['dataType'] = 'dateTime'
        other = deepcopy(self.column); other.update(id='other-date', name='Other date')
        self.f.model['context']['model_assets'].append(other)
        # Two model dates without a uniquely bound page date are ambiguous.
        with self.assertRaises(FilterColumnNeedsInput): date_column(self.f.model, self.f.visual['id'])


if __name__ == '__main__': unittest.main()
