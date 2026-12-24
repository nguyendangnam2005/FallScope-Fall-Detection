// Decode unsupported formats in an isolated, disposable worker. No video leaves the device.
import createFFmpegCore from "./vendor/ffmpeg-core.js"

self.onmessage = async ({data: file}) => {
  let stage = 'fetch'
  try {
    const response = await fetch(new URL("./vendor/ffmpeg.wasm.gzdata", self.location.href))
    if (!response.ok) throw new Error("Codec HTTP " + response.status)
    stage = 'body'
    const bytesIn = await response.arrayBuffer()
    stage = 'inflate ' + bytesIn.byteLength
    const inflated = new Blob([bytesIn]).stream().pipeThrough(new DecompressionStream("gzip"))
    const wasmBinary = new Uint8Array(await new Response(inflated).arrayBuffer())
    stage = 'init ' + wasmBinary.byteLength
    const ff = await createFFmpegCore({wasmBinary})
    stage = 'input'
    const bytes = new Uint8Array(await file.arrayBuffer())
    ff.FS.writeFile("source", bytes, {canOwn:true})
    const input = ["-protocol_whitelist","file","-i","source"]
    ff.setTimeout(150000)
    ff.setProgress(({progress}) => self.postMessage({progress:Math.min(99, Math.round(progress*100))}))
    stage = 'ffmpeg'
    const result = ff.exec("-v","error",...input, "-t","181","-map","0:v:0","-an","-sn","-dn",
      "-vf","scale=w='min(960,iw)':h='min(720,ih)':force_original_aspect_ratio=decrease:force_divisible_by=2",
      "-c:v","libx264","-threads","1","-preset","ultrafast","-crf","18","-pix_fmt","yuv420p","output.mp4")
    if (result !== 0) throw new Error("transcode " + result)
    const out = ff.FS.readFile("output.mp4")
    self.postMessage({file:new Blob([out],{type:'video/mp4'})})
  } catch (e) {
    console.error(stage, String(e), e.stack || '')
    self.postMessage({error:"Không đọc được video này. Hãy thử tệp MP4 mã hóa H.264 hoặc WebM."})
  }
}
