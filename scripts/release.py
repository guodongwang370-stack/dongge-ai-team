#!/usr/bin/env python3
"""Validate and package this repository. Does not execute employee code or use network."""
import argparse, ast, hashlib, json, re, zipfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]

def files():
    return sorted(p for p in ROOT.rglob('*') if p.is_file()
                  and not any(x in {'.git', '__pycache__', '.venv', 'dist'} for x in p.relative_to(ROOT).parts)
                  and p.name != '.DS_Store')

def check():
    catalog = json.loads((ROOT/'catalog.json').read_text())
    assert len(catalog) == 27
    assert sum(r['status'] == '正式岗位' for r in catalog) == 18
    assert sum(r['status'] == '历史备选' for r in catalog) == 9
    for r in catalog:
        assert (ROOT/r['path']/'PUBLIC-README.md').is_file(), r['path']
        for e in r['entrypoints']:
            assert (ROOT/e).is_file(), e
    counts = {'roles': len(catalog), 'python': 0, 'json': 0, 'files': 0}
    for p in files():
        text = p.read_text(encoding='utf-8')
        counts['files'] += 1
        if p.suffix == '.py':
            ast.parse(text, filename=str(p)); counts['python'] += 1
        elif p.suffix == '.json':
            json.loads(text); counts['json'] += 1
        assert not re.search(r'(?:sk-[A-Za-z0-9]{20,}|gh[pousr]_[A-Za-z0-9]{20,}|AKIA[A-Z0-9]{16})', text), str(p)
        assert not re.search(r'https?://[^\s/]*\.feishu\.cn/(?:wiki|docx|drive)/[A-Za-z0-9]+', text), str(p)
        assert not re.search(r'/Users/(?!YOUR_NAME(?:/|\b))[A-Za-z0-9_-]+/', text), str(p)
    manifest = json.loads((ROOT/'manifest.json').read_text())
    current = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
               for p in files() if p.name != 'manifest.json'}
    assert manifest == current, 'Manifest mismatch: regenerate after changes'
    print(json.dumps(counts, ensure_ascii=False))
    return catalog

def package(output):
    catalog = check()
    output = output.resolve()
    assert output != ROOT and ROOT not in output.parents, 'Output must be outside the repository'
    plans = [('dongge-ai-team-v1.0.0.zip', files(), '')]
    common = [ROOT/'LICENSE', ROOT/'THIRD_PARTY_NOTICES.md', ROOT/'docs/QUICKSTART.md']
    for index, r in enumerate(catalog, 1):
        base = ROOT/r['path']
        selection = sorted(p for p in base.rglob('*') if p.is_file())
        plans.append((f'{index:02d}-{r["name"]}.zip', selection+common, r['path']))
    targets = [output/name for name, _, _ in plans] + [output/'SHA256SUMS.txt']
    assert not any(p.exists() for p in targets), 'Refusing to overwrite release assets'
    output.mkdir(parents=True, exist_ok=True)
    sums = []
    for name, selected, role_path in plans:
        target = output/name
        with zipfile.ZipFile(target, 'x', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
            for p in selected:
                arcname = str(p.relative_to(ROOT))
                if role_path:
                    if p in common:
                        arcname = Path(role_path).name+'/PUBLIC-RELEASE/'+p.name
                    else:
                        arcname = Path(role_path).name+'/'+str(p.relative_to(ROOT/role_path))
                z.write(p, arcname)
        with zipfile.ZipFile(target) as z:
            assert z.testzip() is None, name
        sums.append(hashlib.sha256(target.read_bytes()).hexdigest()+'  '+name)
    (output/'SHA256SUMS.txt').write_text('\n'.join(sums)+'\n')
    print(f'Created {len(plans)} archives in {output}')

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('command', choices=['check', 'package'])
    parser.add_argument('--output', type=Path, default=ROOT.parent/'dist')
    args = parser.parse_args()
    if args.command == 'check': check()
    else: package(args.output)
