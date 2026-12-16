from pathlib import Path
from statistics import median
import json,csv
checks=Path(__file__).resolve().parents[1]/'Checks'

def decision_report(slug):
    samples=json.loads((checks/'depth.json').read_text())[slug]
    def line(phase,stage):
        group=[x for x in samples[phase] if not x['unfinished']]
        def pct(test):return f'{100*sum(test(x) for x in group)/len(group):.1f}%'
        return f"""<tr><td>{stage}</td><td>{len(group)}</td><td>{median(x['actions'] for x in group):g}</td><td>{median(x['plans'] for x in group):g}</td>
         <td>{pct(lambda x:x['hi']-x['lo']>=4)}</td><td>{pct(lambda x:x['near']>=2)}</td><td>{pct(lambda x:x['near']>=2 and x['weak']>0)}</td></tr>"""
    total=sum(x['actions']*8 for group in samples.values() for x in group)
    with open(checks/f'{slug.title()}-support.csv') as f:rows=list(csv.DictReader(f))
    def support(subject,variant,name):
        result=''
        for phase,r in [('First',1),('Final',3 if slug=='mini' else 5)]:
            before,after=[next(x for x in rows if int(x['subject'])==subject and int(x['round'])==r and int(x['variant'])==v) for v in (0,variant)]
            result+=f"""<tr><td>{name}</td><td>{phase}</td><td>{int(after['n']):,}</td><td>{float(before['score']):.1f}% → {float(after['score']):.1f}%</td><td>{float(before['used']):.1f}% → {float(after['used']):.1f}%</td></tr>"""
        return result
    iri=slug=='medium'
    return f"""<div id="depth"><h3>How many plans are worth considering?</h3>
    <p>Try this on your next turn. Pick two different creatures that could act. Would you still choose the same one if your opponent took the nearest seal next? Different destinations for the same action often lead to a similar result.</p>
    <div class="scroll-table"><table><thead><tr><th>Phase</th><th>Positions</th><th>Moves¹</th><th>Plans¹</th><th>Large gap</th><th>Two good plans</th><th>Two good + one weak</th></tr></thead><tbody>
    {line('early','Before final draft')}{line('late','From final draft')}</tbody></table></div>
    <p>¹ Median counts. A plan groups moves by creature, action and target. The last column looks for a harder decision. At least two different plans scored well and another plan had a clear cost even at its best destination.</p>
    <details><summary>How we compared {total:,} continuations</summary>
    <p>We sampled 256 distinct boards and one random activation per game in each phase reached. Games ending early contribute no late position. For each legal move we played out eight matching continuations, two seeds for each of four bot styles. Each pair of bots used the same style. A win scored one, a draw half. We exclude positions with an unfinished continuation at round 64.</p>
    <p>A large gap means the best and worst moves differed by at least four points out of eight. Each plan takes its best move. A good plan scored at least four points and finished within one point of the best. A weak plan trailed by at least four points. The cutoffs are exploratory. Eight replies can miss a counterplay, and several equal moves can also mean the game is effectively settled.</p></details>
    <h3>When to draft {'Iri and Yarrow' if iri else 'Yarrow'}</h3>
    <p>Yarrow can heal a wounded ally up to two hexes away. She can spend a spark to heal herself on any tile. Both choices use her action. {'Iri can ready a spent ally up to two hexes away or ready herself on a seal. Either costs one spark and closes her eye until refresh. The opponent can still reply before Iri moves again.' if iri else ''}</p>
    <div class="scroll-table"><table><thead><tr><th>Creature</th><th>Draft</th><th>Games per version</th><th>Score, old → new</th><th>Used ability, old → new</th></tr></thead>
    <tbody>{support(13,3,'Yarrow')}{support(12,6,'Iri') if iri else ''}</tbody></table></div>
    <p>We prioritized each creature when available, testing both seats on 4,096 board draws. We changed one creature at a time with the other support rules at their original values. Ability use means at least one use in a game. First and final picks have different availability, so compare versions within a row. The tournament above uses all changes together.</p>
    <p><b>Starting Vitality changes</b> · {'Scree now starts at 4 instead of 5. Iri starts at 6 instead of 5.' if iri else 'Tarn now starts at 3 instead of 4. Tessel starts at 6 instead of 7.'}</p></div>"""
