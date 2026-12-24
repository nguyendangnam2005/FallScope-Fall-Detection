## Kết quả phát hiện ngã trên 217 clip test

Temporal V15 từng đạt Precision 80,82%, Recall 98,33%, có 14 báo nhầm và bỏ sót 1 clip.

### Cùng ngưỡng 0,50

**Temporal V15** · Epoch 27 · Precision 80.82% · Recall 98.33% · Macro-F1 91.87%. Có 14 báo nhầm và 1 bỏ sót. So với đối chứng cùng phiên, FP thay đổi +0, FN thay đổi +0.

**Hai khối liên tiếp** · Epoch 27 · Precision 78.38% · Recall 96.67% · Macro-F1 90.28%. Có 16 báo nhầm và 2 bỏ sót. So với đối chứng cùng phiên, FP thay đổi +2, FN thay đổi +1.

**Hai khối giãn** · Epoch 16 · Precision 80.00% · Recall 93.33% · Macro-F1 90.12%. Có 14 báo nhầm và 4 bỏ sót. So với đối chứng cùng phiên, FP thay đổi +0, FN thay đổi +3.

**Ba khối giãn** · Epoch 12 · Precision 76.62% · Recall 98.33% · Macro-F1 89.87%. Có 18 báo nhầm và 1 bỏ sót. So với đối chứng cùng phiên, FP thay đổi +4, FN thay đổi +0.

**Đa tỉ lệ** · Epoch 15 · Precision 76.00% · Recall 95.00% · Macro-F1 88.71%. Có 18 báo nhầm và 3 bỏ sót. So với đối chứng cùng phiên, FP thay đổi +4, FN thay đổi +2.

**Đa tỉ lệ + SE** · Epoch 19 · Precision 82.09% · Recall 91.67% · Macro-F1 90.54%. Có 12 báo nhầm và 5 bỏ sót. So với đối chứng cùng phiên, FP thay đổi -2, FN thay đổi +4.

Ở 0,50, chưa có biến thể nào đồng thời tăng Precision, giảm FP và giữ hoặc giảm FN so với đối chứng cùng phiên.

Phương án chính chọn theo Macro-F1 validation là **Đa tỉ lệ**.

### Đóng góp của từng thay đổi ở ngưỡng 0,50

Hai khối giãn − Hai khối liên tiếp · Precision +1.62 điểm phần trăm, Recall -3.33 điểm phần trăm, FP -2, FN +2.

Ba khối giãn − Hai khối giãn · Precision -3.38 điểm phần trăm, Recall +5.00 điểm phần trăm, FP +4, FN -3.

Đa tỉ lệ − Hai khối liên tiếp · Precision -2.38 điểm phần trăm, Recall -1.67 điểm phần trăm, FP +2, FN +1.

Đa tỉ lệ + SE − Đa tỉ lệ · Precision +6.09 điểm phần trăm, Recall -3.33 điểm phần trăm, FP -6, FN +2.

### Ưu tiên Precision

**Đa tỉ lệ** ở ngưỡng 0.51 đạt Precision 85.94% và Recall 79.71% trên validation. Trên test, có 57/73 cảnh báo đúng, 16 báo nhầm, 3 bỏ sót. Precision 78.08%, Recall 95.00%, Macro-F1 89.70%.

Riêng việc đổi ngưỡng của mạng này làm FP thay đổi -2 và FN thay đổi +0 so với 0,50.

**Chưa đạt mục tiêu so với Temporal V15**. Precision thay đổi -2.74 điểm phần trăm, FP thay đổi +2, FN thay đổi +2.

Phân bố lỗi theo nguồn của phương án Precision

- CAUCAFall · 1 báo nhầm, 1 bỏ sót trên 20 clip.
- GMDCSA24 · 8 báo nhầm, 1 bỏ sót trên 52 clip.
- Le2i · 0 báo nhầm, 0 bỏ sót trên 48 clip.
- MCFD · 2 báo nhầm, 1 bỏ sót trên 80 clip.
- URFD · 5 báo nhầm, 0 bỏ sót trên 17 clip.

Các thử nghiệm dùng một seed và cùng tập test đã xem nhiều lần. Cần xác nhận trên video độc lập trước khi suy rộng.