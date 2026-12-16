// Inspect toolpaths numerically. Never retain or send G-code.
import fs from 'node:fs'
import path from 'node:path'
import {pathToFileURL} from 'node:url'
const source=process.env.SLICER_JS||'../../work/slice/package/engine/index.js';
const {createSlicer}=await import(pathToFileURL(path.resolve(source)))
const profile={layer_height:0.20,first_layer_height:.20,line_width:.45,wall_loops:3,infill_density:.15,nozzle_diameter:.4,filament_diameter:1.75,bed_width:220,bed_depth:220,enable_support:false,brim_width:0}
const slicer=await createSlicer()
console.log("part,layers,segments,filament_mm,over_bed")
for(let f of process.argv.slice(2)){
 let r=slicer.slice(fs.readFileSync(f),profile),s=r.stats;
 console.log([f,s.layers,s.path_segments,s.filament_mm.toFixed(2),s.over_bed].join(','))
 if(!s.layers||!s.path_segments||s.over_bed)process.exitCode=1
 if(process.env.SHOW)console.error(r.gcode.slice(0,1200))
}
slicer.dispose()
