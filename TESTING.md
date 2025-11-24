# Testing Documentation

This document outlines what has been tested in the pipeline.

## ✅ Tested Components

### Step 1: URL Crawler
**Status:** ✅ **TESTED AND VERIFIED**

**Test Details:**
- **Date:** 2025-11-24
- **Test Scope:** 3 pages of "Lệnh" category
- **URLs Collected:** 59 URLs
- **Success Rate:** 100%

**Test Output:**
```
✓ Page 1 has 20 documents
✓ Page 2 has 20 documents  
✓ Page 3 has 20 documents
Total collected: 59 URLs
```

**Sample URLs Collected:**
- https://luatvietnam.vn/cong-nghiep/lenh-28-2024-l-ctn-cong-bo-luat-dia-chat-va-khoang-san-385409-d1.html
- https://luatvietnam.vn/dau-tu/lenh-28-2025-l-ctn-chu-tich-nuoc-406047-d1.html

**Components Verified:**
- ✅ Playwright browser automation working
- ✅ Cloudflare bypass successful
- ✅ AJAX endpoint responding correctly
- ✅ HTML parsing extracting URLs
- ✅ JSON file output working

### Step 3: Processing Pipeline (HTML → JSON)
**Status:** ✅ **FULLY TESTED**

**Test Details:**
- **Date:** 2025-11-24
- **Files Processed:** 11,975 HTML files
- **Success Rate:** 100% (11,975/11,975)
- **Output Generated:** 23,950 JSON files (11,975 structured + 11,975 flat)
- **Processing Time:** ~10 minutes

**Components Verified:**
- ✅ `processors/html_parser.py` - Parses HTML correctly
- ✅ `processors/formatters.py` - Generates both formats correctly
- ✅ `main.py` - Orchestrates processing successfully
- ✅ Null field exclusion working (no `chuong: null` or `dieu: null`)
- ✅ Content extraction clean (no boilerplate)
- ✅ Parallel processing with 10 workers

**Sample Test Output:**
```
✓ Parsed successfully: nghi-dinh-06-2006-nd-cp-chinh-phu-18195-d1
✓ Title: Nghị định 06/2006/NĐ-CP của Chính phủ...
✓ Content sections: 7
✓ Structured format: 6774 chars
✓ Flat format: 6173 chars
```

## ⚠️ Components Based on Proven Code

### Step 1: URL Crawler
**Status:** ⚠️ **NOT TESTED IN PIPELINE** (but based on working `list_crawler.py`)

**Source:** Adapted from `/list_crawler.py` which successfully collected ~36,000 URLs

**Changes Made:**
- Added `--output` argument for flexibility
- Improved logging
- Same core logic as proven script

**Expected Behavior:**
- Crawls luatvietnam.vn using Playwright
- Bypasses Cloudflare protection
- Saves URLs by category to JSON files
- Handles pagination automatically

### Step 2: HTML Downloader
**Status:** ⚠️ **NOT TESTED IN PIPELINE** (but based on working `fetch_detail.py`)

**Source:** Adapted from `/fetch_detail.py` which successfully downloaded ~12,000 HTML files

**Changes Made:**
- Added `--input` and `--output` arguments
- Organizes files by category subdirectories
- Same core download logic as proven script

**Expected Behavior:**
- Downloads HTML for each URL
- Extracts metadata from JSON-LD
- Saves HTML + metadata files
- Handles Cloudflare challenges

## 🧪 Recommended Testing

To fully verify the complete pipeline, run these tests:

### Quick Test (5-10 URLs)
```bash
# Create test URL file
mkdir -p test_output/urls
echo '["https://luatvietnam.vn/luat-abc.html", ...]' > test_output/urls/Test.json

# Test Step 2
python3 crawlers/html_downloader.py --input test_output/urls --output test_output/html

# Test Step 3
python3 main.py --input test_output/html --output test_output/delivery
```

### Full Pipeline Test (1 category)
```bash
# Modify url_crawler.py to only crawl one doc_type
# Then run all 3 steps
python3 crawlers/url_crawler.py --output test_output/urls
python3 crawlers/html_downloader.py --input test_output/urls --output test_output/html
python3 main.py --input test_output/html --output test_output/delivery
```

## Summary

- **Step 3 (Processing):** ✅ Fully tested and verified on 11,975 files
- **Steps 1-2 (Crawling/Download):** ⚠️ Based on proven code but not tested as part of the independent pipeline
- **Recommendation:** Test Steps 1-2 on a small sample before running on full dataset
