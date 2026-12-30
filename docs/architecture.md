# Kiến trúc Phase 1

## Luồng xử lý

CLI gọi `Controller` và chuyển kết quả thành văn bản cùng mã thoát.
GUI và ứng dụng tổng hợp có thể gọi trực tiếp cùng API Python.
Import package không tạo tệp, mở trình duyệt hoặc cấu hình logger toàn cục.

| Thành phần | Trách nhiệm |
| --- | --- |
| `cli.py`, `__main__.py` | Đọc tham số, hiển thị kết quả và xử lý lỗi |
| `controller.py` | Cung cấp `initialize()`, `doctor()` và `plan()` |
| `config.py`, `exceptions.py` | Đọc và xác thực TOML, báo lỗi cấu hình |
| `logging_setup.py` | Quản lý vòng đời tệp log, giới hạn dung lượng |
| `diagnostics.py` | Kiểm tra Python, SQLite trong bộ nhớ và sự hiện diện của công cụ media |
| `models.py` | Mô tả loại nguồn, yêu cầu, trạng thái media và phần còn thiếu |
| `quality.py` | Chọn ứng viên theo thứ hạng chất lượng do engine cung cấp |

## Lập kế hoạch cho một Video ID

Ví dụ dưới đây mô phỏng trường hợp đã xác minh file video và còn thiếu audio.

```python
from youtube_downloader.controller import Controller
from youtube_downloader.models import Output, VideoRequest

request = VideoRequest("example", frozenset({Output.VIDEO, Output.AUDIO}), thumbnail=True)
plan = Controller.plan(request, verified=frozenset({Output.VIDEO}))
assert plan.missing == {Output.AUDIO}
assert plan.thumbnail_needed
```

- Nguồn livestream, kể cả bản phát lại, trả về `SKIPPED` và không yêu cầu thumbnail.
- `PENDING` nghĩa là còn thiếu ít nhất một loại media được yêu cầu.
- `COMPLETE` nghĩa là đủ media. Thumbnail còn thiếu vẫn có thể được bổ sung riêng.
- Trạng thái kế hoạch không tăng bộ đếm Saved. Khi có engine, chỉ ghi Saved một lần
  cho mỗi Video ID vừa hoàn thành toàn bộ media đã yêu cầu. Nếu file đã bị xóa,
  lớp lưu trữ phải loại file đó khỏi tập `verified` trước khi gọi lại `plan()`.

## Chất lượng

`select_best()` chọn ứng viên có `quality_rank` cao nhất. Chỉ khi bằng hạng mới
ưu tiên MP4, sau đó MKV, rồi giữ thứ tự nguồn với các định dạng khác.
Ví dụ, WebM hạng 3 thắng MP4 hạng 2. Không có tùy chọn ép định dạng.
Việc phân tích luồng video và audio để xác định thứ hạng thực tế thuộc về engine sau này.

## Phạm vi tiếp theo

Phase 2 sẽ bổ sung xác thực và vòng đời phiên đăng nhập. Những bước tiếp theo gồm
nhận diện nguồn Channel, Playlist và Single Video, quét Videos và Shorts, tích hợp
yt-dlp và FFmpeg, quản lý lịch sử SQLite, hàng đợi tuần tự, kiểm thử thực tế và GUI.
Các module này sẽ được thêm khi có chức năng tương ứng.
