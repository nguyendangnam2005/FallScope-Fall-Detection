"""Clip preprocessing utilities: 10 FPS resampling, letterbox 96x96 padding, and caching."""

from __future__ import annotations

import math
import os
from pathlib import Path

import cv2
import numpy as np
import pandas as pd

_MORPH_KERNEL = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))


def letterbox_resize(img: np.ndarray, target_size: tuple[int, int] = (96, 96)) -> np.ndarray:
    """Resize preserving aspect ratio and pad symmetrically with 0 to target_size (W, H)."""
    target_w, target_h = target_size
    h, w = img.shape[:2]
    scale = min(target_w / w, target_h / h)
    new_w = max(1, int(round(w * scale)))
    new_h = max(1, int(round(h * scale)))
    resized = cv2.resize(img, (new_w, new_h), interpolation=cv2.INTER_AREA)
    pad_w = target_w - new_w
    pad_h = target_h - new_h
    top = pad_h // 2
    bottom = pad_h - top
    left = pad_w // 2
    right = pad_w - left
    border_val = 0 if img.ndim == 2 else (0, 0, 0)
    return cv2.copyMakeBorder(
        resized, top, bottom, left, right, cv2.BORDER_CONSTANT, value=border_val
    )


def _sample_clip_frames(
    video_path: str | Path,
    target_fps: float = 10.0,
    num_frames: int = 20,
    img_size: tuple[int, int] = (96, 96),
    to_gray: bool = False,
    crop_mode: str = "center",
    rng: np.random.Generator | None = None,
) -> np.ndarray:
    """Decode video, resample at target_fps, letterbox-resize to img_size, and crop/pad to num_frames."""
    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        raise RuntimeError(f"Cannot open video file: {video_path}")

    src_fps = float(cap.get(cv2.CAP_PROP_FPS) or 0.0)
    if not math.isfinite(src_fps) or src_fps <= 0.0:
        src_fps = 30.0

    color_code = cv2.COLOR_BGR2GRAY if to_gray else cv2.COLOR_BGR2RGB
    raw_frames: list[np.ndarray] = []
    try:
        while True:
            ok, frame_bgr = cap.read()
            if not ok or frame_bgr is None:
                break
            converted = cv2.cvtColor(frame_bgr, color_code)
            resized = letterbox_resize(converted, img_size)
            raw_frames.append(resized)
    finally:
        cap.release()

    total_frames = len(raw_frames)
    if total_frames == 0:
        raise RuntimeError(f"Video contains zero readable frames: {video_path}")

    step = src_fps / target_fps
    sampled_indices: list[int] = []
    k = 0
    while True:
        idx = int(round(k * step))
        if idx >= total_frames:
            break
        sampled_indices.append(idx)
        k += 1

    if not sampled_indices:
        sampled_indices = [0]

    sampled = [raw_frames[i] for i in sampled_indices]

    if len(sampled) > num_frames:
        if crop_mode == "random":
            generator = rng if rng is not None else np.random.default_rng()
            max_start = len(sampled) - num_frames
            start = int(generator.integers(0, max_start + 1))
        else:
            start = (len(sampled) - num_frames) // 2
        sampled = sampled[start : start + num_frames]
    elif len(sampled) < num_frames:
        pad_count = num_frames - len(sampled)
        sampled.extend([sampled[-1]] * pad_count)

    return np.stack(sampled, axis=0).astype(np.uint8)


def extract_clip_rgb_10fps(
    video_path: str | Path,
    target_fps: float = 10.0,
    num_frames: int = 20,
    img_size: tuple[int, int] = (96, 96),
    crop_mode: str = "center",
    rng: np.random.Generator | None = None,
) -> np.ndarray:
    """Return RGB clip tensor of shape (T, H, W, 3) uint8 with letterbox padding."""
    return _sample_clip_frames(
        video_path=video_path,
        target_fps=target_fps,
        num_frames=num_frames,
        img_size=img_size,
        to_gray=False,
        crop_mode=crop_mode,
        rng=rng,
    )


def extract_clip_motion_mask_10fps(
    video_path: str | Path,
    bg_path: str | Path | None = None,
    target_fps: float = 10.0,
    num_frames: int = 20,
    img_size: tuple[int, int] = (96, 96),
    diff_thresh: int = 25,
    crop_mode: str = "center",
    rng: np.random.Generator | None = None,
) -> np.ndarray:
    """Return 3-channel [Gray, Foreground Mask, Frame-Diff] tensor (T, H, W, 3) uint8."""
    gray_seq = _sample_clip_frames(
        video_path=video_path,
        target_fps=target_fps,
        num_frames=num_frames,
        img_size=img_size,
        to_gray=True,
        crop_mode=crop_mode,
        rng=rng,
    )

    bg_gray: np.ndarray | None = None
    if bg_path is not None and Path(bg_path).exists():
        bg_loaded = cv2.imread(str(bg_path), cv2.IMREAD_GRAYSCALE)
        if bg_loaded is not None:
            bg_gray = letterbox_resize(bg_loaded, img_size)

    if bg_gray is None:
        bg_gray = np.median(gray_seq, axis=0).astype(np.uint8)

    t_len, h, w = gray_seq.shape
    out = np.empty((t_len, h, w, 3), dtype=np.uint8)

    for t in range(t_len):
        gray_t = gray_seq[t]
        fg_abs = cv2.absdiff(gray_t, bg_gray)
        _, mask = cv2.threshold(fg_abs, diff_thresh, 255, cv2.THRESH_BINARY)
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, _MORPH_KERNEL)
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, _MORPH_KERNEL)

        if t == 0:
            frame_diff = np.zeros((h, w), dtype=np.uint8)
        else:
            frame_diff = cv2.absdiff(gray_t, gray_seq[t - 1])

        out[t, :, :, 0] = gray_t
        out[t, :, :, 1] = mask
        out[t, :, :, 2] = frame_diff

    return out


def extract_clip_rgb_motion_10fps(
    video_path: str | Path,
    target_fps: float = 10.0,
    num_frames: int = 20,
    img_size: tuple[int, int] = (96, 96),
    crop_mode: str = "center",
    rng: np.random.Generator | None = None,
) -> np.ndarray:
    """Return 4-channel [R, G, B, Frame-Diff] tensor (T, H, W, 4) uint8 with letterbox padding."""
    rgb_seq = _sample_clip_frames(
        video_path=video_path,
        target_fps=target_fps,
        num_frames=num_frames,
        img_size=img_size,
        to_gray=False,
        crop_mode=crop_mode,
        rng=rng,
    )
    t_len, h, w, _ = rgb_seq.shape
    out = np.empty((t_len, h, w, 4), dtype=np.uint8)
    out[:, :, :, :3] = rgb_seq

    prev_gray: np.ndarray | None = None
    for t in range(t_len):
        gray_t = cv2.cvtColor(rgb_seq[t], cv2.COLOR_RGB2GRAY)
        if prev_gray is None:
            out[t, :, :, 3] = 0
        else:
            out[t, :, :, 3] = cv2.absdiff(gray_t, prev_gray)
        prev_gray = gray_t

    return out


def _select_balanced_subset(df: pd.DataFrame, max_samples: int, seed: int = 42) -> pd.DataFrame:
    """Take a balanced subset across Fall (1) and No-Fall (0) for quick dry-runs."""
    if len(df) <= max_samples:
        return df.reset_index(drop=True)

    half = max(1, max_samples // 2)
    pos_df = df[df["label"] == 1]
    neg_df = df[df["label"] == 0]

    n_pos = min(len(pos_df), half)
    n_neg = min(len(neg_df), max_samples - n_pos)
    if n_pos + n_neg < max_samples:
        n_pos = min(len(pos_df), max_samples - n_neg)

    pos_sample = pos_df.sample(n=n_pos, random_state=seed) if n_pos > 0 else pos_df.iloc[:0]
    neg_sample = neg_df.sample(n=n_neg, random_state=seed) if n_neg > 0 else neg_df.iloc[:0]
    return pd.concat([pos_sample, neg_sample], ignore_index=True).sample(
        frac=1.0, random_state=seed
    ).reset_index(drop=True)


def load_split_clips(
    manifest_path: str | Path,
    data_root: str | Path,
    split: str,
    mode: str = "rgb",
    target_fps: float = 10.0,
    num_frames: int = 20,
    img_size: tuple[int, int] = (96, 96),
    diff_thresh: int = 25,
    cache_dir: str | Path | None = None,
    max_samples: int | None = None,
    crop_mode: str = "center",
    seed: int = 42,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Load clips ('rgb', 'motion_mask', or 'rgb_motion'), labels, and sources with .npy cache."""
    if mode not in {"rgb", "motion_mask", "rgb_motion"}:
        raise ValueError(f"Unsupported mode='{mode}'. Expected 'rgb', 'motion_mask', or 'rgb_motion'.")

    root = Path(data_root)
    df = pd.read_csv(manifest_path)
    sub_df = df[df["split"] == split].reset_index(drop=True)
    if sub_df.empty:
        raise ValueError(f"No rows found for split='{split}' in {manifest_path}")

    if max_samples is not None:
        sub_df = _select_balanced_subset(sub_df, max_samples=max_samples, seed=seed)
        cache_dir = None

    cache_tag = f"{split}_{mode}_{num_frames}x{img_size[1]}x{img_size[0]}"
    if cache_dir is not None:
        cdir = Path(cache_dir)
        x_file = cdir / f"X_{cache_tag}.npy"
        y_file = cdir / f"y_{cache_tag}.npy"
        s_file = cdir / f"sources_{cache_tag}.npy"
        if x_file.exists() and y_file.exists() and s_file.exists():
            X = np.load(x_file)
            y = np.load(y_file)
            sources = np.load(s_file, allow_pickle=False)
            return X, y, sources

    rng = np.random.default_rng(seed)
    clips: list[np.ndarray] = []
    for _, row in sub_df.iterrows():
        clip_path = root / str(row["clip_path"])
        if mode == "rgb":
            clip = extract_clip_rgb_10fps(
                clip_path,
                target_fps=target_fps,
                num_frames=num_frames,
                img_size=img_size,
                crop_mode=crop_mode,
                rng=rng,
            )
        elif mode == "motion_mask":
            bg_val = row["bg_path"] if pd.notna(row["bg_path"]) else None
            bg_path = (root / str(bg_val)) if bg_val else None
            clip = extract_clip_motion_mask_10fps(
                clip_path,
                bg_path=bg_path,
                target_fps=target_fps,
                num_frames=num_frames,
                img_size=img_size,
                diff_thresh=diff_thresh,
                crop_mode=crop_mode,
                rng=rng,
            )
        else:
            clip = extract_clip_rgb_motion_10fps(
                clip_path,
                target_fps=target_fps,
                num_frames=num_frames,
                img_size=img_size,
                crop_mode=crop_mode,
                rng=rng,
            )
        clips.append(clip)

    X = np.stack(clips, axis=0).astype(np.uint8)
    y = sub_df["label"].to_numpy(dtype=np.int32)
    sources = sub_df["source"].astype(str).to_numpy()

    if cache_dir is not None:
        cdir = Path(cache_dir)
        os.makedirs(cdir, exist_ok=True)
        np.save(cdir / f"X_{cache_tag}.npy", X)
        np.save(cdir / f"y_{cache_tag}.npy", y)
        np.save(cdir / f"sources_{cache_tag}.npy", sources)

    return X, y, sources


def load_split_rgb(
    manifest_path: str | Path,
    data_root: str | Path,
    split: str,
    target_fps: float = 10.0,
    num_frames: int = 20,
    img_size: tuple[int, int] = (96, 96),
    cache_dir: str | Path | None = None,
    max_samples: int | None = None,
    crop_mode: str = "center",
    seed: int = 42,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Backward-compatible wrapper for RGB split loading."""
    return load_split_clips(
        manifest_path=manifest_path,
        data_root=data_root,
        split=split,
        mode="rgb",
        target_fps=target_fps,
        num_frames=num_frames,
        img_size=img_size,
        cache_dir=cache_dir,
        max_samples=max_samples,
        crop_mode=crop_mode,
        seed=seed,
    )
