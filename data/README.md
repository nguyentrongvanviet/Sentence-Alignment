# Đại Việt sử ký toàn thư trong NomNaOCR

Nguồn gốc là [quandang/nomnaocr trên Kaggle](https://www.kaggle.com/datasets/quandang/nomnaocr). Ngày tải 11/12/2026 qua công cụ `download_dataset` của Kaggle MCP. Bản ZIP gốc nằm ở `raw/nomnaocr.zip` (440.931.088 byte). Toàn bộ 44.358 mục đã qua kiểm tra CRC. SHA-256 của tệp đã tải là `efc0a212ba74d944789208d1ad4080a23b78b961fb47b1e3054dbf25966acfdb`.

| Phần | Bản ghi trang trong Raw | Ảnh trong Pages | Dòng trong translation.txt | Ảnh cắt trong Patches của phần |
|---|---:|---:|---:|---:|
| Quyển thủ | 107 | 105 | 556 | 929 |
| Ngoại kỷ toàn thư | 178 | 178 | 1.701 | 2.605 |
| Bản kỷ toàn thư | 933 | 932 | 8.847 | 11.118 |
| Bản kỷ thực lục | 787 | 787 | 6.097 | 7.891 |
| Bản kỷ tục biên | 448 | 448 | 3.588 | 4.835 |
| **Tổng** | **2.453** | **2.450** | **20.789** | **27.378** |

## Đọc dữ liệu

- `dvsktt/Raw/` chứa 74 tệp JSON nội dung theo mục sách. Mỗi bản ghi có văn bản và đường dẫn ảnh. Năm tệp `translation.txt` chứa chữ Hán và phiên âm Hán–Việt trong nguồn. Ví dụ, 國之有史尙矣 tương ứng với “Quốc chi hữu sử thượng hĩ.”
- `dvsktt/Pages/` chứa ảnh toàn trang, nhãn vùng chữ và tệp ground truth. `dvsktt/Patches/` chứa ảnh vùng chữ và nhãn nhận dạng. Các danh sách dùng chung cho nhiều sách đã được lọc theo đường dẫn DVSKTT trong bản tách riêng. ZIP giữ các danh sách gốc.
- `dvsktt/Ignores/` có ba ảnh trang do nguồn tách riêng, gồm `DVSKTT_thu_II_5b.jpg`, `DVSKTT_thu_III_3b.jpg` và `DVSKTT_ban_toan_VI_37b.jpg`, cùng một ảnh cắt. Hai bản ghi trang Quyển thủ tương ứng chỉ chứa dấu chấm. Trang 37b có văn bản trong JSON.
- Trong `Raw/DVSKTT-2 Ngoai ky toan thu/14-Ky-nha-Ngo.json`, hai bản ghi liên tiếp cùng trỏ tới ảnh 26a. Các mốc trong bản ghi thứ hai ghi 26b và thư mục ảnh có cả 26a lẫn 26b. Bản tách giữ nguyên dữ liệu nguồn.

## Tải và tách lại

Từ thư mục gốc dự án, chạy các lệnh sau với Python 3.11 trở lên và curl. Hai script dùng thư viện chuẩn Python. Script tải sử dụng endpoint công khai của Kaggle MCP.

```sh
python3 scripts/download.py
python3 scripts/extract.py
```

Dữ liệu ở đây là đầu vào cho thí nghiệm. Việc chọn dùng phiên âm hay bản dịch nghĩa và việc chạy AlignAR do nhóm quyết định sau.
