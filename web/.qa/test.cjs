const {chromium}=require('playwright-core')
const path=require('path')
const fs=require('fs')
const assert=require('node:assert/strict')
const clips=path.resolve(__dirname,'../../resnet/02_Demo/clip')
const mode=process.argv[2]||'all'
const base=mode==='public'?'https://fallscope-vn.pages.dev/':'http://127.0.0.1:5186/'
;(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true})
 try{
 const p=await browser.newPage({viewport:{width:1440,height:930},acceptDownloads:true})
 const bad=[]
 p.on('requestfailed',req=>console.log('failed request',req.url(),req.failure()))
 p.on('pageerror',e=>{console.error('PAGE',e);bad.push(e)})
 p.on('console',m=>{if(m.type()==='error'||m.type()==='warning')console.log(m.type(),m.text().slice(0,250))})
 p.on('request',req=>{
   const u=new URL(req.url())
   if(!['GET','HEAD'].includes(req.method())||!req.url().startsWith(base)&&!req.url().startsWith('blob:')){
     const mime=req.headers()['content-type']||''
     // Cloudflare injects a same-origin browser challenge into the public page.
     if(mode==='public' && req.method()==='POST' && u.origin===new URL(base).origin &&
        u.pathname.startsWith('/cdn-cgi/challenge-platform/') && mime.startsWith('text/plain')){
       console.log('Host browser challenge',req.postDataBuffer()?.length,'bytes')
       return
     }
     const item={method:req.method(),origin:u.origin,path:u.pathname.slice(0,80),mime,size:req.postDataBuffer()?.length}
     try{item.fields=Object.keys(JSON.parse(req.postData()||'{}')).slice(0,25)}catch{}
     console.log('browser request metadata',item)
     bad.push(item)
   }
 })
 p.on('response',r=>{if(r.status()>=400)console.error('HTTP',r.status(),r.url())})
 await p.goto(base,{waitUntil:'domcontentloaded'})
 await p.waitForSelector('.model',{timeout:15000})
 assert.deepEqual(await p.locator('#choices input').evaluateAll(items=>items.map(item=>item.value)),
   ['temporal','n1','pm-laddernet','best1'])
 assert.equal(await p.locator('#catalog article').count(),4)
 const pmName='PM-LadderNet (RGB + Diff)'
 assert.equal(await p.locator('#choices .modelName').nth(2).innerText(),pmName)
 assert.equal((await p.locator('#catalog h3').nth(2).textContent()).trim(),pmName)
 assert.ok(!(await p.locator('body').textContent()).includes('CNN hai nhánh V7.2'))
 const taName='6-layer TA-ResSE-(2+1)D'
 assert.equal(await p.locator('#choices .modelName').last().innerText(),taName)
 assert.equal((await p.locator('#catalog h3').last().textContent()).trim(),taName)
 assert.ok(!(await p.locator('body').textContent()).includes('best(1)'))
 assert.doesNotMatch(await p.locator('body').textContent(),/V3\.3|CNN \(2\+1\)D Attention/)
 const shot=async(name)=>{await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:'.qa/'+name+'.png',fullPage:true})}
 const checkLayout=async w=>{
   await p.setViewportSize({width:w,height:w>900?910:820})
   const actual=await p.evaluate(()=>document.body.scrollWidth)
   assert.ok(actual<=w,'Overflow '+actual+' > '+w)
 }
 const done=async()=>{
  await p.waitForSelector('#progress',{state:'hidden',timeout:150000})
  if(await p.isVisible('#notice'))throw Error(await p.textContent('#notice'))
 }
 const run=async id=>{
   await p.check('input[value="'+id+'"]')
   const start=Date.now()
   await p.click('#analyze')
   await done()
   const res=await p.textContent('#result .scoreLine')
   console.log(id,Date.now()-start,res)
   if(id==='best1')assert.ok(res.includes(taName))
   if(id==='pm-laddernet'){
     assert.ok(res.includes(pmName))
     if(mode==='all'){
       const save=p.waitForEvent('download')
       await p.click('#download')
       const file=await save
       const record=JSON.parse(fs.readFileSync(await file.path(),'utf8'))
       assert.equal(record.id,id)
       assert.equal(record.model,pmName)
       assert.equal(record.detected,record.peak.score>=record.threshold)
       assert.ok(file.suggestedFilename().startsWith('fallscope-pm-laddernet-rgb-diff-'))
     }
   }
   assert.ok(/%/.test(res))
   const filename=await p.textContent('#filename')
   if(filename.includes('URFD_test_adl')||filename.includes('02-di-bo'))assert.ok(res.includes('Chưa phát hiện'))
   else assert.ok(res.includes('Có dấu hiệu'))
   assert.equal(await p.isVisible('#result'),true)
 }
 if(mode==='public'||mode==='samples'){
   await p.waitForSelector('#player')
   await shot('home-'+mode)
   for (const [sample,file] of [['sample','01-te-nga.mp4'],['walking','02-di-bo.mp4']]){
     await p.click('#'+sample)
     await done()
     assert.equal(await p.getAttribute('#'+sample,'aria-pressed'),'true')
     const save=p.waitForEvent('download')
     await p.locator('a[download="'+file+'"]').click()
     const downloaded=await save
     assert.ok(fs.readFileSync(await downloaded.path()).equals(fs.readFileSync(path.join('fallscope/dist/video',file))))
     console.log('Verified download',file)
     for (const id of ['temporal','n1','pm-laddernet','best1'])await run(id)
   }
   console.log('Both sample videos completed')
 }else if(mode!=='real'){
  await shot('desktop')
  for (const w of [320,375,390,414,768,840,960,1024,1280]){
    await checkLayout(w)
    if(w===390||w===768||w===1280)await shot('screen'+w)
  }
  await p.click('#theme')
  await shot('dark')
  await p.click('#theme')
  await p.click('#help')
  await p.click('#close')
  await p.click('#credit')
  await p.click('#close')
  await p.click('nav a[href="#mo-hinh"]')
  await p.locator('#catalog button').first().click()
  await p.click('#sample')
  await done()
  await p.waitForSelector('#player')
  await shot('loaded')
  await run('temporal')
  await shot('result')
  if(mode==='all'){
    for (const id of ['n1','pm-laddernet','best1'])await run(id)
    const down=p.waitForEvent('download')
    await p.click('#download')
    const d=await down
    console.log('json',d.suggestedFilename())
    const saved=JSON.parse(fs.readFileSync(await d.path(),'utf8'))
    assert.equal(saved.id,'best1')
    assert.equal(saved.model,taName)
    assert.ok(d.suggestedFilename().startsWith('fallscope-6-layer-ta-resse-2plus1d-'))
    assert.equal(saved.detected,saved.peak.score>=saved.threshold)
    await p.locator('.windows button').first().click()
    await p.click('nav a[href="#lich-su"]')
    assert.equal(await p.locator('.historyRow').count(),4)
    assert.ok((await p.locator('.historyRow').nth(1).innerText()).includes(pmName))
    assert.ok((await p.locator('.historyRow').first().innerText()).includes(taName))
    await p.locator('.historyRow').first().click()
    await p.click('#close')
    await p.click('#clear')
    await p.click('#confirm')
    assert.equal(await p.locator('.historyRow').count(),0)
    await p.click('nav a[href="#phan-tich"]')
    await p.click('#analyze')
    await p.click('#stop')
    assert.equal(await p.isVisible('#progress'),false)
    await p.setInputFiles('#file','fallscope/dist/video/02-di-bo.mp4')
    await done()
    await run('temporal')
    await p.click('#remove')
    await p.setInputFiles('#file',{name:'bad.mp4',mimeType:'video/mp4',buffer:Buffer.from('oops')})
    await p.waitForSelector('#notice')
    console.log('invalid file',await p.textContent('#notice'))
  }
 }
 if(mode==='all'||mode==='real'){
   for(const file of ['CAUCAFall_test_S9_FallForwardS9_clip1.mp4','CAUCAFall_test_S9_SitDownS9_clip1.mp4']){
    console.log(file)
    await p.setInputFiles('#file',path.join(clips,file))
    await done()
    await p.waitForSelector('#player')
    await run('temporal')
    if(mode==='real')for(const id of ['n1','pm-laddernet','best1'])await run(id)
   }
 }
 assert.deepEqual(bad,[])
 console.log('PASS')
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
