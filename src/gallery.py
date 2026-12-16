"""Guide sections that depend on generated models or slicing results."""
from roster import tales,heroes
from forces import body_force
import json,zipfile
from html import escape
looks=[
('Three eggs ride between the plates of a low, six-legged nursery.','slate legs'),
('A hooked beak hangs below the three crown tines that count Veyr’s gains.','ivory beak'),
('The bridge piers and honeycomb eyes echo the joints that connect the hive.','teal brow'),
('A wide frog mouth cups the last call Pip heard across the river.','copper lower lip'),
('Two looping tendrils let Twill hitch a ride like a knot of riverweed.','ivory tips'),
('Four heavy feet leave tracks across the ford. A furnace glows behind the grille.','copper lintel'),
('A small tick carries an oversized clamp that can jam a moving part.','teal bud'),
('Hollow curved horns whistle to the ally following Cairn along the ledge.','slate cheeks'),
('Two tall wings split like flames above a breast of new leaves.','teal chest'),
('The broad scoop leans to one side to gather salvage.','slate scoop'),
('Fluted gills frame a whale’s jaw, wide enough to turn the river.','teal gills'),
('A single eye rises on a stalk. Close its shutter after lending an ally a turn.','teal outer hood'),
('A split canopy grows from the stone roots that bring water uphill.','slate roots'),
('Four open wings leave a false outline when Kite darts away.','copper eyes'),
('Stacked coils anchor the hook that pulls a rival from the pass.','ivory tail tip'),
('A seated jackal guards a seal, ears raised and tail curled close.','slate haunches')]
def gallery():
    ink={1:'Copper',2:'Teal',4:'Slate',8:'Ivory'}
    content=''
    for m in range(4):
        names=', '.join(n for n,t in tales[4*m:4*m+4])
        content+=f'<div id="set{m}" class="bodySet"'+(' hidden' if m else '')+f'><img src="art/row{m+1}.png" loading="lazy" width="1240" height="474" alt="{names}"><div class="bodyNotes">'
        for k in range(m*4,m*4+4):
            desc,paint=looks[k]
            content+=f'<div><small>{k+1:02} · White</small><h4><a href="Workshop.html?model={k+1}">{tales[k][0]} ↗</a></h4>{desc}</div>'
        content+='</div></div>'
    return content
def plates(plan):
    content='<div class="queues">'
    for q in plan:
        content+=f'<div><h3>{q["printer"]} · {q["elapsed"]:.1f} h</h3>'
        for i,p in enumerate(q['queue'],1):
            name=p['name'][:-4]
            parts=' · '.join(f'{v} × {escape(k)}' for k,v in p['counts'].items())
            content+=f"""<details class="bed"><summary><i style="background:{dict(White='#f1f4f8',Gold='#edb844',Slate='#526f82',Teal='#41917f',Ivory='#f1d7a6',Copper='#e17c45')[name.split('/')[0]]}"></i>{i:02} &nbsp;{name.replace('/', ' / ')}<b>{p['hours']:.1f} h</b></summary>
<img src="{p['image']}" alt="220 mm print bed for {name}" width="550" height="550" loading="lazy">
<b>{float(p['layer']):.2f} mm layer · {p['grams']:.0f} g · {sum(p['counts'].values())} pieces</b><p>{parts}</p></details>"""
        content+='</div>'
    return content+'</div>'
def samples(base,dist):
    parts='Map/Plain Map/Hatchling Map/Spark Base/Axle Base/Dial ElementBodies/03-Tessel Rail/Shoe Rail/Pin Rail/01-Wings Elements/07-Armor ElementTest/Locator Case/Check'
    with zipfile.ZipFile(dist/'First-fit.zip','w',zipfile.ZIP_DEFLATED) as z:
        for part in parts.split():z.write(base/'STL'/(part+'.stl'),part+'.stl')
        z.writestr('Try these first.txt','''CHIMERA 0.15    /    Before the production run
Use the intended machine, filament and layer profile at 100% in mm. Start with a plain hex and an axle. Check all four seats and lift the base by hand. The tile should stay down. Try the Hatchling and spark separately in the center.
Print Dial twice and everything else once. Print both dials and the axle in your team color. Put Vitality below Attack. Print the remaining parts in white. Test Tessel on top, the Armor clip and the Locator in an empty top slot separately. The Locator checks clearance only. It stands in for a tip of the travel grid. It should slide freely with no pressure.
Fit Armor at the front of Tessel. Pass the pin through Wings into the shoe. Allow 0.3 mm on each rotor face. Secure only the fixed tip in the shoe after testing. With both hooks down, press the module into the socket from the side. Once the tip bond sets, grip the hub and plate and pull straight out. Leave the top upgrade installed. Repeat ten times. Try 50 quarter turns. Check the base in the case sample. See the illustrated assembly guide for orientation. The sample parts are extra when printing complete production plates. Inspect all supports, especially the sockets and projecting body details.''')
