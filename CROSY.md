# Crosy

Crosy là bản fork của [UniClipboard (Unic)](https://github.com/uniclipboard/uniclipboard),
dùng để đồng bộ clipboard giữa Windows, macOS, Linux, Android và iOS: copy ở máy này,
dán ở máy kia.

## Nguồn gốc và giấy phép

- Toàn bộ lịch sử commit của upstream được giữ nguyên. Điểm fork là commit
  `e58f309c` (10/12/2026).
- Mã nguồn dùng giấy phép **AGPL-3.0** (xem [LICENSE](LICENSE)). Nếu phân phối bản
  build của Crosy, hoặc cho người khác dùng qua mạng (ví dụ chạy relay server),
  bạn phải công bố mã nguồn tương ứng theo cùng giấy phép và giữ ghi nhận tác giả gốc.
- Tên hiển thị, icon và mã ứng dụng đã được đổi sang Crosy (xem phần Thương hiệu). Một số
  dòng chữ bên trong giao diện vẫn còn ghi "Unic"; sẽ đổi tiếp ở bước sau.

## Tải và cài đặt

Mỗi lần push, workflow `.github/workflows/crosy-build.yml` build lại cả 4 bản và đăng lên
trang **Releases → crosy-latest** của repo:
https://github.com/Leofantom/Crosy/releases/tag/crosy-latest

| Thiết bị | File | Cách cài |
|---|---|---|
| PC Windows | `Crosy-…-windows-amd64-setup.exe` | Chạy file; nếu SmartScreen chặn thì chọn **More info → Run anyway**. |
| MacBook | `Crosy-…-macos-arm64.dmg` (chip M) / `-macos-amd64.dmg` (Intel) | Kéo vào Applications; lần đầu chuột phải → **Open**. Nếu báo "bị hỏng": `xattr -dr com.apple.quarantine /Applications/Crosy.app` |
| Galaxy Z Fold 7 | `Crosy-…-android-arm64.apk` | Tải trên điện thoại, cho phép cài từ nguồn không rõ, rồi cài. |
| iPhone 12 Pro Max | `Crosy-…-ios-unsigned.ipa` | Phải ký trước khi cài (xem bên dưới). |

### iPhone: vì sao phải ký, và cách cài

Apple chỉ cho cài app đã được ký. Có 2 cách:

1. **Miễn phí, dùng Apple ID thường:** cài [Sideloadly](https://sideloadly.io) trên PC
   hoặc Mac, cắm iPhone bằng cáp, kéo file `.ipa` vào, đăng nhập Apple ID rồi bấm Start.
   Trên iPhone vào **Cài đặt → Cài đặt chung → VPN & Quản lý thiết bị** để tin cậy Apple ID
   đó, và bật **Chế độ nhà phát triển** nếu được hỏi.
   Giới hạn: app hết hạn sau **7 ngày** (cài lại để gia hạn). Tài khoản miễn phí có thể
   không ký được các phần mở rộng (bàn phím, Share, Live Activity); khi đó chọn tuỳ chọn
   gỡ app extensions trong Sideloadly. App chính vẫn chạy được.
2. **Apple Developer Program (99 USD/năm):** ký đúng chuẩn, cài qua TestFlight, không hết
   hạn sau 7 ngày, đủ cả bàn phím và Share Extension. Khi có tài khoản, có thể bật lại
   luồng ký và TestFlight từ `.github/upstream-disabled/workflows/release-ios.yml`.

APK Android hiện được ký bằng khoá debug mẫu của Expo: đủ để cài thử, nhưng cần khoá riêng
trước khi đưa lên Google Play.

## Thương hiệu

Logo gốc nằm trong `branding/`. Mọi icon (Windows `.ico`/`.syso`, macOS `.icns`, tray,
icon iOS, adaptive icon và splash Android) được tạo từ đó bằng:

```bash
python3 tools/crosy/brand.py
```

Sau khi thay file trong `branding/`, chạy lại lệnh trên rồi commit các file được tạo ra.
Tên hiển thị là "Crosy"; mã ứng dụng là `app.crosy.desktop` / `app.crosy.android` /
`app.crosy.ios`.

## Đồng bộ và lưu trữ

Xem [docs/crosy/dong-bo-va-luu-tru.md](docs/crosy/dong-bo-va-luu-tru.md): tốc độ, dữ liệu
nằm ở đâu, những máy chủ nào đang được dùng, và các phương án hạ tầng (không cần Supabase).

## Cấu trúc nhanh

| Thư mục | Vai trò |
|---|---|
| `engine/` | Go SDK lõi: lịch sử, tin cậy thiết bị, pipeline, điều phối đồng bộ |
| `internal/` | Phần triển khai: SQLite, lớp truyền P2P (tailcat), đường LAN trực tiếp (`landirect`), relay |
| `app/service/` | CLI `unic` và daemon `unicd` (không có UI, chạy được trên server) |
| `app/desktop/` | App desktop native cho Windows/macOS/Linux (Go + BoardUI) |
| `app/expo/` + `bindings/` | App mobile Android/iOS (Expo, nhúng Go engine qua gomobile) |
| `cmd/unic-relay/` | Relay server tự host, dùng khi hai thiết bị không kết nối trực tiếp được |

Tài liệu kiến trúc chi tiết của upstream nằm ở `docs/architecture/` và `docs/contracts/`
(phần lớn viết bằng tiếng Trung).

## Build

Cần Go theo phiên bản trong `go.mod` (hiện là 1.27.4; `go` sẽ tự tải toolchain).

Đóng gói desktop giống CI:

```bash
python3 tools/crosy/package_desktop.py windows --arch amd64
```

```bash
python3 tools/crosy/package_desktop.py macos --arch arm64
```

Lệnh Windows chạy được trên mọi hệ điều hành (cần `makensis` để tạo bộ cài); lệnh macOS
phải chạy trên Mac. Kết quả nằm trong `dist/crosy/`.

Chỉ build CLI/daemon:

```bash
make build-headless
```

Lệnh trên tạo `dist/unic` (CLI) và `dist/unicd` (daemon).

```bash
go build -o unic-desktop ./app/desktop/cmd/unic-desktop
```

Lệnh trên build app desktop (trên Linux cần thêm thư viện hệ thống, xem `app/desktop/README.md`).
App mobile: xem `app/expo/README.md`.

Chạy thử hai node trên cùng một máy:

```bash
UNIC_HOME=/tmp/crosyA ./dist/unicd
```

## CI

Các workflow của upstream (ký số, phát hành lên store, nightly E2E, bot tự merge…)
đã được tạm tắt và chuyển sang `.github/upstream-disabled/`, vì chúng cần secrets và
hạ tầng của dự án gốc. Repo này chạy:

- `crosy-ci.yml`: test lõi đồng bộ trên Linux, kiểm tra build trên macOS và Windows.
- `crosy-build.yml`: đóng gói 4 nền tảng và đăng lên release `crosy-latest`.

## Cập nhật từ upstream

```bash
git remote add upstream https://github.com/uniclipboard/uniclipboard.git
```

```bash
git fetch upstream main
```

```bash
git merge upstream/main
```

Nếu upstream sửa workflow, Git thường tự nhận ra file đã được chuyển sang
`.github/upstream-disabled/workflows/`.
