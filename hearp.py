import sys; from faster_whisper import WhisperModel
m=WhisperModel('base',compute_type='int8',cpu_threads=3)
for f in sys.argv[1:]: print(f,' '.join(ascii(x.word.strip())[1:-1].encode().decode('unicode_escape')+f'@{x.start:.1f}' for s in m.transcribe(f'vo/p-{f}.wav',language='ar',beam_size=1,word_timestamps=True,vad_filter=False)[0] for x in s.words),flush=True)
