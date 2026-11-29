'use strict';
const presets={cat:{name:'Casinha de gato',W:450,D:400,H:365,t:15,A:250,B:280,R:15},shelf:{name:'Estante pequena',W:600,D:250,H:650,t:18,N:2},tray:{name:'Bandeja de madeira',W:350,D:250,H:65,t:12},mini:{name:'Casa em miniatura aberta',W:400,D:240,H:350,t:5,N:1}};
const fields={W:'Largura',D:'Profundidade',H:'Altura total',t:'Espessura',A:'Largura da entrada',B:'Altura da entrada',R:'Balanço do teto (cada lado)',N:'Divisórias horizontais',SW:'Largura da chapa',SH:'Comprimento da chapa',kerf:'Espessura do corte',margin:'Margem da chapa'};
const stock={SW:1220,SH:2440,kerf:3,margin:5,rotate:false};
const defaults=key=>({...presets[key],...stock});
function compute(key,p){
 if(!presets[key])throw Error('Modelo desconhecido');
 for(const k of ['W','D','H','t','SW','SH','kerf','margin',...(key==='cat'?['A','B','R']:['shelf','mini'].includes(key)?['N']:[])])if(!Number.isFinite(p[k])||p[k]<(k==='R'||k==='margin'||k==='kerf'||k==='N'?0:0.001)||p[k]>20000)throw Error('Parâmetro inválido: '+fields[k]);
 let {W,D,H,t,A,B,R,N,SW,SH,kerf,margin}=p,h=H-2*t,parts=[];
 if(W<=2*t||D<=2*t||H<=2*t||SW<=2*margin||SH<=2*margin)throw Error('Dimensões incompatíveis com espessura ou margem.');
 const add=(name,o,d,b,stage,dir)=>parts.push({id:'P'+String(parts.length+1).padStart(2,'0'),name,o,d,b,stage,dir});
 add('Piso',[0,0,0],[W,D,t],[W,D],1,[0,0,-1]);
 if(key==='cat'){
 let s=(W-A)/2;if(s<t||B>=h||A<=0||B<=0)throw Error('Abertura incompatível com paredes e altura interna.');
 add('Traseira',[0,D-t,t],[W,t,h],[W,h],2,[0,1,0]);add('Lateral esquerda',[0,t,t],[t,D-2*t,h],[D-2*t,h],2,[-1,0,0]);add('Lateral direita',[W-t,t,t],[t,D-2*t,h],[D-2*t,h],2,[1,0,0]);
 add('Frente esquerda',[0,0,t],[s,t,h],[s,h],3,[-.7,-1,0]);add('Frente direita',[W-s,0,t],[s,t,h],[s,h],3,[.7,-1,0]);add('Travessa superior',[s,0,t+B],[A,t,h-B],[A,h-B],3,[0,-1,.5]);add('Teto',[-R,-R,H-t],[W+2*R,D+2*R,t],[W+2*R,D+2*R],4,[0,0,1]);
 }else if(key==='tray'){
 h=H-t;add('Traseira',[0,D-t,t],[W,t,h],[W,h],2,[0,1,0]);add('Frente',[0,0,t],[W,t,h],[W,h],2,[0,-1,0]);add('Lateral esquerda',[0,t,t],[t,D-2*t,h],[D-2*t,h],3,[-1,0,0]);add('Lateral direita',[W-t,t,t],[t,D-2*t,h],[D-2*t,h],3,[1,0,0]);
 }else{
 if(!Number.isInteger(N)||N>8||h-N*t<=0)throw Error('Número de divisórias ou altura interna incompatível.');
 add('Traseira',[0,D-t,t],[W,t,h],[W,h],2,[0,1,0]);add('Lateral esquerda',[0,0,t],[t,D-t,h],[D-t,h],2,[-1,0,0]);add('Lateral direita',[W-t,0,t],[t,D-t,h],[D-t,h],2,[1,0,0]);
 let gap=(h-N*t)/(N+1);for(let i=0;i<N;i++)add((key==='mini'?'Pavimento ':'Prateleira ')+(i+1),[t,0,t+gap*(i+1)+t*i],[W-2*t,D-t,t],[W-2*t,D-t],3,[0,-1,(i-(N-1)/2)*.4]);
 add('Tampo',[0,0,H-t],[W,D,t],[W,D],4,[0,0,1]);}
 if(key==='cat'){const ids=['P01','P03','P04','P05','P06','P07','P08','P02'];parts.forEach((a,i)=>a.id=ids[i]);parts.sort((a,b)=>a.id.localeCompare(b.id));}
 for(let i=0;i<parts.length;i++)for(let j=i+1;j<parts.length;j++){let a=parts[i],b=parts[j];if(a.o.every((v,k)=>Math.min(v+a.d[k],b.o[k]+b.d[k])-Math.max(v,b.o[k])>1e-7))throw Error('Interferência '+a.id+' '+b.id)}
 let placed=[],missing=[],x=margin,y=margin,row=0;for(const a of [...parts].sort((a,b)=>b.b[1]-a.b[1]||b.b[0]-a.b[0]||a.id.localeCompare(b.id))){let [l,w]=a.b,opts=[[l,w,false]];if(p.rotate&&l!==w)opts.push([w,l,true]);let fit=()=>opts.find(([u,v])=>x+u<=SW-margin+1e-8&&y+v<=SH-margin+1e-8),f=fit();if(!f&&row){x=margin;y+=row+kerf;row=0;f=fit()}if(!f){missing.push(a.id);continue}let [u,v,rotated]=f;placed.push({id:a.id,x,y,w:u,h:v,rotated});x+=u+kerf;row=Math.max(row,v)}
 return {key,p,parts,placed,missing,area:parts.reduce((s,a)=>s+a.b[0]*a.b[1],0),volume:parts.reduce((s,a)=>s+a.d.reduce((x,y)=>x*y,1),0),stages:[...new Set(parts.map(a=>a.stage))]};
}
const fmt=n=>Number(n.toFixed(2)).toLocaleString('pt-BR');
function projection(data,az=-55,el=26,explode=0,stage=0){
 az*=Math.PI/180;el*=Math.PI/180;const cam=[Math.cos(el)*Math.cos(az),Math.cos(el)*Math.sin(az),Math.sin(el)],right=[-Math.sin(az),Math.cos(az),0],up=[-Math.sin(el)*Math.cos(az),-Math.sin(el)*Math.sin(az),Math.cos(el)],dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0),raw=p=>[dot(p,right),-dot(p,up)];let faces=[],centres=[],dist=Math.max(data.p.W,data.p.D,data.p.H)*.54*explode;
 for(const a of data.parts){if(stage&&a.stage>stage)continue;let o=a.o.map((v,j)=>v+a.dir[j]*dist),center=o.map((v,j)=>v+a.d[j]/2);centres.push({id:a.id,at:raw(center)});for(let k=0;k<3;k++){let side=cam[k]>=0?1:0,axes=[0,1,2].filter(x=>x!==k),vs=[[0,0],[1,0],[1,1],[0,1]].map(([u,v])=>{let q=o.slice();q[k]+=side*a.d[k];q[axes[0]]+=u*a.d[axes[0]];q[axes[1]]+=v*a.d[axes[1]];return q});let clr=stage===a.stage?['#75a89a','#a8d1c4','#d0e6dc'][k]:['#c3a071','#e2c59d','#f3dfbf'][k];faces.push({d:vs.reduce((s,v)=>s+dot(v,cam),0)/4,p:vs.map(raw),clr})}}
 let pts=faces.flatMap(f=>f.p),xs=pts.map(x=>x[0]),ys=pts.map(x=>x[1]),minX=Math.min(...xs),maxX=Math.max(...xs),minY=Math.min(...ys),maxY=Math.max(...ys),s=Math.min(600/Math.max(maxX-minX,1),350/Math.max(maxY-minY,1)),project=p=>[380+(p[0]-(minX+maxX)/2)*s,205+(p[1]-(minY+maxY)/2)*s];
 let html='<rect width="760" height="430" fill="#f8faf7"/>';html+=faces.sort((a,b)=>a.d-b.d).map(f=>`<polygon points="${f.p.map(project).map(q=>q.join(',')).join(' ')}" fill="${f.clr}" stroke="#6a5c47" stroke-width="1.25" stroke-linejoin="round"/>`).join('');
 if(explode>.45){let used=[];for(let a of centres){let [x,y]=project(a.at),q=[x,y];for(let [dx,dy] of [[0,0],[0,-28],[32,0],[0,30],[-32,0],[36,-30],[-36,-30],[0,58],[-58,0],[58,0]]){let c=[x+dx,y+dy];if(c[0]>18&&c[0]<742&&c[1]>18&&c[1]<390&&used.every(u=>Math.hypot(c[0]-u[0],c[1]-u[1])>=28)){q=c;break}}used.push(q);html+=`<path d="M${x} ${y} L${q[0]} ${q[1]}" stroke="#37665d" fill="none"/><circle cx="${q[0]}" cy="${q[1]}" r="13" fill="white" stroke="#37665d"/><text x="${q[0]}" y="${q[1]+4}" text-anchor="middle" font-size="10" fill="#254940">${a.id}</text>`}}
 return html+'<text x="20" y="411" font-size="13" fill="#526b65">Projeção de painéis • sem escala • não é simulação de montagem</text>';
}
function cutting(d){let {SW,SH}=d.p,s=Math.min(330/SW,350/SH),x=25,y=25;return `<rect x="${x}" y="${y}" width="${SW*s}" height="${SH*s}" fill="#eef1ed" stroke="#637a70"/>`+d.placed.map(a=>`<rect x="${x+a.x*s}" y="${y+a.y*s}" width="${a.w*s}" height="${a.h*s}" fill="#e2c59d" stroke="#746348"/>${Math.min(a.w,a.h)*s>14?`<text x="${x+(a.x+a.w/2)*s}" y="${y+(a.y+a.h/2)*s+4}" text-anchor="middle" font-size="10">${a.id}</text>`:''}`).join('')+`<text x="385" y="45" font-size="14">${d.placed.length}/${d.parts.length} peças alocadas</text><text x="385" y="70" font-size="12">Chapa ${fmt(SW)} × ${fmt(SH)} mm</text>`+d.placed.map((a,i)=>`<text x="385" y="${100+i*19}" font-size="12">${a.id} · ${fmt(a.w)} × ${fmt(a.h)}${a.rotated?' ↻':''}</text>`).join('');}
function csv(d){return 'ID;Peça;Comprimento_mm;Largura_mm;Espessura_mm\n'+d.parts.map(a=>[a.id,a.name,...a.b,d.p.t].join(';')).join('\n')}
function scad(d){return '// mm | estudo preliminar\n'+d.parts.map(a=>`// ${a.id} ${a.name}\ntranslate([${a.o.join(',')}]) cube([${a.d.join(',')}]);`).join('\n')}
if(typeof module!=='undefined')module.exports={presets,defaults,compute,projection,cutting,csv,scad};
