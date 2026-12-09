import pandas as pd
t=pd.read_csv('data/processed/titulares_institucion_raw.csv',dtype=str)
f=pd.read_csv('data/processed/funciones_institucion.csv',dtype=str)
m=t.merge(f,on=['anio_edicion','cve_ent','numeral'],how='left',indicator=True)
m.loc[m.numeral=='0','cartera']='Gobernador(a)'
print(m.groupby('anio_edicion')._merge.value_counts().unstack())
# name check on matched
ok=m[m._merge=='both']
import unicodedata,re
nn=lambda s: re.sub(r'[^A-Z]','',unicodedata.normalize('NFKD',str(s)).encode('ascii','ignore').decode().upper())[:25]
print('name agreement among matched:', (ok.institucion.map(nn)==ok.nombre_estructura.map(nn)).mean().round(3))
m.drop(columns='_merge').to_csv('data/processed/titulares_institucion.csv',index=False)
v=m[m.sexo.isin(['Hombre','Mujer'])&(m.numeral!='0')]
tab=(v.assign(mujer=v.sexo.eq('Mujer')).groupby(['cartera']).mujer.agg(['mean','size']))
print(tab.sort_values('mean').round(3))
print(v.assign(mujer=v.sexo.eq('Mujer')).groupby('anio_referencia').mujer.mean().round(3))
