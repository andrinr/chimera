"""The same four steps and six actions for the guide, print sheet and game."""
from effects import icons
from pathlib import Path
ACTIONS=[
 ('Battle','Attack','Fight an adjacent enemy. Both usually deal their Attack at once.','Armor blocks 1. A hit of 3 costs 2 Vitality.'),
 ('Strike Nexus','Strike','Hit the adjacent enemy Nexus. It never hits back.','With 3 Attack, deal 3 if you hold a seal or 1 if you don’t.'),
 ('Act','Act','Pay 1 spark to use one triangle ability.','Yarrow heals an ally within two hexes for 2. She can choose herself instead.'),
 ('Dash','Dash','Pay 1 spark to move one extra legal hex. Orun cannot Dash.','Move two hexes and Dash onto a seal. That ends your move.'),
 ('Salvage','Salvage','Fit one dropped upgrade on your hex to a compatible free mount.','Pick up Armor from a fallen enemy. Keep any markers on it.'),
 ('Pass','Pass','End this creature’s turn without taking another action.','Stay on a seal. Your other ready creatures can still act later.')]
def svg(key):
    paths=icons()
    style='fill="currentColor" stroke="none" fill-rule="evenodd"'
    if key not in paths:
        # Non-printed action symbols come from the game legend.
        import re
        text=(Path(__file__).resolve().parents[1]/'Guide/keywords.js').read_text()
        paths[key]=re.search(r"\b"+key+r":\['([^']+)'", text)[1]
        style='fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"'
    return f'<svg class="effectIcon" viewBox="0 0 24 24" aria-hidden="true"><path {style} d="{paths[key]}"/></svg>'
def sheet(v):
    d=v['drafts']; hp=v['health']
    rows=''.join(f'<li>{svg(key)}<b>{title}</b><span>{text}</span></li>' for title,key,text,_ in ACTIONS)
    return f'''<div class="ref">
    <div class="refTitle"><h2>Chimera · {v['name']}</h2><b>{hp} Nexus health &nbsp; / &nbsp; {d} drafts</b></div>
    <p>Bring the enemy Nexus to zero or less. Strikes deal at most 1 damage unless you hold a seal. Each seal you hold at dusk deals 1 more damage.</p>
    <div class="refSteps">
    <div><h3>1 &nbsp; Refresh &amp; draft</h3><p>Ready survivors and reset tools. Reset to {2 if d==5 else 1} spark{"s" if d==5 else ""} each, plus unspent map sparks from the previous round only.</p>
    <p>Through round {d}, pick creatures then upgrades. Odd rounds, North picks a creature and deploys first. South picks an upgrade and acts first. Swap roles in even rounds.</p></div>
    <div><h3>2 &nbsp; Deploy</h3><p>Leader first. Place your recruit on a free friendly IN tile, or the nearest open land if full. Fit one new or saved upgrade to any compatible ally, or keep it in supply.</p>
    <p>From round {d+1}, skip the draft. Once per player, if out of creatures, call one reserve without an upgrade or fit.</p></div>
    <div><h3>3 &nbsp; Take turns</h3><p>Act first if your opponent has Draft Priority. On your turn, pick one ready creature. Stay or move up to 2 legal hexes (Orun normally moves 1), then choose one action.</p><p>Take a pickup last. Spend fresh map sparks last. Turn the creature sideways unless it readied itself. Alternate until all are spent.</p></div>
    <div><h3>4 &nbsp; Dusk</h3><p>Resolve Regrowth and Sola’s return. {"Remove locks. " if d==5 else ""}Score seals together. Pass Draft Priority if both Nexuses survive.</p><p>A direct hit to zero or less wins immediately. Both at zero, or no creatures and both reserves spent, is a draw.</p></div></div>
    <h3>Choose one action</h3><ul class="refMoves">{rows}</ul>
    <div class="refSteps"><div><h3>At zero Vitality</h3><p>At 0 or −1, you may discard one {"unlocked " if d==5 else ""}fitted part to survive at 1. Discard {"an unlocked" if d==5 else "a"} Second Heart to survive at 2, even below −1. Otherwise remove the creature and leave its parts on the hex.</p></div>
    <div><h3>Tiles &amp; pickups</h3><p><b>≈ Water</b> · Nature, Swift Limbs or Wings<br><b>▲ Mountain</b> · Stone, Hooked Tail or Wings<br><b>ϟ Spark</b> · Take 1 &nbsp; <b>+ Spring</b> · Heal up to 2<br>Only the active creature collects. Leave a spring if healthy.</p></div></div>
    <p class="refEnd"><b>Fit</b> · Match every required force and the socket. From draft 2, your recruit can lend one missing force to an older ally’s top clip once per game. Only the clip gains access. Saves and salvage are free.</p></div>'''
def file(v):
    css=(Path(__file__).resolve().parents[1]/'Guide/reference.css').read_text()
    return f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Chimera · {v["name"]} quick rules</title><style>{css}</style>
    <body class="sheetPage"><main><button onclick="window.print()">Print quick rules</button>{sheet(v)}</main></body></html>'''
