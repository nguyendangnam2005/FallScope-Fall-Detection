const fs=require('fs'),path=require('path'),http=require('http'),assert=require('node:assert/strict')
const web=path.resolve(__dirname,'..')
const {chromium}=require('playwright-core')
const dir=path.join(__dirname,'sample','played')
fs.mkdirSync(dir,{recursive:true})
const models=['temporal','n1','pm-laddernet','best1']
const site=path.join(web,'fallscope/dist')
const types={html:'text/html; charset=utf-8',js:'text/javascript; charset=utf-8',css:'text/css; charset=utf-8',wasm:'application/wasm',jpg:'image/jpeg',svg:'image/svg+xml',mp4:'video/mp4'}
const server=http.createServer((req,res)=>{
    const pathname=new URL(req.url,'http://localhost').pathname
    const p=path.resolve(site,'.'+(pathname==='/'?'/index.html':pathname))
    if(!p.startsWith(site+path.sep)||req.method!=='GET'||!fs.existsSync(p)||!fs.statSync(p).isFile()){res.writeHead(404).end();return}
    const size=fs.statSync(p).size
    const range=req.headers.range?.match(/^bytes=(\d+)-(\d*)$/)
    const start=range?Number(range[1]):0, end=range&&range[2]?Math.min(Number(range[2]),size-1):size-1
    const headers={'Content-Type':types[p.split('.').pop()]||'application/octet-stream','Accept-Ranges':'bytes','Content-Length':end-start+1}
    if(range)headers['Content-Range']='bytes '+start+'-'+end+'/'+size
    res.writeHead(range?206:200,headers)
    fs.createReadStream(p,{start,end}).pipe(res)
})
async function check(browser,url){
  const ctx=await browser.newContext({acceptDownloads:true,viewport:{width:1240,height:710},deviceScaleFactor:2,locale:'vi-VN',timezoneId:'Asia/Ho_Chi_Minh'})
  try{
    const page=await ctx.newPage()
    page.setDefaultTimeout(17500)
    const answers=[]
    const response=await page.goto(url,{waitUntil:'domcontentloaded',timeout:22000})
    if(!response.ok())throw Error('HTTP '+response.status())
    await page.locator('#choices [value=temporal]').waitFor({state:'attached'})
    assert.deepEqual(await page.locator('[name=model]').evaluateAll(els=>els.map(e=>e.value)),models)
    assert((await page.locator('#sample').innerText()).includes('Ngã về trước'))
    await page.locator('#sample').click()
    await page.waitForFunction(()=>document.querySelector('#player').readyState>=2)
    assert((await page.locator('#player').evaluate(e=>e.currentSrc)).endsWith('/video/01-te-nga.mp4'))
    assert.equal(await page.locator('#sample').getAttribute('aria-pressed'),'true')
    for(const id of models){
      const input=page.locator('[name=model][value="'+id+'"]')
      await input.locator('..').click()
      assert(await input.isChecked())
      await page.locator('#analyze').click()
      await page.waitForSelector('#result:visible, #notice:visible',{timeout:100000})
      if(await page.locator('#notice').isVisible())throw Error(await page.locator('#notice').innerText())
      await page.locator('#result .scoreLine strong').waitFor()
      const [dl]=await Promise.all([page.waitForEvent('download'),page.locator('#download').click()])
      const r=JSON.parse(fs.readFileSync(await dl.path(),'utf8'))
      assert.equal(r.id,id)
      assert.equal(r.file,'01-te-nga.mp4')
      assert.equal(r.detected,r.peak.score>=.5)
      const score=(await page.locator('#result .scoreLine strong').innerText()).trim()
      assert.equal(score,(r.peak.score*100).toFixed(1).replace('.',',')+'%')
      assert((await page.locator('#result .scoreLine').innerText()).includes(r.model))
      await page.locator('#result .windows button').nth(r.ranges.findIndex(v=>v.score===r.peak.score)).click()
      await page.waitForFunction(()=>!document.querySelector('#player').paused && document.querySelector('#player').currentTime>=1.95)
      await page.evaluate(async()=>{
        const video=document.querySelector('#player')
        video.pause()
        if(Math.abs(video.currentTime-2.14)>.01)await new Promise(ok=>{video.addEventListener('seeked',ok,{once:true});video.currentTime=2.14})
        await document.fonts.ready
        scrollTo({left:0,top:0,behavior:'instant'})
      })
      await page.mouse.move(7,7)
      await page.waitForTimeout(500)
      const clips=await page.evaluate(()=>{
        function bounds(first,last,extra){
          const a=document.querySelector(first).getBoundingClientRect(),b=document.querySelector(last).getBoundingClientRect()
          return {x:Math.floor(a.left+scrollX)-1,y:Math.floor(a.top+scrollY)-1,width:Math.ceil(a.width)+2,height:Math.ceil(b.bottom-a.top)+extra}
        }
        return [bounds('.workspace','#result .scoreLine',10),bounds('.workspace','#result',2)]
      })
      await page.screenshot({path:path.join(dir,id+'-all.png'),fullPage:true})
      await page.screenshot({path:path.join(dir,id+'.png'),clip:clips[0],fullPage:true})
      await page.screenshot({path:path.join(dir,id+'-review.png'),clip:clips[0],fullPage:true,scale:'css'})
      console.log(url,r.file,r.model,score,r.ranges.length,JSON.stringify(clips[0]))
      answers.push({...r,scoreLabel:score})
    }
    fs.writeFileSync(path.join(dir,'results.json'),JSON.stringify({url,answers},null,2))
    return true
  }finally{await ctx.close()}
}
async function main(){
  const browser=await chromium.launch({channel:'chrome',headless:true})
  try{
    await new Promise(ok=>server.listen(0,'127.0.0.1',ok))
    await check(browser,'http://127.0.0.1:'+server.address().port+'/')
  }finally{await browser.close();if(server.listening)server.close()}
}
main().catch(e=>{console.error(e);process.exitCode=1})
