# The sound: real crowd, the chosen narrator take, the real dua. python mix.py -> out/mix.wav   (no music, nothing over the dua)
import subprocess as P, numpy as np; from scipy.io import wavfile
FF="C:/Users/yoush/AppData/Local/Programs/Python/Python312/Lib/site-packages/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v7.1.exe"; R=48000; L=44.0
def get(f,a,b,i=.01,o=.04):
    x=np.frombuffer(P.run([FF,'-v','error','-i',f,'-ac','2','-ar',str(R),'-f','f32le','-'],capture_output=True,check=True).stdout,'f4').reshape(-1,2)[int(a*R):int(b*R)].copy()
    n,m=int(i*R),int(o*R); x[:n]*=np.linspace(0,1,n)[:,None]; x[-m:]*=(np.linspace(1,0,m)**1.5)[:,None]; return x
def lev(x,db): return x*10**(db/20)/np.sqrt((x**2).mean())
M=np.zeros((int(L*R),2))
def put(x,t): k=int(t*R); M[k:k+len(x)]+=x[:len(M)-k]
c1,c2=get('vo/crowd.wav',.0,2.5,.05,.9),get('vo/crowd2.wav',.0,2.7,.05,1.0); put(lev(c1,-17),.03); put(lev(c2,-16),14.5)
for a,b,t in ((0,1.62,1.65),(2.05,4.4,3.4),(5.36,8.8,6.95),(9.3,11.19,10.6),(11.19,13.3,12.72),(14.6,18.54,17.2)): put(get('vo/ali.mp3',a,b)*1.05,t)
put(lev(get('vo/sheikh.wav',.0,17.65,.15,.2),-18.5),21.2); put(get('vo/ali_end.mp3',2.12,6.35)*1.05,39.05)
p=np.abs(M).max(); print('peak',round(float(p),2)); M=np.tanh(M*.95)*.94 if p>.9 else M; wavfile.write('out/mix.wav',R,(M*32767).astype('i2'))
