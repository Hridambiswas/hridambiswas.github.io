# Utsuro's voice: an open speech model, pitched down, with a bell resonating under every word
import re,sys
import numpy as np,soundfile as sf,json,subprocess
from scipy.signal import resample_poly,butter,sosfilt,fftconvolve
from kokoro_onnx import Kokoro
k=Kokoro('kokoro-v1.0.onnx','voices-v1.0.bin');v=.6*k.get_voice_style('bm_george')+.4*k.get_voice_style('am_onyx')
NAME= 'ɹˈiːdʌm'   # Hridam: silent H, ree-dum (his choice)
LINES=[('sure',"Welcome to Hridam's portfolio. He teaches machines to be comfortable with not being sure, and to say so, instead of making something up. That is why he is better than the rest of you. After me, of course.")   # saved as v0b.mp3, see "file" in lines.json
,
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
RET=['Back where we began. The rain has not moved. Neither has my opinion of myself.','You came back to look at me again. I understand. It happens.','Ah. You want to read about him twice. He will be unbearable when he hears of it.','This rope again. I could let go of it at any time. I simply choose not to.','Slices of a body that never existed. He checks them as if it did. That is the part I respect.','When the evidence runs out, his policy says so, and leaves the choice to a doctor. I would never leave anything to anyone.','Fifty two, minus thirty eight. It is fourteen. I did not need to think. I only paused, to let you feel involved.','If the critic dislikes the answer, it is written again. Imagine, needing a second attempt.','Most of what you look at is not worth the looking. That is the whole idea. It is also my advice to you.','Two prices that belong together. They drift apart, and they return. He built a machine that waits for it. It is almost a love story.','You are going through his drawers now. Fine. They are tidy.','Going back up, are we? My knees are steel. They do not complain.','?Still no word from the reviewers, as far as I know. And I know, a great deal.','You again, at the bottom of the city. Most people only fall this far once.']
IDLE=['This blade has never been wrong. It has also never been asked a question. There may be a lesson in that.','You are staring into the crack. Careful. That is where the thinking comes out.','Take your time. I was standing in the rain before you had opinions.','Hide a room badly, and someone will sit down in it. That is the trouble with clever hiding.','The red ones are the mistakes. Notice that he shows them to you. I would have used a smaller red.','Seventeen. They would fit in one train carriage, and there would still be seats.','If you want to know whether someone understands, ask them twice. I learned that from a child who could not subtract.','The last agent comes from a different company. Even machines should not mark the homework of their friends.','The empty squares are where nobody is looking. There are so many of them. It is very peaceful.','No real money has been harmed here. I was told to say that. It is also true.','Pick one. They will not bite. I might.','The train is never late. I stand above it and disapprove, just in case.','Peer review. A small room, where strangers decide if you were right. I would have brought the sword.','One of those cars nearly touched my coat. I let it live. I am generous, at street level.']
SPARE=['You walk a great deal, for someone without a destination.','I have run out of patience before. Never out of words.','Up. Down. Up again. I was a bell. I know this feeling.','Ask me something difficult. No. You cannot. That, was the difficult part.','The city is mostly guessing, you know. It just does it with the lights on.','You are better company than the rain. Slightly.','If I ever tell you I am certain, ask how much I have seen. Then forgive me.','?That is everything I prepared. From here on, I am making it up. Like everyone else.']
ANGRY=['Did you just, touch me? Do not. Touch me.','Again. You did it again. I counted. I always count.','Three times. I hung in a temple for two hundred years, and nobody was this rude.','This is the last warning. I have a sword. You have a cursor. Think.','Five. I warned you. This page, is closed.']
ALL=[('v',i,m,t) for i,(m,t) in enumerate(LINES)]
for kk_,L_ in(('r',RET),('i',IDLE),('s',SPARE),('a',ANGRY)): ALL+=[(kk_,i,'guess' if t[0]=='?' else 'angry' if kk_=='a' else 'sure',t.lstrip('?')) for i,t in enumerate(L_)]
SR=24000;r=np.random.default_rng(3);out=[]
def bell(n,det):
    t=np.arange(n)/SR;s=np.zeros(n)
    for f,a,d in((58,.9,2.4),(116,1.,1.9),(139,.55,1.6),(174,.42,1.3),(232,.5,1.1),(349,.25,.8),(470,.16,.55)):
        f*=1+det*r.uniform(-1,1);s+=a*np.sin(2*np.pi*f*t+r.uniform(0,6))*np.exp(-t/d)
    return s
ir=np.zeros(int(SR*2.2));n=len(ir);t=np.arange(n)/SR;ir=r.normal(size=n)*np.exp(-t/.42)*np.minimum(1,t/.012);ir=sosfilt(butter(2,[180,3200],'band',fs=SR,output='sos'),ir);ir/=np.sqrt((ir**2).sum())
old={l['id']:l for l in json.load(open('/home/claude/site/app/lines.json')) if 'id' in l}
for kind,i,m,txt in ALL:
    if kind=='v' and '--all' not in sys.argv: out.append(dict(id=f'v{i}',mode=m,text=txt));continue
    ph=k.tokenizer.phonemize(txt.replace('Utsuro','Ootsooro').replace('Hridam','Zebra'),'en-gb');ph=re.sub(r'z\S*bɹ\S*?(?=[.,\s]|$)',NAME,ph) if 'Hridam' in txt else ph;ph=ph.replace(NAME+' pɔːt',NAME+'z pɔːt');print(ph[:60]) if 'Hridam' in txt else 0;a,sr=k.create(ph,voice=v,speed=1.04 if m=='angry' else .98,is_phonemes=True);p=1.21 if m=='angry' else 1.17;a=resample_poly(a,int(100*p),100)              # lower and slower, like something large
    a=np.r_[np.zeros(int(.25*SR)),a,np.zeros(int(1.8*SR))];env=np.sqrt(np.maximum(sosfilt(butter(2,14,fs=SR,output='sos'),a**2),0));
    low=sosfilt(butter(2,140,fs=SR,output='sos'),a)*.8;br=bell(int(1.6*SR),.03 if m=='guess' else 0);res=fftconvolve(a*np.r_[0,np.diff(env)].clip(0)*0+a,br/np.sqrt((br**2).sum()))[:len(a)]
    d1=np.r_[np.zeros(210),a[:-210]]*.30;wet=fftconvolve(a,ir)[:len(a)];x=a+low+d1+.20*res/(np.abs(res).max()+1e-9)*np.abs(a).max()+.13*wet/(np.abs(wet).max())*np.abs(a).max()*1.6
    if m=='guess': tt=np.arange(len(x))/SR;x*=1-.16*(np.sin(tt*31)*np.sin(tt*7.3)>.35)
    st=bell(len(x),.045 if m=='guess' else 0);x=x/np.abs(x).max()+.11*st/np.abs(st).max();x=np.tanh(x*(2.1 if m=='angry' else 1.25));x*=.85/np.abs(x).max();sf.write(f'l{kind}{i}.wav',x,SR)
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f'l{kind}{i}.wav','-ac','1','-b:a','72k',f'/home/claude/site/public/utsuro/{kind}{i}.mp3']);out.append(dict(id=f'{kind}{i}',mode=m,text=txt))
json.dump(out,open('/home/claude/site/app/lines.json','w'),indent=1);print(len(out),'DONE')
