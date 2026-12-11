# Bản dịch nghĩa tiếng Việt của Đại Việt sử ký toàn thư

Dữ liệu lấy ngày 11/12/2026 để đối chiếu với bản Hán của NomNaOCR thuộc bản Nội các quan bản, khắc năm Chính Hòa thứ 18 (1697). Phạm vi tra cứu gồm Quyển thủ, năm quyển Ngoại kỷ và 19 quyển Bản kỷ. [Viện Sử học](https://viensuhoc.vass.gov.vn/cong-trinh-tieu-bieu/dai-viet-su-ky-toan-thu-434956) · [Nguồn bản Hán trên Kaggle](https://www.kaggle.com/datasets/quandang/nomnaocr)

## Tệp dữ liệu

- [Bản dịch nghĩa biên niên](dai-viet-su-ky-toan-thu-ban-dich.pdf) là ebook 1.504 trang có lớp chữ. Trang đầu ghi Viện Khoa học Xã hội Việt Nam dịch và NXB Khoa học Xã hội ấn hành năm 1993. Ebook có bốn phần biên niên và phần phụ lục. Sau lời giới thiệu, ebook chuyển thẳng sang Ngoại kỷ. [Nguồn tải PDF](https://medialib.qlgd.edu.vn/Uploads/THU_VIEN/shn/1/1084/UserFiles/sachmoi.net-dai-viet-su-ky-toan-thu-0e734e77-5c51-4acc-a407-f78ddb153eb3.pdf)
- [Bản dịch nghĩa Quyển thủ](quyen-thu-nom-foundation.jsonl) lấy từ mục “Vietnamese Translation” của Hội Bảo tồn Di sản chữ Nôm. Mỗi dòng JSON lưu mục sách, thứ tự trang trong mục, mã ảnh nguồn, URL và văn bản dịch nghĩa. [Nguồn Quyển thủ](https://www.nomfoundation.org/nom-project/history-of-greater-vietnam/Fulltext/100-Tuc-bien-tu?uiLang=en)

## Đối chiếu phạm vi

Số trang PDF dưới đây tính từ 1 theo thứ tự tệp và bao gồm các trang chú thích của ebook. Trang PDF 120 chứa phần cuối chú thích Ngoại kỷ và phần đầu Bản kỷ toàn thư.

| Phần trong NomNaOCR | Phạm vi bản Hán | Vị trí bản dịch nghĩa |
|---|---|---|
| Quyển thủ | 7 mục, từ Tục biên tự đến Khảo tổng luận | JSONL của Nom Foundation |
| Ngoại kỷ toàn thư | Ngoại kỷ I–V | PDF 12–120 |
| Bản kỷ toàn thư | Bản kỷ I–X | PDF 120–759 |
| Bản kỷ thực lục | Bản kỷ XI–XV | PDF 760–1213, ebook ghi Q1–Q5 của mục này |
| Bản kỷ tục biên | Bản kỷ XVI–XIX | PDF 1214–1445. Quyển XVI bắt đầu ở Trang Tông Dụ Hoàng Đế, dưới nhan đề “Bản kỷ thực lục Q6” của ebook. Các quyển XVII–XIX tương ứng nhan đề “Bản Kỷ Tục Biên Q1–Q3” |

Đã kiểm tra các đầu quyển của bốn phần biên niên. Đoạn ghi việc cuối năm 1675 ở trang PDF 1442 khớp mốc tờ 44b của Gia Tông Mỹ Hoàng Đế trong NomNaOCR. Sau phần chú thích, từ trang PDF 1446 là phụ lục của ebook và nằm ngoài phạm vi 5 phần trên. Mức kiểm tra là phạm vi theo mục, quyển và các mốc nội dung.

Trong Quyển thủ, cả 107 mã ảnh trả về từ Nom Foundation khớp với 107 bản ghi trong JSON của NomNaOCR. Có 105 trang chứa bản dịch. Hai trang trống là `DVSKTT_thu_II_5b.jpg` và `DVSKTT_thu_III_3b.jpg`. Bản ghi Hán tương ứng chỉ có dấu chấm.

SHA-256 của PDF là `2a6795ff887c02208c98972ffb257c6b136fb7682a4b09125b9edb425a2e9c87`.
