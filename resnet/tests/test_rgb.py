from pathlib import Path
import os, sys, json
os.environ['MPLBACKEND']='Agg'
import numpy as np, cv2, pandas as pd, torch, nbformat
torch.set_num_threads(4)
root=Path(".local-tests/qa_rgb").resolve()
root.mkdir(exist_ok=True,parents=True)
data=root/"input"/"datasets"/"sinhhlee"/"fall-detection-video-clips"
output=root/"result"
rows=[]
for split,counts,vids in zip(['train','val','test'],[(488,309),(174,69),(157,60)],[(250,160),(88,36),(82,33)]):
    for y,n in enumerate(counts):
        folder=Path("dataset_clips")/split/("fall" if y else "nofall")
        (data/folder).mkdir(exist_ok=True,parents=True)
        for j in range(n):
            k=j%vids[y]
            src=['CAUCAFall','GMDCSA24','Le2i','MCFD','URFD'][k%5]
            start=(j//vids[y])*20
            rows.append(dict(clip_path=(folder/f'{j}.mp4').as_posix(),split=split,label=y,source=src,
                         video_id=f'{split}{y}p{k}_v',start_frame=start,end_frame=start+19,fps=10,width=80,height=48,duration_sec=2.))
df=pd.DataFrame(rows)
df.to_csv(data/'clip_split_manifest.csv',index=False)
quick=df.groupby(['source','label','split']).sample(n=1,random_state=42)
for i,row in enumerate(quick.itertuples()):
    target=data/row.clip_path
    if target.exists(): continue
    v=cv2.VideoWriter(str(target),cv2.VideoWriter_fourcc(*'mp4v'),10.,(80,48))
    assert v.isOpened()
    for t in range(20):
        frame=np.full((48,80,3),10+i*2,dtype=np.uint8)
        cv2.circle(frame,(18+i,10+t*row.label),6,(80,190,100),-1)
        v.write(frame)
    v.release()
d=nbformat.read('resnet/04_Thu_nghiem_bo_sung/V09_ResNet18_RGB_Tu_Xay.ipynb',as_version=4)
nbformat.validate(d)
g={}
for i,c in enumerate(d.cells):
    if c.cell_type!='code':continue
    print('CELL',i,c.source[:40],flush=True)
    s=c.source.replace('QUICK = False','QUICK = True').replace('/kaggle/input',(root/'input').as_posix()).replace('/kaggle/working',output.as_posix()).replace('Path(tempfile.gettempdir())',repr(root.as_posix())+' if False else Path('+repr(root.as_posix())+')')
    exec(compile(s,f'cell {i}','exec'),g)
    if 'selection,val =' in s:
        try:g['loader']('test')
        except RuntimeError:print('LOCK CHECK OK')
        else:raise AssertionError('unlocked too early')
    if 'def make_summary(' in s:
        exec("""old=QUICK
old_results=RESULT.copy()
old_fig=show_figure
old_save=save_table
show_figure=lambda fig,name: plt.close(fig)
save_table=lambda *args: None
QUICK=False
EPOCHS=30
config['manifest_sha256']=V1_SHA256
RESULT.loc[KEY,['TN','FP','FN','TP','n','macro_f1']]=[157,0,0,60,217,1.]
overview=compare_history()
assert len(overview)==5
assert 'TSM' in make_summary()
print('FULL BRANCH UNIT TEST OK')
QUICK=old
EPOCHS=3
config['manifest_sha256']=sha256(manifest)
RESULT=old_results
overview=None
show_figure=old_fig
save_table=old_save""",g)
print('END OK',g['OUT'])

