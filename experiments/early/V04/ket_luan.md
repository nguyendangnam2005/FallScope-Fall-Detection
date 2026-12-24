**Thiết kế.** Có 797 clip train, 243 clip validation và 217 clip test từ 5 nguồn. Mỗi mô hình huấn luyện 30 epoch với seed 42. Ngưỡng quyết định là 0.50.

**Lựa chọn bằng validation.** M4 (ResNet-18 fine-tune) ở epoch 13 có macro-F1 validation 93.04%. Trên test, mô hình dự đoán đúng 191/217 clip, accuracy 88.02%, macro-F1 85.85%, precision Fall 73.61% và recall Fall 88.33%. Có 7 lần bỏ sót và 19 lần báo nhầm.

M2 V4 so với M1 V4 trên validation có chênh lệch macro-F1 -0.58 điểm phần trăm, số bỏ sót +1, số báo nhầm +0.

M2 V4 so với M2 V3 trên validation có chênh lệch macro-F1 +0.59 điểm phần trăm, số bỏ sót -1, số báo nhầm +0.

**ResNet + SE (clip) + Temporal Attention (M2 − M1).** Macro-F1 thay đổi -1.77 điểm phần trăm, recall Fall thay đổi -5.00 điểm phần trăm. Mô hình sau sửa đúng 3 clip và làm sai thêm 6 clip. Chênh lệch FN là +3, FP là +0. Khoảng bootstrap theo nhóm của chênh lệch macro-F1 đi từ -3.32 đến -0.20 điểm phần trăm.

**Khởi tạo ImageNet (M4 − M3).** Macro-F1 thay đổi +0.17 điểm phần trăm, recall Fall thay đổi +8.33 điểm phần trăm. Mô hình sau sửa đúng 10 clip và làm sai thêm 11 clip. Chênh lệch FN là -5, FP là +6. Khoảng bootstrap theo nhóm của chênh lệch macro-F1 đi từ -3.20 đến +3.65 điểm phần trăm.

**M1 so với hai bản ResNet-18.** So với M3, chênh lệch macro-F1 là +6.64 điểm phần trăm, số lần bỏ sót -10 và số báo nhầm -1. So với M4, chênh lệch macro-F1 là +6.47 điểm phần trăm, số lần bỏ sót -5 và số báo nhầm -7.

**M2 so với hai bản ResNet-18.** So với M3, chênh lệch macro-F1 là +4.86 điểm phần trăm, số lần bỏ sót -7 và số báo nhầm -1. So với M4, chênh lệch macro-F1 là +4.69 điểm phần trăm, số lần bỏ sót -2 và số báo nhầm -7.

Các cặp tự xây với ResNet-18 so sánh toàn bộ kiến trúc. Chưa thể tách riêng mức đóng góp của nhánh chuyển động hoặc TSM.

**Phân tích lỗi.** Với M4, mức recall Fall thấp nhất là 76.47% ở GMDCSA24 (13/17 Fall). Có 6 clip bị tất cả mô hình đang xét phân loại sai.

**Chi phí.** M2 thêm 23,992 tham số so với M1. Trên Tesla T4, M1 có trung vị thời gian truyền thuận thấp nhất trong phép đo một clip, đạt 4.64 ms. Phép đo không gồm giải mã.

**M1 so với V3.** Macro-F1 validation thay đổi +0.00 điểm phần trăm. Trên test, macro-F1 thay đổi +0.00 điểm phần trăm, recall Fall +0.00 điểm phần trăm, số báo nhầm +0, số bỏ sót +0.

**M2 so với V3.** Macro-F1 validation thay đổi +0.59 điểm phần trăm. Trên test, macro-F1 thay đổi +1.92 điểm phần trăm, recall Fall -1.67 điểm phần trăm, số báo nhầm -5, số bỏ sót +1.

**Giới hạn.** Đã xem test ở V1, V2 và V3 trước khi đề xuất V4. Kết quả trên cùng các clip chỉ mang tính tham khảo, cần kiểm tra thêm trên video độc lập.
