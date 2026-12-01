const F=DATA.features,Z=F.filter(f=>f.properties.kind==='zone').map(f=>({...f.properties,lat:f.geometry.coordinates[1],lon:f.geometry.coordinates[0]}));
const LV=['Critical','High','Moderate','Low'],COL={Critical:'#B3261E',High:'#D9731A',Moderate:'#C9A227',Low:'#4F8A5B'};
const TXT=l=>l==='Moderate'?'#13263A':'#fff',$=s=>document.querySelector(s),fmt=n=>n.toLocaleString('en-IN');
const sty=l=>`--c:${COL[l]};--t:${TXT(l)}`,sum=k=>Z.reduce((a,z)=>a+z[k],0);
let on=new Set(LV),key='rank',dir=1;
$('#totals').innerHTML=[['People affected',sum('people_affected')],['Buildings flooded',sum('buildings_flooded')],['Road blocked (km)',Math.round(sum('road_blocked_km'))]].map(([l,v])=>`<div><dt>${l}</dt><dd>${fmt(v)}</dd></div>`).join('');
$('#filters').innerHTML=LV.map(l=>`<button aria-pressed="true" data-l="${l}" style="${sty(l)}">${l}</button>`).join('');
$('#filters').onclick=e=>{const l=e.target.dataset.l;if(!l)return;on.has(l)?on.delete(l):on.add(l);e.target.setAttribute('aria-pressed',on.has(l));draw()};
const map=L.map('leaflet').setView([13.02,80.2],11);
L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:18,attribution:'&copy; OpenStreetMap contributors'}).addTo(map);
F.filter(f=>f.properties.kind==='hospital').forEach(h=>L.marker([h.geometry.coordinates[1],h.geometry.coordinates[0]],{icon:L.divIcon({className:'',html:'<span class="hosp">H</span>',iconSize:[22,22]})}).bindTooltip(h.properties.name).addTo(map));
const layer=L.layerGroup().addTo(map);
function draw(){layer.clearLayers();
Z.filter(z=>on.has(z.level)).forEach(z=>L.circleMarker([z.lat,z.lon],{radius:8+Math.sqrt(z.people_affected)/9,color:COL[z.level],fillColor:COL[z.level],fillOpacity:.35,weight:2}).bindPopup(`<b>${z.name}</b><br>${z.level} priority, score ${z.priority}<br>${z.depth_m} m water, ${fmt(z.people_affected)} people<br>${z.reason}`).addTo(layer));table()}
const H=[['rank','Rank'],['name','Area'],['priority','Priority score'],['level','Level'],['depth_m','Water depth (m)'],['people_affected','People affected'],['buildings_flooded','Buildings flooded'],['buildings_damaged','Buildings damaged'],['road_blocked_km','Road blocked (km)'],['nearest_hospital','Nearest hospital']];
$('#tbl thead').innerHTML='<tr>'+H.map(([k,t])=>`<th scope="col"><button data-k="${k}">${t}</button></th>`).join('')+'</tr>';
$('#tbl thead').onclick=e=>{const k=e.target.dataset.k;if(!k)return;dir=k===key?-dir:1;key=k;table()};
function table(){const r=Z.filter(z=>on.has(z.level)).sort((a,b)=>(a[key]>b[key]?1:a[key]<b[key]?-1:0)*dir);
$('#tbl tbody').innerHTML=r.map(z=>`<tr><td class="num">${z.rank}</td><td><button data-n="${z.name}">${z.name}</button></td><td><span class="score" style="width:${z.priority*.8}px;${sty(z.level)}"></span>${z.priority}</td><td><span class="pill" style="${sty(z.level)}">${z.level}</span></td><td class="num">${z.depth_m}</td><td class="num">${fmt(z.people_affected)}</td><td class="num">${fmt(z.buildings_flooded)}</td><td class="num">${fmt(z.buildings_damaged)}</td><td class="num">${z.road_blocked_km}</td><td>${z.nearest_hospital}</td></tr>`).join('')||'<tr><td colspan="10">No areas match. Select at least one priority level above.</td></tr>'}
$('#tbl tbody').onclick=e=>{const n=e.target.dataset.n;if(!n)return;const z=Z.find(x=>x.name===n);$('#map').scrollIntoView();map.flyTo([z.lat,z.lon],13)};
const P=DATA.resource_pool;$('#pool').textContent='Available: '+Object.entries(P).map(([k,v])=>`${v} ${k.replace('_',' ')}`).join(', ')+'. Units are assigned in priority order.';
$('#planList').innerHTML=Z.slice(0,6).map(z=>`<li style="${sty(z.level)}"><h3>${z.name} <span class="pill" style="${sty(z.level)}">${z.level}</span></h3><p>${z.reason}</p><p class="res">Send: ${Object.entries(z.resources).map(([k,v])=>`${v} ${k.replace('_',' ')}`).join(', ')||'no units left in the current pool'}</p></li>`).join('');
draw();
