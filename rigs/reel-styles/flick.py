# flick.py film.mp4 ... (needs numpy: /opt/homebrew/opt/python@3.11/bin/python3.11): one-picture flashes and jumps in the finished films (difference of neighbours, small grey pictures)
import subprocess,sys,numpy as np
for k in sys.argv[1:]:
    b=subprocess.run(['ffmpeg','-v','error','-i',k,'-vf','scale=90:160,format=gray','-f','rawvideo','-'],capture_output=True).stdout
    f=np.frombuffer(b,np.uint8).reshape(-1,160,90).astype(float); d=np.abs(np.diff(f,axis=0)).mean((1,2)); m=f.mean((1,2))
    # flash: a picture far from both neighbours while the neighbours are alike
    fl=[i for i in range(1,len(f)-1) if min(d[i-1],d[i])>3*np.abs(f[i+1]-f[i-1]).mean()+1.5]
    top=sorted(range(len(d)),key=lambda i:-d[i])[:4]
    print(f'{k} median {np.median(d):.2f} top',[(round((i+1)/30,2),round(d[i],1)) for i in top],'brightness swing %.1f'%(m.max()-m.min()),'FLASH '+str(fl) if fl else '')
# Read it: a median far above 2 or a FLASH means flicker. Good looks had a median under about 2 (film grain sits at the top of that); the 1930 cartoon was 12 before the fix.
