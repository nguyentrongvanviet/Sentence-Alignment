# Benchmark dóng hàng tập khó · Đại Việt sử ký toàn thư

Tập thử gồm 7 đoạn được chọn vì có trường hợp tách hoặc gộp câu giữa chữ Hán và bản dịch nghĩa tiếng Việt.

| Tệp | Số lượng | Nội dung |
|---|---:|---|
| [han.jsonl](han.jsonl) | 22 khối | ID, mã đoạn, chữ Hán, mốc tờ và ảnh nguồn NomNaOCR |
| [vi.jsonl](vi.jsonl) | 30 câu | ID, mã đoạn, câu dịch nghĩa và vị trí trong PDF hoặc Nom Foundation |
| [align-chatgpt.jsonl](align-chatgpt.jsonl) | 19 nhóm nháp | ID nhóm, kiểu dóng, ID và nguyên văn hai vế để DeepSeek rà |

Nhãn nháp gồm 10 nhóm 1–1 và 9 nhóm tách/gộp. Số nhóm có thể đổi sau bước rà.
AlignAR nhận ID và câu của hai bên theo từng `passage_id`. Vị trí nguồn dùng để đối chiếu khi rà.

```mermaid
flowchart LR
  I["han.jsonl + vi.jsonl"] --> A["AlignAR → pred-alignar.jsonl"]
  R["align-chatgpt.jsonl"] --> G["DeepSeek rà, nhóm chốt gold-strict.jsonl"]
  A --> E["So nhóm ID để chấm"]
  G --> E
```

Một nhóm đúng khi toàn bộ ID Hán và Việt đều khớp với nhãn chuẩn.
Báo cáo Strict Precision, Recall, F1 và số nhóm tách/gộp khớp hoàn toàn trên tập này.
