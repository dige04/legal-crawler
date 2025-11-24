# Output Examples

This document provides real examples of both output formats.

## Example Document: Nghị định 06/2006/NĐ-CP

### Structured Format Output

```json
{
  "law_id": "nghi-dinh-06-2006-nd-cp-chinh-phu-18195-d1",
  "title": "Nghị định 06/2006/NĐ-CP của Chính phủ về việc quy định chức năng...",
  "date": "2006-01-09",
  "url": "https://luatvietnam.vn/co-cau-to-chuc/nghi-dinh-06-2006-nd-cp-chinh-phu-18195-d1.html",
  "loai_van_ban": "NGHỊ ĐỊNH",
  "linh_vuc": "CỦA CHÍNH PHỦ SỐ 06/2006/NĐ-CP...",
  "noi_dung": [
    {
      "noi_dung": "1. Cục Quản lý cạnh tranh là tổ chức...",
      "dieu": "Điều 1. Vị trí và chức năng"
    },
    {
      "noi_dung": "1. Xây dựng và trình Bộ trưởng...",
      "dieu": "Điều 2. Nhiệm vụ và quyền hạn..."
    },
    {
      "noi_dung": null,
      "dieu": "Điều 4. Lãnh đạo Cục..."
    }
  ]
}
```

### Flat Format Output

```json
{
  "law_id": "nghi-dinh-06-2006-nd-cp-chinh-phu-18195-d1",
  "title": "Nghị định 06/2006/NĐ-CP của Chính phủ về việc quy định chức năng...",
  "date": "2006-01-09",
  "url": "https://luatvietnam.vn/co-cau-to-chuc/nghi-dinh-06-2006-nd-cp-chinh-phu-18195-d1.html",
  "loai_van_ban": "NGHỊ ĐỊNH",
  "linh_vuc": "CỦA CHÍNH PHỦ SỐ 06/2006/NĐ-CP...",
  "full_content": "Điều 1. Vị trí và chức năng\n\n1. Cục Quản lý cạnh tranh là tổ chức...\n\nĐiều 2. Nhiệm vụ và quyền hạn...\n\n1. Xây dựng và trình Bộ trưởng...\n\nĐiều 4. Lãnh đạo Cục..."
}
```

## Key Differences

1. **Structured Format**:
   - Preserves document hierarchy
   - Enables article-level navigation
   - Suitable for UI display with collapsible sections
   - Larger file size

2. **Flat Format**:
   - Single searchable text field
   - Optimized for full-text search
   - Ideal for NLP/ML applications
   - Smaller file size
