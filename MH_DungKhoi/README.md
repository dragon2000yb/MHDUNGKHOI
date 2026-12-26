# MH Dựng Khối 0.2.1

Plugin C# cho Rhino 8 trên Windows. Chạy ngoại tuyến bằng lệnh `MHDungKhoi`. Plugin sử dụng hình học trong tài liệu hiện hành, không đọc file mẫu khi dựng.

Plugin đo bề rộng từng phần inox và độ dày mica gốc theo hình học. Có thể chọn nhiều kích thước cùng lượt. Inox giữ nguyên bề rộng, mica mới dày 8 mm, mỗi má rộng (bề rộng inox − 8 mm) / 2. Hai mặt tôn lùi 2 mm mỗi bên. Mica gốc phải nằm giữa và khớp hai đầu đường đỡ. Plugin bỏ qua cặp không rõ ràng hoặc inox quá hẹp để chứa rãnh và hai khoảng lùi.

## Dùng ngay

1. Mở mô hình đơn vị mm. Để thử lại trên mẫu, mở bản sao của `TESTDUNGKHOI.3dm` và dùng mô-đun bên trái. Các cánh đã build không phải đầu vào.
2. Gõ `MHDungKhoi` rồi Enter. Chọn thân khối chính tại mặt hàn. Nếu thân nằm trong nhóm, chỉ cần bấm vào chính mặt thân.
3. Quét cả phần inox và mica gốc của một hoặc nhiều cánh rồi Enter. Có thể quét cả LED. Nếu vùng chọn chưa có cặp nào, plugin tìm nửa còn thiếu trong các khối đang hiện và cho phép chỉnh sửa. Chỉ ghép khi kết quả duy nhất và ít nhất một phần thuộc vùng chọn. Kiểm tra số chi tiết tự ghép trên tiêu đề trước khi dựng. Nếu vùng chọn đã có cặp đầy đủ, plugin chỉ dựng những cặp đầy đủ đó. Plugin giữ nguyên đường LED. Các khối không ghép được sẽ bị bỏ qua. Kiểm tra số cặp trước khi tiếp tục.
4. Chọn thông số trong hộp thoại. Để mặc định cho mẫu V5. Khi tùy chọn dùng mẫu bật, plugin lấy hai khoảng chừa theo chiều dài đường đỡ mica nếu khớp một trong 17 mẫu với dung sai 0,02 mm. Nếu khác, plugin dùng hai giá trị nhập tay. Bỏ chọn để luôn dùng số nhập tay.
5. Bấm **Xem trước**. Rhino hiện đường biên inox màu cyan, mica xanh dương và tay tôn cam. Trong lúc kiểm tra nhiều cánh, đợi Rhino tính xong. Xem số cánh và khoảng tâm vít trên dòng lệnh.
6. Chọn **Build** trên dòng lệnh để thêm hình học. Esc ở bước xem trước sẽ hủy. Ctrl+Z ngay sau khi dựng để hoàn tác cả lượt.

## Kiểm tra

Mỗi lượt tạo ba layer có cùng tiền tố `MH_`. Mỗi cánh gồm một nhóm inox, mica và tay tôn. Tắt tạm hai layer INOX và MICA_8 để xem tay tôn. Đối tượng đầu vào được ẩn nếu giữ tùy chọn mặc định.

Tay tôn mặc định 120 mm, chừa 2 mm, chân mica 12 mm, mica 8 mm và ba trục lỗ Ø6. Khoảng tâm hai vít tôn có thể thu hẹp theo mặt hàn. Plugin thử lồng theo bước 2 mm và kiểm tra giao nhau giữa các bộ cùng lượt. Inox và tôn là các mặt hở. Chưa tính độ dày vật liệu, bán kính chấn, dung sai gia công, khoảng thao tác dụng cụ hoặc các vật cản ngoài vùng chọn.

## Phạm vi

Bản 0.2 hỗ trợ họ cánh giống mẫu, có thân đứng theo Z, đường đáy inox là cạnh dài nhất, mica nằm giữa hai má. Đầu gần thân là gốc. Đầu ngoài có thể cao hoặc thấp hơn gốc. Chọn đúng thành đứng tiếp giáp với chân cánh. Inox và mica nguồn phải là khối kín Brep hoặc Extrusion riêng. Nếu không nhận diện đủ, hủy và thử từng cánh. Các hình khác họ cần được kiểm tra riêng.

## Cài trên máy khác

Giải nén vào thư mục cố định và kéo `MHDungKhoi.rhp` vào Rhino 8. Không di chuyển file sau khi nạp. Máy đang phát triển đã nạp plugin từ thư mục MH_DungKhoi. Không cần chạy thêm script để dùng lệnh.

## Biên dịch

Đóng Rhino nếu cần ghi đè file đang được nạp. Chạy `build.cmd` trong thư mục mã nguồn trên Windows có Rhino 8 và trình biên dịch .NET Framework. Điều chỉnh biến R nếu Rhino được cài ở thư mục khác.
