# Output Schema Documentation

This document describes the JSON schema for both output formats.

## Structured Format Schema

The structured format preserves the hierarchical organization of legal documents.

```json
{
  "law_id": "string",           // Unique identifier for the document
  "title": "string",             // Full title of the legal document
  "date": "YYYY-MM-DD",          // Publication date
  "url": "string",               // Source URL
  "loai_van_ban": "string",      // Document type (e.g., "Nghị định", "Luật")
  "linh_vuc": "string",          // Legal domain/field
  "noi_dung": [                  // Array of content sections
    {
      "noi_dung": "string",      // Content text
      "dieu": "string",          // Article title (optional)
      "chuong": "string"         // Chapter title (optional)
    }
  ]
}
```

### Field Notes:
- `chuong` and `dieu` fields are only included when they have values (not null)
- `noi_dung` array contains the document structure broken down by chapters and articles
- Each item in `noi_dung` always has a `noi_dung` field, with optional `dieu` and `chuong`

## Flat Format Schema

The flat format consolidates all content into a single searchable field.

```json
{
  "law_id": "string",           // Unique identifier for the document
  "title": "string",             // Full title of the legal document
  "date": "YYYY-MM-DD",          // Publication date
  "url": "string",               // Source URL
  "loai_van_ban": "string",      // Document type
  "linh_vuc": "string",          // Legal domain/field
  "full_content": "string"       // All content concatenated with double newlines
}
```

### Field Notes:
- `full_content` contains all chapters, articles, and content concatenated
- Sections are separated by double newlines (`\n\n`)
- Order is preserved: Chapter → Article → Content
