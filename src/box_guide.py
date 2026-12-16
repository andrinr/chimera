"""Six layers, with counts derived from the same manifests as the print plates."""
import csv
from collections import Counter
from formats import root
def diagram(slug):
    counts=Counter()
    for name in (['Mini','Medium'] if slug=='medium' else ['Mini']):
        for row in csv.DictReader((root/'Guide/dist'/f'{name}.csv').open()):
            counts[row['Part'].split('/')[1]]+=int(row['Quantity'])
    bottom=sum(counts[k] for k in ['ElementBodies','Base','Eye','Rail'])
    total=sum(counts.values())
    layers=[(9,'Lid','White cover'),(24,'Field pieces',f'{total-bottom} parts · tiles, Nexuses, top clips and counters'),(42,'Field tray','Tile compartments'),(59,'Retainer','Grid over the figures'),(73,'Figures and rails',f'{bottom} parts · {counts["ElementBodies"]} creatures and {counts["Rail"]//3} side assemblies'),(91,'Base tray','Recesses for the figures')]
    marks=''.join(f'<div style="top:{p}%"><b>0{i}</b><span><strong>{a}</strong>{b}</span></div>' for i,(p,a,b) in enumerate(layers,1))
    views=[(slug,f'All {total} parts',f'{counts["ElementBodies"]} bodies · {counts["Base"]} base parts'+(' · 2 eye parts' if counts['Eye'] else '')+f' · {counts["Elements"]} top clips · {counts["Rail"]} side parts · 8 Nexus parts · 2 sleeves · {counts["Markers"]} markers · {counts["Map"]-8} tiles · 8 pickups and sparks')]
    if slug=='medium':views.append(('extra','47 additions','4 bodies · 12 base parts · 2 eye parts · 5 top clips · 3 side parts · 3 markers · 18 tiles'))
    def shot(key,alt):
        src=f'art/glaze/{key}.png?v=23'
        return f'<a href="{src}" title="Enlarge {alt}"><img src="{src}" loading="lazy" alt="{alt}"></a>'
    buttons=''.join(f'<button data-sheet="{k}" aria-pressed="{str(i==0).lower()}">{label}</button>' for i,(k,label,cap) in enumerate(views)) if len(views)>1 else f'<h4>All {total} parts</h4>'
    sheets=''.join(f'<div data-stock="{k}" {"" if i==0 else "hidden"}>{shot(k+"-loose",label+" laid out individually")}<p>{cap}</p></div>' for i,(k,label,cap) in enumerate(views))
    parking='Park Wings on Tessel, Mirror Scales on Orun and Echo Bell on Sola.' if slug=='mini' else 'Park Wings on Tessel, Mirror Scales on Orun, Echo Bell on Sola and Twin Heads on Kite.'
    return f'''<div id="exploded"><small>{slug.title()} &nbsp; / &nbsp; Exploded view</small><h3>Inside the travel case</h3>
    <p>Unpack from the lid down. The two trays hold {total} printed game parts. Select either drawing to zoom in.</p>
    <div class="box-grid"><div class="layers">{shot(slug+"-case",slug.title()+" game and four case parts in packing order")}{marks}</div>
    <div class="parts-sheet"><div class="group">{buttons}</div>{sheets}</div></div>
    <p><b>For travel</b> · Remove the top clips and lower both crowns. {parking} Seat the retainer tips down. The case fits the full collection, so pad unused wells and gaps above short stacks before adding the foam sheet and straps.</p>
    <div class="actions"><a href="Travel-case.zip">Full-size case files ↓</a><a href="Collection.html#pack">Full packing guide ↗</a><a href="#printing">Print plan ↓</a></div></div>'''
