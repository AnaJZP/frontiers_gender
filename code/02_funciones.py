import pandas as pd, glob, unicodedata, re, sys
R='data/raw/'
def rd(p):
    for enc in ('utf-8-sig','latin1'):
        try: return pd.read_csv(p, dtype=str, encoding=enc)
        except UnicodeDecodeError: pass
def n(s): return re.sub(r'\s+',' ',unicodedata.normalize('NFKD',str(s)).encode('ascii','ignore').decode().upper()).strip()
spec={2020:('INEGI_cngspspe_2020_estructura_organizacional_cngspspe2020_csv','funcejer_a','clasadmi_a'),
      2021:('INEGI_cnge_2021_estruc_orga_cnge2021_csv','funcion_j','clasadmi_d'),
      2022:('INEGI_cnge_2022_estruc_orga_cnge2022_csv','tematend_a','clasadmi_f'),
      2023:('INEGI_cnge_2023_estruc_orga_cnge2023_csv','funejadm_a','clasadmi_a'),
      2024:('INEGI_cnge_2024_estruc_orga_infra_cnge2024_csv','funejein_a','clasadmi_a'),
      2025:('INEGI_cnge_2025_estruc_orga_infra_cnge2025_csv','funejein_a','clasadmi_a')}
def grupo(desc,name):
    d=n(desc); nm=n(name)
    if re.search(r'DESARROLLO INTEGRAL DE LA FAMILIA|\bDIF\b',nm): return 'Social y género'
    if re.search(r'SEGURIDAD PUBLICA|SEGURIDAD CIUDADANA|PROCURACION DE JUSTICIA|^JUSTICIA|PENITENCI|REINSERCION|TRANSITO',d): return 'Seguridad y justicia'
    if re.search(r'TESORERIA|FINANZAS|FINANCIEROS|OFICIALIA MAYOR|ADMINISTRATIVOS Y PATRIMONIALES',d): return 'Finanzas y administración'
    if re.search(r'OBRAS PUBLICAS|COMUNICACIONES|INFRAESTRUCTURA|AGUA POTABLE|VIVIENDA|SERVICIOS PUBLICOS|COMBUSTIBLES|DESARROLLO URBANO',d): return 'Obra pública e infraestructura'
    if re.search(r'CONTRALORIA|FUNCION PUBLICA|TRANSPARENCIA|MEJORA DE LA GESTION',d): return 'Control y transparencia'
    if re.search(r'ARTE|CULTURA',d): return 'Cultura y deporte'
    if re.search(r'DESARROLLO SOCIAL|IGUALDAD DE GENERO|DIF|INDIGENAS|VICTIMAS|BUSQUEDA|PARTICIPACION CIUDADANA',d): return 'Social y género'
    if re.search(r'EDUCACION|CIENCIA',d): return 'Educación y ciencia'
    if re.search(r'SALUD|SEGURIDAD SOCIAL',d): return 'Salud y seguridad social'
    if re.search(r'ECONOM|RURAL|AGRICULTURA|TURISMO|TRABAJO',d): return 'Economía y trabajo'
    if re.search(r'DESPACHO|GOBIERNO|JURIDIC|PLANEACION',d): return 'Gobierno y jurídico'
    if re.search(r'AMBIENTE|PROTECCION CIVIL|OTR',d): return 'Otras'
    return 'Sin clasificar'
out=[]
for ed,(d,fc,cc) in spec.items():
    D=glob.glob(R+d)[0]; f=sorted(glob.glob(D+'/conjunto_de_datos/m1s1p1a*.csv'))[0]
    df=rd(f); df.columns=[c.lower() for c in df.columns]
    cat=rd(glob.glob(f'{D}/catalogos/{fc}*.csv')[0]); cat.columns=[c.lower() for c in cat.columns]
    m=dict(zip(cat.iloc[:,0],cat['descrip']))
    ent=next(c for c in df.columns if c in('cve_ent','entidad_a'))
    o=pd.DataFrame({'anio_edicion':ed,'cve_ent':df[ent].astype(int).map('{:02d}'.format),'numeral':df['numeral'],
        'nombre_estructura':df['nombre1'],'clasif_admin':df[cc].map({'1':'Centralizada','2':'Paraestatal'}),
        'funcion_principal':df[fc].map(m)})
    o['cartera']=[grupo(a,b) for a,b in zip(o.funcion_principal,o.nombre_estructura)]
    print(ed,len(o),o.cartera.value_counts().to_dict(),file=sys.stderr)
    out.append(o)
pd.concat(out).to_csv('data/processed/funciones_institucion.csv',index=False)
