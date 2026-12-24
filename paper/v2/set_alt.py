"""Write each figure's alt text into the image's hidden description (wp:docPr descr), in figure order."""
import sys, zipfile, json, re, shutil, html
src, dst = sys.argv[1], sys.argv[2]; alts = json.load(open('alt_texts.json'))
zin = zipfile.ZipFile(src); xml = zin.read('word/document.xml').decode('utf8')
i = [0]
def rep(m):
    a = alts[i[0]] if i[0] < len(alts) else ''; i[0] += 1
    tag = re.sub(r'\sdescr="[^"]*"', '', m.group(0)); return tag.replace('<wp:docPr', f'<wp:docPr descr="{html.escape(a, quote=True)}"', 1)
xml = re.sub(r'<wp:docPr\b[^>]*/?>', rep, xml)
assert i[0] == len(alts), (i[0], len(alts))
zout = zipfile.ZipFile(dst, 'w', zipfile.ZIP_DEFLATED)
for it in zin.infolist(): zout.writestr(it, xml if it.filename == 'word/document.xml' else zin.read(it.filename))
zout.close(); print('alt texts set:', i[0])
