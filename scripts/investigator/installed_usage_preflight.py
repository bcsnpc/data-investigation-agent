"""Read-only verification of the installation's existing usage-policy binding."""

def require_policy(state, manifest):
    try:
        retained = state.get('usage_policy', manifest['environment'])
    except KeyError:
        raise ValueError('INSTALLED_USAGE_ENVIRONMENT_NOT_FOUND') from None
    return retained['body']
