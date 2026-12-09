import pandas as pd, numpy as np, statsmodels.formula.api as smf, json, warnings; warnings.filterwarnings('ignore')
P='data/processed/'; rng=np.random.default_rng(2026)
pan=pd.read_csv(P+'panel_estatal.csv',dtype={'cve_ent':str})
c=pd.read_csv(P+'controles_estatales.csv',dtype={'cve_ent':str})[['cve_ent','anio','ln_pib_pc','ln_pob']]
pan['anio_ctrl']=pan.anio_encig-1
pan=pan.merge(c.rename(columns={'anio':'anio_ctrl'}),on=['cve_ent','anio_ctrl'],how='left')
pan.to_csv(P+'panel_estatal.csv',index=False)
CT=' + ln_pib_pc + ln_pob'
def fe(f,d,boot=None):
    m=smf.ols(f+' + C(cve_ent) + C(anio_encig)',data=d).fit(cov_type='cluster',cov_kwds={'groups':d.cve_ent})
    out={k:(m.params[k],m.bse[k],m.pvalues[k]) for k in m.params.index if not k.startswith('C(') and k!='Intercept'}|{'N':int(m.nobs),'R2':m.rsquared}
    if boot:  # wild cluster bootstrap (Rademacher), restricted (null imposed)
        y=f.split('~')[0].strip(); rhs=f.split('~')[1]
        r0=smf.ols(f'{y} ~ {rhs.replace(boot,"0").replace("+ 0","")} + C(cve_ent) + C(anio_encig)'.replace('~  +','~'),data=d).fit()
        t0=m.params[boot]/m.bse[boot]; cl=d.cve_ent.values; u=np.unique(cl); ts=[]
        for _ in range(999):
            s=dict(zip(u,rng.choice([-1,1],len(u)))); dd=d.copy(); dd[y]=r0.fittedvalues+r0.resid*np.array([s[x] for x in cl])
            mb=smf.ols(f+' + C(cve_ent) + C(anio_encig)',data=dd).fit(cov_type='cluster',cov_kwds={'groups':dd.cve_ent})
            ts.append(mb.params[boot]/mb.bse[boot])
        out['wcb_p_'+boot]=float(np.mean(np.abs(ts)>=abs(t0)))
    return out
T2={y:fe(f'{y} ~ pct_muj_titulares + gob_mujer'+CT,pan,boot='pct_muj_titulares' if y=='brecha_hm' else None) for y in ['prev_total','prev_hombres','prev_mujeres','brecha_hm']}
d=pan.dropna(subset=['pct_muj_alto'])
T2b={y:fe(f'{y} ~ pct_muj_alto + pct_muj_social + gob_mujer'+CT,d) for y in ['prev_total','prev_hombres','prev_mujeres','brecha_hm']}
for k,v in T2.items(): print('T2',k,{a:[round(x,3) for x in b] if isinstance(b,tuple) else round(b,3) for a,b in v.items()})
for k,v in T2b.items(): print('T2b',k,{a:[round(x,3) for x in b] if isinstance(b,tuple) else round(b,3) for a,b in v.items()})
# ---- robustness for the gap
tit=pd.read_csv(P+'titulares_estatal.csv',dtype={'cve_ent':str})
rob={}
rob['main']=T2['brecha_hm']['pct_muj_titulares']
rob['no_controls']=fe('brecha_hm ~ pct_muj_titulares + gob_mujer',pan)['pct_muj_titulares']
rob['no_cdmx']=fe('brecha_hm ~ pct_muj_titulares + gob_mujer'+CT,pan[pan.cve_ent!='09'])['pct_muj_titulares']
cont=pan.drop(columns=['pct_muj_titulares']).merge(tit[['anio_edicion','cve_ent','pct_muj_titulares']].assign(anio_encig=lambda x:x.anio_edicion-1),on=['anio_encig','cve_ent'])
rob['contemporaneous']=fe('brecha_hm ~ pct_muj_titulares + gob_mujer'+CT,cont)['pct_muj_titulares']; rob['contemporaneous_N']=len(cont)
w=pan.copy(); w['lnratio']=np.log(w.prev_hombres/w.prev_mujeres)
rob['log_ratio']=fe('lnratio ~ pct_muj_titulares + gob_mujer'+CT,w)['pct_muj_titulares']
rob['wcb_p']=T2['brecha_hm']['wcb_p_pct_muj_titulares']
for k,v in rob.items(): print('ROB',k,v)
# ---- individual
e=pd.read_parquet(P+'encig_personas.parquet'); e=e[e.contacto].copy()
e['cve_ent']=e.CVE_ENT; e['anio_encig']=e.anio; e['victima']=e.victima.astype(int)*100; e['mujer']=(e.sexo=='Mujer').astype(int)
e=e.merge(pan[['anio_encig','cve_ent','pct_muj_titulares','pct_muj_alto','pct_muj_social','gob_mujer','ln_pib_pc','ln_pob']],on=['anio_encig','cve_ent'])
e['w']=e.w/e.groupby('anio_encig').w.transform('mean')
def ind(f,dd):
    m=smf.wls(f+CT+' + C(cve_ent) + C(anio_encig)',data=dd,weights=dd.w).fit(cov_type='cluster',cov_kwds={'groups':dd.cve_ent})
    return {k:(m.params[k],m.bse[k],m.pvalues[k]) for k in m.params.index if not k.startswith('C(') and k!='Intercept'}|{'N':int(m.nobs)}
T3={'all':ind('victima ~ mujer*pct_muj_titulares + gob_mujer',e),'port':ind('victima ~ mujer*pct_muj_alto + mujer*pct_muj_social + gob_mujer',e.dropna(subset=['pct_muj_alto']))}
for k,v in T3.items(): print('T3',k,{a:[round(x,3) for x in b] if isinstance(b,tuple) else b for a,b in v.items()})
J=json.load(open(P+'tablas.json')); J.update({'T2':T2,'T2b':T2b,'T3':T3,'rob':rob,'sanc':json.load(open(P+'sanciones_res.json'))})
json.dump(J,open(P+'tablas.json','w'),default=float,indent=1)
