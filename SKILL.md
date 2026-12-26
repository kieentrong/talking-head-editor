---
name: talking-head-editor
description: Dựng video talking head (một người nói trước máy) tiếng Việt từ clip thô thành video dọc 9:16 hoàn chỉnh. Bóc lời từng từ, cắt chỗ vấp và khoảng lặng, chữ động chồng lớp hiện đúng lúc nói, chữ nằm sau đầu, cảnh trám, đồ hoạ, SFX. Xuất MP4 hoặc timeline Premiere với chữ .mogrt sửa được. Dùng khi người dùng nhờ dựng talking head, video nói trước máy, short, reels, TikTok hướng dẫn, chữ động theo lời.
---

# Talking Head Editor

Clip thô một người nói → video dọc 1080×1920, 30 hình/giây. Người dùng thường không biết code: tự chạy lệnh, chỉ hỏi khi cần quyết định về nội dung hoặc gu. Trả lời ngắn, bằng ngôn ngữ của người dùng.

`$T` = thư mục `scripts/` cạnh file này. Mọi bước chạy qua `bash $T/th.sh <lệnh>`. Lần đầu: `bash $T/cai_dat.sh`.

## Luật dựng
1. **Chữ là hình ảnh chính, không phải phụ đề.** Mỗi câu một cụm: dòng dẫn nhỏ, từ khoá to có màu, dòng đuôi nhỏ. Mỗi cụm một từ khoá, tối đa 3 từ.
2. **Chữ vào đúng từ đang nói.** Trễ quá 0,1 giây là lỗi. Con số, tiêu đề được vào sớm.
3. **Một màu nhấn cho cả video**, thêm trắng. Hai màu chỉ khi mỗi màu đại diện một phía (A so với B).
4. **Cứ 2,5 giây có một thứ mới:** chữ, cảnh hoặc cú máy.
5. **Mặt người không nói một mình quá 11 giây.** Thường 3–7 giây rồi sang cảnh trám hoặc đồ hoạ.
6. **Trám diễn đúng ý câu.** Ưu tiên: đồ thật quay thật → quay màn hình → đồ hoạ. Không dùng stock chung chung.
7. **Không bỏ ý của người nói.** Chỉ cắt chỗ vấp, nói lại, à ờ, khoảng lặng. Muốn rút ngắn thì đưa danh sách câu để người dùng chọn.
8. **Giữ nguyên màu quay và chất tiếng.** Không khử ồn, không EQ, không làm mờ nền. Script chỉ nâng âm lượng và chặn đỉnh.
9. **Không đụng file gốc.** Mọi thứ nằm trong `<dự án>/_talking_head/`.

Số đo và lý do: `references/ngon-ngu-dung.md`. Đọc trước khi viết kịch bản lần đầu.

## Quy trình

### 1. Nhận clip
Hỏi gộp một lần, chỉ những gì chưa rõ: màu nhấn, lời kêu gọi cuối video, có cảnh trám hay quay màn hình nào không, cần MP4 hay Premiere. Người dùng nói "cứ dựng đi" thì tự chọn rồi ghi lại.
```bash
bash $T/th.sh chuan_bi "<dự án>" clip1.mov clip2.mov     # clip ngang: thêm --x -0.3 để dời chỗ cắt dọc
W="<dự án>/_talking_head"
```
Xem vài khung của clip: mặt nằm đâu, phía trên đầu còn bao nhiêu chỗ, nền sáng hay tối. Vị trí chữ dựa vào đó.

### 2. Bóc lời
```bash
bash $T/th.sh boc_loi "$W"                    # whisper; không có thì tự chuyển sang zipformer tiếng Việt
bash $T/th.sh boc_loi "$W" --may zipformer    # nhẹ, nhanh, chỉ tiếng Việt, không dấu câu
```
Đọc hết lời. Máy hay sai tên riêng và từ tiếng Anh: chữ trên hình phải viết đúng, không chép lỗi của máy.

### 3. Cắt lời
Tìm chỗ nói lại (thường bỏ lần đầu, giữ lần sau), chỗ vấp, đoạn thừa đầu và cuối clip.
```bash
bash $T/th.sh cat "$W" --bo A:2.7-4.2 A:31.0-33.5    # giây trên clip gốc; khoảng lặng trên 0,28 giây tự rút
bash $T/th.sh boc_loi "$W" --so                      # nghe lại bản đã cắt, báo chỗ mất chữ
```
Có "(mất)" ở đầu hoặc cuối câu: tăng `--dem` (mặc định 0.09) hoặc sửa mốc `--bo`. `cat` in lời kèm **số thứ tự từng từ**, bước 4 dùng số này. Cắt lại thì số đổi, phải sửa kịch bản theo.

### 4. Viết `kich_ban.json`
Đặt trong `$W`. Cú pháp, mọi kiểu chữ và cảnh: `references/kich-ban.md`. Mẫu trọn vẹn: `examples/kich_ban_mau.json`.
Thứ tự nghĩ:
1. **0–3 giây, hook:** chữ vào trong nửa giây đầu, nói lợi ích hoặc con số.
2. **3–8 giây:** vì sao nên xem tiếp.
3. **Thân:** mỗi ý một vòng: báo tên ý → ví dụ hoặc trám → quay lại mặt người giải thích.
4. **5–8 giây cuối:** quay về bối cảnh đầu, lời kêu gọi có từ khoá trong ngoặc kép.

```bash
bash $T/th.sh lap "$W" && bash $T/th.sh kiem_tra "$W"    # sửa hết LOI; NHAC thì cân nhắc
bash $T/th.sh tach_nguoi "$W"                            # chỉ khi có chữ "lop":"sau"
bash $T/th.sh xuat "$W" --tung_cum                       # mỗi cụm chữ một ảnh
```
**Mở ảnh ra xem.** Kiểm: chính tả, chữ che mắt miệng, tràn mép, chìm vào nền, chữ sau đầu có bị che mất không. Sửa rồi gửi người dùng 3–6 khung tiêu biểu (hook, câu đinh, kết) để duyệt trước khi xuất cả bài. Người dùng bảo làm luôn thì bỏ qua bước duyệt.

### 5. Xuất
```bash
bash $T/th.sh xuat "$W"                      # MP4 trong $W/xuat/
bash $T/th.sh bang_kiem "$W"                 # bảng mỗi giây 1 khung + bảng 8 khung quanh từng vết cắt
bash $T/th.sh ra_premiere "$W"               # timeline.xml + chữ .mogrt
bash $T/th.sh ra_premiere "$W" --chu lop     # chữ là video nền trong suốt, không cần MCP
```
Xem cả hai bảng kiểm trước khi báo xong. Lỗi hay gặp: chữ cũ sót qua vết cắt, khung đen, chữ biến mất đột ngột. Cách đưa lên Premiere: `references/premiere.md`.

### 6. Báo kết quả
Gửi file, nêu độ dài, câu đã bỏ (kèm giây), chỗ nên nghe lại. Người dùng nhờ sửa thì sửa `kich_ban.json` rồi chạy lại từ `lap`.

## Lỗi hay gặp
- Mặt người lệch khi clip ngang cắt dọc: chạy lại `chuan_bi` với `--x` từ −1 (trái) tới 1 (phải).
- Chữ sau đầu bị che gần hết: tăng `s`, giảm `y`, hoặc bỏ `"lop":"sau"`.
- Màu nhạt ở clip HDR iPhone: `ffmpeg` thiếu `zscale`. Màu chỉ sai ở bản MP4, timeline Premiere vẫn dùng file gốc.
- Muốn thêm kiểu cảnh mới: thêm một mục vào `CANH` trong `engine/ve.js` và tên của nó vào `scripts/kiem_tra.py`.
