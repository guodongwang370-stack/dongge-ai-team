#!/usr/bin/env python3
"""Read-only structural validation; does not certify rendered visuals or audio."""
import json, math, sys
from pathlib import Path

TYPES = {'chapter_badge', 'semantic_card', 'list_item', 'stamp', 'number_compare', 'chapter_slate', 'formula_hint'}

def finite(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)

def validate(data):
    errors = []
    if not isinstance(data, dict):
        return ['root must be an object']
    duration = data.get('duration')
    if not finite(duration) or duration <= 0:
        return ['duration must be a positive finite number']
    size = data.get('size')
    if not isinstance(size, list) or len(size) != 2 or not all(finite(v) and v > 0 for v in size):
        errors.append('size must contain two positive numbers')
    policy = data.get('subtitle_style', {})
    if not isinstance(policy, dict):
        errors.append('subtitle_style must be an object')
    elif not data.get('explicit_subtitle_override'):
        if policy.get('background') != '#FFD84D' or policy.get('foreground') != '#111111' or policy.get('opacity') != 1:
            errors.append('default subtitles must use opaque #FFD84D background and #111111 text')
    ids = set()
    for group in ('events', 'captions'):
        rows = data.get(group)
        if not isinstance(rows, list):
            errors.append(f'{group} must be an array')
            continue
        for i, row in enumerate(rows):
            label = f'{group}[{i}]'
            if not isinstance(row, dict):
                errors.append(label + ' must be an object')
                continue
            identity = row.get('id')
            if not isinstance(identity, str) or not identity or identity in ids:
                errors.append(label + ' needs a unique string id')
            else:
                ids.add(identity)
            start, end = row.get('start'), row.get('end')
            if not all(finite(v) for v in (start, end)) or not 0 <= start < end <= duration:
                errors.append(label + ' invalid time bounds')
                continue
            if group == 'events':
                if row.get('type') not in TYPES:
                    errors.append(label + ' unknown event type')
                anchor = row.get('anchor')
                if not isinstance(anchor, dict) or not isinstance(anchor.get('text'), str) or not anchor.get('text') or not finite(anchor.get('time')) or not start <= anchor['time'] < end:
                    errors.append(label + ' needs a speech anchor within its interval')
                entry, exit_ = row.get('entry_seconds', 0), row.get('exit_seconds', 0)
                if not all(finite(v) and v >= 0 for v in (entry, exit_)) or entry + exit_ > end - start:
                    errors.append(label + ' invalid animation duration')
            else:
                if not isinstance(row.get('zh'), str) or not row.get('zh'):
                    errors.append(label + ' needs Chinese text')
                if data.get('bilingual', True) and (not isinstance(row.get('en'), str) or not row.get('en')):
                    errors.append(label + ' needs English text')
    rows = data.get('captions', [])
    if isinstance(rows, list):
        valid = [r for r in rows if isinstance(r, dict) and finite(r.get('start')) and finite(r.get('end'))]
        valid.sort(key=lambda r: r['start'])
        for a, b in zip(valid, valid[1:]):
            if a['end'] > b['start']:
                errors.append('caption intervals overlap')
    return errors

if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit('Usage: python3 validate_timeline.py timeline.json')
    try:
        result = validate(json.loads(Path(sys.argv[1]).read_text()))
    except (OSError, ValueError) as e:
        sys.exit(str(e))
    if result:
        print('\n'.join(result))
        sys.exit(1)
    print('Structure and timing passed. Rendered visuals, font fit, audio and reference matching still require review.')
