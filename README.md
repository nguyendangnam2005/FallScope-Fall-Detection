# FallScope · Phát hiện té ngã trong video

[Web FallScope](https://fallscope-vn.pages.dev/) · [Kết quả 6 mô hình](resnet/03_Ket_qua/Ket_qua_6_mo_hinh.csv)

Dự án học phần Học máy và Ứng dụng. Phần ResNet khảo sát cách kết hợp thông tin tư thế và chuyển động để phân biệt té ngã với các hoạt động thường ngày. Ứng dụng FallScope chạy bốn mô hình trên trình duyệt.

## Chạy web trên máy

Từ thư mục chứa README này, khởi động máy chủ tĩnh bằng Python 3.

```powershell
python -m http.server 5186 --bind 127.0.0.1 --directory web/fallscope/dist
```

Mở [FallScope trên máy](http://127.0.0.1:5186/) bằng Chrome hoặc Edge. Chọn video, chọn mô hình và nhấn **Kiểm tra video**. Dùng tổ hợp phím Ctrl+C trong cửa sổ lệnh để dừng máy chủ. Thư mục [web/fallscope/dist](web/fallscope/dist) chứa toàn bộ nội dung cần triển khai lên máy chủ tĩnh.

## Kết quả trên hai video mẫu

Bảng dưới ghi điểm té ngã do trình duyệt trả về. Mỗi ô dẫn tới ảnh chụp của lượt chạy tương ứng. Ngưỡng cảnh báo là 50%.

| Mô hình | Ngã về trước | Đi bộ |
| --- | ---: | ---: |
| Temporal ResNet V15 | [97,0%](demo/nga/temporal.png) | [5,3%](demo/di-bo/temporal.png) |
| ResNet N1 + TSA | [88,6%](demo/nga/n1.png) | [3,3%](demo/di-bo/n1.png) |
| PM-LadderNet (RGB + Diff) | [90,9%](demo/nga/pm-laddernet.png) | [20,0%](demo/di-bo/pm-laddernet.png) |
| 6-layer TA-ResSE-(2+1)D | [95,9%](demo/nga/best1.png) | [7,5%](demo/di-bo/best1.png) |

Các điểm trên chỉ minh họa hai video. Để xem đánh giá trên 217 clip kiểm thử, đọc [bảng đối chiếu 30 cấu hình](resnet/03_Ket_qua/00_doi_chieu_30_cau_hinh.csv). Cách lấy khung hình của trình duyệt và Python có thể làm điểm số chênh lệch. Xem [phương pháp chuyển đổi mô hình và giới hạn](web/README.md).

## Chạy demo ResNet bằng Python

Demo dùng hai clip **ngã về trước** và **ngồi xuống**. Môi trường đã kiểm tra dùng Python 3.13 trên Windows. Từ thư mục gốc, chạy lần lượt các lệnh sau.

```powershell
python -m pip install -r resnet/requirements.txt
python resnet/02_Demo/demo.py
python resnet/02_Demo/demo.py --model MultiSE
```

Xem [video minh họa](demo/temporal/Demo-Temporal-ResNet.mp4) hoặc [hướng dẫn huấn luyện và dự đoán](resnet/README.md). Thư mục demo chứa sáu bộ trọng số V16. Phiên bản Temporal trong V16 là mô hình đối chứng với V15.

## Tổ chức dự án

| Thư mục | Nội dung |
| --- | --- |
| [resnet](resnet) | Notebook, mã dự đoán, hai clip mẫu, bảng chia dữ liệu, công cụ tính chỉ số và kiểm thử |
| [web](web) | Mã giao diện, mô hình gốc, công cụ xuất ONNX, thư viện trình duyệt và hai video mẫu |
| [experiments](experiments) | Các lần huấn luyện đầy đủ, chạy thử và kết quả giai đoạn đầu |
| [demo](demo) | Ảnh và JSON của tám lượt chạy trên web, cùng video minh họa bằng Python |

## Dữ liệu và ghi công

- Bộ dữ liệu huấn luyện [Fall Detection Video Clips, phiên bản 1](https://www.kaggle.com/datasets/sinhhlee/fall-detection-video-clips/versions/1) được tải riêng. [Danh sách chia tập](resnet/03_Ket_qua/clip_split_manifest.csv) có 797 clip huấn luyện, 243 clip xác thực và 217 clip kiểm thử.
- Video minh họa sử dụng dữ liệu [CAUCAFall v5](https://data.mendeley.com/datasets/7w7fccy7ky/5) của Jose Camilo Eraso, Elena Muñoz, Mariela Muñoz và Jesus Pinto theo [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Hai clip Python lấy từ phần kiểm thử CAUCAFall của bộ dữ liệu trên. Video thuyết trình có thêm nhãn và điểm dự đoán. [Thông tin cắt và chuyển mã video web](web/fallscope/dist/video/NGUON.txt).
- Các thư viện và phông chữ đi kèm có [thông báo và giấy phép riêng](web/fallscope/dist/vendor/NOTICE.txt). Giữ các tệp này khi phân phối lại ứng dụng.
