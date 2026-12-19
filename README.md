# kho_font — Kho font tiếng Việt

Công cụ và danh mục để xây dựng, tìm và tự cập nhật kho font tiếng Việt (lưu trên NAS riêng).

> **Repo này không chứa file font.** Nhiều font TCVN3/VNI là font có bản quyền (EULA), chỉ dùng nội bộ. Repo chỉ có mã nguồn, danh mục (`index.csv`: tên, bộ, sha256) và cấu hình lịch chạy.

## Nội dung
| Thư mục | Mô tả |
|---|---|
| `skill/kho-font/` | Skill Claude Code `kho-font`: `khofont.py search/list/get/all/verify` để tìm và chép font từ NAS; `index.csv` là danh mục 1.596 font bảng mã cũ (TCVN3/ABC `.VnTime`, VNI, VPS, Type1…) |
| `tim-font/timfont.py` | Quét GitHub, archive.org, SourceForge… tìm font mới, lọc trùng theo sha256/glyph/tên với danh mục |
| `font-unicode/tai-font-unicode.py` | Tải font Unicode tiếng Việt **miễn phí, dùng thương mại được** (OFL/Apache/UFL) từ `google/fonts`: sans/serif/mono, hợp văn bản và bản vẽ kỹ thuật |
| `font-unicode/systemd/` | Timer systemd (user) chạy mỗi Chủ nhật 10:07 |

## Quy tắc kho
- TCVN3/VNI: không sửa/xóa file đã lưu, chỉ thêm; bản trùng tên khác glyph xếp vào `BienThe-*`.
- Font Unicode: giữ file giấy phép của từng họ; chỉ SANS_SERIF/SERIF/MONOSPACE có tiếng Việt.
- Xong việc luôn xóa thư mục tạm.

## Cấu hình cần có
Địa chỉ NAS (`192.168.1.199`, NFS `/volume1/docker`) và volume Docker `khofont_nas` được tạo tự động trong script; sửa nếu dùng NAS khác. Không lưu mật khẩu trong repo.
