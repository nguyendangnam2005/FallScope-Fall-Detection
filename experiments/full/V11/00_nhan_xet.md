# Thử nghiệm ResNet gọn cho video té ngã

Cả ba cấu hình dùng 20 khung RGB 160 × 160, 5 khối residual và 30 epoch. Đã chọn **ResNet Δ1** bằng validation trước khi chấm test.

## Kết quả từng cấu hình

**ResNet RGB** có 676,090 tham số. Epoch 18 đạt Macro-F1 validation 82.92%. Trên 217 clip test, accuracy đạt 82.49%, Macro-F1 đạt 79.97%, precision lớp ngã đạt 63.75%, recall đạt 85.00%. Bỏ sót 9/60 lượt ngã và báo nhầm 29/157 clip không ngã.

**ResNet Δ1** có 676,090 tham số. Epoch 25 đạt Macro-F1 validation 86.07%. Trên 217 clip test, accuracy đạt 80.18%, Macro-F1 đạt 77.24%, precision lớp ngã đạt 60.76%, recall đạt 80.00%. Bỏ sót 12/60 lượt ngã và báo nhầm 31/157 clip không ngã.

**ResNet Δ1 + Δ4** có 676,090 tham số. Epoch 16 đạt Macro-F1 validation 84.85%. Trên 217 clip test, accuracy đạt 79.72%, Macro-F1 đạt 76.97%, precision lớp ngã đạt 59.76%, recall đạt 81.67%. Bỏ sót 11/60 lượt ngã và báo nhầm 33/157 clip không ngã.

## So sánh theo cặp trên test

**ResNet Δ1 − ResNet RGB**. Macro-F1 test giảm 2.72 điểm phần trăm. Sửa được 7 lỗi, phát sinh 12 lỗi. Chênh lệch số bỏ sót +3, báo nhầm +2. Khoảng bootstrap 95% cho chênh lệch Macro-F1 từ -6.57 đến +0.32 điểm phần trăm. Khoảng này chứa 0 nên chiều thay đổi còn chưa rõ.

**ResNet Δ1 + Δ4 − ResNet Δ1**. Macro-F1 test giảm 0.27 điểm phần trăm. Sửa được 10 lỗi, phát sinh 11 lỗi. Chênh lệch số bỏ sót -1, báo nhầm +2. Khoảng bootstrap 95% cho chênh lệch Macro-F1 từ -3.85 đến +3.12 điểm phần trăm. Khoảng này chứa 0 nên chiều thay đổi còn chưa rõ.

**ResNet Δ1 + Δ4 − ResNet RGB**. Macro-F1 test giảm 2.99 điểm phần trăm. Sửa được 8 lỗi, phát sinh 14 lỗi. Chênh lệch số bỏ sót +2, báo nhầm +4. Khoảng bootstrap 95% cho chênh lệch Macro-F1 từ -5.91 đến -0.23 điểm phần trăm. Khoảng này nằm về một phía của 0 trong phép lấy mẫu lại theo nhóm.

Trên validation của MCFD, bản được chọn bỏ sót 13/32 clip ngã và báo nhầm 2/64 clip không ngã.

## Độ nhạy với việc đảo thứ tự trong mỗi đoạn 5 khung trên validation

**ResNet RGB** có mức thay đổi tuyệt đối trung bình của xác suất ngã là 0.000 điểm phần trăm và đổi nhãn 0/243 clip.

**ResNet Δ1** có mức thay đổi tuyệt đối trung bình của xác suất ngã là 3.718 điểm phần trăm và đổi nhãn 8/243 clip.

**ResNet Δ1 + Δ4** có mức thay đổi tuyệt đối trung bình của xác suất ngã là 4.879 điểm phần trăm và đổi nhãn 8/243 clip.

## Theo dõi các lỗi đã thấy trong phiên trước

**ResNet RGB** bỏ sót 10/32 clip ngã MCFD, báo nhầm 12/46 clip không ngã GMDCSA24 và 2/8 clip không ngã URFD trên validation.

**ResNet Δ1** bỏ sót 13/32 clip ngã MCFD, báo nhầm 4/46 clip không ngã GMDCSA24 và 1/8 clip không ngã URFD trên validation.

**ResNet Δ1 + Δ4** bỏ sót 12/32 clip ngã MCFD, báo nhầm 6/46 clip không ngã GMDCSA24 và 1/8 clip không ngã URFD trên validation.

## Đối chiếu với hai bản ResNet-18

So với ResNet-18 học từ đầu trong phiên V7, ResNet Δ1 chênh -8.43 điểm phần trăm Macro-F1 test.

So với ResNet-18 tinh chỉnh trong phiên V7, ResNet Δ1 chênh -11.35 điểm phần trăm Macro-F1 test.

Kết quả chỉ phản ánh một seed và các clip đã cắt. Nhiều clip có chung nguồn. Độ nhạy với thứ tự khung chỉ là tín hiệu chẩn đoán. Cần kiểm tra thêm trên video độc lập trước khi kết luận về khả năng tổng quát.