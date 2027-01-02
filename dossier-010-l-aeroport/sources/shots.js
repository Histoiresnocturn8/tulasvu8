// node shots.js [--test] [--only=r1] : images de la vidéo dans shots/ (4 navigateurs en parallèle), décor de nuit dans night.jpg
const {chromium}=require('playwright-core'),fs=require('fs'),path=require('path');
const T=process.argv.includes('--test'),FPS=30;
const open=async q=>{const b=await chromium.launch({executablePath:process.env.CHROMIUM||'/opt/pw-browsers/chromium',args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
  const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log(e.message));p.on('console',m=>console.log(m.text()));
  await p.route('http://x/**',rt=>{const f=path.join(__dirname,new URL(rt.request().url()).pathname);rt.fulfill({path:f,contentType:f.endsWith('.html')?'text/html':'text/javascript'})});
  await p.goto('http://x/scene.html'+q);await p.waitForFunction('window.ready');p.b=b;return p};
const save=async(p,f,o)=>{const u=await p.evaluate(o=>draw(o),o);fs.writeFileSync(f,Buffer.from(u.split(',')[1],'base64'))};
(async()=>{fs.mkdirSync('shots',{recursive:true});console.time('rendu');
const n=await open('?night');await save(n,'night.jpg',{level:0,t:0});await n.b.close();
const p0=await open(''),I=await p0.evaluate(()=>info());console.log(JSON.stringify(I));fs.writeFileSync('pos.json',JSON.stringify(I));
const only=(process.argv.find(a=>a.startsWith('--only='))||'').slice(7).split(',').filter(Boolean);
const jobs=[],seq=(name,sec,f,step)=>{if(only.length&&!only.includes(name))return;const N=Math.ceil(sec*FPS);for(let i=0;i<N;i+=T?step:1)jobs.push([`shots/${name}_${String(i).padStart(3,'0')}.jpg`,f(i/FPS)])};
const E=I.end;
seq('h',4.9,t=>({level:5,t}),40);[1,2,3].forEach(l=>{seq('s'+l,E[l-1],t=>({level:l,t}),l===2?40:30);seq('r'+l,[1.6,1.3,1.6][l-1],t=>({level:l,t:E[l-1]+1,rev:t+.001}),12)});
seq('s4',.03,t=>({level:4,t:0}),1);seq('r4',.95,t=>({level:4,t:0,rev:t+.001}),14);seq('f',5,t=>({level:6,t}),70);
let i=0;const work=async p=>{while(i<jobs.length){const j=jobs[i++];await save(p,...j)}await p.b.close()};
await Promise.all([p0,...await Promise.all([open(''),open(''),open('')])].map(work));console.log(jobs.length);console.timeEnd('rendu')})();
