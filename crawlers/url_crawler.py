#!/usr/bin/env python3
"""
Step 1: URL Crawler
Crawls luatvietnam.vn to collect all legal document URLs by category.
"""

import json
import logging
import os
import time
from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup

def fetch_page(page, page_index, base_url, search_url_template):
    page_url = f"{search_url_template}{page_index}"
    retries = 3
    for attempt in range(retries):
        try:
            time.sleep(1) 
            response = page.goto(page_url, wait_until="domcontentloaded", timeout=30000)
            
            content = page.content()
            
            # Basic check for Cloudflare challenge or error
            if "Enable JavaScript and cookies to continue" in content or "Just a moment..." in page.title():
                logging.error(f"Cloudflare challenge detected on page {page_index}. Attempt {attempt+1}/{retries}")
                time.sleep(5)
                continue

            soup = BeautifulSoup(content, "html.parser")
            entries = soup.find_all("div", class_="post-type-doc")
            
            if not entries:
                if "Access denied" in page.title():
                     logging.error(f"Access denied on page {page_index}. Attempt {attempt+1}/{retries}")
                     time.sleep(5)
                     continue
                return []

            print(f"Page {page_index} has {len(entries)} documents.")

            urls = []
            for product in entries:
                a_tag = product.find("a")
                if a_tag:
                    full_url = base_url + a_tag.get("href")
                    urls.append(full_url)
            return urls
        except Exception as e:
            logging.error(f"Error requesting {page_url}: {e}. Attempt {attempt+1}/{retries}")
            time.sleep(3)
    
    return []


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Crawl legal document URLs")
    parser.add_argument("--output", default="output/urls", help="Output directory for URL files")
    args = parser.parse_args()
    
    os.makedirs(args.output, exist_ok=True)
    os.makedirs("log", exist_ok=True)
    logging.basicConfig(filename="log/url_crawler.log", level=logging.ERROR)

    base_url = "https://luatvietnam.vn"
    
    # Mapping DocTypeIds to Names
    doc_types = {
        2: "Công ước",
        4: "Chỉ thị",
        5: "Hướng dẫn",
        7: "Hiến pháp",
        8: "Hiệp định",
        9: "Hiệp ước",
        10: "Luật",
        11: "Nghị định",
        12: "Nghị định thư",
        13: "Nghị quyết",
        14: "Pháp lệnh",
        15: "Quy định",
        16: "Quy chế",
        21: "Thông tư",
        22: "Thông tư liên tịch",
        26: "Lệnh",
        58: "Bộ luật",
        113: "Điều ước quốc tế"
    }

    with sync_playwright() as p:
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
        except Exception as e:
            print(f"Error loading home page: {e}")

        for doc_id, type_name in doc_types.items():
            print(f"\n=== Crawling {type_name} (ID: {doc_id}) ===")
            
            type_file = os.path.join(args.output, f"{type_name}.json")
            type_urls = set()
            if os.path.exists(type_file):
                try:
                    with open(type_file, "r", encoding="utf-8") as f:
                        type_urls.update(json.load(f))
                    print(f"Loaded {len(type_urls)} existing URLs for {type_name}")
                except:
                    pass
            
            search_url_template = (
                f"https://luatvietnam.vn/van-ban/ajax/searchajax?"
                f"Keywords=&DocTypeIds={doc_id}&SearchOptions=1&RowAmount=20&PageIndex="
            )
            
            page_index = 1
            max_pages = 2000
            consecutive_empty = 0
            
            while page_index <= max_pages:
                print(f"{type_name} - Page {page_index}...", end="\r")
                urls = fetch_page(page, page_index, base_url, search_url_template)
                
                if not urls:
                    consecutive_empty += 1
                    if consecutive_empty >= 5:
                        print(f"\n{type_name} - Finished at page {page_index}")
                        break
                else:
                    consecutive_empty = 0
                    type_urls.update(urls)
                
                if page_index % 5 == 0:
                     with open(type_file, "w", encoding="utf-8") as f:
                        json.dump(list(type_urls), f, ensure_ascii=False, indent=2)
                
                page_index += 1
            
            with open(type_file, "w", encoding="utf-8") as f:
                json.dump(list(type_urls), f, ensure_ascii=False, indent=2)
            print(f"Saved {len(type_urls)} URLs for {type_name}")
            
        browser.close()

    print(f"\nCompleted crawling all document types.")


if __name__ == "__main__":
    main()
