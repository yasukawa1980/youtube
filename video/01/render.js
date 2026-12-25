// 絵・字幕・サムネイルを PNG に書き出す
const {chromium}=require('playwright'),fs=require('fs'),A=require('./art.js');
const T=JSON.parse(fs.readFileSync(__dirname+'/timeline.json'));const B=__dirname+'/build/';fs.mkdirSync(B,{recursive:true});
const css=['500','800'].map(w=>`<link rel="stylesheet" href="file://${__dirname}/node_modules/@fontsource/shippori-mincho/${w}.css">`).join('');
const st=`<style>*{margin:0;box-sizing:border-box}body{width:1920px;height:1080px;font-family:'Shippori Mincho';font-weight:800;color:#fff}
.t{position:absolute;left:0;right:0;text-align:center;-webkit-text-stroke:14px #140d12;paint-order:stroke;white-space:pre-line}
.lyric{bottom:90px;font-size:76px;letter-spacing:.06em}.tell{bottom:84px;font-size:56px;line-height:1.5}
.place{top:220px;left:270px;right:auto;text-align:left;font-size:52px;letter-spacing:.12em}.title{bottom:64px;font-size:116px;letter-spacing:.06em;line-height:1.3}
.card{position:absolute;inset:0;background:#1b1720;padding:90px 130px;text-align:center}.card h2{font-size:64px;margin-bottom:60px}
.row{display:flex;gap:50px;margin-bottom:34px;align-items:center;font-size:54px}.row>*{flex:1;padding:36px 20px;border-radius:14px}.row b{flex:.62;color:#cfc6b8;font-size:46px}.o{background:#a8683d}.n{background:#2a4b9c}</style>`;
(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1920,height:1080},deviceScaleFactor:1.25});
const shot=async(html,f,o)=>{fs.writeFileSync(B+'p.html',`<!doctype html><meta charset=utf8>${css}${st}<body>${html}`);await p.goto('file://'+B+'p.html');await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:B+f,...o})};
const only=process.argv[2];
if(only!=='text')for(const n in A.S)await shot(A.svg(n),n+'.png');
await shot(`<div class=card><h2>昭和版から、三つ変えました</h2>${[['テンポ','ゆったり','速く'],['主役の楽器','ギターと弦','琴'],['最後の一行','こらえる','歌い上げる']].map(r=>`<div class=row><b>${r[0]}</b><span class=o>${r[1]}</span><span class=n>${r[2]}</span></div>`).join('')}</div>`,'compare.png');
await p.close();const q=await b.newPage({viewport:{width:1920,height:1080}});
for(const [i,e] of T.text.entries()){fs.writeFileSync(B+'p.html',`<!doctype html><meta charset=utf8>${css}${st}<body><div class="t ${e.style}">${e.text}</div>`);await q.goto('file://'+B+'p.html');await q.evaluate(()=>document.fonts.ready);await q.screenshot({path:`${B}t${i}.png`,omitBackground:true})}
await q.setViewportSize({width:1280,height:720});fs.writeFileSync(B+'p.html',`<!doctype html><meta charset=utf8>${css}<style>*{margin:0}svg{display:block}body>svg{width:1280px;height:720px}</style><body>${A.thumb()}`);await q.goto('file://'+B+'p.html');await q.evaluate(()=>document.fonts.ready);await q.screenshot({path:__dirname+'/thumbnail.png'});
await b.close()})();
