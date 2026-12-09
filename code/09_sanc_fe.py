import pandas as pd, json
from linearmodels.iv.absorbing import AbsorbingLS
P='data/processed/'
m=pd.read_csv(P+'sanciones_institucion.csv',dtype={'cve_ent':str})
d=m[m.groupby('inst_id').inst_id.transform('size')>1].copy()
res=json.load(open(P+'sanciones_res.json'))
for y in ['algun_sancionado','ln_sanc']:
    ab=pd.DataFrame({'inst':d.inst_id.astype('category'),'se':d.se.astype('category')})
    r=AbsorbingLS(d[y],d[['mujer_tit']].assign(const=1.0),absorb=ab).fit(cov_type='clustered',clusters=d.cve_ent.astype('category').cat.codes)
    res[f'{y}|institucion']=(float(r.params['mujer_tit']),float(r.std_errors['mujer_tit']),float(r.pvalues['mujer_tit']),int(r.nobs))
    print(y,[round(v,3) for v in res[f'{y}|institucion']])
json.dump(res,open(P+'sanciones_res.json','w'))
# ---- add staff size and women's share of staff
import glob, numpy as np, statsmodels.formula.api as smf, warnings; warnings.filterwarnings('ignore')
R='data/raw/'; rows=[]
for ed,t in {2021:'m1s1p4',2022:'m1s1p8',2023:'m1s1p3',2024:'m1s1p5',2025:'m1s1p8'}.items():
    f=glob.glob(f'{R}INEGI_cnge_{ed}_rec_huma*_csv/conjunto_de_datos/{t}_*.csv')[0]
    x=pd.read_csv(f,dtype=str,encoding='utf-8-sig'); ent='cve_ent' if 'cve_ent' in x.columns else 'entidad_a'
    rows.append(pd.DataFrame({'anio_edicion':ed,'cve_ent':x[ent].astype(int).map('{:02d}'.format),'numeral':x.numeral.astype(str),
        'personal':pd.to_numeric(x.sexostt,errors='coerce'),'personal_m':pd.to_numeric(x.sexos2,errors='coerce')}))
st=pd.concat(rows); m['numeral']=m.numeral.astype(str)
m2=m.merge(st,on=['anio_edicion','cve_ent','numeral'],how='left')
m2['ln_personal']=np.log1p(m2.personal); m2['pct_personal_m']=100*m2.personal_m/m2.personal
m2.to_csv(P+'sanciones_institucion.csv',index=False)
d2=m2.dropna(subset=['ln_personal'])
print('staff matched',len(d2),'of',len(m2))
for y in ['algun_sancionado','ln_sanc']:
    r=smf.ols(f'{y} ~ mujer_tit + ln_personal + C(se) + C(cartera)',data=d2).fit(cov_type='cluster',cov_kwds={'groups':d2.cve_ent})
    res[f'{y}|estado_año_tam']=(r.params['mujer_tit'],r.bse['mujer_tit'],r.pvalues['mujer_tit'],int(r.nobs))
    print(y,'con tamaño',[round(v,3) for v in res[f'{y}|estado_año_tam']])
json.dump(res,open(P+'sanciones_res.json','w'),default=float)
