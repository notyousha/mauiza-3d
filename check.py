# What each voice says, and how long it holds the Aa words : python check.py NAME...
import sys; from faster_whisper import WhisperModel
m=WhisperModel('base',compute_type='int8',cpu_threads=4)
for n in sys.argv[1:]:
    w=[x for s in m.transcribe(f'out/voices/{n}.mp3',language='en',beam_size=1,word_timestamps=True)[0] for x in s.words]
    print(n,ascii(''.join(x.word for x in w)),'|',[(x.word.strip(),round(x.end-x.start,2)) for x in w if x.word.strip(' .,!?').lower() in ('amin','ameen','mean','amen','aamin','amine')],flush=True)
