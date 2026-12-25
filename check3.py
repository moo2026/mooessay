"""检查拾叶卷三的篇序、正文标题、分节、注释及回链。"""
from pathlib import Path
from xml.etree import ElementTree as X
from zipfile import ZipFile
import sys,csv
def check(f):
 with ZipFile(f)as z:
  assert z.testzip() is None
  pkg=X.fromstring(z.read('EPUB/package.opf'))
  m={e.get('id'):e.get('href') for e in pkg.findall('.//{*}item')}
  spine=[m[e.get('idref')] for e in pkg.findall('.//{*}itemref')]
  docs={s:X.fromstring(z.read('EPUB/'+s))for s in spine}
 catalog=list(csv.DictReader((Path(__file__).parent/'volume-3.csv').open(encoding='utf-8-sig')))
 targets=[e.get('href') for e in docs['nav.xhtml'].findall('.//{*}a')]
 assert targets==[t for r in catalog for t in ([r['EPUB锚点']]+(['a145.xhtml#s'+str(i) for i in range(1,11)]if r['篇名']=='山中杂记' else []))]
 assert spine[2:]==[r['EPUB锚点'].split('#')[0]for r in catalog]
 ids={k:{e.get('id') for e in b.iter() if e.get('id')}for k,b in docs.items()}
 notes=0
 for k,b in docs.items():
  assert len(ids[k])==len([e for e in b.iter()if e.get('id')])
  for a in b.findall('.//{*}a'):
   dest,anchor=a.get('href').split('#')
   assert anchor in ids[dest or k]
  for n in b.findall('.//{*}aside'):
   back=n.find('.//{*}a').get('href')[1:]
   ref=b.find('.//*[@id="'+back+'"]')
   assert any(e.get('href')=='#'+n.get('id') for e in ref.iter())
   notes+=1
 for r,k in zip(catalog,spine[2:]):
  b=docs[k].find('{*}body')
  assert b[0].text==r['篇名'] and b[1].text==r['作者']
  assert not any(e.get('class') in ('who','bio','sig')for e in b.iter())
  assert not any(x in ''.join(b.itertext()) for x in ['〔待核〕','原书第','�'])
 assert notes==29 and len(catalog)==337
 print(len(catalog),'篇',len(targets),'目录链接',notes,'组注释')
if __name__=='__main__':check(Path(sys.argv[1]))
