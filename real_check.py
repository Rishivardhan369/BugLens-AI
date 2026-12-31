"""Offline fixed-pool ranking on public Flutter duplicate closures."""
import json
from pathlib import Path
import buglens as app

BASE = 'https://github.com/flutter/flutter/issues/'

def evaluate():
    pairs=json.loads(Path(__file__).with_name('flutter_pairs.json').read_text(encoding='utf-8'))
    pool=[dict(title=x['related'], url=BASE+x['target'],provider='GitHub') for x in pairs]
    pool.sort(key=lambda x:x['url'])
    assert len({x['url'] for x in pool})==len(pool)
    for row in pairs:
        candidates=app.evidence(row['title'],pool)
        target=BASE+row['target']
        best=next(c for c in candidates if c['url']==target)
        def key(r):
            return (r['phrase_match'],len(r['frames']),bool(r['errors']),len(r['context']),bool(r['pattern']),r['score'])
        # Count ties at their least favourable position, including zero-score ties.
        rank=sum(key(r)>=key(best) for r in candidates)
        shown=[r for r in candidates if app.relevant(r)][:6]
        kept=any(r['url']==target for r in shown)
        leads=app.manual_leads(candidates)
        weak=any(r['url']==target for r in leads)
        yield row['report'],row['target'],rank,kept,len(shown)-int(kept),weak,len(leads)-int(weak)

if __name__=='__main__':
    rows=list(evaluate())
    print('Flutter duplicate closures | title only | known target supplied among candidates')
    for source,target,rank,kept,extra,weak,other in rows:
        print(f'#{source} -> #{target} | rank {rank} | retained {kept} | other links {extra} | manual lead {weak}')
    print('Top three before filtering:',sum(rank<=3 for _,_,rank,*_ in rows),'of',len(rows))
    print('Known targets retained:',sum(r[3] for r in rows),'of',len(rows))
    print('Other links retained (unlabelled):',sum(r[4] for r in rows))
    print('Known targets shown as separate manual leads:',sum(r[5] for r in rows))
    print('Other manual leads (unlabelled):',sum(r[6] for r in rows))
    print('This fixed pool does not measure live search, precision or general accuracy.')
