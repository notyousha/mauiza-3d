# python film.py still t,t  |  python film.py part FROM TO   (30 frames a second, 1080x1920)
import sys,os,subprocess as P,threading,http.server,time
from playwright.sync_api import sync_playwright
os.makedirs('out',exist_ok=True); FF="C:/Users/yoush/AppData/Local/Programs/Python/Python312/Lib/site-packages/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v7.1.exe"
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),H); threading.Thread(target=s.serve_forever,daemon=True).start()
with sync_playwright() as pw:
    b=pw.chromium.launch(channel='chrome',args=['--enable-gpu','--ignore-gpu-blocklist']); p=b.new_context(viewport={'width':1080,'height':1920}).new_page(); p.on('pageerror',lambda e:print('PAGE',e))
    p.goto(f'http://127.0.0.1:{s.server_port}/web/film.html'); p.wait_for_function('document.documentElement.dataset.ready',timeout=20000)
    if sys.argv[1]=='still':
        for t in sys.argv[2].split(','): p.evaluate('t=>seek(t)',float(t)); p.screenshot(path=f'out/s{float(t):05.2f}.jpg',type='jpeg',quality=88)
    else:
        a,z=int(sys.argv[2]),int(sys.argv[3]); f=f'out/q{a:05d}.mp4'; T=time.time(); e=P.Popen([FF,'-v','error','-y','-f','image2pipe','-c:v','mjpeg','-framerate','30','-i','-','-vf','scale=in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','13','-threads','3','-g','30','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',f+'.tmp.mp4'],stdin=P.PIPE)
        for i in range(a,z): p.evaluate('t=>seek(t)',i/30); e.stdin.write(p.screenshot(type='jpeg',quality=96))
        e.stdin.close(); assert e.wait()==0; os.replace(f+'.tmp.mp4',f); print(f,z-a,round((time.time()-T)/(z-a),2),'s each')
    b.close()
