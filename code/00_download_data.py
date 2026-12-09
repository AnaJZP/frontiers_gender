"""Download the public INEGI and CONAPO files used in the article and unzip them
into data/raw/ with the folder names the other scripts expect.

INEGI's site may block scripted downloads; in that case download the files listed in
data/raw/download_list.txt with a browser, save them in data/raw/ with the names this
script would give them, and run it again to unzip.
"""
import os, re, zipfile, urllib.request
RAW = 'data/raw'
def local_name(url):
    if 'conapo' in url: return os.path.basename(url)
    prog, year = re.search(r'programas/([^/]+)/(\d{4})/', url).groups()
    base = os.path.basename(url).replace('conjunto_de_datos_', '')
    return f'INEGI_{prog}_{year}_{base}' if prog != 'pibent' else f'INEGI_{base}'
for url in open(f'{RAW}/download_list.txt').read().split():
    dest = os.path.join(RAW, local_name(url))
    if not os.path.exists(dest):
        try: urllib.request.urlretrieve(url, dest); print('downloaded', dest)
        except Exception as e: print('FAILED', url, e); continue
    if dest.endswith('.zip'):
        m = re.match(r'INEGI_encig_(\d{4})_.*base_datos', os.path.basename(dest), re.I)
        out = os.path.join(RAW, f'encig{m.group(1)}') if m else dest[:-4]
        if 'ConDem' in dest: out = RAW
        if not os.path.exists(out) or out == RAW:
            with zipfile.ZipFile(dest) as z: z.extractall(out)
            print('unzipped', out)
