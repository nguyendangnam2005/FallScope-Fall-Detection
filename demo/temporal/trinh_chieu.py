from pathlib import Path
import json,subprocess
base=Path(__file__).resolve().parent
data=json.loads((base/'ketqua.json').read_text(encoding='utf8'))
def num(n):return f'{n:.3f}'.replace('.',',')
navy="0x173653"
slate="0x435D74"
soft="0xDAE4EC"
off="0xF4F7FA"
white="white"
def make(index,r):
    fall=r['case']=='TP'
    co='0xA32C26' if fall else '0x006854'
    label='Ngã' if fall else 'Không ngã'
    action='Ngã về phía trước' if fall else 'Ngồi xuống ghế'
    assert fall==(r['p_fall']>=0.50)
    layers=['scale=960:640:flags=lanczos','setsar=1','tpad=stop_mode=clone:stop_duration=3.75','pad=1440:810:40:130:color='+off]
    def cond(when):return '' if not when else ":enable='"+when+"(t,3.25)'"
    def draw(x,y,ww,hh,col,when=None):
        layers.append(f"drawbox=x={x}:y={y}:w={ww}:h={hh}:color={col}:t=fill"+cond(when))
    def text(x,y,s,sz,b=False,col=navy,when=None):
        font='seguisb' if b else 'segoeui'
        layers.append(f"drawtext=fontfile='C\\:/Windows/Fonts/{font}.ttf':text='{s}':fontcolor={col}:fontsize={sz}:x={x}:y={y}:text_shaping=1"+cond(when))
    draw(0,0,1440,94,navy)
    text(40,24,'Temporal ResNet',38,True,white)
    draw(375,25,2,44,'0x87A1B6')
    text(408,30,'Phân loại té ngã theo clip',30,False,white)
    text(1160,32,'CAUCAFall   /   S9',27,True,white)
    text(1040,145,f'TÌNH HUỐNG  {index} / 2',22,True,slate)
    text(1040,201,action,38,True)
    draw(1040,276,355,2,soft)
    text(1040,326,'Đầu vào',25,False,slate,'lt')
    text(1040,375,'20 khung hình',37,True,navy,'lt')
    text(1040,441,'160 × 160 pixel',29,False,navy,'lt')
    text(1040,579,'Thời lượng clip',25,False,slate,'lt')
    text(1040,626,'3,25 giây',37,True,navy,'lt')
    text(1040,326,'Điểm ngã của cả clip',25,False,slate,'gte')
    text(1040,375,num(r['p_fall']),62,True,co,'gte')
    draw(1040,485,356,16,soft,'gte')
    draw(1040,485,round(356*r['p_fall']),16,co,'gte')
    draw(1216,475,4,36,navy,'gte')
    text(1040,525,'0',20,False,slate,'gte')
    text(1145,525,'Ngưỡng 0,50',22,False,slate,'gte')
    text(1385,525,'1',20,False,slate,'gte')
    draw(1040,591,355,2,soft,'gte')
    text(1040,626,'Dự đoán',25,False,slate,'gte')
    text(1192,621,label,32,True,co,'gte')
    text(1040,705,'Nhãn thật',25,False,slate,'gte')
    text(1192,700,label,32,True,navy,'gte')
    dest=base/f'clip{index}.mp4'
    subprocess.run(['ffmpeg','-loglevel','error','-y','-i',str(base.parents[1]/r['file']),'-vf',','.join(layers),'-an','-c:v','libx264','-preset','fast','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart',str(dest)],check=True)
for i,r in enumerate(data.values(),1):make(i,r)
(base/'files.txt').write_text("file 'clip1.mp4'\nfile 'clip2.mp4'\n",encoding='ascii')
subprocess.run(['ffmpeg','-loglevel','error','-y','-f','concat','-safe','0','-i',str(base/'files.txt'),'-c','copy','-movflags','+faststart',str(base/'demo2.mp4')],check=True)
for t in [1,4,9,12]:
    subprocess.run(['ffmpeg','-loglevel','error','-y','-ss',str(t),'-i',str(base/'demo2.mp4'),'-vf','scale=880:-1','-frames:v','1',str(base/f'video_{t}.png')],check=True)

