import pandas as pd, numpy as np, glob, re, unicodedata, sys, statsmodels.formula.api as smf, warnings; warnings.filterwarnings('ignore')
R='data/raw/'; P='data/processed/'
spec={2021:'m1s7p15',2022:'m1s7p15',2023:'m1s5p17',2024:'m1s5p23',2025:'m1s5p23'}
out=[]
for ed,t in spec.items():
    d=glob.glob(f'{R}INEGI_cnge_{ed}_ctrl*_csv')[0]; f=glob.glob(f'{d}/conjunto_de_datos/{t}_*.csv')[0]
    x=pd.read_csv(f,dtype=str,encoding='utf-8-sig'); x.columns=[c.lower() for c in x.columns]
    tot=[c for c in x.columns if c.endswith('tt')][0]
    ent='cve_ent' if 'cve_ent' in x.columns else 'entidad_a'
    o=pd.DataFrame({'anio_edicion':ed,'cve_ent':x[ent].astype(int).map('{:02d}'.format),'numeral':x.numeral,
       'sancionados':pd.to_numeric(x[tot],errors='coerce')})
    print(ed,t,tot,len(o),'NA',o.sancionados.isna().sum(),'sum',o.sancionados.sum(),file=sys.stderr)
    out.append(o)
s=pd.concat(out)
ti=pd.read_csv(P+'titulares_institucion.csv',dtype=str); ti['anio_edicion']=ti.anio_edicion.astype(int)
m=s.merge(ti,on=['anio_edicion','cve_ent','numeral'],how='inner')
m=m[(m.numeral!='0')&m.sexo.isin(['Hombre','Mujer'])&m.sancionados.notna()].copy()
nm=lambda z: re.sub(r'[^A-Z ]','',unicodedata.normalize('NFKD',str(z)).encode('ascii','ignore').decode().upper()).strip()
m['inst_id']=m.cve_ent+'|'+m.institucion.map(nm)
m['mujer_tit']=(m.sexo=='Mujer').astype(int); m['algun_sancionado']=(m.sancionados>0).astype(int)*100
m['ln_sanc']=np.log1p(m.sancionados); m['se']=m.cve_ent+'_'+m.anio_edicion.astype(str)
m.to_csv(P+'sanciones_institucion.csv',index=False)
print('N',len(m),'inst',m.inst_id.nunique(),'switchers',(m.groupby('inst_id').mujer_tit.nunique()>1).sum(),file=sys.stderr)
print(m.groupby('mujer_tit')[['algun_sancionado','sancionados']].mean().round(2),file=sys.stderr)
res={}
for y in ['algun_sancionado','ln_sanc']:
    for lab,f in [('estado_año','C(se) + C(cartera)'),('institucion','C(se) + C(inst_id)')]:
        d=m if lab=='estado_año' else m[m.groupby('inst_id').inst_id.transform('size')>1]
        r=smf.ols(f'{y} ~ mujer_tit + {f}',data=d).fit(cov_type='cluster',cov_kwds={'groups':d.cve_ent})
        res[f'{y}|{lab}']=(r.params['mujer_tit'],r.bse['mujer_tit'],r.pvalues['mujer_tit'],int(r.nobs))
        print(y,lab,[round(v,3) for v in res[f'{y}|{lab}']],file=sys.stderr)
import json; json.dump(res,open(P+'sanciones_res.json','w'))
