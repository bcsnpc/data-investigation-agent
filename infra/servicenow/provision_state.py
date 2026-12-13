"""Owner-approved isolated connector state; credentials remain in memory."""
import json
import argparse
import subprocess
from pathlib import Path
import certifi
import psycopg
from psycopg import sql

ROOT = Path(__file__).resolve().parents[2]
ROLE = 'dia-servicenow-connector'
OID = 'c3ca00ab-eb82-4ef9-8811-a947d7767f1d'

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--remove', action='store_true', help='Remove only the approved connector schema and role')
    args = parser.parse_args()
    token = subprocess.run([str(ROOT / '.local/azure-cli-env/Scripts/python.exe'), '-m', 'azure.cli',
        'account', 'get-access-token', '--resource', 'https://ossrdbms-aad.database.windows.net',
        '--query', 'accessToken', '-o', 'tsv'], capture_output=True, text=True, check=True).stdout.strip()
    def connect(database):
        return psycopg.connect(host='pg-dia-d5dd7d65.postgres.database.azure.com', dbname=database,
            user='leelamounika14@gmail.com', password=token, sslmode='verify-full',
            sslrootcert=certifi.where(), connect_timeout=20)
    if args.remove:
        with connect('investigator') as db:
            tables = {r[0] for r in db.execute("SELECT tablename FROM pg_tables WHERE schemaname='dia_servicenow'")}
            if tables - {'ticks','events','incidents','effects','reservations'}:
                raise RuntimeError('Unrecognized schema objects; refusing teardown')
            for table in sorted(tables):
                db.execute(sql.SQL('DROP TABLE {}.{}').format(sql.Identifier('dia_servicenow'), sql.Identifier(table)))
            db.execute('DROP SCHEMA IF EXISTS dia_servicenow')
            if db.execute('SELECT 1 FROM pg_roles WHERE rolname=%s', (ROLE,)).fetchone():
                db.execute(sql.SQL('REVOKE CONNECT ON DATABASE investigator FROM {}').format(sql.Identifier(ROLE)))
                db.execute(sql.SQL('ALTER ROLE {} IN DATABASE investigator RESET ALL').format(sql.Identifier(ROLE)))
        with connect('postgres') as db:
            db.execute(sql.SQL('DROP ROLE IF EXISTS {}').format(sql.Identifier(ROLE)))
        print('Removed only recorded connector tables, schema and role; no CASCADE used.')
        return
    with connect('postgres') as db:
        if not db.execute('SELECT 1 FROM pg_roles WHERE rolname=%s', (ROLE,)).fetchone():
            db.execute('SELECT * FROM pg_catalog.pgaadauth_create_principal_with_oid(%s,%s,%s,false,false)',
                       (ROLE, OID, 'service'))
    receipt = {'role': ROLE, 'principal_id': OID, 'database': 'investigator'}
    with connect('investigator') as db:
        flags = db.execute('SELECT rolsuper,rolcreaterole,rolcreatedb,rolreplication,rolbypassrls FROM pg_roles WHERE rolname=%s', (ROLE,)).fetchone()
        if any(flags): raise RuntimeError('Runtime role has elevated privileges')
        outside = db.execute("""SELECT n.nspname,c.relname FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace
          WHERE n.nspname NOT IN ('pg_catalog','information_schema','dia_servicenow')
          AND n.nspname NOT LIKE 'pg_toast%%' AND c.relkind IN ('r','p','v','m','f')
          AND (has_table_privilege(%s,c.oid,'SELECT,INSERT,UPDATE,DELETE,TRUNCATE,REFERENCES,TRIGGER'))""", (ROLE,)).fetchall()
        create = db.execute("SELECT nspname FROM pg_namespace WHERE nspname NOT LIKE 'pg_%%' AND has_schema_privilege(%s,oid,'CREATE')", (ROLE,)).fetchall()
        functions = db.execute("""SELECT n.nspname,p.proname FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace
          WHERE n.nspname NOT IN ('pg_catalog','information_schema','dia_servicenow') AND p.prosecdef
          AND has_function_privilege(%s,p.oid,'EXECUTE')""", (ROLE,)).fetchall()
        receipt.update(outside_table_access=outside, outside_create=create, outside_security_definer_execute=functions)
        if outside or create or functions or db.execute('SELECT has_database_privilege(%s,current_database(),%s)', (ROLE,'CREATE')).fetchone()[0]:
            (ROOT / '.local/servicenow/state-grant-readback.json').write_text(json.dumps(receipt, indent=2))
            raise RuntimeError('Existing inherited privileges violate isolation; no schema grants applied')
        db.execute((ROOT / 'infra/servicenow/state.sql').read_text())
        db.execute(sql.SQL('GRANT CONNECT ON DATABASE investigator TO {}').format(sql.Identifier(ROLE)))
        db.execute(sql.SQL('GRANT USAGE ON SCHEMA dia_servicenow TO {}').format(sql.Identifier(ROLE)))
        db.execute(sql.SQL('GRANT SELECT,INSERT,UPDATE,DELETE ON ALL TABLES IN SCHEMA dia_servicenow TO {}').format(sql.Identifier(ROLE)))
        db.execute(sql.SQL('ALTER ROLE {} IN DATABASE investigator SET search_path=dia_servicenow,pg_catalog').format(sql.Identifier(ROLE)))
        receipt['tables'] = db.execute("SELECT tablename FROM pg_tables WHERE schemaname='dia_servicenow' ORDER BY tablename").fetchall()
        receipt['schema_create'] = db.execute("SELECT has_schema_privilege(%s,'dia_servicenow','CREATE')", (ROLE,)).fetchone()[0]
        if receipt['schema_create']: raise RuntimeError('Unexpected runtime DDL access')
        receipt['granted'] = True
    (ROOT / '.local/servicenow/state-grant-readback.json').write_text(json.dumps(receipt, indent=2))
    print(json.dumps(receipt))

if __name__ == '__main__':
    main()
