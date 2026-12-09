import pandas as pd, numpy as np, statsmodels.formula.api as smf, json, warnings; warnings.filterwarnings('ignore')
P='data/processed/'
t=pd.read_csv(P+'titulares_institucion.csv',dtype=str)
v=t[(t.numeral!='0')&t.sexo.isin(['Hombre','Mujer'])].copy(); v['m']=v.sexo.eq('Mujer')*100
T1=v.pivot_table(index='cartera',columns='anio_referencia',values='m',aggfunc='mean').round(1)
T1['N (2024)']=v[v.anio_referencia=='2024'].groupby('cartera').size()
tot=v.groupby('anio_referencia').m.mean().round(1); T1.loc['All portfolios']=list(tot)+[int((v.anio_referencia=='2024').sum())]
order=['Obra pública e infraestructura','Gobierno y jurídico','Finanzas y administración','Educación y ciencia','Otras','Seguridad y justicia','Economía y trabajo','Salud y seguridad social','Cultura y deporte','Control y transparencia','Social y género','All portfolios']
T1=T1.loc[order]
pan=pd.read_csv(P+'panel_estatal.csv',dtype={'cve_ent':str})
def fe(f,d):
    m=smf.ols(f+' + C(cve_ent) + C(anio_encig)',data=d).fit(cov_type='cluster',cov_kwds={'groups':d.cve_ent})
    return {k:(m.params[k],m.bse[k],m.pvalues[k]) for k in m.params.index if not k.startswith('C(') and k!='Intercept'}|{'N':int(m.nobs),'R2':m.rsquared}
T2={y:fe(f'{y} ~ pct_muj_titulares + gob_mujer',pan) for y in ['prev_total','prev_mujeres','prev_hombres','brecha_hm']}
d=pan.dropna(subset=['pct_muj_alto'])
T2b={y:fe(f'{y} ~ pct_muj_alto + pct_muj_social + gob_mujer',d) for y in ['prev_total','prev_mujeres','prev_hombres','brecha_hm']}
e=pd.read_parquet(P+'encig_personas.parquet'); e=e[e.contacto].copy()
e['cve_ent']=e.CVE_ENT; e['anio_encig']=e.anio; e['victima']=e.victima.astype(int)*100; e['mujer']=(e.sexo=='Mujer').astype(int)
e=e.merge(pan[['anio_encig','cve_ent','pct_muj_titulares','pct_muj_alto','pct_muj_social','gob_mujer']],on=['anio_encig','cve_ent'])
e['w']=e.w/e.groupby('anio_encig').w.transform('mean')
def ind(f,dd):
    m=smf.wls(f+' + C(cve_ent) + C(anio_encig)',data=dd,weights=dd.w).fit(cov_type='cluster',cov_kwds={'groups':dd.cve_ent})
    return {k:(m.params[k],m.bse[k],m.pvalues[k]) for k in m.params.index if not k.startswith('C(') and k!='Intercept'}|{'N':int(m.nobs)}
T3={'all':ind('victima ~ mujer*pct_muj_titulares + gob_mujer',e),'port':ind('victima ~ mujer*pct_muj_alto + mujer*pct_muj_social + gob_mujer',e.dropna(subset=['pct_muj_alto']))}
# descriptives
desc=pan.groupby('anio_encig')[['prev_total','prev_hombres','prev_mujeres','pct_muj_titulares','pct_muj_alto','pct_muj_social','gob_mujer']].mean().round(1)
desc['n_resp']=e.groupby('anio_encig').size()
json.dump({'T1':T1.reset_index().to_dict('split'),'T2':T2,'T2b':T2b,'T3':T3,'desc':desc.reset_index().to_dict('split')},open(P+'tablas.json','w'),default=float,indent=1)
print(T1); print(desc)
