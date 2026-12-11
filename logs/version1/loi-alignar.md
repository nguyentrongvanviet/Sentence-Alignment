# AlignAR · version 1

## Thay đổi đã thực hiện

- Dùng prompt và bộ dựng bảng dóng của repo AlignAR cho tập khó Hán–Việt.
- Tự động gọi Gemini cho từng đoạn và dùng bộ chấm của tác giả để kiểm tra theo nhãn chuẩn hiện tại. [Script chạy](../../model/run_alignar.py)

## Lỗi ghi nhận · P07

### Input · Nguyên văn Hán và Việt

Đoạn Lê Trang Tông, tờ Hán 1a, PDF bản dịch trang 1214. Cột `§n§` là số dòng trong prompt, đếm từ 0 riêng cho mỗi ngôn ngữ. [Bản Hán](../../data/benchmark/tap-kho/han.jsonl#L19) · [Bản Việt](../../data/benchmark/tap-kho/vi.jsonl#L26)

| Dòng | ID | Văn bản |
| --- | --- | --- |
| `§0§` | `H019` | 諱寧又諱㫬在位十六年壽三十四歲帝遭屯避難頼舊臣尊立外結鄰封内任贒将故人皆樂用中興之基實兆於此矣帝乃昭宗之子聖宗之玄孫 |
| `§1§` | `H020` | 母范氏諱玉瓊瑞原縣髙峙󰀋人 |
| `§2§` | `H021` | 時莫登庸簒僣帝避居清華 |
| `§3§` | `H022` | 太師興國公阮金使人訪求迎至哀牢國尊立之 |
| `§0§` | `V026` | Tên húy là Ninh, lại húy là Huyến, ở ngôi 16 năm, thọ 34 tuổi. |
| `§1§` | `V027` | Vua gặp vận gian truân phải đi lánh nạn, nhờ được bề tôi cũ tôn lập, bên ngoài liên kết với nước láng giềng, bên trong dùng được các tướng giỏi, cho nên mọi người đều vui lòng gắng sức, nền móng trung hưng bắt đầu từ đấy. |
| `§2§` | `V028` | Vua là con của Chiêu Tông, cháu xa đời của Thánh Tông, mẹ là Phạm thị, tên húy là Ngọc Quỳnh, người sách Cao Trĩ, huyện Thụy Nguyên. |
| `§3§` | `V029` | Khi Đăng Dung cướp ngôi, tiếm hiệu, vua tránh về Thanh Hóa. |
| `§4§` | `V030` | Thái sư Hưng quốc công Nguyễn Kim sai người dò tìm, đón vua sang nước Ai Lao tôn lập. |

### Output · Nhãn mong muốn và kết quả thực tế

| Nhãn đúng mong muốn | Kết quả Gemini qua AlignAR |
| --- | --- |
| `H019 + H020 → V026 + V027 + V028` | `H019 → V026 + V027 + V028` và `H020 → V028` **(sai)** |
| `H021 → V029` | `H021 → V029` |
| `H022 → V030` | `H022 → V030` |

[Nhãn chuẩn](../../data/benchmark/tap-kho/gold-strict.jsonl#L17) · [Dự đoán đã lưu](../../data/benchmark/tap-kho/pred-alignar-gemini.jsonl#L17)

- **Lỗi ghi nhận** — Nửa đầu `V028` dịch đoạn `帝乃昭宗之子聖宗之玄孫` ở cuối `H019`. Nửa sau của câu dịch `H020` về mẹ vua. AlignAR giữ hai nhóm vì danh sách câu Việt khác nhau, khiến `V028` xuất hiện hai lần và cả hai nhóm đều sai khi chấm strict. [Mã dựng bảng](../../model/AlignAR/llmalign/ladderconverter.py#L53)
- **Phán đoán** — Chỉ dẫn hạn chế gộp dòng Hán trong prompt gốc có thể khiến Gemini trả hai nhóm riêng cho cùng một câu Việt. [Prompt gốc](../../model/AlignAR/llmalign/llmaligner.py#L15)
