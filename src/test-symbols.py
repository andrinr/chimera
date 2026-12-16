"""Compare primary effects and timing with the physical engravings."""
from effects import book,icons
from insignia import bodies,gear,counts,values,act,tools
from forces import side
import re
n=0
for kind,words,dots,triangles in [('units',bodies,counts,act),('parts',gear,values,tools)]:
    for key,rows in book[kind].items():
        i=int(key)
        trigger,word,amount,*rest=rows[0]
        assert word==words[i] and word in icons(),(kind,key,word,words[i])
        assert (i in triangles)==bool(re.search(r'\bAct\b',trigger)),(kind,key,trigger)
        number=int(amount) if amount.lstrip('+').isdigit() else 0
        if kind=='parts' and i in side:
            # The narrow rotor carries only the effect and force icons. Twin Heads
            # supplies its numeric amount on its card.
            assert i not in tools and i not in dots
            assert number==(1 if i==19 else 0)
        else:
            assert number==dots.get(i,0),(kind,key,number)
        n+=1
assert n==28
print(n,'primary abilities match the engraving keywords and Act triangles. Body and top clip amounts match. Side rotors use icons only.')
