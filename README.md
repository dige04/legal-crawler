# Legal Document Delivery Pipeline

A complete, self-contained pipeline for crawling, downloading, parsing, and formatting Vietnamese legal documents from luatvietnam.vn.

## Overview

This pipeline consists of three main stages:

1. **URL Crawling** - Collect document URLs by category
2. **HTML Download** - Download full HTML content for each URL
3. **Processing** - Parse HTML and generate structured/flat JSON outputs

## Directory Structure

```
delivery_preparation/
├── main.py                      # Main processing script (Step 3)
├── requirements.txt             # Python dependencies
├── crawlers/                    # URL collection and download (Steps 1-2)
│   ├── url_crawler.py           # Step 1: Collect URLs
│   └── html_downloader.py       # Step 2: Download HTML
├── processors/                  # Content processing (Step 3)
│   ├── html_parser.py           # Parse HTML to structured data
│   └── formatters.py            # Format to Structured/Flat outputs
├── README.md                    # This file
├── SCHEMA.md                    # Output JSON schema documentation
└── EXAMPLES.md                  # Example outputs
```

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
playwright install chromium
```

### 2. Create Output Directory

```bash
mkdir -p output
```

## Complete Pipeline Usage

### Step 1: Crawl URLs

Collect all legal document URLs from luatvietnam.vn:

```bash
python3 crawlers/url_crawler.py --output output/urls
```

**Output:** `output/urls/*.json` (one file per document category)

### Step 2: Download HTML

Download HTML content for all collected URLs:

```bash
python3 crawlers/html_downloader.py --input output/urls --output output/html
```

**Output:** `output/html/<category>/*.html` and `*_meta.json`

### Step 3: Process to Final JSON

Parse HTML and generate both structured and flat JSON formats:

```bash
python3 main.py --input output/html --output output/delivery
```

**Output:**
- `output/delivery/structured/` - Hierarchical format
- `output/delivery/flat/` - Consolidated content format

## Quick Start (All Steps)

Run the complete pipeline:

```bash
# Step 1: Crawl URLs
python3 crawlers/url_crawler.py --output output/urls

# Step 2: Download HTML
python3 crawlers/html_downloader.py --input output/urls --output output/html

# Step 3: Process to JSON
python3 main.py --input output/html --output output/delivery
```

## Output Formats

### Structured Format
Preserves document hierarchy (chapters, articles, content). Best for:
- UI applications with navigation
- Article-level referencing
- Structured analysis

### Flat Format
Single `full_content` field. Best for:
- Full-text search engines
- NLP/ML applications
- RAG (Retrieval-Augmented Generation)

See [SCHEMA.md](SCHEMA.md) for detailed format specifications and [EXAMPLES.md](EXAMPLES.md) for sample outputs.

## Notes

- **Rate Limiting:** The crawlers include delays to avoid overloading the server
- **Cloudflare:** Uses Playwright to handle JavaScript-based protection
- **Resumable:** All steps save progress and can resume if interrupted
- **Parallel Processing:** Step 3 uses multi-threading for faster processing

## Independent Usage

This directory is fully self-contained. Copy it to any location and run the pipeline with your own output directory structure.
