# Michael, with the settings of the sample the owner chose (stability .3, style .55): do not change them.
import json,os,sys,subprocess as P,urllib.request as u,concurrent.futures as c
from scipy.io import wavfile
FF="C:/Users/yoush/AppData/Local/Programs/Python/Python312/Lib/site-packages/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v7.1.exe"
KEY=open(os.path.expanduser('~/physics-art-film/voice/elevenlabs_key.txt'),encoding='utf-8-sig').read().strip(); os.makedirs('vo',exist_ok=True)
L=["You said Ameen.","But do you know... what you just asked Allah for?","Imagine. The twenty-seventh night of Ramadan.","You're standing in front of the Kaaba.","And thousands of voices say...","Now you can follow every word, in English or Urdu!","المَوْعِظَة! Completely free!","Coming soon, إن شاء الله!"]
def go(i):
    f=f'vo/{i}'
    if os.path.exists(f+'.wav'): return
    b=json.dumps(dict(text=L[i],model_id='eleven_multilingual_v2',voice_settings=dict(stability=.3,similarity_boost=.8,style=.55,use_speaker_boost=True),previous_text=' '.join(L[max(0,i-1):i]) or None,next_text=(L[i+1] if i+1<len(L) else None))).encode()
    d=u.urlopen(u.Request('https://api.elevenlabs.io/v1/text-to-speech/zkCkKsx7qYkGkDcNCB8P?output_format=mp3_44100_128',b,{'xi-api-key':KEY,'Content-Type':'application/json'}),timeout=60).read()
    open(f+'.mp3','wb').write(d); t='silenceremove=start_periods=1:start_threshold=-45dB'; P.run([FF,'-y','-v','error','-i',f+'.mp3','-af',f'{t},areverse,{t},areverse','-ar','48000','-ac','1',f+'.wav'],check=True)
if __name__=='__main__':
    with c.ThreadPoolExecutor(3) as x: list(x.map(go,range(len(L))))
    for i in range(len(L)): r,x=wavfile.read(f'vo/{i}.wav'); print(i,round(len(x)/r,2),ascii(L[i]))
