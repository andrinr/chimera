"""Build each starter reference, map and expansion-only pack from the shared catalog."""
import csv,json,io,zipfile,collections,re
from bed_view import render
from math import sin,cos,pi
from pathlib import Path
from formats import resolve,inventory,root
from forces import affinity,needs,words,side,stations
from roster import heroes,mods,bond
from effects import effect_text
import reference
import paint_guide
out=root/'Guide/dist'
def field(v,small=False,interactive=False):
    rows=[];pts=[]
    for r in range(9):
        for c in range(7-r%2):
            k=len(pts);pts.append((c,r))
            if k not in v['cells']:continue
            q=min(k,58-k)
            code='N' if q==3 else 'IN' if r in (1,7) else 'S' if q==v['outer'] or k==29 else '≈' if q in v['water'] else '▲' if q in v['mountain'] else 'ϟ' if q==v['spark'] else '+' if q==v['spring'] else ''
            x=(2*c+r%2-6)*22;y=27+r*22*3**.5
            points=' '.join(f'{x+24.9*sin(i*pi/3):.2f},{y+24.9*cos(i*pi/3):.2f}' for i in range(6))
            color={'N':'#23786e' if r==0 else '#ab4725','IN':'#3c857d' if r==1 else '#ba5d39','S':'#f8c267','≈':'#d4e5ee','▲':'#cbd1d8','ϟ':'#f8c267','+':'#f8c267','':'#f4f5f6'}[code]
            if interactive:
                title={'N':'Nexus','IN':'Entry','S':'Seal','≈':'Water','▲':'Mountain','ϟ':'Spark','+':'Spring','':'Plain'}[code]
                rows.append(f'<g role="button" tabindex="0" data-cell="{k}" data-tile="{title}" aria-label="Row {r+1}, {title}, tile {k+1}">')
            rows.append(f'<polygon points="{points}" fill="{color}" stroke="#506358" stroke-width=".7"/><text x="{x}" y="{y+5}" fill="{"white" if code in ("N","IN") else "#142e31"}" font-size="15">{code}</text>')
            if interactive:rows.append('</g>')
    w=max(v['widths'])*44+6
    return f'<svg viewBox="{-w/2} 0 {w} 359" role="{"group" if interactive else "img"}" aria-label="{v["name"]} starting map" font-family="system-ui" font-weight="700" text-anchor="middle">'+''.join(rows)+'</svg>'
books=[]
def generate():
 books.clear()
 html=''
 previous=collections.Counter()
 for idx,v in enumerate(resolve()):
    name=v['name'];play=f'replay.html?play=1&amp;format={name.lower()}';watch=f'replay.html?match={5+idx}'
    inv=inventory(v);add=inv-previous;assert previous+add==inv;previous=inv
    rows=list(csv.DictReader((out/f'{name}.csv').open()))
    assert sum(int(r['Quantity']) for r in rows)==sum(add.values())
    b=json.loads((root/f'Checks/{name}.json').read_text())
    times=list(csv.DictReader((root/f'Checks/{name}-times.csv').open()))
    printers={'A1':['White'],'P1 / X1':['Teal','Copper','Gold']}
    archive=out/(name+'.zip')
    with zipfile.ZipFile(archive) as z:
        assets={k.removeprefix(name+'/'):z.read(k) for k in z.namelist() if k.endswith('.stl') or k.split('/')[-1] in ('Read-me.txt','Print-list.csv')}
    assert {k for k in assets if k.endswith('.stl')}=={q['plate'] for q in times}
    eta=[];jobs='';grams=0
    for printer,inks in printers.items():
        queue=sorted([q for q in times if q['plate'].split('/')[0] in inks],key=lambda r:(inks.index(r['plate'].split('/')[0]),r['plate']))
        t=sum(int(q['seconds'])+600 for q in queue)/3600;eta.append(t)
        jobs+=f'<h4>{printer} · {t:.1f} hours</h4><ol>'
        for q in queue:
            g=int(q['mm'])*.00298;grams+=g
            tag=q['plate'];img='art/'+tag[:-4].replace('/','-')+'.png'
            render(assets[tag],out/img,tag.split('/')[0])
            assets[img]=(out/img).read_bytes()
            count=sum(int(r['Quantity']) for r in rows if r['Plate']==tag)
            jobs+=f'<li><details><summary>{tag} &nbsp; {int(q["seconds"])/3600:.1f} h · {g:.0f} g · {count} pieces</summary><img src="{img}" width="380" style="max-width:100%;height:auto"></details></li>' 
        jobs+='</ol>'
    n=len(times);pitch=len(v['cells']);drafts=v['drafts'];hp=v['health']
    playlinks=f'<a href="{play}">Play {name} ↗</a> <a href="{watch}">Watch a match ↗</a>'
    dl='Medium upgrade' if idx else 'Mini set'
    msg=('Keep the whole Mini set. Add 18 tiles, 4 creatures, 6 upgrades and their hardware. Reset both Nexuses to 11.' if idx else 'Start here. Two players can finish a complete game with this set. Each Nexus starts at 7.')
    line=f'{pitch} tiles · {len(v["creatures"])} creatures · {len(v["upgrades"])} upgrades'
    caption=f'{sum(add.values())} parts · {n} plates · {max(eta):.1f} h · {grams:.0f} g'
    html+=f'''<article>{field(v,True)}<small>{"02 / Expansion" if idx else "01 / Starter"}</small><h3>{name}</h3><div class="numbers">{line}</div><p>{msg}</p><p>{drafts} drafts · {b["median"]:.0f} rounds in the median bot game<br>{caption} {"extra" if idx else ""}</p>
    <div><a class="btn" href="{name}.html">Setup &amp; roster ↗</a><a class="quiet" href="{play}">Play ↗</a><a class="quiet" href="{name}.zip">{dl} ↓</a></div></article>'''
    people='';equipment=''
    for i in v['creatures']:
        title,a,h,slots,effect=heroes[i-1];a,h=v['stats'].get(str(i),(a,h))
        effect=effect_text('units',i,True)
        assert title in b['draftWin']
        people+=f'<tr><td><a href="Workshop.html?model={i}&amp;format={name.lower()}">{title}</a><br><small>{words(affinity[i-1])}</small></td><td>{a} / {h}</td><td>{slots}{" + side" if i in stations else ""}</td><td>{effect}</td></tr>'
    for i in v['upgrades']:
        title,effect=mods[i-1]
        effect=effect_text('parts',i,True)
        if not idx:effect=effect.replace('an enemy lock, pull or swap','an enemy swap')
        equipment+=f'<tr><td>{title}{" ★" if i in bond else ""}</td><td>{"Side" if i in side else "Top"}</td><td>{words(needs[i-1])}</td><td>{effect}</td></tr>'
    rates=' · '.join(f'{k} {z:.1f}%' for k,z in b['draftWin'].items())
    action_list=''.join(f'<li><b>{title}</b> · {rule}</li>' for title,_,rule,_ in reference.ACTIONS)
    page=f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Chimera / {name}</title>
<style>*{{box-sizing:border-box}}body{{margin:0;background:#f6fafc;color:#142e48;font:16px/1.55 system-ui}}main{{width:min(92%,1040px);margin:auto;padding:35px 0 64px}}h1,h2{{font:700 40px/1.12 ui-monospace;margin:26px 0 12px;letter-spacing:-.04em}}h2{{font-size:32px}}a{{color:#136860;font-weight:600}}nav{{display:flex;flex-wrap:wrap;gap:20px}}header{{display:grid;grid-template-columns:1.35fr 1fr;align-items:center;gap:5%}}svg{{width:100%;max-height:460px}}.scroll{{overflow:auto}}table{{border-collapse:collapse;width:100%;font-size:14px}}td,th{{text-align:left;vertical-align:top;padding:9px;border-bottom:1px solid #b4c3bf}}td:first-child{{min-width:120px;font-weight:bold}}td:nth-child(2),td:nth-child(3){{white-space:nowrap}}td:last-child{{min-width:230px}}small{{font-weight:400}}section{{margin-top:34px;padding:6px 0;border-top:2px solid #1c6354}}li{{margin-bottom:6px}}@media(max-width:660px){{header{{display:block}}}}@media print{{nav{{display:none}}body,table{{background:white;font-size:10pt}}main{{width:100%;padding:0}}tr{{break-inside:avoid}}h2{{break-after:avoid}}.scroll{{overflow:visible}}svg{{max-height:310px}}}}</style>
<main><nav><a href="index.html#formats">← Chimera</a>{playlinks}<a href="{name}.zip">{dl} ↓</a></nav>
<header><div><h1>Chimera / {name}</h1><strong>{line}</strong><p>{msg}</p><p>Use the map on this sheet. Set out nine centered rows of {", ".join(map(str,v['widths']))} tiles. Join the angled edges from above. Put the two Nexus towers on plain tiles marked N. Leave the IN rows for deployment. S marks a seal, ≈ water and ▲ mountains. Set sparks ϟ and springs + on plain tiles.</p>
<p>Give each player {"2 sparks" if idx else "1 spark"}, one sleeve and one reserve ring. Keep a ring for Sola{" and one for Shield Fan. Keep two lock markers for Burr" if idx else ""}. Seat each white body on a base in its owner’s color. Teal belongs to North and copper to South. Match both dials to the base. Gold marks the seals and pickups. North takes the Draft Priority marker. The roster below gives the starting dials for this format.</p></div>{field(v)}</header>
<h2>Optional paint</h2><p>Use the enclosed Paint.html to pick out two features on each white body. Keep all sockets and moving surfaces clear.</p><h2>Printed marks</h2><p>Find the main effect above the dials, on the face of a top clip or on a side rotor. A triangle means Act. On bodies and top clips, dots give the amount. Side rotors show the effect without an amount. For example, Yarrow’s cross and two dots mean Heal 2, while Regrowth has the same cross with one dot. Smaller force marks show compatibility. Check the tables below for timing, costs and targets.</p>
<section><h2>Playing a round</h2><p><b>One turn uses one ready creature.</b> With two each, you normally take four alternating turns in a round. For a shorter table reference, open Quick-rules.html.</p><ol>
<li><b>Refresh and draft.</b> North leads odd rounds. South leads even rounds. Ready all survivors and reset side tools. Reset each player to {"2 sparks" if idx else "1 spark"} plus unused pickups from the last round only. Keep new pickups separate and spend those last. A pickup can be spent after collection through the end of the following round. Leave unclaimed pickups in place. Through round {drafts}, pick one creature each, leader first, then one upgrade each in reverse order.</li>
<li><b>Deploy and equip.</b> Leader first, put your recruit on a free friendly IN tile. If all are full, use the nearest open land to your Nexus. Attach one new or saved upgrade to any compatible ally, or save them all. From round {drafts+1}, skip drafting and equipping. Once per player, if you start a round out of creatures, return your reserve ring to deploy an undrafted creature. The leader chooses first.</li>
<li><b>Take turns.</b> The player without the Draft Priority marker starts. Pick a ready creature. Stay or move through up to two empty legal hexes (Orun normally moves one). Choose one action below. Turn the creature sideways{" unless it readied itself" if idx else ""}. Alternate until all are spent. If your opponent runs out of turns, keep going.</li>
<li><b>Score at dusk.</b> Resolve Regrowth, then Sola’s return. {"Remove locks. " if idx else ""}Each occupied seal deals 1 damage to the opposing Nexus. Score both sides together. If both survive, pass the Draft Priority marker. There is no round limit.</li></ol>
<p><b>Victory.</b> Bring the enemy Nexus to zero. A direct strike deals at most 1 unless you hold a seal. Raise your crown when your opponent holds a seal. Lower it when they lose their last one. A direct hit to zero wins immediately. Both Nexuses falling together or an empty field with both reserves spent give a draw.</p></section>
<section><h2>Choose one action</h2><ul>{action_list}</ul></section>
<section><h2>During a turn</h2><p><b>Costs.</b> Dash, a triangle Act or a spark-marked reaction costs 1. Pay before resolving. Saves are free. <b>Terrain.</b> Enter water with Nature, Swift Limbs or Wings. Enter mountains with Stone, Hooked Tail or Wings. Only the active creature collects a pickup on its final hex. Take 1 spark or heal up to 2 Vitality at a spring. Leave the spring if healthy.</p>
<p><b>At zero Vitality.</b> At 0 or −1, you may discard {"an unlocked" if idx else "a"} fitted upgrade to stay at 1. Discard {"an unlocked" if idx else "a"} Second Heart to survive at 2 even below −1. Otherwise remove the creature and leave its remaining parts on the hex. Either player can salvage them.</p>
<p><b>Timing.</b> A shifted ally keeps its turn status.</p>
<p>Use Echo Bell or Cairn before a Pass or Nexus strike. For other actions, use Cairn afterward if he survives. Count seals at impact. A free step by Kite comes later. A reaction costs no turn. Used markers, locks and turned rotors stay with dropped parts. Reset once-per-round uses only at refresh.</p></section>
<section><h2>Creatures</h2><div class="scroll"><table><tr><th>Name</th><th>Atk / Vit</th><th>Mounts</th><th>Ability</th></tr>{people}</table></div></section>
<section><h2>Upgrades</h2><p>Match every listed force to the creature. Common fits any host. Rotate a side tool a quarter turn when used. Tessel shares ★ traits. From draft 2, once per game per player, use a normal fit to graft a top clip on an older ally. The new recruit must provide the one missing force. Retire the sleeve when the clip leaves.</p><div class="scroll"><table><tr><th>Part</th><th>Mount</th><th>Needs</th><th>Effect</th></tr>{equipment}</table></div></section>
<section><h2>{dl} print plan</h2><strong>{caption}</strong><p>{"These files contain only the additions to Mini." if idx else "Print this pack alone first."} Use 100% scale, a 0.4 mm nozzle and 0.16 mm layers. Check overhangs and supports in the slicer before starting. The case and samples are separate. <a href="{name}.csv">Parts list ↓</a></p>
{jobs}<p>Allow {n-2} plate changes after startup. Keep white on the A1. On the P1 or X1, print teal and copper{" for this expansion" if idx else ", then gold for the seals and pickups"}. Estimated times include ten minutes per job for handling, with no supports, retries or assembly. See <a href="index.html#base">assembly</a> and <a href="index.html#jigsaw">tile fitting</a>.</p></section>
</main></html>'''
    books.append((v,b,jobs,caption,n,sum(inv.values())))
    local=re.sub(r'<nav>.*?</nav>', '',page)
    local=re.sub(r'<a href="[^"]+">(.*?)</a>',r'\1',local)
    local=local.replace('Parts list ↓','See the enclosed Print-list.csv.').replace('See assembly and tile fitting.', 'Print every plate once. For illustrated assembly use the main Chimera guide.')
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
        for k,data in assets.items():z.writestr(name+'/'+k,data)
        z.writestr(name+'/Start-here.html',local)
        z.writestr(name+'/Paint.html',paint_guide.sheet(v['creatures']))
        quick=reference.file(v)
        z.writestr(name+'/Quick-rules.html',quick)
        (out/(name+'-rules.html')).write_text(quick)
    print(name,caption)
 return html
if __name__=='__main__':generate()
