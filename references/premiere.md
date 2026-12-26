# Đưa lên Premiere

`ra_premiere` tạo `<dự án>/_talking_head/premiere/`:

| File | Là gì |
|---|---|
| `timeline.xml` | timeline đã cắt, trỏ về clip gốc, có sẵn cú phóng, cảnh, SFX |
| `chen_chu.jsx` | chèn từng cụm chữ .mogrt và chỉnh vị trí khung hình (chỉ có ở `--chu mogrt`) |
| `mogrt/` | 11 mẫu chữ, gõ sửa được trong Essential Graphics |
| `fonts/` | font cần cài trước khi mở |
| `lop/` | cảnh, lớp người đã tách, chớp sáng, SFX đã vẽ sẵn |

## Có MCP Premiere (chữ sửa được)
1. Cài font trong `fonts/`, mở lại Premiere.
2. File › Import › `timeline.xml`, mở sequence. Thêm track video cho đủ V8.
3. Chạy nội dung `chen_chu.jsx` bằng công cụ chạy ExtendScript của MCP. Phải trả về "khong loi". Thử 1 cụm trước: đặt `$.global.TU=0;$.global.DEN=1;`. Nhiều cụm thì chia lượt 15.
4. Xem vài khung ngay trong Premiere, đừng chỉ tin "khong loi".

## Không có MCP
`ra_premiere --chu lop`: chữ là video nền trong suốt, nằm sẵn trên timeline. Import XML là xong. Đổi chữ thì sửa `kich_ban.json` rồi chạy lại. DaVinci Resolve cũng nhận file XML này: File › Import › Timeline.
Khung hình có dời `x`, `y` thì `--chu lop` không dời giúp, chỉnh tay Position của clip.

## Track
V1 mặt người · V2 cảnh · V4 chữ sau đầu · V5 người đã tách · V6, V7 chữ · V8 chớp sáng · A1 thoại · A2–A4 SFX · A5 nhạc

## Bẫy đã gặp
- Thanh trượt của .mogrt chỉ nhận 0–100, vì vậy cỡ chữ dùng thang 50 = 100%.
- Vị trí .mogrt là chân dòng từ khoá, không phải tâm cụm.
- Máy khoá màn hình thì lệnh chèn đứng lại và báo hết giờ, nhưng vẫn chạy tiếp khi mở khoá. Đếm số clip trước khi gửi lại.
- Chạy lệnh ở máy khác máy dựng: thêm `--duong_dan "/đường/dẫn/dự án/trên/máy/dựng"`.
- Muốn sửa mẫu chữ: `assets/bo_chu.jsx` dựng lại cả bộ trong After Effects, đặt `OUT` và `AEP` trước khi chạy.
