"""Small operational history rows. Captures remain in Blob, not PostgreSQL."""
import re

DDL = """CREATE SCHEMA IF NOT EXISTS dia_web;
CREATE TABLE IF NOT EXISTS dia_web.investigations (
 id text PRIMARY KEY, title text NOT NULL, ticket_text text NOT NULL,
 requester_name text NOT NULL, requester_object_id text,
 estate text NOT NULL, status text NOT NULL, verdict text, routing text,
 started_at text, ended_at text, duration_seconds double precision,
 ai_microdollars bigint, query_count integer, image_digest text,
 result_reference text, events_reference text
);"""

COLUMNS = ('id','title','ticket_text','requester_name','requester_object_id','estate',
           'status','verdict','routing','started_at','ended_at','duration_seconds',
           'ai_microdollars','query_count','image_digest','result_reference','events_reference')


class History:
    def __init__(self, connect, *, placeholder='%s'):
        self.connect, self.placeholder = connect, placeholder

    def save(self, row):
        if not re.fullmatch('[0-9a-f]{32}', str(row.get('id', ''))):
            raise ValueError('HISTORY_ID_INVALID')
        if set(row) - set(COLUMNS): raise ValueError('HISTORY_SUMMARY_FIELDS_ONLY')
        if any(len(str(row.get(k) or '')) > 160000 for k in COLUMNS):
            raise ValueError('HISTORY_FIELD_BOUND')
        sql = ('INSERT INTO dia_web.investigations (' + ','.join(COLUMNS) + ') VALUES (' +
               ','.join([self.placeholder]*len(COLUMNS)) + ') ON CONFLICT (id) DO UPDATE SET ' +
               ','.join(k+'=excluded.'+k for k in COLUMNS if k!='id'))
        connection = self.connect()
        try:
            with connection.cursor() as cursor: cursor.execute(sql, tuple(row.get(k) for k in COLUMNS))
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally: connection.close()

    def list(self, *, search='', verdict=None, estate=None, requester=None, status=None, limit=100):
        if not isinstance(limit,int) or not 1 <= limit <= 100: raise ValueError('HISTORY_PAGE_BOUND')
        clauses, parameters = [], []
        if search:
            search = re.sub(r'^DIA-', '', search.strip(), flags=re.I)
            escaped = search.replace('\\','\\\\').replace('%','\\%').replace('_','\\_')
            fields=('id','title','ticket_text','estate','requester_name')
            clauses.append('('+' OR '.join("lower("+f+") LIKE "+self.placeholder+" ESCAPE '\\'" for f in fields)+')')
            parameters.extend(['%'+escaped.lower()+'%']*len(fields))
        for name, value in [('verdict',verdict),('estate',estate),('requester_name',requester),('status',status)]:
            if value is not None: clauses.append(name+'='+self.placeholder); parameters.append(value)
        sql = 'SELECT '+','.join(COLUMNS)+' FROM dia_web.investigations'
        if clauses: sql += ' WHERE '+' AND '.join(clauses)
        sql += " ORDER BY NULLIF(started_at,'')::timestamptz DESC NULLS LAST, id DESC LIMIT "+self.placeholder
        parameters.append(limit)
        connection = self.connect()
        try:
            with connection.cursor() as cursor:
                cursor.execute(sql, tuple(parameters))
                return [dict(zip(COLUMNS,row)) for row in cursor.fetchall()]
        finally: connection.close()

    def get(self, identity):
        if not re.fullmatch('[0-9a-f]{32}', str(identity)): raise KeyError(identity)
        connection = self.connect()
        try:
            with connection.cursor() as cursor:
                cursor.execute('SELECT '+','.join(COLUMNS)+' FROM dia_web.investigations WHERE id='+self.placeholder, (identity,))
                row = cursor.fetchone()
                if row is None: raise KeyError(identity)
                return dict(zip(COLUMNS, row))
        finally: connection.close()


    def teams_test_spend(self, object_id):
        """All history, not a truncated UI page; uncertain attempts stay charged."""
        from .admission_policy import deployment_limits
        limit=deployment_limits('demo').per_ticket_microdollars
        connection=self.connect()
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT COALESCE(SUM(GREATEST(COALESCE(ai_microdollars,0), CASE WHEN status IN ('RUNNING','RESUMING','FAILED','STOPPING') THEN "+str(limit)+" ELSE 0 END)),0) FROM dia_web.investigations WHERE requester_object_id="+self.placeholder,(object_id,))
                return int(cursor.fetchone()[0])
        finally:connection.close()

def summary(case, *, requester_object_id=None, imported=False):
    from .demo_cloud_auth import person_name
    result = case.get('result') or {}
    request = case.get('request') or {}
    return dict(id=case['id'], title=request.get('text','')[:160], ticket_text=request.get('text',''),
        requester_name='Prasad' if imported else person_name(case.get('requester')),
        requester_object_id=requester_object_id, estate=case['estate_id'], status=case['status'],
        verdict=result.get('verdict'), routing=((result.get('display') or {}).get('conclusion') or {}).get('routing'),
        started_at=case.get('started_at'), ended_at=case.get('ended_at'),
        duration_seconds=result.get('wall_seconds',case.get('elapsed_seconds')),
        ai_microdollars=(result.get('cost') or {}).get('charged_microdollars'),
        query_count=len((result.get('display') or {}).get('queries',result.get('evidence') or [])),
        image_digest=case.get('image_digest'), result_reference=case.get('result_reference'),
        events_reference=case.get('events_reference'))
