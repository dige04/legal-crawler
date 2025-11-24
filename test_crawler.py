#!/usr/bin/env python3
"""
Quick test of URL crawler - tests just one document type
"""

import json
import logging
import os
import time
from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup

def fetch_page(page, page_index, base_url, search_url_template):
    page_url = f"{search_url_template}{page_index}"
    try:
        time.sleep(1) 
        response = page.goto(page_url, wait_until="domcontentloaded", timeout=30000)
        
        content = page.content()
        
        if "Enable JavaScript and cookies to continue" in content or "Just a moment..." in page.title():
            print(f"⚠️  Cloudflare challenge detected on page {page_index}")
            return []

        soup = BeautifulSoup(content, "html.parser")
        entries = soup.find_all("div", class_="post-type-doc")
        
        if not entries:
            return []

        print(f"✓ Page {page_index} has {len(entries)} documents")

        urls = []
        for product in entries:
            a_tag = product.find("a")
            if a_tag:
                full_url = base_url + a_tag.get("href")
                urls.append(full_url)
        return urls
    except Exception as e:
        print(f"✗ Error on page {page_index}: {e}")
        return []


def main():
    os.makedirs("test_output/urls", exist_ok=True)
    os.makedirs("log", exist_ok=True)

    base_url = "https://luatvietnam.vn"
    
    # Test with just one document type (Lệnh - smallest category)
    doc_id = 26
    type_name = "Lệnh"

    print(f"🧪 Testing URL Crawler with {type_name} (ID: {doc_id})")
    print("=" * 60)

    with sync_playwright() as p:
        print("Launching browser...")
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            viewport={"width": 1280, "height": 720}
        )
        page = context.new_page()
        
        print("Navigating to home page...")
        try:
            page.goto(base_url, timeout=30000)
            time.sleep(3)
            print("✓ Home page loaded")
        except Exception as e:
            print(f"✗ Error loading home page: {e}")
            return

        print(f"\nCrawling {type_name}...")
        
        type_file = f"test_output/urls/{type_name}.json"
        type_urls = set()
        
        search_url_template = (
            f"https://luatvietnam.vn/van-ban/ajax/searchajax?"
            f"Keywords=&DocTypeIds={doc_id}&SearchOptions=1&RowAmount=20&PageIndex="
        )
        
        # Test first 3 pages only
        max_pages = 3
        
        for page_index in range(1, max_pages + 1):
            urls = fetch_page(page, page_index, base_url, search_url_template)
            
            if not urls:
                print(f"No more documents found at page {page_index}")
                break
            
            type_urls.update(urls)
            print(f"  Total collected: {len(type_urls)} URLs")
        
        with open(type_file, "w", encoding="utf-8") as f:
            json.dump(list(type_urls), f, ensure_ascii=False, indent=2)
        
        print(f"\n✅ Test completed!")
        print(f"📊 Results:")
        print(f"   - URLs collected: {len(type_urls)}")
        print(f"   - Saved to: {type_file}")
        
        # Show first 3 URLs
        print(f"\n📋 Sample URLs:")
        for i, url in enumerate(list(type_urls)[:3], 1):
            print(f"   {i}. {url}")
        
        browser.close()


if __name__ == "__main__":
    main()
