#!/usr/bin/env python3
"""
Step 2: HTML Downloader
Downloads HTML content for each URL collected in Step 1.
"""

import json
import logging
import os
import time
import glob
from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup

def process_url(page, url, output_dir, category_name):
    try:
        response = page.goto(url, wait_until="domcontentloaded", timeout=30000)
        
        content = page.content()
        if "Enable JavaScript and cookies to continue" in content or "Just a moment..." in page.title():
            logging.error(f"Cloudflare challenge detected for {url}")
            time.sleep(5)
            return False

        soup = BeautifulSoup(content, "html.parser")

        # Extract metadata from JSON-LD
        metadata_raw = soup.find("script", type="application/ld+json")
        if metadata_raw is None:
            logging.error(f"No metadata found: {url}")
            return False

        try:
            metadata_json = json.loads(metadata_raw.string)
        except:
            logging.error(f"Error parsing JSON metadata: {url}")
            return False

        law_id_raw = metadata_json.get("legislationIdentifier")
        if not law_id_raw:
            law_id = url.split("/")[-1].replace(".html", "")
        else:
            law_id = law_id_raw.replace("/", "-")

        title = metadata_json.get("name", "")
        date = metadata_json.get("legislationDate", "")

        # Save to category subdirectory
        category_dir = os.path.join(output_dir, category_name)
        os.makedirs(category_dir, exist_ok=True)
        
        html_path = os.path.join(category_dir, f"{law_id}.html")
        with open(html_path, "w", encoding="utf-8") as f:
            f.write(content)

        meta_path = os.path.join(category_dir, f"{law_id}_meta.json")
        metadata_to_save = {"law_id": law_id, "title": title, "date": date, "url": url}
        with open(meta_path, "w", encoding="utf-8") as f:
            json.dump(metadata_to_save, f, ensure_ascii=False, indent=2)
            
        return True
    except Exception as e:
        logging.error(f"Error processing {url}: {e}")
        return False


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Download HTML for legal documents")
    parser.add_argument("--input", default="output/urls", help="Directory containing URL JSON files")
    parser.add_argument("--output", default="output/html", help="Output directory for HTML files")
    args = parser.parse_args()
    
    os.makedirs(args.output, exist_ok=True)
    os.makedirs("log", exist_ok=True)
    logging.basicConfig(filename="log/html_downloader.log", level=logging.ERROR)
    
    category_files = glob.glob(os.path.join(args.input, "*.json"))
    
    if not category_files:
        print("No URL files found.")
        return

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
            viewport={"width": 1280, "height": 720}
        )
        page = context.new_page()

        for category_file in category_files:
            category_name = os.path.splitext(os.path.basename(category_file))[0]
            print(f"\n=== Processing {category_name} ===")
            
            with open(category_file, "r", encoding="utf-8") as f:
                urls = json.load(f)
            
            print(f"Found {len(urls)} URLs for {category_name}")
            
            success_count = 0
            for i, url in enumerate(urls, 1):
                print(f"[{i}/{len(urls)}] {url[:60]}...", end="\r")
                if process_url(page, url, args.output, category_name):
                    success_count += 1
                time.sleep(1)  # Rate limiting
            
            print(f"\n{category_name}: Downloaded {success_count}/{len(urls)} documents")
        
        browser.close()

    print("\nCompleted downloading all HTML files.")


if __name__ == "__main__":
    main()
