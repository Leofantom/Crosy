# Crosy đồng bộ thế nào, dữ liệu nằm ở đâu, có cần Supabase không?

Tóm tắt: **không cần Supabase hay bất kỳ database đám mây nào.** Mỗi thiết bị giữ lịch sử
clipboard trong một file SQLite trên chính máy đó, còn nội dung được gửi thẳng từ máy này
sang máy kia (P2P) và được mã hoá đầu-cuối. Server chỉ đóng vai trò hỗ trợ: giúp hai máy
tìm thấy nhau, chuyển tiếp khi không nối thẳng được, và giữ hộ tạm thời (tuỳ chọn) khi máy
nhận đang tắt.

## 1. Một lần Ctrl+C → Ctrl+V đi qua những bước nào

```text
Máy A: Ctrl+C
  → Crosy thấy clipboard đổi → lưu vào SQLite của máy A
  → chọn đường gửi tới từng máy đã ghép cặp, theo thứ tự ưu tiên:
      1. LAN trực tiếp      (cùng Wi-Fi/mạng nội bộ: nhanh nhất)
      2. P2P xuyên NAT      (khác mạng, hai máy "đục lỗ" NAT để nối thẳng)
      3. DERP relay         (không nối thẳng được: đi vòng qua máy chủ chuyển tiếp, vẫn mã hoá)
      4. Hybrid Relay       (máy nhận đang offline: gửi bản mã hoá lên server, máy nhận lấy sau)
Máy B: nhận → giải mã → lưu vào SQLite của máy B → ghi vào clipboard hệ thống
  → Ctrl+V là dán được
```

Ba đường đầu là "online": hai máy đang bật thì dữ liệu đi ngay, không lưu ở đâu cả ngoài
hai máy. Riêng đường 4 có lưu tạm trên server, và chỉ dùng khi bạn bật Relay.

## 2. Tốc độ

- **Cùng mạng Wi-Fi/LAN** (PC, MacBook, Z Fold 7, iPhone ở nhà hoặc văn phòng): đường LAN
  trực tiếp (`internal/landirect`) chuyển dữ liệu qua kết nối TCP có xác thực giữa hai máy,
  không qua internet. Với đoạn text thì độ trễ chủ yếu là thời gian mạng nội bộ, thường cảm
  giác gần như tức thì. Đây là ước lượng; tôi chưa đo trên thiết bị thật.
- **Khác mạng** (ví dụ điện thoại dùng 4G/5G): đi P2P xuyên NAT. Nếu NAT không cho nối
  thẳng thì đi vòng qua DERP, chậm hơn vì thêm một chặng tới máy chủ chuyển tiếp.
- **Dữ liệu lớn** (ảnh, file): được chia khối 1 MiB, có tiến độ và có thể tiếp tục sau khi
  rớt mạng. Khi Relay được bật, engine còn có cơ chế "hedge": nếu P2P chậm thì gửi thêm
  qua relay và lấy đường nào tới trước (`engine/hedge_send.go`).
- **Điện thoại** là chỗ dễ chậm nhất: Android/iOS hạn chế app chạy nền. iOS không cho app
  đọc clipboard liên tục ở nền, nên trên iPhone thường phải mở app, hoặc dùng bàn phím
  Crosy / Share Extension / Shortcut để gửi và nhận.

Muốn có số liệu cụ thể, bước tiếp theo nên làm là đo độ trễ "copy ở A → dán được ở B" trên
chính 4 thiết bị của bạn.

## 3. Dữ liệu được lưu ở đâu

| Nơi | Lưu gì | Đường dẫn |
|---|---|---|
| Windows | Lịch sử (SQLite), khoá thiết bị, cấu hình | `%APPDATA%\unic\` (bản portable: thư mục `data\` cạnh file chạy) |
| macOS | như trên | `~/Library/Application Support/unic/` |
| Android / iOS | như trên | Trong vùng dữ liệu riêng của app (sandbox) |

Thư mục vẫn mang tên `unic` vì đó là mã gốc; đổi tên sẽ cần thêm chuyển đổi dữ liệu.
Lịch sử mặc định không giới hạn số mục. Chỉnh trong cấu hình `[history] max_items` /
`retention_days`.

## 4. Các máy chủ bên ngoài mà bản hiện tại đang dùng

Bản Crosy hiện tại vẫn trỏ tới các máy chủ công khai của dự án gốc UniClipboard:

| Dịch vụ | Địa chỉ mặc định | Dùng để | Bắt buộc? |
|---|---|---|---|
| Rendezvous | `rendezvous.uniclipboard.app` | Đổi mã ghép cặp 6 số ra địa chỉ thiết bị | Chỉ lúc ghép cặp bằng mã |
| DERP map / DERP | `tailcat.dev/derpmap.json` | Danh sách máy chủ chuyển tiếp P2P khi không nối thẳng được | Chỉ khi hai máy khác mạng |
| Hybrid Relay | `relay.uniclipboard.app` | Giữ hộ bản mã hoá khi máy nhận offline | **Tắt mặc định**; cần đăng nhập Unic Cloud |
| Unic Cloud | `cloud.uniclipboard.app` | Tài khoản cho Relay chính thức | Không |
| Plugin mirror | `plugins.uniclipboard.app` | Chợ plugin | Không |
| Cập nhật app | `release.uniclipboard.app` | **Đã tắt trong bản Crosy**, để app không bị cập nhật đè thành Unic | — |

Nội dung clipboard luôn được mã hoá đầu-cuối (Ed25519/X25519, AES-256-GCM), nên các máy chủ
trên không đọc được nội dung. Chúng chỉ thấy siêu dữ liệu như kích thước và thời điểm.

## 5. Phương án hạ tầng cho Crosy

| Phương án | Bạn cần làm | Ưu | Nhược |
|---|---|---|---|
| **A. Giữ nguyên** (mặc định hiện tại) | Không gì cả | Dùng được ngay, miễn phí | Phụ thuộc server của dự án khác; họ có thể đổi hoặc tắt bất cứ lúc nào |
| **B. Tự host phần cần thiết** | Một VPS nhỏ chạy rendezvous + `cmd/unic-relay` (cần một object storage kiểu S3: Cloudflare R2, MinIO…); có thể tự chạy DERP (`derper`) | Chủ động hoàn toàn, có giao hàng offline | Tốn chút công vận hành và vài USD/tháng |
| **C. Chỉ dùng LAN** | Tắt relay; ghép cặp bằng mã khi đang cùng mạng | Không cần server nào | Không sync được khi khác mạng |

Supabase không giúp ích gì nhiều ở đây: kiến trúc của dự án là P2P + relay zero-knowledge
trên S3, không cần Postgres. Supabase Storage có API tương thích S3, nên về lý thuyết có
thể làm object storage cho `unic-relay` ở phương án B. Cloudflare R2 hoặc MinIO thì hợp
hơn vì đó là các lựa chọn tài liệu upstream nhắc tới.

Gợi ý: dùng phương án A để thử ngay, khi bắt đầu dùng hằng ngày thì chuyển sang B.
