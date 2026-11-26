import argparse
import csv
import json
import os
import random
import sys
import time
import uuid
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from lab.core import Store


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--repetitions', type=int, default=3)
    p.add_argument('--security-tests', type=int, default=100)
    p.add_argument('--integrity-tests', type=int, default=100)
    p.add_argument('--mode', choices=['local', 'http'], default='local')
    p.add_argument('--confirm-lab', action='store_true')
    a = p.parse_args()
    if not a.confirm_lab:
        p.error('Confirme laboratorio aislado con --confirm-lab')
    records = json.loads((ROOT/'data/processed/dataset.json').read_text())
    if min(a.repetitions,a.security_tests,a.integrity_tests)<1 or max(a.security_tests,a.integrity_tests)>len(records):
        p.error('Parámetros fuera de rango')
    out = ROOT/'data/results'/uuid.uuid4().hex
    out.mkdir(parents=True)
    rows, scenarios = [], []
    for rep in range(1,a.repetitions+1):
        rng = random.Random(2026+rep)
        access = rng.sample(records,a.security_tests)
        altered = rng.sample(records,a.integrity_tests)
        for arch in (['central','chain'] if rep%2 else ['chain','central']):
            store = Store(out/f'{arch}.sqlite', arch=='chain') if a.mode=='local' else None
            base = os.environ.get(f'{arch.upper()}_BASE_URL',f'http://127.0.0.1:8000/{arch}').rstrip('/')
            session = requests.Session()
            token = os.environ.get('LAB_TOKEN','local-demo')
            def http(method, endpoint, payload=None, authorized=True):
                r = session.request(method,base+'/'+endpoint+'/',json=payload,headers={'Authorization':'Bearer '+token} if authorized else {},timeout=30,allow_redirects=False)
                return r
            if store: store.reset()
            else: http('POST','reset').raise_for_status()
            for scenario, selected in [('registro',records),('consulta',records),('actualizacion',records),('acceso',access),('integridad',altered)]:
                if scenario=='integridad':
                    for rec in selected:
                        if store: store.tamper(rec['record_id'])
                        else:
                            r=http('POST','tamper/'+rec['record_id']); r.raise_for_status()
                            if r.json().get('alteration_applied') is not True: raise RuntimeError('Alteración no confirmada')
                start=time.perf_counter()
                for rec in selected:
                    rid=rec['record_id']; t=time.perf_counter_ns(); result='error'
                    if store:
                        if scenario=='registro': store.write(rec,create=True); result='ok'
                        elif scenario=='consulta': store.read(rid); result='ok'
                        elif scenario=='actualizacion': store.write({**rec,'status':'CERRADO'}); result='ok'
                        elif scenario=='acceso': result='no_evaluado'
                        else: result='detectada' if store.verify(rid) else 'no_detectada'
                    else:
                        if scenario=='registro': r=http('POST','records',rec)
                        elif scenario=='consulta': r=http('GET','record/'+rid)
                        elif scenario=='actualizacion': r=http('PATCH','record/'+rid,{'status':'CERRADO'})
                        elif scenario=='acceso': r=http('GET','record/'+rid,authorized=False)
                        else: r=http('GET','verify/'+rid)
                        if scenario=='acceso': result='bloqueado' if r.status_code in (401,403) else 'permitido' if r.ok else 'indeterminado'
                        elif scenario=='integridad': result=('detectada' if r.json()['tampering_detected'] else 'no_detectada') if r.status_code==200 and isinstance(r.json().get('tampering_detected'),bool) else 'indeterminado'
                        else: result='ok' if 200<=r.status_code<300 else 'error'
                    rows.append(dict(architecture=arch,repetition=rep,scenario=scenario,record_id=rid,duration_ms=(time.perf_counter_ns()-t)/1e6,result=result))
                    if result=='error': raise RuntimeError(f'Operación fallida: {scenario} {rid}')
                scenarios.append(dict(architecture=arch,repetition=rep,scenario=scenario,elapsed_seconds=time.perf_counter()-start))
            session.close()
    for name, values in [('operaciones',rows),('escenarios',scenarios)]:
        with (out/f'{name}.csv').open('w',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=list(values[0])); writer.writeheader(); writer.writerows(values)
    (out/'metadata.json').write_text(json.dumps({'mode':a.mode,'records':len(records),'repetitions':a.repetitions,'security_tests':a.security_tests,'integrity_tests':a.integrity_tests,'model':'local hash-chain emulator, not distributed blockchain'},indent=2))
    (ROOT/'data/results/latest.txt').write_text(out.name)
    print(out.name)

if __name__=='__main__': main()
