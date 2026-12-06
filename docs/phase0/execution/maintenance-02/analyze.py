"""Derive bounded maintenance observations from retained public response data."""
from collections import Counter
from datetime import datetime, timedelta
import gzip
import hashlib
import json
from pathlib import Path
import re

base = Path(__file__).resolve().parent
mapping = json.loads((base / 'coverage/mapping.json').read_text())
ledger = json.loads((base / 'retrievals.json').read_text())
records = list(ledger['requests'])
for path in sorted(base.glob('retrieval-batch-*.json')):
    records.extend(json.loads(path.read_text()))
for record in records:
    if 'file' in record:
        path = (base / record['file']).resolve()
        assert path.is_relative_to(base), path
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if 'sha256' in record:
            assert record['sha256'] == digest, path
        record['sha256'] = digest
by_url = {record['url']: record for record in records}
start180 = datetime.fromisoformat(ledger['activity_cutoff'].replace('Z', '+00:00'))
end = start180 + timedelta(days=180)
start90 = end - timedelta(days=90)
sample_records = json.loads((base / 'issue-samples.json').read_text())['samples']
upstreams = []
for upstream in mapping['upstreams']:
    identity = upstream['id']
    repo_source = by_url['https://api.github.com/repos/' + identity]
    repo = json.loads((base / repo_source['file']).read_text())
    activity_source = next(r for r in records if r.get('upstream') == identity and r.get('kind') == 'commits')
    commits = json.loads((base / activity_source['file']).read_text())
    assert isinstance(commits, list) and len(commits) <= 100
    activity = {'90_days': 0, '180_days': 0, 'known_bot': 0, 'unresolved_author': 0}
    authors = Counter()
    messages = []
    for commit in commits:
        date = datetime.fromisoformat(commit['commit']['committer']['date'].replace('Z', '+00:00'))
        if not start180 <= date <= end:
            continue
        author = commit.get('author') or {}
        login = author.get('login', '')
        bot = author.get('type') == 'Bot' or login.endswith(('[bot]', '-bot')) or login in {'dependabot', 'renovate', 'github-actions'}
        if bot:
            activity['known_bot'] += 1
        elif author.get('type') != 'User' or not login:
            activity['unresolved_author'] += 1
        else:
            activity['180_days'] += 1
            activity['90_days'] += int(date >= start90)
            authors[login] += 1
            if len(messages) < 3:
                messages.append({'sha': commit['sha'], 'url': commit['html_url'],
                                 'date': date.isoformat(), 'author': login,
                                 'subject': commit['commit']['message'].splitlines()[0]})
    policies = [r for r in records if not r.get('error') and
                ((r.get('upstream') == identity and r.get('kind') in {'security', 'security-fallback', 'security-discovered'}) or
                 (r.get('owner') == identity.split('/')[0] and r.get('kind') == 'security-organization'))]
    issues = []
    maintainers = set()
    for sample in sample_records:
        if sample['upstream'] != identity:
            continue
        issue = next(i for i in json.loads((base / sample['issue_source']).read_text())
                     if i.get('number') == sample['issue_number'] and not i.get('pull_request'))
        response = next(r for r in records if r.get('upstream') == identity and
                        r.get('kind') == 'sample-comments' and r['issue_number'] == issue['number'])
        if response.get('error'):
            issues.append({'number': issue['number'], 'error': response['error'], 'source': response.get('file')})
            continue
        comments = json.loads((base / response['file']).read_text())
        affiliated = [c for c in comments if c.get('author_association') in {'OWNER', 'MEMBER', 'COLLABORATOR'}
                      and c.get('user', {}).get('type') != 'Bot']
        associated = [c for c in affiliated if c.get('user', {}).get('login') != issue.get('user', {}).get('login')]
        maintainers.update(c['user']['login'] for c in associated)
        first = min(associated, key=lambda c: c['created_at']) if associated else None
        issues.append({'number': issue['number'], 'url': issue['html_url'], 'title': issue['title'],
                       'state': issue['state'], 'created_at': issue['created_at'], 'closed_at': issue.get('closed_at'),
                       'comments_reported': issue['comments'], 'comments_observed': len(comments),
                       'comment_sample_capped': len(comments) == 100,
                       'associated_responses': len(associated),
                       'author_self_comments_excluded': len(affiliated) - len(associated),
                       'first_associated_response': None if first is None else {
                           'url': first['html_url'], 'created_at': first['created_at'],
                           'association': first['author_association'], 'login': first['user']['login'],
                           'elapsed_hours': round((datetime.fromisoformat(first['created_at'].replace('Z', '+00:00')) -
                                                   datetime.fromisoformat(issue['created_at'].replace('Z', '+00:00'))).total_seconds() / 3600, 3)},
                       'issue_source': sample['issue_source'], 'comments_source': response['file'],
                       'fix_delivery': 'Not inferred from closure or response; requires exact release/artifact evidence'})
    pushed = datetime.fromisoformat(repo['pushed_at'].replace('Z', '+00:00'))
    quiet = len(commits) == 0 and pushed < start180
    gates = ['Current release authority, succession and funding are not established by public profile or contributor counts',
             'Commit metadata is an activity proxy; meaningful-change and exact support/applicability review remain separate']
    if not policies:
        gates.append('Security process not located in checked repository/organization conventional paths and recursive filename lookup; verify official reporting channel and pinned-version support before adoption')
    else:
        gates.append('Policy text located; selected-version coverage and actual private response performance are not automatically verified')
    if not issues:
        gates.append('No non-PR issue sample selected from the20 most recently updated items; identify canonical support channel or expand sample')
    elif not maintainers:
        gates.append('No OWNER/MEMBER/COLLABORATOR response in sampled comments; community replies do not establish maintainer responsiveness')
    if quiet:
        gates.append('180-day inactivity indicator triggers replacement review or an evidenced stable-project exemption; no exemption granted')
    if len(commits) == 100:
        gates.append('100-commit cap reached; counts are lower bounds rather than complete window totals')
    upstreams.append({'id': identity, 'canonical_id_observed': repo['full_name'], 'packages': upstream['packages'],
                      'archived': repo['archived'], 'pushed_at': repo['pushed_at'],
                      'repository_source': repo_source['file'], 'activity_source': activity_source['file'],
                      'activity': activity, 'activity_records': len(commits), 'activity_cap_reached': len(commits) == 100,
                      'activity_method': 'Default-branch commit-date window; excludes linked Bot profiles and named bot patterns; other linked User profiles are not proven human or meaningful changes',
                      'observed_author_counts': dict(authors.most_common()), 'commit_subject_sample': messages,
                      'observed_associated_responders': sorted(maintainers), 'issue_samples': issues,
                      'security_policy_sources': [r['file'] for r in policies],
                      'security_policy_urls': [r['url'] for r in policies],
                      'continuity_assessment': 'Replacement/stability-exemption review required' if quiet else
                                               'Recent public signals observed; abandonment probability or SLA not established',
                      'inactivity_indicator': quiet, 'unresolved_gates': gates, 'qualification_accepted': False})
assert len(upstreams) == 62
upstream_by_id = {u['id']: u for u in upstreams}
retrievals = json.loads((base / 'pypi-retrievals.json').read_text())['observations']
packages = []
for package in mapping['packages']:
    response = next(r for r in retrievals if re.sub(r'[-_.]+', '-', r['name']).lower() ==
                    re.sub(r'[-_.]+', '-', package['name']).lower())
    compressed = Path(response['file']).read_bytes()
    assert hashlib.sha256(compressed).hexdigest() == response['compressed_sha256']
    raw = gzip.decompress(compressed)
    assert hashlib.sha256(raw).hexdigest() == response['response_sha256']
    current = json.loads(raw)
    selected = current['releases'].get(package['version'], [])
    upstream = upstream_by_id[package['upstream_id']]
    packages.append({'name': package['name'], 'selected_version': package['version'],
                     'asset_id': package['asset_id'], 'wheel_sha256': package['wheel_sha256'],
                     'direct': package['direct'], 'upstream_id': package['upstream_id'],
                     'latest_reported_version': current['info']['version'],
                     'latest_upload_dates': response['latest_upload_dates'],
                     'selected_upload_dates': sorted({r['upload_time_iso_8601'] for r in selected}),
                     'selected_release_present': bool(selected),
                     'selected_all_files_yanked': bool(selected) and all(r.get('yanked', False) for r in selected),
                     'latest_differs_from_selected': current['info']['version'] != package['version'],
                     'release_source': response['file'], 'release_response_sha256': response['response_sha256'],
                     'release_observed_at_utc': response['retrieved_at_utc'],
                     'api_churn_assessment': 'A different published version requires release/contract comparison; no incompatibility inferred' if current['info']['version'] != package['version'] else
                                            'Selected version remains the reported latest; future compatibility is not guaranteed',
                     'continuity_assessment': upstream['continuity_assessment'],
                     'maintenance_evidence': {'latest_release': response['file'],
                                              'activity90_180': upstream['activity_source'],
                                              'maintainer_response': [i.get('comments_source') for i in upstream['issue_samples']],
                                              'security_policy': upstream['security_policy_sources']},
                     'unresolved_gates': list(upstream['unresolved_gates']),
                     'qualification_accepted': False})
assert len(packages) == 71 and len({p['name'].lower().replace('_', '-') for p in packages}) == 71
result = {'schema_version': 1, 'scope': 'Broad dated maintenance observations; no dependency approval',
          'window': {'start180_utc': start180.isoformat(), 'start90_utc': start90.isoformat(), 'end_utc': end.isoformat()},
          'source_records': records, 'upstreams': upstreams, 'packages': packages,
          'counts': {'packages': len(packages), 'upstreams': len(upstreams), 'issue_samples': sum(len(u['issue_samples']) for u in upstreams),
                     'policy_located_groups': sum(bool(u['security_policy_sources']) for u in upstreams),
                     'inactivity_indicators': sum(u['inactivity_indicator'] for u in upstreams),
                     'capped_activity_groups': sum(u['activity_cap_reached'] for u in upstreams),
                     'latest_differs_packages': sum(p['latest_differs_from_selected'] for p in packages)}}
(base / 'observations.json').write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps(result['counts']))
