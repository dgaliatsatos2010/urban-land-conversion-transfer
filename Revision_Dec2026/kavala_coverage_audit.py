import geopandas as g, shapely as s, glob, numpy as np, matplotlib.pyplot as plt
from pathlib import Path
import zipfile,io,hashlib,pandas as pd
root=Path(__file__).parent
layers={}
for key,prefix in [('2018','118380'),('2021','118393'),('change','118386')]:
 p=next(root.glob(prefix+'*.zip')); z=zipfile.ZipFile(p); q=zipfile.ZipFile(io.BytesIO(z.read(z.namelist()[0]))); f=q.extract(next(n for n in q.namelist() if n.endswith('.fgb')),root/'kavala_audit_inputs'); d=g.read_file(f); layers[key]=d
 print(key,len(d),'invalid',sum(~d.is_valid),'null',sum(d.geometry.isna()))
 for col in [c for c in d.columns if c.startswith('code_')]: print(col,d[col].value_counts().to_dict(), 'gap/cloud',d[col].astype(str).isin(['92000','93000']).sum())
a,b,c=[layers[k] for k in ['2018','2021','change']]; u=a.geometry.union_all(); v=b.geometry.union_all(); w=u.intersection(v); e=a[a.code_2018.astype(str).str.startswith(('21','22','31','32','33'))].copy(); outside=e.geometry.difference(w).area; print('areas km2',u.area/1e6,v.area/1e6,w.area/1e6,'eligible',len(e),'outside max',outside.max(),'over1',sum(outside>1)); e['outside_m2']=outside; e[['identifier','code_2018','outside_m2']].to_csv(root/'Kavala_polygon_coverage_audit.csv',index=False)
# Select actual polygon near edge of additional 2021 extent, using distance to boundary of common domain.
extra=v.difference(u); idx=e.geometry.distance(extra).idxmin(); p=e.loc[idx]; print('example',p.identifier,p.code_2018,p.geometry.area,p.outside_m2)
fig,axs=plt.subplots(1,2,figsize=(12,6));
for ax in axs:
 g.GeoSeries([v],crs=a.crs).plot(ax=ax,color='#f2bd72',edgecolor='#a85b12',linewidth=.6,label='2021 status extent'); g.GeoSeries([w],crs=a.crs).plot(ax=ax,color='#b5d7e9',edgecolor='#276789',linewidth=.6,label='Common status extent'); g.GeoSeries([p.geometry],crs=a.crs).plot(ax=ax,color='#b32035',edgecolor='#701225',linewidth=1.2,label='Selected eligible 2018 polygon'); ax.set_aspect('equal'); ax.ticklabel_format(style='plain',useOffset=False); ax.set_xlabel('Easting (m)'); ax.set_ylabel('Northing (m)')
minx,miny,maxx,maxy=p.geometry.bounds; pad=max(maxx-minx,maxy-miny)*1.5; axs[1].set_xlim(minx-pad,maxx+pad); axs[1].set_ylim(miny-pad,maxy+pad); axs[0].set_title('A. Kavala mapped extents'); axs[1].set_title('B. Actual source polygon: '+p.identifier); from matplotlib.patches import Patch
fig.legend(handles=[Patch(facecolor='#f2bd72',label='2021 extent outside common domain'),Patch(facecolor='#b5d7e9',label='Common 2018–2021 status extent'),Patch(facecolor='#b32035',label='Eligible 2018 source polygon')],loc='lower center',ncol=3,fontsize=9); fig.suptitle(f'Geometric containment example | EPSG:3035\nPolygon area: {p.geometry.area:,.2f} m²; outside common domain: {p.outside_m2:.8f} m² (tolerance: 1 m²)',fontsize=12); fig.tight_layout(rect=[0,.09,1,.88]); fig.savefig(root/'Kavala_Copernicus_coverage_example.png',dpi=220)
