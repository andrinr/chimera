// Estimates only. No machine files are saved or sent.
import fs from 'node:fs'
import path from 'node:path'
import {pathToFileURL} from 'node:url'
import {execFileSync} from 'node:child_process'
const source=process.env.SLICER_JS||'../../work/slice/package/engine/index.js'
const {createSlicer}=await import(pathToFileURL(path.resolve(source)))
const engine=await createSlicer(),dir=process.env.STUDY_DIR?process.env.STUDY_DIR+'/':'Guide/dist/',zip=dir+'Element-plates.zip'
const jobs=Object.keys(JSON.parse(fs.readFileSync((process.env.STUDY_DIR||'Checks')+'/footprints.json')))
console.log('plate,layers,mm,seconds,extrusion,travel,layer,speed')
for(let job of jobs){
 const raw=execFileSync('unzip',['-p',zip,job],{maxBuffer:60000000})
 const fine=/Detail/.test(job),dial=job.includes('Field')
 const speed=fine?86:dial?112:148,lh=fine?.16:.20
 const cfg={layer_height:lh,first_layer_height:.20,line_width:.45,wall_loops:3,infill_density:.15,nozzle_diameter:.4,filament_diameter:1.75,bed_width:220,bed_depth:220,brim_width:0,enable_support:false,print_speed:speed,first_layer_speed:35,travel_speed:300,z_hop:.18}
 const r=engine.slice(raw,cfg),s=r.stats
 if(!s.layers||s.over_bed||!(s.time_estimate>0)||!r.gcode.includes('print='+speed+' first=35 travel=300'))throw Error(job)
 console.log([job,s.layers,s.filament_mm.toFixed(0),Math.ceil(s.time_estimate),Math.ceil(s.time_extrude),Math.ceil(s.time_travel),lh,speed].join(','))
}
engine.dispose()
