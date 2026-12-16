from rounds import timeline
import paint_guide
from reference import sheet,svg
from effects import keyword_script,print_script,icons
"""Build two views of the same handbook from the simulation and print manifests."""
from editions import field,root,out
from forces import affinity,needs,words,side,stations,fits
from roster import heroes,mods,bond,tales
from html import escape
from skill_report import skill_report
from decision_report import decision_report
from draft_report import draft_report
from box_guide import diagram
import json
g=root/'Guide'
def img(key,alt):
    return f'<img src="art/glaze/{key}.png?v=23" loading="lazy" alt="{escape(alt)}">'
def combinations(slug):
    items=[
        ('relay',3,18,'Tessel + Swift Limbs','Share','Borrow a step',
        'Leave Tessel at C4 beside Orun at B3. Activate Orun first. Tessel shares Swift Limbs ★, so Orun can reach the seal at D3 in two steps.',
        'Move Tessel away first and Orun loses the extra step. Check who is adjacent when the move begins.',
        [('try','Move Orun')]),
        ('bell',11,40,'Keel + Echo Bell','Shift','Turn 1 damage into 4',
        'Fit the Bell on Keel’s side. Three empty top sockets give Keel 4 Attack. Move to H3 and strike the Nexus. Ring the Bell to shift Tessel from G4 onto the seal at F4 before counting damage.',
        'As South, move Orun from G5 to F4 one turn earlier. With that seal blocked, the same strike deals just 1.',
        [('try','Strike as North'),('defend','Defend as South')])]
    if slug=='medium':
        items.append(('repeat',12,7,'Iri + Burr','Ready','Lock two parts in a round',
        'On board 499, Burr Dashed to E3 in round 1 and kept the spark there. North starts round 2 with three. Burr spends one to lock Orun’s Fangs. Spend another with Iri at E3 to ready Burr. South goes next.',
        'After Orun hits Burr, spend the saved spark to lock Yarrow’s Regrowth before dusk. Without that pickup Burr could still battle, but Yarrow could heal.',
        [('try','Ready Burr'),('lock','Try the second lock')]))
    blocks=''
    for key,a,b,title,word,goal,setup,reply,options in items:
        url='replay.html?pair='+slug+'-'+key
        links=''
        for point,label in options:
            params='south' if point=='defend' else 'north&amp;try=1'
            links+=f'<a href="{url}&amp;point={point}&amp;seat={params}">{label} ↗</a>'
        blocks+=f'''<article><div>{img('card'+str(a),'')}<b>+</b>{img('card'+str(b),'')}</div>
            <small>{title}</small><h4>{goal}</h4><p><span data-word="{word}">{word}</span> {setup}</p>
            <p>{reply}</p><footer>{links}<a href="{url}">Watch from round 1 ↗</a></footer></article>'''
    return f'''<div id="pairs"><small>Practice · Board 0</small><h3>Plan a combination</h3>
    <p>Each example starts with a legal draft. Take over just before the decision, change the move or confirm it, then play out the result.</p>
    <div class="pairGrid">{blocks}</div></div>'''
def cards(v):
    slug=v['name'].lower()
    result=''
    for unit in [True,False]:
        for i in v['creatures' if unit else 'upgrades']:
            if unit:
                title,a,h,n,effect=heroes[i-1]
                effect=v['abilities'].get(str(i),effect)
                a,h=v['stats'].get(str(i),(a,h))
                kind='creature'
                stat=''.join(f'<span class="cardMeter"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="{icon}"/></svg>{key}<span aria-hidden="true">'+''.join('<i class="full"></i>' if j<val else '<i></i>' for j in range(cap))+f'</span>{val}</span>' for key,val,cap,icon in [('Attack',a,7,icons()['Attack']),('Vitality',h,8,'M12 21 3 12C-2 5 7 0 12 7c5-7 14-2 9 5z')])
                sub=f'{n} top'+(' + 1 side' if i in stations else '')
                force=affinity[i-1]
                matches=[(i,j,mods[j-1][0]) for j in v['upgrades'] if fits(i,j)]
                story=f'<p><i>{tales[i-1][1]}</i></p>'
            else:
                title,effect=mods[i-1]
                if i in bond:title+=' ★'
                kind='side' if i in side else 'top'
                stat=['Movement','Defense','Offense','Support'][(i-1)//6]
                sub='Side socket' if i in side else 'Top clip'
                force=needs[i-1]
                matches=[(j,i,heroes[j-1][0]) for j in v['creatures'] if fits(j,i)]
                story=''
            links=''.join(f'<a href="Workshop.html?model={host}&amp;part={part}&amp;format={slug}">{label} ↗</a>' for host,part,label in matches)
            key=i if unit else i+16
            model=i if unit else i+24
            result+=f'''<article data-key="{i}" data-kind="{kind}" data-force="{force}"{'' if unit else ' hidden'}>
            <a class="portrait" href="Workshop.html?model={model}&amp;format={slug}">{img('card'+str(key),title)}<span>3D ↗</span></a>
            <div class="bio"><small>{stat}{'' if unit else ' &nbsp; / &nbsp; '}{sub}</small><h3>{title}</h3><strong>{words(force)}</strong><div class="effectSlot"></div>
            <details><summary>{len(matches)} compatible {'upgrades' if unit else 'creatures'}</summary><div class="pairs">{links}</div>{story}</details></div></article>'''
    return result
def mechanisms(v):
    a,h=v['stats']['3']
    steps=[
     ('step1','Vitality',f'Point your team’s axle toward you. Lower the first matching dial over the square tip. Turn it until {h} meets the pointer.'),
     ('step2','Attack',f'Stack the second matching dial on top. Set it to {a}. Hold each ring still in turn and check that the other moves freely.'),
     ('step3','Body','Align Tessel’s front pointer with the one on the axle. Lower the body onto the square key. Lift the figure by its foot while testing the fit.'),
     ('step4','Top clip','Press Armor into the front socket. Leave it in place while changing Wings. The long shoulder sets the orientation. If the teeth meet resistance, check the required forces.'),
     ('wing-parts','Side socket','Pass the pin through Wings into the shoe. Leave 0.3 mm clear on each face of the wheel. Test the rotation, then bond only the fixed pin tip inside the shoe. Keep the wheel free. Let the bond set before use.'),
     ('wing-slide','Snap on / off','Point the two hooks down. Align the center boss with the square recess and press straight in from the side. To release, hold the body and pull evenly at the hub and shoe. Leave Armor in place. Avoid pulling on the wing tips.'),
     ('wing-ready','Ready','Start with Wings upright. The first move each round can fly over creatures. The Nexus still blocks the path. Land on an empty hex.'),
     ('wing-spent','Spent','Turn the rotor a quarter turn clockwise. The side tool stays spent until the next refresh, even if the host readies again.'),
     ('lock-parts','Nexus',f'Slide the white wheel onto the spindle. Line up the notches and seat the tower on the square key. Set health to {v["health"]}. Lower the pegs of the crown into the deeper channels.'),
     ('lock-low','Low crown','When the opposing side holds no seals, seat the crown low. Each direct strike against this Nexus deals at most one damage.'),
     ('lock-high','High crown','When the opposing side holds a seal, lift the crown 9 mm, turn it 90° and lower it 2 mm. Direct hits now deal full damage.')]
    if 12 in v['creatures']:
        steps += [('eye-parts','Shutter','Point Iri’s aperture up. Leave 0.25 mm on each side and insert the pin 5 mm into the face. Bond only inside the fixed bore after testing.'),
                  ('eye-open','Open','Open the eye at refresh. Spend one spark to ready a spent ally within two hexes. On a seal, Iri can instead ready herself.'),
                  ('eye-closed','Closed','Close the eye after either choice. The shutter tracks the Act separately from readiness. Iri cannot use it again until refresh.')]
    return ''.join(f'<div class="frame" {"" if not k else "hidden"}>{img(key,title)}<div><small>Step {k+1:02d} / {len(steps)}</small><h3>{title}</h3><p>{copy}</p></div></div>' for k,(key,title,copy) in enumerate(steps)),''.join(f'<option value="{k}">{k+1:02d} · {title}</option>' for k,(_,title,_) in enumerate(steps))
MINI_CASE = '''<div class="split"><div><h3>Mini travel case</h3><p>Pack all 93 pieces in a 163 × 137 × 64.4 mm case. Remove upgrades and follow the seating order so each lid guide fits its creature. Secure the lid with two flat elastic bands.</p><div class="actions"><a href="Plates.html#mini-case">See how to pack Mini ↗</a><a href="Mini-case.zip" download>Download Mini case ↓</a></div></div><img loading="lazy" style="width:100%;max-height:280px;object-fit:contain" src="art/glaze/mini-packed.webp" alt="Eight figures seated in the Mini case with the parts tray over the tiles"></div>'''

def make(v,b,jobs,caption,n,total,idx,crests,starter):
    name=v['name'];slug=name.lower()
    study=json.loads((root/'Checks'/f'{slug}-sparks22.json').read_text())
    expires,once,banked=study['rows']
    played=once['n']
    audit=json.loads((root/'Checks'/f'{slug}-audit20.json').read_text())
    results=json.loads((root/'Checks/boards.json').read_text())[name]
    limit=sum(z['games'] for z in results)-1
    opts=''.join(f'<option value="{z["gap"]}">{z["gap"]} {"hex" if z["gap"]==1 else "hexes"} from center</option>' for z in results)
    table=''.join(f'<tr><td>{z["gap"]} {"hex" if z["gap"]==1 else "hexes"}</td><td>{z["games"]:,}</td><td>{z["north"]:.2f}%</td><td>{z["late"]:.2f}%</td><td>{z["median"]:.0f}</td></tr>' for z in results)
    count=len(v['cells']);nc=len(v['creatures']);nu=len(v['upgrades'])
    drafts=v['drafts'];hp=v['health']
    battle='replay.html?at=6&amp;match=6&amp;seat=south&amp;move=E4-C4' if idx else 'replay.html?at=11&amp;match=5&amp;seat=north&amp;move=E4-G4'
    play=f'replay.html?play=1&amp;format={slug}&amp;match={5+idx}';watch=f'replay.html?match={5+idx}'
    subjects='02 · Veyr &nbsp; / &nbsp; 12 · Iri &nbsp; / &nbsp; 15 · Scree' if idx else '13 · Yarrow &nbsp; / &nbsp; 16 · Tarn &nbsp; / &nbsp; 14 · Kite'
    stats=''.join(f'<div><b>{x}</b>{label}</div>' for x,label in [(count,'Tiles'),(nc,'Creatures'),(nu,'Upgrades'),(drafts,'Draft rounds'),(hp,'Nexus health')])
    frames,buttons=mechanisms(v)
    add='Medium adds 18 tiles, 4 creatures and 6 upgrades to Mini. Keep every Mini piece.' if idx else 'Mini is a complete game. Keep these pieces if you expand to Medium.'
    basefiles=f'<details class="basefiles"><summary>Starting from scratch? Print Mini first</summary><p>{starter[3]}</p><a href="Mini.zip">Mini plates ↓</a> · <a href="Mini.csv">Mini inventory ↓</a>{starter[2]}</details>' if idx else ''
    rates=''.join(f'<div><span>{key}</span><meter min="0" max="100" value="{val}"></meter><b>{val:.2f}%</b></div>' for key,val in b['draftWin'].items())
    flags='<p>Keep two lock markers for Burr. Iri can give him a second turn. Give Shield Fan one ring and track Iri’s Act with her shutter.</p>' if idx else ''
    return f'''<template id="{slug}">
    <section id="cover"><div class="wrap cover">
    <div class="copy"><small>Field guide &nbsp; / &nbsp; {name} &nbsp; / &nbsp; 2 players</small>
    <h1>Chimera</h1><p>Each Nexus starts with <b>{hp} health</b>. Bring your opponent’s Nexus to zero by holding gold seals or striking it directly.</p>
    <div class="actions"><a class="btn" href="#setup">Set up the board ↓</a><a class="playLink" href="{play}" target="_blank">Play {name} ↗</a></div></div>
    <figure><img fetchpriority="high" width="1360" height="960" src="art/glaze/{slug}-valley.png?v=23" alt="{'Veyr, Iri and Scree' if idx else 'Yarrow, Tarn and Kite'} on linked tiles"><figcaption>{subjects}</figcaption></figure>
    </div></section>
    <nav class="flow" aria-label="Learn the game"><div class="wrap">
    <a href="#catalog">{svg('Share')}<span><b>Recruit</b>Pick one creature and one upgrade each round through round {drafts}.</span></a>
    <a href="#rounds">{svg('Move')}<span><b>Take turns</b>Choose one ready creature. Move or stay, then take one action.</span></a>
    <a href="#win">{svg('Strike')}<span><b>Score at dusk</b>Each seal you hold deals 1 damage to the enemy Nexus.</span></a>
    </div></nav>
    <section id="elements"><div class="wrap"><small>01 &nbsp; / &nbsp; The valley</small><h2>Four forces</h2>
    <p class="lead">A creature’s shape tells you which forces it carries. To attach an upgrade, match every force on the part and find a free socket of the right kind. Common parts need no force.</p>
    <div class="forces">{crests}</div>
    <p><b>Painted features</b> hint at a creature’s forces. Use the base to tell the players apart. <a href="Paint.html">See all 16 paint schemes ↗</a></p>
    {paint_guide.key()}
    <details class="fold"><summary>Player colors and dials</summary>
    <div id="colors" class="teamKey">
     <div><small>At the table</small><h3>Whose creature is it?</h3>
     <p>Look at the base. When you recruit a creature, put its white body on your axle and two matching dials. The upper dial tracks Attack, the lower one Vitality.</p>
     <ul><li><i></i><b>White</b> Bodies, upgrades and ordinary terrain</li>
     <li><i></i><b>Teal</b> North’s bases, entry tiles and Nexus tower</li>
     <li><i></i><b>Copper</b> South’s bases, entry tiles and Nexus tower</li>
     <li><i></i><b>Gold</b> Three seals, sparks and healing springs</li></ul>
     <p>Keep sparks collected this round separate. Spend from your regular pile first. Return spent sparks to the bank.</p></div>
     <figure>{img("owners","Yarrow with green leaves on a teal North base and a copper South base")}<figcaption>Yarrow · North and South examples</figcaption></figure>
    </div></details></div></section>
    <section id="catalog"><div class="wrap"><small>02 &nbsp; / &nbsp; {name}</small><h2>Creatures and upgrades</h2>
    <div class="stats inventory">{stats}</div>
    <p class="catalogNote">Select a piece to see its ability and compatible parts. <a href="#abilityLesson">Read the symbols</a> · <a href="#exploded">See the full set</a></p>
        <div class="filters"><div class="group" aria-label="Show pieces" role="group"><button data-type="everything" aria-pressed="false">All pieces</button><button data-type="creature" aria-pressed="true">Creatures</button><button data-type="all" aria-pressed="false">Upgrades</button><button data-type="top" aria-pressed="false">Top</button><button data-type="side" aria-pressed="false">Side</button></div>
    <select aria-label="Filter by force"><option value="">All forces</option><option value="1">Fire</option><option value="2">Nature</option><option value="4">Stone</option><option value="8">Wind</option></select><input type="search" placeholder="Name or effect" aria-label="Search pieces"></div>
    <div class="browse"><div class="pickerGrid" role="group" aria-label="Select a piece"></div><div class="cards" aria-live="polite">{cards(v)}</div></div>
    <p id="empty" hidden>No matches. <button>Reset filters</button></p>

    <details class="fold"><summary>Top clips, side tools and shared abilities</summary>
    <div id="mounts" class="split"><p><b>Top sockets</b> hold clips. Tessel shares ★ effects with adjacent allies. Only the wearer can sacrifice a clip.</p><p><b>Side sockets</b> hold one tool. Turn the rotor a quarter turn when used. Reset it at the next refresh. Both kinds of upgrade use the same draft and attachment rules.</p></div></details>
    <details class="fold"><summary>How to read an ability</summary>
    <div id="abilityLesson"><p>Read <b>when → effect → target</b>. A triangle means <span data-word="Act">Act</span> and uses your action. <b>React</b> is an optional response. <b>Always</b> stays in effect. Pay ϟ costs from your own sparks.</p>
    <div class="lessonTabs" role="group" aria-label="Compare effects"></div><div class="lessonExamples" aria-live="polite"></div>
    <details><summary>Full symbol key</summary><div class="effectGuide"></div></details></div></details>
    <details class="fold"><summary>Marks on the printed pieces</summary>
    <div id="printedMarks">
    <div class="markRow">
    <figure><img loading="lazy" src="art/glaze/mark-yarrow.png?v=23" alt="Yarrow with two forces at left, a central cross, an action triangle and two dots"><figcaption>Creature · Yarrow</figcaption>
    <p><span data-word="Heal" data-amount="2">Heal 2</span> The triangle means <b>Act</b>. Two dots give the amount. The smaller marks on the left show Nature and Stone.</p></figure>
    <figure><img loading="lazy" src="art/glaze/mark-clip.png" alt="Regrowth with a recessed cross and one dot"><figcaption>Top clip · Regrowth</figcaption>
    <p><span data-word="Heal" data-amount="1">Heal 1</span> Same cross, one dot. No action triangle. Regrowth heals its wearer at dusk. Look below the effect for the required force.</p></figure>
    <figure><img loading="lazy" src="art/glaze/mark-rotor.png" alt="Echo Bell rotor with arrows opposite the Nature mark"><figcaption>Side tool · Echo Bell</figcaption>
    <p><span data-word="Shift">Shift</span> Opposing arrows mean reposition a creature. Turn the rotor when used. Side rotors show the effect alone. Check the card for amounts and costs.</p></figure></div>
    <details><summary>Test the marks on your printer</summary><div class="split"><div><p>Print the strip flat at 100% with a 0.4 mm nozzle, 0.16 mm layers and one filament. Check the upright face and the four small rotor symbols on top at playing distance. If the grooves need contrast, wipe a little contrasting paint into the recesses and clean the flat face.</p><p><a class="btn" href="Ability-check.stl" download>Test strip · STL ↓</a></p></div><img loading="lazy" src="art/glaze/mark-test.png" alt="One-piece sample with upright and flat engraved faces"></div></details></div>
    </details></div></section>
    <section id="setup"><div class="wrap"><small>03 &nbsp; / &nbsp; {count} tiles</small><h2>Set up the board</h2>
    <div class="generator">
    <div class="board-tools"><label>Seal spacing<select class="spacing"><option value="0">Any spacing</option>{opts}</select></label>
    <label>Board number<input class="board-id" type="number" value="0" min="0" max="{limit}" step="1" inputmode="numeric"></label>
    <button class="btn new-board">New board ↻</button><button class="edit" aria-pressed="false">Edit tiles</button><button class="reset-board">Reset</button>
    <button class="share-board">Copy link</button><a class="btn" href="{play}">Play this board ↗</a></div>
    <input hidden class="board-copy" aria-label="Board link" readonly>
    <div class="board-meta"><span class="board-caption" role="status"></span><a href="#lab" class="watch-board">Watch this board ↓</a></div></div>
    <div class="split map"><figure>{field(v,interactive=True)}<figcaption>North at top &nbsp; / &nbsp; South at bottom</figcaption><p id="readout" aria-live="polite">S · Hold a seal with a creature to score at dusk.</p></figure>
    <div id="bank"><h3>Nine centered rows</h3><p class="widths">{' · '.join(map(str,v['widths']))}</p>
    <ol><li><b>Build from the middle.</b> Match the map. Lower the angled edges together from above. <a href="#jigsaw">See the joint</a></li>
    <li><b>Set both Nexuses to {hp}.</b> Put them on N with the crowns down. Leave both IN rows empty.</li>
    <li><b>Add pickups.</b> Put one spark on each ϟ and a healing spring on each +. Give each player {"2 sparks" if idx else "1 spark"}, a sleeve and a reserve ring. Keep the remaining sparks in the bank.</li>
    <li><b>Lay out the draft.</b> Place all {nc} white creatures and {nu} upgrades face up. North takes teal bases and the Draft Priority marker. South takes copper bases.</li></ol>
    <details><summary>What do the tiles mean?</summary>
    <p><b>S · Seal</b> Hold one for full Nexus strikes. Each scores 1 at dusk.</p>
    <p><b>≈ · Water</b> Enter with Nature, Swift Limbs or Wings.<br><b>▲ · Mountain</b> Enter with Stone, Hooked Tail or Wings.</p>
    <p><b>ϟ · Spark</b> Take 1 after the action. It lasts through next round. <b>+ · Spring</b> Heal up to 2 Vitality. Leave the spring if healthy. Only the active creature collects on its final hex.</p></details>
    <details><summary>Dials and markers</summary><p>When you recruit, set both dials from the <a href="#catalog">creature card</a>. Attack goes above Vitality. Keep a ring for Sola’s return. Put spent sparks in the common bank.</p>{flags}</details>
    <details><summary>How the generator works</summary><p>Use board 0 for the original setup. Enter a number from 0 to {limit} or choose New board. Seal spacing measures the distance from the center to each outer seal. Editing swaps two tiles and their opposite partners.</p>
    <p>All {limit+1:,} layouts use the same pieces. The two halves match after a half turn. Every ordinary hex stays reachable without crossing water or mountains. {"Water tiles and mountain tiles form connected pairs on each half." if idx else "Each half has one water tile and one mountain."} <a href="#board-study">Compare simulation results ↓</a></p></details></div></div></div></section>
    {timeline(v)}
    <details><summary>Crossings and pickups</summary><p>Nature and Swift Limbs allow water entry. Stone and Hooked Tail allow climbing. Wings allow both. Both sides may move onto any empty IN tile. Neither Nexus can be entered. Check shared movement and water access at the start of a move. Losing access later lets you stay or leave. Only the active creature takes a pickup, on its final hex after all steps. Take ϟ or <span data-word="Heal" data-amount="2">Heal 2</span> at a spring (+). Remove a used pickup. Leave a spring if healthy.</p></details>
    <details id="timing"><summary>Which effect happens first?</summary>
    <p><b>Move.</b> Check entry and movement bonuses when moving. Moving a teammate never spends its turn or picks up its tile.</p>
    <p><b>Before a Pass or Nexus strike.</b> If Cairn brings an ally along, move that ally first. After moving at least one hex normally, Echo Bell may shift an ally onto a seal before a Pass or Nexus strike. Count seals now. A winning strike ends the game immediately.</p>
    <p><b>After the action.</b> For actions other than Pass or Strike, resolve Cairn’s follow now if he survived and his starting tile is empty. An ally he swapped cannot also follow. Kite’s free step comes after damage, so a seal reached that way helps at dusk.</p>
    <p><b>Salvage.</b> Keep the marker or turned rotor with a dropped part. Picking it up never resets a once-per-round use. {"A lock stays with the part through dusk, even when it changes hands." if idx else ""}</p>
    {"<p><b>Battle order.</b> Shield Fan can redirect a battle hit before damage. Apply Armor to whoever takes it. Reflexes hits first. If the other fighter falls, skip its reply. Resolve Spiked Shell next, then Twin Heads if both fighters survive. Check for a save after each damaging hit.</p>" if idx else ""}</details>
    <details id="combat"><summary>What happens at zero Vitality?</summary>
    <p>In a battle, both creatures usually deal their Attack at the same time. Subtract defenses first. Check how far each creature fell below zero before turning its dial.</p>
    <ol><li><b>0 or −1</b> · You may discard one {"unlocked " if idx else ""}upgrade fitted to that creature for the rest of the game. Set its Vitality to 1.</li>
    <li><b>Any lethal hit</b> · Sacrificing {"an unlocked" if idx else "a"} Second Heart sets Vitality to 2. It is the only save below −1.</li>
    <li><b>No save</b> · Remove the creature. Leave its fitted parts on that tile. Either player may use a creature’s action there to salvage one compatible part into a free mount.</li></ol>
    <p><b>On a spring.</b> In a Mini game, Keel fell to −1 during battle. Keel sacrificed Echo Bell to stay at 1, then collected the spring to reach 3. Without a save the spring would stay on the board.</p>
    <p><b>Example.</b> Sola has 3 Attack and 2 Vitality. She battles an uninjured Orun with no upgrades on either side. Both deal 3 damage. Orun goes from 7 to 4. Sola goes from 2 to −1 and falls. Her first fall triggers a one-time return at dusk, spent with 2 Vitality on a free friendly IN tile. If all entries are blocked, check again at the next dusk.</p></details>
    <details id="evolution"><summary>Grafting and reserves</summary><div class="split"><div><p>Once per player in drafts 2–{drafts}, a recruit can lend one missing force to an older ally. Spend your usual fit to put the sleeve and a top clip into a free socket. The host must lack exactly one required force. A saved clip works too. The loan applies to this clip only. It grants no terrain access of its own. The graft stays even if the donor falls. Retire the sleeve when the clip leaves.</p>
    <p>From round {drafts+1}, if you start a round with no creature, return your reserve ring to deploy one undrafted creature without an upgrade. Each player can do this once. The leader chooses first.</p><a href="Workshop.html?model=6&amp;part=10&amp;evolve=3&amp;format={slug}">Inspect Orun with Second Heart ↗</a></div><figure>{img('graft-3','Orun fitted with Second Heart')}<figcaption>Yarrow lends Nature to Orun</figcaption></figure></div></details>
    <details class="fold"><summary>Practice combinations and counterplay</summary>{combinations(slug)}</details>
    </div></section>
    <section id="win"><div class="wrap"><small>05 &nbsp; / &nbsp; Victory</small><h2>Bring their Nexus to zero or less</h2><p class="lead">An adjacent creature can strike the Nexus. Hold at least one seal to deal full damage. Without a seal, the strike deals at most 1. At dusk, each seal still occupied deals another 1.</p>
    <p>Raise your Nexus crown when your opponent holds a seal. Lower it when they lose their last one.</p><div class="demo"><div><h3>Orun strikes the Nexus</h3><p>Orun has {v['stats']['6'][0]} Attack. How many seals do you hold through dusk?</p><div class="group" id="seals" data-atk="{v['stats']['6'][0]}" data-health="{hp}"><button aria-pressed="true">0</button><button>1</button><button>2</button><button>3</button></div><p id="damage" aria-live="polite"></p></div><div>{img('lock-low','Nexus with low crown')}{img('lock-high','Nexus with high crown')}</div></div>
    <p>A direct hit to zero wins immediately. If both Nexuses fall together, or the field is empty and both reserves are spent, the game ends in a draw.</p></div></section>
    <section id="build"><div class="wrap"><small>06 &nbsp; / &nbsp; Assembly</small><h2>Build the moving parts</h2><div class="assemblyPick"><label for="base">Assembly step</label><select id="base" class="steps">{buttons}</select></div><div id="frames" aria-live="polite">{frames}</div>
    <div class="actions"><button id="prev">← Back</button><button id="next">Next step →</button><a href="Workshop.html?model=3&amp;top=7&amp;part=1&amp;format={slug}">Rotate Tessel ↗</a>{'<a href="#exploded">Exploded case view ↓</a>' if idx else '<a href="Plates.html#mini-case">Mini case diagram ↗</a>'}</div>
    <p class="rail-note"><b>Try the side snap first.</b> Use the shoe and socket from this set. Print the <a href="Side-fit.zip">three trial fits and socket ↓</a> at 100%. Start with Light and choose the gentlest fit that stays put. The plates use Standard. Test ten swaps and 50 quarter turns with the <a href="First-fit.zip">Tessel kit ↓</a>. The CAD model clears the top clips. Release force and wear still need a physical test.</p>
    {MINI_CASE if not idx else ""}
    <details class="fold"><summary>Full-size case and exploded parts diagram</summary>{diagram(slug)}</details>
    <details class="fold"><summary>How the tiles connect</summary><div class="split joint" id="jigsaw"><div><h3>Joining the board</h3><p>Start in the middle. Lower each tile vertically so the dovetails engage along the angled edges. Lift straight up to separate them. The joints resist sideways movement. Support the board underneath when moving it.</p><button aria-pressed="false">Lift the tile ↑</button></div><figure>{img('clay-joined','Seated water tile')}{img('clay-joining','Raised water tile')}</figure></div></details></div></section>
    <section id="printing"><div class="wrap"><small>07 &nbsp; / &nbsp; 220 × 220 mm beds</small><h2>{'Medium upgrade' if idx else 'Mini set'} print plan</h2>
    <p class="lead">{add} The complete {name} game uses {total} printed parts. {'The Medium download contains only the additions.' if idx else 'Print each plate once.'}</p>
    <div class="printbox"><h3>Bambu Studio · editable 3MF projects</h3><p>Choose your printer for the tested support settings and per-plate estimates. Start with the side snap. Fit and durability still need a physical trial.</p><div class="actions"><a class="btn" href="Plates.html">View print layouts ↗</a><a href="Print.html">Choose a printer ↗</a><a href="Slicer-checks.csv">90 core slice checks ↓</a></div></div>
    <h3>STL layouts · original estimates before supports</h3>
    <div class="printbox"><h3>{caption}{' extra' if idx else ''}</h3><div class="actions"><a class="btn" href="{name}.zip">{'Medium upgrade' if idx else 'Mini set'} ↓</a><a href="{name}.csv">Parts list ↓</a></div>{jobs}</div>{basefiles}
    <details class="fold"><summary>Optional paint · individual markings</summary>{paint_guide.key()}{paint_guide.instructions()}<a href="Paint.html">Open the illustrated paint guide ↗</a></details>
    <div class="split"><div><h3>Before printing</h3><p>Try the <a href="Tile-tests.zip">tile joints</a> and <a href="First-fit.zip">Tessel test kit</a> at 100% scale. Test the wheel for 50 turns. Inspect overhangs and support needs in your slicer. Physical fit still needs testing.</p><p>Use one color per plate. Keep sockets and dials free of paint. Optional dark ink in the recessed numbers can help you read them.</p></div>
    <div><h3>Two printers</h3><p>Allow {n-2} plate changes after starting both machines and {"one spool change" if idx else "two spool changes"} on the P1 or X1. Keep white on the A1. Select a plate above to see its layout. Estimates include ten minutes per job at 0.16 mm layers with a 0.4 mm nozzle. Supports, retries and assembly take extra time.</p><p>For Mini, use the <a href="Plates.html#mini-case">two-plate Mini case</a>. For Medium, use the <a href="Collection.html#pack">full-size case</a> and pad unused wells.</p></div></div></div></section>
    <section id="lab"><div class="wrap"><small>08 &nbsp; / &nbsp; {name} simulations</small><h2>Play or watch a match</h2>
    <p class="lead">Choose a ready creature. Tap a highlighted hex or Stay, then choose one action from there. Standing beside an enemy never starts a fight. Tap a marked enemy to preview Battle. Red numbers show incoming damage before saves or healing. Select Skip action to pass. Review the result and confirm. Dash and Burrow use your action. Open Pieces to see fitted upgrades. In Timeline, rewind a match and take over either side. The original replay stays intact.</p>
    <div class="actions"><a class="btn" href="{play}">Play {name} ↗</a><a href="{watch}">Full screen ↗</a><a href="{battle}">Try two battle targets ↗</a><a href="Playtest.html?format={slug}" target="_blank">Playtest &amp; feedback ↗</a><a href="#pairs">Practice combinations</a></div>
    <div class="replay-status"><b class="showing">Viewing {name} · Board 0</b><button class="load-selected" hidden></button></div>
    <iframe title="{name} match replay" loading="lazy" src="{watch}"></iframe>
    </div></section>
    <section id="stats"><div class="wrap"><small>09 &nbsp; / &nbsp; Simulation results</small><h2>How the game played out</h2>
    <p class="lead">We replayed {played:,} {name} starts with three different spark rules. With one round of carryover, players spent more than their normal allowance in {once['used']/played:.1%} of games, up from {expires['used']/played:.1%} when pickups expired at dusk.</p>
    <div class="stats results"><div><b>{once['rounds']:.1f}</b>Average rounds</div><div><b>{once['redeem']}</b>Games using a saved spark</div><div><b>{once['changed']}</b>Results changed</div><div><b>{once['draw']}</b>Draws</div></div>
    <p>Results compare the winner or draw against expiry at dusk. Holding pickups indefinitely raised above-allowance use to {banked['used']/played:.1%}. We kept the one-round window to reward planning for the next turn. The bots rarely set up combinations deliberately.</p>
    <p><a href="First-play.html">Replay four new players’ choices and see the rare ability tests ↗</a></p>
    <p class="lead">Earlier benchmark · River, Ridge and Flint played {audit['games']:,} games of {name} under the 0.21 rules. A late reversal means the Nexus health lead changed sides in round {drafts} or later.</p>
    <div class="stats results">{''.join(f'<div><b>{number}</b>{label}</div>' for number,label in [(f"{audit['scoredNorth']:.1%}",'North score¹'),(f"{audit['late']/audit['games']:.1%}",'Late reversals'),(f"{audit['draws']/audit['games']:.1%}",'Draws'),(f"{audit['unfinished']}",'Unfinished')])}</div>
    <p class="fine">¹ A win counts as one point and a draw as half. Bots can test the rules. Only players can tell us how the game feels.</p>
    <details class="audit" id="audit"><summary>Rules check · {audit['games']:,} games repeated</summary>
    <p>River, Ridge and Flint used the same boards, seats, starting seeds and strategies as the earlier test. The new rules changed the final Nexus totals in <b>{audit['changedScore']}</b> games and the winner in <b>{audit['reversed']}</b>. We checked {audit['verified']:,} turn and dusk previews against their confirmed results.</p>
    <p>North scored {audit['scoredNorth']:.1%}, counting a draw as half a win. {audit['late']:,} games saw the lead change sides from the final draft onward. All {audit['games']:,} games finished. Separate tests cover salvage, locks, reactions, movement and immediate wins. They can catch rule errors. They cannot tell us how much people enjoy the game.</p></details>
    <p class="referenceNote">Earlier balance studies and recorded games below use the rules from their original runs. Take over a replay to use the current rules.</p>
    <details class="fold"><summary>Does better play win?</summary>{skill_report(slug)}</details>
    <details class="fold"><summary>Decision depth, Iri and Yarrow</summary>{decision_report(slug)}</details>
    <details class="fold"><summary>Draft strength and upgrade combinations</summary>{draft_report(slug)}</details>
    <details class="fold"><summary>Board layouts and seal spacing</summary><div id="board-study"><h3>How seal spacing changes the game</h3>
    <p>We ran one game on each of the {limit+1:,} {name} boards, cycling through 16 ordered pairings of computer strategies. A late reversal means the Nexus health lead changed sides in or after round {drafts}. North’s win rate excludes draws.</p>
    <div class="scroll-table"><table><thead><tr><th>From center</th><th>Boards</th><th>North wins</th><th>Late reversals</th><th>Median rounds</th></tr></thead><tbody>{table}</tbody></table></div>
    <p>These are group averages. Terrain and pickup positions also vary. One game per board cannot establish whether an individual layout is balanced. <a href="#setup">Try another board ↑</a></p></div>
    </details><details class="fold"><summary>Original board and creature win rates</summary><h3>Original board · {b['games']:,} simulated games</h3><div class="stats results"><div><b>{b['north']}%</b>North wins¹</div><div><b>{b['draws']}%</b>Draws</div><div><b>{b['median']:.0f}</b>Median rounds</div><div><b>{b['late']}%</b>Late lead reversals</div></div>
    <p>¹ Among decisive games across all ordered pairings of four computer styles. In 90% of games play ended by round {b['p90']:.0f}. A late reversal means the Nexus health lead changed sides in or after round {drafts}, even with a tie in between. The simulations stopped observing at round 64 with {b['unresolved']:g}% unresolved. The game has no time limit.</p>
    <details><summary>Win rate by drafted creature</summary><div class="rates">{rates}</div><p>These rates exclude draws and reserve picks. Each team’s other picks and opponent also affect the result. Reversals measure how often the lead changes late. Human playtests can tell us whether those turns feel exciting.</p></details></details></div></section><template class="quickSource">{sheet(v)}</template></template>'''
def publish(books,crests):
    html=(g/'handbook.in').read_text()
    views=''
    for i,book in enumerate(books):
        name=book[0]['name'];slug=name.lower()
        views+=make(*book,i,crests,books[0])
        url='index.html?format='+slug
        (out/f'{name}.html').write_text(f'<!doctype html><title>Chimera · {name}</title><script>location.replace("{url}"+location.hash)</script><a href="{url}">Open {name}</a>')
    for k,val in [('VIEWS',views),('CSS',(g/'handbook.css').read_text()+(g/'keywords.css').read_text()+(g/'reference.css').read_text()+(g/'field.css').read_text()),('JS','\n'.join([print_script(),keyword_script()]+[(g/f).read_text() for f in ['layouts.js','boards.js','board-editor.js','handbook.js']]) )]:
        html=html.replace('__'+k+'__',val)
    paint_guide.publish()
    (out/'index.html').write_text(html)
