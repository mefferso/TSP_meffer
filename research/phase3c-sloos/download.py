import re, pathlib, subprocess, hashlib, json, threading, os
from urllib.parse import urljoin, urlparse
from concurrent.futures import ThreadPoolExecutor
from lxml import html
root='https://www.federalreserve.gov'
base=pathlib.Path('cache'); base.mkdir(exist_ok=True)
def get(url):
  assert urlparse(url).netloc=='www.federalreserve.gov'
  p=base/hashlib.sha256(url.encode()).hexdigest()
  if not p.exists():
    t=p.with_suffix(f'.{os.getpid()}-{threading.get_ident()}.tmp')
    a=subprocess.run(['curl','-fsSL','--retry','1','--max-time','22',url,'-o',str(t)],capture_output=True)
    if a.returncode: t.unlink(missing_ok=True);return None
    t.rename(p)
  return p
def xml(p):return html.parse(str(p))
def params():
  index=get(root+'/data/sloos.htm')
  links=[]
  for a in xml(index).xpath('//a[@href]'):
    u=urljoin(root,a.get('href')); m=re.search(r'(?:snloansurvey/|sloos[-/])(20[0-1][0-9]|202[01]|199[7-9])(\d\d)',u,re.I)
    if m:links.append((''.join(m.groups()),a.text_content().strip(),u))
  return list(dict.fromkeys(links))
def report(value):
  code,mon,url=value
  p=get(url)
  if p is None: return dict(id=code,month=mon,release=url,fetch_failure=True)
  d=xml(p)
  links=[]
  for a in d.xpath('//a[@href]'):
    label=' '.join(a.text_content().split()); u=urljoin(url,a.get('href'))
    if urlparse(u).netloc!='www.federalreserve.gov' or not re.search(r'/data/(?:sloos|documents)/|/boarddocs/snloansurvey/',u,re.I): continue
    if re.search(r'chart data|full report|full survey|table\s*1\b|ascii|data tables?',label,re.I) or re.search(r'/(?:[^/]*(?:fullrep(?:ort)?|tab(?:le)?-?1|summary)|blpd)\.(?:pdf|htm)$',u,re.I):
      links.append((label,u))
  if '/data/sloos/sloos-' in url:
    links.append(('Board full release PDF (standard path)',f'{root}/data/documents/sloos-{code}-fullreport.pdf'))
  receipts={}
  for label,u in dict.fromkeys(links):
    x=get(u)
    receipts[u]=dict(label=label,file=x.name if x else None)
  return dict(id=code,month=mon,release=url,release_file=p.name,links=receipts)
if __name__=='__main__':
  with ThreadPoolExecutor(8) as ex: data=list(ex.map(report,params()))
  pathlib.Path('inventory.json').write_text(json.dumps(data,indent=2)+'\n')
  for a in data: print(a['id'],a['month'],[(v['label'],u.split('/')[-1],v['file'] is not None) for u,v in a.get('links',{}).items()])
