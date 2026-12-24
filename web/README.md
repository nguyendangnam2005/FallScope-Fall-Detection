# FallScope

Địa chỉ công khai [FallScope](https://fallscope-vn.pages.dev/). Bản tĩnh trong kho nằm ở [fallscope/dist](fallscope/dist).

Mở trang và bấm **Kiểm tra video**. Video đầu tiên ghi cảnh ngã về trước. Tiếp theo, chọn **Đi bộ** và kiểm tra lại. Các tệp MP4 đã tải có trong `fallscope/dist/video`. Cả hai clip dài 3,25 giây. Mỗi clip được chấm từ nội dung video, không dùng tên tệp để suy ra kết quả.

Trang web tĩnh nằm tại `fallscope/dist`. Đây là thư mục duy nhất cần phục vụ qua HTTP hoặc HTTPS. Mô hình, bộ giải mã, phông chữ và video minh họa đều được đóng gói cùng trang. Không cần chạy Python hoặc mua máy chủ GPU để người dùng truy cập bản đã xuất bản.

## Chạy thử từ thư mục web

```powershell
python -m http.server 5186 --bind 127.0.0.1 --directory fallscope/dist
```

Mở http://127.0.0.1:5186/ trong Chrome hoặc Edge. Mở index.html bằng file:// sẽ ngăn trình duyệt tải các mô-đun và worker. Khi chuyển sang nơi lưu trữ khác, chỉ đưa nội dung của `dist` lên web và bảo đảm máy chủ phục vụ tệp .js, .wasm, .onnx và .gzdata.

## Bốn mô hình

| Tệp ONNX | Nguồn | Đầu vào và cách chuyển đổi |
| --- | --- | --- |
| temporal | Temporal_ResNet_V15/model/Temporal/best.pt | RGB 160 px. Giữ nguyên kiến trúc của predict_temporal.py và kiểm tra SHA-256 của bản epoch 27. |
| n1 | Checkpoint/best.pt | RGB 160 px. Dựng lại ResNet N1 từ tham số và cấu hình trong checkpoint, gồm 4 đoạn và 4 đầu attention. |
| best1 | TA_ResSE/best | 6-layer TA-ResSE-(2+1)D, 113.850 tham số. Đọc 20 khung 96 × 96 với ba kênh RGB và chênh lệch ảnh xám tuyệt đối. |
| pm-laddernet | best_pm_laddernet_rgb_diff.keras | PM-LadderNet (RGB + Diff), 114.177 tham số. Hai nhánh xử lý tư thế và chuyển động, kết hợp đặc trưng ở ba mức. |

Để xuất lại riêng mô hình TA-ResSE, chạy `python tools/export_models.py best1` từ thư mục web. Trình xuất đọc `TA_ResSE/best/data.pkl` và các tensor trong `data/`, kiểm tra khớp toàn bộ trọng số rồi tạo `dist/models/best1.onnx` trong dự án FallScope. Bộ trọng số này không kèm ngưỡng riêng nên web giữ ngưỡng 0,50.

Các tệp ONNX được công khai. Checkpoint, sổ tay, báo cáo và tệp video riêng trên máy nằm ngoài thư mục xuất bản. Hai đoạn phim và ảnh xem trước được trích từ [CAUCAFall phiên bản 5](https://data.mendeley.com/datasets/7w7fccy7ky/5) của Jose Camilo Eraso, Elena Muñoz, Mariela Muñoz và Jesus Pinto theo [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Xem `fallscope/dist/video/NGUON.txt` để biết các thay đổi. Hai đoạn này là ví dụ minh họa từ cùng nguồn dữ liệu nghiên cứu, không phải phép đo khả năng tổng quát trên dữ liệu mới.

V15 có Macro-F1 kiểm thử cao nhất trong các bản ResNet đầy đủ có trọng số trong thư mục báo cáo. Tài liệu trong `Temporal_ResNet_V15` ghi rõ đây là lựa chọn sau khi xem kết quả kiểm thử. Quy tắc validation ban đầu chọn Dual. Cấu hình V8 TSM đạt điểm cao hơn trong bảng đối chiếu nhưng thiếu trọng số tương ứng. Xem thêm Temporal_ResNet_V15/README.md.

Hai mô hình n1 và best1 không kèm mã forward. Trọng số được nạp khớp chặt chẽ nhưng thứ tự chuẩn hóa, kích hoạt, phép cộng phần dư, gộp đặc trưng hoặc cách lấy khung hình có thể khác mã huấn luyện. PM-LadderNet dùng 20 khung hình 96 × 96. Bốn kênh gồm RGB và chênh lệch tuyệt đối của hai ảnh xám liên tiếp. Kênh chênh lệch ở khung đầu tiên bằng 0. Điểm ảnh được chia cho 255. Chạy `python tools/export_models.py pm-laddernet` từ thư mục web để xuất riêng mô hình này. Tệp `tools/check_models.py` so sánh điểm ONNX với điểm Keras gốc trên các video mẫu hoặc thư mục MP4 do người dùng chỉ định.

## Giới hạn và kiểm tra

- Video tối đa 200 MB, 180 giây. Tùy thiết bị, một số codec cần thêm bộ nhớ và thời gian chuyển mã. Nên dùng MP4 H.264 hoặc WebM.
- Mỗi mô hình đọc 20 khung. Mô hình RGB dùng khoảng 3,25 giây, nhóm 96 px dùng khoảng 2 giây với bước 0,1 giây. Video dài dùng các đoạn chồng lấn. Điểm toàn video là giá trị lớn nhất trên các đoạn, ngưỡng 0,50. Đây là cách áp dụng trên web, chưa được đánh giá như một bộ phát hiện sự kiện cho video dài.
- Điểm có thể khác Python do trình duyệt lấy mẫu theo thời gian, đổi không gian màu, chuyển mã và nội suy. Mốc thời gian chỉ ra đoạn cần kiểm tra. Chưa thể xác định đúng thời điểm hay vị trí của người ngã.
- Trang xử lý ở phía người dùng. Lịch sử lưu tối đa 30 bản ghi gồm tên tệp, thời gian, mô hình, các đoạn và điểm trong localStorage. Người dùng có thể xóa lịch sử. Không dùng kết quả AI làm căn cứ duy nhất để quyết định có sự cố.

## Công cụ phát triển

Chạy các lệnh từ thư mục `web`. Các bước này chỉ dùng để kiểm thử hoặc tạo lại mô hình. Bản web trong `fallscope/dist` đã có sẵn các tệp ONNX.

- Cài thư viện bằng `python -m pip install -r tools/requirements.txt`. Môi trường kiểm tra dùng Python 3.13.
- Chạy `python tools/check_models.py` để chấm hai video mẫu trên CPU bằng bốn mô hình ONNX. Chương trình so sánh Temporal và TA-ResSE với PyTorch, PM-LadderNet với Keras. Với N1, chương trình chỉ kiểm tra khoảng giá trị đầu ra. Có thể truyền thêm đường dẫn một thư mục chứa các clip MP4.
- Chạy `python tools/export_models.py` nếu cần xuất lại toàn bộ mô hình. Lệnh này ghi đè các tệp ONNX tương ứng trong `fallscope/dist/models`.
- Để kiểm tra trình duyệt, cài Node.js và Chrome, chạy `npm ci --prefix .qa`, khởi động máy chủ ở cổng 5186 và chạy `node .qa/test.cjs samples` trong cửa sổ khác. Chế độ `all` kiểm tra thêm bố cục, tải tệp, lịch sử và video từ thư mục demo Python.
- Hai lệnh `node .qa/sample.cjs` và `node .qa/walk.cjs` mở bản web trên máy và chụp kết quả từng mô hình. Ảnh được lưu trong `.qa`. Các ảnh dùng cho báo cáo nằm ở [demo](../demo).

Xem [ghi chú về thư viện](fallscope/dist/vendor/NOTICE.txt) và [nguồn video](fallscope/dist/video/NGUON.txt).
