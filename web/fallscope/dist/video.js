export function loadVideo(video, url, signal) {
  const ready = wait(video, 'loadeddata', signal)
  video.muted = true
  video.preload = 'auto'
  video.playsInline = true
  video.src = url
  video.load()
  return ready.then(() => {
    if (!video.videoWidth || !video.videoHeight) throw new Error("Không tìm thấy hình ảnh trong video.")
  })
}

function wait(video, event, signal) {
  return new Promise((resolve, reject) => {
    signal.throwIfAborted()
    const cleanup = () => {
      clearTimeout(timer)
      video.removeEventListener(event, success)
      video.removeEventListener('error', fail)
      signal.removeEventListener('abort', fail)
    }
    const fail = () => {
      cleanup()
      reject(signal.aborted ? signal.reason : new Error("Trình duyệt không đọc được video này."))
    }
    const success = () => { cleanup(); resolve() }
    const timer = setTimeout(fail, 15000)
    video.addEventListener(event, success)
    video.addEventListener('error', fail)
    signal.addEventListener('abort', fail)
  })
}

function ask(worker, message, signal, onProgress, transfers=[]) {
  return new Promise((resolve, reject) => {
    signal.throwIfAborted()
    const cleanup = () => {
      worker.onmessage = worker.onerror = null
      signal.removeEventListener('abort', abort)
      clearTimeout(timer)
    }
    const fail = msg => { cleanup(); reject(new Error(msg)) }
    const abort = () => { cleanup(); reject(signal.reason) }
    const timer = setTimeout(() => fail("Quá thời gian xử lý. Hãy thử video ngắn hơn."), 180000)
    signal.addEventListener('abort', abort)
    worker.onerror = () => fail("Không thể khởi động bộ xử lý. Vui lòng tải lại trang.")
    worker.onmessage = ({data}) => {
      if (data.error) return fail(data.error)
      if ('progress' in data) return onProgress?.(data.progress)
      cleanup()
      resolve(data)
    }
    worker.postMessage(message, transfers)
  })
}

export async function convert(file, signal, progress) {
  const worker = new Worker('./decode.js',{type:'module'})
  try { return (await ask(worker,file,signal,progress)).file }
  finally { worker.terminate() }
}

// Adjacent windows overlap by at least 50%. Include the end, even with an uneven duration.
export function windows(duration, kind) {
  const span = kind === 'rgb' ? 3.25 : 2
  const single = kind === 'rgb' ? 3.35 : 2.05
  const steps = duration <= single ? 0 : Math.ceil((duration-span)/(span/2))
  if (!steps) return [{start:0,end:duration}]
  return Array.from({length:steps+1},(_,i)=>{
    const start = (duration-span)*i/steps
    return {start,end:Math.min(duration, start+span)}
  })
}

async function extract(video, model, range, signal, resize) {
  const frames = []
  const span = range.end - range.start
  for (let i=0; i<20; i++) {
    signal.throwIfAborted()
    // Include both ends like linspace(0, frame_count - 1, 20). Seek inside a frame.
    const halfFrame = Math.min(1/60, span/40)
    const t = model.kind==='rgb' ? halfFrame+i*(span-2*halfFrame)/19 : i/10
    const time = Math.min(range.start+t, range.end-.001)
    if (video.currentTime !== time) {
      const done = wait(video, 'seeked', signal)
      video.currentTime = time
      await done
    }
    frames.push(resize())
  }
  return frames
}

function letterbox(video, model) {
  const n = model.side
  const canvas = document.createElement("canvas")
  canvas.height = canvas.width = n
  const ctx = canvas.getContext("2d",{willReadFrequently:true, alpha:false})
  const scale = n / Math.max(video.videoWidth,video.videoHeight)
  const w = Math.max(1,Math.round(video.videoWidth*scale))
  const h = Math.max(1,Math.round(video.videoHeight*scale))
  ctx.imageSmoothingEnabled = true
  ctx.imageSmoothingQuality = "high"
  ctx.fillStyle = model.kind === 'rgb' ? "rgb(124,116,104)" : "black"
  ctx.fillRect(0,0,n,n)
  return () => {
    ctx.drawImage(video,Math.floor((n-w)/2),Math.floor((n-h)/2),w,h)
    return ctx.getImageData(0,0,n,n).data
  }
}

export async function scan(source, model, signal, progress) {
  const worker = new Worker('./infer.js',{type:'module'})
  const video = document.createElement("video")
  try {
    progress("Đang tải " + model.name,3)
    await Promise.all([ask(worker,{model},signal),loadVideo(video,source,signal)])
    const ranges = windows(video.duration,model.kind)
    const scores = [], resize = letterbox(video,model)
    for (const [i,range] of ranges.entries()) {
      const label = 'đoạn ' + (i+1) + '/' + ranges.length
      progress('Đang đọc ' + label,10+90*i/ranges.length)
      const frames = await extract(video,model,range,signal,resize)
      progress('Đang phân tích ' + label,10+90*(i+.35)/ranges.length)
      const {score} = await ask(worker,{frames},signal,null,frames.map(f=>f.buffer))
      scores.push({...range,score})
    }
    return scores
  } finally {
    video.removeAttribute('src')
    video.load()
    worker.terminate()
  }
}
