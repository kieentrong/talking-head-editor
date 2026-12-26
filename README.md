# Talking Head Editor

**Đưa Claude một clip bạn ngồi nói trước máy. Nhận lại video dọc đã cắt lời, có chữ động hiện đúng từng từ, cảnh trám và SFX.**

Claude Skill miễn phí, mã nguồn mở. Không cần biết code. Hướng dẫn có chữ mẫu chạy thật: [kien.io.vn/skills/talking-head](https://kien.io.vn/skills/talking-head) · [English](#english)

<p align="center"><img src="docs/demo.gif" alt="Video mẫu 19 giây dựng bằng skill" width="240"></p>
<p align="center"><img src="docs/khung.jpg" alt="Tám khung hình từ video mẫu: cụm chữ chồng lớp, chữ sau đầu, so sánh, quay màn hình, viên nhãn" width="100%"></p>
<p align="center"><sub>Clip mình quay bằng điện thoại, dựng bằng chính skill này. Kịch bản của nó: <a href="examples/kich_ban_mau.json">examples/kich_ban_mau.json</a></sub></p>

## Làm được gì

- **Bóc lời từng từ**, rồi cắt chỗ vấp, chỗ nói lại và khoảng lặng. Nghe lại bản đã cắt để bắt chỗ mất chữ.
- **Chữ động chồng lớp:** 4 font, 4 cách vào, chữ sau đầu, chữ cong, viên nhãn. Font đủ dấu tiếng Việt.
- **8 loại cảnh:** trám, thẻ nổi, quay màn hình, báo mục, danh sách, so sánh, con số, nền động.
- **Tự soát:** chữ vào trễ, đoạn đứng hình quá lâu, từ khoá quá dài, chữ nằm dưới nút TikTok.
- **Hai đường ra:** MP4 đăng được ngay, hoặc timeline Premiere với chữ `.mogrt` gõ sửa được.

File gốc không bị sửa. Màu quay và chất giọng giữ nguyên.

## Cài đặt

Mở ứng dụng Claude trên máy tính, tab **Code** (hoặc Claude Code), dán câu này:

```text
Cài giúp tôi skill Talking Head Editor:
1. Tải https://github.com/kieentrong/talking-head-editor vào thư mục ~/.claude/skills/talking-head-editor
2. Chạy scripts/cai_dat.sh trong thư mục đó để cài ffmpeg, Python và các thư viện. Thiếu gì thì tự cài, gặp lỗi thì tự sửa.
3. Xong thì báo tôi skill đã sẵn sàng chưa.
Tôi không biết code, cứ tự làm, chỉ hỏi khi cần tôi bấm đồng ý hoặc nhập mật khẩu máy.
```

Cài tay:

```bash
git clone https://github.com/kieentrong/talking-head-editor ~/.claude/skills/talking-head-editor
bash ~/.claude/skills/talking-head-editor/scripts/cai_dat.sh
```

Cần macOS hoặc Linux, Python 3.10+, khoảng 4 GB trống cho thư viện và model. Windows: thử qua WSL2, chưa kiểm.

## Dùng

Chọn thư mục chứa clip rồi nhắn bằng lời thường:

```text
Dựng clip noi-ve-anh-sang.mov thành video TikTok, màu nhấn tím, cuối video kêu gọi comment "ánh sáng".
```
```text
Dựng talking head từ 2 clip trong folder này, cứ tự chọn chữ và cảnh, gửi tôi xem vài khung trước khi xuất.
```
```text
Đổi "bị lướt qua" sang màu cam, bỏ cảnh so sánh, rồi xuất lại. Xuất thêm bản Premiere.
```

## Chạy tay từng bước

```bash
T=~/.claude/skills/talking-head-editor/scripts; P="<dự án>"; W="$P/_talking_head"
bash $T/th.sh chuan_bi "$P" clip.mov
bash $T/th.sh boc_loi "$W"
bash $T/th.sh cat "$W" --bo A:2.7-4.2      # in lời kèm số thứ tự từng từ
#   viết $W/kich_ban.json, xem references/kich-ban.md
bash $T/th.sh lap "$W" && bash $T/th.sh kiem_tra "$W"
bash $T/th.sh tach_nguoi "$W"              # khi có chữ sau đầu
bash $T/th.sh xuat "$W"                    # MP4
bash $T/th.sh ra_premiere "$W"             # Premiere
```

| Tài liệu | Nội dung |
|---|---|
| [references/kich-ban.md](references/kich-ban.md) | mọi kiểu chữ, màu, cảnh và cách ghi |
| [references/ngon-ngu-dung.md](references/ngon-ngu-dung.md) | nhịp, mạch, cách chọn từ khoá, kèm con số |
| [references/premiere.md](references/premiere.md) | đưa timeline và chữ sửa được lên Premiere |

## Giới hạn

- Chỉ ra video dọc 1080×1920, 30 hình/giây. Clip ngang được cắt dọc.
- Máy bóc lời hay sai tên riêng và từ tiếng Anh. Claude sửa phần lớn, bạn vẫn nên đọc lại chữ trên hình.
- Chữ `.mogrt` tự chèn cần MCP chạy được ExtendScript trong Premiere. Không có thì dùng `--chu lop`: chữ là lớp video trong suốt.
- Xuất khoảng 3–4 giây cho mỗi giây video trên máy 2 nhân, không cần card đồ hoạ.
- Bản 1.0 mới chạy thử trọn đường MP4 trên Linux bằng clip thật quay iPhone, với bộ bóc lời zipformer. Gặp lỗi trên Mac, với whisper hoặc khi mở timeline trong Premiere, mở [issue](../../issues) giúp mình.

## Riêng tư

Clip xử lý trên máy bạn. Claude nhận lời thoại đã bóc và các khung hình cần xem để duyệt.

## Giấy phép

Mã nguồn và mẫu chữ: [MIT](LICENSE) © 2026 Lê Trọng Kiên, **Kiên NEX** · [NEX Picture](https://nexpicture.com). Font: SIL OFL, xem `assets/fonts/licenses`. Model tải lúc cài hoặc lúc chạy theo giấy phép của tác giả: faster-whisper, sherpa-onnx, [RobustVideoMatting](https://github.com/PeterL1n/RobustVideoMatting) (GPL-3.0).

## English

**Talking Head Editor** is a Claude Skill that turns a raw clip of someone talking to camera into a finished 9:16 video. It transcribes word by word, cuts stumbles and pauses, adds layered kinetic text synced to speech (including text behind the head), B-roll and motion-graphic scenes, and sound effects. It exports an MP4, or a Premiere timeline with editable `.mogrt` text. Built for Vietnamese; other languages work through whisper (`--ngon_ngu en`). Install by cloning into `~/.claude/skills/talking-head-editor` and running `scripts/cai_dat.sh`. Script names and docs are in Vietnamese. Engine and templates: MIT. Fonts: SIL OFL.
