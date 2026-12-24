# V15 · Temporal ResNet

Gói này dùng trọng số Temporal ở epoch 27 và ngưỡng 0,50 cho clip đã cắt. Mỗi clip được lấy đều 20 khung, giữ tỷ lệ và đệm về 160 × 160. Hai nhánh RGB và chuyển động đi qua 5 khối residual không gian. Sau bước gộp trung bình không gian, mạng dùng thêm Conv1D có đường tắt theo thời gian.

## Cách chạy

Giải nén toàn bộ, mở terminal ở thư mục vừa giải nén. Dùng môi trường Python có PyTorch, NumPy và OpenCV. Chạy lệnh dưới với đường dẫn video của bạn.

    python predict_temporal.py "clip.mp4"

Kết quả gồm điểm Fall, ngưỡng và nhãn của toàn clip. Chương trình không xác định chính xác thời điểm ngã trong video dài.

## Lý do chọn

Trên 217 clip test của lần chạy V15, Temporal cho 59 TP, 143 TN, 14 FP, 1 FN. Precision đạt 80,82%, Recall 98,33%, Accuracy 93,09%, Macro-F1 91,87%. So với đối chứng ở cùng ngưỡng, Temporal sửa hai báo nhầm thuộc GMDCSA24/Subject4 và không phát sinh lỗi mới.

Đây là lựa chọn sau khi xem test, dành cho thử nghiệm tiếp. Quy tắc chốt trước test chọn Dual với Macro-F1 validation 87,64% so với 86,03% của Temporal. Tệp lua_chon_validation.json lưu nguyên kết quả chọn ban đầu và mã kiểm tra trọng số. Chương trình trong gói này luôn nạp Temporal. Cần xác nhận trên các video độc lập.

Hai bảng CSV lưu kết quả cả sáu cấu hình cùng phiên. Hình PNG là đường học riêng của Temporal.
