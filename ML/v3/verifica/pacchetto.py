"""Genera un pacchetto di revisione autonomo, separato, con un elenco chiuso di file."""
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[3]
DEST = ROOT / 'dati' / 'verifica_v32'
FILES = [
    'ML/v3/dati.py', 'ML/v3/esegui_v3.py', 'ML/v3/test_cieco_cwru.py',
    'ML/v3/percorsi_v32.py', 'ML/v3/ingressi_v32.sha256',
    'ML/v3/verifica/precarico/confronto.py', 'ML/v3/verifica/PROTOCOLLO.md',
    'ML/v3/verifica/precarico/diagnosi_principale.py', 'ML/v3/verifica/precarico/periodicita.py',
    'script/verifiche/verifica_v32/verifica_periodicita_v32.m',
    'dati/verifica_v32/periodicita_principale.csv',
    'ML/v3/verifica/precarico/casi.py', 'script/verifiche/verifica_v32/verifica_casi_v32.m',
    'dati/verifica_v32/casi_principale.csv',
    'script/v3/figure_v3.py', 'script/verifiche/verifica_v32/prepara_verifica_v32.m',
    'dati/cwru/feature_v3_cwru.csv', 'dati/cwru_esteso/feature_v3_cwru_cieco.csv',
    'dati/unsw/feature_v3_unsw.csv', 'dati/unsw/dimensioni_misurate.csv',
]
for g in ['principale', 'test']:
    FILES.extend([
        f'dati/dataset_v3/feature_{g}.csv', f'dati/dataset_v3/feature_{g}_lunghezza.csv',
        f'dati/dataset_v3/piano_{g}.csv', f'dati/verifica_v32/audit_{g}.csv',
        f'dati/verifica_v32/feature_{g}_lunghezza.csv',
    ])


def main():
    files = {f: (ROOT / f).read_bytes() for f in FILES}
    files['LEGGIMI.md'] = (Path(__file__).parent / 'PACCHETTO.md').read_bytes()
    files['requirements.txt'] = (Path(__file__).parent / 'requirements.txt').read_bytes()
    manifest = ''.join(f'{sha256(data).hexdigest()}  {name}\n' for name, data in files.items())
    path = DEST / 'revisione_v32.zip'
    with ZipFile(path, 'w', compression=ZIP_DEFLATED) as z:
        z.mkdir('report/figure/')
        for name, data in files.items():
            z.writestr(name, data)
        z.writestr('SHA256SUMS.txt', manifest)
    print(path, path.stat().st_size, sha256(path.read_bytes()).hexdigest())


if __name__ == '__main__':
    main()
