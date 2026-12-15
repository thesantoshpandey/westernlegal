"""python3 i18n/merge.py <slug> : merges /tmp/tr_<slug>_<lang>.json (list aligned with /tmp/todo_<slug>.json; null = same as English) into the dictionaries."""
import json,sys
slug=sys.argv[1].replace('/','_'); K=json.load(open(f'/tmp/todo_{slug}.json'))
for l in ('de','fr','ar'):
    T=json.load(open(f'/tmp/tr_{slug}_{l}.json')); assert len(T)==len(K),(l,len(T),len(K))
    d=json.load(open(f'i18n/{l}.json'))
    for k,t in zip(K,T):
        t=k if t is None else t
        # the same inline tags must survive translation
        import re
        ta=sorted(re.findall(r'<[^>]+>',k)); tb=sorted(re.findall(r'<[^>]+>',t))
        if ta!=tb: print('TAG MISMATCH',l,k[:60],'=>',t[:60])
        d[k]=t
    json.dump(d,open(f'i18n/{l}.json','w'),ensure_ascii=False,indent=0,sort_keys=True); print(l,len(d))
