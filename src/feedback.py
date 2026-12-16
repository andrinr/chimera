"""Generate the questionnaire and its optional debrief from the latest tournament."""
from pathlib import Path
import json
root=Path(__file__).resolve().parents[1]
read=lambda k:json.loads((root/'Checks'/k).read_text())
stats=read('trial-summary.json')
cases=read('trial-examples.json')
def link(i,at,name,take=False):
    uri=f'replay.html?agent={cases["offset"]+i}&amp;at={at}'+('&amp;seat=south' if take else '')
    return f'<a target="_blank" class="action" href="{uri}">{name} ↗</a>'
def example(k,name):
    case=cases[k]
    return link(case['index'],case['at'],name)
def percent(r,k,den='n'):
    return f"{r[k]/r[den]*100:.1f}%" if r[den] else '—'
def table(header,rows):
    return '<div class="scroll"><table><thead><tr>'+''.join(f'<th>{x}</th>' for x in header)+'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<td>{x}</td>' for x in row)+'</tr>' for row in rows)+'</tbody></table></div>'
sm,md=stats['mini']['all'],stats['medium']['all']
def row(label,k,den='n'):
    return [label,percent(sm,k,den),percent(md,k,den)]
outcomes=table(['Share of games','Mini','Medium'],[
    ['Games per format',f"{sm['n']:,}",f"{md['n']:,}"],
    ['Median rounds',sm['median'],md['median']],
    row('Won by direct strike','direct'),row('Won at dusk','sealWin'),row('Draw','draws'),
    row('Ended before final draft','preFinal'),row('Late lead reversal','late'),row('Winner trailed at a round end','comeback'),
    row('Battle','duel'),row('Upgrade sacrificed to survive','saved'),row('Part salvaged','salvage'),
    row('Reserve deployed','reserve'),row('Water landing','water'),row('Mountain landing','mountain'),
    row('Spark collected','spark'),row('Spring used','spring'),row('Side tool fitted','sideFit'),row('Side tool triggered','sideUsed'),
    row('Yarrow used her Act when fielded','yarrow','yarrowSeen'),row('Iri used her Act when fielded','iri','iriSeen')])
leaders=table(['Setup','River','Ridge','Flint','North'],[
    [s.title()+' · '+label]+[f'{stats[s][mode][k]:.1f}%' for k in ['River','Ridge','Flint','north']] for s in ['mini','medium'] for mode,label in [('fixed','Fixed'),('auto','Automatic')]])
paired=table(['First strategy’s score','Mini','Medium'],[[x+' vs '+y]+[f'{q[x+y]:.1f}%' for q in [sm,md]] for x,y in [('River','Ridge'),('Ridge','Flint'),('Flint','River')]])
mini,medium=[read(k+'-rematch.json') for k in ('mini','medium')]
controls=[read(k+'-control.json') for k in ('mini','medium')]
comparison=table(['Paired games','Mini','Medium'],[[label,*[f"{r[key]:,}" for r in (mini,medium)]] for label,key in [('Games','games'),('Changed at least one reaction','changedReaction'),('Different result, including draws','changedResult'),('Opposite winner','reversed'),('Late reversal before','beforeLate'),('Late reversal after','late'),('Ended before last draft after','earlyEnd'),('Used reserves after','reserves')]])
audit=[read(name+'-audit20.json') for name in ('mini','medium')]
report=f"""
<h3>0.20 · Checks before a human playtest</h3>
<p>With the same seats, boards and strategies, {sum(a['changedScore'] for a in audit)} of {sum(a['games'] for a in audit):,} final Nexus scores changed from 0.18. The winner switched in {sum(a['reversed'] for a in audit)} games, both Medium. None remained unfinished. These games test rule changes. The older studies below give context.</p>
<p>Ask the player to point to their pieces and the available pickups without help. Then let them try <a href="index.html?format=medium&amp;board=0#pairs">a combination</a> and ask where they saw a chance to interrupt it.</p>
<h3>What to watch</h3>
<p>Give each player the same rules. Let them make their first choice without hints. Record the round when they first predict a winner and any rule lookup, unintended action or long pause. After the game, collect separate answers before discussing the results. Swap seats on the same layout. A new game can draft different pieces.</p>
<p class="hint"><b>Test the timing of Medium’s fifth draft.</b> {md['preFinal']} of {md['n']:,} games ended before it. Reserves appeared in {md['reserve']} games. Ask whether the last recruit had a meaningful turn and when players felt they had run out of replies. In Mini, watch whether North’s opening feels easier after swapping seats.</p>
<h3>0.18 · What changed with player reactions?</h3>
<p>River, Ridge and Flint wrote separate policies for responding to hits, moving allies and spending sparks. We repeated the original boards, seats, random seeds, draft methods and activation policies. The rematch also corrected the Mirror Scales and Sola issues below. Results include those two fixes. Win rates alone cannot tell us whether people prefer the new controls.</p>
{comparison}
<p>Across both sizes, a different reaction was chosen in {mini['changedReaction']+medium['changedReaction']:,} games. The winning side reversed in {mini['reversed']+medium['reversed']} games. Late changes of lead stayed about as common. Medium still often ends too soon for a reserve. Watch whether players can explain a sacrifice and its cost before they commit.</p>
<h3>Do optional reactions matter on their own?</h3>
<p>We ran another {sum(c['games'] for c in controls):,} games with the same corrected rules. This time both sides accepted the suggested reactions. Comparing those games with the agents choosing reactions, {controls[0]['changed']} Mini and {controls[1]['changed']} Medium results changed. The winner switched sides in {sum(c['opposite'] for c in controls)} of those games. Late reversals occurred in {sum(c['defaultLate'] for c in controls):,} games with defaults and {sum(c['chosenLate'] for c in controls):,} with choices. The clearest benefit is control over individual decisions. The overall frequency of late reversals barely moved.</p>
<h3>Three decisions from the agents</h3>
<p>These examples are selected branches. Step through each saved line to see the recorded replies. If you take control, the computer may choose a different continuation.</p>
<p><b>River · Mini 4084.</b> Sola returned at dusk in both lines. Using Second Heart gave Cairn another possible target. The tested opponent attacked Sola and River won 1–0. Declining led to a direct hit and a 0–2 defeat. The strike was legal in both lines.</p>
<div class="row">{link(14,14,'Spend Second Heart')}{link(15,14,'Let Sola fall')}</div>
<p><b>Flint · Medium 2132.</b> Kite took the center seal and fell to Tessel. Staying put or landing on C3 instead turned the loss into a 1–0 win in these replies.</p>
<div class="row">{link(11,40,'Take center')}{link(12,40,'Land on C3')}{link(13,40,'Stay put')}<a class="action" target="_blank" href="replay.html?agent=19&amp;at=40&amp;seat=north&amp;try=1">Choose Kite’s step ↗</a></div>
<p><b>Ridge · Medium 14349.</b> In a deliberately altered final round, sacrificing Fangs let Scree pull Kite off center and win. When Scree fell, Kite’s free step decided between a draw and a win for South.</p>
<div class="row">{link(16,41,'Sacrifice Fangs')}{link(17,41,'Fall and glide')}{link(18,41,'Fall and stay')}</div>
<h3>Original 0.17 baseline · Three strategies, two seats</h3>
<p>River prioritized control and healing. Ridge protected scoring positions and checked retaliation. Flint pushed for fast Nexus damage. Three agents wrote these policies. The engine ran {sm['n']+md['n']:,} games and checked {sm['turns']+md['turns']:,} activations. It recorded {sm['turns']:,} in Mini and {md['turns']:,} in Medium.</p>
{leaders}
<p class="note">Score counts a win as one and a draw as half. Each agent played 1,024 games per row. North is the seat score across all 1,536 games in that row. The agents selected activations. They did not make the tournament drafts.</p>
{paired}
<p>Ridge and Flint finished close head-to-head. River scored lower against both in Medium. North’s Medium score changed direction with the draft method. These are reasons to test more strategies and human seat swaps before changing stats.</p>
<h3>How the game ended and which actions came up</h3>
{outcomes}
<p class="note">Except for outcome categories, rows overlap. Water and mountain count active movers finishing on those tiles. Side tools count recorded uses even when the trigger is automatic. A late reversal is a change of leader at a round end or decisive strike from the final draft round onward, ignoring ties. Both support rows use games with that creature fielded as their denominator.</p>
<p>Automatic drafts produced a graft in {percent(stats['mini']['auto'],'graft')} of Mini and {percent(stats['medium']['auto'],'graft')} of Medium matches. The fixed draft has no graft step. Check whether using a sleeve feels as attractive to human players.</p>
<details><summary>Method and limitations</summary>
<p>Each size used 256 distinct sampled boards, three pairings, both seats and two draft methods. Fixed drafts assigned the same random creatures, preferred entry hexes and compatible parts when possible for every matchup on the board. They auto-fit on the new recruit. Blocked entries can change placement. The automatic runs used the normal browser bot drafts with matching initial seeds and four rotating styles. Later drafts can diverge with play.</p>
<p>Checks covered initiative, readiness, board occupancy, legal mounts, inventory uniqueness, spark limits, seal counts, dusk damage, reserves and direct hits. Every creature and upgrade in each size appeared. Every side tool triggered. All games finished by the observation cutoff of 64 rounds. There is no player time limit. Reused boards make these results related. The policies see immediate consequences and rely on automatic reactions. This does not measure human enjoyment or prove balance.</p></details>
<h3>Archived 0.17 issues and 0.18 fixes</h3>
<p>These recordings preserve the old behavior. Live play now limits Mirror Scales to enemy actions, returns Sola spent, displays the Burrow cost and offers legal follow-up steps.</p>
<ol><li><b>Friendly swap.</b> In Medium 117023, North’s Kite tried to swap with its own Keel. Mirror Scales canceled it and took one of South’s sparks. The text only permits canceling an enemy action. This happened once. Restrict cancellation to opposing targets.</li>
<li><b>Sola’s return.</b> Sola appeared ready at dusk in {sm['revivedReady']+md['revivedReady']:,} games despite the spent return rule. No extra activation occurs before refresh. The marker still gives the wrong cue.</li>
<li><b>Burrow Plate.</b> In Medium 14349, Tessel moved from H4 to C5, spending a spark after a normal move. The interface recorded a plain move. Show the cost before confirmation and clarify whether normal terrain restrictions apply.</li>
<li><b>Optional moves.</b> Kite’s follow-up step and Cairn’s ally shift were automated in the previous browser version and covered fewer choices than the printed wording. Ask what players would have chosen manually.</li></ol>
<div class="row">{example('mirror','Friendly swap')}{example('sola','Sola returns')}{link(4,stats['burrow'],'Burrow cost')}</div>
<h3>Games for discussion</h3>
<p>River’s Mini game used an opening chosen to include Yarrow. Ridge’s Medium game includes notes on its individual choices. These two games used earlier opponent policies and are outside the tournament. The other two examples were selected from the tournament.</p>
<div class="row">{link(3,0,'River · Mini 4084')}{link(4,0,'Ridge · Medium 14349')}{link(cases['swing']['index'],0,'Late reversal')}{link(cases['rush']['index'],0,'Early finish')}</div>
"""
template=(root/'Guide/playtest.in').read_text()
for k,v in dict(REPORT=report,MINI=link(0,13,'Take over South',True),MEDIUM=link(4,40,'Take over South',True),MINILINES=link(0,13,'Move Sola')+link(1,13,'Wait with Yarrow')+link(2,13,'Heal Yarrow'),MEDIUMLINES=link(9,40,'Strike first')+link(10,40,'Battle Keel')+link(4,40,'Pull Kite')).items():
    template=template.replace('__'+k+'__',v)
(root/'Guide/dist/Playtest.html').write_text(template)
