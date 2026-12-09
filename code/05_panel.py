import pandas as pd, numpy as np, glob, sys
P='data/processed/'; R='data/raw/'
# ---- 1. titulares, state level, editions 2017-2019 (no names; institul/pertitul)
rows=[]
for ed,pat in [(2017,'INEGI_cngspspe_2017_Estructura_rechuma*_csv/**/institul.csv'),
               (2018,'INEGI_cngspspe_2018_estructura_rechuma*_csv/**/institul_cngspspe2018.csv'),
               (2019,'INEGI_cngspspe_2019_estructura_rechuma*_csv/**/pertitul_cngspspe2019.csv')]:
    f=glob.glob(R+pat,recursive=True)[0]; d=pd.read_csv(f,dtype=str,encoding='utf-8-sig')
    d['cve_ent']=d.entidad.str.zfill(2)
    g=d.groupby('cve_ent').nsexo_ns.agg(tit_h=lambda s:(s=='1').sum(),tit_m=lambda s:(s=='2').sum()).reset_index()
    g['anio_edicion']=ed; rows.append(g)
old=pd.concat(rows)
# ---- 2. titulares institution level 2020-2025
t=pd.read_csv(P+'titulares_institucion.csv',dtype=str); t['anio_edicion']=t.anio_edicion.astype(int)
v=t[(t.numeral!='0')&t.sexo.isin(['Hombre','Mujer'])].copy(); v['m']=v.sexo.eq('Mujer')
new=v.groupby(['anio_edicion','cve_ent']).agg(tit_h=('m',lambda s:(~s).sum()),tit_m=('m','sum')).reset_index()
alto={'Seguridad y justicia','Finanzas y administración','Obra pública e infraestructura'}
v['grupo']=np.where(v.cartera.isin(alto),'alto',np.where(v.cartera.eq('Social y género'),'social','otras'))
pg=v.groupby(['anio_edicion','cve_ent','grupo']).m.agg(['sum','size']).unstack('grupo')
pg.columns=[f'{a}_{b}' for a,b in pg.columns]; pg=pg.reset_index()
for g in ['alto','social','otras']: pg[f'pct_muj_{g}']=100*pg[f'sum_{g}']/pg[f'size_{g}']
# concentration: women's share of all titulares located in high-risk portfolios vs men's
gov=t[t.numeral=='0'][['anio_edicion','cve_ent','sexo']].rename(columns={'sexo':'gob_sexo'})
tit=pd.concat([old,new]); tit['pct_muj_titulares']=100*tit.tit_m/(tit.tit_m+tit.tit_h)
tit=tit.merge(pg[['anio_edicion','cve_ent','pct_muj_alto','pct_muj_social','pct_muj_otras','size_alto','sum_alto']],how='left',on=['anio_edicion','cve_ent'])
tit=tit.merge(gov,how='left',on=['anio_edicion','cve_ent'])
# governors for 2017-2019 editions (situation at close of reference year) — public record
known={(2017,'26'):'Mujer',(2018,'26'):'Mujer',(2019,'26'):'Mujer',(2019,'09'):'Mujer'}
m=tit.anio_edicion<2020
tit.loc[m,'gob_sexo']=[known.get((a,c),'Hombre') for a,c in zip(tit.loc[m,'anio_edicion'],tit.loc[m,'cve_ent'])]
tit['gob_mujer']=tit.gob_sexo.eq('Mujer').astype(int)
tit['anio_referencia']=tit.anio_edicion-1
tit.to_csv(P+'titulares_estatal.csv',index=False)
print(tit.groupby('anio_edicion')[['pct_muj_titulares','pct_muj_alto','pct_muj_social','gob_mujer']].agg(['mean']).round(1),file=sys.stderr)
# ---- 3. ENCIG state x year x sex prevalence
e=pd.read_parquet(P+'encig_personas.parquet')
def prev(d):
    c=d[d.contacto]; return pd.Series({'contacto_pob':c.w.sum(),'victimas':d.loc[d.victima,'w'].sum(),
        'n_contacto':len(c)})
s=e.groupby(['anio','CVE_ENT','sexo']).apply(prev).reset_index()
tot=e.groupby(['anio','CVE_ENT']).apply(prev).reset_index().assign(sexo='Total')
s=pd.concat([s,tot]); s['prevalencia']=1e5*s.victimas/s.contacto_pob
s=s.rename(columns={'CVE_ENT':'cve_ent','anio':'anio_encig'})
s.to_csv(P+'encig_estatal.csv',index=False)
w=s.pivot_table(index=['anio_encig','cve_ent'],columns='sexo',values='prevalencia').reset_index()
w.columns=['anio_encig','cve_ent','prev_hombres','prev_mujeres','prev_total']
w['brecha_hm']=w.prev_hombres-w.prev_mujeres
# ---- 4. panel: ENCIG t  <->  census edition t (situation at close of t-1)
pan=w.merge(tit.rename(columns={'anio_edicion':'anio_encig'}),on=['anio_encig','cve_ent'],how='left')
pan.to_csv(P+'panel_estatal.csv',index=False)
print(pan.shape, pan.isna().sum()[pan.isna().sum()>0].to_dict(),file=sys.stderr)
