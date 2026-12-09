"""Rough overflow check for text boxes and tables (Arial width estimate)."""
import sys, math
from pptx import Presentation
P = Presentation(sys.argv[1]); E = 914400
def lines(t, sz, w):
    per = max(1, int(w / (sz * 0.52 / 72))); return sum(max(1, math.ceil(len(l) / per)) for l in t.split('\n'))
for i, s in enumerate(P.slides, 1):
    for sh in s.shapes:
        if sh.has_text_frame and sh.text_frame.text.strip():
            w, h, tot = sh.width / E, sh.height / E, 0
            for p in sh.text_frame.paragraphs:
                t = ''.join(r.text for r in p.runs)
                if not t: continue
                sz = max([r.font.size.pt for r in p.runs if r.font.size] or [14])
                tot += lines(t, sz, w) * sz * 1.2 / 72 * 1.1 + (p.space_after.pt / 72 if p.space_after else 0)
            if (tot > h + 0.15 and sh.top / E + tot > 6.9) or tot > h + 0.6:
                print(f'S{i} TEXT {tot:.2f}/{h:.2f} {sh.text_frame.text[:40]!r}')
        if sh.has_table:
            tb, tot = sh.table, 0
            for r in tb.rows:
                mx = 0
                for j, c in enumerate(r.cells):
                    sz = max([ru.font.size.pt for p in c.text_frame.paragraphs for ru in p.runs if ru.font.size] or [12])
                    mx = max(mx, lines(c.text_frame.text, sz, tb.columns[j].width / E - 0.12) * sz * 1.2 / 72 + 0.06)
                tot += max(mx, r.height / E)
            if sh.top / E + tot > 6.85: print(f'S{i} TABLE bottom {sh.top / E + tot:.2f}')
print('checked', len(P.slides))
