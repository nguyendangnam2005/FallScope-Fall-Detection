"""Chạy Temporal ResNet trên hai clip của Demo 2 hoặc clip do người dùng chọn."""
import argparse
from pathlib import Path

from predict_v16 import SPECS, predict


CLIPS = Path(__file__).resolve().parent / "clip"
MAU = [
    CLIPS / "CAUCAFall_test_S9_FallForwardS9_clip1.mp4",
    CLIPS / "CAUCAFall_test_S9_SitDownS9_clip1.mp4",
]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("clip", type=Path, nargs="*", help="Đường dẫn đến video đã cắt")
    parser.add_argument("--model", choices=list(SPECS), default="Temporal")
    args = parser.parse_args()
    for path in args.clip or MAU:
        if not path.is_file():
            parser.error(f"Không tìm thấy {path}")
        result = predict(path, model=args.model)
        label = "Ngã" if result["label"] == "Fall" else "Không ngã"
        print(f"{path.name} | {args.model} | epoch {result['epoch']} | "
              f"P(ngã) = {result['p_fall']:.2%} | ngưỡng {result['threshold']:.2f} | {label}")


if __name__ == "__main__":
    main()
