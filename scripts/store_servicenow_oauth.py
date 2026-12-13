"""Owner-assisted transfer of an existing ServiceNow client secret to Key Vault.

No secret arguments, plaintext files or credential output. Uses the current Azure
CLI identity; does not create or modify a ServiceNow credential.
"""
import getpass
import json
import subprocess
import sys
from pathlib import Path

import requests


def main():
    root = Path(__file__).resolve().parents[1]
    az = root / '.local/azure-cli-env/Scripts/python.exe'
    client_id = input('Existing ServiceNow client ID: ').strip()
    secret = getpass.getpass('Existing ServiceNow client secret (hidden): ')
    if not client_id or not secret or secret != secret.strip() or any(ord(c) < 32 for c in secret):
        raise ValueError('INVALID_INPUT; nothing stored')
    auth = subprocess.run([str(az), '-m', 'azure.cli', 'account', 'get-access-token',
                           '--resource', 'https://vault.azure.net', '-o', 'json'],
                          capture_output=True, check=True)
    token = json.loads(auth.stdout)['accessToken']
    session = requests.Session()
    session.headers['Authorization'] = 'Bearer ' + token
    for name, value in [('servicenow-dia-client-id', client_id),
                        ('servicenow-dia-client-secret', secret)]:
        url = 'https://kv-dia-d5dd7d65.vault.azure.net/secrets/' + name
        saved = session.put(url, params={'api-version': '7.4'}, json={'value': value}, timeout=30)
        if saved.status_code != 200:
            raise RuntimeError('KEY_VAULT_WRITE_HTTP_' + str(saved.status_code))
        read = session.get(url, params={'api-version': '7.4'}, timeout=30)
        if read.status_code != 200 or read.json().get('value') != value:
            raise RuntimeError('KEY_VAULT_READBACK_FAILED')
        print(name + ': stored and readback verified')


if __name__ == '__main__':
    try:
        main()
    except Exception as exc:
        print('Transfer failed: ' + type(exc).__name__, file=sys.stderr)
        sys.exit(1)
