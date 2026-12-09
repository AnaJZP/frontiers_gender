import pandas as pd, numpy as np, openpyxl, unicodedata, re
P='data/processed/'
# GDP (millions of 2018 pesos), first block = total PIB
wb=openpyxl.load_workbook('data/raw/INEGI_pibe_r_1.xlsx',read_only=True); ws=wb['Tabulado']
rows=list(ws.iter_rows(values_only=True)); hdr=[str(x) for x in rows[4]]
g=[]; started=False
for r in rows[7:]:
    if r[0] is None: continue
    name=str(r[0]).strip()
    if name=='Estados Unidos Mexicanos':
        if started: break
        started=True; continue
    if started and not name.startswith('_'): g.append([name]+list(r[1:]))
    if len(g)==32: break
gdp=pd.DataFrame(g,columns=['entidad']+hdr[1:]).melt(id_vars='entidad',var_name='anio',value_name='pib')
gdp['anio']=gdp.anio.str.extract(r'(\d{4})').astype(int); gdp['pib']=pd.to_numeric(gdp.pib,errors='coerce')
print(gdp.entidad.unique()[:5], len(gdp.entidad.unique()))
pop=pd.read_excel('data/raw/ConDem50a19_ProyPob20a70/0_Pob_Mitad_1950_2070.xlsx',usecols=['AÑO','CVE_GEO','POBLACION'])
pop=pop[(pop.CVE_GEO>0)&(pop['AÑO'].between(2014,2026))].groupby(['AÑO','CVE_GEO']).POBLACION.sum().reset_index()
pop.columns=['anio','cve','poblacion']; pop['cve_ent']=pop.cve.map('{:02d}'.format)
# INEGI order is alphabetical by official name = cve order
order=list(dict.fromkeys(gdp.entidad)); mp={n:f'{i+1:02d}' for i,n in enumerate(order)}
gdp['cve_ent']=gdp.entidad.map(mp)
c=pop.merge(gdp[['cve_ent','anio','pib']],on=['cve_ent','anio'],how='left')
c['pib_pc']=1e6*c.pib/c.poblacion; c['ln_pib_pc']=np.log(c.pib_pc); c['ln_pob']=np.log(c.poblacion)
c.to_csv(P+'controles_estatales.csv',index=False)
print(order[:3],order[-3:]); print(c[c.anio==2023].head(3)); print(c.isna().sum().to_dict())
