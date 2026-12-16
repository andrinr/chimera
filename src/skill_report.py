"""Present the two-seat experiment and playable branches alongside the existing board study."""
import json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
def skill_report(slug):
    data=json.loads((root/'Checks/league.json').read_text())[slug]
    example=json.loads((root/'Checks/examples.json').read_text())[slug]
    def val(k):return f'{data[k]["mean"]:.1f}'
    def replay(i,title,at=0,seat=''):
        return f'<a target="_blank" href="replay.html?agent={i}&amp;at={at}'+(f'&amp;seat={seat}' if seat else '')+f'">{title} ↗</a>'
    def interval(k):return '–'.join(f'{x:.1f}' for x in data[k]['interval'])
    rows=''
    for k,name in [('noise','Random alternative on 25% of decisions'),('late','One random alternative after drafting'),('runner','One second choice after drafting')]:
        rows+=f'''<tr><td>{name}</td><td>{data[k+"Loss"]["n"]:,}</td><td>{val(k+"Base")}%</td><td>{val(k+"Score")}%</td><td>−{val(k+"Loss")} pp</td></tr>'''
    keys=example['first'];at=example['at']
    scenario=f'''<div class="case-note"><small>{slug} {example["board"]} &nbsp; / &nbsp; Round {example["round"]}</small>
    <h4>Try a decision from the tournament</h4><p>{example["who"]} plays {'South' if example["side"] else 'North'} next. Both links start one event before the decision. Step forward to compare the moves, or take over and play your own line.</p>
    <div class="actions">{replay(keys,example['lines'][0],at)}{replay(keys+1,example['lines'][1],at)}</div>
    <p class="fine">This example was selected because the winner changed. The table above includes every eligible comparison.</p></div>'''
    note=f"{data['open']} tests reached the observation cutoff and were excluded from paired scores." if data['open'] else 'All runs finished within the 64-round observation window.'
    return f'''<div id="skill">
    <small>Decision test &nbsp; / &nbsp; {slug} &nbsp; / &nbsp; {data["runs"]:,} runs</small>
    <h3>How much does one choice matter?</h3>
    <p class="lead">Changing one move after the final draft changed the result in <b>{val("lateChange")}%</b> of eligible tests, including draws. In <b>{val("lateReverse")}%</b>, the other side won outright. Replacing the preferred move with the strategy’s next choice changed the result in {val("runnerChange")}%.</p>
    <p>Two agents designed independent strategies. River values seals and a clear path to the enemy Nexus. Ridge weighs the danger of a counterattack. We ran them in both seats on {data["N"]:,} boards. Both used the same automatic draft and reaction rules. A win earns one point and a draw earns half.</p>
    <div class="stats results"><div><b>{val("River")}%</b>River score</div><div><b>{val("Ridge")}%</b>Ridge score</div><div><b>{val("north")}%</b>North score</div><div><b>{val("winCPU")}%</b>Wins vs built-in bot</div></div>
    <div class="scroll-table"><table><thead><tr><th>Change to one side</th><th>Pairs</th><th>Usual score</th><th>Changed score</th><th>Difference</th></tr></thead><tbody>{rows}</tbody></table></div>
    <p>Each pair compares the same side with and without the change. A lower score means the usual choice helped on average. Differences are in percentage points (pp). A random alternative improved the result in {val("lateBetter")}% of the single-move tests.</p>
    <details><summary>How we tested skill and starting advantage</summary>
    <p>Each board used one random seed and one of four computer styles, cycling evenly. Two games swapped the strategies between North and South. Each game supplied eight additional runs. For each seat we tested repeated mistakes, a single random alternative, a second choice and a match against the built-in opponent. These are paired comparisons, so the runs are related.</p>
    <p>The repeated test independently picked a different legal action with probability 25% whenever there was a choice. A changed action can affect later drafts. For the single-change tests we kept the entire game identical until the first activation for that side with a different visible outcome after the last draft. We then sampled a different legal action or asked the strategy to choose again after excluding its preferred outcome. Both strategies then resumed. Games with no such decision were excluded from those comparisons.</p>
    <p>The estimated drop for the single random alternative was {val("lateLoss")} points (approximate 95% interval {interval("lateLoss")}). For the next choice it was {val("runnerLoss")} points ({interval("runnerLoss")}). Intervals group all related runs by board. The North score interval was {interval("north")}%.</p>
    <p>When both seat-swapped games had winners, the same strategy won both in {val("bothSeats")}% of pairs. The rest went to the same seat, which also kept its opening draft. {note}</p>
    <p>These tests measure activation choices under automated drafting. They cannot tell us how much people learn with practice, how well humans draft or how much they enjoy the game.</p></details>
    {scenario}</div>'''
