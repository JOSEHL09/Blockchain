import argparse
import hashlib
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--records', type=int, default=5000)
    parser.add_argument('--seed', type=int, default=2026)
    parser.add_argument('--source', type=Path)
    args = parser.parse_args()
    if args.records < 1:
        parser.error('records debe ser positivo')
    rng = random.Random(args.seed)
    raw = json.loads(args.source.read_text()) if args.source else [
        {'record_id': f'REC-{i:07}', 'record_type': rng.choice(['POLIZA', 'SINIESTRO']),
         'amount_cents': rng.randint(10000, 5000000), 'status': 'ACTIVO'}
        for i in range(args.records)]
    records = {}
    for row in raw:
        try:
            item = {'record_id': str(row['record_id']).strip(),
                    'record_type': str(row['record_type']).strip().upper(),
                    'amount_cents': int(row['amount_cents']), 'status': str(row['status']).strip().upper()}
            if not item['record_id'] or item['amount_cents'] < 0 or item['record_type'] not in {'POLIZA','SINIESTRO'} or item['status'] not in {'ACTIVO','CERRADO'}:
                continue
            records.setdefault(item['record_id'], item)
        except (KeyError, ValueError, TypeError):
            continue
    out = ROOT / 'data' / 'processed'
    out.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(list(records.values()), indent=2).encode()
    (out / 'dataset.json').write_bytes(payload)
    report = {'input': len(raw), 'accepted': len(records), 'rejected': len(raw)-len(records), 'sha256': hashlib.sha256(payload).hexdigest(), 'source': 'imported' if args.source else 'synthetic'}
    (out / 'quality.json').write_text(json.dumps(report, indent=2))
    print(json.dumps(report, indent=2))
    if len(records) != args.records:
        raise SystemExit('Cantidad válida distinta de la solicitada')


if __name__ == '__main__':
    main()
