import csv, re, json, hashlib, zipfile, subprocess, decimal, calendar, datetime as dt
from pathlib import Path
from xml.etree.ElementTree import iterparse
from zoneinfo import ZoneInfo
from download import xml, base
D=decimal.Decimal
E=ZoneInfo('America/New_York')
Q={'January':1,'April':2,'May':2,'July':3,'August':3,'October':4,'November':4,'March':1,'September':3}
SPECIAL={'199810','200103','202009'}
DT=r'(January|February|March|April|May|June|July|August|September|October|November|December)\s+(\d{1,2}),\s*(\d{4})'
CLOCK=r'(\d{1,2})(?::(\d{2}))?\s*([ap])\.?\s*m\.?'
CATS=['tightened considerably','tightened somewhat','remained basically unchanged','eased somewhat','eased considerably','total']
SER={'SUBLPDCILS_N.Q':'large','SUBLPDCISS_N.Q':'small'}
def txt(x): return ' '.join(x.split())
def sha(f): return hashlib.sha256(f.read_bytes()).hexdigest()
def pdf(p,pages=3):
    a=subprocess.run(['pdftotext','-layout','-f','1','-l',str(pages),str(p),'-'],capture_output=True,text=True,errors='replace')
    return a.stdout if a.returncode==0 else ''
def get_dt(m): return dt.date(int(m[3]),list(calendar.month_name).index(m[1].title()),int(m[2]))
def get_clock(m):return dt.time(int(m[1])%12+12*(m[3].lower()=='p'),int(m[2] or 0))
def number(s):
    s=s.strip().replace('−','-')
    return D(s) if re.fullmatch(r'[+-]?\d+(?:\.\d+)?',s) else None
def qu(s):
    m=re.fullmatch(r'(\d{2}|\d{4})\s*:\s*([1-4])',s.strip())
    if not m:return None
    y=int(m[1]); return (y+(1900 if y>=90 else 2000) if y<100 else y,int(m[2]))
def chart(p,u,q,special=False):
    if u.lower().endswith('.txt'):
        t=p.read_text(errors='replace')
        # Collect only first figure panel about tightening standards; stop at the following panel/figure.
        lines=t.splitlines(); start=next((i for i,l in enumerate(lines) if re.search('tightening standards',l,re.I)),None)
        if start is None:return None
        res=[]
        for line in lines[start+1:]:
            if re.match(r'\s*(?:figure\s+\d|panel\s+[2-9]|table\s+[2-9])',line,re.I):break
            found=re.match(r'\s*(\d{2}(?:\d{2})?\s*:\s*[1-4]|Sept\.?)[\s,]+(.+)',line,re.I)
            if found:
                key=qu(found[1]); v=[number(x) for x in re.split(r'[\s,]+',found[2].strip())]
                if (key==q and not special) or (special and found[1].lower().startswith('sept')):res.append(v)
        if not res or any(x!=res[0] for x in res):return None
        v=res[0]
        return (v[0],v[1],'joint_chart') if len(v)==2 else (None,v[2],'separate_chart') if len(v)==3 else None
    parsed=xml(p)
    for table in parsed.xpath('//table'):
        rs=table.xpath('.//tr')
        if not rs:continue
        heading=txt(' '.join(r.text_content() for r in rs[:3])).lower()
        caption=txt(' '.join(table.xpath('./caption//text()'))).lower()
        if not ('tightening standards' in heading+caption and ('c&i' in heading+caption or 'commercial' in heading+caption)):continue
        for tr in rs:
            c=[txt(x.text_content()) for x in tr.xpath('./td|./th')]
            if c and ((not special and qu(c[0])==q) or (special and re.fullmatch(r'Sept\.?',c[0],re.I))) and len(c)>=3:
                a,b=number(c[1]),number(c[2]); return a,b,'joint_chart'
def grouped_counts(p,u):
    records=[]
    if u.lower().endswith('.pdf'):
        t=pdf(p,2)
        heading_lines=t.splitlines()
        for line in heading_lines:
            s=txt(line).lower()
            if 'all respondents' in s:records.append(('domestic',None,None))
            if re.search(r'^[a-c]\. standards for',s):records.append(('heading',s,None))
            for label in CATS:
                m=re.match(r'\s*'+label+r'\s+(\d+)\*?\s+([\d.]+)',line,re.I)
                if m:records.append((label,int(m[1]),D(m[2])));break
    else:
        tree=xml(p)
        for e in tree.getroot().iter():
            if e.tag in ('h2','h3','h4','h5','p','caption'):
                s=txt(e.text_content()).lower()
                if len(s)<220 and ('standards for large' in s or 'standards for small' in s or 'standards for middle' in s):
                    records.append(('heading',s,None))
            if e.tag=='tr':
                cc=[txt(t.text_content()) for t in e.xpath('./th|./td')]
                if 'All Respondents' in cc:records.append(('domestic',None,None))
                if len(cc)>=3 and cc[0].lower() in CATS and re.fullmatch(r'\d+\*?',cc[1]) and number(cc[2].strip('*')) is not None:
                    records.append((cc[0].lower(),int(cc[1].strip('*')),number(cc[2].strip('*'))))
    out=[]; current={}; head=None; domestic=False
    for k,v,pp in records:
        if k=='heading': head=v
        elif k=='domestic':domestic=True
        elif k==CATS[0]:current={k:(v,pp)}
        elif current:current[k]=(v,pp)
        if k=='total' and len(current)==6 and domestic:
            count={k:z[0] for k,z in current.items()}; pct={k:z[1] for k,z in current.items()}; n=count['total']
            assert sum(count[k] for k in CATS[:-1])==n and n>0
            assert all(abs(pct[k]-D(100)*count[k]/n)<=D('0.051') for k in CATS[:-1])
            delta=count[CATS[0]]+count[CATS[1]]-count[CATS[3]]-count[CATS[4]]
            out.append((head,n,delta,(D(100)*delta/n).quantize(D('.1'),rounding=decimal.ROUND_HALF_UP)))
            current={};domestic=False;head=None
            if len(out)==3:break
    return out
def snapshot():
    f=Path('SLOOS.zip');ret={}
    with zipfile.ZipFile(f) as z,z.open('SLOOS_data.xml') as ip:
        a=None
        for ev,e in iterparse(ip,events=('start','end')):
            t=e.tag.rsplit('}',1)[-1]
            if ev=='start' and t=='Series':a=SER.get(e.get('SERIES_NAME'))
            if ev!='end':continue
            if t=='Series':a=None
            if t=='Obs' and a:
                date=e.get('TIME_PERIOD')
                if date<='2021-12-31':
                    day=dt.date.fromisoformat(date);q=(day.year,(day.month+2)//3)
                    row=ret.setdefault(q,{})
                    if a in row:raise ValueError(q)
                    row[a]=number(e.get('OBS_VALUE','')) if e.get('OBS_STATUS')=='A' else None
            e.clear()
    assert set(ret)=={(y,q) for y in range(1990,2022) for q in range(1,5) if (y,q)>=(1990,2)}
    return ret
def release_record(a,rest):
    code=a['id']; q=(int(code[:4]),Q[a['month']]); special=code in SPECIAL
    r=dict(release_id=code,survey_quarter=None if special else '%04dQ%d'%q,survey_month_label=a['month'],archive_url=a['release'],classification='special_not_quarterly' if special else 'unresolved',exact_for_release_et=None,published_date=None,published_date_class=None,cutoff_rule=None,footer_date=None,footer_clock_et_as_stated_or_inferred=None,footer_timestamp_is_not_first_release=True)
    if not a.get('release_file'):return r
    p=base/a['release_file']; r['archive_sha256']=sha(p)
    page=txt(xml(p).getroot().text_content()); m=re.search(r'Last update:\s*'+DT,page,re.I)
    if m:
        r['footer_date']=get_dt(m).isoformat()
        clock=re.match(r'[,\s]+'+CLOCK,page[m.end():],re.I)
        if clock:r['footer_clock_et_as_stated_or_inferred']=get_clock(clock).strftime('%H:%M')
        r['published_date']=r['footer_date'];r['published_date_class']='board_footer_date_proxy'
    links=[(u,base/refer['file'],refer['label']) for u,refer in a['links'].items() if refer['file']]
    for u,p,l in links:
        if u.lower().endswith('.pdf') and re.search(r'full|summary|cover',u,re.I):
            t=txt(pdf(p,1))
            m=re.search(r'for release at\s+'+CLOCK+r'\s+(?:E\.?T\.?|EDT|EST|Eastern Time)\s+'+DT,t,re.I)
            if m:
                y=dt.datetime.combine(get_dt(re.match(DT,' '.join([m[4],m[5]+',',m[6]]),re.I)),get_clock(m),tzinfo=E)
                # Cross-check release cover against the indexed survey, not merely the calendar quarter.
                if y.year!=q[0] or (y.month+2)//3!=q[1] or (r['footer_date'] and abs((y.date()-dt.date.fromisoformat(r['footer_date'])).days)>7):
                    continue
                r.update(exact_for_release_et=y.isoformat(),exact_for_release_utc=y.astimezone(dt.timezone.utc).isoformat(),published_date=y.date().isoformat(),published_date_class='board_press_cover',publication_url=u,publication_sha256=sha(p));break
    if code=='199905':
        r.update(published_date='1999-05-21',published_date_class='explicit_original_date_on_revised_release',edition_warning='archive notes revision after first release; not a first-vintage observation')
    r['cutoff_rule']=('after_or_at_noon_next_verified_posting_session' if r['exact_for_release_et'] and y.hour>=12 else 'before_noon_if_verified_posting_day') if r['exact_for_release_et'] else ('conservative_next_verified_posting_session_after_date_proxy' if r['published_date'] else None)
    found=None
    for u,p,l in links:
        if re.search(r'chart data|ascii',l,re.I) or re.search(r'chart[-_]?data|\.txt$',u,re.I):
            v=chart(p,u,q,code=='199810')
            if v and (v[0] is not None or v[1] is not None):
                found=v; r.update(chart_url=u,chart_sha256=sha(p));break
    table=None
    for u,p,l in sorted(links,key=lambda z: z[0].lower().endswith('.pdf')):
        if not re.search(r'tab(?:le)?-?1|/blpd\.pdf',u,re.I):continue
        try: g=grouped_counts(p,u)
        except (ValueError,AssertionError):g=[]
        if len(g)>=2:
            # Prefer a source whose first two groups retain visible borrower labels.
            if table is not None and not all(row[0] for row in g[:2]): continue
            table=g;r.update(table1_url=u,table1_sha256=sha(p),large_or_first_question=g[0][0],small_or_second_question=g[1][0])
            if all(row[0] for row in g[:2]):break
    if special:
        if found and code=='199810':r.update(special_large_mid_pp=found[0],special_small_pp=found[1])
        return r
    r.update(current_sdmx_large_mid_pp=rest[q]['large'],current_sdmx_small_pp=rest[q]['small'])
    if table:
        if re.search(r'small',table[1][0] or '',re.I) and re.search(r'middle',table[0][0] or '',re.I):
            r.update(table_structure='joint_large_and_middle',table_large_n=table[0][1],table_small_n=table[1][1],table_large_net_n=table[0][2],table_small_net_n=table[1][2],table_large_mid_pp=table[0][-1],table_small_pp=table[1][-1])
        elif len(table)==3 and re.search('middle',table[1][0] or '') and re.search('small',table[2][0] or ''):
            r.update(table_structure='separate_large_and_middle',table_large_only_n=table[0][1],table_middle_only_n=table[1][1],table_small_n=table[2][1],table_large_only_pp=table[0][-1],table_middle_only_pp=table[1][-1],table_small_pp=table[2][-1])
        else:r['table_structure']='unverified_question_heading'
    if found:
        r.update(vintage_large_mid_pp=found[0],vintage_small_pp=found[1],values_method=found[2])
    if r.get('table_structure')=='joint_large_and_middle':
        if not found:r.update(vintage_large_mid_pp=table[0][-1],vintage_small_pp=table[1][-1],values_method='table1_net_counts')
        elif found[0] is not None:
            r['largest_chart_vs_table_pp']=max(abs(found[0]-table[0][-1]),abs(found[1]-table[1][-1]))
    if r.get('table_structure')=='separate_large_and_middle':r['classification']='separate_question_not_joint_comparator'
    elif code=='199905':r['classification']='archived_revision_not_first_vintage'
    elif r.get('largest_chart_vs_table_pp',0)>D('.15'):r['classification']='review_chart_table_disagreement'
    elif r.get('vintage_large_mid_pp') is not None and r.get('vintage_small_pp') is not None:
        r['vintage_gap_pp']=r['vintage_small_pp']-r['vintage_large_mid_pp']
        r['classification']='release_cover_verified' if r['exact_for_release_et'] else 'archive_value_footer_clock_proxy' if r['published_date'] else 'archive_value_no_publication_date'
    if 'vintage_gap_pp' in r:
        r['current_sdmx_gap_pp']=rest[q]['small']-rest[q]['large']
        r['vintage_minus_current_gap_pp']=r['vintage_gap_pp']-r['current_sdmx_gap_pp']
    return r
def main():
    i=json.loads(Path('inventory.json').read_text());rest=snapshot()
    rr=sorted([release_record(a,rest) for a in i],key=lambda x:x['release_id'])
    quarters=[r['survey_quarter'] for r in rr if r['survey_quarter']]
    assert len(quarters)==len(set(quarters))==100
    fields=list(dict.fromkeys(k for r in rr for k in r))
    with open('releases.csv','w',newline='') as f:
        w=csv.DictWriter(f,fields,lineterminator='\n');w.writeheader();w.writerows(rr)
    old=[]
    chart_url='https://www.federalreserve.gov/boarddocs/SnLoanSurvey/199701/chart.txt'
    p=base/hashlib.sha256(chart_url.encode()).hexdigest()
    t=p.read_text(errors='replace').split('Figure 1, Panel 2')[0]
    for l in t.splitlines():
        v=re.match(r'\s*(\d\d:[1-4])\s+(\S+)\s+(\S+)\s+(\S+)',l)
        if not v:continue
        q=qu(v[1]);y,k=q
        if y>=1997: continue
        old.append(dict(survey_quarter='%04dQ%d'%q,archive_chart_url=chart_url,archive_chart_sha256=sha(p),vintage_known_by_board_footer_date_proxy='1997-02-10',original_publication_date='',original_release_certified=False,large_only=number(v[2]),middle_only=number(v[3]),small=number(v[4]),current_sdmx_large_mid=rest[q]['large'],current_sdmx_small=rest[q]['small']))
    assert len(old)==27
    with open('early_1997_vintage.csv','w',newline='') as f:
        w=csv.DictWriter(f,list(old[0]),lineterminator='\n');w.writeheader();w.writerows(old)
if __name__=='__main__':main()
