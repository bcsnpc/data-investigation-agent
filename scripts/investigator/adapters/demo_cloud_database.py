"""Short-lived, TLS-verified connections using only the web managed identity."""
import re


def connector(*, credential, host, database, role):
    if not re.fullmatch(r'[a-z0-9-]+\.postgres\.database\.azure\.com',host):
        raise ValueError('PLATFORM_DATABASE_HOST_REQUIRED')
    if not database or not role:raise ValueError('DATABASE_IDENTITY_REQUIRED')
    def connect():
        import certifi
        from ..postgres_connection import connect as open_connection
        token=credential.get_token('https://ossrdbms-aad.database.windows.net/.default').token
        return open_connection(host=host,dbname=database,user=role,password=token,
            sslmode='verify-full',sslrootcert=certifi.where(),options='-c search_path=dia_state,pg_catalog')
    return connect
