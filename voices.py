# Finds ready-made narrators in the ElevenLabs library: python -I voices.py
import os,json,urllib.request as u,urllib.parse as q,concurrent.futures as c
K=open(os.path.expanduser('~/physics-art-film/voice/elevenlabs_key.txt'),encoding='utf-8-sig').read().strip()
def g(t):
    try: return json.load(u.urlopen(u.Request('https://api.elevenlabs.io/v1/shared-voices?'+q.urlencode(dict(page_size=12,language='en',gender='male',search=t)),headers={'xi-api-key':K}),timeout=20))['voices']
    except Exception as e: print(t,e); return []
S={}
with c.ThreadPoolExecutor(3) as x:
    for r in x.map(g,('storyteller energetic','kids story animated','expressive storytelling','animated narrator','dramatic storyteller','youtube shorts story','muslim','islamic')):
        for v in r: S.setdefault(v['voice_id'],v)
json.dump(list(S.values()),open('ref/v/lib.json','w'))
for v in sorted(S.values(),key=lambda v:-(v.get('usage_character_count_1y') or 0))[:45]: print(v['voice_id'],v['name'][:38].encode('ascii','ignore').decode(),'|',v.get('age'),v.get('accent'),v.get('descriptive'),v.get('use_case'),v.get('free_users_allowed'),'|',(v.get('description') or '')[:85].encode('ascii','ignore').decode().replace('\n',' '))
