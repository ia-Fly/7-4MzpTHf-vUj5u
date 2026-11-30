import librosa, numpy as np, soundfile as sf
SR=48000
y,_=librosa.load('/home/claude/ff6/v2/voice_raw.mp3',sr=SR)
iv=librosa.effects.split(y,top_db=34,frame_length=1024,hop_length=256)
MAXG=0.13; parts=[]; prev_end=None
for a,b in iv:
    a=max(0,a-int(0.03*SR)); b=min(len(y),b+int(0.04*SR))
    if prev_end is not None:
        gap=a-prev_end
        if gap>0: parts.append(np.zeros(min(gap,int(MAXG*SR))))
        else: a=prev_end
    parts.append(y[a:b]); prev_end=b
v=np.concatenate(parts); sf.write('/home/claude/ff6/v2/voice_tight.wav',v,SR); print('tight',len(v)/SR)
