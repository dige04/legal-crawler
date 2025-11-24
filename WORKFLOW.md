# Pipeline Workflow

This document visualizes the complete data flow through the pipeline.

## Pipeline Stages

```
┌─────────────────────────────────────────────────────────────────┐
│                         STAGE 1: URL CRAWLING                   │
│                     crawlers/url_crawler.py                     │
└─────────────────────────────────────────────────────────────────┘
                                  │
                                  │ Crawls luatvietnam.vn
                                  │ Bypasses Cloudflare
                                  │
                                  ▼
                    ┌──────────────────────────┐
                    │   output/urls/*.json     │
                    │   (18 category files)    │
                    │   ~36,000 URLs total     │
                    └──────────────────────────┘
                                  │
                                  │
┌─────────────────────────────────────────────────────────────────┐
│                      STAGE 2: HTML DOWNLOAD                     │
│                   crawlers/html_downloader.py                   │
└─────────────────────────────────────────────────────────────────┘
                                  │
                                  │ Downloads each URL
                                  │ Extracts metadata
                                  │
                                  ▼
              ┌────────────────────────────────────┐
              │   output/html/<category>/*.html    │
              │   output/html/<category>/*_meta.json│
              │   ~12,000-36,000 documents         │
              └────────────────────────────────────┘
                                  │
                                  │
┌─────────────────────────────────────────────────────────────────┐
│                    STAGE 3: PARSING & FORMATTING                │
│                           main.py                               │
└─────────────────────────────────────────────────────────────────┘
                                  │
                    ┌─────────────┴─────────────┐
                    │                           │
                    ▼                           ▼
        ┌────────────────────┐      ┌────────────────────┐
        │  processors/       │      │  processors/       │
        │  html_parser.py    │      │  formatters.py     │
        │                    │      │                    │
        │  Parses HTML       │──────▶  Formats data     │
        │  Extracts content  │      │  2 output types    │
        └────────────────────┘      └────────────────────┘
                                              │
                        ┌─────────────────────┴─────────────────────┐
                        │                                           │
                        ▼                                           ▼
          ┌──────────────────────────┐              ┌──────────────────────────┐
          │ output/delivery/         │              │ output/delivery/         │
          │ structured/              │              │ flat/                    │
          │                          │              │                          │
          │ • Preserves hierarchy    │              │ • Single content field   │
          │ • Chapter/Article fields │              │ • Concatenated text      │
          │ • UI-friendly            │              │ • Search-optimized       │
          └──────────────────────────┘              └──────────────────────────┘
```

## Processing Statistics

Based on a typical run:

| Stage | Input | Output | Time Estimate |
|-------|-------|--------|---------------|
| URL Crawling | luatvietnam.vn | ~36,000 URLs | 2-4 hours |
| HTML Download | 36,000 URLs | ~12,000-36,000 HTML files | 8-12 hours |
| Parsing & Formatting | 12,000 HTML files | 24,000 JSON files | 10-15 minutes |

**Note:** Times vary based on network speed, server response, and number of worker threads.

## Data Flow Details

### Stage 1 → Stage 2
- Input: Document type IDs (18 categories)
- Output: JSON files with arrays of URLs, organized by category
- Key: URLs are deduplicated and saved periodically

### Stage 2 → Stage 3
- Input: URL lists from Stage 1
- Output: HTML files + metadata JSON files, organized by category
- Key: Metadata extracted from JSON-LD in HTML

### Stage 3 Output
- Input: HTML files from Stage 2
- Output: Two parallel outputs (structured + flat)
- Key: Same content, different formats for different use cases
