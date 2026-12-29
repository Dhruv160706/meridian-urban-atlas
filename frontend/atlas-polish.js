/* Keeps map navigation uncluttered and remembers the viewer's layer choices. */
(function(){
  const preferenceKey="nagarlens.map.preferences.v2";
  const knownLayers=["projects","organizations","research","datasets","routes"];
  let preferenceTimer=0;
  atlasState.regionScope="world";
  try{
    const saved=JSON.parse(localStorage.getItem(preferenceKey)||"null");
    if(saved&&saved.layers){for(const key of knownLayers)if(typeof saved.layers[key]==="boolean")atlasState.layers[key]=saved.layers[key]}
    else atlasState.layers.datasets=false;
    if(saved?.regionScope==="india"||saved?.regionScope==="world")atlasState.regionScope=saved.regionScope;
    if(saved?.mapMode==="map"||saved?.mapMode==="globe")atlasState.mapMode=saved.mapMode;
    if(Number.isFinite(saved?.zoom))atlasState.zoom=Math.max(1,Math.min(12,saved.zoom));
    if(Number.isFinite(saved?.mapCenterX))atlasState.mapCenterX=saved.mapCenterX;
    if(Number.isFinite(saved?.mapCenterY))atlasState.mapCenterY=saved.mapCenterY;
    if(Number.isFinite(saved?.rotateLon))atlasState.rotateLon=saved.rotateLon;
    if(Number.isFinite(saved?.rotateLat))atlasState.rotateLat=saved.rotateLat;
  }catch{atlasState.layers.datasets=false}

  function savePreferences(){
    clearTimeout(preferenceTimer);
    preferenceTimer=setTimeout(()=>{
      try{localStorage.setItem(preferenceKey,JSON.stringify({layers:atlasState.layers,mapMode:atlasState.mapMode,regionScope:atlasState.regionScope,zoom:atlasState.zoom,mapCenterX:atlasState.mapCenterX,mapCenterY:atlasState.mapCenterY,rotateLon:atlasState.rotateLon,rotateLat:atlasState.rotateLat}))}catch{}
    },220);
  }
  function pointInRing(lon,lat,ring){let inside=false;for(let i=0,j=ring.length-1;i<ring.length;j=i++){const a=ring[i],b=ring[j];if(((a[1]>lat)!==(b[1]>lat))&&(lon<(b[0]-a[0])*(lat-a[1])/(b[1]-a[1])+a[0]))inside=!inside}return inside}
  function pointInPolygon(lon,lat,rings){return!!rings?.length&&pointInRing(lon,lat,rings[0])&&!rings.slice(1).some(ring=>pointInRing(lon,lat,ring))}
  function pointInIndia(lon,lat,boundary=atlasState.indiaBoundary){
    if(!Number.isFinite(lon)||!Number.isFinite(lat))return false;
    if(boundary){
      return(boundary.features||[]).some(feature=>{const geometry=feature.geometry;if(geometry?.type==="Polygon")return pointInPolygon(lon,lat,geometry.coordinates);if(geometry?.type==="MultiPolygon")return geometry.coordinates.some(polygon=>pointInPolygon(lon,lat,polygon));return false});
    }
    return false;
  }
  function isIndiaFeature(feature){
    if(!feature||atlasIsCountryReference(feature))return false;
    if(feature.country_code==="IN")return true;
    if(atlasState.indiaPointIds&&atlasState.indiaPointIds.has(String(feature.id)))return true;
    if(atlasState.indiaBoundary&&pointInIndia(Number(feature.longitude),Number(feature.latitude)))return true;
    // Fallback while worker boots: conservative India box only for dataset clusters without country_code
    if(!atlasState.indiaPointIds&&feature.type==="dataset_cluster"){
      const lon=Number(feature.longitude),lat=Number(feature.latitude);
      return Number.isFinite(lon)&&Number.isFinite(lat)&&lon>=68&&lon<=97.5&&lat>=6.5&&lat<=37.5;
    }
    return false;
  }
  function featuresInScope(features){return atlasState.regionScope==="india"?(features||[]).filter(isIndiaFeature):(features||[])}
  const originalMapSvg=window.atlasMapSvg,originalMapCount=window.visibleAtlasMapCount,originalRefreshMap=window.atlasRefreshMap;
  const originalMapExport=window.downloadAtlasMapGeoJSON;
  if(originalMapSvg)window.atlasMapSvg=function(features,world,indiaBoundary,routes,boundaryPaths){return originalMapSvg(featuresInScope(features),world,indiaBoundary||atlasState.indiaBoundary,routes,boundaryPaths)};
  if(originalMapCount)window.visibleAtlasMapCount=function(features,layers){return originalMapCount(featuresInScope(features),layers)};
  if(originalMapExport)window.downloadAtlasMapGeoJSON=function(){
    if(atlasState.regionScope!=="india")return originalMapExport();
    const features=atlasState.mapFeatures,routes=atlasState.mapRoutes;
    atlasState.mapFeatures=featuresInScope(features||[]);
    atlasState.mapRoutes=(routes||[]).filter(route=>{
      let geometry=route.geometry;
      if(typeof geometry==="string"){try{geometry=JSON.parse(geometry)}catch{return false}}
      const visit=value=>Array.isArray(value)&&typeof value[0]==="number"&&typeof value[1]==="number"?pointInIndia(value[0],value[1]):Array.isArray(value)&&value.some(visit);
      return visit(geometry?.coordinates);
    });
    try{return originalMapExport()}finally{atlasState.mapFeatures=features;atlasState.mapRoutes=routes}
  };
  function setTextIfChanged(element,value){const next=String(value);if(element&&element.textContent!==next)element.textContent=next}
  function updateRegionStatus(){
    document.querySelectorAll(".atlas-map-card").forEach(card=>{
      const mode=card.querySelector(".atlas-map-mode"),copy=card.querySelector(".atlas-map-copy"),count=card.querySelector(".atlas-map-count");
      if(atlasState.regionScope==="india"){
        setTextIfChanged(mode,atlasState.mapMode==="globe"?"India focus · vector globe":"India focus · vector map");
        setTextIfChanged(copy,"Map-only India focus · sourced points inside the Survey of India outline · click a point for details. City and catalogue points are approximate references.");
        setTextIfChanged(count,visibleAtlasMapCount(atlasState.mapFeatures||[],atlasState.layers)+" visible India map points · approximate references");
      }else{
        setTextIfChanged(mode,atlasState.mapMode==="globe"?"Vector globe · drag to rotate":"Vector map · drag to pan");
        setTextIfChanged(copy,"Drag to "+(atlasState.mapMode==="globe"?"rotate the globe":"pan")+" · double-click, + / −, or Ctrl+scroll to zoom · click a point for its sourced details. Country centroids and unsupported routes are not shown as locations.");
        setTextIfChanged(count,visibleAtlasMapCount(atlasState.mapFeatures||[],atlasState.layers)+" mapped place references · country centroids excluded");
      }
      card.querySelectorAll("[data-atlas-region-preset]").forEach(button=>button.setAttribute("aria-pressed",String(button.dataset.atlasRegionPreset===atlasState.regionScope)));
      const scoped=featuresInScope(atlasState.mapFeatures||[]);
      for(const key of ["projects","organizations","research","datasets"]){
        const badge=card.querySelector('[data-atlas-layer="'+key+'"]')?.closest(".atlas-layer-toggle")?.querySelector("small");
        if(badge){const total=scoped.filter(item=>item.layers?.includes(key)).length;setTextIfChanged(badge,total);badge.setAttribute("aria-label",total+" mapped points")}
      }
    });
  }
  if(originalRefreshMap)window.atlasRefreshMap=function(){originalRefreshMap();updateRegionStatus();savePreferences()};
  function layerInput(container,key){return container.querySelector('[data-atlas-layer="'+key+'"]')?.closest(".atlas-layer-toggle")||null}
  function enhanceMap(card){
    const layerBox=card.querySelector(".atlas-map-layers");
    if(layerBox&&!layerBox.dataset.polished){
      layerBox.dataset.polished="true";
      const presets=document.createElement("div");presets.className="atlas-layer-presets";presets.setAttribute("aria-label","Quick map views");
      presets.innerHTML='<span>Layers</span><button type="button" data-atlas-layer-preset="projects" aria-pressed="false">Projects</button><button type="button" data-atlas-layer-preset="knowledge" aria-pressed="false">Knowledge</button><button type="button" data-atlas-layer-preset="all" aria-pressed="false">All layers</button><i aria-hidden="true"></i><span>Boundary</span><button type="button" data-atlas-region-preset="india" aria-label="Show only mapped points inside the Survey of India outline" aria-pressed="false">India only</button><button type="button" data-atlas-region-preset="world" aria-pressed="true">World</button>';
      const groups=document.createElement("div");groups.className="atlas-layer-groups";
      const delivery=document.createElement("div");delivery.className="atlas-layer-group";delivery.innerHTML="<span>Delivery</span>";
      const knowledge=document.createElement("div");knowledge.className="atlas-layer-group";knowledge.innerHTML="<span>Knowledge ecosystem</span>";
      const optional=document.createElement("details");optional.className="atlas-optional-overlay";
      const route=layerInput(layerBox,"routes");
      if(route){
        const disclosureCount=route.querySelector("b")?.textContent||"0";
        if(route.querySelector("input")?.disabled){route.remove()}
        else{optional.open=true;optional.innerHTML='<summary>Optional geometry · '+disclosureCount+' sourced routes</summary>';optional.append(route)}
      }
      const project=layerInput(layerBox,"projects");if(project)delivery.append(project);
      for(const key of ["organizations","research","datasets"]){const item=layerInput(layerBox,key);if(item)knowledge.append(item)}
      const inScope=featuresInScope(atlasState.mapFeatures);const layerCounts={projects:inScope.filter(x=>x.layers?.includes("projects")).length,organizations:inScope.filter(x=>x.layers?.includes("organizations")).length,research:inScope.filter(x=>x.layers?.includes("research")).length,datasets:inScope.filter(x=>x.layers?.includes("datasets")).length};
      for(const [key,count] of Object.entries(layerCounts)){const label=layerInput(layerBox,key);if(label&&!label.querySelector("small")){const badge=document.createElement("small");badge.textContent=count;badge.setAttribute("aria-label",count+" mapped references");label.append(badge)}}
      const selected=Object.entries(atlasState.layers).filter(([,on])=>on);
      const mapKeys=["projects","organizations","research","datasets"];
      const allSelected=mapKeys.every(key=>atlasState.layers[key])&&(!(atlasState.mapRoutes||[]).length||atlasState.layers.routes);
      const layerPreset=selected.length===1&&selected[0][0]==="projects"?"projects":selected.length===3&&["organizations","research","datasets"].every(key=>atlasState.layers[key])&&!atlasState.layers.projects?"knowledge":allSelected?"all":null;
      presets.querySelectorAll("[data-atlas-layer-preset]").forEach(button=>button.setAttribute("aria-pressed",String(button.dataset.atlasLayerPreset===layerPreset)));
      layerBox.replaceChildren(presets,groups);
      groups.append(delivery,knowledge);
      if(optional.childElementCount)layerBox.append(optional);
    }
    const frame=card.querySelector(".atlas-map-frame"),legend=frame?.querySelector(".atlas-map-legend"),foot=card.querySelector(".atlas-map-foot");
    if(legend&&foot){
      const contents=[...legend.children];
      const routes=contents.find(x=>x.textContent.includes("Verified route geometry only"));if(routes&&!atlasState.mapRoutes?.length)routes.remove();
      if(!legend.dataset.outsideCanvas){
        legend.dataset.outsideCanvas="true";
        const summary=document.createElement("summary");summary.textContent="Map key & location accuracy";
        const items=document.createElement("div");items.className="atlas-map-legend-items";
        while(legend.firstChild)items.append(legend.firstChild);
        const details=document.createElement("details");details.className="atlas-map-legend";details.append(summary,items);legend.replaceWith(details);foot.before(details);
      }
    }
    updateRegionStatus();
  }
  function enhanceAll(){document.querySelectorAll(".atlas-map-card").forEach(enhanceMap)}
  function addStudioEntry(){
    const archive=document.querySelector(".atlas-visual-archive");if(!archive||archive.querySelector(".atlas-studio-cta"))return;
    const panel=document.createElement("div");panel.className="atlas-studio-cta";panel.innerHTML='<div><b>Take an idea into a planning scenario</b><span>Test land, access and climate trade-offs in the interactive Planning Studio.</span></div><button type="button" class="atlas-button primary">Open Planning Studio ↗</button>';
    panel.querySelector("button").addEventListener("click",()=>{state.module="Q";render()});archive.append(panel);
  }
  window.atlasPolishEnhance=function(){enhanceAll();addStudioEntry()};
  enhanceAll();addStudioEntry();
  document.addEventListener("change",event=>{if(event.target.matches("[data-atlas-layer]")){savePreferences();document.querySelectorAll("[data-atlas-layer-preset]").forEach(button=>button.setAttribute("aria-pressed","false"))}});
  document.addEventListener("click",event=>{
    const regionButton=event.target.closest("[data-atlas-region-preset]");
    if(regionButton){
      atlasState.regionScope=regionButton.dataset.atlasRegionPreset;atlasState.mapMode="map";
      if(atlasState.regionScope==="india"){atlasState.zoom=4;atlasState.mapCenterX=719;atlasState.mapCenterY=211}
      else{atlasState.zoom=1;atlasState.mapCenterX=500;atlasState.mapCenterY=250}
      savePreferences();atlasRefreshMap();return;
    }
    const button=event.target.closest("[data-atlas-layer-preset]");if(!button)return;
    const preset=button.dataset.atlasLayerPreset;
    const next=preset==="projects"?{projects:true,organizations:false,research:false,datasets:false,routes:!!atlasState.mapRoutes?.length}:preset==="knowledge"?{projects:false,organizations:true,research:true,datasets:true,routes:false}:{projects:true,organizations:true,research:true,datasets:true,routes:!!atlasState.mapRoutes?.length};
    Object.assign(atlasState.layers,next);document.querySelectorAll("[data-atlas-layer]").forEach(input=>input.checked=!!atlasState.layers[input.dataset.atlasLayer]);
    document.querySelectorAll("[data-atlas-layer-preset]").forEach(item=>item.setAttribute("aria-pressed",String(item===button)));
    savePreferences();atlasRefreshMap();
  });
  document.addEventListener("click",event=>{
    const zoom=event.target.closest("[data-atlas-zoom]");if(!zoom)return;
    if(zoom.dataset.atlasZoom==="india"){
      atlasState.regionScope="india";
      if(atlasState.mapMode==="globe"){atlasState.zoom=4;atlasState.rotateLon=78;atlasState.rotateLat=25}
      else{atlasState.zoom=4;atlasState.mapCenterX=719;atlasState.mapCenterY=211}
      savePreferences();
    }else if(zoom.dataset.atlasZoom==="reset"){
      atlasState.regionScope="world";savePreferences();
    }else if(zoom.dataset.atlasZoom==="map"||zoom.dataset.atlasZoom==="globe"){
      if(atlasState.regionScope==="india"){
        atlasState.zoom=4;
        if(zoom.dataset.atlasZoom==="globe"){atlasState.rotateLon=78;atlasState.rotateLat=25}
        else{atlasState.mapCenterX=719;atlasState.mapCenterY=211}
      }
      savePreferences();
    }
  },true);

  /* Compact, source-aware place preview: one accuracy note, counts and a few useful links. */
  window.atlasMapPopup=function(feature){
    const popup=document.querySelector(".atlas-map-popup");if(!popup)return;
    const counts=feature.counts||{},projects=(feature.project_items||[]).slice(0,2),photo=atlasCityPhotoMarkup(feature.id,feature.name,"popup");
    const isDataset=feature.type==="dataset_cluster";
    const precision=isDataset?"Approximate catalogue extent":String(feature.precision||"Location precision not stated").replace(/^city\s*/i,"");
    const accuracy=isDataset?"Bounding-box centre; not the data footprint.":"City reference only; the project site is not confirmed."; 
    let related="";
    if(projects.length){
      const rows=projects.map(project=>'<li><button type="button" class="atlas-map-project-link" data-atlas-action="open-map-project" data-id="'+esc(project.project_id)+'"><span>'+esc(project.title)+'</span><small>'+esc(project.sector||"Planning project")+' · '+esc(project.status||"Status not stated")+'</small></button></li>').join("");
      related='<p class="atlas-kicker atlas-map-related-heading">Projects in this place</p><ul class="atlas-map-project-list">'+rows+'</ul>';
    }
    if(isDataset){const titles=(feature.dataset_titles||[]).slice(0,2);if(titles.length)related+='<p class="atlas-map-popup-note">Example datasets: '+titles.map(esc).join(" · ")+(Number(counts.datasets||0)>titles.length?" · +"+(Number(counts.datasets)-titles.length)+" more":"")+'</p>'}
    const stats=[ ["Projects",counts.projects], ["Agencies",counts.organizations], ["Research",counts.research], ["Data",counts.datasets] ].filter(([,value])=>Number(value)>0).map(([label,value])=>'<span><b>'+label+'</b>'+Number(value)+'</span>').join("");
    popup.setAttribute("tabindex","-1");
    popup.innerHTML='<button type="button" class="atlas-map-popup-close" data-atlas-action="close-map-popup" aria-label="Close map details">×</button>'+photo+'<p class="atlas-kicker">'+(isDataset?"Spatial-data cluster":"Place & linked evidence")+'</p><h3>'+esc(feature.name||"Map feature")+'</h3><p class="atlas-map-popup-precision">'+esc(precision)+'</p><p class="atlas-map-popup-note">'+esc(accuracy)+'</p>'+(stats?'<div class="atlas-map-popup-counts" aria-label="Linked record counts">'+stats+'</div>':'')+related+(feature.source_url?atlasEvidenceLink(feature.source_url,"Open source ↗"):"")+'<button type="button" class="atlas-button primary" data-atlas-action="open-map-feature" data-type="'+(isDataset?"dataset-cluster":"place")+'" data-id="'+esc(feature.id)+'">Open full record</button>';
    popup.hidden=false;popup.querySelector(".atlas-map-popup-close")?.focus();
  };
})();
