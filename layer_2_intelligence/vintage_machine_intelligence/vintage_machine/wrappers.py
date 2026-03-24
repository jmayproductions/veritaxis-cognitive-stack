# vendors/wrappers.py

def remove_bg(image_path):
    """Remove background using rembg."""
    from vendors.rembg.bg import remove
    with open(image_path, "rb") as f:
        return remove(f.read())

def read_label(image_path):
    """OCR to extract text from label images."""
    import easyocr
    reader = easyocr.Reader(['en'])
    results = reader.readtext(image_path)
    return [text for (_, text, _) in results]

def describe_image(image_path):
    """Generate caption using BLIP."""
    from vendors.blip import predict
    if hasattr(predict, "generate_caption"):
        return predict.generate_caption(image_path)
    return ""

def get_trending_terms(keyword):
    """Fetch related trending terms from Google Trends."""
    from vendors.pytrends.request import TrendReq
    pytrend = TrendReq()
    pytrend.build_payload([keyword], cat=0, timeframe='today 3-m')
    related = pytrend.related_queries()
    try:
        return [q for q in related[keyword]['top']['query']]
    except Exception:
        return []
