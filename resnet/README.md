# Phát hiện té ngã trong video bằng ResNet

Học máy và Ứng dụng · Chương 5 và Demo 2

## Chạy Demo 2 trên máy

Mở terminal trong thư mục chứa tệp này. Các lệnh dưới đây đã được kiểm tra với Python 3.13 trên Windows. Thư viện trong `requirements.txt` dành cho phần dự đoán.

```powershell
python -m pip install -r requirements.txt
python 02_Demo/demo.py
```

Chương trình mặc định dùng Temporal ResNet ở epoch 27, ngưỡng 0,50. Chương trình lấy 20 khung hình từ mỗi clip, đưa về kích thước 160 × 160 và dự đoán một nhãn cho cả clip.

| Clip CAUCAFall | Nhãn thật | P(ngã) khi chạy thử | Dự đoán |
|---|---|---:|---|
| S9_FallForwardS9 | Ngã | 96,99% | Ngã |
| S9_SitDownS9 | Ngồi xuống | 48,02% | Không ngã |

Để chọn mô hình khác hoặc chạy trên một video đã cắt, dùng một trong hai lệnh sau. Thay đường dẫn mẫu bằng vị trí video trên máy.

```powershell
python 02_Demo/demo.py --model MultiSE
python 02_Demo/demo.py "C:\Video\clip.mp4"
```

Thư mục `02_Demo` có sáu bộ trọng số của lần chạy V16 FULL gồm `Temporal`, `Stack`, `Dilate2`, `Pyramid`, `Multi` và `MultiSE`. Giữ thư mục `model` và hai tệp JSON cạnh `predict_v16.py`. Các mô hình có thể cho kết quả khác nhau trên cùng một clip.

## Mã nguồn cho sáu mô hình trong báo cáo

Mở các notebook trong `01_Huan_luyen`. Bảng sau đối chiếu tên trong mã với tên trong bài thuyết trình. F1 lớp ngã được tính trên 217 clip kiểm thử tại ngưỡng 0,50.

| Notebook | Mã mô hình | Mô hình | Epoch | F1 ngã |
|---|---|---|---:|---:|
| V08 | M1 | ResNet hai nhánh + TSM | 11 | 89,23% |
| V15 | Temporal | Temporal ResNet | 27 | 88,72% |
| V08 | M2 | ResNet hai nhánh + TSM + Conv1D | 25 | 87,50% |
| V16 | MultiSE | Temporal ResNet + Multi-Scale + SE | 19 | 86,61% |
| V07 | M4 | ResNet-18 tinh chỉnh | 17 | 83,61% |
| V07 | M3 | ResNet-18 học từ đầu | 8 | 79,34% |

V07 và V08 giữ kết quả chạy từ hai tệp gốc `chothmud.ipynb` và `notebookfecf17632a.ipynb`. Để dự đoán video mới bằng M1, M2, M3 hoặc M4, cần khôi phục `best.pt` từ lần chạy Kaggle tương ứng hoặc huấn luyện lại. Các trọng số này chưa có trong gói. V16 có bản đối chứng Temporal cùng epoch và cùng kết quả kiểm thử với V15.

## Huấn luyện trên Kaggle

1. Nhập một notebook từ `01_Huan_luyen` vào Kaggle và bật GPU.
2. Thêm [Fall Detection Video Clips, phiên bản 1](https://www.kaggle.com/datasets/sinhhlee/fall-detection-video-clips/versions/1). Thư mục dữ liệu cần có `clip_split_manifest.csv` và `dataset_clips`. Notebook tự tìm trong `/kaggle/input`. Có thể đặt `DATA_DIR` nếu cần.
3. Với V07, bật Internet để tải trọng số ImageNet của ResNet-18 hoặc gắn tệp `resnet18-f37072fd.pth` vào Input.
4. Đặt `QUICK = True` để thử 30 clip trong 3 epoch. Đặt `QUICK = False` để chạy đầy đủ trên 797 clip huấn luyện, 243 clip xác thực và 217 clip kiểm thử. Chạy các ô từ trên xuống.
5. Lưu các tệp `best.pt` và kết quả trong `/kaggle/working` trước khi kết thúc phiên.

## Kiểm tra số liệu

Chạy `python 03_Ket_qua/tong_hop.py` để tính lại `Ket_qua_6_mo_hinh.csv` từ số TP, FP, FN và TN trong bảng đối chiếu 30 cấu hình. Thư mục `03_Ket_qua` cũng chứa danh sách chia tập, lịch sử huấn luyện và dự đoán theo từng clip của V15 và V16. Gói chỉ kèm hai clip demo.

Thư mục `04_Thu_nghiem_bo_sung` lưu các notebook V09–V14 về ResNet-18 tự xây, sai khác khung hình, độ trễ, giảm báo nhầm và mạng hai nhánh. Phiên bản TSM đạt F1 ngã 89,23% trong bài nằm ở **V08, M1**.
