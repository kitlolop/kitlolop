"""Mix: narration + CC0 music 7 dB under it (+5 dB on the title, ends with the video) + CC0 effects,
each peak aligned to its animation frame, 4-10 dB under the narration. Master: gain + limiter, -14 LUFS, true peak -2.2 dB."""
import json, re, subprocess, sys, numpy as np, soundfile as sf, pyloudnorm as pyln
from scipy.signal import butter, sosfiltfilt, resample
SR,FPS,END=48000,60,60.0; N=int(SR*END)
def load(f,ch=1):
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-f','f32le','-ac',str(ch),'-ar',str(SR),'-'],capture_output=True,check=True).stdout,np.float32)
    return a.reshape(-1,ch) if ch>1 else a.copy()
TH=sys.argv[1:]==['th']; B='build_th' if TH else 'build'   # python tools/audio.py [th]
W=json.load(open(B+'/words.json'))
def at(l,w): return next(x['s'] for x in W['words'] if x['line']==l and x['w'].lower()==w.lower())
src=open('src/index.src.html').read()   # same names as the animation timeline
T=dict(W['T']) if TH else {k:at(int(l),w) for k,l,w in re.findall(r"(\w+):at\((\d+),'([^']+)'\)",src)}; T['title']=W['duration']+.36; T['leap']=min(T['finally']+.1,T['dunk']-1)
lp=lambda x,f:sosfiltfilt(butter(2,f,'low',fs=SR,output='sos'),x); hp=lambda x,f:sosfiltfilt(butter(2,f,'high',fs=SR,output='sos'),x)
def fx(f,slow=1,low=None,rev=False,high=None):
    x=load('audio/'+f); x=resample(x,int(len(x)*slow)) if slow!=1 else x
    if low: x=lp(x,low)
    if high: x=hp(x,high)
    if rev: x=x[::-1]
    n=int(.004*SR); x=x.copy(); x[:n]*=np.linspace(0,1,n); m=min(len(x)//3,int(.06*SR)); x[-m:]*=np.linspace(1,0,m); return x
BOOM='synthetic_explosion_1.flac'
E=[ # name, sound, dB under narration, times (peak lands on the frame)
 ('appear',fx(BOOM,1.7,2600),5,[T['appeared']+.05]),('appear air',fx('swish-9.wav',7,5000,True),8,[T['appeared']-.02]),
 ('pullout',fx('swish-7.wav',8,4200),8,[T['marvel']+.6,T['gravity']+.8,T['title']-.1]),
 ('seam',fx('swish-9.wav',9,3000),7,[T['two']+.45]),('seam hit',fx(BOOM,1.3,1800),8,[T['colliding']+.08]),
 ('slam',fx(BOOM,.9,3200),8,[T['eight']+.06,T['speed']+.06]),
 ('fist',fx('swish-3.wav',5,4000),7,[T['fist']+.02]),
 ('moons',fx('rollover2.wav',1.4),10,[T['look']-.1+i*.035 for i in range(0,18,2)]),
 ('sign',fx('pepSound3.mp3',1),8,[T['another']+.12,T['you']+.12]),
 ('step',fx('pepSound2.mp3',.7,1500),10,[T['closing']+i*np.pi/11 for i in range(5)]),
 ('tick',fx('click1.wav',1.1),10,[T['thousands']+i*.075 for i in range(12)]+[T['speed']+.12+i*.055 for i in range(11)]+[T['eight']+i for i in (1,2,3,4,5,6,7,8)]+[T['hours']+(T['minute']-T['hours'])*(i/34)**.9 for i in range(1,34)]+[T['finally']+(T['contact']-T['finally'])*(i/16)**.7 for i in range(1,16)]),
 ('pushin',fx('swish-3.wav',7,3500,True),8,[T['and']+.6,T['it7']+.7]),
 ('water',fx('swish-9.wav',15,1500),7,[T['climb']+.75]),('crack',fx('retro_explosion_03.ogg',2.4,1300),6,[T['cracks']+.08]),
 ('cloud wipe',fx('swish-7.wav',6,5000),6,[T['one']+.12]),
 ('scale',fx('pepSound1.mp3',1,2500),8,[T['half']+.15]),('leap',fx('swish-4.wav',4,4500),7,[T['leap']+.1]),
 ('dunk',fx('on.ogg',1),6,[T['dunk']+.03]),('dunk thud',fx(BOOM,.7,1200),7,[T['dunk']+.02]),
 ('contact',fx(BOOM,3.0,1600),-1,[T['contact']+.02]),('contact rumble',fx('retro_explosion_05.ogg',3.2,420),1,[T['contact']+.30]),
 ('die',fx('lowDown.mp3',1.8,1600),5,[T['die']+.12]),('real',fx('swish-7.wav',7,3500,True),9,[T['real']+.1]),
 ('melt',fx('swish-9.wav',13,900),6,[T['melt']+.3]),('one',fx(BOOM,2.2,1300),6,[T['oneE']+.04]),
 ('rewind',fx('swish-7.wav',5,6000,True),6,[T['breathe']+.55]),('rewind tone',fx('phaserDown1.mp3',1.8,2600,True),9,[T['breathe']+.35]),
 ('bubble',fx('pepSound3.mp3',.8),10,[T['other']+i*.09 for i in range(6)]),('pop',fx('rollover4.wav',1.2),9,[T['exist']+i*.05 for i in range(6)]),
 ('incoming',fx('swish-9.wav',8,3000,True),7,[T['hit']-.12]),('hit',fx(BOOM,2.2,1900),4,[T['hit']+.03]),
 ('gather',fx('swish-9.wav',14,2600,True),9,[T['moon']-.1]),('moon',fx('complete.ogg',1),12 if TH else 9,[T['moon']+.1]),
]
vo=load(B+'/vo_48k.wav'); vo=hp(vo,70); vo=np.pad(vo,(0,max(0,N-len(vo))))[:N]
rms=lambda x:np.sqrt(np.mean(x**2)+1e-12); act=lambda x:x[np.convolve(np.abs(x),np.ones(960)/960,'same')>.06*np.abs(x).max()]
VR=rms(act(vo)); sfx=np.zeros((N,2)); rep=[]
for k,(name,s,db,times) in enumerate(E):
    e=np.convolve(s**2,np.ones(480)/480,'same'); pk=int(e.argmax()); w=int(.12*SR); seg=s[max(0,pk-w//2):pk+w//2]; s=s*VR*10**(-db/20)/rms(seg)
    for i,t in enumerate(times):
        t=round(t*FPS)/FPS; a=int(round(t*SR))-pk; p=.5+.16*np.sin(i*1.9+k); lo,hi=max(a,0),min(a+len(s),N)
        if hi<=lo: continue
        x=s[lo-a:hi-a]; sfx[lo:hi,0]+=x*np.sqrt(1-p)*1.2; sfx[lo:hi,1]+=x*np.sqrt(p)*1.2
    rep.append(name)
m=load('audio/ObservingTheStar.ogg',2); L=len(m)
tail=[round(20*np.log10(rms(m[L-int((i+1)*SR):L-int(i*SR)])),1) for i in range(5)]
TAIL=int(3.4*SR); m=m[L-N-TAIL:L-TAIL].astype(np.float64)   # last minute of the track minus its long decay: the final chord rings under the title
env=np.sqrt(np.convolve((m**2).mean(1),np.ones(SR*3)/(SR*3),'same'))+1e-4; m/=np.clip(env,env.max()*.12,None)[:,None]**.6   # even out quiet and loud passages
tt=np.arange(N)/SR; m*=(np.clip(tt/1.2,0,1)*np.clip((END-tt)/1.3,0,1)**1.3)[:,None]
m*=VR*10**(-7/20)/rms(m[int(2*SR):int(T['title']*SR)])
duck=1-.35*np.clip(np.convolve((tt>T['die']+.1)&(tt<T['real']-.05),np.ones(4800)/4800,'same'),0,1)
e10=np.sqrt(np.convolve((m**2).mean(1),np.ones(480)/480,'same'))+1e-9; cap=VR*10**(1/20)   # tame single loud notes to 1 dB over the voice level
m*=np.convolve(np.minimum(1,cap/e10),np.hanning(1441)/np.hanning(1441).sum(),'same')[:,None]
duck=duck*(1-.45*np.clip(np.interp(tt,[T['contact']-.35,T['contact']-.1,T['contact']+.5,T['contact']+1.3],[0,1,1,0]),0,1))   # breath before the contact
m*=((1+(10**(5/20)-1)*np.clip((tt-T['title']+.2)/.5,0,1))*duck)[:,None]
mix=np.stack([vo,vo],1)+sfx+m; sf.write(B+'/mix_raw.wav',mix.astype(np.float32),SR,subtype='FLOAT')
meter=pyln.Meter(SR); g=-14-meter.integrated_loudness(mix)
def measure(f):
    o=subprocess.run(['ffmpeg','-hide_banner','-i',f,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr.split('Summary:')[1]
    return float(re.search(r'I:\s+(-?[\d.]+)',o)[1]),float(re.search(r'Peak:\s+(-?[\d.]+)',o)[1])
ceil=-2.9   # room for AAC overshoot, so the encoded files stay under -2.2
for _ in range(6):
    subprocess.run(['ffmpeg','-v','error','-y','-i',B+'/mix_raw.wav','-af',f'volume={g}dB,aresample=192000,alimiter=limit={10**(ceil/20)}:attack=4:release=80:level=0,aresample={SR}','-c:a','pcm_s24le',B+'/master_audio.wav'],check=True)
    I,P=measure(B+'/master_audio.wav')
    if abs(I+14)<.1 and P<=-2.2: break
    g+=-14-I; ceil-=max(0,P+2.25)
print('master',I,'LUFS, true peak',P,'| music tail dB (last 5 s, backwards)',tail)
db=lambda x:round(20*np.log10(rms(x)),1); sl=lambda a,b:slice(int(a*SR),int(b*SR))
print('VO active rms',round(20*np.log10(VR),1),'music under VO',db(m[sl(2,55)]),'sfx peak region at contact',db(sfx[sl(T['contact'],T['contact']+.4)]))
for l in range(15):   # narration must stay on top of everything else
    if TH: a=W['lines'][l]; b=(W['lines']+[W['duration']])[l+1]-.2
    else: a=min(x['s'] for x in W['words'] if x['line']==l); b=max(x['s'] for x in W['words'] if x['line']==l)+.3
    print(l,'vo',db(vo[sl(a,b)]),'sfx+music',db((sfx+m)[sl(a,b)].mean(1)),end=' | ')

print('\nmusic per second 53-59',[db(m[sl(i,i+1)]) for i in range(53,60)],'final 0.5 s',db(m[sl(59.5,60)]),'loudest music 10 ms',round(20*np.log10(np.sqrt(np.convolve((m**2).mean(1),np.ones(480)/480,'same')).max()),1))
