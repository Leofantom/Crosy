Bản build tự động của Crosy để thử nghiệm. Các bản này chưa được ký bằng chứng chỉ trả phí, nên lần đầu cài mỗi hệ điều hành sẽ cảnh báo một lần.

| Thiết bị | File | Cách cài |
|---|---|---|
| PC Windows | `Crosy-…-windows-amd64-setup.exe` | Chạy file. Nếu SmartScreen chặn: **More info → Run anyway**. Không cần quyền admin. (Bản `-portable.zip` giải nén là chạy; bản `arm64` dành cho PC chip ARM.) |
| MacBook | `Crosy-…-macos-arm64.dmg` (chip M) hoặc `-macos-amd64.dmg` (chip Intel) | Mở dmg, kéo Crosy vào Applications. Lần đầu: chuột phải vào Crosy → **Open → Open**. Nếu báo "bị hỏng", chạy `xattr -dr com.apple.quarantine /Applications/Crosy.app` trong Terminal. |
| Galaxy Z Fold 7 (Android) | `Crosy-…-android-arm64.apk` | Mở link này trên điện thoại, tải APK, cho phép trình duyệt "cài ứng dụng không rõ nguồn" rồi cài. |
| iPhone 12 Pro Max | `Crosy-…-ios-unsigned.ipa` | Cần ký trước khi cài, ví dụ dùng Sideloadly trên PC/Mac với Apple ID của bạn. Xem hướng dẫn chi tiết trong `CROSY.md`. |

Ghép cặp: mở Crosy trên máy thứ nhất → **Devices → Add device** để lấy mã 6 số, nhập mã đó trên máy thứ hai, so khớp dấu vân tay rồi bấm **Accept** trên cả hai máy.
