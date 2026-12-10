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
- Tên "Unic"/"UniClipboard" và logo là của dự án gốc. Nếu phát hành Crosy công khai,
  nên đổi tên và icon hiển thị cho người dùng (việc này chưa làm).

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
hạ tầng của dự án gốc. Repo này chỉ chạy `.github/workflows/crosy-ci.yml`: build
`unic`/`unicd` và chạy test lõi đồng bộ trên Linux, macOS và Windows.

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
