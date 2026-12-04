"""Read-only admission observations; the unchanged worker owns reservations."""
import time


class Budget:
    def __init__(self, state, *, round_start, cash_at_start, estates):
        self.state,self.round_start,self.cash_at_start,self.estates=state,round_start,cash_at_start,estates

    def total(self):
        from .anthropic_credit import pending_exposure
        with self.state.transaction(_read_only=True) as db:
            names=self.state.sql(db,'SELECT identity FROM state_accounts WHERE identity LIKE ?',('model-microdollars:%',)).fetchall()
            return sum(int(self.state._totals(db,r[0])['charged'])+pending_exposure(self.state,db,r[0]) for r in names)

    def admit(self, request):
        from .admission_policy import normal, deployment_limits
        normal(authorized=True, estate=self.estates.get(request['estate_id'], {}), budget_available=True)
        limits=deployment_limits('demo')
        required=limits.reserve_microdollars+limits.forecast_microdollars
        # Refuse stale deployment observations before reserving a durable run.
        estate_config=self.estates.get(request["estate_id"], {})
        observation=estate_config.get("runner", {}).get("platform_cost_observation")
        if observation is not None and time.time()-float(observation["observed_at"])>86400:
            raise ValueError("RUNNER_PLATFORM_COST_OBSERVATION_STALE")
        from .provider_budget import report
        from .build_phase import shared_physical_rows,physical_status
        if self.cash_at_start-(self.total()-self.round_start)<required:
            raise ValueError('DEMO_CASH_PROTECTS_8USD_PLUS_4USD_FORECAST')
        ai=report(self.state,time.time())['providers']['anthropic']
        headroom=ai['ceiling_microdollars']-ai['committed_microdollars']
        if headroom<required:raise ValueError('DEMO_SHARED_CAP_PROTECTS_8USD_PLUS_4USD_FORECAST')
        with self.state.transaction(_read_only=True) as db:
            physical=physical_status(*shared_physical_rows(self.state,db,time.time()),time.time())
        if physical['limits']['INVESTIGATION']-physical['used']['INVESTIGATION']<80:
            raise ValueError('DEMO_SHARED_PHYSICAL_HEADROOM')
        estate=self.estates.get(request['estate_id'])
        if estate is None:raise ValueError('DEMO_ESTATE_NOT_INSTALLED')
        return {'physical':physical,'anthropic_headroom':headroom}
