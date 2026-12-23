# Utsuro's voice: an open speech model, pitched down, with a bell resonating under every word
import re,sys
import numpy as np,soundfile as sf,json,subprocess
from scipy.signal import resample_poly,butter,sosfilt,fftconvolve
from kokoro_onnx import Kokoro
k=Kokoro('kokoro-v1.0.onnx','voices-v1.0.bin');v=.6*k.get_voice_style('bm_george')+.4*k.get_voice_style('am_onyx')
NAME=sys.argv[1] if len(sys.argv)>1 else 'ɹˈiːdʌm'   # Hridam: silent H, ree-dum (his choice)
LINES=[('sure','I am Utsuro. I know more than anyone who will ever stand where you are standing. Do not take it personally. I also know more than the last one.'),
('sure','His name is Hridam. He built a machine that says, I do not know. It is the second most honest thing in this city.'),
('sure','Every machine you have met was proudest where it knew the least. He noticed. I was proud long before him. But I, at least, have reasons.'),
('sure','They scattered a room into random lines, and called it private. He looked at the lines. And the room looked back.'),
('sure','One score, for a whole scan. As if a body were a school report. He makes the machine point to the exact place where it lied.'),
('sure','Sixteen policies were certain they could treat the dying. Behind all that certainty stood seventeen patients, at most. I was embarrassed for my kind.'),
('sure','An artificial teacher. Eighty four percent sure, every single time. I have never been eighty four percent sure of anything. I am always one hundred.'),
('sure','Six agents, and two of them do nothing but doubt the others. I work alone. Nobody has ever found a mistake in me. Nobody has been allowed to look.'),
('sure','Each head looks only where it needs to look. He has not measured the speed yet, and he tells you so. I would have boasted.'),
('sure','It trades with paper money, and it stops itself when the day goes badly. That is more restraint than most of this street can show.'),
('sure','There are more. There are always more. I only brought the ones that were worth my breath.'),
('sure','Dell. Microsoft. A laboratory in Austria. Two of them made him swear to say very little. So I will say only this. They let him in.'),
('guess','Two papers are printed. Two more are with the reviewers. What will they say? I, do not know. There. I said it. Tell no one.'),
('guess','Down here, nobody ever looks up. You did. So write to him. I am guessing he will answer. I guess better than most people know.')]
SR=24000;r=np.random.default_rng(3);out=[]
def bell(n,det):
    t=np.arange(n)/SR;s=np.zeros(n)
    for f,a,d in((58,.9,2.4),(116,1.,1.9),(139,.55,1.6),(174,.42,1.3),(232,.5,1.1),(349,.25,.8),(470,.16,.55)):
        f*=1+det*r.uniform(-1,1);s+=a*np.sin(2*np.pi*f*t+r.uniform(0,6))*np.exp(-t/d)
    return s
ir=np.zeros(int(SR*2.2));n=len(ir);t=np.arange(n)/SR;ir=r.normal(size=n)*np.exp(-t/.42)*np.minimum(1,t/.012);ir=sosfilt(butter(2,[180,3200],'band',fs=SR,output='sos'),ir);ir/=np.sqrt((ir**2).sum())
for i,(m,txt) in enumerate(LINES):
    ph=k.tokenizer.phonemize(txt.replace('Utsuro','Ootsooro').replace('Hridam','Zebra'),'en-gb');ph=re.sub(r'z\S*bɹ\S*?(?=[.,\s]|$)',NAME,ph) if 'Hridam' in txt else ph;print(ph[:60]) if 'Hridam' in txt else 0;a,sr=k.create(ph,voice=v,speed=.98,is_phonemes=True);p=1.17;a=resample_poly(a,int(100*p),100)              # lower and slower, like something large
    a=np.r_[np.zeros(int(.25*SR)),a,np.zeros(int(1.8*SR))];env=np.sqrt(np.maximum(sosfilt(butter(2,14,fs=SR,output='sos'),a**2),0));
    low=sosfilt(butter(2,140,fs=SR,output='sos'),a)*.8;br=bell(int(1.6*SR),.03 if m=='guess' else 0);res=fftconvolve(a*np.r_[0,np.diff(env)].clip(0)*0+a,br/np.sqrt((br**2).sum()))[:len(a)]
    d1=np.r_[np.zeros(210),a[:-210]]*.30;wet=fftconvolve(a,ir)[:len(a)];x=a+low+d1+.20*res/(np.abs(res).max()+1e-9)*np.abs(a).max()+.13*wet/(np.abs(wet).max())*np.abs(a).max()*1.6
    if m=='guess': tt=np.arange(len(x))/SR;x*=1-.16*(np.sin(tt*31)*np.sin(tt*7.3)>.35)
    st=bell(len(x),.045 if m=='guess' else 0);x=x/np.abs(x).max()+.11*st/np.abs(st).max();x=np.tanh(x*1.25);x*=.85/np.abs(x).max();sf.write(f'l{i}.wav',x,SR)
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f'l{i}.wav','-ac','1','-b:a','72k',f'/home/claude/site/public/utsuro/v{i}.mp3']);out.append(dict(mode=m,text=txt,dur=round(len(x)/SR,2)))
json.dump(out,open('/home/claude/site/app/lines.json','w'),indent=1);print([o['dur'] for o in out])
