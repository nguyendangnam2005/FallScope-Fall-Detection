# Kiểm tra notebook

Chạy các lệnh từ thư mục gốc dự án. Các chương trình kiểm tra cần môi trường huấn luyện của notebook, cùng với nbformat, requests và các thư viện xử lý dữ liệu. Tệp `resnet/requirements.txt` chỉ dành cho dự đoán.

- `test_rgb.py`, `test_fall.py` và `test_v11.py` tạo các clip tổng hợp để thử quy trình V09, V10 và V11.
- `kaggle_quick_v12.py` tải tập con từ Kaggle qua mạng. Chỉ chạy khi có quyền sử dụng dữ liệu và dịch vụ hỗ trợ tải từng phần.
- Sau khi có dữ liệu mẫu, chạy một trong các chương trình `real_test12.py` đến `real_test16.py` để thử phiên bản tương ứng với chế độ QUICK. Ví dụ, chạy `python resnet/tests/real_test16.py`.

Các tệp tạm được lưu dưới `.local-tests`. Kết quả của các lần chạy trên 30 clip trước đây nằm trong [experiments/quick](../../experiments/quick).
