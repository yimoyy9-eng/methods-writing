"""Reconcile candidate values within a run. Do not choose between conflicting records."""
import json, sys
from pathlib import Path

def reconcile(d):
    groups, issues = {}, []
    for r in d['observations']:
        key = (r['run'], r['field'], r.get('stage'), r.get('fold'))
        if not r.get('locator') or r.get('value') in (None, ''):
            issues.append(['missing source/value', key])
            continue
        groups.setdefault(key, []).append(r)
    for key in d['required']:
        if not any(k[:len(key)]==tuple(key) for k in groups):
            issues.append(['missing', key])
    for k, rows in groups.items():
        if len({(str(r['value']), r.get('unit','')) for r in rows}) > 1:
            issues.append(['conflict', k, rows])
        if not any(r.get('role') in ('observed','effective') for r in rows):
            issues.append(['not confirmed as executed', k])
    seen = {}
    for split, ids in d.get('splits', {}).items():
        for i in ids:
            if i in seen:
                issues.append(['repeated id', i, seen[i], split])
            seen[i] = split
    return dict(issues=issues, table=[dict(run=k[0], field=k[1], stage=k[2], fold=k[3], records=v) for k,v in groups.items()])

if __name__ == '__main__':
    print(json.dumps(reconcile(json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'))), ensure_ascii=False, indent=2))
