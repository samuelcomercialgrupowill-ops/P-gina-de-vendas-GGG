import json,sys,os
S=os.path.dirname(os.path.abspath(__file__))+'/'
if os.path.exists(S+'tl.json') and 'mock' not in sys.argv: TL=json.load(open(S+'tl.json'))
else:
    t=.15;TL=[]
    for f in json.load(open(S+'v/cena.json'))['falas']:
        ws=f['texto'].split();a=t;w=[]
        for x in ws: w.append(dict(w=x,t=round(t,3)));t+=.12+.045*len(x)+(.18 if x[-1] in '.,:?!' else 0)
        TL.append(dict(s=a,e=t,w=w));t+=.25
J=[open(S+n).read() for n in('base.js','world.js','shots.js')];J[2]=J[2].replace('/*TL*/','const TL='+json.dumps(TL,ensure_ascii=False)+';')
open(S+'film.html','w').write('<!doctype html><meta charset=utf-8><style>@font-face{font-family:BC;src:url(barlow-condensed-latin-800-normal.woff2);font-weight:800}@font-face{font-family:BC;src:url(barlow-condensed-latin-700-normal.woff2);font-weight:700}body{margin:0;background:#000}canvas{display:block}</style><canvas id=c width=1080 height=1920></canvas><script>'+'\n'.join(J)+'</script>')
