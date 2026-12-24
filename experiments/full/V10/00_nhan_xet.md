# Thử nghiệm ResNet gọn cho video té ngã

Cả ba cấu hình dùng 20 khung RGB 160 × 160, 5 khối residual và 30 epoch. Đã chọn **ResNet gọn RGB + Δ + SE** bằng validation trước khi chấm test.

## Kết quả từng cấu hình

**ResNet gọn RGB** có 676,738 tham số. Epoch 29 đạt Macro-F1 validation 68.89%. Trên 217 clip test, accuracy đạt 74.65%, Macro-F1 đạt 72.56%, precision lớp ngã đạt 52.58%, recall đạt 85.00%. Bỏ sót 9/60 lượt ngã và báo nhầm 46/157 clip không ngã.

**ResNet gọn RGB + Δ** có 676,738 tham số. Epoch 25 đạt Macro-F1 validation 83.36%. Trên 217 clip test, accuracy đạt 85.25%, Macro-F1 đạt 83.37%, precision lớp ngã đạt 66.67%, recall đạt 93.33%. Bỏ sót 4/60 lượt ngã và báo nhầm 28/157 clip không ngã.

**ResNet gọn RGB + Δ + SE** có 683,850 tham số. Epoch 29 đạt Macro-F1 validation 83.64%. Trên 217 clip test, accuracy đạt 83.41%, Macro-F1 đạt 81.77%, precision lớp ngã đạt 63.04%, recall đạt 96.67%. Bỏ sót 2/60 lượt ngã và báo nhầm 34/157 clip không ngã.

## Hai thay đổi được đo riêng

**ResNet gọn RGB + Δ − ResNet gọn RGB**. Macro-F1 test tăng 10.82 điểm phần trăm. Sửa được 30 lỗi, phát sinh 7 lỗi. Chênh lệch số bỏ sót -5, báo nhầm -18. Khoảng bootstrap 95% cho chênh lệch Macro-F1 từ +8.00 đến +14.25 điểm phần trăm. Khoảng này nằm về một phía của 0 trong phép lấy mẫu lại theo nhóm.

**ResNet gọn RGB + Δ + SE − ResNet gọn RGB + Δ**. Macro-F1 test giảm 1.60 điểm phần trăm. Sửa được 2 lỗi, phát sinh 6 lỗi. Chênh lệch số bỏ sót -2, báo nhầm +6. Khoảng bootstrap 95% cho chênh lệch Macro-F1 từ -2.12 đến -1.09 điểm phần trăm. Khoảng này nằm về một phía của 0 trong phép lấy mẫu lại theo nhóm.

Trên validation của MCFD, bản được chọn bỏ sót 12/32 clip ngã và báo nhầm 3/64 clip không ngã.

## Đối chiếu với hai bản ResNet-18

So với ResNet-18 học từ đầu trong phiên V7, ResNet gọn RGB + Δ + SE chênh -3.90 điểm phần trăm Macro-F1 test.

So với ResNet-18 tinh chỉnh trong phiên V7, ResNet gọn RGB + Δ + SE chênh -6.82 điểm phần trăm Macro-F1 test.

Kết quả chỉ phản ánh một seed và các clip đã cắt. Nhiều clip có chung nguồn. So sánh SE áp dụng khi đã có Δ. Cần kiểm tra thêm trên video độc lập trước khi kết luận về khả năng tổng quát.