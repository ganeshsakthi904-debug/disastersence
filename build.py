# Regenerates data/ and assets/ from the table below. Run: python build.py
import json, csv, math
Z=[("Velachery",12.9815,80.2209,1.6,42000,5200,610,14.2),("Pallikaranai",12.9400,80.2130,1.8,31000,3900,480,11.0),
("Mudichur",12.9050,80.0700,2.1,18000,2300,540,8.5),("Tambaram",12.9249,80.1270,1.1,26000,2800,260,7.4),
("Saidapet",13.0213,80.2231,1.2,22000,2500,230,6.1),("Kotturpuram",13.0178,80.2420,1.0,9000,1100,95,3.2),
("Adyar",13.0067,80.2570,0.9,15000,1700,140,4.0),("Sholinganallur",12.9010,80.2279,1.0,19000,2100,170,5.6),
("Madipakkam",12.9624,80.1986,1.3,24000,2900,300,7.9),("Perungudi",12.9650,80.2461,0.9,14000,1500,120,4.4),
("Manali",13.1667,80.2667,1.2,13000,1400,150,5.0),("Vyasarpadi",13.1167,80.2550,0.8,17000,1900,110,3.8),
("Ambattur",13.1143,80.1548,0.7,21000,2200,90,4.1),("T. Nagar",13.0418,80.2341,0.6,12000,900,40,2.0),
("Kodambakkam",13.0521,80.2255,0.5,10000,700,30,1.6),("Thiruvottiyur",13.1643,80.3001,0.7,11000,1200,80,3.0)]
H=[("Government General Hospital",13.0803,80.2767),("Stanley Medical College Hospital",13.1097,80.2877),
("Kilpauk Medical College Hospital",13.0825,80.2442),("Government Royapettah Hospital",13.0538,80.2650),
("Government Chromepet Hospital",12.9515,80.1407)]
def km(a,b,c,d):
    p=math.pi/180; return 6371*math.hypot((d-b)*p*math.cos((a+c)/2*p),(c-a)*p)
R=[]
for n,la,lo,d,p,bf,bd,rk in Z:
    s=round(d/2.2*40+p/42000*35+rk/14.2*25)  # depth 40% + people 35% + blocked roads 25%
    lv='Critical' if s>=70 else 'High' if s>=50 else 'Moderate' if s>=30 else 'Low'
    h,hk=min(((a,km(la,lo,b,c)) for a,b,c in H),key=lambda t:t[1])
    R.append(dict(name=n,lat=la,lon=lo,priority=s,level=lv,depth_m=d,people_affected=p,buildings_flooded=bf,
      buildings_damaged=bd,road_blocked_km=rk,nearest_hospital=h,hospital_km=round(hk,1),resources={}))
R.sort(key=lambda r:-r['priority'])
pool={'rescue_boats':8,'medical_teams':5,'pump_units':6,'supply_trucks':5}; left=dict(pool)
def give(k,ok,n):
    for r in R:
        if left[k]<=0: break
        if ok(r): m=min(n(r),left[k]); r['resources'][k]=m; left[k]-=m
give('rescue_boats',lambda r:r['depth_m']>=1.2,lambda r:2 if r['level']=='Critical' else 1)
give('medical_teams',lambda r:True,lambda r:1)
give('pump_units',lambda r:r['depth_m']>=0.9,lambda r:1)
give('supply_trucks',lambda r:True,lambda r:1)
F=[]
for i,r in enumerate(R,1):
    r['rank']=i
    r['reason']=f"{r['level']} priority: {r['depth_m']} m of water, {r['people_affected']:,} people affected and {r['road_blocked_km']} km of road blocked. Nearest hospital is {r['nearest_hospital']}, {r['hospital_km']} km away."
    r['kind']='zone'; r['data_status']='demo'
    F.append({"type":"Feature","geometry":{"type":"Point","coordinates":[r['lon'],r['lat']]},
      "properties":{k:v for k,v in r.items() if k not in('lat','lon')}})
for n,la,lo in H: F.append({"type":"Feature","geometry":{"type":"Point","coordinates":[lo,la]},"properties":{"kind":"hospital","name":n}})
G={"type":"FeatureCollection","resource_pool":pool,"features":F}
json.dump(G,open('data/chennai_affected_areas.geojson','w'),indent=1)
open('data/data.js','w').write('window.DATA='+json.dumps(G)+';')
cols=['rank','name','lat','lon','priority','level','depth_m','people_affected','buildings_flooded','buildings_damaged','road_blocked_km','nearest_hospital','hospital_km']
with open('data/chennai_affected_areas.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(cols+list(pool))
    for r in R: w.writerow([r[c] for c in cols]+[r['resources'].get(k,0) for k in pool])
# schematic map image (not survey accurate)
px=lambda lo,la:((lo-80.05)*2143,(13.19-la)*2185)
pts=lambda l:' '.join('%.0f,%.0f'%px(lo,la) for la,lo in l)
coast=[(13.19,80.322),(13.165,80.313),(13.14,80.310),(13.115,80.305),(13.095,80.300),(13.075,80.293),(13.05,80.287),(13.025,80.280),(13.00,80.272),(12.975,80.263),(12.95,80.256),(12.92,80.250),(12.88,80.244)]
cooum=[(13.0715,80.2915),(13.07,80.275),(13.0715,80.255),(13.072,80.235),(13.078,80.215),(13.082,80.19),(13.075,80.165),(13.07,80.14),(13.06,80.11)]
adyar=[(13.0,80.06),(12.98,80.095),(12.965,80.135),(12.985,80.17),(13.0,80.195),(13.0105,80.215),(13.015,80.228),(13.0075,80.245),(13.007,80.265),(13.0105,80.2835)]
C={'Critical':'#B3261E','High':'#D9731A','Moderate':'#C9A227','Low':'#4F8A5B'}
s=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 680" role="img"><title>Schematic map of Chennai flood-affected areas</title>',
'<style>text{font:600 12px system-ui,sans-serif;fill:#13263A;paint-order:stroke;stroke:#fff;stroke-width:3px}.z{transform-box:fill-box;transform-origin:center;animation:in .5s ease-out both}@keyframes in{from{opacity:0;transform:scale(.2)}}@media(prefers-reduced-motion:reduce){.z{animation:none}}</style>',
'<rect width="600" height="680" fill="#E9EEF0"/>',f'<polygon points="{pts(coast)} 600,680 600,0" fill="#BFD6E0"/>',
f'<polyline points="{pts(cooum)}" fill="none" stroke="#7FB0C4" stroke-width="3"/>',f'<polyline points="{pts(adyar)}" fill="none" stroke="#7FB0C4" stroke-width="3"/>']
for i,r in enumerate(R):
    x,y=px(r['lon'],r['lat']); rad=8+math.sqrt(r['people_affected'])/9
    s.append(f'<circle class="z" style="animation-delay:{i*.12:.2f}s" cx="{x:.0f}" cy="{y:.0f}" r="{rad:.0f}" fill="{C[r["level"]]}" fill-opacity=".4" stroke="{C[r["level"]]}" stroke-width="2"/>')
    if i<8: s.append(f'<text x="{x+rad+3:.0f}" y="{y+4:.0f}">{r["name"]}</text>')
s+=['<text x="505" y="420">Bay of Bengal</text>','<text x="%.0f" y="%.0f">Cooum</text>'%px(80.17,13.092),'<text x="%.0f" y="%.0f">Adyar</text>'%px(80.07,12.99),
'<path d="M30 650h197M30 644v12M227 644v12" stroke="#13263A" stroke-width="2"/><text x="30" y="636">10 km</text><text x="560" y="40">N</text><path d="M565 48v22" stroke="#13263A" stroke-width="2"/></svg>']
open('assets/chennai-map.svg','w').write(''.join(s))
