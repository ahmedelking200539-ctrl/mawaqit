const puppeteer=require('puppeteer-core');
(async()=>{
const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',headless:'new',args:['--no-sandbox','--allow-file-access-from-files']});
const p=await b.newPage();
await p.setViewport({width:390,height:844,deviceScaleFactor:2});
const errs=[]; p.on('pageerror',e=>errs.push(e.message));
p.on('requestfailed',r=>errs.push('reqfail '+r.url().slice(0,60)));
await p.goto('file:///downloads/site/index.html',{waitUntil:'load'});
await new Promise(r=>setTimeout(r,600));
const info=await p.evaluate(()=>({
  title:document.title,
  h:document.body.scrollHeight,
  btnHref:document.querySelector('.cta').getAttribute('href'),
  btnText:document.querySelector('.btn').textContent.trim(),
  chips:document.querySelectorAll('.chips li').length,
  steps:document.querySelectorAll('.steps li').length,
  overflowX:document.documentElement.scrollWidth>window.innerWidth,
  font:getComputedStyle(document.body).fontFamily
}));
console.log(JSON.stringify(info,null,1),'errs:',errs.join('|')||'none');
await p.screenshot({path:'/downloads/shots/LP-phone.png'});
await p.screenshot({path:'/downloads/shots/LP-full.png',fullPage:true});
await b.close();
})();
