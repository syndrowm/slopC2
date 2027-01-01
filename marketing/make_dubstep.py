import numpy as np, wave, math, sys
from pathlib import Path

SR=44100
BPM=140.0
BEAT=60.0/BPM
BAR=4.0*BEAT
STEP=BEAT/4.0
BARS=12
DUR=BARS*BAR  # 20.571s
N=int(SR*DUR)
rng=np.random.default_rng(140)

def midi(m): return 440.0*2.0**((m-69)/12.0)

def add(buf, sig, t0, gain=1.0):
    i=int(round(t0*SR))
    if i>=N: return
    if i<0: sig=sig[-i:]; i=0
    n=min(len(sig),N-i)
    if n>0: buf[i:i+n]+=sig[:n]*gain

def fft_filt(x, gain_fn):
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1.0/SR)
    return np.fft.irfft(X*gain_fn(f), len(x))

def st(s): return s*STEP

# ---------- drum one-shots ----------
def kick(vel=1.0):
    dur=0.42; t=np.arange(int(dur*SR))/SR
    f=46.0+170.0*np.exp(-t*38.0)
    ph=2*np.pi*np.cumsum(f)/SR
    env=np.exp(-t*13.0)*(1-np.exp(-t*1000.0))
    body=np.sin(ph)*env
    click=rng.standard_normal(len(t))*np.exp(-t*500.0)*0.35
    sig=np.tanh((body*1.35+click)*1.5)
    return sig*vel*0.95

def snare(vel=1.0):
    dur=0.36; t=np.arange(int(dur*SR))/SR
    n=rng.standard_normal(len(t))
    bright=n - 0.72*np.concatenate(([0.0],n[:-1]))
    bright2=bright - 0.6*np.concatenate(([0.0],bright[:-1]))
    body=np.sin(2*np.pi*(185.0-30.0*t)*t)*np.exp(-t*26.0)
    env=np.exp(-t*20.0)*(1-np.exp(-t*900.0))
    clap=0.0
    for d in (0.0,0.010,0.021,0.033):
        clap += rng.standard_normal(len(t))*np.exp(-t*95.0)*0.25
    sig=(bright2*0.55 + bright*0.25 + body*0.65 + clap*0.45)*env
    return np.tanh(sig*1.7)*vel*0.92

def hat(open_=False, vel=1.0):
    dur=0.26 if open_ else 0.06
    t=np.arange(int(dur*SR))/SR
    n=rng.standard_normal(len(t))
    hp=n - 0.92*np.concatenate(([0.0],n[:-1]))
    hp2=hp - 0.75*np.concatenate(([0.0],hp[:-1]))
    env=np.exp(-t*(16.0 if open_ else 90.0))*(1-np.exp(-t*1600.0))
    metal=0.10*np.sin(2*np.pi*7800*t)+0.07*np.sin(2*np.pi*10400*t)
    sig=(hp2*0.55 + metal*0.5)*env
    return sig*vel*0.38

def crash(vel=1.0):
    dur=1.4; t=np.arange(int(dur*SR))/SR
    n=rng.standard_normal(len(t))
    hp=n - 0.85*np.concatenate(([0.0],n[:-1]))
    env=np.exp(-t*2.8)*(1-np.exp(-t*800.0))
    return hp*env*vel*0.22

def subboom(vel=1.0):
    dur=1.1; t=np.arange(int(dur*SR))/SR
    f=30.0+55.0*np.exp(-t*4.0)
    ph=2*np.pi*np.cumsum(f)/SR
    env=np.exp(-t*3.2)*(1-np.exp(-t*300.0))
    return np.sin(ph)*env*vel*0.75

def riser(dur, vel=1.0):
    t=np.arange(int(dur*SR))/SR; u=t/dur
    n=rng.standard_normal(len(t))
    # crossfade lowpassed to bandpassed noise + rising sine
    lp=fft_filt(n, lambda f: 1.0/(1.0+(f/500.0)**2))
    bp=fft_filt(n, lambda f: (f/2500.0)*np.exp(-(f/3500.0)**2)*3.0)
    mixw=u**1.6
    noise=(lp*(1-mixw)+bp*mixw)* (u**2.2)
    f=90.0*(2.0**(u*3.0))
    sine=np.sin(2*np.pi*np.cumsum(f)/SR)*(u**2.0)*0.35
    return (noise*0.45 + sine*0.35)*vel

def reverse_cymbal(dur, vel=1.0):
    t=np.arange(int(dur*SR))/SR; u=t/dur
    n=rng.standard_normal(len(t))
    hp=n - 0.88*np.concatenate(([0.0],n[:-1]))
    env=(u**3.2)
    return hp*env*vel*0.28

# ---------- arrangement ----------
drums=np.zeros(N)
snare_bus=np.zeros(N)
hatL=np.zeros(N); hatR=np.zeros(N)
bass_raw=np.zeros(N); sub_raw=np.zeros(N)
padL=np.zeros(N); padR=np.zeros(N)
fxL=np.zeros(N); fxR=np.zeros(N)
kick_times=[]

def kick_at(t,vel=1.0):
    add(drums,kick(vel),t); kick_times.append(t)

def snare_at(t,vel=1.0):
    s=snare(vel); add(drums,s,t); add(snare_bus,s,t)

def hat_at(t,vel=1.0,open_=False,pan=0.0):
    s=hat(open_,vel)
    gl=math.sqrt((1-pan)*0.5); gr=math.sqrt((1+pan)*0.5)
    add(hatL,s,t,gl); add(hatR,s,t,gr)

def fx_at(sig,t,vel=1.0):
    add(fxL,sig,t,vel*math.sqrt(0.5)); add(fxR,sig,t,vel*math.sqrt(0.5))

# pad chords (E minor) for intro/breakdown
def pad_note(freq, dur, vel=1.0):
    t=np.arange(int(dur*SR))/SR
    env=np.clip(t/0.35,0,1)*np.clip((dur-t)/0.5,0,1)
    w=0.5*np.sin(2*np.pi*freq*t)+0.25*np.sin(2*np.pi*2*freq*1.003*t)+0.15*np.sin(2*np.pi*3*freq*0.997*t)
    w+=0.10*np.sin(2*np.pi*4*freq*t)
    trem=1.0+0.08*np.sin(2*np.pi*0.35*t)
    return w*env*trem*vel*0.12

for bar in range(BARS):
    t_bar=bar*BAR
    # ---------- drums ----------
    if bar in (0,1):
        # intro: sparse half-time then build
        for s,v in [(0,0.85),(8,0.75)]: kick_at(t_bar+st(s),v)
        for s,v in [(8,0.65)]: snare_at(t_bar+st(s),v)
        if bar==1:
            for s,v in [(4,0.6),(12,0.7)]: kick_at(t_bar+st(s),v)
            # snare roll into drop
            for k,s in enumerate([8,10,11,12,13,14,15]):
                snare_at(t_bar+st(s),0.25+0.09*k)
        for s in range(0,16,2):
            hat_at(t_bar+st(s),0.55 if s%4==0 else 0.35,pan=0.2*math.sin(s))
    elif bar in (2,3,4,5,8,9,10,11):
        drop=1 if bar<6 else 2
        # half-time dubstep beat
        kick_steps=[(0,1.0),(10,0.9)]
        if bar in (4,9,11): kick_steps.append((6,0.75))
        for s,v in kick_steps: kick_at(t_bar+st(s),v)
        snare_at(t_bar+st(8),1.0)
        if bar in (3,5,9,11): snare_at(t_bar+st(14),0.35)
        # hats: 16ths with accents; open hat offbeat
        for s in range(16):
            if s%4==2:
                hat_at(t_bar+st(s),0.75,open_=(s in (6,14)),pan=-0.25)
            else:
                hat_at(t_bar+st(s),0.55 if s%4==0 else 0.32,pan=0.25 if s%2 else -0.15)
        # crash at drop starts
        if bar in (2,8):
            fx_at(crash(1.0),t_bar,1.0)
            fx_at(subboom(1.0),t_bar,0.9)
    else: # bars 6,7 breakdown/build
        if bar==6:
            for s,v in [(0,0.85),(8,0.8)]: kick_at(t_bar+st(s),v)
            snare_at(t_bar+st(8),0.75)
            for s in range(0,16,2): hat_at(t_bar+st(s),0.45 if s%4==0 else 0.28,pan=0.15*math.sin(s))
        else:
            for s,v in [(0,0.8),(4,0.75),(8,0.85),(12,0.9)]: kick_at(t_bar+st(s),v)
            for k,s in enumerate([8,10,11,12,13,14,15]):
                snare_at(t_bar+st(s),0.28+0.10*k)
            for s in range(0,16,2): hat_at(t_bar+st(s),0.5,pan=0.2)

# risers + reverse cymbals before drops
fx_at(riser(BAR,1.0),1*BAR,0.9)
fx_at(reverse_cymbal(0.55,1.0),2*BAR-0.55,1.0)
fx_at(riser(BAR,1.0),7*BAR,1.0)
fx_at(reverse_cymbal(0.6,1.0),8*BAR-0.6,1.0)

# ---------- bassline ----------
# (start_step, end_step, midi_root) per bar
drop1={
 2:[(0,8,40),(8,12,40),(12,16,43)],
 3:[(0,6,40),(6,10,41),(10,16,40)],
 4:[(0,8,40),(8,12,38),(12,16,40)],
 5:[(0,4,40),(4,8,43),(8,12,41),(12,16,40)],
}
drop2={
 8:[(0,4,40),(4,8,43),(8,12,45),(12,16,47)],
 9:[(0,8,40),(8,12,43),(12,16,45)],
 10:[(0,6,47),(6,10,45),(10,16,43)],
 11:[(0,4,41),(4,8,43),(8,12,40),(12,16,40)],
}
segments=[]
# intro drone / filtered bass (bars 0-1)
segments += [(0, 2*BAR, 40, 'intro')]
# drops
for bar,seq in drop1.items():
    for a,b,m in seq:
        segments.append((bar*BAR+st(a), st(b-a), m, 'drop1'))
for bar,seq in drop2.items():
    for a,b,m in seq:
        segments.append((bar*BAR+st(a), st(b-a), m, 'drop2'))
# breakdown
segments.append((6*BAR, BAR, 40, 'break'))
segments.append((7*BAR, BAR, 40, 'build'))

for t0,dur,m,sec in segments:
    n=int(dur*SR)
    if n<=0: continue
    t=np.arange(n)/SR
    f=midi(m)
    # band-limited saw via additive harmonics
    maxh=min(48, int((SR*0.45)/f))
    saw=np.zeros(n); saw2=np.zeros(n)
    for k in range(1,maxh+1):
        saw += np.sin(2*np.pi*f*k*t)/k
        saw2 += np.sin(2*np.pi*f*1.006*k*t + 0.4)/k
    raw=0.7*saw+0.35*saw2
    # slight pitch drop at attack
    env=(1-np.exp(-t*180.0))*np.clip((dur-t)/0.025,0,1)
    gain={'intro':0.35,'drop1':0.85,'drop2':1.0,'break':0.30,'build':0.45}[sec]
    raw*=env*gain
    add(bass_raw,raw,t0,1.0)
    # sub an octave down (or same if low)
    subf=f/2.0
    sub=np.sin(2*np.pi*subf*t)
    sub+=0.18*np.sin(2*np.pi*2*subf*t)
    sub*=env*gain
    add(sub_raw,sub,t0,1.0)

# wobble LFO array (0..1) by section
wob=np.zeros(N)
for i in range(N):
    t=i/SR; bar=int(t/BAR); tl=t-bar*BAR
    if bar in (2,3,4,5):
        rate=4.6667; ph=0.0; shape=(0.5+0.5*math.sin(2*math.pi*rate*tl+ph))**2
    elif bar in (8,9,10,11):
        rate=9.3333; ph=0.0; shape=(0.5+0.5*math.sin(2*math.pi*rate*tl+ph))**2
        # accent every 1/2 bar: sharper
        shape=shape**0.8
    elif bar in (0,6):
        shape=0.22+0.10*math.sin(2*math.pi*2.333*tl)
    else: # build bars
        shape=0.25+0.55*(tl/BAR)**1.5
    wob[i]=shape

# filter bass into low + growl bands
def low_gain(f): return 1.0/(1.0+(f/130.0)**4)
def growl_gain(f):
    # bandpass 250-2600 with formant peaks ~520 and 1150
    bp=1.0/(1.0+(220.0/np.maximum(f,1.0))**3)
    bp*=1.0/(1.0+(f/2600.0)**2)
    peaks=0.45+1.0*np.exp(-((np.log2(np.maximum(f,1.0))-np.log2(520.0))/0.45)**2)+0.75*np.exp(-((np.log2(np.maximum(f,1.0))-np.log2(1150.0))/0.5)**2)
    return bp*peaks
bass_low=fft_filt(bass_raw, low_gain)
bass_growl=fft_filt(bass_raw, growl_gain)
# normalize each roughly
bass_low/= (np.max(np.abs(bass_low))+1e-9)
bass_growl/= (np.max(np.abs(bass_growl))+1e-9)
bass_mid=np.tanh((bass_low*(1.0-wob)*0.65 + bass_growl*(0.30+1.75*wob))*3.6)
# high bite layer for growl presence
def bite_gain(f):
    bp=1.0/(1.0+(550.0/np.maximum(f,1.0))**3)
    bp*=1.0/(1.0+(f/4200.0)**2)
    return bp
bass_bite=fft_filt(bass_raw, bite_gain)
bass_bite/= (np.max(np.abs(bass_bite))+1e-9)
bass_bite=np.tanh(bass_bite*(0.3+2.0*wob)*3.0)
bass_mid=(bass_mid*0.58 + bass_bite*0.42)
bass_mid/= (np.max(np.abs(bass_mid))+1e-9)
bass_mid*=0.72
sub=np.tanh(sub_raw*1.1)
sub/= (np.max(np.abs(sub))+1e-9)
sub*=0.42

# sidechain ducking after kicks
duck=np.ones(N)
for kt in kick_times:
    i=int(kt*SR); ln=min(N-i,int(0.24*SR))
    if ln>0:
        tt=np.arange(ln)/SR
        duck[i:i+ln]=np.minimum(duck[i:i+ln], 1.0-0.62*np.exp(-tt*17.0))
bass_mid*=duck; sub*=duck

# ---------- pads ----------
for bar,chord,vel in [(0,[40,47,52,55,59],0.9),(1,[40,47,52,55,59],1.0),(6,[40,47,52,55,59],0.9),(7,[40,47,52,55,59],1.0)]:
    for k,m in enumerate(chord):
        s=pad_note(midi(m), BAR, vel)
        pan=(-0.6+0.3*k)
        add(padL,s,bar*BAR,math.sqrt((1-pan)*0.5))
        add(padR,s,bar*BAR,math.sqrt((1+pan)*0.5))
# pad lowpass warmth
padL=fft_filt(padL, lambda f: 1.0/(1.0+(f/1200.0)**2))
padR=fft_filt(padR, lambda f: 1.0/(1.0+(f/1200.0)**2))

# ---------- snare reverb ----------
ir_len=int(0.45*SR); tt=np.arange(ir_len)/SR
ir=rng.standard_normal(ir_len)*np.exp(-tt*11.0)
ir=fft_filt(ir, lambda f: 1.0/(1.0+(f/3500.0)**2))
ir/=np.sqrt(np.sum(ir**2))
nfft=1<<int(np.ceil(np.log2(N+len(ir))))
snare_wet=np.fft.irfft(np.fft.rfft(snare_bus,nfft)*np.fft.rfft(ir,nfft),nfft)[:N]

# ---------- mix ----------
# drums: center kick+snare, stereo hats, snare reverb
mixL=drums*1.0 + snare_wet*0.35 + hatL*1.15 + hatR*0.35 + padL*1.0 + fxL*0.9 + bass_mid*1.15 + sub*1.0
mixR=drums*1.0 + snare_wet*0.35 + hatR*1.15 + hatL*0.35 + padR*1.0 + fxR*0.9 + bass_mid*1.15 + sub*1.0

def rms(x): return float(np.sqrt(np.mean(x**2)))
for nm,x in [('drums',drums),('bass_mid',bass_mid),('sub',sub),('pad',(padL+padR)*0.5),('hats',(hatL+hatR)*0.5),('fx',(fxL+fxR)*0.5),('snare_wet',snare_wet)]:
    print(nm,'rms',round(rms(x),4),'peak',round(float(np.max(np.abs(x))),3))

# fade in/out and master
fade_in=int(0.02*SR); fade_out=int(0.9*SR)
env=np.ones(N); env[:fade_in]=np.linspace(0,1,fade_in)**2; env[-fade_out:]=np.linspace(1,0,fade_out)**2
mixL*=env; mixR*=env
peak=max(np.max(np.abs(mixL)),np.max(np.abs(mixR)))
mixL/=peak; mixR/=peak
mixL=np.tanh(mixL*1.35)/np.tanh(1.35)
mixR=np.tanh(mixR*1.35)/np.tanh(1.35)
peak2=max(np.max(np.abs(mixL)),np.max(np.abs(mixR)))
mixL*=0.9/peak2; mixR*=0.9/peak2
print('master rms',round(rms((mixL+mixR)*0.5),4),'peak',round(max(np.max(np.abs(mixL)),np.max(np.abs(mixR))),3),'dur',round(N/SR,3))

data=np.empty(N*2,dtype=np.int16)
data[0::2]=np.clip(mixL*32767,-32768,32767).astype(np.int16)
data[1::2]=np.clip(mixR*32767,-32768,32767).astype(np.int16)
out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent / 'bloodshot' / 'assets' / 'slop_dubstep.wav'
out.parent.mkdir(parents=True, exist_ok=True)
with wave.open(str(out),'w') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(data.tobytes())
print('wrote', out)
