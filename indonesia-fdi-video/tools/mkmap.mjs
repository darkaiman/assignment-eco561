import fs from 'fs';
import * as topo from 'topojson-client';
import {geoMercator, geoPath} from 'd3-geo';
const world=JSON.parse(fs.readFileSync('node_modules/world-atlas/countries-50m.json'));
const fc=topo.feature(world, world.objects.countries);
const byName=n=>fc.features.find(f=>f.properties.name===n);
const ids=['Indonesia','Malaysia','Vietnam','Thailand','Philippines','Singapore','Brunei','Cambodia','Laos','Myanmar','Timor-Leste','Papua New Guinea','Australia','China','Taiwan'];
const out={};
function view(key, fitFeature, W, H, pad, extra){
  const proj=geoMercator().fitExtent([[pad,pad],[W-pad,H-pad]], fitFeature);
  const path=geoPath(proj).digits(1);
  const countries={};
  for(const n of ids){const f=byName(n); if(f){const d=path(f); if(d) countries[n]=d;}}
  const pts={};
  for(const [k,[lat,lon]] of Object.entries(extra)) pts[k]=proj([lon,lat]).map(v=>+v.toFixed(1));
  out[key]={W,H,countries,pts};
}
const P={Jakarta:[-6.2088,106.8456],Karawang:[-6.3227,107.3376],Cikarang:[-6.2615,107.1528],Morowali:[-2.82,122.17],HoChiMinh:[10.82,106.63],Hanoi:[21.03,105.85],Seoul:[37.56,126.98]};
view('indo', byName('Indonesia'), 1920,1080, 110, P);
view('sea', {type:'FeatureCollection',features:[byName('Indonesia'),byName('Vietnam')]}, 1920,1080, 90, P);
// detail panel: Indonesia in a 1040x760 panel
view('indo_panel', byName('Indonesia'), 1040,700, 30, P);
view('sea_panel', {type:'FeatureCollection',features:[byName('Indonesia'),byName('Vietnam')]}, 1040,760, 30, P);
fs.writeFileSync('map.json', JSON.stringify(out));
console.log(Object.keys(out.indo.countries), out.indo.pts, out.sea_panel.pts);
