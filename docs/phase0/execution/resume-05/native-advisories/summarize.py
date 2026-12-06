"""Freeze small research tables and explicit human-reviewed scope distinctions."""
from pathlib import Path
import collections,hashlib,json
ROOT=Path(__file__).resolve().parent
packages=json.loads((ROOT/'package-advisories.json').read_text())['packages']
retrievals=[json.loads(line) for line in (ROOT/'retrievals.jsonl').read_text().splitlines()]
def source(label):
 r=next(r for r in retrievals if r['label']==label and r.get('status')==200)
 return {k:r[k] for k in ['url','retrieved_at_utc','path','sha256']}
notes={
 'glibc':('USN-9065-1','notice_names_selected_binary_runtime_unproven','The notice names libc6 at 2.39-0ubuntu8.12. CVE-2026-97399 specifically concerns Power8-optimized strncasecmp, inconsistent with observed amd64/i386 architectures; that predicate alone is not an applicable x86 runtime finding.'),
 'openssl':('USN-9466-1','notice_names_selected_binary_runtime_unproven','The notice names libssl3t64 at 3.0.13-0ubuntu3.18. Feature reachability and actual linkage are not established.'),
 'krb5':('USN-9202-1','source_candidate_binary_applicability_unestablished','The Noble fixed-binary list names KDC/admin/PKINIT, libgssrpc4t64, libkadm5clnt-mit12, libkadm5srv-mit12, libkdb5-10t64 and libkrb5-3, not the selected libgssapi-krb5-2. Do not turn the 18 broad source predicates into 18 confirmed direct-library vulnerabilities.'),
 'icu':('USN-9210-1','source_candidate_notice_targets_other_binary','The notice describes genrb and names icu-devtools at 74.2-1ubuntu3.2. Selected libicu74 is not named. Binary applicability is unresolved, not asserted affected or unaffected.'),
 'util-linux':('USN-9444-1','source_candidate_notice_targets_other_functionality','The notice describes mount/helper behavior and names util-linux at 2.39.3-9ubuntu6.7. Selected libuuid1 is not named. Binary applicability is unresolved, not asserted affected or unaffected.'),
}
summary=[];crosschecks=[]
for name in sorted({p['source'] for p in packages}):
 group=[p for p in packages if p['source']==name]
 findings={(f['cve'],f['disposition']):f for p in group for f in p['findings']}
 counts=collections.Counter(d for c,d in findings)
 row={'source':name,'scope':group[0]['scope'],'source_version':group[0]['source_version'],'binaries':sorted(p['binary'] for p in group),'counts_by_distinct_cve_disposition':dict(counts),'below_fixed_cves':sorted(f['cve'] for f in findings.values() if f['disposition']=='below_fixed_version'),'fixed_boundaries_for_below':sorted({f['fixed_version'] for f in findings.values() if f['disposition']=='below_fixed_version'})}
 if name in notes:
  notice,disposition,note=notes[name]
  row.update(disposition=disposition,note=note,notice=source(notice+'.html'))
  crosschecks.append({'source_package':name,'disposition':disposition,'note':note,'evidence':source(notice+'.html')})
 elif name=='postgresql-16':
  row.update(disposition='unresolved_distro_patch_applicability',note='All 54 fixed-version predicates are satisfied; 52 records have no fixed-version predicate. This is not native security acceptance.')
 elif name=='systemd':row.update(disposition='unsupported_pop_derivative',note='Pop-specific version cannot be treated as the Ubuntu source build. No Ubuntu equivalence or Pop advisory result asserted.')
 else:row.update(disposition='no_below_fixed_predicate_in_selected_snapshot',note='Unresolved predicates, absent selected binary matches and fixed-boundary satisfaction do not establish safety or complete coverage.')
 summary.append(row)
pg={'cve':'CVE-2026-6460','retained_source_version':'16.15-0ubuntu0.24.04.1','upstream_fixed_16_branch':'16.16','ubuntu_noble_source_status':'Needs evaluation','ubuntu_page_updated':'2026-11-18','ubuntu_priority':'Medium','cvss_3_score':8.8,'cvss_3_severity':'High','disposition':'distro_patch_equivalence_unestablished','note':'The source advisory concerns PostgreSQL server type confusion. Do not apply that functionality to libpq/client solely because they share a source package. No payload/exploit or candidate execution occurred.','evidence':source('CVE-2026-6460.html')}
conflicts=[{'cve':'CVE-2026-84786','page_status':'Noble Needs evaluation','page_updated':'2026-11-25','notice':'USN-9466-1','notice_date':'2026-12-03','feed_boundary':'3.0.13-0ubuntu3.18','disposition':'later_notice_corroborates_fixed_boundary_but_page_discrepancy_retained','evidence':[source('CVE-2026-84786.html'),source('USN-9466-1.html')]},{'cve':'CVE-2026-76642','page_status':'Noble Vulnerable','page_updated':'2026-12-02','notice':'USN-9444-1','notice_date':'2026-12-02','feed_boundary':'2.39.3-9ubuntu6.7','disposition':'source_page_notice_discrepancy_unresolved_and_selected_binary_not_named','evidence':[source('CVE-2026-76642.html'),source('USN-9444-1.html')]}]
result={'task':'RG-P0-DEPS-NATIVE-ADVISORIES-05','status':'ISSUES','qualification_status':'BLOCKED_NOT_ACCEPTED','requirements':['CORE-009','CORE-011','CORE-012','HUB-024'],'scope_rows':33,'host_binary_architecture_rows':30,'retained_archive_rows':3,'source_groups':17,'mapped_ubuntu_source_groups':16,'expanded_finding_counts':dict(collections.Counter(f['disposition'] for p in packages for f in p['findings'])),'source_summary':summary,'notice_crosschecks':crosschecks,'postgresql_open_candidate':pg,'source_discrepancies':conflicts,'mapping_limits':['Pop!_OS host with UBUNTU_CODENAME=noble, not a supported Ubuntu whole-system OVAL result.','43 retained loader-cache candidate paths do not prove actual runtime linkage; x86 architecture candidates are retained separately.','libLLVM-17.so.1 has no observed loader-cache candidate; no installed LLVM version was inferred or queried.','No recursive host dependency traversal, static/vendor code identification, model/image scan, payload execution, legal clearance, or complete SBOM/security acceptance.','No advisory match does not mean secure; no-fixed predicate does not mean confirmed vulnerable.']}
(ROOT/'advisory-summary.json').write_text(json.dumps(result,indent=2)+'\n')
lines=['scope\tsource\tsource_version\tbinaries\tbelow_fixed\tfixed_satisfied\tno_fixed\tdisposition\tsource_url\tretrieved_at_utc']
feed=source('noble.cve.oval.xml.bz2')
for s in summary:
 c=s['counts_by_distinct_cve_disposition'];ref=s.get('notice',feed)
 lines.append('\t'.join(map(str,[s['scope'],s['source'],s['source_version'],','.join(s['binaries']),c.get('below_fixed_version',0),c.get('fixed_boundary_satisfied',0),c.get('unresolved_no_fixed_version_predicate',0),s['disposition'],ref['url'],ref['retrieved_at_utc']])))
(ROOT/'package-summary.tsv').write_text('\n'.join(lines)+'\n')
print(json.dumps({k:result[k] for k in ['status','qualification_status','scope_rows','source_groups','expanded_finding_counts']}))
