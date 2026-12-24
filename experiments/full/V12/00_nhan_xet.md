# Thử nghiệm ResNet gọn cho video té ngã

Cả ba cấu hình dùng 20 khung RGB 160 × 160, 5 khối residual và 30 epoch. Đã chọn **RGB + Δ** bằng validation trước khi chấm test.

## Kết quả từng cấu hình

**RGB + Δ** có 676,738 tham số. Epoch 25 đạt Macro-F1 validation 83.36%. Trên 217 clip test, accuracy đạt 85.25%, Macro-F1 đạt 83.37%, precision lớp ngã đạt 66.67%, recall đạt 93.33%. Bỏ sót 4/60 lượt ngã và báo nhầm 28/157 clip không ngã.

**Trừ ảnh TB + Δ** có 676,738 tham số. Epoch 29 đạt Macro-F1 validation 81.71%. Trên 217 clip test, accuracy đạt 87.56%, Macro-F1 đạt 84.20%, precision lớp ngã đạt 78.95%, recall đạt 75.00%. Bỏ sót 15/60 lượt ngã và báo nhầm 12/157 clip không ngã.

**Trừ ảnh TB + Δ + HN** có 676,738 tham số. Epoch 30 đạt Macro-F1 validation 82.15%. Trên 217 clip test, accuracy đạt 88.94%, Macro-F1 đạt 85.72%, precision lớp ngã đạt 83.33%, recall đạt 75.00%. Bỏ sót 15/60 lượt ngã và báo nhầm 9/157 clip không ngã.

## So sánh từng cặp trong phiên V12

**Trừ ảnh TB + Δ − RGB + Δ**. Macro-F1 test tăng 0.83 điểm phần trăm. Sửa được 26 lỗi, phát sinh 21 lỗi. Chênh lệch số bỏ sót +11, báo nhầm -16. Khoảng bootstrap 95% cho chênh lệch Macro-F1 từ -1.93 đến +3.38 điểm phần trăm. Khoảng này chứa 0 nên chiều thay đổi còn chưa rõ.

**Trừ ảnh TB + Δ + HN − Trừ ảnh TB + Δ**. Macro-F1 test tăng 1.52 điểm phần trăm. Sửa được 3 lỗi, phát sinh 0 lỗi. Chênh lệch số bỏ sót +0, báo nhầm -3. Khoảng bootstrap 95% cho chênh lệch Macro-F1 từ +1.35 đến +1.77 điểm phần trăm. Khoảng này nằm về một phía của 0 trong phép lấy mẫu lại theo nhóm.

**Trừ ảnh TB + Δ + HN − RGB + Δ**. Macro-F1 test tăng 2.35 điểm phần trăm. Sửa được 28 lỗi, phát sinh 20 lỗi. Chênh lệch số bỏ sót +11, báo nhầm -19. Khoảng bootstrap 95% cho chênh lệch Macro-F1 từ -0.39 đến +5.00 điểm phần trăm. Khoảng này chứa 0 nên chiều thay đổi còn chưa rõ.

## Mục tiêu giảm báo nhầm

**Trừ ảnh TB + Δ**. So với mốc cùng phiên, số báo nhầm chênh -16 và số bỏ sót chênh +11. Chưa đồng thời giảm FP và giữ FN không tăng.

**Trừ ảnh TB + Δ + HN**. So với mốc cùng phiên, số báo nhầm chênh -19 và số bỏ sót chênh +11. Chưa đồng thời giảm FP và giữ FN không tăng.

### GMDCSA24

**RGB + Δ**. Validation báo nhầm 7/46, bỏ sót 5/21. Test báo nhầm 26/35, bỏ sót 3/17.

**Trừ ảnh TB + Δ**. Validation báo nhầm 3/46, bỏ sót 6/21. Test báo nhầm 4/35, bỏ sót 7/17.

**Trừ ảnh TB + Δ + HN**. Validation báo nhầm 2/46, bỏ sót 6/21. Test báo nhầm 1/35, bỏ sót 7/17.

### MCFD

**RGB + Δ**. Validation báo nhầm 2/64, bỏ sót 12/32. Test báo nhầm 0/64, bỏ sót 1/16.

**Trừ ảnh TB + Δ**. Validation báo nhầm 0/64, bỏ sót 11/32. Test báo nhầm 3/64, bỏ sót 2/16.

**Trừ ảnh TB + Δ + HN**. Validation báo nhầm 0/64, bỏ sót 11/32. Test báo nhầm 3/64, bỏ sót 2/16.

## So với ResNet RGB + Δ của V10 trên 217 clip

**RGB + Δ** sửa 0 báo nhầm, thêm 0 báo nhầm, sửa 0 bỏ sót và thêm 0 bỏ sót. Macro-F1 chênh +0.00 điểm phần trăm.

**Trừ ảnh TB + Δ** sửa 25 báo nhầm, thêm 9 báo nhầm, sửa 1 bỏ sót và thêm 12 bỏ sót. Macro-F1 chênh +0.83 điểm phần trăm.

**Trừ ảnh TB + Δ + HN** sửa 27 báo nhầm, thêm 8 báo nhầm, sửa 1 bỏ sót và thêm 12 bỏ sót. Macro-F1 chênh +2.35 điểm phần trăm.

V12 được đề xuất sau khi đã xem test V10. Dữ liệu cùng một seed và một nhóm test GMDCSA24 chưa đủ để kết luận cho mọi người hoặc mọi bối cảnh. Cần đánh giá trên tập độc lập mới.