import csv, hashlib, io, json, zipfile, requests, time, sys
from pathlib import Path
import pandas as pd
from urllib.parse import urlparse
from concurrent.futures import ThreadPoolExecutor
import struct,zlib
base=Path('.local-tests/qa_real_v12/input/datasets/sinhhlee/fall-detection-video-clips')
base.mkdir(parents=True,exist_ok=True)
url='https://www.kaggle.com/api/v1/datasets/download/sinhhlee/fall-detection-video-clips?datasetVersionNumber=1'
with requests.get(url,stream=True,timeout=25) as r:
    r.raise_for_status()
    assert r.headers.get('content-type')=='application/zip'
    size=int(r.headers['content-length'])
    target=r.url
assert urlparse(target).scheme=='https'
def portion(start,stop):
    assert 0<=start<=stop<size and stop-start<40*1024**2
    for i in range(3):
        try:
            with requests.get(target,headers={'Range':f'bytes={start}-{stop}'},stream=True,timeout=40) as r:
                if r.status_code!=206:
                    print('No byte range',r.status_code,flush=True)
                    raise ValueError('Range unavailable')
                assert r.headers.get('Content-Range')==f'bytes {start}-{stop}/{size}'
                data=r.content
                assert len(data)==stop-start+1
                return data
        except requests.RequestException:
            time.sleep(1+i)
    raise ValueError('No range response')
tail=portion(size-2**20,size-1)
e=tail.rfind(b'PK\x05\x06')
assert e>0
_,_,_,_,n,span,offset,_=struct.unpack('<4s4H2LH',tail[e:e+22])
print('ZIP',size,n,span,flush=True)
assert span<2**20
with zipfile.ZipFile(io.BytesIO(tail)) as z:
    pos={info.filename:(info,info.header_offset+size-len(tail)) for info in z.infolist()}
def retrieve(name):
    assert name in pos and (name=='clip_split_manifest.csv' or name.startswith('dataset_clips/') and name.endswith('.mp4'))
    path=base/name
    assert path.resolve().is_relative_to(base.resolve())
    info,start=pos[name]
    if path.exists() and zlib.crc32(path.read_bytes())==info.CRC:return 0
    assert info.file_size<40*1024**2
    raw=portion(start,min(start+info.compress_size+1023,size-1))
    assert raw[:4]==b'PK\x03\x04'
    index=30+sum(struct.unpack_from('<HH',raw,26))
    payload=raw[index:index+info.compress_size]
    binary=zlib.decompress(payload,-15) if info.compress_type==8 else payload
    assert len(binary)==info.file_size and zlib.crc32(binary)==info.CRC
    path.parent.mkdir(exist_ok=True,parents=True)
    path.write_bytes(binary)
    return len(binary)
manifest='clip_split_manifest.csv'
retrieve(manifest)
assert hashlib.sha256((base/manifest).read_bytes()).hexdigest()=='aeff9c565d6fbb363ce0fc2fcb6697bfae3f0a01f2fff7542211018cefb940c1'
df=pd.read_csv(base/manifest,encoding="utf-8-sig")
names=df.groupby(["source","label","split"]).sample(n=1,random_state=42).clip_path.tolist()
assert len(names)==30
print('MP4',len(names),sum(pos[f][0].file_size for f in names),flush=True)
with ThreadPoolExecutor(max_workers=4) as pool:
    print('Verified 30 sample clips. New bytes',sum(pool.map(retrieve,names)),flush=True)

