import csv, json, collections, hashlib
from pathlib import Path
from join_posting_dates import next_posting
M=json.loads(Path('manifest.json').read_text())
for f,h in M['results'].items():
    assert hashlib.sha256(Path(f).read_bytes()).hexdigest()==h, f
a=list(csv.DictReader(open('releases.csv')))
p={r['release_id']:r for r in csv.DictReader(open('posting_clock.csv'))}
assert collections.Counter(r['classification'] for r in a)==M['release_classification_counts']
assert len({r['survey_quarter'] for r in a if r['survey_quarter']})==100
assert sum(bool(r['strict_earliest_ordinary_posting_date']) for r in p.values())==67
assert sum(bool(r['sensitivity_only_conservative_date']) for r in p.values())==7
assert p['202110']['strict_earliest_ordinary_posting_date']=='2021-11-09'
assert p['199905']['strict_earliest_ordinary_posting_date']==''
assert p['199810']['survey_quarter']==''
assert len(list(csv.DictReader(open('early_1997_vintage.csv'))))==27
s=['2021-11-08','2021-11-09','2021-11-10','2021-11-12']
assert next_posting(s[0],s[0]+'T11:59:00-05:00',s)==s[0]
assert next_posting(s[0],s[0]+'T12:00:00-05:00',s)==s[1]
assert next_posting(s[0],'',s,True)==s[1]
assert next_posting('2021-11-11','2021-11-11T09:00:00-05:00',s)==s[3]
assert next_posting('2021-11-07','',s)==''
print('Pinned checksums, archive lanes, 67 strict dates and five timing fixtures verified.')
