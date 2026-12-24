## Kết quả phát hiện ngã trên 217 clip test

V13 hai nhánh từng đạt Precision 78,67%, Recall 98,33%, có 16 báo nhầm và bỏ sót 1 clip.

### Cùng ngưỡng 0,50

**Hai nhánh V13** · Epoch 19 · Precision 78.67% · Recall 98.33% · Macro-F1 90.86%. Có 16 báo nhầm và 1 bỏ sót. So với đối chứng cùng phiên, FP thay đổi +0, FN thay đổi +0.

**Hai nhánh + HN** · Epoch 19 · Precision 78.67% · Recall 98.33% · Macro-F1 90.86%. Có 16 báo nhầm và 1 bỏ sót. So với đối chứng cùng phiên, FP thay đổi +0, FN thay đổi +0.

**Hai nhánh + HN + Rank** · Epoch 19 · Precision 78.67% · Recall 98.33% · Macro-F1 90.86%. Có 16 báo nhầm và 1 bỏ sót. So với đối chứng cùng phiên, FP thay đổi +0, FN thay đổi +0.

Phương án chính chọn theo Macro-F1 validation là **Hai nhánh + HN + Rank**.

### Ưu tiên Precision

**Hai nhánh V13** ở ngưỡng 0.56 đạt Precision 88.71% và Recall 79.71% trên validation. Trên test, có 57/72 cảnh báo đúng, 15 báo nhầm, 3 bỏ sót. Precision 79.17%, Recall 95.00%, Macro-F1 90.20%.

Riêng việc đổi ngưỡng của mạng này làm FP thay đổi -1 và FN thay đổi +2 so với 0,50.

**Chưa đạt mục tiêu so với V13**. Precision thay đổi +0.50 điểm phần trăm, FP thay đổi -1, FN thay đổi +2.

Phân bố lỗi theo nguồn của phương án Precision

- CAUCAFall · 0 báo nhầm, 2 bỏ sót trên 20 clip.
- GMDCSA24 · 11 báo nhầm, 0 bỏ sót trên 52 clip.
- Le2i · 0 báo nhầm, 0 bỏ sót trên 48 clip.
- MCFD · 0 báo nhầm, 1 bỏ sót trên 80 clip.
- URFD · 4 báo nhầm, 0 bỏ sót trên 17 clip.

Các thử nghiệm dùng một seed và cùng tập test đã xem nhiều lần. Cần xác nhận trên video độc lập trước khi suy rộng.