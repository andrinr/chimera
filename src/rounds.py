"""A round in four steps, with seat and draft examples for each format."""
from reference import ACTIONS,svg

def timeline(v):
    drafts=v['drafts']
    medium=drafts==5
    tabs=''.join(f'<button type="button" data-round="{i}" aria-pressed="{str(i==1).lower()}">{i}</button>' for i in range(1,drafts+1))
    scenario=('12&at=16&seat=south','Tessel’s Burrow','Is the extra move worth a spark?') if medium else ('11&at=14&seat=north','Sola’s Second Heart','Would you save Sola or let her return at dusk?')
    actions=''.join(f'<li><b>{svg(word)}{name}</b><span>{rule}</span><em>{example}</em></li>' for name,word,rule,example in ACTIONS)
    return f'''
    <section id="rounds"><div class="wrap"><small>04 &nbsp; / &nbsp; Rules</small><h2>Playing a round</h2>
    <p class="lead">On your turn, use <b>one ready creature</b>. Move it if you like, choose one action, then let your opponent take a turn. When both sides are out of turns, score the seals.</p>
    <div class="orderDemo" data-drafts="{drafts}">
     <div class="roundChooser"><strong>Round</strong><div role="group" aria-label="Example round">{tabs}<button type="button" data-round="{drafts+1}" aria-pressed="false">{drafts+1}+</button></div>
      <span>Draft Priority goes to North in odd rounds and South in even rounds.</span></div>
     <div class="lateControl" data-late hidden><button type="button" data-prev aria-label="Previous reserve round">−</button><strong>Round <span data-count></span></strong><button type="button" data-next aria-label="Next reserve round">+</button><span>No round limit</span></div>
     <div class="roundRail" aria-live="polite"></div>
    </div>
    <ol class="roundPath">
    <li id="draft"><div><small><span data-lead></span> leads</small><h3 data-early>Refresh and draft</h3><h3 data-late hidden>Refresh and call reserves</h3>
     <p>Ready every survivor. Reset tools and once-per-round abilities. Reset to <b>{"2 sparks" if medium else "1 spark"} each</b>. Add any unspent map sparks collected last round. Leave unclaimed pickups on the board.</p>
     <p data-early><b><span data-lead></span></b> picks a creature first and deploys first. <b><span data-other></span></b> picks an upgrade first and takes the first turn. Each player gets one creature and one upgrade. Draft through round {drafts}.</p>
     <p data-late hidden>Drafting is over. If you have no creatures left, spend your reserve ring to call one undrafted creature. Each player can do this once.</p></div>
     <div class="turnExample"><small data-example></small><div data-early class="pickSequence"></div><p data-late hidden>If both players need a reserve, <span data-lead></span> chooses first. If neither needs one, go to step 3.</p></div></li>
    <li id="deploy"><div><small><span data-lead></span> first</small><h3 data-early>Deploy and equip</h3><h3 data-late hidden>Deploy reserves</h3>
     <p>Put the new creature on your base. Choose an empty friendly <b>IN</b> tile. If all are full, use the closest empty land tile to your Nexus. The creature is ready.</p>
     <p data-early>Check sockets before picking. Add your upgrade to your supply. <b>Attach one part or save them all.</b> Fit one new or saved part to an ally with every required force and a free matching socket. This costs no action. You can’t voluntarily remove a fitted part.</p>
     <p data-early>From draft 2, a <a href="#evolution">graft</a> can replace this attachment once per game.</p>
     <p data-late hidden>A reserve gets no upgrade or free attachment. It can still salvage during its turn.</p></div>
     <div class="turnExample withPiece"><img alt="" loading="lazy" src="art/glaze/card13.png?v=23" data-example-piece><small>Example · Yarrow</small>
      <p data-early>Attach Armor to Yarrow now or save it for another ally in a later draft.</p><p data-late hidden>If Yarrow is still available, she can enter ready to heal an ally.</p></div></li>
    <li class="activeStep" id="actions"><div><small><span data-other></span> starts</small><h3>Alternate turns</h3>
     <p>Pick a ready creature. Stay put or move up to <b>2 hexes</b> through empty spaces you can enter. Orun normally moves 1. Then choose one action.</p></div>
     <div class="turnExample withPiece"><img alt="" loading="lazy" src="art/glaze/card14.png?v=23" data-other-piece><small>Example · Kite</small><p>Move two hexes and pay 1 spark to Dash one more, or stop beside an enemy and battle. You can’t do both.</p></div>
     <div class="sparkRule"><b>ϟ Spend 1 spark</b> to Dash or use any triangle Act. A marked reaction also costs 1. Pay before resolving, even if cancelled. Movement, Battle, Strike, Salvage, Pass and saves are free.<p><b>Keep map sparks for one extra round.</b> Collect after your turn. Spend regular sparks first, then older pickups, then new ones. At refresh, return everything except unused pickups from the round just finished. Move those into your regular pile and take your allowance.</p><p><b>Example.</b> Pick up a spark in round 1 and save it. Start round 2 with {3 if medium else 2}. That pickup expires before round 3.</p></div>
     <div class="turnActions"><div><small>Action</small><small>What you do</small><small>Example</small></div><ul>{actions}</ul></div>
     <div class="finish"><p><b>Finish your turn.</b> Only the active creature takes a pickup on its final hex. Turn it sideways to show it’s spent{" unless it readied itself" if medium else ""}. If your opponent runs out, finish your remaining turns. You might also start the next round.</p>
     <p><b>Reactions</b> can happen on either player’s turn. They don’t spend another action. At 0 or −1 Vitality, you may discard {"an unlocked" if medium else "a"} fitted part to stay at 1. Otherwise the creature falls unless saved by Second Heart. <a href="#combat">See saves and fallen parts</a></p>
     <details class="turnLesson"><summary data-turn-heading></summary><small data-turn-label></small><div class="moveRun"></div><p data-turn-end></p></details></div></li>
    <li id="dusk"><div><small>Both players</small><h3>Score at dusk</h3><p>Resolve Regrowth, then Sola’s return.{" Remove locks." if medium else ""} Each occupied seal deals <b>1 damage</b> to the opposing Nexus. Score both sides at once. If both survive, pass Draft Priority and start the next round.</p></div>
     <div class="turnExample"><small>Both Nexuses at 2</small><p>North holds two seals and South holds one. South drops to zero. North wins with 1 health left.</p></div></li>
    </ol>
    <div class="tryTurn"><div><small>Practice · {scenario[1]}</small><p>{scenario[2]}</p></div><a class="btn" href="replay.html?agent={scenario[0]}&amp;try=1" target="_blank">Try this turn ↗</a></div>
    <h3 class="referenceHead">Questions during play</h3>
    '''
