import hashlib, json, os, re, stat
from pathlib import Path

repo = Path('/home/mars/Desktop/projects/raggard')
review = Path('/tmp/raggard-pg-namespace-12/reviewer')
def read(p): return json.loads(Path(p).read_text())
def digest(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
hashes = read(review/'final-review.json')['source_hashes']
source_results = {}
for name, expected in hashes.items():
    p = repo/'evaluation/dependencies/postgres_controls'/name
    assert digest(p) == expected, p
    source_results[str(p)] = expected
for name, expected in {
    'evaluation/dependencies/postgres_controls/qualify.py':'2762092f95a7f2e122a8431fff59b07afe265eecc685de96f1449f06f8415e65',
    'evaluation/dependencies/postgres_controls/test_qualify.py':'410bcc34d551ba9f48aaea331ee226de49ff9e2bbe385302cc51c795da2b44db',
    'evaluation/dependencies/postgres_controls/historical_tests.py':'864465fc9436b8de0e026f7ac0011c654c35e16d8f488e994404f882f7b4932f',
    'evaluation/dependencies/postgres_controls/test_historical_tests.py':'5419dff9f416696338ad11e3b0029fe10fec879d04482c4401cd9c3750e27405',
    'evaluation/dependencies/test_postgres_namespace.py':'742033e43acffc0a3083b752888a9eb85641f8a60f9436a95e6284d22be017c9',
    'eval/manifests/postgresql-namespace-candidate.json':'2287c1b7c544e49680564565ad5ab2a08128ba58922d9ab8f630cea98248e686',
    'docs/phase0/execution/postgres-namespace-11/closure.json':'7bb80a027cf295c383a8eef687a9edf622a45683f13a8851a8fe3ef7ddc6abc7',
    'docs/phase0/execution/postgres-namespace-11/installed-snapshot.json':'a27f362c48b1cca3ce14130ddbe5271570e0417972f863b45567b116887987e2',
}.items():
    assert digest(repo/name) == expected, name
    source_results[name] = expected
assert digest('/usr/bin/python3.12') == '6aadb2fdb67d93edade833a074619e6be6b060d25ef47b0cebb6f0aa952bd410'
snapshot = read(repo/'docs/phase0/execution/postgres-namespace-11/installed-snapshot.json')
env = Path(snapshot['environment'])
expected_paths = {r['path'] for r in snapshot['members']}
actual_paths = {str(p.relative_to(env)) for p in env.rglob('*')}
assert actual_paths == expected_paths
for row in snapshot['members']:
    p = env/row['path']; s = p.lstat()
    assert oct(stat.S_IMODE(s.st_mode)) == row['mode'] and s.st_uid == row['uid'] and s.st_gid == row['gid'], p
    if row['type'] == 'regular':
        assert stat.S_ISREG(s.st_mode) and s.st_size == row['bytes'] and digest(p) == row['sha256'], p
    elif row['type'] == 'symlink':
        assert stat.S_ISLNK(s.st_mode) and os.readlink(p) == row['target'], p
    else: assert row['type'] == 'directory' and stat.S_ISDIR(s.st_mode), p
closure = read(repo/'docs/phase0/execution/postgres-namespace-11/closure.json')
for row in closure:
    p=Path('/tmp/raggard-pg-namespace-04/wheels')/row['filename']
    assert p.stat().st_size == row['size'] and digest(p) == row['sha256'], p

raw = {}
def retain(p): raw[str(p)] = {'sha256':digest(p),'bytes':p.stat().st_size}
runs=[]
for label in ('live-02','term-01','int-01'):
    root=Path('/tmp/raggard-resume-02/pgdg16-namespace-'+label)
    e=read(root/'evidence.json')
    assert e['dependency_acceptance']=='withheld'
    assert len(e['shutdown']) == 6 and all(e['shutdown'].values())
    assert e['namespace']['wheel_count']==38 and e['namespace']['snapshot_members']==1992
    assert e['namespace']['wheel_payload_members']==1567 and e['namespace']['generated_bootstrap_execution'] is False
    assert e['client']['libpq']==160016 and e['client']['implementation']=='python'
    assert e['client']['loaded_libpq']==[str(repo/'.local/postgresql-16.16/root/usr/lib/x86_64-linux-gnu/libpq.so.5.16')]
    assert e['server']==['160016',None,'raggard_eval','postgres',str(root/'data'),'55436','','off']
    assert [c['stdout'] for c in e['commands']]==['init.stdout','start.stdout','matrix.stdout','stop.stdout']
    for c in e['commands']:
        assert not any(c[k] for k in ('forced_kill','timed_out','output_limited','process_group_alive'))
        assert 'cleanup_error' not in c
        assert c==read(root/(c['stdout'].split('.')[0]+'.process.json'))
        assert (root/c['stdout']).stat().st_size <=65536 and (root/c['stderr']).stat().st_size<=65536
    matrix=e['commands'][2]
    assert matrix['environment']=={'PATH':'/usr/bin:/bin','LANG':'C.UTF-8'}
    assert matrix['command'][-8:]==['/usr/bin/python3.12','-I','-B','-S',str(repo/'evaluation/dependencies/postgres_controls/namespace.py'),'--run',str(root),'--matrix-child']
    assert matrix['timeout_seconds']==45
    child=read(root/'matrix-child.json')
    assert child['pid']==matrix['pid']
    assert read(root/'postmaster-binding.json') == e['owned_postmaster']
    row={'run':str(root),'status':e['status'],'cleanup':e['shutdown'],'matrix_seconds':matrix['elapsed_seconds'],'postmaster':e['owned_postmaster'],'matrix_child':child}
    if label=='live-02':
        assert e['status']=='passed' and all(c['exit_code']==0 for c in e['commands'])
        stdout=(root/'matrix.stdout').read_text()
        objects={line.split(' ',1)[0]:json.loads(line.split(' ',1)[1]) for line in stdout.splitlines()}
        assert objects['RESULT_JSON']==e['matrix_result']
        assert objects['NAMESPACE_ENTRY_JSON']=={k:e[k] for k in ('namespace','client','server')}
        result=e['matrix_result']
        assert result['tests_run']==result['retained_schema_count']==128 and result['schemas_match_cases'] and result['successful']
        assert result['errors']==result['failures']==result['skipped']==[]
        stderr=(root/'matrix.stderr').read_text()
        names=re.findall(r'^test_\S+ \(__main__\.(?:Async|Sync)NamespaceTests\.test_\S+\)',stderr,re.M)
        assert len(names)==128 and len(set(names))==128 and 'Ran 128 tests in 12.021s\n\nOK' in stderr
        assert sum('AsyncNamespaceTests' in n for n in names)==64
        row.update(tests=128,async_tests=64,sync_tests=64,test_elapsed_seconds=12.021,retained_schemas=128)
    else:
        signal=15 if label=='term-01' else 2
        observer=Path('/tmp/raggard-pg-namespace-12')/label
        o=read(observer/'result.json')
        assert o['entry_sha256']==hashes['namespace.py'] and o['passed'] and o['signal_sent']
        assert not o['forced_kill'] and not o['fallback_cleanup']
        assert o['exit_code']==128+signal and o['signal_number']==o['interruption_signal']==signal
        assert e['status']==o['parent_status']=='interrupted' and e['interruption_signal']==signal
        assert matrix['interruption_signal']==signal and matrix['termination_sent'] and matrix['exit_code']==-15
        assert o['matrix_child']==child and o['owned_postmaster']==e['owned_postmaster']
        assert all(o[k] for k in ('parent_cleanup_passed','child_termination_recorded','child_group_absent','owned_process_absent','matrix_child_absent','pidfile_absent','socket_absent'))
        for p in observer.iterdir():
            if p.is_file(): retain(p)
        row.update(signal=signal,parent_exit_code=o['exit_code'],forced_kill=False,fallback_cleanup=False,matrix_stdout_bytes=(root/'matrix.stdout').stat().st_size,parent_pid=o['parent_pid'])
    assert not (root/'data/postmaster.pid').exists() and not (root/'socket/.s.PGSQL.55436').exists()
    row['current_pidfile_and_socket_absent']=True
    for p in root.iterdir():
        if p.is_file(): retain(p)
    runs.append(row)

# Current process observation is valid only for this command's visible PID namespace.
visible=[]; owned=[]; inaccessible=[]
for p in Path('/proc').iterdir():
    if not p.name.isdecimal(): continue
    visible.append(int(p.name))
    try:
        argv=(p/'cmdline').read_bytes().split(b'\0')
        st=(p/'stat').read_text().split(') ',1)[1].split()
        for run in runs:
            if int(p.name)==run['matrix_child']['pid'] and st[19]==run['matrix_child']['start_ticks']:
                owned.append({'pid':int(p.name),'identity':'matrix child'})
            pm=run['postmaster']
            if int(p.name)==pm['pid'] and st[19]==pm['start_ticks']:
                owned.append({'pid':int(p.name),'identity':'postmaster'})
            if b'-D' in argv and any(argv[i+1]==pm['data'].encode() for i in range(len(argv)-1) if argv[i]==b'-D'):
                owned.append({'pid':int(p.name),'identity':'exact data argv'})
    except (FileNotFoundError,ProcessLookupError): pass
    except PermissionError: inaccessible.append(int(p.name))
assert not owned, owned
assert len(visible)>100, 'Host process namespace not visible; cannot independently assert host absence'
failure_root=Path('/tmp/raggard-resume-02/pgdg16-namespace-live-01')
failure=read(failure_root/'evidence.json')
assert failure['status']=='setup_failure' and all(failure['shutdown'].values())
assert 'Operation not permitted' in (failure_root/'postgres.log').read_text()
report={'task':'RG-P0-PG-NAMESPACE-12','verdict':'PASS bounded matrix and observed startup interruption cleanup',
 'scope':'Read-only raw receipt, hash, filesystem and process audit; no dependency imports, native loads, database connections or test replay.',
 'source_hashes':source_results,'current_fixture':{'snapshot_members':1992,'wheel_archives':38,'exact_snapshot_matches':True},
 'runs':runs,'current_process_observation':{'visible_processes':len(visible),'inaccessible':inaccessible,'owned_matches':owned,'observer_pid':os.getpid()},
 'prior_sandbox_attempt':{'status':'setup_failure','reason':'PostgreSQL log: Operation not permitted creating Unix socket','cleanup_passed':True},
 'limits':['Dependency acceptance remains withheld.','Signal tests interrupted immediately after matrix child creation, before its matrix output; they do not establish interruption during mutations or completion of child verification.', '128-schema count and matching are the unchanged test receipt; no separate database query was replayed.','Trusted host, tools and descendants; no concurrent same-user mutation. No OS sandbox claim.','No RLS, production tenancy, CVE clearance, adoption or reference benchmark claim.'],
 'raw_files':raw}
(review/'actual-audit.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({'verdict':report['verdict'],'runs':[{'run':r['run'],'status':r['status']} for r in runs],'current_fixture':report['current_fixture'],'process_observation':report['current_process_observation'],'raw_files':len(raw),'receipt':str(review/'actual-audit.json')},indent=2))
