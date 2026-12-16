"""Read paired outcomes and held-out opening tests. Percentages retain draws in denominator."""
import gzip,json
from opening_scan import root,load,rate,category,tag
from collections import Counter
def draft_report(slug):
    base=root/'Checks'
    data=json.load(gzip.open(base/f'{slug}-picks.json.gz'))
    examples=json.loads((base/'draft-examples.json').read_text())
    x=next(r for r in examples if r['slug']==slug)
    screen=load(base/f'{slug}-screen.csv')
    results=load(base/f'{slug}-confirm.csv')
    assert len(data)==2048 and all(r['games']==4096 and 0<=r['open']<r['games'] for r in results)
    modes=['ranked','uniform','first','weak','firstPlus','weakPlus','rankedPlus','firstLate','weakLate']
    totals={k:Counter(r[k]['out'] for r in data) for k in modes}
    assert all(None not in d for d in totals.values())
    def pct(k):return f'{100*totals[k][1]/len(data):.1f}%' if k in totals else '—'
    def table(head,rows):
        return '<div class="scroll-table"><table><thead><tr>'+''.join(f'<th>{c}</th>' for c in head)+'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<td>{c}</td>' for c in row)+'</tr>' for row in rows)+'</tbody></table></div>'
    rates=table(['Your draft','Standard play','Agent from start','Agent after last draft'],[(title,pct(k),pct(k+'Plus'),pct(k+'Late')) for k,title in [('ranked','Top two'),('uniform','Random'),('first','Weak first round only'),('weak','Bottom two throughout')]])
    def group(c):return sorted([r for r in results if category(r)==c],key=rate,reverse=True)
    def score(r):return f'{100*rate(r):.1f}%'
    def title(r):return ' + '.join(tag(r))+(' †' if r['donorMask'] else '')
    def pairs(rows):
        return table(['Two-upgrade plan','Score','Both fitted','vs replacement'],[(title(r),score(r),f"{100*r['paired']/r['games']:.1f}%",f"{100*r['lift']/r['control']:+.1f} pp" if r['control'] else '—') for r in rows])
    body=group('body')[0];kit=group('single')[0];plans=group('pair')
    tessel=next(r for r in plans if tag(r)==('Tessel','Armor','Fangs'))
    more=table(['Opening creature','Score','Opening + upgrade','Score'],[(title(a),score(a),title(b) if b else '',score(b) if b else '') for a,b in zip(group('body'),group('single')+[None]*12)])
    count=Counter(category(r) for r in screen)
    loss=totals['weak'][-1]
    flips=sum(r['weak']['out']==-1 and r['weakLate']['out']==1 for r in data)
    reverse=sum(r['weak']['out']==1 and r['weakLate']['out']==-1 for r in data)
    url=lambda d:f"replay.html?agent={x['index']+d}&amp;at={x['at']}"
    seat=['North','South'][x['side']]
    return f'''<div id="draft-study">
    <small>Draft study &nbsp; / &nbsp; {slug.title()}</small>
    <h3>Can you rescue a weak draft?</h3>
    <p>Against a strong draft, picking from the bottom two throughout won <b>{pct('weak')}</b> with standard play. Letting River or Ridge choose every activation lifted that to <b>{pct('weakPlus')}</b>. One weak opening round was easier to recover from.</p>
    {rates}
    <p>These are outright wins in 2,048 games per cell. Draws stay in the denominator. A dash means we skipped that test. When the agent took over after the final draft, it turned <b>{flips} of {loss:,} losses into wins</b> with the same weak picks. It also turned {reverse} wins into losses.</p>
    <div class="case-note"><small>Board {x['n']} &nbsp; / &nbsp; Round {x['round']}</small><h4>{seat} trails {x['hp'][x['side']]}–{x['hp'][1-x['side']]}. What would you do?</h4>
    <p>Both replays start at the same decision after the last draft. Compare the computer’s line with {x['agent']}’s comeback, or play {seat} yourself.</p>
    <div class="actions"><a href="{url(0)}">Standard play ↗</a><a href="{url(1)}">{x['agent']}’s recovery ↗</a><a href="{url(1)}&amp;seat={seat.lower()}">Take over {seat} ↗</a></div></div>
    <details><summary>How we tested draft skill</summary><p>We sampled 1,024 distinct boards and played both seats. The opponent always drew from its top two. Each round, the drafter ranked creatures by averaging their opening score and best remaining compatible upgrade score, then ranked upgrades for the new recruit. Weak picks came from the bottom two, random picks from the whole pool. With no compatible upgrade, the part went into reserve. Picks were scripted in advance, without grafts or tactical counterpicks.</p>
    <p>We cycled four standard playing styles, matching both sides. In the agent columns we kept both draft plans, preferred entries and seeds fixed and changed who chose your activations. Occupied spaces can force a different landing. Late tests include games already decided. These results measure these bots and their rankings. Human skill and enjoyment still need table tests.</p></details>
    <h3>Which builds deserve a balance test?</h3>
    <p><b>{title(body)}</b> led the creature openings at {score(body)} with a random compatible part. <b>{title(kit)}</b> led the single-upgrade openings at {score(kit)}. The first combination to test across both sizes is <b>Armor + Fangs</b>. On Tessel it scored {score(tessel)}, up {100*tessel['lift']/tessel['control']:.1f} percentage points over swapping the second pick.</p>
    {pairs(plans[:5])}
    <p>Score counts a win as one and a draw as half. Both fitted shows how often both upgrades were on the opener after fitting the second. † A graft requires a donor. The replacement column measures the change in percentage points against another legal second choice where available.</p>
    <details><summary>Compare all {len(results)} retested openings</summary>
    <p>The two rankings below are independent. Each opening had 4,096 fresh games, balanced across seats and four matching play styles. Unfinished games at round 64 were excluded from opening scores ({sum(r['open'] for r in results)} across these openings).</p>{more}{pairs(plans)}</details>
    <details><summary>What the combination test can tell us</summary>
    <p>We screened {count['body']} creatures, {count['single']} single-upgrade starts and {count['pair']} two-upgrade plans on one host by round two. We retested every creature and selected builds on fresh seeds. We reserved their picks and any required donor against random compatible opposition. In ordinary play your opponent can take those parts first.</p>
    <p>Where both orders worked we alternated them. The replacement runs kept the opener, opponent’s early picks, board and seed fixed. Changing one pick also changes the remaining pool. The scores include failed plans. They flag strong starts under these conditions and cannot establish that a build dominates human games.</p></details></div>'''
