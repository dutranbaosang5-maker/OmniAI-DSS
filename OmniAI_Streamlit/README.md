# OmniAI-DSS · Streamlit

Ứng dụng nguyên mẫu hỗ trợ quyết định kinh tế cho khóa luận **Phân tích hành vi mua sắm đa kênh của người tiêu dùng tại Thành phố Hồ Chí Minh**. Giao diện được chuyển từ N8 (ipywidgets) sang Streamlit; mô hình kinh tế giữ nguyên hàm Python tại M8 và N6 của `KLTN_Omnichannel_OSEMN_Final.ipynb`.

## Chạy trên Windows (khuyên dùng Python 3.11 hoặc 3.12)

1. Giải nén toàn bộ ZIP vào một thư mục, không chạy từ trong ZIP.
2. Cài Python từ https://www.python.org/downloads/ nếu chưa có. Chọn Add Python to PATH khi cài.
3. Nhấp đúp `CHAY_OMNIAI.bat`. Lần đầu cần Internet để cài thư viện, các lần sau có thể chạy offline nếu đã cài đủ. Không đóng cửa sổ terminal.
4. Mở http://localhost:8501 trên Chrome/Edge. Nếu cổng 8501 đang được dùng, chạy lệnh thủ công với `--server.port=8502` và mở cổng tương ứng.

Hoặc mở terminal tại thư mục dự án:

```shell
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Nếu Windows chỉ nhận `py`, thay `python` bằng `py`. Để dừng, nhấn Ctrl+C trong terminal.

## Ba trang chức năng

- Mô phỏng chính sách: 8 tham số cơ bản + 3 nâng cao, preset S4/S2/200 đơn, tính lại bảng và biểu đồ, chi tiết từng giai đoạn, phân tích độ nhạy S4 tại mốc cơ sở, xuất CSV.
- Kết quả học máy: bảng CSV và biểu đồ Precision–Recall, SHAP, Platt đã lưu trong bộ kết quả K4. Không huấn luyện lại và không dự đoán phiên mới trong ứng dụng này.
- Mã nguồn & phương pháp: giải thích quy trình OSEMN và cho xem/tải mã Python.

## Cấu trúc mã nguồn

- `app.py`: giao diện Streamlit, các thanh kéo, callback, bảng/biểu đồ và tải CSV.
- `economics.py`: hàm simulate, evaluate, optimize và decision_checked trích nguyên từ M8/N6 của notebook OSEMN Final; BASE và POLICIES gốc.
- `results/`: kết quả tổng hợp K4 từ `KLTN_Ket_qua_va_ma_nguon_Hoan_chinh_K4.zip`. Không có dữ liệu định danh khách hàng.
- `test_economics.py`: 13 kiểm thử độc lập với giao diện; chạy `python test_economics.py`.

## Demo bảo vệ (2–3 phút)

1. Chọn nút 10 triệu · S4. Giữ 170 đơn, 10.000 lượt, giá 300.000, giá vốn 160.000, phí 4%, biến phí 20.000, định phí 1 triệu; không quà/hoàn trả. S4: 188,78 đơn kỳ vọng; 4,782 triệu ưu đãi; 14,798 triệu lợi nhuận.
2. Chỉ giảm ngân sách ưu đãi xuống 4,5 triệu. S2: 180 đơn; 4,320 triệu ưu đãi; 14,293 triệu lợi nhuận. S4 và S3 vượt ngân sách; S1 thiếu đơn. Không thay đổi các điều kiện khác.
3. Chọn 200 đơn (ngân sách trở về 10 triệu). Không có phương án khả thi trong bốn chính sách cơ sở.
4. Nếu được hỏi về code: mở trang 03, giải thích `simulate()` tính số đơn và biên đóng góp, `evaluate()` tổng hợp, `decision_checked()` lọc các phương án và chọn lợi nhuận cao nhất. Streamlit là framework giao diện, không phải thuật toán dự đoán. Mã chạy bằng Python; không gọi LLM hay API AI ngoài.

## Phạm vi và kiểm tra

S1–S4 dùng xác suất giả định từ khóa luận, không dùng xác suất XGBoost. Mô phỏng chưa kiểm chứng bằng kinh doanh thật. S4 tính tiếp trên khách chưa mua. Mô hình hoàn trả giả định hoàn tiền và thu hồi giá vốn; phí, quà và biến phí không thu hồi; chưa gồm logistics hoàn. Kiểm thử lõi 13/13 đạt trong môi trường tạo file. `app.py` đã kiểm tra cú pháp Python; chưa kiểm thử UI trên Streamlit thực vì môi trường tạo file không có thư viện Streamlit và không cài được. Hãy chạy thử trên máy trình chiếu trước buổi bảo vệ. Không công bố rằng phiên bản Streamlit đã có trong báo cáo đã nộp: đây là bản chuyển giao diện mới. Khi trình bày, nói rõ mức độ đóng góp thực tế và việc có AI hỗ trợ viết/chuyển mã nếu quy định của trường yêu cầu.

Tài liệu cài đặt chính thức: https://docs.streamlit.io/get-started/installation/command-line
