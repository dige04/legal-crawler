#!/usr/bin/env python3
import os
import json
import glob
import argparse
import shutil
from concurrent.futures import ThreadPoolExecutor
from processors.html_parser import parse_html_file
from processors.formatters import format_structured, format_flat

def process_single_file(html_path, output_base_dir, input_base_dir):
    try:
        # Parse the HTML file
        # We assume metadata might be in the same folder as HTML with _meta.json suffix
        # or we rely on HTML content.
        parsed_data = parse_html_file(html_path, meta_dir=os.path.dirname(html_path))
        
        if not parsed_data:
            return False
            
        # Determine relative path for output structure (e.g., "Luật/luat-abc.html" -> "Luật")
        rel_dir = os.path.dirname(os.path.relpath(html_path, input_base_dir))
        
        # Define output paths
        structured_dir = os.path.join(output_base_dir, "structured", rel_dir)
        flat_dir = os.path.join(output_base_dir, "flat", rel_dir)
        
        os.makedirs(structured_dir, exist_ok=True)
        os.makedirs(flat_dir, exist_ok=True)
        
        filename = f"{parsed_data['law_id']}.json"
        
        # 1. Generate and Save Structured Data
        structured_data = format_structured(parsed_data)
        with open(os.path.join(structured_dir, filename), 'w', encoding='utf-8') as f:
            json.dump(structured_data, f, ensure_ascii=False, indent=2)
            
        # 2. Generate and Save Flat Data
        flat_data = format_flat(parsed_data)
        with open(os.path.join(flat_dir, filename), 'w', encoding='utf-8') as f:
            json.dump(flat_data, f, ensure_ascii=False, indent=2)
            
        return True
    except Exception as e:
        print(f"Error processing {html_path}: {e}")
        return False

def main():
    parser = argparse.ArgumentParser(description="Legal Document Delivery Pipeline")
    parser.add_argument("--input", required=True, help="Path to the directory containing raw HTML files (e.g., data/raw/html)")
    parser.add_argument("--output", required=True, help="Path to the output directory (e.g., data/delivery)")
    parser.add_argument("--workers", type=int, default=10, help="Number of worker threads")
    
    args = parser.parse_args()
    
    input_dir = args.input
    output_dir = args.output
    
    if not os.path.exists(input_dir):
        print(f"Error: Input directory '{input_dir}' does not exist.")
        return

    print(f"Starting Delivery Pipeline...")
    print(f"Input: {input_dir}")
    print(f"Output: {output_dir}")
    
    # Clean output directory
    # if os.path.exists(output_dir):
    #     shutil.rmtree(output_dir)
    os.makedirs(output_dir, exist_ok=True)
    
    # Find all HTML files
    print("Scanning for HTML files...")
    html_files = glob.glob(os.path.join(input_dir, "**", "*.html"), recursive=True)
    print(f"Found {len(html_files)} HTML files.")
    
    # Process in parallel
    print(f"Processing with {args.workers} workers...")
    with ThreadPoolExecutor(max_workers=args.workers) as executor:
        results = list(executor.map(lambda p: process_single_file(p, output_dir, input_dir), html_files))
        
    success_count = sum(results)
    print(f"Pipeline Completed. Successfully processed {success_count}/{len(html_files)} files.")

if __name__ == "__main__":
    main()
