// render.js と同じ絵・字幕を、Playwright なしで Mac の Chrome だけで書き出す(サムネイルは作り直さない)
// 書体は Shippori Mincho が入っていなければヒラギノ明朝になる
const {execFileSync}=require('child_process'),fs=require('fs'),os=require('os'),A=require('./art.js');
const T=JSON.parse(fs.readFileSync(__dirname+'/timeline.json')),B=__dirname+'/build/';fs.mkdirSync(B,{recursive:true});
const C='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',U=fs.mkdtempSync(os.tmpdir()+'/ep01-');
const src=fs.readFileSync(__dirname+'/render.js','utf8');
const st=src.match(/const st=`([\s\S]*?)`;/)[1].replace("'Shippori Mincho'","'Shippori Mincho','Hiragino Mincho ProN'");
const card=eval('`'+src.match(/await shot\(`(<div class=card>[\s\S]*?<\/div>)`,'compare\.png'\)/)[1]+'`');
const shot=(html,f,scale,clear)=>{fs.writeFileSync(B+'p.html',`<!doctype html><meta charset=utf8>${st}<body>${html}`);
execFileSync(C,['--headless=new','--disable-gpu','--hide-scrollbars','--no-first-run','--user-data-dir='+U,'--window-size=1920,1080','--force-device-scale-factor='+scale,...(clear?['--default-background-color=00000000']:[]),'--screenshot='+B+f,'file://'+B+'p.html'],{stdio:'ignore',timeout:60000})};
for(const n in A.S)shot(A.svg(n),n+'.png',1.25);
shot(card,'compare.png',1.25);
T.text.forEach((e,i)=>shot(`<div class="t ${e.style}">${e.text}</div>`,`t${i}.png`,1,true));
console.log('絵',Object.keys(A.S).length+1,'字幕',T.text.length);
