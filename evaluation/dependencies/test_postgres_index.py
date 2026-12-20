"""Leaf public-adapter fixture: original four controls plus supplemental async handoff.

Selected imports happen only inside run(), after the entry proves and activates inputs.
The extension is preinstalled explicitly: public setup exercises existing-extension paths.
"""
import asyncio
import inspect
import json
import math
from pathlib import Path
import re
import traceback

VECTORS = {'alpha':[1.,0.,0.], 'beta':[0.,1.,0.], 'gamma':[0.,0.,1.], 'query-nearest':[1.,0.,0.]}
NAMESPACE = ('synthetic','index13')
TABLES = ('store','store_migrations','store_vectors','vector_migrations')
CASES = ('sync_flat','sync_hnsw','async_flat','async_hnsw','async_flat_sync_bootstrap')


def local_embed(calls):
    def embed(texts):
        if not isinstance(texts,list) or not 1 <= len(texts) <= 3 or any(not isinstance(t,str) or t not in VECTORS for t in texts):
            raise ValueError('Unexpected local embedding input')
        calls.append(list(texts))
        if len(calls)>8:
            raise ValueError('Local embedding call bound exceeded')
        return [list(VECTORS[text]) for text in texts]
    return embed


def configuration(kind,calls):
    return {'dims':3,'embed':local_embed(calls),'fields':['text'],'distance_type':'cosine',
            'ann_index_config':{'kind':kind,'vector_type':'vector'}}


def validate_state(state,kind,adverse,extension_schema):
    schema=state['schema']
    tables=state['tables']
    if (len(tables)!=4 or {t['name'] for t in tables}!=set(TABLES)
        or len({t['oid'] for t in tables})!=4
        or any(t['schema']!=schema or t['kind']!='r' or type(t['oid']) is not int for t in tables)
        or state['dimension']!=3 or state['vector_type_schema']!=extension_schema
        or state['store_migrations']!=[0,1,2,3]
        or state['vector_migrations']!=([0,1] if kind=='flat' else [0,1,2])):
        raise ValueError('Schema, table, vector type or migration state differs')
    table_oid=next(t['oid'] for t in tables if t['name']=='store_vectors')
    ann=[i for i in state['indexes'] if i['method'] in ('hnsw','ivfflat')]
    if kind=='flat':
        if ann or any(i.get('name')=='store_vectors_embedding_idx' for i in state['indexes']):
            raise ValueError('Flat case has an ANN index')
    elif kind=='hnsw':
        expected={'name':'store_vectors_embedding_idx','schema':schema,'table_oid':table_oid,'method':'hnsw',
                  'valid':True,'ready':True,'opclass':'vector_cosine_ops','opclass_schema':extension_schema,'extension_owned':True}
        if len(ann)!=1 or any(ann[0].get(k)!=v for k,v in expected.items()):
            raise ValueError('HNSW catalog proof differs')
    else:raise ValueError('Unexpected index kind')
    expected_store=[] if adverse else [{'prefix':'synthetic.index13','key':k,'value':{'text':k}} for k in ('alpha','beta','gamma')]
    expected_vectors=[] if adverse else [{'prefix':'synthetic.index13','key':k,'field_name':'text','embedding':VECTORS[k]} for k in ('alpha','beta','gamma')]
    if state['store_rows']!=expected_store or state['vector_rows']!=expected_vectors:
        raise ValueError('Stored records or exact field vectors differ')


def validate_adverse(error,state,calls,site,extension_schema):
    frames=error.get('frames',[])
    selected=str(site/'langgraph/store/postgres/aio.py')
    if (error.get('type')!='ValueError' or error.get('message')!='Invalid index_type for pgvector: flat'
        or not frames or frames[-1].get('file')!=selected or frames[-1].get('function')!='setup'
        or frames[-1].get('line')!=285 or frames[-1].get('migration')!=2
        or frames[-1].get('index_type')!='flat' or calls):
        raise ValueError('Async-flat error is not the frozen migration-2 finding')
    validate_state(state,'flat',True,extension_schema)


def validate_search(results):
    if not 1 <= len(results) <= 3:
        raise ValueError('Unexpected search cardinality')
    top=results[0]
    if (top['key']!='alpha' or top['namespace']!=list(NAMESPACE) or top['value']!={'text':'alpha'}
        or not isinstance(top['score'],(int,float)) or not math.isfinite(top['score']) or abs(top['score']-1)>1e-6
        or any(not isinstance(x['score'],(int,float)) or not math.isfinite(x['score']) or x['score']>=top['score'] for x in results[1:])):
        raise ValueError('Nearest result differs from exact alpha oracle')


def error_record(exc):
    frames=[]
    tb=exc.__traceback__
    while tb:
        frame=tb.tb_frame
        item={'file':frame.f_code.co_filename,'line':tb.tb_lineno,'function':frame.f_code.co_name}
        if frame.f_code.co_name=='setup':
            item['migration']=frame.f_locals.get('v')
            item['index_type']=frame.f_locals.get('it')
        frames.append(item);tb=tb.tb_next
    return {'type':type(exc).__name__,'message':str(exc),'frames':frames,'traceback':''.join(traceback.format_exception(exc))}


async def query(conn,sql,params=None):
    cursor=conn.execute(sql,params)
    if inspect.isawaitable(cursor):cursor=await cursor
    if cursor.description is None:return []
    rows=cursor.fetchall()
    return await rows if inspect.isawaitable(rows) else rows


async def state_of(conn,schema,sql):
    rows=await query(conn,"""SELECT c.relname AS name,n.nspname AS schema,c.oid::int AS oid,c.relkind AS kind
        FROM pg_catalog.pg_class c JOIN pg_catalog.pg_namespace n ON n.oid=c.relnamespace
        WHERE n.nspname=%s AND c.relkind IN ('r','p') ORDER BY c.relname""",(schema,))
    state={'schema':schema,'tables':rows}
    if {r['name'] for r in rows}!=set(TABLES):
        raise ValueError('Expected own tables absent; raw tables='+json.dumps(rows))
    for name,key in [('store_migrations','store_migrations'),('vector_migrations','vector_migrations')]:
        values=await query(conn,sql.SQL('SELECT v FROM {}.{} ORDER BY v').format(sql.Identifier(schema),sql.Identifier(name)))
        state[key]=[r['v'] for r in values]
    vector_oid=next(r['oid'] for r in rows if r['name']=='store_vectors')
    dim=await query(conn,"""SELECT a.atttypmod AS dimension,n.nspname AS vector_type_schema
        FROM pg_catalog.pg_attribute a JOIN pg_catalog.pg_type t ON t.oid=a.atttypid
        JOIN pg_catalog.pg_namespace n ON n.oid=t.typnamespace
        WHERE a.attrelid=%s AND a.attname='embedding' AND t.typname='vector' AND NOT a.attisdropped""",(vector_oid,))
    if len(dim)!=1:raise ValueError('Own vector column missing')
    state.update(dim[0])
    state['indexes']=await query(conn,"""SELECT ci.relname AS name,n.nspname AS schema,i.indrelid::int AS table_oid,
        am.amname AS method,i.indisvalid AS valid,i.indisready AS ready,op.opcname AS opclass,
        ons.nspname AS opclass_schema,pg_catalog.pg_get_indexdef(i.indexrelid) AS definition,
        EXISTS (SELECT 1 FROM pg_catalog.pg_depend d JOIN pg_catalog.pg_extension e ON e.oid=d.refobjid
          WHERE d.classid='pg_catalog.pg_opclass'::regclass AND d.objid=op.oid
          AND d.refclassid='pg_catalog.pg_extension'::regclass AND d.deptype='e' AND e.extname='vector') AS extension_owned
        FROM pg_catalog.pg_index i JOIN pg_catalog.pg_class ci ON ci.oid=i.indexrelid
        JOIN pg_catalog.pg_namespace n ON n.oid=ci.relnamespace JOIN pg_catalog.pg_am am ON am.oid=ci.relam
        JOIN pg_catalog.pg_opclass op ON op.oid=i.indclass[0]
        JOIN pg_catalog.pg_namespace ons ON ons.oid=op.opcnamespace WHERE i.indrelid=%s ORDER BY ci.relname""",(vector_oid,))
    state['store_rows']=await query(conn,sql.SQL('SELECT prefix,key,value FROM {}.store ORDER BY key,prefix').format(sql.Identifier(schema)))
    state['vector_rows']=await query(conn,sql.SQL('SELECT prefix,key,field_name,embedding::text AS embedding FROM {}.store_vectors ORDER BY key,prefix,field_name').format(sql.Identifier(schema)))
    for row in state['vector_rows']:
        text=row['embedding']
        if not isinstance(text,str) or len(text)>128:raise ValueError('Invalid vector representation')
        row['embedding']=json.loads(text)
        if not isinstance(row['embedding'],list) or len(row['embedding'])!=3 or any(type(x) not in (float,int) or not math.isfinite(x) for x in row['embedding']):raise ValueError('Invalid vector data')
    return state


def validate_connection_continuity(before,after):
    keys=('pid','start_ticks','ppid','executable','uid')
    if any(before.get(k)!=after.get(k) for k in keys):raise ValueError('Connection backend changed across use')


async def connection_identity(conn,ctx,sql,stage):
    identity=(await query(conn,"""SELECT pg_catalog.pg_backend_pid() AS pid,
        current_setting('server_version_num') AS version,inet_server_addr() AS address,current_user AS role,
        current_database() AS database,current_setting('data_directory') AS data,current_setting('port') AS port,
        current_setting('listen_addresses') AS listen,current_setting('jit') AS jit"""))[0]
    expected={'version':'160016','address':None,'role':ctx['role'],'database':ctx['database'],
              'data':ctx['data'],'port':str(ctx['port']),'listen':'','jit':'off'}
    if any(identity.get(k)!=v for k,v in expected.items()):raise ValueError('Connection server identity differs')
    before=ctx['backend_identity'](identity['pid'],None,False)
    await query(conn,sql.SQL("SELECT '[1,0,0]'::{}.vector::text AS loaded").format(sql.Identifier(ctx['extension_schema'])))
    loaded=ctx['backend_identity'](identity['pid'],before,True)
    return {'stage':stage,'server':identity,'process':loaded}


async def check_extension(conn,ctx):
    rows=await query(conn,"""SELECT e.extversion AS version,n.nspname AS schema,e.oid::int AS oid
        FROM pg_catalog.pg_extension e JOIN pg_catalog.pg_namespace n ON n.oid=e.extnamespace WHERE e.extname='vector'""")
    if len(rows)!=1 or rows[0]['version']!='0.8.7' or rows[0]['schema']!=ctx['extension_schema']:raise ValueError('Extension version/schema differs')
    functions=await query(conn,"""SELECT p.oid::int AS oid,p.proname,p.probin FROM pg_catalog.pg_proc p
        JOIN pg_catalog.pg_depend d ON d.objid=p.oid AND d.classid='pg_catalog.pg_proc'::regclass
        JOIN pg_catalog.pg_language l ON l.oid=p.prolang
        WHERE d.refclassid='pg_catalog.pg_extension'::regclass AND d.refobjid=%s AND d.deptype='e' AND l.lanname='c' ORDER BY p.oid""",(rows[0]['oid'],))
    if not functions or any(r['probin']!='$libdir/vector' for r in functions):raise ValueError('Extension C-function library metadata differs')
    return {'extension':rows[0],'c_functions':functions}


async def inventory(conn,ctx,completed):
    rows=await query(conn,"""SELECT n.nspname AS schema,c.relname AS name,c.oid::int AS oid
      FROM pg_catalog.pg_class c JOIN pg_catalog.pg_namespace n ON n.oid=c.relnamespace
      WHERE c.relname=ANY(%s) AND n.nspname NOT IN ('pg_catalog','information_schema') ORDER BY n.nspname,c.relname""",(list(TABLES),))
    expected={(ctx['prefix']+case,name) for case in completed for name in TABLES}
    if {(r['schema'],r['name']) for r in rows}!=expected or len(rows)!=len(expected):raise ValueError('Store tables leaked or fell back to another schema')
    ext=await query(conn,"""SELECT c.relname FROM pg_catalog.pg_class c JOIN pg_catalog.pg_namespace n ON n.oid=c.relnamespace
        WHERE n.nspname=%s AND c.relkind IN ('r','p')""",(ctx['extension_schema'],))
    if ext:raise ValueError('Extension schema contains tables')
    return rows


async def resolve_case(conn,ctx,sql,schema):
    await query(conn,sql.SQL('SET search_path TO {}, {}').format(sql.Identifier(schema),sql.Identifier(ctx['extension_schema'])))
    resolution=(await query(conn,"""SELECT current_schema() AS schema,'vector'::regtype::oid::int AS vector_oid,
        (SELECT t.oid::int FROM pg_catalog.pg_type t JOIN pg_catalog.pg_namespace n ON n.oid=t.typnamespace WHERE n.nspname=%s AND t.typname='vector') AS expected_oid,
        current_setting('search_path') AS search_path""",(ctx['extension_schema'],)))[0]
    if resolution['schema']!=schema or resolution['vector_oid']!=resolution['expected_oid'] or resolution['search_path']!=schema+', '+ctx['extension_schema']:raise ValueError('Case schema/type resolution differs')
    return resolution


async def bootstrap_flat(ctx,psycopg,sql,dict_row,PostgresStore,schema,record):
    conn=psycopg.Connection.connect(ctx['dsn'],autocommit=True,row_factory=dict_row)
    record['lifecycle'].append('Connection.connect')
    bootstrap={};record['bootstrap']=bootstrap
    try:
        await query(conn,sql.SQL('CREATE SCHEMA {}').format(sql.Identifier(schema)))
        bootstrap['resolution']=await resolve_case(conn,ctx,sql,schema)
        bootstrap['backend_before']=await connection_identity(conn,ctx,sql,'before_setup')
        bootstrap['extension']=await check_extension(conn,ctx)
        store=PostgresStore(conn,index=configuration('flat',record['embedding_calls']))
        store.setup();record['lifecycle'].append('PostgresStore.setup')
        bootstrap['state']=await state_of(conn,schema,sql)
        validate_state(bootstrap['state'],'flat',True,ctx['extension_schema'])
        bootstrap['backend_after']=await connection_identity(conn,ctx,sql,'after_setup')
        validate_connection_continuity(bootstrap['backend_before']['process'],bootstrap['backend_after']['process'])
    finally:
        conn.close()
        bootstrap['connection_closed']=conn.closed
        ctx['record'](record['case'],record)
        if bootstrap['connection_closed'] is not True:raise ValueError('Bootstrap connection did not close')
        record['lifecycle'].append('Connection.close')
        ctx['record'](record['case'],record)


async def cases(ctx,psycopg,sql,dict_row,PostgresStore,AsyncPostgresStore):
    results=[]
    for case in CASES:
        asynchronous=case.startswith('async');kind=case.split('_')[1];schema=ctx['prefix']+case
        supplemental=case=='async_flat_sync_bootstrap'
        record={'case':case,'schema':schema,'embedding_calls':[]}
        if supplemental:
            record.update(setup_adapter='PostgresStore.setup',runtime_adapter='AsyncPostgresStore.aput/asearch',
                          upstream_support='unverified',
                          lifecycle_caveat='Upstream support unverified; selected async setup documentation requires initial setup. Supplemental composition does not repair direct async setup. Public operations are awaited; no public batching-task close was found in the reviewed selected source; event-loop shutdown remains the cleanup boundary.',
                          lifecycle=[])
            await bootstrap_flat(ctx,psycopg,sql,dict_row,PostgresStore,schema,record)
        kwargs=dict(autocommit=True,row_factory=dict_row)
        conn=await psycopg.AsyncConnection.connect(ctx['dsn'],**kwargs) if asynchronous else psycopg.Connection.connect(ctx['dsn'],**kwargs)
        if supplemental:record['lifecycle'].append('AsyncConnection.connect')
        try:
            if not supplemental:await query(conn,sql.SQL('CREATE SCHEMA {}').format(sql.Identifier(schema)))
            resolution=await resolve_case(conn,ctx,sql,schema)
            record['resolution']=resolution
            record['backend_before']=await connection_identity(conn,ctx,sql,'before_runtime' if supplemental else 'before_setup')
            record['extension']=await check_extension(conn,ctx)
            if supplemental and (record['resolution']!=record['bootstrap']['resolution'] or record['extension']!=record['bootstrap']['extension']):
                raise ValueError('Bootstrap/runtime schema, type or extension identity differs')
            store=(AsyncPostgresStore if asynchronous else PostgresStore)(conn,index=configuration(kind,record['embedding_calls']))
            if case=='async_flat':
                try:await store.setup()
                except Exception as exc:record['exception']=error_record(exc)
                else:raise ValueError('Async-flat unexpectedly succeeded; frozen adverse classification changed')
                record['state']=await state_of(conn,schema,sql)
                ctx['record'](case,record)
                validate_adverse(record['exception'],record['state'],record['embedding_calls'],Path(ctx['site']),ctx['extension_schema'])
                record['classification']='dependency_finding'
            else:
                if not supplemental:
                    if asynchronous:await store.setup()
                    else:store.setup()
                setup_state=await state_of(conn,schema,sql)
                validate_state(setup_state,kind,True,ctx['extension_schema'])
                record['setup_state']=setup_state
                if supplemental and setup_state!=record['bootstrap']['state']:
                    raise ValueError('Bootstrap/runtime table OIDs or migration state differs')
                for key in ('alpha','beta','gamma'):
                    if asynchronous:await store.aput(NAMESPACE,key,{'text':key})
                    else:store.put(NAMESPACE,key,{'text':key})
                    if supplemental:record['lifecycle'].append('AsyncPostgresStore.aput:'+key)
                found=await store.asearch(NAMESPACE,query='query-nearest',limit=3) if asynchronous else store.search(NAMESPACE,query='query-nearest',limit=3)
                if supplemental:record['lifecycle'].append('AsyncPostgresStore.asearch')
                record['results']=[{'key':r.key,'namespace':list(r.namespace),'value':r.value,'score':r.score} for r in found]
                record['state']=await state_of(conn,schema,sql)
                ctx['record'](case,record)
                validate_state(record['state'],kind,False,ctx['extension_schema']);validate_search(record['results'])
                if supplemental and any(record['state'][key]!=record['bootstrap']['state'][key] for key in ('tables','store_migrations','vector_migrations')):
                    raise ValueError('Runtime replaced bootstrap table OIDs or migration state')
                if not supplemental:record['classification']='positive'
            record['backend_after']=await connection_identity(conn,ctx,sql,'after_use')
            validate_connection_continuity(record['backend_before']['process'],record['backend_after']['process'])
            record['inventory']=await inventory(conn,ctx,[r['case'] for r in results]+[case])
            if not supplemental:ctx['record'](case,record);results.append(record)
        finally:
            closed=conn.close()
            if inspect.isawaitable(closed):await closed
            if supplemental:
                record['connection_closed']=conn.closed
                ctx['record'](case,record)
                if record['connection_closed'] is not True:raise ValueError('Async runtime connection did not close')
                record['lifecycle'].append('AsyncConnection.close')
                ctx['record'](case,record)
        if supplemental:
            record['classification']='positive';ctx['record'](case,record);results.append(record)
    return results


def run(ctx):
    import psycopg
    from psycopg import sql
    from psycopg.rows import dict_row
    from langgraph.store.postgres import PostgresStore
    from langgraph.store.postgres.aio import AsyncPostgresStore
    if (not re.fullmatch(r'rgidx_[0-9a-f]{12}_',ctx['prefix']) or ctx['extension_schema']!=ctx['prefix']+'ext'):
        raise ValueError('Invalid fixed case schema context')
    async def execute():
        with psycopg.Connection.connect(ctx['dsn'],autocommit=True,row_factory=dict_row) as conn:
            dirs=await query(conn,"SELECT name,setting FROM pg_catalog.pg_config() WHERE name IN ('BINDIR','SHAREDIR','PKGLIBDIR') ORDER BY name")
            if {r['name']:r['setting'] for r in dirs}!=ctx['directories']:raise ValueError('Runtime extension lookup directories differ')
            absent=await query(conn,"SELECT extname FROM pg_catalog.pg_extension WHERE extname='vector'")
            if absent:raise ValueError('Vector extension already exists before positive control')
            available=await query(conn,"SELECT name,version FROM pg_catalog.pg_available_extension_versions WHERE name='vector' AND version='0.8.7'")
            if available!=[{'name':'vector','version':'0.8.7'}]:raise ValueError('Expected available extension version absent')
            await query(conn,sql.SQL('CREATE SCHEMA {}').format(sql.Identifier(ctx['extension_schema'])))
            await query(conn,sql.SQL("CREATE EXTENSION vector WITH SCHEMA {} VERSION '0.8.7'").format(sql.Identifier(ctx['extension_schema'])))
            control={'directories':dirs,'available':available,'catalog':await check_extension(conn,ctx),
                     'backend':await connection_identity(conn,ctx,sql,'extension_creation')}
            await inventory(conn,ctx,[])
            control['passed']=True;ctx['record']('extension-creation',control)
            ctx['ready'](control)
            control['backend_after']=await connection_identity(conn,ctx,sql,'after_extension_control')
            validate_connection_continuity(control['backend']['process'],control['backend_after']['process'])
        return {'extension_creation':control,'cases':await cases(ctx,psycopg,sql,dict_row,PostgresStore,AsyncPostgresStore),
                'functional_index_acceptance':'withheld','adapter_extension_branch':'existing-extension',
                'planner_or_performance_claim':False}
    return asyncio.run(execute())
