import { readFileSync, writeFileSync } from "fs";
import { geoNaturalEarth1, geoPath } from "d3-geo";
import { feature } from "topojson-client";
const topo = JSON.parse(readFileSync("node_modules/world-atlas/land-110m.json"));
const land = feature(topo, topo.objects.land);
// drop Antarctica (everything south of -58)
land.features.forEach((f) => { f.geometry.coordinates = f.geometry.coordinates.filter((poly) => Math.max(...poly[0].map((p) => p[1])) > -58); });
const proj = geoNaturalEarth1().fitExtent([[30, 70], [1250, 700]], land);
const path = geoPath(proj).digits(1);
const d = path(land);
const C = { seoul: [126.98, 37.57], tokyo: [139.69, 35.69], beijing: [116.4, 39.9], manila: [120.98, 14.6], jakarta: [106.85, -6.2], bangkok: [100.5, 13.75], sydney: [151.2, -33.87], la: [-118.24, 34.05], nyc: [-74.0, 40.71], mexico: [-99.13, 19.43], saopaulo: [-46.63, -23.55], london: [-0.13, 51.5], paris: [2.35, 48.86], helsinki: [24.94, 60.17], lagos: [3.38, 6.52], cairo: [31.24, 30.04], mumbai: [72.88, 19.08], toronto: [-79.38, 43.65], santiago: [-70.67, -33.45], moscow: [37.6, 55.75], dubai: [55.27, 25.2], nairobi: [36.82, -1.29], lima: [-77.04, -12.05], johannesburg: [28.05, -26.2], berlin: [13.4, 52.52] };
const cities = {}; for (const k in C) cities[k] = proj(C[k]).map((v) => Math.round(v * 10) / 10);
writeFileSync("../wb/worldmap.js", "// Natural Earth land outline (public domain, via world-atlas), projected to the 1280x720 frame.\nconst WORLD = " + JSON.stringify({ land: d, cities }) + ";\n");
console.log(d.length, cities.seoul, cities.la);
