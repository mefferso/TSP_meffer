"""Optional timing-only join: requires a date-only verified TSP session artifact."""
import argparse, bisect, csv, datetime as dt, hashlib
from pathlib import Path
CAL_SHA='dae534d1616b5a57ea0ac5561c5e2b7e83bbf1453bdd6c6c4be0ef5f394b2a9f'
def next_posting(day,timestr,sessions,proxy=False):
    if not day or day< sessions[0] or day>sessions[-1]: return ''
    # The program conservatively uses strict before noon even for old regimes.
    before=(not proxy and timestr and dt.datetime.fromisoformat(timestr).time()<dt.time(12))
    i=bisect.bisect_left(sessions,day) if before else bisect.bisect_right(sessions,day)
    return sessions[i] if i<len(sessions) else ''
def main():
    arg=argparse.ArgumentParser()
    arg.add_argument('date_only_calendar',type=Path)
    args=arg.parse_args()
    raw=args.date_only_calendar.read_bytes().splitlines()
    if hashlib.sha256(b'\n'.join(raw)).hexdigest()!=CAL_SHA:
        raise SystemExit('Unrecognized TSP dates. No values or inferences emitted.')
    ss=[x.decode('ascii') for x in raw]
    assert ss==sorted(set(ss)) and ss[0]=='2003-06-02' and ss[-1]=='2021-12-31'
    with open('releases.csv') as f: rr=list(csv.DictReader(f))
    with open('posting_clock.csv','w',newline='') as f:
        keys=['release_id','survey_quarter','published_date','strict_earliest_ordinary_posting_date','sensitivity_only_conservative_date','timing_evidence','calendar_sha256']
        out=csv.DictWriter(f,keys,lineterminator='\n');out.writeheader()
        for r in rr:
            dt0=r['published_date']
            strict=next_posting(dt0,r['exact_for_release_et'],ss) if r['classification']=='release_cover_verified' else ''
            proxy=next_posting(dt0,'',ss,True) if r['classification']=='archive_value_footer_clock_proxy' else ''
            out.writerow(dict(release_id=r['release_id'],survey_quarter=r['survey_quarter'],published_date=dt0,strict_earliest_ordinary_posting_date=strict,sensitivity_only_conservative_date=proxy,timing_evidence=r['published_date_class'],calendar_sha256=CAL_SHA))
if __name__=='__main__':main()
