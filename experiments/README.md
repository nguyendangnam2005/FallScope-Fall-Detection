# Các lần thực nghiệm

| Thư mục | Cách đọc |
| --- | --- |
| [full](full) | Kết quả V10–V16 trên tập kiểm thử gồm 217 clip. Mỗi phiên bản có cấu hình, số liệu, biểu đồ và trọng số. |
| [quick](quick) | Các lượt chạy thử V12–V16 trên 30 clip chia giữa ba tập. Dùng để kiểm tra chương trình. |
| [early](early) | Kết quả ResNet giai đoạn đầu, gồm các mô hình cơ sở, các lượt V01–V04 và lần xác thực riêng của V04. |
| [legacy](legacy) | Mã và trọng số CNN của các thử nghiệm trước đây. Giao diện hiện tại chỉ nạp bốn tệp trong [thư mục ONNX](../web/fallscope/dist/models). |

Với mỗi lần chạy đầy đủ, mở `00_ket_qua_test.csv` để xem kết quả theo mô hình và `lua_chon_validation.json` để xem cấu hình được chọn ở bước xác thực. Tệp `config.json` ghi thông số của phiên chạy. Giữ nguyên các tệp cùng thư mục `model` nếu chạy lại chương trình dự đoán.

Phần [huấn luyện](../resnet/01_Huan_luyen) lưu các notebook chính V07, V08, V15 và V16. Phần [thử nghiệm bổ sung](../resnet/04_Thu_nghiem_bo_sung) gồm V05, bản nguồn V08 và các notebook V09–V14. Kết quả V07 và V08 còn trong đầu ra notebook. Chưa có trọng số riêng của các cấu hình M1–M4 trong hai phiên bản này.

Các tập tin [Temporal V15](../web/Temporal_ResNet_V15) và [demo V16](../resnet/02_Demo) được giữ cùng mã chạy tương ứng để có thể sử dụng độc lập. Xem [lý do sử dụng Temporal V15](../web/Temporal_ResNet_V15/README.md) để phân biệt mô hình demo với mô hình chọn qua tập xác thực.
