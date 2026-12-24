# Thử nghiệm ResNet hai nhánh gọn cho video té ngã

Cả ba cấu hình dùng 20 khung RGB 160 × 160, 5 khối residual và 30 epoch. Đã chọn **Hai nhánh** bằng validation trước khi chấm test.

## Kết quả từng cấu hình

**Hai nhánh** có 676,522 tham số. Epoch 19 đạt Macro-F1 validation 87.64%. Trên 217 clip test, accuracy đạt 92.17%, Macro-F1 đạt 90.86%, precision lớp ngã đạt 78.67%, recall đạt 98.33%. Bỏ sót 1/60 lượt ngã và báo nhầm 16/157 clip không ngã.

**Hai nhánh + TSM** có 676,522 tham số. Epoch 18 đạt Macro-F1 validation 87.27%. Trên 217 clip test, accuracy đạt 91.24%, Macro-F1 đạt 89.70%, precision lớp ngã đạt 78.08%, recall đạt 95.00%. Bỏ sót 3/60 lượt ngã và báo nhầm 16/157 clip không ngã.

**Hai nhánh + TSM + tắt RGB** có 676,522 tham số. Epoch 19 đạt Macro-F1 validation 85.89%. Trên 217 clip test, accuracy đạt 89.86%, Macro-F1 đạt 87.92%, precision lớp ngã đạt 77.14%, recall đạt 90.00%. Bỏ sót 6/60 lượt ngã và báo nhầm 16/157 clip không ngã.

## So sánh từng cặp trong phiên V13

**Hai nhánh + TSM − Hai nhánh**. Macro-F1 test giảm 1.16 điểm phần trăm. Sửa được 1 lỗi, phát sinh 3 lỗi. Chênh lệch số bỏ sót +2, báo nhầm +0. Khoảng bootstrap 95% cho chênh lệch Macro-F1 từ -2.28 đến +0.31 điểm phần trăm. Khoảng này chứa 0 nên chiều thay đổi còn chưa rõ.

**Hai nhánh + TSM + tắt RGB − Hai nhánh + TSM**. Macro-F1 test giảm 1.78 điểm phần trăm. Sửa được 3 lỗi, phát sinh 6 lỗi. Chênh lệch số bỏ sót +3, báo nhầm +0. Khoảng bootstrap 95% cho chênh lệch Macro-F1 từ -4.44 đến +0.54 điểm phần trăm. Khoảng này chứa 0 nên chiều thay đổi còn chưa rõ.

**Hai nhánh + TSM + tắt RGB − Hai nhánh**. Macro-F1 test giảm 2.94 điểm phần trăm. Sửa được 1 lỗi, phát sinh 6 lỗi. Chênh lệch số bỏ sót +5, báo nhầm +0. Khoảng bootstrap 95% cho chênh lệch Macro-F1 từ -6.06 đến +0.00 điểm phần trăm. Khoảng này chứa 0 nên chiều thay đổi còn chưa rõ.

## So với mốc RGB + Δ của V12

**Hai nhánh** so với V12_RGB_Delta sửa 17 báo nhầm, thêm 5 báo nhầm, sửa 4 ca bỏ sót và thêm 1 ca bỏ sót. Macro-F1 chênh +7.49 điểm phần trăm.

**Hai nhánh + TSM** so với V12_RGB_Delta sửa 16 báo nhầm, thêm 4 báo nhầm, sửa 4 ca bỏ sót và thêm 3 ca bỏ sót. Macro-F1 chênh +6.33 điểm phần trăm.

**Hai nhánh + TSM + tắt RGB** so với V12_RGB_Delta sửa 17 báo nhầm, thêm 5 báo nhầm, sửa 3 ca bỏ sót và thêm 5 ca bỏ sót. Macro-F1 chênh +4.55 điểm phần trăm.

**Hai nhánh** so với V12_HN sửa 5 báo nhầm, thêm 12 báo nhầm, sửa 14 ca bỏ sót và thêm 0 ca bỏ sót. Macro-F1 chênh +5.14 điểm phần trăm.

**Hai nhánh + TSM** so với V12_HN sửa 6 báo nhầm, thêm 13 báo nhầm, sửa 14 ca bỏ sót và thêm 2 ca bỏ sót. Macro-F1 chênh +3.98 điểm phần trăm.

**Hai nhánh + TSM + tắt RGB** so với V12_HN sửa 5 báo nhầm, thêm 12 báo nhầm, sửa 11 ca bỏ sót và thêm 2 ca bỏ sót. Macro-F1 chênh +2.20 điểm phần trăm.

Đạt mục tiêu giảm báo nhầm và không tăng số bỏ sót so với mốc 28 FP và 4 FN của RGB + Δ trên test.

## Cấu hình ưu tiên theo nguồn

**CAUCAFall** có 0/10 báo nhầm và 0/10 ca ngã bỏ sót.

**GMDCSA24** có 12/35 báo nhầm và 0/17 ca ngã bỏ sót.

**Le2i** có 0/36 báo nhầm và 0/12 ca ngã bỏ sót.

**MCFD** có 0/64 báo nhầm và 1/16 ca ngã bỏ sót.

**URFD** có 4/12 báo nhầm và 0/5 ca ngã bỏ sót.

## Ngưỡng phụ của cấu hình đã chọn

Ngưỡng phụ 0.56 cho 15 FP và 3 FN trên test. Bảng chính vẫn dùng ngưỡng 0,50. Việc đạt mức recall yêu cầu trên validation không bảo đảm lặp lại trên test.

Các lần thử dùng một seed và cùng tập test đã xem. Cần đánh giá trên video độc lập trước khi khái quát.