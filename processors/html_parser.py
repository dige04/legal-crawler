import json
import os
from bs4 import BeautifulSoup

def clean_text(text):
    if not text:
        return None
    # Remove the specific unwanted string
    cleaned = text.replace("Đang theo dõi", "")
    # Normalize whitespace
    cleaned = " ".join(cleaned.split())
    return cleaned

def extract_loai_van_ban_va_linh_vuc(soup):
    docitem = soup.find("div", class_="docitem-13")
    if not docitem:
        return None, None

    p_tags = docitem.find_all("p")
    if len(p_tags) >= 2:
        loai_van_ban = clean_text(p_tags[0].get_text(separator=" ", strip=True))
        linh_vuc = clean_text(p_tags[1].get_text(separator=" ", strip=True))
        return loai_van_ban, linh_vuc
    elif len(p_tags) == 1:
        loai_van_ban = clean_text(p_tags[0].get_text(separator=" ", strip=True))
        return loai_van_ban, None
    else:
        return None, None

def create_content_item(chuong, dieu, noi_dung):
    item = {"noi_dung": noi_dung}
    if chuong:
        item["chuong"] = chuong
    if dieu:
        item["dieu"] = dieu
    return item

def parse_luat_html(soup):
    parsed = []
    current_chuong = None
    current_dieu = None
    current_content = []
    waiting_for_docitem11 = False

    # Find the main content container to avoid sidebars and boilerplate
    # Try the specific content container first (for newer document layouts)
    content_div = soup.find("div", attrs={"data-role": "content-body"})
    if not content_div:
        # Fallback to legacy selector for older documents
        content_div = soup.find("div", id="divContentDoc")
    if not content_div:
        # Final fallback to full soup
        content_div = soup
        
    for tag in content_div.find_all(class_=["docitem-2", "docitem-5", "docitem-11"]):
        if "docitem-2" in tag["class"]: # Chuong
            if current_dieu:
                parsed.append(create_content_item(current_chuong, current_dieu, clean_text("\n".join(current_content))))
                current_dieu = None
                current_content = []
                waiting_for_docitem11 = False

            current_chuong = clean_text(tag.get_text(separator=" ", strip=True))

        elif "docitem-5" in tag["class"]: # Dieu
            if current_dieu:
                parsed.append(create_content_item(current_chuong, current_dieu, clean_text("\n".join(current_content))))
                current_content = []
                waiting_for_docitem11 = False

            current_dieu = clean_text(tag.get_text(separator=" ", strip=True).split("\n")[0])

            # Kiểm tra nếu tag này có <br> -> nội dung nằm ngay trong điều
            if tag.find("br"):
                parts = [s.strip() for s in tag.stripped_strings]
                if len(parts) > 1:
                    current_content = parts[1:]  # Bỏ tiêu đề điều
                    waiting_for_docitem11 = False
                else:
                    current_content = []
                    waiting_for_docitem11 = False
            else:
                current_content = []
                waiting_for_docitem11 = True

        elif "docitem-11" in tag["class"] and waiting_for_docitem11: # Noi dung
            current_content.append(tag.get_text(separator=" ", strip=True))

    # Flush điều cuối cùng nếu còn
    if current_dieu:
        parsed.append(create_content_item(current_chuong, current_dieu, clean_text("\n".join(current_content))))
    
    # If parsed is empty, maybe it's not structured with docitem classes?
    # Try to just get all text?
    if not parsed:
        return [create_content_item(None, None, clean_text(content_div.get_text(separator=" ", strip=True)))]

    return parsed

def parse_html_file(html_path, meta_dir=None):
    """
    Parses a single HTML file and returns the dictionary data.
    """
    law_id = os.path.splitext(os.path.basename(html_path))[0]
    
    metadata = {}
    
    # Try to load metadata from sidecar file if meta_dir is provided
    if meta_dir:
        meta_path = os.path.join(meta_dir, f"{law_id}_meta.json")
        if os.path.exists(meta_path):
            try:
                with open(meta_path, "r", encoding="utf-8") as f:
                    metadata = json.load(f)
            except:
                pass # Ignore metadata errors
    
    try:
        with open(html_path, "r", encoding="utf-8") as f:
            soup = BeautifulSoup(f, "html.parser")
        
        # Extract metadata from HTML if missing in meta file
        if not metadata.get("title") or not metadata.get("date"):
            scripts = soup.find_all("script", type="application/ld+json")
            for script in scripts:
                try:
                    data = json.loads(script.string)
                    # Handle list of objects or single object
                    if isinstance(data, list):
                        for item in data:
                            if item.get("@type") == "Legislation":
                                metadata["title"] = item.get("name", metadata.get("title", ""))
                                metadata["date"] = item.get("legislationDate", metadata.get("date", ""))
                                break
                    elif isinstance(data, dict):
                        if data.get("@type") == "Legislation":
                            metadata["title"] = data.get("name", metadata.get("title", ""))
                            metadata["date"] = data.get("legislationDate", metadata.get("date", ""))
                            break
                except:
                    continue
        
        loai_van_ban, linh_vuc = extract_loai_van_ban_va_linh_vuc(soup)
        parsed_noi_dung = parse_luat_html(soup)
        
        combined = {
            "law_id": law_id,
            **metadata,
            "loai_van_ban": loai_van_ban or metadata.get("type", "None"), # Fallback
            "linh_vuc": linh_vuc or "None",
            "noi_dung": parsed_noi_dung,
        }
        
        return combined
    except Exception as e:
        print(f"Error parsing {law_id}: {e}")
        return None
