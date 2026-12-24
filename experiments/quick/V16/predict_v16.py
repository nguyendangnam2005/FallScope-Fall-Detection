'''Predict a trimmed clip using the weights selected by validation.'''
import argparse, json, hashlib
from pathlib import Path
import cv2, numpy as np, torch
from torch import nn
from torch.nn import functional as F
root=Path(__file__).resolve().parent
cfg=json.loads((root/"config.json").read_text(encoding="utf8"))
lock=json.loads((root/"lua_chon_validation.json").read_text(encoding="utf8"))
if lock["run_id"]!=cfg["run_id"]:
    raise ValueError("Cấu hình và trọng số thuộc hai lần chạy khác nhau.")
FRAMES,SIDE,BINS=cfg["frames"],cfg["side"],cfg["bins"]
MEAN,STD=cfg["mean"],cfg["std"]
SPECS=cfg["custom"]["architectures"]
DROPOUT=cfg["dropout"]
WIDTHS=cfg["custom"]["widths"]
DEVICE=torch.device("cuda" if torch.cuda.is_available() else "cpu")
PAD_RGB = tuple(int(round(255 * x)) for x in MEAN)

def letterbox(bgr):
    h, w = bgr.shape[:2]
    scale = SIDE / max(h, w)
    nh, nw = max(1, round(h * scale)), max(1, round(w * scale))
    interp = cv2.INTER_AREA if scale < 1 else cv2.INTER_LINEAR
    small = cv2.resize(bgr, (nw, nh), interpolation=interp)
    rgb = np.full((SIDE, SIDE, 3), PAD_RGB, dtype=np.uint8)
    top, left = (SIDE - nh) // 2, (SIDE - nw) // 2
    rgb[top:top+nh, left:left+nw] = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)
    return rgb

def sample_ids(n):
    return np.rint(np.linspace(0, n - 1, FRAMES)).astype(np.int64)

def decode_video(path):
    expected = None
    for attempt in range(2):
        cap = cv2.VideoCapture(str(path))
        try:
            if not cap.isOpened():
                raise OSError(f"Không mở được {path}")
            if expected is None:
                meta = cap.get(cv2.CAP_PROP_FRAME_COUNT)
                expected = int(meta) if np.isfinite(meta) and meta > 0 else 0
            wanted = set(sample_ids(expected)) if expected > 0 else set()
            selected, n = {}, 0
            while cap.grab():
                if n in wanted:
                    ok, frame = cap.retrieve()
                    if not ok or frame is None:
                        raise OSError(f"Lỗi khung {n} của {path}")
                    selected[n] = letterbox(frame)
                n += 1
        finally:
            cap.release()
        if n < 1:
            raise OSError(f"Không có khung hình hợp lệ trong {path}")
        if n == expected:
            return np.stack([selected[i] for i in sample_ids(n)]), n
        expected = n
    raise OSError(f"Không thể xác định ổn định số khung hình của {path}")


def motion_signals(x):
    # [B,T,3,H,W] → [B,T,6,H,W]. Không lấy khung từ clip khác.
    diff=torch.diff(x,dim=1,prepend=x[:,:1])
    return torch.cat([x-x.mean(1,keepdim=True),diff],dim=2)


class TwoStreamStem(nn.Module):
    def __init__(self):
        super().__init__()
        def branch(cin,cout):
            return nn.Sequential(nn.Conv2d(cin,cout,3,2,1,bias=False), nn.BatchNorm2d(cout), nn.ReLU())
        self.rgb=branch(3,8)
        self.motion=branch(6,16)

    def forward(self,x):
        a=self.rgb(x.flatten(0,1))
        m=self.motion(motion_signals(x).flatten(0,1))
        return torch.cat([a,m],dim=1)


class VideoBlock(nn.Module):
    def __init__(self,cin,cout,stride=1,dilation=1):
        super().__init__()
        self.branch=nn.Sequential(
            nn.Conv2d(cin,cout,3,stride,dilation,dilation=dilation,bias=False),nn.BatchNorm2d(cout),nn.ReLU(),
            nn.Conv2d(cout,cout,3,1,1,bias=False),nn.BatchNorm2d(cout))
        self.shortcut=nn.Identity() if cin==cout and stride==1 else nn.Sequential(
            nn.Conv2d(cin,cout,1,stride,bias=False),nn.BatchNorm2d(cout))
    def forward(self,x):
        return F.relu(self.shortcut(x)+self.branch(x))


class CompactBackbone(nn.Module):
    def __init__(self,key):
        super().__init__()
        self.stem=TwoStreamStem()
        spec=SPECS[key]
        cin=24
        for i,(cout,n) in enumerate(zip(WIDTHS,spec["blocks"]),start=1):
            units=[VideoBlock(cin,cout,2)]
            dilation=1
            units.extend(VideoBlock(cout,cout,dilation=dilation) for _ in range(n-1))
            setattr(self,"stage"+str(i),nn.Sequential(*units))
            cin=cout
        self.pool=nn.AdaptiveAvgPool2d(1)
        for m in self.modules():
            if isinstance(m,nn.Conv2d):
                nn.init.kaiming_normal_(m.weight,mode="fan_out",nonlinearity="relu")

    def forward(self,x):
        x=self.stage1(self.stem(x))
        return self.pool(self.stage3(self.stage2(x))).flatten(1)


class TemporalBlock(nn.Module):
    def __init__(self,dim,rates):
        super().__init__()
        self.branches=nn.ModuleList([
            nn.Conv1d(dim,dim,3,groups=dim,dilation=d,padding=d,bias=False) for d in rates])
        self.mix=nn.Sequential(nn.BatchNorm1d(dim),nn.ReLU(),nn.Conv1d(dim,dim,1,bias=False))
        nn.init.zeros_(self.mix[-1].weight)

    def forward(self,x):
        out=self.branches[0](x)
        for i in range(1,len(self.branches)):
            out=out+self.branches[i](x)
        return x+self.mix(out/len(self.branches))


class ChannelSE(nn.Module):
    def __init__(self,dim):
        super().__init__()
        self.fc=nn.Sequential(nn.Linear(dim,dim//8,bias=False),nn.ReLU(),
                              nn.Linear(dim//8,dim,bias=False))
        nn.init.zeros_(self.fc[-1].weight)
    def forward(self,x):
        gains=2*torch.sigmoid(self.fc(x.mean(dim=-1)))
        return x*gains.unsqueeze(-1)


class VideoResNet(nn.Module):
    def __init__(self,key):
        super().__init__()
        self.key=key
        self.backbone=CompactBackbone(key)
        dim=WIDTHS[-1]
        self.head=nn.Sequential(nn.Dropout(DROPOUT),nn.Linear(BINS*dim,2))
        self.temporal=nn.Sequential(nn.Conv1d(dim,dim,3,padding=1,groups=dim,bias=False),
            nn.BatchNorm1d(dim),nn.ReLU(),nn.Conv1d(dim,dim,1,bias=False))
        nn.init.zeros_(self.temporal[-1].weight)
        spec=SPECS[key]
        self.extra=nn.Sequential(*(TemporalBlock(dim,rates) for rates in spec["groups"]))
        self.se=ChannelSE(dim) if spec["se"] else None

    def aggregate(self,z):
        b,t,d=z.shape
        z=z+self.temporal(z.transpose(1,2)).transpose(1,2)
        z=self.extra(z.transpose(1,2))
        if self.se is not None:
            z=self.se(z)
        return z.transpose(1,2).reshape(b,BINS,t//BINS,d).mean(dim=2)

    def forward(self,x):
        b,t,c,h,w=x.shape
        assert (t,c,h,w)==(FRAMES,3,SIDE,SIDE)
        z=self.backbone(x).reshape(b,t,WIDTHS[-1])
        return self.head(self.aggregate(z).flatten(1))

mu = torch.tensor(MEAN, device=DEVICE).view(1, 1, 3, 1, 1)
sigma = torch.tensor(STD, device=DEVICE).view(1, 1, 3, 1, 1)

def normalize(rgb, gains=None):
    # [B,T,H,W,C] uint8 → [B,T,C,H,W] float32
    x = rgb.to(DEVICE, non_blocking=True).permute(0, 1, 4, 2, 3).float().div_(255)
    if gains is not None:
        x.mul_(gains.to(DEVICE, dtype=x.dtype, non_blocking=True).view(-1, 1, 1, 1, 1))
        x.clamp_(0, 1)
    return x.sub_(mu).div_(sigma)


@torch.no_grad()
def predict(path,standard=False,model=None):
    if model is not None and model not in SPECS:
        raise ValueError("Mã mô hình không hợp lệ")
    key=model if model is not None else (lock["preferred"] if standard else lock["precision_key"])
    file=root/"model"/key/"best.pt"
    if not file.is_file() and root.name=="bao_cao":
        file=root.parent/key/"best.pt"
    if not file.is_file():
        raise FileNotFoundError("Giải nén toàn bộ ZIP và giữ nguyên thư mục model cạnh predict_v16.py.")
    if hashlib.sha256(file.read_bytes()).hexdigest()!=lock["hashes"][key]:
        raise ValueError("Sai mã kiểm tra tệp trọng số.")
    state=torch.load(file,map_location="cpu",weights_only=True)
    if state["run_id"]!=lock["run_id"] or state["key"]!=key or state["epoch"]!=lock["epochs"][key]:
        raise ValueError("Sai checkpoint.")
    net=VideoResNet(key)
    net.load_state_dict(state["state"],strict=True)
    net.to(DEVICE).eval()
    rgb,_=decode_video(path)
    with torch.autocast(device_type=DEVICE.type,dtype=torch.float16,enabled=DEVICE.type=="cuda" and cfg["amp"]):
        prob=float(net(normalize(torch.from_numpy(rgb).unsqueeze(0))).float().softmax(1)[0,1])
    cutoff=lock["secondary"][key] if not standard and model is None else lock["threshold"]
    return dict(quick=cfg["quick"],model=cfg["models"][key],epoch=state["epoch"],p_fall=prob,
                threshold=cutoff,label=cfg["classes"][int(prob>=cutoff)])

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("clip",type=Path)
    options=parser.add_mutually_exclusive_group()
    options.add_argument("--standard",action="store_true",help="Use the validation Macro-F1 selection at 0.50")
    options.add_argument("--model",choices=list(SPECS),help="Run a specific model at 0.50")
    args=parser.parse_args()
    print(json.dumps(predict(args.clip,args.standard,args.model),ensure_ascii=False,indent=2))
