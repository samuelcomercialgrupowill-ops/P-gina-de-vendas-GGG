import json,subprocess as sp,numpy as np,re,unicodedata,difflib
from faster_whisper import WhisperModel
F=json.load(open('v/cena.json'))['falas'];SR=44100;wm=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=4)
nm=lambda s:re.sub(r'[^a-z0-9]','',unicodedata.normalize('NFKD',s.lower()).encode('ascii','ignore').decode())
rd=lambda p,sr:np.frombuffer(sp.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','1','-ar',str(sr),'-'],capture_output=True).stdout,np.float32).copy()
t=.12;TL=[];parts=[]
GAP={7:.35,10:.3,14:.3,16:.25,17:.55,18:.35}
for i,f in enumerate(F):
    a=rd(f'v/a_{i}.wav',SR);ws=[w for s in wm.transcribe(rd(f'v/a_{i}.wav',16000),language='pt',word_timestamps=True,initial_prompt=f['texto'])[0] for w in s.words]
    ref=f['texto'].split();A=[nm(x) for x in ref];B=[nm(w.word) for w in ws];st=[None]*len(ref)
    for b in difflib.SequenceMatcher(None,A,B,autojunk=False).get_matching_blocks():
        for q in range(b.size): st[b.a+q]=ws[b.b+q].start
    if st[0] is None: st[0]=0
    miss=[ref[q] for q in range(len(st)) if st[q] is None]
    for q in range(len(st)):
        if st[q] is None:
            nx=next((z for z in range(q+1,len(st)) if st[z] is not None),None);st[q]=st[q-1]+.2 if nx is None else st[q-1]+(st[nx]-st[q-1])/(nx-q+1)
    a=a[:int((ws[-1].end+.22)*SR)];n=int(.05*SR);a[-n:]*=np.linspace(1,0,n);d=len(a)/SR
    TL.append(dict(s=round(t,3),e=round(t+d,3),w=[dict(w=x,t=round(t+q,3)) for x,q in zip(ref,st)]));parts.append((t,a));t+=d+GAP.get(i,.14)
    print(i,round(d,2),'MISS' if miss else '',miss)
v=np.zeros(int((t+2)*SR),np.float32)
for s,a in parts: q=int(s*SR);v[q:q+len(a)]+=a
v.tofile('voz.f32');json.dump(TL,open('tl.json','w'),ensure_ascii=False);print('DUR',t)
