"""Makes a small test set out of plain tones and noise (no recordings), so you can hear the rig work:
python3 make-example.py && python3 mix.py example/plan.json example/out.wav"""
import json,os,subprocess
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'example');os.makedirs(D,exist_ok=True)
def tone(n,src,d):subprocess.run(['ffmpeg','-v','error','-y','-f','lavfi','-i',f"aevalsrc='{src}':d={d}:s=48000",D+'/'+n+'.wav'],check=True)
tone('music','0.25*sin(2*PI*(147+73*mod(floor(t),2))*t)*exp(-3*mod(t,0.5))',8)
tone('tap','0.8*(random(0)*2-1)*exp(-90*t)',.12);tone('splash','0.7*(random(0)*2-1)*exp(-5*t)',.9)
tone('voice','0.5*sin(2*PI*(300+60*sin(2*PI*6*t))*t)*exp(-3*t)',.7);tone('bed','0.03*(random(0)*2-1)',8)
json.dump({'length':8,'dips':[[2.9,3.6,8]],'cues':[
 {'file':'music.wav','at':0,'kind':'music','gain':-6},{'file':'bed.wav','at':0,'kind':'bed','gain':-10,'tone':'lowpass=f=2500'},
 {'file':'splash.wav','at':1.5,'kind':'effect','gain':-9},{'file':'tap.wav','at':3.0,'kind':'dry','gain':-3,'pan':0.2},{'file':'tap.wav','at':3.2,'kind':'dry','gain':-3,'pan':0.2},
 {'file':'voice.wav','at':4.4,'kind':'voice','raw':True,'gain':-4,'pan':0.1},{'file':'splash.wav','at':6.0,'kind':'effect','gain':-3,'tone':'highshelf=f=2500:g=4'}]},open(D+'/plan.json','w'),indent=1)
