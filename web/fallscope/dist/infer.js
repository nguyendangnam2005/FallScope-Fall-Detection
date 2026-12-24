import * as ort from "./vendor/ort.wasm.bundle.min.js"

ort.env.wasm.numThreads = 1
ort.env.wasm.proxy = false
ort.env.wasm.wasmPaths = { wasm: new URL("./vendor/ort-wasm-simd-threaded.wasm", self.location.href).href }
ort.env.logLevel = "error"
let session, mode

// A 3x3 elliptical structuring element is a cross. Ignore out-of-bounds samples.
function morph(src, n, dilate) {
  const dst = new Uint8Array(src.length)
  const op = dilate ? Math.max : Math.min
  for (let p = 0; p < src.length; p++) {
    const x = p % n, y = Math.floor(p / n)
    dst[p] = op(src[p], x ? src[p-1] : src[p], x < n-1 ? src[p+1] : src[p],
      y ? src[p-n] : src[p], y < n-1 ? src[p+n] : src[p])
  }
  return dst
}

function pack(frames, n, kind) {
  const area = n*n, mask = kind === 'mask'
  const channels = kind === 'motion' ? 4 : 3
  const pixels = new Float32Array(20*area*channels)
  const gray = new Uint8Array(area*20)
  for (let i = 0; i < 20; i++) {
    const data = frames[i], start = i*area*channels
    for (let p = 0; p < area; p++) {
      const r = data[4*p], g = data[4*p+1], b = data[4*p+2]
      if (!mask) {
        pixels[start+p] = r/255
        pixels[start+area+p] = g/255
        pixels[start+2*area+p] = b/255
      }
      if (kind !== 'rgb') {
        const v = (9798*r + 19235*g + 3735*b + 16384) >> 15
        gray[i*area+p] = v
        if (mask) pixels[start+p] = v/255
        if (i) pixels[start+(channels-1)*area+p] = Math.abs(v - gray[(i-1)*area+p])/255
      }
    }
  }
  if (mask) {
    const bg = new Uint8Array(area), temp = new Uint8Array(20)
    for (let p = 0; p < area; p++) {
      for (let i = 0; i < 20; i++) temp[i] = gray[i*area+p]
      temp.sort()
      bg[p] = (temp[9]+temp[10]) >> 1
    }
    for (let i = 0; i < 20; i++) {
      let fg = new Uint8Array(area)
      for (let p = 0; p < area; p++) fg[p] = Number(Math.abs(gray[i*area+p]-bg[p]) > 25)
      for (const dilate of [false, true, true, false]) fg = morph(fg, n, dilate)
      pixels.set(fg, (i*3+1)*area)
    }
  }
  return new ort.Tensor("float32", pixels, [1, 20, channels, n, n])
}

self.onmessage = async ({data}) => {
  try {
    if (data.model) {
      mode = data.model
      const response = await fetch(new URL('./models/' + mode.id + '.onnx', self.location.href))
      if (!response.ok) throw new Error("Model HTTP " + response.status)
      session = await ort.InferenceSession.create(await response.arrayBuffer(), {
        executionProviders: ["wasm"], graphOptimizationLevel: "all"
      })
      self.postMessage({ready:true})
      return
    }
    const clip = pack(data.frames, mode.side, mode.kind)
    const result = await session.run({clip})
    const score = result.fall.data[0]
    clip.dispose()
    result.fall.dispose()
    if (!Number.isFinite(score) || score < 0 || score > 1) throw new Error("Invalid score")
    self.postMessage({score})
  } catch (e) {
    console.error(e)
    self.postMessage({error:session ? "Không thể tính điểm cho đoạn video. Hãy thử clip khác." :
      "Không tải được mô hình. Hãy kiểm tra kết nối và thử lại với trình duyệt mới nhất."})
  }
}
