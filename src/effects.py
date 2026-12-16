"""Single trigger, effect, amount, target and optional cost for each Mini/Medium rule."""
import json
from pathlib import Path
from html import escape
from sculpt import shapes
from forces import labels
base=Path(__file__).resolve().parents[1]
book=json.loads((base/'src/effects.json').read_text())
def keyword_script():
    from reference import ACTIONS
    return ((base/'Guide/keywords.js').read_text()
            .replace('__ABILITY_BOOK__',json.dumps(book,ensure_ascii=False))
            .replace('__ACTION_BOOK__',json.dumps([a[:3] for a in ACTIONS],ensure_ascii=False)))
def icons():
    paths=json.loads((base/'Guide/print-icons.js').read_text().split('=',1)[1].strip().rstrip(';'))
    for name,shape in zip(labels,shapes.values()):
        paths[name]='M'+' '.join(f'{12+9*x:.2f},{12-9*y:.2f}' for x,y in shape)+'Z'
    paths['Act']='M5 3L20 12L5 21Z'
    return paths
def print_script():
    return 'const printIcons='+json.dumps(icons(),separators=(',',':'))+';'
def effect_text(kind,num,illustrated=False):
    rows=[]
    for when,word,amount,note,*cost in book[kind][str(num)]:
        label=' '.join([word,amount]).strip()
        if illustrated:
            label=f'<svg style="width:15px;height:15px;vertical-align:middle;fill:#15577a" aria-hidden="true" viewBox="0 0 24 24"><path fill-rule="evenodd" d="{icons()[word]}"/></svg> <b>{escape(label)}</b>'
            if 'Act' in when:when='▶ '+when
        rows.append(' · '.join([when]+(['ϟ 1 spark'] if cost else [])+[label,note]))
    return ('<br>' if illustrated else ' ').join(rows)
