import argparse
import json
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[1]


def main():
    p=argparse.ArgumentParser(); p.add_argument('--experiment'); a=p.parse_args()
    base=ROOT/'data/results'; ident=a.experiment or (base/'latest.txt').read_text().strip()
    source=base/ident; out=ROOT/'reports'/ident; out.mkdir(parents=True,exist_ok=True)
    ops=pd.read_csv(source/'operaciones.csv'); times=pd.read_csv(source/'escenarios.csv'); meta=json.loads((source/'metadata.json').read_text())
    rows=[]
    for (arch,rep), g in ops.groupby(['architecture','repetition']):
        f=g[g.scenario.isin(['registro','consulta','actualizacion'])]; ok=f[f.result=='ok']; access=g[g.scenario=='acceso']; integrity=g[g.scenario=='integridad']; t=times[(times.architecture==arch)&(times.repetition==rep)&times.scenario.isin(f.scenario.unique())].elapsed_seconds.sum()
        rows.append({'architecture':arch,'repetition':rep,'latency_ms':ok.duration_ms.mean(),'p95_ms':ok.duration_ms.quantile(.95),'TPS':len(ok)/t,'blocked_pct':None if access.result.eq('no_evaluado').all() else 100*access.result.eq('bloqueado').mean(),'detected_pct':100*integrity.result.eq('detectada').mean()})
    runs=pd.DataFrame(rows); runs['blocked_pct']=pd.to_numeric(runs['blocked_pct']); summary=runs.groupby('architecture').mean(numeric_only=True).drop(columns='repetition'); comparison=summary.T; comparison['difference']=comparison['chain']-comparison['central']; comparison['unit']=['ms','ms','TPS','pp','pp']
    with pd.ExcelWriter(out/'reporte.xlsx',engine='openpyxl') as w:
        summary.to_excel(w,sheet_name='Resumen'); comparison.to_excel(w,sheet_name='Comparacion'); runs.to_excel(w,sheet_name='Repeticiones',index=False); ops.to_excel(w,sheet_name='Operaciones',index=False); times.to_excel(w,sheet_name='Escenarios',index=False); pd.DataFrame(list(meta.items()),columns=['Parametro','Valor']).to_excel(w,sheet_name='Configuracion',index=False)
        for ws in w.book.worksheets: ws.freeze_panes='B2'; ws.auto_filter.ref=ws.dimensions
    summary.to_csv(out/'resumen.csv')
    for metric in summary.columns:
        if summary[metric].isna().all(): continue
        ax=summary[metric].plot.bar(rot=0,title=f'{metric} — emulador local'); ax.set_ylabel(metric); ax.figure.tight_layout(); ax.figure.savefig(out/f'{metric}.png',dpi=150); plt.close(ax.figure)
    print(summary.to_string()); print(out)

if __name__=='__main__': main()
