# MH Dựng Khối

Plugin Rhino 8 cho Windows, dựng cánh inox, chân mica và tay tôn trực tiếp từ mô hình. Chạy ngoại tuyến bằng lệnh `MHDungKhoi`.

[Tải bản v0.2.1 cho Rhino 8](https://github.com/dragon2000yb/MHDUNGKHOI/releases/tag/v0.2.1) · [Hướng dẫn và giới hạn](MH_DungKhoi/README.md)

Plugin đo bề rộng từng phần inox và độ dày mica gốc theo hình học. Có thể chọn nhiều kích thước cùng lượt. Inox giữ nguyên bề rộng, mica mới dày 8 mm, mỗi má rộng (bề rộng inox − 8 mm) / 2. Hai mặt tôn lùi 2 mm mỗi bên. Mica gốc phải nằm giữa và khớp hai đầu đường đỡ. Plugin bỏ qua cặp không rõ ràng hoặc inox quá hẹp để chứa rãnh và hai khoảng lùi.

## Cài và sử dụng

1. Lưu `MHDungKhoi.rhp` vào một thư mục cố định rồi kéo file vào Rhino 8.
2. Mở mô hình đơn vị mm, chạy `MHDungKhoi` và chọn thân khối chính.
3. Quét chọn inox và mica gốc. Nếu chưa có cặp đầy đủ, plugin tìm phần còn thiếu trong các khối đang hiện và cho phép chỉnh sửa. Nhấn Enter và kiểm tra số cặp trước khi dựng.
4. Chỉnh thông số, bấm **Xem trước** rồi chọn **Build** trên dòng lệnh. Nhấn Esc để hủy trước khi dựng.

Mỗi cánh tạo một nhóm gồm inox, mica 8 mm và tay tôn. Bản 0.2 hỗ trợ họ cánh cùng cấu trúc với mẫu. Kiểm tra lại khe hở, độ dày vật liệu và bán kính chấn trước khi gia công.

## Phát triển

- `MH_DungKhoi/Geometry.cs` xử lý hình học, lỗ, đường hàn và kiểm tra va chạm.
- `MH_DungKhoi/Workflow.cs` xử lý chọn đối tượng, hộp thoại, xem trước và tạo nhóm.
- `MH_DungKhoi/Plugin.cs` khai báo plugin và phiên bản.
- `AGENTS.md` ghi quy tắc dựng hình.
- `test_plugin.py` kiểm thử tích hợp trong Rhino trên dữ liệu mẫu riêng.
- [Ghi chú và script TRAN 304](references/TRAN304/README.md) lưu riêng phần bù mica, dời lỗ Ø6 và trải tay tôn. Các thao tác này chưa tích hợp vào lệnh `MHDungKhoi`.
- [Số đo cánh mica](references/CANH-MICA.md) và [khối ốp có cốt MDF](references/KHOI-OP.md) ghi kinh nghiệm rút từ các phòng đã dựng.

Chạy `MH_DungKhoi\build.cmd` trên Windows có Rhino 8. Đóng Rhino trước khi ghi đè bản plugin đang nạp. File đầu ra nằm cạnh mã nguồn.

## Kiểm thử

Nạp plugin, đặt bản gốc `TESTDUNGKHOI.3dm` cạnh `test_plugin.py` và chạy script bằng `_RunPythonScript`. Xem `plugin.log` để đối chiếu 34 cặp và 102 chi tiết hợp lệ. Script phụ thuộc mô hình mẫu, plugin không cần file này. Kho mã không lưu mô hình thiết kế.
