#!/usr/bin/env python3
import json, hashlib, os, sys

def main():
    os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    if not os.path.exists('MANIFEST.json'):
        print('FAIL: MANIFEST.json not found')
        sys.exit(1)
    with open('MANIFEST.json') as f:
        manifest = json.load(f)
    print(f"Verifying ProofChain v{manifest.get('version', 'unknown')}...")
    if 'manifest_hash' in manifest:
        print(f"Manifest hash: {manifest['manifest_hash']}")
    print()
    all_ok = True
    for filepath, info in manifest.get('files', {}).items():
        if not os.path.exists(filepath):
            print(f'FAIL: {filepath} not found')
            all_ok = False
            continue
        with open(filepath, 'rb') as f:
            content = f.read()
        sha256 = hashlib.sha256(content).hexdigest()
        if sha256 == info.get('sha256', ''):
            print(f'OK: {filepath} ({info.get("size", "?")} bytes)')
        else:
            print(f'FAIL: {filepath} hash mismatch')
            all_ok = False
    print()
    if all_ok:
        print('All files verified')
        return 0
    else:
        print('VERIFICATION FAILED')
        return 1

if __name__ == '__main__':
    sys.exit(main())
