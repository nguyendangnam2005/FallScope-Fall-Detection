"""Local only. Check inference and original TensorFlow/Keras and PyTorch results on test clips."""
import os
import sys
from pathlib import Path
import numpy as np
import onnxruntime as ort
import torch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "Temporal_ResNet_V15"))
os.environ["CUDA_VISIBLE_DEVICES"] = "-1"
os.environ["TF_CPP_MIN_LOG_LEVEL"] = "2"
import preprocessing as prep
import predict_temporal as v15
from export_models import TAResSE


def run():
    torch.set_num_threads(3)
    opts = ort.SessionOptions()
    opts.intra_op_num_threads = 3
    sessions = {p.stem: ort.InferenceSession(p.read_bytes(), opts, providers=["CPUExecutionProvider"])
                for p in (ROOT / "fallscope/dist/models").glob("*.onnx")}
    assert set(sessions) == {"temporal", "n1", "pm-laddernet", "best1"}
    ta_resse = TAResSE().eval()
    # Supply a directory of MP4s to check additional clips.
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "fallscope/dist/video"
    clips = sorted(folder.rglob("*.mp4"))
    if not clips:
        raise FileNotFoundError("Missing local test clips")
    import keras
    model = keras.models.load_model(ROOT / "best_pm_laddernet_rgb_diff.keras", compile=False, safe_mode=True)
    max_error = 0.0
    for path in clips:
        rgb = v15.decode_video(str(path))[0]
        motion = prep.extract_clip_rgb_motion_10fps(path)
        inputs = {"temporal": rgb, "n1": rgb, "pm-laddernet": motion, "best1": motion}
        out = {}
        for name, x in inputs.items():
            tensor = np.ascontiguousarray(x.transpose(0, 3, 1, 2)[None].astype(np.float32) / 255)
            score = float(sessions[name].run(None, {"clip": tensor})[0].item())
            assert 0 <= score <= 1
            if name == "best1":
                with torch.inference_mode():
                    expected = ta_resse(torch.from_numpy(tensor)).item()
                np.testing.assert_allclose(score, expected, atol=2e-5)
            out[name] = score
        np.testing.assert_allclose(out["temporal"], v15.predict(str(path))["p_fall"], atol=3e-5)
        ref = model(motion[None].astype(np.float32) / 255, training=False).numpy().item()
        max_error = max(max_error, abs(out["pm-laddernet"] - ref))
        np.testing.assert_allclose(out["pm-laddernet"], ref, atol=5e-5)
        print(path.parent.name, path.name, {k: round(v, 4) for k,v in out.items()}, flush=True)
    print("PM-LadderNet: max absolute Keras/ONNX difference", max_error, "over", len(clips), "clips")


if __name__ == "__main__":
    run()
