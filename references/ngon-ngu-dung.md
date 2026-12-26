# Ngôn ngữ dựng

Rút ra từ việc đo các video talking head tiếng Việt có chữ chồng lớp, rồi dựng thử. Là điểm xuất phát, không phải luật cứng: người dùng có gu riêng thì theo họ.

## Mạch
| Đoạn | Việc | Ví dụ |
|---|---|---|
| 0–3 giây | nói ngay lợi ích, con số hoặc điều ngược lại với suy nghĩ thường gặp | "3 lỗi khiến video bị lướt qua" |
| 3–8 giây | lý do xem tiếp | "lỗi số 2 gần như ai cũng mắc" |
| Thân | mỗi ý một vòng: tên → ví dụ → vì sao | cảnh `danhso` → trám → mặt người |
| 5–8 giây cuối | quay về bối cảnh đầu, một lời kêu gọi | comment “lỗi” |

## Nhịp
| Thứ | Con số |
|---|---|
| Độ dài cảnh | 1–5 giây, trung vị khoảng 2,7 giây |
| Khối mặt người liền nhau | 3–7 giây, tối đa 11 giây |
| Khoảng không có gì mới | tối đa 2,5 giây |
| Khoảng lặng trong lời | rút khi dài hơn 0,28 giây |
| Chớp sáng | 1–5 lần/phút |
| Đổi cỡ cảnh ở vết cắt nhảy | từ 8% trở lên |
| Đẩy vào chậm | 2,5–4% mỗi giây |

Nhịp nằm ở chữ và chuyển động bên trong cảnh nhiều hơn ở vết cắt. Vết cắt đặt ở đầu câu. Cả bài một nhịp đều thì chán: đoạn nhấn cắt nhanh, đoạn giải thích để máy đứng lâu hơn.

## Chữ
- Từ khoá to gấp khoảng 3 lần chữ dẫn, các dòng chồng nhẹ lên nhau. Viết thường, trừ tên riêng.
- Chọn từ khoá là thứ người xem cần nhớ. Từ nối và hư từ để chữ dẫn.
- Rút gọn được ("gấp 10 lần" → "x10") nhưng không đổi nghĩa, không thêm ý.
- Vào: từng từ, 4–8 khung, nhoè thành nét. Ra: nhoè và tắt trong 6 khung, trước vết cắt.
- Chữ có chiều sâu nhờ năm lớp: dải màu trong lòng chữ, quầng sáng, bóng mềm, loé lúc vừa hiện, chân tan mờ. Engine tự làm.
- Mỗi video dùng một font từ khoá. Kiểu vào thay đổi có chủ ý: `phong` cho con số và câu đinh, `truot` cho ý chuyển hướng, `roi` cho cảm xúc, còn lại `mo`.

## Chọn kiểu theo nội dung
| Nội dung | Màu | Font | Cảnh hợp |
|---|---|---|---|
| Kể chuyện, cảm xúc | `vang`, `hong` | `serif` | `tram`, ít đồ hoạ |
| Mẹo, hướng dẫn, series | `tim`, `cam` | `serif` | `danhso`, `cuaso`, `the` |
| Kỹ thuật, so sánh | `xanh`, `lam` | `tron` | `sosanh`, `cuaso`, `danhsach` |
| Kinh doanh, số liệu | `vang`, `do` | `dam` | `conso`, `danhsach` |

Màu nhấn nên lấy từ ánh sáng có sẵn trong bối cảnh (đèn tím, đèn vàng) để chữ và hình cùng một thế giới.

## Chữ sau đầu
Chỉ tách người để đặt chữ ra sau. Không làm tối, làm mờ hay đổi màu nền: mặt nạ tốt tới đâu vết tách vẫn lộ. Dùng 1–3 lần mỗi video, ở hook và câu đinh.

## Tiếng
Giữ nguyên giọng. Khử ồn mạnh làm tiếng mỏng và méo, tệ hơn tiếng nền nhẹ. Bản xuất khoảng −14,5 LUFS, đỉnh dưới −1 dBFS. SFX nhỏ hơn giọng rõ rệt.
