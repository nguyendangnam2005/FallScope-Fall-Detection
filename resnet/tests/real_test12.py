import os
from pathlib import Path
os.environ['MPLBACKEND']='Agg'
import nbformat, torch
torch.set_num_threads(4)
root=Path(".local-tests/qa_real_v12").resolve()
output=root/"result"
d=nbformat.read('resnet/04_Thu_nghiem_bo_sung/V12_Giam_Bao_Nham.ipynb',as_version=4)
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
    if 'architecture=audit()' in s:
        exec("""v10=Path("experiments/full/V10")
pt=v10/"model"/"RGB_Delta"/"best.pt"
assert sha256(pt)==json.loads((v10/"lua_chon_validation.json").read_text(encoding="utf-8"))["hashes"]["RGB_Delta"]
check=build_model(BASE)
check.load_state_dict(torch.load(pt,map_location="cpu",weights_only=True)["state"],strict=True)
check.eval()
archived=pd.read_csv(v10/"05a_validation_tung_clip.csv").set_index("clip_path")
probs=[]
with torch.no_grad():
    for images,_,_,_ in loader("val"):
        probs+=check(normalize(images)).softmax(1)[:,1].tolist()
previous=archived.loc[parts['val'].clip_path,"RGB_Delta_p"].to_numpy()
print("V10 CROSSCHECK: matches, max delta",sum((previous>=.5)==(np.array(probs)>=.5)),np.abs(previous-np.array(probs)).max())
del check""",g)
print('TEST END OK',g['OUT'])

