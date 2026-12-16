"""Offline painting reference built with the actual rendered meshes."""
from pathlib import Path
from base64 import b64encode
from paint import scheme,paints,patterns
from forces import words,affinity
from roster import heroes
from formats import resolve
out=Path(__file__).resolve().parents[1]/'Guide/dist'
names={'Fire':'Raspberry','Nature':'Leaf green','Stone':'Deep violet','Wind':'Sky blue'}
def chip(k):
    return f'<span style="display:inline-block;width:.84em;height:.84em;border-radius:50%;background:{paints[k]};margin-right:.35em;border:1px solid #142e481a"></span>{k}'
def key():
    return '<div style="display:flex;flex-wrap:wrap;gap:8px 24px">'+''.join(f'<span><b>{chip(k)}</b> · {v}</span>' for k,v in names.items())+'</div>'
def instructions():
    return """<p>Start with a white body. Find the first feature under its portrait and follow the edges of the sculpt with a small flat brush. Skim raised rims with the side of the bristles. On Pip, fill the open mouth instead. Leave recesses in the grille, loops and horns white.</p>
    <p>The second feature is optional. Keep paint off sockets, sliding tracks and moving surfaces. The base shows ownership. Read the force list for compatibility, especially on three-force creatures.</p>"""
def sheet(ids):
    html="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Chimera · Paint guide</title>
<style>
*{box-sizing:border-box}body{color:#132f47;font:16px/1.45 system-ui,sans-serif;margin:0;background-color:#f5f9fc;background-image:linear-gradient(#1b59920b 1px,transparent 1px),linear-gradient(90deg,#1b59920b 1px,transparent 1px);background-size:24px 24px}main{max-width:1140px;width:92%;margin:42px auto}h1,h2,b,small{font-family:ui-monospace,monospace}small{font-weight:700;color:#165887;text-transform:uppercase;letter-spacing:.13em}h1{font-size:clamp(2em,5vw,3em);letter-spacing:-.05em;margin:.2em 0 .5em}p{max-width:91ch}
section{display:grid;grid-template-columns:repeat(4,1fr);gap:16px}article{border:1px solid #b7cfde;background:#ffffff9c;position:relative;break-inside:avoid}img{width:100%;display:block;height:auto}h2{margin:0;font-size:21px}summary{font-weight:650;cursor:pointer;color:#165887}details{margin:1.4em 0}.info{padding:0 15px 16px}footer{font-size:13px;color:#496780;margin:4px 0 11px}.row{display:flex;justify-content:space-between;flex-wrap:wrap;font-size:13px;padding:4px 0;border-top:1px solid #d8e5eb}.row b{font-size:13px}article small{position:absolute;left:10px;top:10px;font-size:10px}
@media(max-width:860px){section{grid-template-columns:repeat(2,1fr);gap:10px}.info{padding:0 10px 10px}}@media(max-width:360px){section{grid-template-columns:1fr}}@page{size:A4;margin:9mm}@media print{*{print-color-adjust:exact}main{width:100%;margin:0}body{background:white;font-size:10px}section{grid-template-columns:repeat(4,1fr);gap:5px}h1{font-size:22px}h2{font-size:14px}.row,.row b,footer,article small{font-size:9px}.info{padding:0 7px 6px}article small{left:5px;top:4px}img{height:30mm;object-fit:contain}details{margin:6px 0}details p{margin:3px 0}summary{display:none}details>*{display:block}footer{margin:1px 0}.row{padding:1px 0}}
</style><main><small>Chimera &nbsp; / &nbsp; Workshop &nbsp; / &nbsp; 0.22</small><h1>Creature paint guide</h1>"""
    html+=key()+'<details open><summary>Painting the raised features</summary>'+instructions()+'</details><section>'
    mini,medium=resolve()
    for i in ids:
        a,b=scheme(i);name=heroes[i-1][0]
        group='Mini' if i in mini['creatures'] else 'Medium' if i in medium['creatures'] else 'Collection'
        pic=b64encode((out/f'art/glaze/card{i}.png').read_bytes()).decode()
        html+=f'<article><small>{group}</small><img width="440" height="400" alt="{name}" src="data:image/png;base64,{pic}"><div class="info"><h2>{name}</h2><footer>{words(affinity[i-1])}</footer><div class="row"><span>{patterns[i][0][1]}</span><b>{chip(a)}</b></div><div class="row"><span>{patterns[i][1][1]}</span><b>{chip(b)}</b></div></div></article>'
    return html+'</section></main></html>'
def publish():
    v,w=resolve()
    ids=v['creatures']+[i for i in w['creatures'] if i not in v['creatures']]+[i for i in range(1,17) if i not in w['creatures']]
    assert len(set(ids))==len(ids)==16
    (out/'Paint.html').write_text(sheet(ids))
if __name__=='__main__':publish()
