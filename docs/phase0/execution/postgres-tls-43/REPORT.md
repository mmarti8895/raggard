# PostgreSQL login and peer verification on isolated loopback

RG-P0-PG-TLS-43, December 19, 2026, base 749a11c. Evidence for [task 3.3](../../../../openspec/changes/rg-p0-deps/tasks.md), CORE-009, CORE-011, CORE-012 and HUB-024 after 1.1, [Native-34](../native-34/REPORT.md) and [Cancel-42](../postgres-cancel-42/REPORT.md). The owner authorized a separate disposable loopback test with synthetic credentials and certificates. Codex reviewed the fixture design before execution.

## Observed behavior

The [fixture](../../../../evaluation/dependencies/postgres_controls/tls_cases.py) opened two authenticated PostgreSQL 16.16 sessions on either side of four negative controls. Both the libpq SSL flag and the server's pg_stat_ssl row confirmed encryption. Both [observations](observations.json) show TLS 1.3, TLS_AES_256_GCM_SHA384, 256 bits, client and server on 127.0.0.1, and a non-superuser rg_reader session with no role switch. Connection options required verify-full, SCRAM-SHA-256 and channel binding.

| Control | Required result observed |
| --- | --- |
| No password with a trusted certificate | libpq reported no password supplied |
| Other DNS name at the same address | Certificate name did not match |
| Independent trust anchor | Certificate verification failed |
| Plaintext without credentials | PostgreSQL rejected the connection under pg_hba.conf |

No negative control supplied a password. The last result depends on the server's explicit reject rule. A generic connection failure fails the fixture. The successful reconnect checks continued availability. The certificate is a temporary self-signed trust anchor. The client authenticates with SCRAM, without a client certificate. These observations cover the selected local driver, leaving production certificate management, client identity provisioning, at-rest protection and network deployment out of scope.

## Isolation and teardown

The child had UID 999, GID 989 and zero effective capabilities. Its private network namespace contained only loopback. A private Unix socket restricted bootstrap to peer authentication for the synthetic database administrator. Only the test role could connect over TLS to the test database on IPv4 loopback. Password material, certificate keys and server logs stayed in memory or private tmpfs. No existing TCP policy, package or WSL input changed.

The supervisor reaped the postmaster with status zero. The PID file, owned process and Unix socket were absent. After namespace exit, SHA-256 checks outside the disposable runtime matched all 49 host files, 26 lab inputs, the recovery archive and all 18 package archives. The first preflight stopped before mounting because the Windows checkout used CRLF. Hashing the checked-out manifest with Git LF line endings matched the original pin. No executable or archive was normalized.

## Offline regression

The empty implementation failed four checks. It omitted the session receipt and accepted mismatched session observations, unexpected access and an unrelated timeout. The receipt check also failed before adding the evidence. It compares both source hashes, pinned identities, observed rows, denials and shutdown with the recorded run.

~~~powershell
$env:PYTHONDONTWRITEBYTECODE='1'
$files=@('evaluation/dependencies/postgres_controls/tls_cases.py','evaluation/dependencies/postgres_controls/test_tls_cases.py')
$env:COVERAGE_FILE=Join-Path $env:TEMP 'rg43.coverage'
uvx --offline ruff format --check @files
uvx --offline ruff check @files
uvx --offline coverage run --branch -m unittest evaluation.dependencies.postgres_controls.test_tls_cases evaluation.dependencies.postgres_controls.test_dispositions evaluation.dependencies.postgres_controls.test_wsl_profile evaluation.dependencies.postgres_controls.test_role_cases evaluation.dependencies.postgres_controls.test_checkpoint_cases evaluation.dependencies.postgres_controls.test_caller_cases evaluation.dependencies.postgres_controls.test_scoped_cancel
uvx --offline coverage report --include='*tls_cases.py' --fail-under=100 -m
uvx --offline --python 3.13 mypy==1.18.2 --cache-dir "$env:TEMP/rg43-mypy" --explicit-package-bases --check-untyped-defs @files
~~~

All 44 offline tests passed. Coverage of the two new Python files reached 97 statements and 12 branches with no misses. Ruff lint, formatting and mypy passed.

## Reproduce the isolated observation

Use the same Ubuntu-24.04 [WSL inputs](../../../../evaluation/dependencies/postgres_controls/WSL.md) and [staged archives](../native-33/REPORT.md). From the repository root, supply the Python block below as ASCII standard input to this PowerShell command. The generated child runs as PID 1. Its private PID namespace limits the lifetime of any database children if the supervisor exits unexpectedly. Keep the existing private socket qualifier unchanged.

~~~powershell
wsl.exe -d Ubuntu-24.04 -u raggard --exec /usr/bin/timeout 210 /usr/bin/python3.12 -I -B -S -c "import os,sys; os.execv('/usr/bin/unshare',['unshare','--map-root-user','--mount','--net','--fork','/usr/bin/python3.12','-I','-B','-S','-',os.readlink('/proc/self/ns/mnt'),os.readlink('/proc/self/ns/net')])"
~~~

~~~python
from pathlib import Path
import hashlib, json, os, sys, subprocess, tarfile, shutil, ctypes, io
os.umask(0o077)
lab = Path('/home/raggard/pg29')
tmp = Path('/tmp')
native = Path('docs/phase0/execution/native-33/host')
host = json.loads((native/'inventory.json').read_bytes())['host_elf']
profile = Path('eval/manifests/postgresql-wsl.json')
archives = Path('/mnt/c/Users/mmart/AppData/Local/Raggard/qualification/native-33/rg-archive33')
def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
assert hashlib.sha256(profile.read_bytes().replace(b'\r\n',b'\n')).hexdigest()=='14cbe6d86c610518fd2134a0a3f1f13c5b8cfc5d4e5cec4fa54ec0202b147c30'
files = json.loads(profile.read_bytes())['files']
def verify():
    assert len(files)==26 and all(digest(lab/name)==rec['output'] for name,rec in files.items())
    assert digest(lab/'wsl29-inputs.tar.gz')=='84ad4d1ecf4ce4714a3f0a78a84c5a527586d556601cf8a70d297515ab8ab8da'
    assert len(host)==49 and all(digest(Path(p))==v['sha256'] for p,v in host.items())
verify()
assert Path('/proc/self/uid_map').read_text().split()==['0','999','1']
assert Path('/proc/self/gid_map').read_text().split()==['0','989','1']
assert os.readlink('/proc/self/ns/mnt')!=os.readlink('/proc/%d/ns/mnt'%os.getppid()) or sys.argv[1]!=os.readlink('/proc/self/ns/mnt')
assert sys.argv[1]!=os.readlink('/proc/self/ns/mnt')
assert all('shared:' not in l for l in Path('/proc/self/mountinfo').read_text().splitlines() if l.split()[4] in ('/','/tmp'))
libc=ctypes.CDLL(None,use_errno=True)
def mount(src,dst,typ=None,flags=4096,data=None):
    if libc.mount(os.fsencode(src),os.fsencode(dst),typ,flags,data):
        raise OSError(ctypes.get_errno(),str(dst))
mount('tmpfs',tmp,b'tmpfs',6,b'size=2G,mode=0700')
private=tmp/'private'
shutil.copytree(lab,private,symlinks=True)
mount(private,lab)
assert tmp.stat().st_dev==lab.stat().st_dev
verify()
for name in ['local-01','profile-03','namespace-04','index-13']:
    (tmp/('raggard-pg-'+name)).mkdir(mode=0o700)
subprocess.run(['tar','--no-same-owner','--keep-old-files','-xzpf',lab/'wsl29-inputs.tar.gz','-C',tmp],timeout=30,check=True)
arcs=json.loads((native/'replacements.json').read_bytes())['security_replacements']
assert len(arcs)==18
binds={}
for a in arcs:
    archive=archives/(a['name']+'.deb')
    assert digest(archive)==a['sha256']
    if not a['matches']: continue
    raw=subprocess.check_output(['dpkg-deb','--fsys-tarfile',archive],timeout=20)
    with tarfile.open(fileobj=io.BytesIO(raw)) as f:
        for k,v in a['matches'].items():
            item=f.getmember(v['path'])
            assert item.isfile()
            obj=tmp/k
            with obj.open('xb') as out: out.write(f.extractfile(item).read())
            obj.chmod(0o700)
            dest=(Path('/usr/lib/x86_64-linux-gnu')/k).resolve(strict=True)
            assert host[str(dest)]['package']==a['name'] and digest(obj)==v['sha256']
            binds[dest]=obj
assert len(binds)==26
for dest,obj in binds.items(): mount(obj,dest)
assert all(digest(Path(p))==(digest(binds[Path(p)]) if Path(p) in binds else v['sha256']) for p,v in host.items())
print('49 host paths verified, 26 staged replacements, 26 lab files verified',flush=True)
import socket
assert sys.argv[2] != os.readlink('/proc/self/ns/net')
assert socket.if_nameindex() == [(1,'lo')]
subprocess.run(['/usr/sbin/ip','link','set','lo','up'],check=True,timeout=3)
cmd = ['unshare','--map-user=999','--map-group=989','--fork','--pid','--mount-proc','--kill-child','env','-i','PATH=/usr/bin:/bin','LANG=C.UTF-8','/usr/bin/python3.12','-I','-B','-S']
entry = Path('evaluation/dependencies/postgres_controls/qualify.py')
assert digest(lab/entry) == '35f0cf5029b96f54d3addc93303946e71033e7035e999da60a7fddc1d7284934'
f = entry.with_name('tls_cases.py').read_bytes().replace(b'\r\n',b'\n')
print('fixture',hashlib.sha256(f).hexdigest())
args = [str(entry),'--profile','pgdg16-alias','--native-root',str(lab/'.local/postgresql-16.16/root'),'--native-manifest','eval/manifests/postgresql-pgdg16-alias.json','--wheel-directory','/tmp/raggard-pg-profile-03/wheels','--python-environment','/tmp/raggard-pg-profile-03/venv','--preflight-only']
pre = subprocess.run(cmd+args,cwd=lab,capture_output=True,timeout=30)
assert pre.returncode == 0, pre.stderr[-160:]
print('preflight ok',flush=True)
body = r'''import importlib.metadata, json, os, resource, secrets, signal, socket, subprocess, sys
from datetime import datetime, timezone
from pathlib import Path

assert os.getpid() == 1 and os.getuid() == 999 and os.getgid() == 989
assert int(Path("/proc/self/status").read_text().split("CapEff:")[1].split()[0], 16) == 0
assert socket.if_nameindex() == [(1, "lo")]
assert os.readlink("/proc/self/ns/net") == sys.argv[1]
base = Path.cwd()
assert not (base.parent / ".postgresql").exists()
assert base.stat().st_dev == Path("/tmp/private").stat().st_dev
for which, bound in [(resource.RLIMIT_FSIZE, 268435456), (resource.RLIMIT_CPU, 60),
                     (resource.RLIMIT_AS, 1073741824), (resource.RLIMIT_NOFILE, 256),
                     (resource.RLIMIT_CORE, 0)]:
    resource.setrlimit(which, (bound, bound))
sys.path.insert(0, str(base / "evaluation/dependencies/postgres_controls"))
import qualify as q

profile = "pgdg16-alias"
root = base / ".local/postgresql-16.16/root"
inputs = q.ProfileInputs(profile, root, Path("eval/manifests/postgresql-pgdg16-alias.json"),
                         Path("/tmp/raggard-pg-profile-03/wheels"), Path("/tmp/raggard-pg-profile-03/venv"))
verified = q.verify_profile(inputs)
env = q.native_environment(verified)
handle = q.activate_profile(verified)
import psycopg

library = root / "usr/lib/x86_64-linux-gnu/libpq.so.5.16"
versions = {n: importlib.metadata.version(n) for n in ("psycopg", "psycopg-pool")}
mapped = sorted({line.split()[-1] for line in Path("/proc/self/maps").read_text().splitlines() if "libpq.so" in line})
q.check_client_identity(q.PROFILES[profile], versions, psycopg.pq.version(), psycopg.pq.__impl__, mapped, library)
binary = root / "usr/lib/postgresql/16/bin"
work = Path("/tmp/tls43")
work.mkdir(mode=0o700)
data = work / "data"
ctl = [str(binary / "pg_ctl"), "-D", str(data)]
limits = ["prlimit", "--as=1073741824", "--cpu=60", "--nofile=256", "--nproc=128", "--fsize=268435456", "--"]
record = {"started_utc": datetime.now(timezone.utc).isoformat(),
          "packages": versions, "libpq": psycopg.pq.version(), "implementation": psycopg.pq.__impl__,
          "libpq_sha256": q.digest(library), "postgres_sha256": q.digest(binary/"postgres"),
          "openssl_sha256": q.digest(Path("/usr/bin/openssl")), "python": sys.version.split()[0],
          "fixture_sha256": sys.argv[2], "harness_sha256": q.digest(Path(__file__)),
          "namespace": {"interfaces":socket.if_nameindex(), "uid": os.getuid(), "gid": os.getgid(), "effective_capabilities":0}}

def run(name, args):
    result = q.process(limits + args, env, work, name, 15)
    if result["exit_code"] or result["timed_out"] or result["output_limited"]:
        raise RuntimeError(name)

for name in ("server", "untrusted"):
    subprocess.run(["/usr/bin/openssl", "req", "-x509", "-newkey", "ec", "-pkeyopt",
                    "ec_paramgen_curve:P-256", "-nodes", "-days", "1", "-subj", "/CN=local.invalid",
                    "-addext", "subjectAltName=DNS:local.invalid", "-keyout", name+".key", "-out", name+".crt"],
                    cwd=work, check=True, timeout=5, capture_output=True)

run("init", [str(binary / "initdb"), "-D", str(data), "-L", str(root / "usr/share/postgresql/16"),
             "--no-locale", "--encoding=UTF8", "--auth-local=peer", "--auth-host=reject",
             "--username=raggard", "--data-checksums", "--no-clean"])
hba = ("local postgres raggard peer\n"
       "hostssl postgres rg_reader 127.0.0.1/32 scram-sha-256\n"
       "host all all 0.0.0.0/0 reject\n"
       "host all all ::/0 reject\n")
(data / "pg_hba.conf").write_text(hba)
record["hba_sha256"] = q.digest(data / "pg_hba.conf")
settings = ("-c listen_addresses=127.0.0.1 -c unix_socket_directories=/tmp/tls43 -c unix_socket_permissions=0700 "
            "-c shared_buffers=32MB -c max_connections=8 -c jit=off -c work_mem=4MB -c max_parallel_workers=0 "
            "-c statement_timeout=5000 -c lock_timeout=2000 -c idle_in_transaction_session_timeout=5000 "
            "-c log_min_error_statement=panic -c ssl=on -c ssl_min_protocol_version=TLSv1.2 "
            "-c ssl_cert_file=/tmp/tls43/server.crt -c ssl_key_file=/tmp/tls43/server.key -p 55443")
pidfile = data / "postmaster.pid"
pid = None
def interrupt(signum, frame):
    raise TimeoutError
signal.signal(signal.SIGALRM, interrupt)
try:
    run("start", ctl + ["-l", str(work / "postgres.log"), "-o", settings, "-w", "-t", "10", "start"])
    pid = int(pidfile.read_text().splitlines()[0])
    signal.alarm(45)
    password = secrets.token_urlsafe(32)
    with psycopg.connect(host=str(work), user="raggard", dbname="postgres", port=55443,
                         passfile="/tmp/tls43/absent", connect_timeout=3) as admin:
        identity = admin.execute("SELECT current_setting('server_version_num'), current_setting('listen_addresses'), "
                                 "current_setting('jit'), current_setting('data_directory'), current_user").fetchone()
        assert identity == ("160016","127.0.0.1","off",str(data),"raggard")
        record["admin"] = identity
        verifier = admin.pgconn.encrypt_password(password.encode(), b"rg_reader", b"scram-sha-256")
        admin.execute(psycopg.sql.SQL("CREATE ROLE rg_reader NOSUPERUSER LOGIN PASSWORD {}")
                      .format(psycopg.sql.Literal(verifier.decode())))
    record["observations"] = tls_cases(psycopg.connect, psycopg.OperationalError, password)
finally:
    signal.alarm(0)
    if pidfile.exists():
        lines = pidfile.read_text().splitlines()
        assert lines[1] == str(data) and pid in (None, int(lines[0]))
        pid = int(lines[0])
        run("stop", ctl + ["-m", "fast", "-w", "-t", "10", "stop"])
        assert os.waitpid(pid, 0) == (pid, 0)
    record["shutdown"] = {"pidfile_absent": not pidfile.exists(), "socket_absent": not (work/".s.PGSQL.55443").exists(),
                          "process_absent": not Path("/proc", str(pid)).exists()}
    assert all(record["shutdown"].values())
print(json.dumps(record, sort_keys=True))
'''
assert hashlib.sha256(f).hexdigest() == 'fcc1e55617ad25532fc9ab5e7978c41d2c4096019a4209f43f41d70c38c0e075'
target = lab/entry.with_name("tls43.py")
with target.open("xb") as dest:
    dest.write(f + b"\n" + body.encode())
proc = subprocess.run(cmd+[str(target),os.readlink('/proc/self/ns/net'),hashlib.sha256(f).hexdigest()], cwd=lab,capture_output=True,timeout=120)
if proc.returncode:
    for line in proc.stderr.decode().splitlines():
        if line.strip().startswith('File "') or line.startswith("ValueError: Inconclusive denial"):
            print(line)
        elif line and not line.startswith(" "): print(line.partition(":")[0].split(" ")[0][:40])
    sys.exit(1)
print(proc.stdout.decode())
~~~

Require exit zero. Compare the resulting JSON with the retained observations, allowing the start time to differ. Outside the temporary namespaces, repeat the input checks through the first call to `verify()` and rehash the package archives against replacements.json.
