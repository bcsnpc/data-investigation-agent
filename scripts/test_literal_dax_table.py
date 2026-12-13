import unittest
from investigator.literal_dax_table import declared_columns

class LiteralTableTests(unittest.TestCase):
    def test_only_literal_declarations_are_recognized_without_values(self):
        value='DATATABLE("region",STRING,"amount",INTEGER,{{"North",123},{"South",456}})'
        self.assertEqual(declared_columns(value),['region','amount'])
        for invalid in [value+' EVALUATE anything',value.replace('123','SUM(Other[amount])'),
                        value.replace('123','TODAY()'),value.replace('"South",456','"South"'),
                        value.replace('DATATABLE','UNION'),value.replace('"amount",INTEGER','"region",INTEGER')]:
            with self.subTest(invalid=invalid):self.assertIsNone(declared_columns(invalid))

if __name__=='__main__':unittest.main()
