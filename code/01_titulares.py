import pandas as pd, glob, re, unicodedata, sys
R='data/raw/'
def rd(p):
    for enc in ('utf-8-sig','latin1'):
        try: return pd.read_csv(p, dtype=str, encoding=enc)
        except UnicodeDecodeError: pass
def norm(s):
    s=unicodedata.normalize('NFKD',str(s)).encode('ascii','ignore').decode().upper()
    return re.sub(r'\s+',' ',s).strip()
# --- institution level 2020-2025 editions
spec={2020:('INEGI_cngspspe_2020_recursos_humanos*','m1s1p2_','entidad_a','sexo_c'),
      2021:('INEGI_cnge_2021_rec_huma*','m1s1p3_','entidad_a','sexo_e'),
      2022:('INEGI_cnge_2022_rec_huma*','m1s1p7_',None,None),
      2023:('INEGI_cnge_2023_rec_huma*','m1s1p2_',None,None),
      2024:('INEGI_cnge_2024_rec_huma*','m1s1p3_',None,None),
      2025:('INEGI_cnge_2025_rec_huma*','m1s1p6_','cve_ent','sexo_i')}
rows=[]
for ed,(d,pref,ent,sx) in spec.items():
    f=glob.glob(f'{R}{d}/conjunto_de_datos/{pref}*.csv')[0]
    df=rd(f); df.columns=[c.lower() for c in df.columns]
    ent = ent or next(c for c in df.columns if c in('cve_ent','entidad_a','entidad'))
    sx = sx or next(c for c in df.columns if c.startswith('sexo'))
    print(ed, f.split('/')[-1], len(df), ent, sx, df[sx].value_counts().to_dict(), file=sys.stderr)
    out=pd.DataFrame({'anio_edicion':ed,'anio_referencia':ed-1,
        'cve_ent':df[ent].astype(int).map('{:02d}'.format),'numeral':df['numeral'],
        'institucion':df['nombre1'].map(norm),'sexo_cod':df[sx]})
    for c in ['formades_c','formdesi_a','formdesi_i','partpoli_b','gruparla_c']:
        if c in df.columns: out['forma_designacion' if c.startswith('form') else 'partido_cod']=df[c]
    rows.append(out)
t=pd.concat(rows,ignore_index=True)
t['sexo']=t['sexo_cod'].map({'1':'Hombre','2':'Mujer'}).fillna('Sin titular/NE')
t.to_csv('data/processed/titulares_institucion_raw.csv',index=False)
print(t.groupby('anio_edicion').sexo.value_counts().unstack(), file=sys.stderr)
