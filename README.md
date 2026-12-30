# Youtube-Downloader

Phase 1 xây dựng phần lõi dùng chung cho CLI, GUI và Personal Media Downloader.
Bạn có thể tạo thư mục làm việc, kiểm tra môi trường và chạy bộ kiểm thử offline.
Phiên bản này chưa đăng nhập, quét URL hay tải nội dung từ YouTube.

## Chạy trên Windows

Mở PowerShell tại thư mục gốc của repository. Dự án hướng tới Python 3.14 trên Windows.
Phần lõi hiện dùng thư viện chuẩn Python 3.12 trở lên.

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m youtube_downloader init
.\.venv\Scripts\python.exe -m youtube_downloader doctor
.\.venv\Scripts\python.exe -m unittest discover -v
.\.venv\Scripts\python.exe -m pip check
```

Chạy trực tiếp từ mã nguồn không cần cài thêm thư viện hay kích hoạt môi trường ảo.
Nếu đã cài gói bằng `python -m pip install .`, bạn cũng có thể dùng lệnh
`youtube-downloader doctor` trong môi trường đã kích hoạt.

## Dữ liệu cục bộ

`init` tạo `.youtube-downloader/` trong thư mục hiện hành. Chạy lại sẽ giữ nguyên
cấu hình và dữ liệu đã có. Thư mục mặc định gồm các mục sau.

- `config.toml` lưu đường dẫn tải và mức ghi log.
- `downloads/` là nơi lưu media mặc định.
- `logs/app.log` ghi sự kiện khởi tạo. Mỗi tệp log có giới hạn 1 MiB và tối đa ba bản cũ.

Ví dụ dùng thư mục dữ liệu riêng, kể cả khi chạy từ vị trí khác.

```powershell
.\.venv\Scripts\python.exe -m youtube_downloader init --home 'D:\YouTubeData'
.\.venv\Scripts\python.exe -m youtube_downloader doctor --home 'D:\YouTubeData'
```

Để đổi thư mục tải, sửa `config.toml` rồi chạy lại `init` với cùng `--home`.
Dùng dấu nháy đơn cho đường dẫn Windows. Đường dẫn tương đối tính từ thư mục chứa cấu hình.

```toml
download_dir = 'D:\Media\YouTube'
log_level = 'INFO'
```

Các mức log hợp lệ gồm `DEBUG`, `INFO`, `WARNING`, `ERROR`, `CRITICAL`.
Không đưa cookie hoặc thông tin đăng nhập vào cấu hình hay Git.

## Đọc kết quả doctor

- `OK` cho biết mục kiểm tra đã đạt. Nếu chưa có cấu hình, lệnh dùng giá trị mặc định.
- `OPTIONAL` cho biết chưa tìm thấy module yt-dlp hoặc công cụ FFmpeg, FFprobe trên PATH.
  Các mục này chưa bắt buộc trong Phase 1.
- `FAIL` hoặc `ERROR` yêu cầu kiểm tra lại môi trường, cấu hình hoặc đường dẫn.

Mã thoát là 0 khi các kiểm tra bắt buộc đạt, 1 khi có lỗi và 2 khi sai cú pháp lệnh.
Lệnh này không kết nối mạng và không kiểm tra khả năng tải video.

Xem [kiến trúc và quy tắc nghiệp vụ](docs/architecture.md).
