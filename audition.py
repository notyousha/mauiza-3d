# The same lines in each candidate voice, into out/voices/ : python -I audition.py
import os,json,subprocess as P,urllib.request as u,concurrent.futures as c
FF="C:/Users/yoush/AppData/Local/Programs/Python/Python312/Lib/site-packages/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v7.1.exe"
K=open(os.path.expanduser('~/physics-art-film/voice/elevenlabs_key.txt'),encoding='utf-8-sig').read().strip(); os.makedirs('out/voices',exist_ok=True)
# Arabic words are written in Arabic, so that they are said properly (Aameen, not "a mean")
W="You said... آمِين! But do you know what you just asked اللّٰه for?! Imagine! The twenty-seventh night of رَمَضان. You're standing in front of the كَعْبة... and thousands of voices say... آمِين! Now you can follow every word, in English or Urdu!"
X="[excited] You said... آمِين! [curious] But do you know what you just asked اللّٰه for?! [whispers] Imagine. The twenty-seventh night of رَمَضان. [in awe] You're standing in front of the كَعْبة... and thousands of voices say... آمِين! [excited] Now you can follow every word, in English or Urdu!"
I={'1 Liam':'VCgLBmBjldJmfphyB8sZ','3 Noxpion':'fcIq3w0vHfdGR6gA3DHr','6 Ali':'jhjua7BeakSijhQFhAX5'}
V={n+k:(v,k) for n,v in I.items() for k in ('a','b')}      # a = the same model as before, b = the newer, more expressive one
def go(n):
    v,k=V[n]; b=json.dumps(dict(text=W,model_id='eleven_multilingual_v2',voice_settings=dict(stability=.3,similarity_boost=.8,style=.55,use_speaker_boost=True)) if k=='a' else dict(text=X,model_id='eleven_v3',voice_settings=dict(stability=.5))).encode()
    try: d=u.urlopen(u.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{v}?output_format=mp3_44100_128',b,{'xi-api-key':K,'Content-Type':'application/json'}),timeout=60).read()
    except u.HTTPError as e: return n,e.code,e.read()[:200]
    r='out/voices/raw.'+n[0]+k+'.mp3'; open(r,'wb').write(d); P.run([FF,'-y','-v','error','-i',r,'-af','loudnorm=I=-16:TP=-1.5','-ar','44100','-b:a','160k',f'out/voices/{n}.mp3'],check=True); os.remove(r)
    return n,'ok',P.run([FF,'-i',f'out/voices/{n}.mp3'],capture_output=True,text=True).stderr.split('Duration: ')[1][:11]
with c.ThreadPoolExecutor(3) as x:
    for r in x.map(go,V): print(*r)
