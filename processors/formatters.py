def format_structured(data):
    """
    Method 1: Structured Format
    Returns the data as-is, as the parsed format is already structured.
    """
    return data

def format_flat(data):
    """
    Method 2: Flat Format
    Consolidates content into a single 'full_content' field.
    """
    if not data:
        return None
        
    noi_dung_list = data.get("noi_dung", [])
    full_content = ""
    
    if noi_dung_list:
        full_text_parts = []
        for item in noi_dung_list:
            # Add Chapter if present
            if item.get("chuong"):
                full_text_parts.append(item["chuong"])
                
            # Add Article if present
            if item.get("dieu"):
                full_text_parts.append(item["dieu"])
                
            # Add Content if present
            if item.get("noi_dung"):
                full_text_parts.append(item["noi_dung"])
                
        full_content = "\n\n".join(full_text_parts)
        
    flat_data = {
        "law_id": data.get("law_id"),
        "title": data.get("title"),
        "date": data.get("date"),
        "url": data.get("url"),
        "loai_van_ban": data.get("loai_van_ban"),
        "linh_vuc": data.get("linh_vuc"),
        "full_content": full_content
    }
    
    return flat_data
