import unittest
from investigator.installed_usage_preflight import require_policy

class State:
    def __init__(self): self.calls=[];self.policy={'daily_limits':{'cloud_calls':20}}
    def get(self,kind,identity):
        self.calls.append((kind,identity))
        if (kind,identity)!=('usage_policy','shared-scope'):raise KeyError(identity)
        return {'body':self.policy}

class InstalledUsageTests(unittest.TestCase):
    def test_estate_and_shared_usage_scope_are_independent(self):
        state=State()
        self.assertIs(require_policy(state,{'environment':'shared-scope','estate':'new-estate'}),state.policy)
        self.assertEqual(state.calls,[('usage_policy','shared-scope')])
    def test_missing_binding_refuses_without_creating_or_falling_back(self):
        state=State()
        with self.assertRaisesRegex(ValueError,'^INSTALLED_USAGE_ENVIRONMENT_NOT_FOUND$'):
            require_policy(state,{'environment':'uninstalled-scope'})
        self.assertEqual(state.calls,[('usage_policy','uninstalled-scope')])

if __name__=='__main__':unittest.main()
