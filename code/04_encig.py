import pandas as pd, glob, sys
from dbfread import DBF
R='data/raw/'
def load(y,t,cols):
    f=glob.glob(f'{R}encig{y}/*{t}*')[0]
    if f.endswith('.dbf'):
        df=pd.DataFrame(iter(DBF(f,encoding='latin1',char_decode_errors='ignore')))
    else:
        df=pd.read_csv(f,dtype=str,low_memory=False)
    df.columns=[c.upper() for c in df.columns]
    if 'CVE_ENT' not in df.columns and 'ENT' in df.columns: df['CVE_ENT']=df['ENT']
    keep=[c for c in cols if c in df.columns]
    return df[keep].astype(str).apply(lambda s:s.str.strip())
# channels to EXCLUDE (no contact with a public servant): bank/shops, internet, ATM/kiosk
EXCL={'2017':None,'2019':None,'2021':None,'2023':{'2','4','5'},'2025':None}
def run(y, show=False):
    p=load(y,'01_sec1',['ID_PER','ID_VIV','CVE_ENT','R_ELE','FAC_P18'])
    r=load(y,'02_res',['ID_VIV','N_REN','SEXO'])
    s7=load(y,'04_sec_7',['ID_PER','N_TRA','P7_3'])
    s8=load(y,'05_sec_8',['ID_PER','N_TRA','P8_4'])
    if show: print(y,'P7_3',s7.P7_3.value_counts().to_dict(),file=sys.stderr)
    p['R_ELE']=p.R_ELE.str.zfill(2); r['N_REN']=r.N_REN.str.zfill(2)
    p=p.merge(r,left_on=['ID_VIV','R_ELE'],right_on=['ID_VIV','N_REN'],how='left')
    p['w']=p.FAC_P18.astype(float); p['CVE_ENT']=p.CVE_ENT.str.zfill(2)
    ex=EXCL[y] or {'2','4','5'}
    s7['P7_3']=s7.P7_3.replace({'nan':'NA','':'NA','None':'NA'})
    contact=set(s7.loc[~s7.P7_3.isin(ex),'ID_PER'])
    vict=set(s8.loc[s8.P8_4.isin(['1','1.0']),'ID_PER'])
    p['contacto']=p.ID_PER.isin(contact); p['victima']=p.ID_PER.isin(vict)
    p['sexo']=p.SEXO.map({'1':'Hombre','2':'Mujer','1.0':'Hombre','2.0':'Mujer'})
    p['anio']=int(y)
    return p[['anio','ID_PER','CVE_ENT','sexo','w','contacto','victima']]
if __name__=='__main__':
    out=[]
    for y in ['2017','2019','2021','2023','2025']:
        d=run(y,show=True); out.append(d)
        c=d[d.contacto]
        print(y,'N',len(d),'sexo NA',d.sexo.isna().sum(),'contact',round(c.w.sum()),'victims',round(d.loc[d.victima,'w'].sum()),
              'prev',round(1e5*c.loc[c.victima,'w'].sum()/c.w.sum()),
              {s:round(1e5*g.loc[g.victima,'w'].sum()/g.w.sum()) for s,g in c.groupby('sexo')},file=sys.stderr)
    pd.concat(out).to_parquet('data/processed/encig_personas.parquet')
