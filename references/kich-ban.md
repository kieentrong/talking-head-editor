# kich_ban.json

Nơi quyết định mọi thứ về hình. Thời gian ghi bằng **số thứ tự từ** do lệnh `cat` in ra, `lap` tự đổi ra giây.

```json
{
 "ten": "Tên video", "mau": "cam",
 "chu":  [ ... ],
 "canh": [ ... ],
 "may":  [ {"tu_loi": 0, "z0": 1.24, "z1": 1.02, "kieu": "lui"} ],
 "chop": [ 9, 40 ],
 "nhac": {"f": "nhac.mp3", "db": -20},
 "sfx":  "tu_dong"
}
```

`tu_loi`: `[từ đầu, từ cuối]`, hoặc một số. Không bám lời thì dùng `"t"` và `"d"` (giây). `them`: giữ chữ thêm bao nhiêu giây sau từ cuối.

## Màu
`cam` `tim` `xanh` `lam` `vang` `do` `hong` `trang` `toi`, hoặc mã bất kỳ như `"#00c2a8"` (tự sinh sắc sáng, sâu và quầng). Chữ đặt trên nền sáng: thêm `"nen_sang": true`, máy đổi sang bản đậm và chữ dẫn tối.

## Chữ
```json
{"tu_loi":[3,8], "dong":[["khiến video","dan",3], ["bị lướt qua","khoa",6]], "mau":"trang", "y":1330}
```
Mỗi dòng: `[nội dung, "dan" | "khoa", số từ lúc bắt đầu hiện]`. Tối đa 3 dòng.

| Khoá | Giá trị | Mặc định |
|---|---|---|
| `loai` | `chong` cụm chồng lớp · `nhan` viên nhãn · `cong` chữ cong ôm đầu | `chong` |
| `vao` | `mo` nhoè thành nét · `phong` phóng từ gần · `truot` trượt ngang · `roi` rơi từng chữ cái | `mo` |
| `font` | `serif` Playfair nghiêng · `tron` League Spartan · `dam` Inter Tight đậm · `bay` Whisper | `serif` |
| `lop` | `truoc` · `sau` (sau đầu, cần `tach_nguoi`) | `truoc` |
| `s` | cỡ từ khoá, px | 190 |
| `x`, `y` | tâm cụm, khung 1080×1920 | 540, 1260 |
| `r` | bán kính chữ cong | 430 |
| `som` | `true` khi cố ý hiện trước lời | |

Vị trí: ngang ngực `y` 1250–1400. Sau đầu: `y` là tâm cụm, đặt sao cho nửa dưới chạm tóc, `s` 280–360. Có cảnh phủ kín bên dưới: `y` 1500–1600. Chừa 250 px trên, 350 px dưới cho giao diện TikTok/Reels.
Chữ cong: tâm vòng tròn là `x`,`y`, đặt gần giữa mặt.

## Cảnh
`the` nổi trên mặt người, các loại còn lại phủ kín khung.

| `ten` | Dùng khi | Khoá |
|---|---|---|
| `tram` | cảnh trám video hoặc ảnh | `f`, `in` (giây bắt đầu), `sp` (tốc độ), `toi` 0–1 làm tối để đặt chữ |
| `the` | đưa ví dụ mà vẫn thấy mặt | `f`, `x`, `y`, `w`, `nhan` |
| `cuaso` | quay màn hình | `f`, `nhan`, `phong` (số lần), `diem` [x,y] từ 0 tới 1, `phong_luc` (giây) |
| `danhso` | báo tên mục | `so` "01", `nhan`, `chu` |
| `danhsach` | liệt kê | `chu` tiêu đề, `dong`: `[["ý một", 12], ["ý hai", 18]]` (số từ), `kieu`: `"dau"` cho dấu tích |
| `sosanh` | A so với B | `trai`, `phai`: `{"chu","dong":[]}`, `chon` 0 hoặc 1 để làm nổi một bên |
| `conso` | con số ấn tượng | `tu`, `den`, `truoc`, `sau`, `le` (số lẻ), `nhan` |
| `nen` | chỉ cần nền, chữ do `chu` lo | |

`f` tính từ thư mục dự án. Riêng `conso`, thời gian luôn ghi bằng `tu_loi` vì `tu` là số bắt đầu đếm.

## Máy, chớp, tiếng
- `may`: `z0` → `z1` là độ phóng, `kieu:"lui"` là mở gần rồi lùi giảm tốc. `x`, `y` dời khung (chỉ dời được khi đang phóng). Vết cắt nào chưa có `may` thì tự đổi cỡ cảnh; tắt bằng `"may_tu_dong": false`.
- `chop`: số từ nằm ngay sau vết cắt cần chớp sáng. 1–5 lần mỗi phút, chỉ dùng khi sang chương.
- `sfx`: `"tu_dong"`, `null` để tắt, hoặc `[[giây, "vut"|"quet"|"cham"|"bat"|"dap"]]`.
- `nhac`: `db` là độ nhỏ hơn giọng, thường −18 tới −24.
