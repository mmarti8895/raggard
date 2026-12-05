"""Select locked wheels from retained metadata and fetch exact public bytes."""
import argparse
import hashlib
import itertools
import json
import os
from pathlib import Path
import re
import shutil
import sys
import urllib.parse
import urllib.request


def trusted_url(url):
    parsed = urllib.parse.urlsplit(url)
    if parsed.scheme != 'https' or parsed.hostname != 'files.pythonhosted.org' or parsed.username or parsed.password or parsed.port:
        raise ValueError('unapproved artifact URL')
    return url


class ArtifactRedirects(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, request, file, code, message, headers, url):
        return super().redirect_request(request, file, code, message, headers, trusted_url(url))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--resolution', type=Path, required=True)
    parser.add_argument('--tags', type=Path, required=True)
    parser.add_argument('--destination', type=Path, required=True)
    parser.add_argument('--reuse', type=Path)
    parser.add_argument('--fetch', action='store_true')
    args = parser.parse_args()
    lock = (args.resolution / 'candidate.lock').read_bytes()
    inventory = json.loads((args.resolution / 'resolved-inventory.json').read_text())['packages']
    lock_entries = re.findall(r'^([a-zA-Z0-9_.-]+)==([^\s\\]+)(.*?)(?=^[a-zA-Z0-9_.-]+==|\Z)', lock.decode(), re.M | re.S)
    pins = {name: (version, set(re.findall(r'--hash=sha256:([a-f0-9]{64})', body))) for name, version, body in lock_entries}
    if {item['name']: item['version'] for item in inventory} != {name: value[0] for name, value in pins.items()}:
        raise ValueError('inventory does not equal candidate lock')
    tags_raw = args.tags.read_bytes()
    tags = re.findall(r'^  ([a-z0-9_]+-[a-z0-9_]+-[a-z0-9_]+)$', tags_raw.decode(), re.M)
    if not tags or tags[0].split('-')[0] != 'cp312' or not any(tag.endswith('linux_x86_64') for tag in tags):
        raise ValueError('requires retained Python 3.12 Linux x86_64 compatible tags')
    rank = {tag: position for position, tag in enumerate(tags)}
    selected = []
    for item in inventory:
        metadata_path = args.resolution / item['metadata_file']
        raw = metadata_path.read_bytes()
        if hashlib.sha256(raw).hexdigest() != item['metadata_sha256']:
            raise ValueError('metadata inventory hash mismatch')
        metadata = json.loads(raw)
        if metadata['info']['version'] != item['version']:
            raise ValueError('metadata version mismatch')
        candidates = []
        for artifact in metadata['urls']:
            filename = artifact['filename']
            if not filename.endswith('.whl') or artifact['yanked']:
                continue
            if Path(filename).name != filename:
                raise ValueError('unsafe artifact filename')
            _, python_tag, abi_tag, platform_tag = filename[:-4].rsplit('-', 3)
            matches = [rank[tag] for parts in itertools.product(python_tag.split('.'), abi_tag.split('.'), platform_tag.split('.')) if (tag := '-'.join(parts)) in rank]
            if matches:
                candidates.append((min(matches), filename, artifact))
        if not candidates:
            raise ValueError('no compatible locked wheel: ' + item['name'])
        _, filename, artifact = min(candidates, key=lambda row: (row[0], row[1]))
        digest = artifact['digests']['sha256']
        if digest not in pins[item['name']][1]:
            raise ValueError('selected wheel hash absent from lock')
        if artifact['size'] > 128 * 1024 * 1024:
            raise ValueError('oversized selected wheel')
        selected.append({'name': item['name'], 'version': item['version'], 'filename': filename, 'sha256': digest, 'url': trusted_url(artifact['url']), 'size': artifact['size'], 'metadata_file': item['metadata_file'], 'metadata_sha256': item['metadata_sha256']})
    args.destination.mkdir(parents=True, exist_ok=True)
    manifest = {'schema_version': 1, 'scope': 'Python 3.12 Linux x86_64 wheels only. Artifact selection does not imply license or production approval.', 'lock_sha256': hashlib.sha256(lock).hexdigest(), 'compatible_tags_sha256': hashlib.sha256(tags_raw).hexdigest(), 'packages': selected}
    (args.destination / 'selected-wheels.json').write_text(json.dumps(manifest, indent=2) + '\n')
    print(json.dumps({'selected': len(selected), 'bytes': sum(item['size'] for item in selected), 'fetch': args.fetch}), flush=True)
    if not args.fetch:
        return
    wheels = args.destination / 'wheels'
    wheels.mkdir(exist_ok=True)
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), ArtifactRedirects())
    operations = []
    for item in selected:
        target = wheels / item['filename']
        operation = {'name': item['name'], 'filename': item['filename'], 'sha256': item['sha256']}
        reused = args.reuse / item['filename'] if args.reuse else None
        if target.exists() and hashlib.sha256(target.read_bytes()).hexdigest() == item['sha256']:
            operation['source'] = 'already_verified_local'
        elif reused and reused.is_file() and hashlib.sha256(reused.read_bytes()).hexdigest() == item['sha256']:
            shutil.copyfile(reused, target)
            operation['source'] = 'retained_verified_local'
        else:
            temporary = target.with_suffix(target.suffix + '.part')
            with opener.open(item['url'], timeout=25) as response, temporary.open('wb') as output:
                count = 0
                for block in iter(lambda: response.read(1024 * 1024), b''):
                    count += len(block)
                    if count > item['size']:
                        raise ValueError('artifact response exceeds retained size')
                    output.write(block)
            if temporary.stat().st_size != item['size'] or hashlib.sha256(temporary.read_bytes()).hexdigest() != item['sha256']:
                raise ValueError('download size or hash mismatch')
            os.replace(temporary, target)
            operation['source'] = 'exact_public_download'
        if target.stat().st_size != item['size']:
            raise ValueError('local artifact size mismatch')
        operations.append(operation)
        (args.destination / 'fetch-evidence.json').write_text(json.dumps({'operations': operations, 'complete': len(operations) == len(selected)}, indent=2) + '\n')
        print(json.dumps(operation), flush=True)


if __name__ == '__main__':
    main()
