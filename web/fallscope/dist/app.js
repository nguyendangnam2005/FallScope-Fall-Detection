import {icon} from "./icons.js"
import {loadVideo, scan, convert} from "./video.js"

const models = [
  {id:'temporal',name:'Temporal ResNet V15',side:160,kind:'rgb',color:'#057e66',icon:'pulse',summary:'Theo dõi thay đổi tư thế qua từng khung hình.',
   info:'Kết hợp màu sắc và chuyển động qua thời gian. Bản epoch 27 trong báo cáo phát hiện 59/60 clip ngã và báo nhầm 14/157 clip không ngã. Kết quả này chỉ áp dụng cho bộ kiểm thử đó.'},
  {id:'n1',name:'ResNet N1 + TSA',side:160,kind:'rgb',color:'#375f85',icon:'net',reconstructed:true,summary:'So sánh chuyển động ở các thời điểm khác nhau.',
   info:'Mô hình dùng cơ chế tự chú ý để so sánh đặc trưng giữa các khung hình. Dựng lại từ trọng số và cấu hình N1, chưa đối chiếu với mã gốc.'},
  {id:'pm-laddernet',name:'PM-LadderNet (RGB + Diff)',downloadName:'pm-laddernet-rgb-diff',side:96,kind:'motion',color:'#a66d22',icon:'branches',summary:'Kết hợp tư thế và chuyển động ở ba mức.',
   info:'Một nhánh nhận diện tư thế từ ảnh màu RGB. Nhánh còn lại phân tích chuyển động từ độ chênh lệch giữa hai khung hình liên tiếp. Mô hình kết hợp kết quả của hai nhánh ở ba mức đặc trưng để nhận diện té ngã.'},
  {id:'best1',name:'6-layer TA-ResSE-(2+1)D',downloadName:'6-layer-ta-resse-2plus1d',side:96,kind:'motion',color:'#078abf',icon:'waves',reconstructed:true,summary:'Phân tích ảnh màu và chuyển động theo thời gian.',
   info:'Mô hình kết hợp ba kênh màu RGB với chênh lệch giữa hai khung hình liên tiếp. Cơ chế chú ý theo thời gian giúp mô hình tập trung vào những thời điểm quan trọng.'}
]

const $ = id => document.getElementById(id)
const player = $('player')
const idOf = () => document.querySelector('[name=model]:checked').value
const modelOf = id => models.find(m=>m.id===id)
const percent = score => (score*100).toLocaleString('vi-VN',{maximumFractionDigits:1,minimumFractionDigits:1})+'%'
const time = value => {
  const tenths = Math.round(value*10)
  return String(Math.floor(tenths/600)).padStart(2,'0')+':'+String(Math.floor(tenths/10)%60).padStart(2,'0')+','+tenths%10
}
const interval = r => time(r.start)+' – '+time(r.end)
const label = score => score >= .5 ? 'Có dấu hiệu té ngã' : 'Chưa phát hiện té ngã'
const tone = score => score >= .5 ? 'positive' : 'negative'
const formatDate = value=>new Date(value).toLocaleString('vi-VN',{dateStyle:'short',timeStyle:'short'})
const recordKey='fallscope-history-v1'
const read = key => { try{return localStorage.getItem(key)}catch{return null} }
const write = (key,value) => { try{localStorage.setItem(key,value)}catch{} }
let records = []
try {
  records = JSON.parse(read(recordKey)||'[]').filter(r=>r && modelOf(r.id) && typeof r.file==='string' &&
    Number.isFinite(r.peak.score) && Number.isFinite(r.peak.start) && Number.isFinite(r.peak.end) && Number.isFinite(r.at)).slice(0,30)
} catch { records=[] }
let current=null, task=null

function theme(isDark) {
  document.documentElement.classList.toggle('dark',isDark)
  $('theme').innerHTML=icon(isDark?'sun':'moon')
  const title=isDark?'Dùng giao diện sáng':'Dùng giao diện tối'
  $('theme').title=title
  $('theme').setAttribute('aria-label',title)
}
theme(read('fallscope-theme')==='dark')
$('theme').onclick=()=>{
  const dark = !document.documentElement.classList.contains('dark')
  theme(dark)
  write('fallscope-theme',dark?'dark':'light')
}
for (const [index,m] of models.entries()) {
  const art = '<span class="modelIcon" style="--accent:'+m.color+'">'+icon(m.icon)+'</span>'
  const tag = index===0?'<span class="badge">Mặc định</span>':''
  const spec = '20 khung hình · '+m.side+' × '+m.side+' px'
  const item=document.createElement('label')
  item.className='model'
  item.innerHTML='<input name="model" type="radio" value="'+m.id+'" '+(index?'':'checked')+'>'+
    '<span><span class="modelName">'+m.name+tag+'</span><small>'+m.summary+'</small></span>'
  $('choices').append(item)
  const row=document.createElement('article')
  row.className='row card'
  row.innerHTML=art+'<div class="explain"><h3>'+m.name+' '+tag+'</h3><small>'+spec+'</small><p>'+m.info+'</p></div><button class="secondary">Chọn mô hình</button>'
  row.querySelector('button').onclick=()=>{
    if(task) return
    item.querySelector('input').click()
    location.hash='phan-tich'
  }
  $('catalog').append(row)
}
function navigate(){
  const selected = ['mo-hinh','lich-su'].includes(location.hash.slice(1))?location.hash.slice(1):'phan-tich'
  document.querySelectorAll('.page').forEach(el=>el.hidden=el.id!==selected)
  for(const a of document.querySelectorAll('nav a')){
    if (a.hash==='#'+selected) a.setAttribute('aria-current','page')
    else a.removeAttribute('aria-current')
  }
  if(selected!=='phan-tich') player.pause()
  if(selected==='lich-su') historyList()
  window.scrollTo(0,0)
}
window.addEventListener('hashchange',navigate)
function dialog(title,html) {
  $('dialogTitle').textContent=title
  $('dialogBody').innerHTML=html
  $('modal').showModal()
}
$('close').onclick=()=>$('modal').close()
$('modal').onclick=e=>{if(e.target===$('modal')) $('modal').close()}
$('credit').onclick=()=>dialog('Nguồn video mẫu',
  '<p>Hai tình huống do tình nguyện viên diễn trong bộ dữ liệu <a class="credit" href="https://data.mendeley.com/datasets/7w7fccy7ky/5" target="_blank" rel="noopener">CAUCAFall, phiên bản 5</a> của Jose Camilo Eraso, Elena Muñoz, Mariela Muñoz và Jesus Pinto.</p>'+
  '<h3>Đoạn trích</h3><p>FallForwardS9.avi từ 0,95 đến 4,20 giây và WalkS9.avi từ 6,75 đến 10,00 giây. Cả hai được chuyển sang MP4, bỏ âm thanh và trích khung hình để xem trước.</p>'+
  '<p class="note">Giấy phép <a class="credit" href="https://creativecommons.org/licenses/by/4.0/" target="_blank" rel="noopener">CC BY 4.0</a>. Hai đoạn phim chỉ dùng để minh họa cách hoạt động.</p>')
$('help').onclick=()=>dialog('Hướng dẫn sử dụng',
  '<h3>Thử nhanh</h3><p>Trang đã chọn sẵn cảnh ngã về trước. Bấm Kiểm tra video để xem kết quả. Sau đó chọn cảnh Đi bộ và kiểm tra lần nữa để so sánh.</p>'+
  '<h3>Dùng video của bạn</h3><p>Chọn Mở video từ máy hoặc kéo tệp vào khung video. Dùng góc quay cố định, đủ sáng và nhìn rõ toàn thân. Video không được gửi lên máy chủ.</p>'+
  '<h3>Chọn mô hình</h3><p>Mỗi mô hình là một cách nhận diện chuyển động. Bạn có thể giữ nguyên lựa chọn mặc định. Lần đầu cần kết nối mạng để tải mô hình.</p>'+
  '<h3>Đọc kết quả</h3><p>Điểm từ 50% trở lên được đánh dấu để xem lại. Đoạn dài được chia thành các khoảng chồng lấn, mỗi khoảng dài khoảng 2 hoặc 3,25 giây. Chọn một khoảng để phát từ đầu đoạn đó.</p>'+
  '<h3>Giới hạn và quyền riêng tư</h3><p>Phần mềm có thể báo nhầm hoặc bỏ sót. Trang không giám sát trực tiếp hay gửi cảnh báo khẩn cấp. Chỉ tên tệp, thời gian và kết quả được lưu trong lịch sử trình duyệt.</p>'+
  '<p class="note"><a class="link" href="vendor/NOTICE.txt" target="_blank" rel="noopener">Thư viện và giấy phép</a></p>')

function progress(text,amount){
  $('status').textContent=text
  $('meter').value=amount
}
function begin(text){
  task=new AbortController()
  $('notice').hidden=true
  $('result').hidden=true
  $('progress').hidden=false
  for(const el of document.querySelectorAll('#choices input, #catalog button, #analyze, .choose, #change, #remove, #pick')) el.disabled=true
  progress(text,1)
  $('progress').scrollIntoView({block:'nearest'})
  return task
}
function end(job){
  if(job!==task) return
  task=null
  $('progress').hidden=true
  for(const el of document.querySelectorAll('#choices input, #catalog button, #analyze, .choose, #change, #remove, #pick')) el.disabled=false
}
function cancel(){
  if(task){task.abort(); end(task)}
}
$('stop').onclick=cancel
function warn(message){
  $('notice').textContent=message
  $('notice').hidden=false
  $('notice').scrollIntoView({block:'nearest'})
}
function clearVideo(){
  player.pause()
  player.removeAttribute('poster')
  player.removeAttribute('src')
  player.load()
  if(current?.url.startsWith('blob:')) URL.revokeObjectURL(current.url)
  current=null
  $('notice').hidden=$('result').hidden=$('preview').hidden=$('localInfo').hidden=true
  $('drop').hidden=false
  for(const b of document.querySelectorAll('.choose')) b.setAttribute('aria-pressed','false')
}
$('remove').onclick=()=>chooseSample($('sample'))
$('choices').onchange=()=>{ $('notice').hidden=$('result').hidden=true }
function openFile() { if(!task) $('file').click() }
$('drop').onclick=$('change').onclick=openFile
$('file').onchange=()=>{
  const file=$('file').files[0]
  $('file').value=''
  if(file) select(file)
}
function chooseSample(button){
  if(task) return
  if (current?.file===button.dataset.clip+'.mp4' && !current.url.startsWith('blob:') && !player.error){
    player.currentTime=0
    return
  }
  clearVideo()
  const stem=button.dataset.clip
  const file=stem+'.mp4'
  current={file,url:new URL('video/'+file,document.baseURI).href,duration:3.25}
  button.setAttribute('aria-pressed','true')
  $('filename').textContent=file
  $('drop').hidden=true
  $('preview').hidden=false
  player.poster='video/'+stem+'.jpg'
  player.src=current.url
  player.load()
}
for(const button of document.querySelectorAll('.choose')) button.onclick=()=>chooseSample(button)
chooseSample($('sample'))
for(const event of ['dragenter','dragover','dragleave','drop']){
  window.addEventListener(event,e=>{
    if(!e.dataTransfer.types.includes('Files'))return
    e.preventDefault()
    const area=$('inputCard')
    const active=!task && area.contains(e.target)
    area.classList.toggle('over',active && ['dragenter','dragover'].includes(event))
    if(event==='drop' && active){
      if(e.dataTransfer.files.length===1) select(e.dataTransfer.files[0])
      else warn('Hãy thả từng video một.')
    }
  })
}
async function select(file) {
  if(task) return
  if(!file.size || !(/\.(mov|mp4|mkv|webm|avi|m4v)$/i.test(file.name) || file.type.startsWith('video/')))
    return warn('Tệp không hợp lệ. Hãy chọn một tệp video có nội dung.')
  if(file.size>200*1024**2) return warn('Video quá lớn. Hãy chọn tệp tối đa 200 MB.')
  const job=begin('Đang mở video')
  let url=URL.createObjectURL(file)
  const probe=document.createElement('video')
  try {
    try{await loadVideo(probe,url,job.signal)}
    catch{
      job.signal.throwIfAborted()
      progress('Đang chuẩn bị bộ giải mã video',4)
      const decoded=await convert(file,job.signal,value=>progress('Đang chuyển đổi video trên thiết bị',Math.max(5,value)))
      URL.revokeObjectURL(url)
      url=URL.createObjectURL(decoded)
      await loadVideo(probe,url,job.signal)
    }
    if(!Number.isFinite(probe.duration) || probe.duration<.1) throw new Error("Không đọc được thời lượng hợp lệ của video.")
    if(probe.duration>180.001) throw new Error("Video quá dài. Hãy chọn video tối đa 3 phút.")
    job.signal.throwIfAborted()
    clearVideo()
    current={file:file.name,url,duration:probe.duration}
    $('drop').hidden=true
    $('preview').hidden=$('localInfo').hidden=false
    $('filename').textContent=file.name
    $('metadata').textContent=[time(probe.duration),probe.videoWidth+' × '+probe.videoHeight,(file.size/1024**2).toFixed(2)+' MB'].join(' · ')
    player.src=url
    player.load()
  } catch(e){
    URL.revokeObjectURL(url)
    if(!job.signal.aborted) warn(e.message)
  }finally{
    probe.removeAttribute('src')
    probe.load()
    end(job)
  }
}

$('analyze').onclick=async()=>{
  if(task) return
  if(!current) return openFile()
  player.pause()
  const m=modelOf(idOf()),job=begin('Đang chuẩn bị phân tích')
  try{
    const ranges=await scan(current.url,m,job.signal,progress)
    job.signal.throwIfAborted()
    const peak=ranges.reduce((prev,next)=>next.score>prev.score?next:prev)
    const answer={file:current.file,at:Date.now(),id:m.id,duration:current.duration,peak,ranges}
    records=[answer,...records].slice(0,30)
    write(recordKey,JSON.stringify(records))
    end(job)
    showResult(answer)
    if(!$('lich-su').hidden)historyList()
  }catch(e){
    if(!job.signal.aborted)warn(e.message)
  }finally{end(job)}
}

function scoreHTML(answer){
  const peak=answer.peak
  return '<div class="scoreLine '+tone(peak.score)+'"><div><h3>'+label(peak.score)+'</h3><p>'+modelOf(answer.id).name+' · '+interval(peak)+'</p></div><div><strong>'+percent(peak.score)+'</strong><p>Điểm té ngã cao nhất</p></div></div>'
}
function download(answer){
  const blob=new Blob([JSON.stringify({...answer,model:modelOf(answer.id).name,threshold:.5,detected:answer.peak.score>=.5},null,2)],{type:'application/json'})
  const a=document.createElement('a')
  a.href=URL.createObjectURL(blob)
  a.download='fallscope-'+(modelOf(answer.id).downloadName || answer.id)+'-'+answer.at+'.json'
  a.click()
  setTimeout(()=>URL.revokeObjectURL(a.href),1500)
}
function showResult(answer){
  const panel=$('result')
  const m=modelOf(answer.id)
  panel.innerHTML='<div class="cardTitle"><h2>Kết quả kiểm tra</h2><button class="link" id="download">'+icon('download')+'Tải kết quả</button></div>'+
    scoreHTML(answer)+'<p class="note">Mô hình đánh dấu các đoạn đạt từ 50% trở lên. Bấm vào mốc thời gian để xem lại.</p><div class="windows"></div>'+
    (m.reconstructed?'<p class="note">Mô hình này được dựng lại từ trọng số. Chưa xác nhận kết quả với mã huấn luyện gốc.</p>':'')
  $('download').onclick=()=>download(answer)
  for(const range of answer.ranges){
    const b=document.createElement('button')
    b.className=tone(range.score)
    b.innerHTML=icon('play')+interval(range)+' · '+percent(range.score)
    b.onclick=()=>{
      player.currentTime=range.start
      player.play().catch(()=>{})
      player.scrollIntoView({block:'center'})
    }
    panel.querySelector('.windows').append(b)
  }
  panel.hidden=false
  if(!$('phan-tich').hidden){
    panel.focus({preventScroll:true})
    panel.scrollIntoView({block:'nearest'})
  }
}
function historyList(){
  const container=$('history')
  container.replaceChildren()
  $('clear').hidden=!records.length
  if(!records.length)container.innerHTML='<div class="card empty">'+icon('clock')+'<h3>Chưa có kết quả nào</h3><a class="primary" href="#phan-tich">Phân tích video</a></div>'
  for(const r of records){
    const row=document.createElement('button')
    row.className='row historyRow'
    row.innerHTML='<div><b></b><small>'+modelOf(r.id).name+' · '+formatDate(r.at)+'</small></div><strong class="'+tone(r.peak.score)+'">'+label(r.peak.score)+' · '+percent(r.peak.score)+'</strong>'
    row.querySelector('b').textContent=r.file
    row.onclick=()=>{
      dialog('Kết quả đã lưu',scoreHTML(r)+'<p class="note"></p><button class="primary" id="save">'+icon('download')+'Tải kết quả JSON</button>')
      $('dialogBody').querySelector('.note').textContent=r.file+' · '+formatDate(r.at)
      $('save').onclick=()=>download(r)
    }
    container.append(row)
  }
}
$('clear').onclick=()=>{
  dialog('Xóa lịch sử phân tích?', '<p>Thao tác này sẽ xóa các kết quả trên trình duyệt này và không thể hoàn tác.</p><button id="confirm" class="primary">Xóa tất cả kết quả</button>')
  $('confirm').onclick=()=>{
    records=[]
    write(recordKey,'[]')
    $('modal').close()
    historyList()
  }
}
navigate()
