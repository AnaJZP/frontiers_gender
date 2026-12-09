import pandas as pd, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
P='data/processed/'
t=pd.read_csv(P+'titulares_institucion.csv',dtype=str)
v=t[(t.numeral!='0')&t.sexo.isin(['Hombre','Mujer'])].copy(); v['m']=v.sexo.eq('Mujer')*100; v['anio']=v.anio_referencia.astype(int)
alto={'Seguridad y justicia','Finanzas y administración','Obra pública e infraestructura'}
v['g']=np.where(v.cartera.isin(alto),'High-risk portfolios',np.where(v.cartera.eq('Social y género'),'Social & gender portfolios','x'))
s=v[v.g!='x'].groupby(['g','anio']).m.mean().unstack(0); s['All portfolios']=v.groupby('anio').m.mean()
s.to_csv(P+'figura1_datos.csv')
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10})
fig,ax=plt.subplots(figsize=(7.0,4.2),dpi=300)
col={'Social & gender portfolios':'#257de0','All portfolios':'#555555','High-risk portfolios':'#f47230'}
for k in ['Social & gender portfolios','All portfolios','High-risk portfolios']:
    ax.plot(s.index,s[k],color=col[k],lw=2,marker='o',ms=5,ls='--' if k=='All portfolios' else '-',solid_capstyle='round')
    ax.annotate(f'{k}\n{s[k].iloc[0]:.0f}% → {s[k].iloc[-1]:.0f}%',(s.index[-1],s[k].iloc[-1]),xytext=(8,0),textcoords='offset points',va='center',fontsize=9,color='#222222')
ax.set_ylim(0,75); ax.set_xlim(2018.7,2026.6); ax.set_xticks(range(2019,2025))
ax.set_ylabel('Women among institution heads (%)'); ax.set_xlabel('Close of year')
for sp in ['top','right']: ax.spines[sp].set_visible(False)
ax.spines['left'].set_color('#999999'); ax.spines['bottom'].set_color('#999999')
ax.grid(axis='y',color='#e5e5e5',lw=0.8); ax.set_axisbelow(True)
fig.tight_layout(); fig.savefig('output/Figure1.png',dpi=300); fig.savefig('output/Figure1.tif',dpi=300)
print(s.round(1))
