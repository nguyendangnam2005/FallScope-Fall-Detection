import os
from pathlib import Path
os.environ['MPLBACKEND']='Agg'
import nbformat, torch
torch.set_num_threads(4)
root=Path(".local-tests/qa_real_v12").resolve()
output=root/"result16"
d=nbformat.read('resnet/01_Huan_luyen/V16_Temporal_ResNet_MultiScale_SE.ipynb',as_version=4)
nbformat.validate(d)
g={}
for i,c in enumerate(d.cells):
    if c.cell_type!='code':continue
    print('CELL',i,c.source[:53],flush=True)
    s=c.source.replace('QUICK = False','QUICK = True').replace('/kaggle/input',(root/'input').as_posix()).replace('/kaggle/working',output.as_posix()).replace('Path(tempfile.gettempdir())','Path('+repr(root.as_posix())+')')
    exec(compile(s,f'cell {i}','exec'),g)
    if 'selection,val =' in s:
        try:g['loader']('test')
        except RuntimeError:print('LOCK CHECK OK')
        else:raise AssertionError('unlocked too early')

print("TEST END",g["OUT"])
code=g['inference_code']
q={'__name__':'check','__file__':str(g["REPORT"]/'predict_v16.py')}
exec(code,q)
y=q["predict"](g['ROOT']/g['val'].iloc[0].clip_path)
print('DEMO',y)
assert abs(y['p_fall']-float(g['demo'].set_index('model').loc[y['model'],'p_fall']))<.0001
print("END TO END OK")

for std in [False,True]:
    y=q["predict"](g['ROOT']/g['val'].iloc[0].clip_path,std)
    assert abs(y['p_fall']-float(g['demo'].set_index('model').loc[y['model'],'p_fall']))<.0001
    print('PREDICT OK',std,y)

for k in g['NAMES']:
    print('verify',k)
    y=q['predict'](g['ROOT']/g['val'].iloc[0].clip_path,model=k)
    assert abs(y['p_fall']-float(g['demo'].set_index('model').loc[y['model'],'p_fall']))<.0001
    print("EXPORT VERIFIED",k)

