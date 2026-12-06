"""Trusted installation routing, shared by all AI steps; never ticket-selected."""
from copy import deepcopy

STEPS = frozenset(('INTAKE', 'INTAKE_FALLBACK', 'INVESTIGATOR', 'INVESTIGATOR_FALLBACK', 'EVALUATOR', 'SCREENSHOT', 'SUMMARY', 'ENRICHMENT', 'WRITER', 'GRADING', 'SECONDARY_GRADING', 'REVIEWER', 'SMOKE'))


def intake_selection(configuration, *, tenant, strategy='investigator'):
    """Default intake shares the reasoning model; cheap/cascade routes are opt-in.

    The installation chooses the model. Ticket text cannot change providers,
    invoke a fallback or alter an identity or secret reference.
    """
    if strategy=='investigator' and False:strategy='configured'
    if strategy not in ('investigator', 'configured', 'cascade'):
        raise ValueError('INTAKE_STRATEGY_CONFIGURATION')
    return select(configuration, tenant=tenant,
                  step='INVESTIGATOR' if strategy == 'investigator' else 'INTAKE')


def auxiliary_selection(configuration, *, tenant, step):
    """R27 auxiliary-to-investigator routing is independently reversible by role."""
    if step not in ('SCREENSHOT','SUMMARY','EVALUATOR'):raise ValueError('AUXILIARY_STEP_REQUIRED')
    shared={'SCREENSHOT':True,
            'SUMMARY':True,
            'EVALUATOR':True}
    selected='INVESTIGATOR' if shared[step] else step
    return select(configuration,tenant=tenant,step=selected)


def select(configuration, *, tenant, step):
    if step not in STEPS:
        raise ValueError('CONFIGURED_AI_STEP_REQUIRED')
    tenant_config = configuration.get('tenants', {}).get(tenant, {})
    selected = tenant_config.get('steps', {}).get(step,
               tenant_config.get('default', configuration.get('steps', {}).get(step, configuration.get('default'))))
    if not isinstance(selected, dict):
        raise ValueError('PROVIDER_CONFIGURATION_REQUIRED')
    validate(selected)
    return deepcopy(selected)


def validate(config):
    required = {'model', 'rate_card', 'secret_reference', 'gateway_identity', 'worker_identity'}
    if not isinstance(config, dict) or not required <= config.keys() <= required | {'provider', 'endpoint', 'explicit_cache', 'region', 'synthetic_only', 'quality_scope', 'batch_static'}:
        raise ValueError('PROVIDER_CONFIGURATION_SHAPE')
    provider = config.get('provider', 'anthropic')
    if provider not in ('anthropic', 'openai', 'azure_openai', 'bedrock', 'nvidia', 'openrouter'):
        raise ValueError('PROVIDER_NOT_INSTALLED')
    if 'batch_static'in config and (provider!='anthropic'or config['batch_static']is not True):
        raise ValueError('STATIC_ANTHROPIC_BATCH_CONFIGURATION_REQUIRED')
    if provider == 'nvidia':
        from .reasoning_nvidia import BASE
        if config.get('endpoint') != BASE or config.get('synthetic_only') is not True or config.get('quality_scope') != 'DEV_ONLY':
            raise ValueError('NVIDIA_SYNTHETIC_DEV_CONFIGURATION_REQUIRED')
    elif provider == 'openrouter':
        from .reasoning_openrouter import BASE
        if (config.get('endpoint')!=BASE or config.get('synthetic_only')is not True
                or config.get('quality_scope')!='DEV_ONLY' or '/'not in config['model']
                or config['model'].startswith('openrouter/')):
            raise ValueError('OPENROUTER_PINNED_SYNTHETIC_DEV_CONFIGURATION_REQUIRED')
    elif {'synthetic_only', 'quality_scope'} & config.keys():
        raise ValueError('FREE_PROVIDER_CONFIGURATION_ONLY')
    elif provider == 'bedrock':
        from .reasoning_bedrock import endpoint, model_guard
        model_guard(config['model'])
        base = endpoint(config.get('region', 'us-east-1'))
        if config.get('endpoint', base) != base:
            raise ValueError('PROVIDER_ENDPOINT_MISMATCH')
    elif provider != 'anthropic':
        from .reasoning_openai import endpoint
        base = endpoint(config.get('endpoint', 'https://api.openai.com/v1'))
        if (provider == 'openai') != (base == 'https://api.openai.com/v1'):
            raise ValueError('PROVIDER_ENDPOINT_MISMATCH')
    if 'explicit_cache' in config and type(config['explicit_cache']) is not bool:
        raise ValueError('CACHE_CONFIGURATION_BOOLEAN_REQUIRED')
    return provider


def client(config, *, budget, record, diagnostic_prompt_cache=None, **ports):
    provider = validate(config)
    arguments = {'model': config['model'], 'budget': budget, 'record': record,
                 'identity': config['gateway_identity'], 'secret_reference': config['secret_reference'], **ports}
    if provider == 'anthropic':
        from .reasoning_anthropic import Client
        arguments['batch_static']=config.get('batch_static',False)
        if diagnostic_prompt_cache is None and 'explicit_cache' in config:
            diagnostic_prompt_cache = config['explicit_cache']
        if diagnostic_prompt_cache is not None:
            arguments['diagnostic_prompt_cache'] = diagnostic_prompt_cache
    elif provider == 'nvidia':
        from .reasoning_nvidia import Client
    elif provider == 'openrouter':
        from .reasoning_openrouter import Client
    elif provider == 'bedrock':
        from .reasoning_bedrock import Client
        arguments['region'] = config.get('region', 'us-east-1')
        arguments['explicit_cache'] = config.get('explicit_cache', False)
    else:
        from .reasoning_openai import Client
        arguments['base'] = config.get('endpoint', 'https://api.openai.com/v1')
        arguments['explicit_cache'] = config.get('explicit_cache', False)
    return UnifiedClient(Client(**arguments), provider=provider, record=record)


class UnifiedClient:
    """The application sees normalized usage/cost; native bodies stay recorded."""
    def __init__(self, transport, *, provider, record):
        self.transport, self.provider, self.record = transport, provider, record

    def __getattr__(self, name):
        return getattr(self.transport, name)

    def complete(self, **request):
        import time
        from ..worker_console import role
        step=role(getattr(self.transport.budget,'purpose','INVESTIGATOR'))
        # The repair tool is an existing typed contract, not ticket content.
        if any(t.get('name')=='repair_delivery' for t in request.get('tools',[]) if isinstance(t,dict)):step='repair'
        started=time.monotonic()
        def observe(event,**fields):
            try:self.record({'event':event,'role':step,'provider':self.provider,'model':self.model,**fields})
            except Exception:pass
        observe('WORKER_MODEL_START')
        try:
            result=self._complete(**request)
        except BaseException:
            observe('WORKER_MODEL_END',status='FAILED',duration_seconds=max(0,time.monotonic()-started))
            raise
        usage=result.get('normalized_usage',{})
        observe('WORKER_MODEL_END',status='COMPLETED',duration_seconds=max(0,time.monotonic()-started),
                input_tokens=usage.get('input_tokens'),output_tokens=usage.get('output_tokens'))
        return result

    def _complete(self, **request):
        from .provider_contract import anthropic_reply, Usage
        native = self.transport.complete(**request)
        if self.provider == 'anthropic':
            usage = anthropic_reply(native).usage
        else:
            parts = native['usage']
            cached = parts.get('cache_read_input_tokens', 0)
            writes = parts.get('cache_creation_input_tokens', 0)
            usage = Usage(parts['input_tokens'] + cached + writes, cached, writes, parts['output_tokens'])
        cost = self.transport.budget.rate.usage_price(usage.budget_usage())
        purpose = getattr(self.transport.budget, 'purpose', 'INVESTIGATOR')
        normalized = {'provider': self.provider, 'model': self.model,
                      'step': purpose if isinstance(purpose, str) else 'INVESTIGATOR',
                      'normalized_usage': deepcopy(usage.__dict__), 'cost_microdollars': cost,
                      'cache_read_ratio': usage.cache_read_ratio}
        if self.provider in ('nvidia','openrouter'):
            label=self.provider+('-free' if self.provider=='nvidia' or self.model.endswith(':free') else '-paid-dev')
            normalized.update(label=label, quality_scope='DEV_ONLY', synthetic_only=True)
        self.record({'event': 'AI_NORMALIZED_USAGE', **normalized})
        return {**native, **normalized}


def validate_graders(investigator, primary, secondary, reviewer):
    providers = [validate(c) for c in (investigator, primary, secondary, reviewer)]
    if 'nvidia' in providers:
        raise ValueError('NVIDIA_DEV_ONLY_NOT_A_QUALITY_GATE')
    if 'openrouter' in providers:
        raise ValueError('OPENROUTER_DEV_ONLY_NOT_A_QUALITY_GATE')
    if providers[0] == providers[1]:
        raise ValueError('PRIMARY_GRADER_MUST_USE_DIFFERENT_PROVIDER')
    for config in (secondary, reviewer):
        if (config.get('provider', 'anthropic'), config['model']) == (providers[0], investigator['model']):
            raise ValueError('SECONDARY_AND_REVIEWER_MUST_USE_DIFFERENT_MODEL')
