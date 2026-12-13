"""Read installed namespace data without importing any selected dependency."""
import base64
import configparser
import csv
from datetime import datetime, timezone
from email.parser import BytesParser
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import zipfile

OUT = Path('/tmp/raggard-pg-namespace-11')
OLD = Path('/tmp/raggard-pg-namespace-04')
ENV = OLD / 'venv'
SITE = ENV / 'lib/python3.12/site-packages'
REPO = Path('/home/mars/Desktop/projects/raggard')
BASE = REPO / 'docs/phase0/dependency-results'
HOST = Path('/usr/lib/python3/dist-packages/packaging')
sys.path.append(str(HOST.parent))
import packaging
from packaging.requirements import Requirement
from packaging.specifiers import SpecifierSet
from packaging.tags import parse_tag, sys_tags
from packaging.utils import canonicalize_name, parse_wheel_filename
from packaging.version import Version
if Path(packaging.__file__).parent != HOST or packaging.__version__ != '24.0':
    raise ValueError('Unexpected host packaging')

def digest(raw):
    return hashlib.sha256(raw).hexdigest()

def bounded(path, limit=32*1024*1024):
    mode = path.lstat().st_mode
    if not stat.S_ISREG(mode) or path.stat().st_size > limit:
        raise ValueError(f'Not a bounded regular file: {path}')
    raw = path.read_bytes()
    if len(raw)>limit:
        raise ValueError('Read exceeded bound')
    return raw

assessment=json.loads((OUT/'assessment.json').read_text())
selection=bounded(BASE/'wheel-artifacts/selected-wheels.json')
if digest(selection)!=assessment['selection']['sha256']:
    raise ValueError('Selection changed')
canonical={p['name']:p for p in json.loads(selection)['packages']}
closure=json.loads((OUT/'closure.json').read_text())
if any(canonical[p['name']]!=p for p in closure):
    raise ValueError('Closure differs from authenticated selection')
for parent in (ENV, SITE, *SITE.parents):
    if not stat.S_ISDIR(parent.lstat().st_mode):
        raise ValueError(f'Environment ancestor is not a directory: {parent}')

expected={}
reports=[]
entrypoints={}
generated_metadata={}
record_checks=[]
transformations=[]
compatible=set(sys_tags())
for p in closure:
    wheel=OLD/'wheels'/p['filename']
    raw=bounded(wheel)
    if len(raw)!=p['size'] or digest(raw)!=p['sha256']:
        raise ValueError(f'Wheel changed: {wheel}')
    meta_path=BASE/'resolution'/p['metadata_file']
    meta_raw=bounded(meta_path)
    if digest(meta_raw)!=p['metadata_sha256']:
        raise ValueError(f'Metadata changed: {meta_path}')
    info=json.loads(meta_raw)['info']
    archive=zipfile.ZipFile(io.BytesIO(raw))
    members=archive.infolist()
    names=[m.filename for m in members]
    if len(names)!=len(set(names)):
        raise ValueError('Duplicate wheel member')
    for m in members:
        rel=PurePosixPath(m.filename)
        if rel.is_absolute() or '..' in rel.parts or m.file_size>32*1024*1024:
            raise ValueError('Unsafe wheel member')
        mode=m.external_attr>>16
        if mode&0o6000 or stat.S_ISLNK(mode):
            raise ValueError('Unsafe wheel type/mode')
    distinfos={str(PurePosixPath(n).parent) for n in names if n.endswith('.dist-info/METADATA')}
    if len(distinfos)!=1:
        raise ValueError('Ambiguous dist-info')
    di=distinfos.pop()
    metadata=BytesParser().parsebytes(archive.read(di+'/METADATA'))
    wheel_metadata=BytesParser().parsebytes(archive.read(di+'/WHEEL'))
    if canonicalize_name(metadata['Name'])!=p['name'] or metadata['Version']!=p['version']:
        raise ValueError(f'Wheel metadata identity: {p["name"]}')
    py=metadata.get('Requires-Python')
    if str(SpecifierSet(py or ''))!=str(SpecifierSet(info.get('requires_python') or '')):
        raise ValueError(f'Requires-Python disagreement: {p["name"]}')
    if Version('.'.join(map(str,sys.version_info[:3]))) not in SpecifierSet(py or ''):
        raise ValueError(f'Unsupported Python: {p["name"]}')
    wheel_reqs=sorted(str(Requirement(r)) for r in metadata.get_all('Requires-Dist',[]))
    json_reqs=sorted(str(Requirement(r)) for r in info.get('requires_dist') or [])
    if wheel_reqs!=json_reqs:
        raise ValueError(f'Wheel Requires-Dist disagreement: {p["name"]}')
    tags=set()
    for value in wheel_metadata.get_all('Tag',[]):tags.update(parse_tag(value))
    _,version,_,filename_tags=parse_wheel_filename(p['filename'])
    if version!=Version(p['version']) or tags!=filename_tags or not tags&compatible:
        raise ValueError(f'Wheel tag mismatch/incompatible: {p["name"]}')
    wheel_rows=list(csv.reader(io.StringIO(archive.read(di+'/RECORD').decode())))
    wheel_row_names={r[0] for r in wheel_rows}
    if len(wheel_rows)!=len(wheel_row_names) or wheel_row_names!={m.filename for m in members if not m.is_dir()}:
        raise ValueError(f'Wheel RECORD membership mismatch: {p["name"]}')
    for name,hashed,size in wheel_rows:
        if name==di+'/RECORD':
            if hashed or size:raise ValueError('Unexpected RECORD self binding')
            continue
        content=archive.read(name)
        wanted='sha256='+base64.urlsafe_b64encode(hashlib.sha256(content).digest()).decode().rstrip('=')
        if hashed!=wanted or size!=str(len(content)):
            raise ValueError(f'Wheel RECORD hash/size mismatch: {name}')
    count=0
    for m in members:
        if m.is_dir() or m.filename==di+'/RECORD':continue
        name=m.filename
        source=archive.read(m)
        parts=PurePosixPath(name).parts
        if parts[0].endswith('.data'):
            if len(parts)<3 or parts[1]!='scripts' or p['name']!='jsonpointer' or parts[2:]!=('jsonpointer',):
                raise ValueError(f'Unreviewed data mapping: {name}')
            destination=ENV/'bin/jsonpointer'
            current=bounded(destination)
            if not source.startswith(b'#!python\n'):
                raise ValueError('Unexpected original script shebang')
            wanted=b'#!'+str(ENV/'bin/python').encode()+b'\n'+source.split(b'\n',1)[1]
            if current!=wanted:
                raise ValueError('Script transformation differs beyond expected shebang')
            category='wheel_script_shebang_transformed_pending_policy_review'
            transformations.append({'package':p['name'],'source_member':name,'destination':str(destination),'source_sha256':digest(source),'installed_sha256':digest(current),'body_equal':True,'executed':False})
        else:
            destination=SITE/name
            current=bounded(destination)
            if current!=source:
                raise ValueError(f'Installed wheel bytes mismatch: {destination}')
            category='original_wheel_bytes'
        key=destination.relative_to(ENV).as_posix()
        binding={'package':p['name'],'wheel_member':name,'sha256':digest(current),'category':category}
        if key in expected and expected[key]!=binding:
            raise ValueError(f'Conflicting installed bindings: {key}')
        expected[key]=binding
        count+=1
    for name in ('RECORD','INSTALLER','REQUESTED','uv_cache.json'):
        generated_metadata[(SITE/di/name).relative_to(ENV).as_posix()]={'package':p['name'],'kind':name}
    ep=di+'/entry_points.txt'
    if ep in names:
        parser=configparser.ConfigParser(interpolation=None)
        parser.optionxform=str
        parser.read_string(archive.read(ep).decode())
        for section in ('console_scripts','gui_scripts'):
            if parser.has_section(section):
                for name,target in parser.items(section):
                    if '/' in name or name in ('.','..'):raise ValueError('Unsafe entrypoint')
                    key='bin/'+name
                    if key in entrypoints:raise ValueError('Conflicting entrypoint')
                    entrypoints[key]={'package':p['name'],'group':section,'target':target}
    reports.append({'name':p['name'],'version':p['version'],'wheel_sha256':p['sha256'],'matched_installed_members':count,'requires_python':py,'requires_dist_equal':True,'tags':sorted(str(t) for t in tags),'compatible_tags':sorted(str(t) for t in tags&compatible),'wheel_record_verified':True})

snapshot=[]
bootstrap={'pyvenv.cfg','.gitignore','.lock','CACHEDIR.TAG','bin/activate','bin/activate.bat','bin/activate.csh','bin/activate.fish','bin/activate.nu','bin/activate.ps1','bin/activate_this.py','bin/deactivate.bat','bin/pydoc.bat','lib/python3.12/site-packages/_virtualenv.py','lib/python3.12/site-packages/_virtualenv.pth','lib64','bin/python','bin/python3','bin/python3.12'}
for current,dirs,files in os.walk(ENV,followlinks=False):
    for name in sorted(dirs+files):
        path=Path(current)/name
        s=path.lstat();key=path.relative_to(ENV).as_posix()
        row={'path':key,'mode':oct(stat.S_IMODE(s.st_mode)),'uid':s.st_uid,'gid':s.st_gid,'bytes':s.st_size}
        if stat.S_ISDIR(s.st_mode):row.update(type='directory',category='directory')
        elif stat.S_ISLNK(s.st_mode):row.update(type='symlink',target=os.readlink(path),category='virtualenv_bootstrap_pending_policy_review' if key in bootstrap else 'unbound_link')
        elif stat.S_ISREG(s.st_mode):
            row.update(type='regular',sha256=digest(bounded(path)))
            if key in expected:row.update(expected[key])
            elif key in generated_metadata:row.update(category='installer_generated_metadata_pending_policy_review',**generated_metadata[key])
            elif key in entrypoints:row.update(category='generated_entrypoint_pending_policy_review',**entrypoints[key])
            elif key in bootstrap:row['category']='virtualenv_bootstrap_pending_policy_review'
            else:row['category']='unbound_file'
        else:row.update(type='special',category='unbound_special')
        snapshot.append(row)
snapshot.sort(key=lambda r:r['path'])
if any(r['category'].startswith('unbound_') for r in snapshot):
    raise ValueError('Unbound environment members: '+str([r['path'] for r in snapshot if r['category'].startswith('unbound_')]))
for key,ref in generated_metadata.items():
    if ref['kind']!='RECORD':continue
    path=ENV/key
    rows=list(csv.reader(io.StringIO(bounded(path).decode())))
    names=set()
    for relative,hashed,size in rows:
        if relative in names:raise ValueError('Duplicate installed RECORD row')
        names.add(relative)
        target=SITE/relative
        resolved=target.resolve(strict=True)
        if not resolved.is_relative_to(ENV):raise ValueError('RECORD escapes environment')
        content=bounded(target)
        if target==path:
            if hashed or size:raise ValueError('Installed RECORD self mismatch')
        else:
            wanted='sha256='+base64.urlsafe_b64encode(hashlib.sha256(content).digest()).decode().rstrip('=')
            if hashed!=wanted or size!=str(len(content)):
                raise ValueError(f'Installed RECORD mismatch: {target}')
    record_checks.append({'package':ref['package'],'rows':len(rows),'hash_size_consistent':True,'trust':'Generated record consistency, not authority for extra code'})
counts={}
for r in snapshot:counts[r['category']]=counts.get(r['category'],0)+1
host=Path('/usr/bin/python3.12');hostraw=bounded(host)
if digest(hostraw)!='6aadb2fdb67d93edade833a074619e6be6b060d25ef47b0cebb6f0aa952bd410':raise ValueError('Host interpreter changed')
result={'task_id':'RG-P0-PG-NAMESPACE-11','observed_utc':datetime.now(timezone.utc).isoformat(),'script_sha256':digest(Path(__file__).read_bytes()),'status':'PASS_WHEEL_BYTES_AND_DECLARATIONS_GENERATED_POLICY_PENDING','scope':'Read-only data qualification, no dependency imports/runtime proof','host_interpreter':{'path':str(host),'sha256':digest(hostraw),'bytes':len(hostraw),'mode':oct(stat.S_IMODE(host.lstat().st_mode)),'version':sys.version,'flags':{'isolated':sys.flags.isolated,'no_site':sys.flags.no_site,'dont_write_bytecode':sys.flags.dont_write_bytecode}},'environment':str(ENV),'site':str(SITE),'counts':counts,'packages':reports,'script_transformations':transformations,'generated_record_consistency':record_checks,'members':snapshot,'pending':['Generated metadata, entrypoints, bootstrap and transformed-script policy review','Immutable approved snapshot and clean namespace entry','Native loaded identities and actual namespace behavior','License/advisory/dependency acceptance'],'selected_code_executed':False}
root_stat=ENV.lstat()
result['environment_root']={'type':'directory','mode':oct(stat.S_IMODE(root_stat.st_mode)),'uid':root_stat.st_uid,'gid':root_stat.st_gid}
(OUT/'installed-snapshot.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'status':result['status'],'packages':len(reports),'counts':counts,'transformed_scripts':len(transformations),'generated_records_consistent':len(record_checks),'snapshot':str(OUT/'installed-snapshot.json')},indent=2))
