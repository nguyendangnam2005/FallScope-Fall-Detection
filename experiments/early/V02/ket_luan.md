**Thiết kế.** Có 797 clip train, 243 clip validation và 217 clip test từ 5 nguồn. Mỗi mô hình huấn luyện 30 epoch với seed 42. Ngưỡng quyết định là 0.50.

**Lựa chọn bằng validation.** M4 (ResNet-18 fine-tune) ở epoch 13 có macro-F1 validation 93.04%. Trên test, mô hình dự đoán đúng 191/217 clip, accuracy 88.02%, macro-F1 85.85%, precision Fall 73.61% và recall Fall 88.33%. Có 7 lần bỏ sót và 19 lần báo nhầm.

**Khối SE (M2 − M1).** Macro-F1 thay đổi -1.61 điểm phần trăm, recall Fall thay đổi -1.67 điểm phần trăm. Mô hình sau sửa đúng 4 clip và làm sai thêm 7 clip. Chênh lệch FN là +1, FP là +2. Khoảng bootstrap theo nhóm của chênh lệch macro-F1 đi từ -3.22 đến -0.06 điểm phần trăm.

**Khởi tạo ImageNet (M4 − M3).** Macro-F1 thay đổi +0.17 điểm phần trăm, recall Fall thay đổi +8.33 điểm phần trăm. Mô hình sau sửa đúng 10 clip và làm sai thêm 11 clip. Chênh lệch FN là -5, FP là +6. Khoảng bootstrap theo nhóm của chênh lệch macro-F1 đi từ -3.20 đến +3.65 điểm phần trăm.

**M1 so với hai bản ResNet-18.** So với M3, chênh lệch macro-F1 là +6.64 điểm phần trăm, số lần bỏ sót -10 và số báo nhầm -1. So với M4, chênh lệch macro-F1 là +6.47 điểm phần trăm, số lần bỏ sót -5 và số báo nhầm -7.

**M2 so với hai bản ResNet-18.** So với M3, chênh lệch macro-F1 là +5.03 điểm phần trăm, số lần bỏ sót -9 và số báo nhầm +1. So với M4, chênh lệch macro-F1 là +4.86 điểm phần trăm, số lần bỏ sót -4 và số báo nhầm -5.

Các cặp tự xây với ResNet-18 so sánh toàn bộ kiến trúc. Chưa thể tách riêng mức đóng góp của nhánh chuyển động hoặc TSM.

**Phân tích lỗi.** Với M4, mức recall Fall thấp nhất là 76.47% ở GMDCSA24 (13/17 Fall). Có 5 clip bị tất cả mô hình đang xét phân loại sai.

**Chi phí.** M2 thêm 24,592 tham số so với M1. Trên Tesla T4, M1 có trung vị thời gian truyền thuận thấp nhất trong phép đo một clip, đạt 4.74 ms. Phép đo không gồm giải mã.

**M1 so với V1.** Macro-F1 validation thay đổi +4.68 điểm phần trăm. Trên test, macro-F1 thay đổi +19.23 điểm phần trăm, recall Fall +15.00 điểm phần trăm, số báo nhầm -30, số bỏ sót -9.

**M2 so với V1.** Macro-F1 validation thay đổi +3.54 điểm phần trăm. Trên test, macro-F1 thay đổi +18.64 điểm phần trăm, recall Fall +15.00 điểm phần trăm, số báo nhầm -29, số bỏ sót -9.

**Giới hạn.** V2 được thiết kế sau khi xem lỗi test V1. Kết quả trên cùng các clip chỉ mang tính tham khảo, cần kiểm tra thêm trên video độc lập.
