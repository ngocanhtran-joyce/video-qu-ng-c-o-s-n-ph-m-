---
name: cong-cu-video
description: Xử lý nhanh một video có sẵn, không cần project — xem/tóm tắt video dài, cắt khoảng lặng, cắt nhiều clip ngắn, chuyển ngang sang dọc 9:16, làm phụ đề tiếng Việt, ghép clip cân âm lượng, thêm nhạc nền tự nhỏ khi có người nói, xuất bản đăng Reels/TikTok kèm ảnh bìa và hook. Dùng khi chủ kênh đưa một video và nhờ một trong các việc này. Dựng video quảng cáo từ script + voice thì dùng dung-video.
---

# Công cụ video lẻ

Phiên mới: `bash setup.sh`. Lệnh: `python3 pipeline/cong_cu.py <lệnh> ...` (thêm `-h` để xem tuỳ chọn). Kết quả ở `work/cong-cu/<tên video>/`; file gốc luôn giữ nguyên.

**Lấy video:** file đính kèm trong chat, hoặc link Drive → `bash pipeline/drive_fetch.sh <file_id> work/cong-cu/nguon/<tên>`. Chưa có file thì hỏi, đừng đoán.
**Giao:** gửi file kết quả trong chat. Video dài / 4K: chạy nền, báo trước là đang chạy.
Video trên 1080p tự hạ về 1080 ở `lang`, `cat`, `gan`; cần giữ nguyên thì thêm `--giu-co`.

| Việc | Lệnh | Sau đó |
|---|---|---|
| 1. Xem nhanh | `xem V` (mỗi 3s một khung; video > 20 phút dùng `--moi 5` trở lên) | Read **hết** các ảnh lưới, đọc cả chữ trên hình. Có người nói thì chạy thêm `phude V` để lấy lời. Tóm tắt theo đoạn kèm mốc, đánh dấu ⭐ đoạn nên cắt clip và nói vì sao |
| 2. Cắt lặng | `lang V` | Gửi danh sách đoạn đã cắt. Cắt lẹm lời: `--nguong` thấp hơn (vd −50); còn sót lặng do ồn: cao hơn (vd −35) |
| 3. Cắt clip | `cat V 00:15-00:52 02:10-02:58` | Lệnh tự dời điểm đầu nếu bị đen và in `!` — báo lại chủ kênh mọi dòng `!` |
| 4. Dọc 9:16 | `doc V --thu 10` | **Dừng, gửi bản thử.** Chủ kênh đồng ý mới chạy `doc V` |
| 5. Phụ đề | `phude V --goi-y "tên sản phẩm, thương hiệu"` | Tự sửa lỗi nghe nhầm rõ ràng, gửi `.srt` kèm danh sách chỗ nghi ngờ, **dừng chờ chủ kênh sửa**. Hỏi luôn kiểu chữ. Xong mới `gan V FILE.srt --kieu ...` (`--thu 8` để xem thử) |
| 6. Ghép | `ghep A B C` | Khung theo clip đầu; `--khung doc` / `ngang` để ép khung |
| 7. Nhạc | `nhac V NHAC` | Nhạc còn to: `--nho 14`; muốn rõ hơn: `--nho 7`; bỏ intro: `--tu <giây>`. Chọn nhạc theo mục Âm thanh trong `style/edit-style.md` |
| 8. Bản đăng | `xuat V` | Read ảnh `*-chon-bia.jpg`, gửi kèm 3 câu hook ngắn đúng nội dung video (không bịa công dụng, giá, số liệu). Chọn xong: `bia <bản đăng> <giây>` |

**Làm nhiều việc một lượt**, đi theo thứ tự: lang → cat → ghep → doc → phude/gan → nhac → xuat. Phụ đề làm sau khi cắt (mốc giờ sẽ đổi) và sau khi chuyển dọc (cỡ chữ theo khung).

**Kiểu phụ đề** (`vang`, `trang`, `cong-trinh`, `vlog`): xem bảng trong `style/edit-style.md`. Chủ kênh chọn theo tone từng video. Font có đủ dấu: Be Vietnam Pro, Oswald, Patrick Hand.

**Kiểm tra trước khi gửi:** xem 2–3 khung của kết quả (không che mặt người hay tên sản phẩm, đủ dấu), âm lượng ≈ −14 LUFS với bản đăng.
