const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>console.log(m.text()));
await p.goto('file://'+__dirname+'/film.html');await p.evaluate(()=>Promise.all([document.fonts.load('800 20px BC'),document.fonts.load('700 20px BC')]));
const sh=await p.evaluate(()=>window.SHOTS);console.log('TOT',await p.evaluate(()=>window.TOT),'shots',sh.length);
const fr=process.argv[2].split(',').map(Number);let sel=process.argv[3]?process.argv[3].split(',').map(Number):sh.map((_,i)=>i);let n=0;const t0=Date.now();
for(const i of sel)for(const f of fr){const t=sh[i][0]+(sh[i][1]-sh[i][0])*f;try{await p.evaluate(t=>window.render(t),t)}catch(e){console.log(i,e.message.split('\n')[0]);}
await p.screenshot({path:`${__dirname}/snap/s${String(n++).padStart(3,'0')}.jpg`,type:'jpeg',quality:85})}console.log('ms/frame',(Date.now()-t0)/n);await b.close()})();
