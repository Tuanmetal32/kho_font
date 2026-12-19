---
name: kho-font
description: Kho font tiếng Việt bảng mã cũ (TCVN3/ABC .VnTime .VnArial…, VNI) lưu trên NAS (192.168.1.199 /volume1/docker/kho-font, 1.596 file). Dùng khi người dùng nói "kho font", "tìm font TCVN", "font .VnTime", "font VNI", "cần font tcvn3 để mở file cũ/in/ghép Word", hoặc cần cài/chép font tiếng Việt bảng mã cũ về máy.
---

# Kho font (TCVN3 / VNI)

Vị trí: NAS `192.168.1.199:/volume1/docker/kho-font/` (= `\\192.168.1.199\docker\kho-font`).
- `TCVN3/` 105 font gốc `.Vn…` (H = chữ hoa: `.VnTimeH`) — dùng cho file Word/Excel/CAD cũ gõ TCVN3 (ABC).
- `TCVN3-macOS/` 104 font cùng bảng mã nhưng đổi tên `TCVN-Vn…` để cài được trên macOS (thiếu `.VnArialH`).
- `VNI/` 226 font (VNI-Times, VNI-Helve, VNI 01..30 thư pháp…); `VPS/` 1 font (VPS Truong Sa).
- `TCVN3-VnSeries/` (525): dòng `Vn…` (VnTimes, VnAvantGarde, VNAristote…) từ bộ font CAD/Office; `VNI-ASCII/` (105, tên thành phố); `VF-Free/` (45); `VNI-PS/` (311 Type1 .pfb/.pfm).
- `BienThe-VNI/` (100) và `BienThe-TCVN3/` (70): bản cùng tên với font đã có nhưng khác glyph/metadata, giữ để đối chiếu.
- Nguồn thêm: share SMB `//192.168.1.199/Phan mem` (Office\Font, FullVNI, Autocad\Font), đã quét 19/12; cần tài khoản có quyền đọc (không lưu trong repo).
- `index.csv` (danh mục + sha256), `SHA256SUMS`, `README.md` (nguồn, kết quả kiểm tra trùng).

## Lệnh (máy laodoc32, cần docker)
```bash
S=~/.claude/skills/kho-font/scripts/khofont.py
python3 $S search time            # tìm theo tên, bỏ dấu/hoa thường
python3 $S list TCVN3             # liệt kê một bộ (TCVN3 | TCVN3-macOS | TCVN3-VnSeries | VNI | VNI-ASCII | VNI-PS | VF-Free | VPS | BienThe-VNI | BienThe-TCVN3)
python3 $S get "vntime" --bo TCVN3 --out ~/font-tcvn   # chép font tìm được ra thư mục
python3 $S all TCVN3 --out ~/font-tcvn                  # chép cả bộ
python3 $S verify                 # kiểm sha256 toàn kho (in số file lỗi, 0 = tốt)
```
Máy khác: mở thẳng share NAS ở trên (Windows) và chép thư mục cần.

## Lưu ý
- TCVN3 là bảng mã cũ: chọn đúng font `.Vn…` trong văn bản, bộ gõ chọn bảng mã TCVN3. Chữ hoa dùng font có H.
- Muốn đổi văn bản cũ sang Unicode: dùng bộ chuyển mã (UniKey, `~/Claude/` có công cụ khác nếu cần), không cần font.
- Font nhiều cái có bản quyền EULA: chỉ dùng nội bộ, không đăng công khai/phát hành lại.
- Thêm font mới: chép vào đúng thư mục trên NAS (không sửa/xóa file cũ), chạy lại quét sha256, cập nhật `index.csv` (cả bản trong skill) và `SHA256SUMS`; trùng sha256 hoặc trùng tên thì bỏ.
- Chưa có: VietWare, BK HCM, VISCII (nguồn gốc vps.org, Lê Hoàn, vnisoft đã chết). Công cụ tìm tự động: `~/Claude/kho-font-tim/timfont.py WORKDIR index.csv` (GitHub, archive.org, SourceForge; chạy ~1 giờ), nên lọc bằng sha256 + glyph; 7z lỗi RAR5 nên dùng bsdtar (docker alpine libarchive-tools).

## Kho font Unicode tiếng Việt (miễn phí, dùng thương mại được)
- NAS `/volume1/docker/kho-font-unicode/` (890 MB): 335 họ, 1.141 file, giấy phép OFL/Apache/UFL (kèm file giấy phép từng họ). Chỉ SANS_SERIF/SERIF/MONOSPACE có tiếng Việt; cột `phu_hop` trong `index.csv` = `van-ban` hoặc `van-ban + ban-ve` (nén/hẹp/mono, rõ nét như bản vẽ kỹ thuật). Arimo/Tinos/Cousine tương thích số đo Arial/Times New Roman/Courier New.
- Tự cập nhật: timer systemd user `kho-font-unicode.timer` (Chủ nhật 10:07, `Persistent`), script `~/Claude/kho-font-unicode/tai-font-unicode.py` (nguồn github.com/google/fonts; bỏ qua nếu commit không đổi; `--force` để ép; log `~/Claude/kho-font-unicode/log.txt`; tự xóa thư mục tạm). Chạy ngay: `systemctl --user start kho-font-unicode.service`.
