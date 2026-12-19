"""Control documental. Nunca sustituye la ejecución o revisión de pruebas."""
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def revisar(root):
    rows=json.loads((root/'ACEPTACION.json').read_text(encoding='utf-8'))
    if not isinstance(rows,list) or sorted(r['id'] for r in rows)!=[f'A{i:02}' for i in range(1,32)]:
        raise ValueError('Faltan criterios o hay duplicados')
    falta=[]
    for row in rows:
        p=(root/row.get('archivo','')).resolve()
        if (row.get('estado')!='verificado' or not all(str(row.get(k,'')).strip() for k in ('prueba','resultado','criterio'))
            or not p.is_relative_to(root.resolve()) or not p.is_file() or p.stat().st_size==0):
            falta.append(row['id'])
    return falta
if __name__=='__main__':
    faltan=revisar(ROOT)
    print('Falta evidencia documental: '+', '.join(faltan) if faltan else 'Registro completo. Revisa las pruebas y reproduce la entrega.')
    sys.exit(bool(faltan))
