// node shots.js [--test] : images de la vidéo dans shots/, décor de nuit dans night.jpg
const {chromium}=require('playwright-core'),fs=require('fs'),path=require('path');
(async()=>{
const b=await chromium.launch({executablePath:process.env.CHROMIUM||'/opt/pw-browsers/chromium',args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const open=async q=>{const p=await b.newPage({viewport:{width:1080,height:1920}});
  p.on('pageerror',e=>console.log(e.message));
  await p.route('http://x/**',rt=>{const f=path.join(__dirname,new URL(rt.request().url()).pathname);rt.fulfill({path:f,contentType:f.endsWith('.html')?'text/html':'text/javascript'})});
  await p.goto('http://x/scene.html'+q);await p.waitForFunction('window.ready');return p};
const save=async(p,f,o)=>{const u=await p.evaluate(o=>draw(o),o);fs.writeFileSync(f,Buffer.from(u.split(',')[1],'base64'))};
fs.mkdirSync('shots',{recursive:true});
const n=await open('?night');await save(n,'night.jpg',{level:1});await n.close();
const p=await open(''),two=i=>String(i).padStart(2,'0');
for(const l of[1,2,3])await save(p,`shots/s${l}.jpg`,{level:l});
fs.writeFileSync('pos.json',JSON.stringify(await p.evaluate(()=>info())));
if(process.argv.includes('--test'))await save(p,'shots/d12.jpg',{level:4,dance:.25});
else{
  await save(p,'shots/empty.jpg',{level:9});
  for(let i=0;i<24;i++)await save(p,`shots/m${two(i)}.jpg`,{level:0,hop:i/24});
  for(const l of[1,2,3,4])for(let i=0;i<30;i++)await save(p,`shots/p${l}_${two(i)}.jpg`,{level:l,pop:i/30,dance:l===4?i/48:null}); // la danse démarre dès l'apparition
  for(const l of[1,2,3])for(let i=0;i<24;i++)await save(p,`shots/h${l}_${two(i)}.jpg`,{level:l,hop:i/24});
  for(let i=0;i<48;i++)await save(p,`shots/d${two(i)}.jpg`,{level:4,dance:i/48});
}
await b.close();
})();
