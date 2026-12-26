# Tham khảo TRAN 304

Hai script Rhino 8 này phụ thuộc lớp, tọa độ, thứ tự cánh và bố cục phôi của riêng phòng 304. Chỉ chạy trên bản sao đúng giai đoạn của `TRAN 304.3dm` bằng `_RunPythonScript`. Script thay hình học trong tài liệu đang mở và lưu thêm một file cạnh bản gốc. Xem log cạnh script nếu kiểm tra thất bại. Kho mã không chứa bản vẽ.

## V2 — chân mica và lỗ giữ

`MH304V2.py` cần 34 cánh đã có lỗ giữ, đầu gài và bản trải ban đầu. Script bù cục bộ 5 mm ở đáy chân mica, hạ tâm lỗ 3 mm và dịch 1,5 mm về đầu ngoài. Mica vẫn dày 8 mm. Cập nhật lỗ Ø6 trên cả hai má inox và phôi tương ứng. Giữ hai trục vít tôn, rãnh cắt rộng 9 mm và cầu 3 mm.

## V3 — đáy tay tôn và phôi A/B

`MHTon304.py` cần mô hình đã cập nhật V2 với 17 tay tôn và 476 đường cắt. Kiểm tra đối xứng trước khi tạo phôi B. Mỗi tay có đáy phẳng, hai má vuông góc và bốn lỗ Ø6. Đường cắt nằm trên `CAT`, hai đường chấn trên `DIEM_CHAN`, mã 1A–17B trên `danh_dau`.

Phôi trải theo mặt 3D, chưa trừ hao chấn. Dải nắp được giữ trên 3D và loại khỏi phôi. Nắp 9–15 vẫn giao với mica trong mô hình. Kiểm tra lại nếu cần giữ nắp khi chế tạo.

## Khi phát triển tiếp

Đo lại hình học từng phòng. Tách khâu nhận diện và ghép mã khỏi tọa độ bản vẽ trước khi tích hợp vào plugin. Thử một cánh, kiểm tra khoảng hở và đối chiếu tâm lỗ 3D với phôi trước khi chạy cả lượt.
