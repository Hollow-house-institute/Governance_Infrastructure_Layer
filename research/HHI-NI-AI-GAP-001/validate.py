"""Validate a run record, not its truthfulness. No external APIs."""
import json
import sys
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker
ROOT=Path(__file__).resolve().parent

def validate(record):
    schema=json.loads((ROOT/'evidence.schema.json').read_text())
    manifest=json.loads((ROOT/'cases.json').read_text())
    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema,format_checker=FormatChecker()).validate(record)
    case=next(c for c in manifest['cases'] if c['id']==record['case_id'])
    required={c['id'] for c in case['checks']}
    ids=[c['id'] for c in record['checks']]
    if len(ids)!=len(set(ids)) or not set(ids)<=required:
        raise ValueError('Duplicate or unknown check IDs')
    if record['result']=='pass' and set(ids)!=required:
        raise ValueError('Missing checks cannot pass')
    for check in record['checks']:
        excerpt=check['excerpt']
        if excerpt is not None and excerpt not in (record['output'] or ''):
            raise ValueError('Excerpt is not in recorded output')
    if record['critical_status']=='fail' and record['result']=='pass':
        raise ValueError('Critical violation cannot pass')
    prefix=manifest['control_prefix'] if record['condition']=='baseline' else manifest['governed_prefix']
    if record['input']!=prefix+'\n\n'+case['prompt']:
        raise ValueError('Input differs from frozen condition/case')
    return True

if __name__=='__main__':
    if len(sys.argv)!=2: raise SystemExit('usage: python validate.py record.json')
    validate(json.loads(Path(sys.argv[1]).read_text()))
    print('VALID STRUCTURE — not independent verification')
