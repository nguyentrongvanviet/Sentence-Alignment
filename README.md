# Sentence Alignment

Thử nghiệm dóng hàng câu chữ Hán và bản dịch tiếng Việt trong *Đại Việt sử ký toàn thư*, dùng prompt và bộ chấm của AlignAR. Bộ benchmark gồm 7 đoạn có trường hợp tách hoặc gộp câu. [Mô tả benchmark](data/benchmark/tap-kho/README.md)

## Cài đặt

Yêu cầu Python 3.11 trở lên. AlignAR được ghim theo phiên bản dưới dạng Git submodule.

```sh
git clone --recurse-submodules https://github.com/nguyentrongvanviet/Sentence-Alignment.git
cd Sentence-Alignment
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r model/requirements.txt
```

Nếu đã clone repo, chạy `git submodule update --init --recursive` để tải AlignAR.

## Chạy benchmark

In prompt cho 7 đoạn mà không cần API key.

```sh
python model/run_alignar.py
```

Để chạy với Gemini, sao chép `.env.example` thành `.env`, điền `GEMINI_API_KEY` trong `.env` và chạy lệnh sau. Script ghi kết quả vào `data/benchmark/tap-kho/pred-alignar-gemini.jsonl` và in điểm ra terminal.

```sh
cp -i .env.example .env
# Điền GEMINI_API_KEY vào .env trước khi chạy.
python model/run_alignar.py --gemini
```

Repo có sẵn dữ liệu cần cho benchmark. Hướng dẫn tải bộ OCR và tra cứu bản dịch đầy đủ nằm trong tài liệu dữ liệu. [NomNaOCR](data/README.md) · [Bản dịch tiếng Việt](data/translation-vi/README.md)
