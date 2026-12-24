## Kết quả phát hiện ngã trên 217 clip test

V13 hai nhánh từng đạt Precision 78,67%, Recall 98,33%, có 16 báo nhầm và bỏ sót 1 clip.

### Cùng ngưỡng 0,50

**Đối chứng 5 khối** · Epoch 19 · Precision 78.67% · Recall 98.33% · Macro-F1 90.86%. Có 16 báo nhầm và 1 bỏ sót. So với đối chứng cùng phiên, FP thay đổi +0, FN thay đổi +0.

**Gọn 3 khối** · Epoch 8 · Precision 65.00% · Recall 86.67% · Macro-F1 81.02%. Có 28 báo nhầm và 8 bỏ sót. So với đối chứng cùng phiên, FP thay đổi +12, FN thay đổi +7.

**Sâu 7 khối** · Epoch 19 · Precision 81.16% · Recall 93.33% · Macro-F1 90.62%. Có 13 báo nhầm và 4 bỏ sót. So với đối chứng cùng phiên, FP thay đổi -3, FN thay đổi +3.

**Tích chập giãn** · Epoch 20 · Precision 74.03% · Recall 95.00% · Macro-F1 87.73%. Có 20 báo nhầm và 3 bỏ sót. So với đối chứng cùng phiên, FP thay đổi +4, FN thay đổi +2.

**Residual thời gian** · Epoch 27 · Precision 80.82% · Recall 98.33% · Macro-F1 91.87%. Có 14 báo nhầm và 1 bỏ sót. So với đối chứng cùng phiên, FP thay đổi -2, FN thay đổi +0.

**Gộp có chú ý** · Epoch 26 · Precision 74.36% · Recall 96.67% · Macro-F1 88.31%. Có 20 báo nhầm và 2 bỏ sót. So với đối chứng cùng phiên, FP thay đổi +4, FN thay đổi +1.

Ở 0,50, các cấu hình tăng Precision, giảm FP và không tăng FN so với đối chứng cùng phiên gồm Residual thời gian.

Phương án chính chọn theo Macro-F1 validation là **Đối chứng 5 khối**.

### Ưu tiên Precision

**Đối chứng 5 khối** ở ngưỡng 0.56 đạt Precision 88.71% và Recall 79.71% trên validation. Trên test, có 57/72 cảnh báo đúng, 15 báo nhầm, 3 bỏ sót. Precision 79.17%, Recall 95.00%, Macro-F1 90.20%.

Riêng việc đổi ngưỡng của mạng này làm FP thay đổi -1 và FN thay đổi +2 so với 0,50.

**Chưa đạt mục tiêu so với V13**. Precision thay đổi +0.50 điểm phần trăm, FP thay đổi -1, FN thay đổi +2.

Phân bố lỗi theo nguồn của phương án Precision

- CAUCAFall · 0 báo nhầm, 2 bỏ sót trên 20 clip.
- GMDCSA24 · 11 báo nhầm, 0 bỏ sót trên 52 clip.
- Le2i · 0 báo nhầm, 0 bỏ sót trên 48 clip.
- MCFD · 0 báo nhầm, 1 bỏ sót trên 80 clip.
- URFD · 4 báo nhầm, 0 bỏ sót trên 17 clip.

Các thử nghiệm dùng một seed và cùng tập test đã xem nhiều lần. Cần xác nhận trên video độc lập trước khi suy rộng.