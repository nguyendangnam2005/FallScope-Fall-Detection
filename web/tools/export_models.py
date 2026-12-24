"""Recreate the four ONNX files, verify each against its CPU model before writing."""
import hashlib
import io
import json
import os
import sys
import zipfile
from unittest.mock import patch
from pathlib import Path

import h5py
import numpy as np
import onnx
import onnxruntime as ort
import torch
from torch import nn
from torch.nn import functional as F

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "fallscope/dist/models"
sys.path.insert(0, str(ROOT / "Temporal_ResNet_V15"))
os.environ["CUDA_VISIBLE_DEVICES"] = "-1"
import predict_temporal as v15


def temporal():
    path = ROOT / "Temporal_ResNet_V15/model/Temporal/best.pt"
    assert hashlib.sha256(path.read_bytes()).hexdigest() == v15.lock["hashes"]["Temporal"]
    ck = torch.load(path, map_location="cpu", weights_only=True)
    assert (ck["key"], ck["epoch"], ck["run_id"]) == ("Temporal", 27, v15.lock["run_id"])
    model = v15.VideoResNet("Temporal")
    model.load_state_dict(ck["state"], strict=True)
    return model


class ClipScore(nn.Module):
    """The RGB models accept normalized 0..1 pixels in [1,T,C,H,W]."""
    def __init__(self, model):
        super().__init__()
        self.net = model
        self.register_buffer("mean", torch.tensor(v15.MEAN).reshape(1, 1, 3, 1, 1))
        self.register_buffer("std", torch.tensor(v15.STD).reshape(1, 1, 3, 1, 1))

    def forward(self, x):
        return self.net((x - self.mean) / self.std).softmax(dim=1)[:, 1]


class Residual(nn.Module):
    def __init__(self, dim, width, stride):
        super().__init__()
        self.conv1 = nn.Conv2d(dim, width, 3, stride, 1, bias=False)
        self.bn1 = nn.BatchNorm2d(width)
        self.conv2 = nn.Conv2d(width, width, 3, 1, 1, bias=False)
        self.bn2 = nn.BatchNorm2d(width)
        self.shortcut = nn.Identity() if stride == 1 else nn.Sequential(
            nn.Conv2d(dim, width, 1, stride, bias=False), nn.BatchNorm2d(width))

    def forward(self, x):
        z = F.relu(self.bn1(self.conv1(x)))
        return F.relu(self.bn2(self.conv2(z)) + self.shortcut(x))


class TSA(nn.Module):
    def __init__(self):
        super().__init__()
        self.register_buffer("positional_encoding", torch.zeros(1, 20, 64))
        self.in_proj = nn.Linear(256, 64)
        self.norm = nn.LayerNorm(64)
        self.attn = nn.MultiheadAttention(64, 4, batch_first=True)
        self.out_proj = nn.Linear(64, 256)

    def forward(self, x):
        z = self.norm(self.in_proj(x) + self.positional_encoding)
        y, _ = self.attn(z, z, z, need_weights=False)
        return x + self.out_proj(y)


class N1(nn.Module):
    """Reconstructed from the N1 state dict and embedded hyperparameters."""
    def __init__(self):
        super().__init__()
        ck = torch.load(ROOT / "Checkpoint/best.pt", weights_only=True, map_location="cpu")
        cfg = ck["config"]
        assert cfg["tsa_heads"] == 4 and cfg["T"] == 20 and cfg["segments"] == 4
        self.stem = nn.Sequential(nn.Conv2d(3, 32, 7, 2, 3, bias=False), nn.BatchNorm2d(32),
                                  nn.ReLU(), nn.MaxPool2d(3, 2, 1))
        prev = 32
        for i, width in enumerate(cfg["channels"], 1):
            layer = nn.Sequential(Residual(prev, width, 1 if i == 1 else 2), Residual(width, width, 1))
            setattr(self, f"layer{i}", layer)
            prev = width
        self.tsa = TSA()
        self.fc = nn.Linear(1024, 2)
        self.load_state_dict(ck["model"], strict=True)

    def forward(self, x):
        z = self.layer2(self.layer1(self.stem(x.flatten(0, 1))))
        z = self.layer4(self.layer3(z)).mean((-2, -1)).reshape(1, 20, 256)
        return self.fc(self.tsa(z).reshape(1, 4, 5, 256).mean(2).flatten(1))


class Factorized(nn.Module):
    def __init__(self, dim, width):
        super().__init__()
        self.spatial = nn.Sequential(nn.Conv3d(dim, width, (1, 3, 3), padding=(0, 1, 1), bias=False),
                                     nn.BatchNorm3d(width), nn.ReLU())
        self.temporal = nn.Sequential(nn.Conv3d(width, width, (3, 1, 1), padding=(1, 0, 0), bias=False),
                                      nn.BatchNorm3d(width))

    def forward(self, x):
        return self.temporal(self.spatial(x))


class SE(nn.Module):
    def __init__(self, width):
        super().__init__()
        self.fc = nn.Sequential(nn.AdaptiveAvgPool3d(1), nn.Flatten(), nn.Linear(width, width//4),
                                nn.ReLU(), nn.Linear(width//4, width), nn.Sigmoid())

    def forward(self, x):
        return x * self.fc(x)[:, :, None, None, None]


class VideoBlock(nn.Module):
    def __init__(self, dim, width, first=False):
        super().__init__()
        self.conv1 = Factorized(dim, width)
        self.conv2 = Factorized(width, width)
        self.shortcut = nn.Sequential(nn.Conv3d(dim, width, 1, bias=False), nn.BatchNorm3d(width))
        self.se = nn.Identity() if first else SE(width)
        self.pool = nn.MaxPool3d((1 if first else 2, 2, 2))

    def forward(self, x):
        z = self.conv2(F.relu(self.conv1(x)))
        return self.pool(F.relu(self.se(z) + self.shortcut(x)))


class TAResSE(nn.Module):
    """Reconstruction for the unzipped four-channel PyTorch checkpoint."""
    def __init__(self):
        super().__init__()
        self.block1 = VideoBlock(4, 16, True)
        self.block2 = VideoBlock(16, 32)
        self.block3 = VideoBlock(32, 64)
        self.temporal_pool = nn.Module()
        self.temporal_pool.attn = nn.Sequential(nn.Linear(64, 16), nn.Tanh(), nn.Linear(16, 1))
        self.head = nn.Sequential(nn.Dropout(), nn.Linear(64, 32), nn.ReLU(), nn.Linear(32, 1))
        src = ROOT / "TA_ResSE" / "best"
        if not (src / "data.pkl").is_file():
            raise FileNotFoundError(f"Missing PyTorch checkpoint in {src}")
        data = io.BytesIO()
        with zipfile.ZipFile(data, "w") as archive:
            for p in src.rglob("*"):
                if p.is_file():
                    archive.write(p, p.relative_to(src.parent))
        data.seek(0)
        self.load_state_dict(torch.load(data, weights_only=True, map_location="cpu"), strict=True)

    def forward(self, x):
        z = self.block3(self.block2(self.block1(x.transpose(1, 2))))
        z = z.mean((-2, -1)).transpose(1, 2)
        a = self.temporal_pool.attn(z).softmax(1)
        return self.head((z * a).sum(1)).sigmoid().flatten()


class KerasGraph(nn.Module):
    """Translate only the Keras operations present in the supplied Keras graph to NCTHW."""
    def __init__(self, path):
        super().__init__()
        with zipfile.ZipFile(path) as archive:
            config = json.loads(archive.read("config.json"))["config"]
            weights_h5 = io.BytesIO(archive.read("model.weights.h5"))
        self.graph = config["layers"]
        if config["name"] != "PMLadderNet_RGB_Diff" or self.graph[0]["config"]["batch_shape"][1:] != [20, 96, 96, 4]:
            raise ValueError("Expected PM-LadderNet RGB + Diff with four input channels")
        with h5py.File(weights_h5, "r") as f:
            params = {group["vars"].attrs["name"]: [torch.tensor(v[()]) for v in group["vars"].values()]
                      for group in f["layers"].values()}
        self.ops = nn.ModuleDict()
        for layer in self.graph:
            name, kind, c = layer["name"], layer["class_name"], layer["config"]
            weights = params.get(name, [])
            if kind == "Conv3D":
                kernel = weights[0].permute(4, 3, 0, 1, 2).contiguous()
                assert len(weights) == 1 and c["padding"] == "same"
                stride = tuple(c["strides"])
                offset = stride == (1, 2, 2)
                dilation = tuple(c["dilation_rate"])
                pad = 0 if offset else tuple(d*(k//2) for k,d in zip(c["kernel_size"], dilation))
                conv = nn.Conv3d(kernel.shape[1], kernel.shape[0], kernel.shape[2:], stride, pad,
                                 dilation=dilation, bias=False)
                conv.weight.data.copy_(kernel)
                # TF SAME on even sizes and stride 2 pads the right and bottom only.
                self.ops[name] = nn.Sequential(nn.ConstantPad3d((0, 1, 0, 1, 0, 0), 0), conv) if offset else conv
            elif kind == "BatchNormalization":
                bn = nn.BatchNorm3d(len(weights[0]), eps=c["epsilon"])
                for target, value in zip((bn.weight, bn.bias, bn.running_mean, bn.running_var), weights, strict=True):
                    target.data.copy_(value)
                self.ops[name] = bn
            elif kind == "Dense":
                fc = nn.Linear(*weights[0].shape)
                fc.weight.data.copy_(weights[0].T)
                fc.bias.data.copy_(weights[1])
                self.ops[name] = nn.Sequential(fc, {"relu": nn.ReLU(), "sigmoid": nn.Sigmoid()}[c["activation"]])
            elif kind == "MaxPooling3D":
                self.ops[name] = nn.MaxPool3d(c["pool_size"], c["strides"])
            elif kind in {"Dropout", "ReLU"}:
                self.ops[name] = nn.Identity() if kind == "Dropout" else nn.ReLU()
            elif weights:
                raise ValueError(name)

    def forward(self, x):
        tensors = {"clip_input": x.transpose(1, 2)}
        for layer in self.graph[1:]:
            name, kind = layer["name"], layer["class_name"]
            args = layer["inbound_nodes"][0]["args"]
            refs = args[0] if isinstance(args[0], list) else [args[0]]
            values = [tensors[ref["config"]["keras_history"][0]] for ref in refs]
            a = values[0]
            if name in self.ops:
                out = self.ops[name](a)
            elif kind == "GetItem":
                s = args[1][-1]["config"]
                out = a[:, s["start"]:s["stop"]]
            elif kind == "Reshape":
                out = a[:, :, None, None, None]
            elif kind == "GlobalAveragePooling3D":
                out = a.mean((2, 3, 4))
            elif kind == "GlobalMaxPooling3D":
                out = a.amax((2, 3, 4))
            elif kind == "Concatenate":
                out = torch.cat(values, dim=1)
            elif kind == "Add":
                out = a + values[1]
            elif kind == "Multiply":
                out = a * values[1]
            else:
                raise ValueError(kind)
            tensors[name] = out
        return tensors["head_output"].flatten()


def onnx_motion_signals(x):
    # torch.diff has no legacy ONNX symbolic. Use the same first-frame padding.
    diff = x - torch.cat((x[:, :1], x[:, :-1]), dim=1)
    return torch.cat((x - x.mean(1, keepdim=True), diff), dim=2)


def export(key, model, channels, side):
    path = OUTPUT / (key + ".onnx")
    x = torch.rand((1, 20, channels, side, side))
    model.eval()
    buf = io.BytesIO()
    with torch.no_grad():
        ref = model(x).numpy()
        with patch.object(v15, "motion_signals", onnx_motion_signals):
            torch.onnx.export(model, (x,), buf, opset_version=17, dynamo=False,
                              input_names=["clip"], output_names=["fall"], do_constant_folding=True)
    blob = buf.getvalue()
    onnx.checker.check_model(onnx.load_model_from_string(blob))
    session = ort.InferenceSession(blob, providers=["CPUExecutionProvider"])
    actual = session.run(None, {"clip": x.numpy()})[0]
    np.testing.assert_allclose(actual, ref, atol=2e-5)
    path.write_bytes(blob)
    print(key, len(blob), "reference", ref, "onnx", actual, flush=True)


if __name__ == "__main__":
    OUTPUT.mkdir(exist_ok=True, parents=True)
    torch.manual_seed(5)
    torch.set_num_threads(3)
    torch.backends.mha.set_fastpath_enabled(False)
    models = {
        "temporal": (lambda: ClipScore(temporal()), 3, 160),
        "n1": (lambda: ClipScore(N1()), 3, 160),
        "best1": (TAResSE, 4, 96),
        "pm-laddernet": (lambda: KerasGraph(ROOT / "best_pm_laddernet_rgb_diff.keras"), 4, 96),
    }
    for name in sys.argv[1:] or models:
        make, n, side = models[name]
        export(name, make(), n, side)
