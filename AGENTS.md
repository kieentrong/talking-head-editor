# AGENTS.md

Hướng dẫn cho người và AI sửa repo này. `SKILL.md` là file dành cho lúc dùng skill, không phải lúc sửa code.

## Dữ liệu đi qua các bước
`nguon.json` + `nguon/<mã>.mp4|wav` (chuan_bi) → `nguon/<mã>.loi.json` (boc_loi) → `cat.json`, `loi_cat.wav` (cat) → `kich_ban.json` (Claude viết) → `du_an.json` (lap) → `xuat`, `ra_premiere`.
`engine/ve.js` là bộ vẽ duy nhất: MP4, ảnh xem thử và lớp cho Premiere đều gọi `VE.khung`.

## Khi sửa
- Đổi khoá trong `kich_ban.json` thì sửa cùng lúc `lap.py`, `kiem_tra.py`, `references/kich-ban.md`, `examples/kich_ban_mau.json`.
- Thêm loại cảnh: `CANH` trong `engine/ve.js`, `CANH` trong `kiem_tra.py`, bảng trong `references/kich-ban.md`.
- Font phải đủ dấu tiếng Việt. Font mới kèm giấy phép trong `assets/fonts/licenses`.
- Hình mẫu trong `docs/` là của Kiên NEX, tác giả repo. Ngoài hình đó, không đưa clip, lời thoại hay đường dẫn máy cá nhân vào repo.
- Phát hành: thêm mục `## X.Y.Z` lên đầu `CHANGELOG.md` rồi đẩy `main`, GitHub Actions tự đóng gói zip vào Releases.
- Trang giới thiệu ở repo kien.io.vn chép `engine/ve.js` để chạy chữ mẫu; đổi engine thì chép lại sang đó.

## Nhật ký
- 26/12/2026: 1.0.2, sửa `cat.py` mất từ đầu clip, đổi hình mẫu sang clip thật của Kiên.
- 26/12/2026: tạo bản công khai 1.0.0, tách từ skill nội bộ của NEX Picture.
