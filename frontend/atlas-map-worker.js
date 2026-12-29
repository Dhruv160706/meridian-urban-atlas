let baseWorld=null;
let indiaOutline=null;
let detailedWorld=null;
let pendingRender=null;
let renderTimer=null;
let baseLoading=false;
let detailLoading=false;
let pendingIndiaPoints=null;
let globeWorldCache=null;
let globeIndiaCache=null;

function pointInRing(lon,lat,ring){let inside=false;for(let i=0,j=ring.length-1;i<ring.length;j=i++){const a=ring[i],b=ring[j];if(((a[1]>lat)!==(b[1]>lat))&&(lon<(b[0]-a[0])*(lat-a[1])/(b[1]-a[1])+a[0]))inside=!inside}return inside}
function pointInPolygon(lon,lat,rings){return!!rings?.length&&pointInRing(lon,lat,rings[0])&&!rings.slice(1).some(ring=>pointInRing(lon,lat,ring))}
function pointInIndia(lon,lat){
  if(!Number.isFinite(lon)||!Number.isFinite(lat)||!indiaOutline)return false;
  return(indiaOutline.features||[]).some(feature=>{const g=feature.geometry;if(g?.type==='Polygon')return pointInPolygon(lon,lat,g.coordinates);if(g?.type==='MultiPolygon')return g.coordinates.some(poly=>pointInPolygon(lon,lat,poly));return false});
}
function respondIndiaPoints(points){
  if(!indiaOutline||!Array.isArray(points))return;
  const ids=points.filter(p=>pointInIndia(Number(p.lon),Number(p.lat))).map(p=>String(p.id));
  self.postMessage({type:'india-points',ids});
}

self.onmessage=event=>{
  const message=event.data||{};
  if(message.type==='init'){
    if(baseWorld||baseLoading){if(baseWorld&&indiaOutline)self.postMessage({type:'ready'});return;}
    baseLoading=true;
    Promise.all([loadJson(message.worldUrl),loadJson(message.indiaUrl)]).then(([world,india])=>{
      baseWorld=world;indiaOutline=india;baseLoading=false;self.postMessage({type:'ready'});
      if(pendingIndiaPoints){respondIndiaPoints(pendingIndiaPoints);pendingIndiaPoints=null;}
    }).catch(()=>{baseLoading=false;self.postMessage({type:'base-error'});});
    return;
  }
  if(message.type==='check-india'){
    if(indiaOutline)respondIndiaPoints(message.points||[]);
    else pendingIndiaPoints=message.points||[];
    return;
  }
  if(message.type==='load-detail'){
    if(detailedWorld||detailLoading)return;
    detailLoading=true;
    loadJson(message.url).then(world=>{detailedWorld=world;detailLoading=false;self.postMessage({type:'detail-ready'});})
      .catch(()=>{detailLoading=false;self.postMessage({type:'detail-error'});});
    return;
  }
  if(message.type==='render'){
    pendingRender=message;
    if(renderTimer===null)renderTimer=setTimeout(()=>{
      renderTimer=null;const job=pendingRender;pendingRender=null;if(job)renderMap(job);
    },35);
  }
};

async function loadJson(url){const response=await fetch(url);if(!response.ok)throw new Error('Map boundary unavailable');return response.json()}
function geometryRings(geometry){if(!geometry)return[];if(geometry.type==='Polygon')return geometry.coordinates||[];if(geometry.type==='MultiPolygon')return(geometry.coordinates||[]).flat();return[]}
function mapXY(lon,lat){return[(lon+180)/360*1000,(84-lat)/(84+58)*500]}
function globeXY(lon,lat,rotateLon,rotateLat){const rad=Math.PI/180,L=(lon-rotateLon)*rad,P=lat*rad,P0=rotateLat*rad,c=Math.sin(P0)*Math.sin(P)+Math.cos(P0)*Math.cos(P)*Math.cos(L);if(c<-.015)return null;const r=220;return[500+r*Math.cos(P)*Math.sin(L),250-r*(Math.cos(P0)*Math.sin(P)-Math.sin(P0)*Math.cos(P)*Math.cos(L))]}
function mapLine(ring){const chunks=[];let part=[];for(const point of ring||[]){if(part.length&&Math.abs(point[0]-part[part.length-1][0])>180){if(part.length>1)chunks.push(part);part=[]}part.push(point)}if(part.length>1)chunks.push(part);return chunks.map(chunk=>chunk.map((point,index)=>{const xy=mapXY(point[0],point[1]);return(index?'L':'M')+xy[0].toFixed(2)+','+xy[1].toFixed(2)}).join(' ')).join(' ')}
function globeLine(ring,rotateLon,rotateLat){const segments=[];let active=[];for(let i=1;i<(ring||[]).length;i++){const a=ring[i-1],b=ring[i],steps=Math.max(1,Math.ceil(Math.max(Math.abs(b[0]-a[0]),Math.abs(b[1]-a[1]))/3));for(let j=0;j<=steps;j++){if(i>1&&j===0)continue;const t=j/steps,point=globeXY(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,rotateLon,rotateLat);if(point)active.push(point);else if(active.length>1){segments.push(active);active=[]}else active=[]}}if(active.length>1)segments.push(active);return segments.map(segment=>segment.map((point,index)=>(index?'L':'M')+point[0].toFixed(2)+','+point[1].toFixed(2)).join(' ')).join(' ')}
function globeUnit(lon,lat){const rad=Math.PI/180,p=lat*rad,l=lon*rad,c=Math.cos(p);return[c*Math.sin(l),Math.sin(p),c*Math.cos(l)]}
function prepareGlobeRings(geometry){return geometryRings(simplifyGeometry(geometry,.2)).map(ring=>{const points=[];for(let i=1;i<ring.length;i++){const a=ring[i-1],b=ring[i],steps=Math.max(1,Math.ceil(Math.max(Math.abs(b[0]-a[0]),Math.abs(b[1]-a[1]))/3));for(let j=0;j<=steps;j++){if(i>1&&j===0)continue;const t=j/steps;points.push(globeUnit(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t))}}return points}).filter(ring=>ring.length>1)}
function prepareGlobeCache(){if(globeWorldCache&&globeIndiaCache)return;globeWorldCache=(baseWorld.features||[]).filter(feature=>!['Antarctica','India'].includes(feature.properties?.ADMIN)).map(feature=>({name:feature.properties?.ADMIN||'Country',rings:prepareGlobeRings(feature.geometry)})).filter(feature=>feature.rings.length);globeIndiaCache=(indiaOutline.features||[]).flatMap(feature=>prepareGlobeRings(feature.geometry))}
function globeUnitLine(points,rotateLon,rotateLat){const rad=Math.PI/180,cl=Math.cos(rotateLon*rad),sl=Math.sin(rotateLon*rad),cp=Math.cos(rotateLat*rad),sp=Math.sin(rotateLat*rad),segments=[];let active=[];for(const vector of points){const [vx,vy,vz]=vector,z=vx*sl+vz*cl,depth=sp*vy+cp*z;if(depth>-.015){const px=500+220*(vx*cl-vz*sl),py=250-220*(cp*vy-sp*z);active.push([px,py])}else if(active.length>1){segments.push(active);active=[]}else active=[]}if(active.length>1)segments.push(active);return segments.map(segment=>segment.map((point,index)=>(index?'L':'M')+point[0].toFixed(2)+','+point[1].toFixed(2)).join(' ')).join(' ')}
function distanceToSegment(point,start,end){const lat=(start[1]+end[1]+point[1])/3*Math.PI/180,scale=Math.max(.15,Math.cos(lat)),px=point[0]*scale,ax=start[0]*scale,bx=end[0]*scale,py=point[1],ay=start[1],by=end[1],dx=bx-ax,dy=by-ay;if(dx===0&&dy===0)return Math.hypot(px-ax,py-ay);const t=Math.max(0,Math.min(1,((px-ax)*dx+(py-ay)*dy)/(dx*dx+dy*dy)));return Math.hypot(px-(ax+t*dx),py-(ay+t*dy))}
function simplifyLine(points,tolerance){if(tolerance<=0||!Array.isArray(points)||points.length<5)return points;const keep=new Uint8Array(points.length);keep[0]=1;keep[points.length-1]=1;const stack=[[0,points.length-1]];while(stack.length){const[first,last]=stack.pop();let max=tolerance,index=-1;for(let i=first+1;i<last;i++){const distance=distanceToSegment(points[i],points[first],points[last]);if(distance>max){max=distance;index=i}}if(index!==-1){keep[index]=1;stack.push([first,index],[index,last])}}const result=points.filter((_,index)=>keep[index]);return result.length>=4?result:points.slice(0,4)}
function simplifyGeometry(geometry,tolerance){if(!geometry)return geometry;if(geometry.type==='Polygon')return{...geometry,coordinates:geometry.coordinates.map(ring=>simplifyLine(ring,tolerance))};if(geometry.type==='MultiPolygon')return{...geometry,coordinates:geometry.coordinates.map(polygon=>polygon.map(ring=>simplifyLine(ring,tolerance)))};return geometry}
function intersects(feature,bounds){const box=feature.bbox||feature.geometry?.bbox;if(!box)return true;const pad=1.25;return box[0]<=bounds.east+pad&&box[2]>=bounds.west-pad&&box[1]<=bounds.north+pad&&box[3]>=bounds.south-pad}
function escapeHtml(value){return String(value??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;').replaceAll("'",'&#39;')}
function renderMap(job){
  if(!baseWorld||!indiaOutline)return;
  const globe=job.mode==='globe',useDetail=!!job.detail&&!!detailedWorld,source=useDetail?detailedWorld:baseWorld;
  let countryPaths='',indiaFill='',indian='';
  if(globe){
    prepareGlobeCache();const lon=job.rotateLon||0,lat=job.rotateLat||18;
    countryPaths=globeWorldCache.map(feature=>{const d=feature.rings.map(ring=>globeUnitLine(ring,lon,lat)).filter(Boolean).join(' ');return d?'<path class="atlas-country-shape is-globe" d="'+d+'" vector-effect="non-scaling-stroke"><title>'+escapeHtml(feature.name)+'</title></path>':''}).join('');
    const outlines=globeIndiaCache.map(ring=>globeUnitLine(ring,lon,lat)).filter(Boolean).join(' ');
    if(outlines){indiaFill='<path class="atlas-india-official-fill" d="'+outlines+'" vector-effect="non-scaling-stroke"></path>';indian='<path class="atlas-india-official-outline is-globe" d="'+outlines+'" fill="none" vector-effect="non-scaling-stroke"><title>India outline · Survey of India vector, generalized at 1:16 million</title></path>'}
  }else{
    const tolerance=useDetail?.18/Math.max(3,job.zoom||3):.055;
    const worldFeatures=(source.features||[]).filter(feature=>!['Antarctica','India'].includes(feature.properties?.ADMIN)&&(!useDetail||intersects(feature,job.bounds)));
    const pathFor=geometry=>geometryRings(simplifyGeometry(geometry,tolerance)).map(mapLine).filter(Boolean).join(' ');
    countryPaths=worldFeatures.map(feature=>{const d=pathFor(feature.geometry);return d?'<path class="atlas-country-shape" d="'+d+'" vector-effect="non-scaling-stroke"><title>'+escapeHtml(feature.properties?.ADMIN||'Country')+'</title></path>':''}).join('');
    const indiaTolerance=job.zoom>=3?0:.055,indiaPathFor=geometry=>geometryRings(simplifyGeometry(geometry,indiaTolerance)).map(mapLine).filter(Boolean).join(' ');
    indiaFill=(indiaOutline.features||[]).map(feature=>{const d=indiaPathFor(feature.geometry);return d?'<path class="atlas-india-official-fill" d="'+d+'" vector-effect="non-scaling-stroke"></path>':''}).join('');
    indian=(indiaOutline.features||[]).map(feature=>{const d=indiaPathFor(feature.geometry);return d?'<path class="atlas-india-official-outline" d="'+d+'" fill="none" vector-effect="non-scaling-stroke"><title>India outline · Survey of India vector, generalized at 1:16 million</title></path>':''}).join('');
  }
  self.postMessage({type:'paths',request:job.request,key:job.key,detail:useDetail,paths:{mode:job.mode,countryPaths,indiaFill,indian}})
}
