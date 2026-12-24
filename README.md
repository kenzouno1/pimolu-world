# Trang giới thiệu Pimolu World

Trang tĩnh của game Pimolu World, 8 thứ tiếng, địa chỉ https://pimolu.resagroup.vn. Đăng thư mục `dist/` lên Cloudflare Pages.

```sh
python3 build.py          # sinh lại dist/, chỉ cần Python, không cài thêm gì
python3 tools/check.py    # kiểm link gãy, hreflang, canonical, heading, JSON-LD, sitemap
npx wrangler pages dev dist   # xem thử đúng cách Cloudflare phục vụ
```

Đừng sửa tay trong `dist/`: mỗi lần chạy `build.py` thư mục này được tạo lại từ đầu.

| Muốn đổi | Sửa ở |
|---|---|
| Link App Store | `app_store_url` trong `content/config.json`, dạng `https://apps.apple.com/.../id123`. Có link thì nút tải và thẻ `apple-itunes-app` tự bật ở mọi tiếng |
| Ngày cập nhật trong sitemap | `updated` trong `content/config.json` |
| Tiêu đề trang | `name` và `subtitle` trong `content/listing.json` (bản chép của nội dung App Store) |
| Chữ trên trang, quyền riêng tư, hỗ trợ | `content/pages.json` |
| Giao diện | `src/site.css` |
| Ảnh | `tools/make-images.py`, đọc hình gốc trong `/home/pc/assets`, ghi vào `src/img/` |
| Font | `uv run --with fonttools --with brotli python tools/make-fonts.py /home/pc/assets/dress-up-studio-store/fonts /home/pc/assets/dress-up-studio-store/fonts`. **Phải chạy lại khi sửa chữ tiếng Nhật, Hàn, Trung**, vì font chỉ chứa những chữ đang dùng |

- `/privacy.html` và `/support.html` là địa chỉ App Store đang trỏ tới. Cloudflare chuyển chúng sang `/privacy` và `/support`; đừng đổi tên hai trang này. Link cũ kiểu `/privacy.html#vi` được `src/legacy-hash.js` đưa tới `/vi/privacy`.
- `dist/_headers` đặt cache và CSP: không script, font hay ảnh từ ngoài. Thêm dịch vụ ngoài thì phải sửa CSP trong `build.py`, và sửa cả trang quyền riêng tư.
- Font theo giấy phép SIL Open Font License: Baloo 2, M PLUS Rounded 1c, Jua, Gowun Dodum, ZCOOL KuaiLe, Noto Sans SC.
