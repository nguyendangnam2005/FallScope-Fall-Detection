**Thiết kế.** Có 797 clip train, 243 clip validation và 217 clip test từ 5 nguồn. Mỗi mô hình huấn luyện 30 epoch với seed 42. Ngưỡng quyết định là 0.50.

**Lựa chọn bằng validation.** M4 (ResNet-18 fine-tune) ở epoch 13 có macro-F1 validation 93.04%. Trên test, mô hình dự đoán đúng 191/217 clip, accuracy 88.02%, macro-F1 85.85%, precision Fall 73.61% và recall Fall 88.33%. Có 7 lần bỏ sót và 19 lần báo nhầm.

**Khối SE (M2 − M1).** Macro-F1 thay đổi -1.02 điểm phần trăm, recall Fall thay đổi -1.67 điểm phần trăm. Mô hình sau sửa đúng 1 clip và làm sai thêm 3 clip. Chênh lệch FN là +1, FP là +1. Khoảng bootstrap theo nhóm của chênh lệch macro-F1 đi từ -1.52 đến -0.14 điểm phần trăm.

**Khởi tạo ImageNet (M4 − M3).** Macro-F1 thay đổi +0.17 điểm phần trăm, recall Fall thay đổi +8.33 điểm phần trăm. Mô hình sau sửa đúng 10 clip và làm sai thêm 11 clip. Chênh lệch FN là -5, FP là +6. Khoảng bootstrap theo nhóm của chênh lệch macro-F1 đi từ -3.20 đến +3.65 điểm phần trăm.

**Phân tích lỗi.** Với M4, mức recall Fall thấp nhất là 76.47% ở GMDCSA24 (13/17 Fall). Có 5 clip bị cả bốn mô hình phân loại sai.

**Chi phí.** M2 thêm 23,488 tham số so với M1. Trên Tesla T4, M2 có trung vị thời gian truyền thuận thấp nhất trong phép đo một clip, đạt 4.60 ms. Phép đo không gồm giải mã.
