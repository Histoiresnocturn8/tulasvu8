// node shots.js [--test] : images de la vidéo dans shots/, décor de nuit dans night.jpg
const {chromium}=require('playwright-core'),fs=require('fs'),path=require('path');
(async()=>{
const b=await chromium.launch({executablePath:process.env.CHROMIUM||'/opt/pw-browsers/chromium',args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const open=async q=>{const p=await b.newPage({viewport:{width:1080,height:1920}});
  p.on('pageerror',e=>console.log(e.message));p.on('console',m=>console.log(m.text()));
  await p.route('http://x/**',rt=>{const f=path.join(__dirname,new URL(rt.request().url()).pathname);rt.fulfill({path:f,contentType:f.endsWith('.html')?'text/html':'text/javascript'})});
  await p.goto('http://x/scene.html'+q);await p.waitForFunction('window.ready');return p};
const save=async(p,f,o)=>{const u=await p.evaluate(o=>draw(o),o);fs.writeFileSync(f,Buffer.from(u.split(',')[1],'base64'))};
fs.mkdirSync('shots',{recursive:true});
const n=await open('?night');await save(n,'night.jpg',{level:4});await n.close();
const p=await open(''),three=i=>String(i).padStart(3,'0');
fs.writeFileSync('pos.json',JSON.stringify(await p.evaluate(()=>info())));
// vagues : boucle de 3,2 s ; niveau 4 : 8 étapes de fenêtres sur 6,4 s
const T=process.argv.includes('--test');console.time('rendu');
for(const l of[1,2,3])for(let i=0;i<96;i+=T?96:1)await save(p,`shots/s${l}_${three(i)}.jpg`,{level:l,t:i/96});
for(let i=0;i<192;i+=T?24:1)await save(p,`shots/s4_${three(i)}.jpg`,{level:4,t:i/96%1,k:Math.floor(i/24)});
console.timeEnd('rendu');await b.close();
})();
