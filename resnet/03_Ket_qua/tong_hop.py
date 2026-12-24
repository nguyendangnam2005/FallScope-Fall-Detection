"""Tính các chỉ số cho sáu mô hình ở slide 19 từ số dự đoán đúng, sai."""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MODELS = {
    ("V07", "ResNet-18 học từ đầu"): ("M3", "ResNet-18 học từ đầu"),
    ("V07", "ResNet-18 tinh chỉnh"): ("M4", "ResNet-18 tinh chỉnh"),
    ("V08", "ResNet hai nhánh + TSM"): ("M1", "ResNet hai nhánh + TSM"),
    ("V08", "ResNet hai nhánh + TSM + Conv1D"): ("M2", "ResNet hai nhánh + TSM + Conv1D"),
    ("V15", "Residual thời gian"): ("Temporal", "Temporal ResNet"),
    ("V16", "Đa tỉ lệ + SE"): ("MultiSE", "Temporal ResNet + Multi-Scale + SE"),
}


def summarize():
    rows = []
    found = set()
    with (ROOT / "00_doi_chieu_30_cau_hinh.csv").open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            version = f"V{int(row['nguon'][1:]):02d}"
            key = version, row["mo_hinh"]
            if key not in MODELS:
                continue
            model, title = MODELS[key]
            tp, fp, fn, tn = (int(row[k]) for k in ("TP", "FP", "FN", "TN"))
            if key in found or tp + fn != 60 or tn + fp != 157:
                raise ValueError(f"Kiểm tra lại dòng dữ liệu của {title}")
            found.add(key)
            f1 = 2 * tp / (2 * tp + fp + fn)
            f1_normal = 2 * tn / (2 * tn + fp + fn)
            metrics = [f1, tp / (tp + fp), tp / (tp + fn), (f1 + f1_normal) / 2]
            rows.append([version, model, title, row["epoch"],
                         *(round(m * 100, 2) for m in metrics), tp, fp, fn, tn])
    if found != MODELS.keys():
        raise ValueError("Thiếu dữ liệu cho một hoặc nhiều mô hình trong bảng đối chiếu")
    return sorted(rows, key=lambda r: r[4], reverse=True)


if __name__ == "__main__":
    rows = summarize()
    with (ROOT / "Ket_qua_6_mo_hinh.csv").open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["Notebook", "Mã", "Mô hình", "Epoch", "F1 ngã (%)", "Precision ngã (%)",
                         "Recall ngã (%)", "Macro-F1 (%)", "TP", "FP", "FN", "TN"])
        writer.writerows(rows)
    for row in rows:
        print(f"{row[2]}   {row[4]:.2f}%")
