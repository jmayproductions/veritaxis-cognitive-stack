"""Scan OSINT Techniques manual for module topics"""
import PyPDF2

pdf_path = r'S:\dev\Veritaxis\logic\taxist\rag_pipeline\raw_pdf\OSINT Techniques - Resources for Uncovering Online Information, 10th Edition.pdf'

with open(pdf_path, 'rb') as pdf:
    reader = PyPDF2.PdfReader(pdf)
    
    print(f"Total pages: {len(reader.pages)}\n")
    
    # Sample strategic pages
    sample_pages = {
        20: "Computer Setup",
        80: "Search Engines",
        150: "Social Networks", 
        250: "Email/Username",
        350: "Images/Video",
        450: "Advanced Tools",
        520: "Appendix"
    }
    
    for page_num, description in sample_pages.items():
        text = reader.pages[page_num].extract_text()
        print(f"=== {description} (Page {page_num}) ===")
        print(text[:800])
        print("\n")
    
    # Search for specific OSINT domains
    print("\n=== DOMAIN FREQUENCY ANALYSIS ===")
    full_text = ''.join([p.extract_text().lower() for p in reader.pages])
    
    domains = {
        'username enumeration': ['username', 'alias', 'handle', 'account'],
        'email investigation': ['email', 'gmail', 'proton', 'mailbox'],
        'phone investigation': ['phone', 'mobile', 'sms', 'number lookup'],
        'image forensics': ['reverse image', 'exif', 'metadata', 'tineye', 'google lens'],
        'video analysis': ['video', 'youtube', 'vimeo', 'frame analysis'],
        'social media': ['facebook', 'twitter', 'instagram', 'linkedin', 'tiktok', 'snapchat'],
        'document analysis': ['pdf metadata', 'document forensics', 'foca', 'metagoofil'],
        'network analysis': ['domain', 'ip address', 'whois', 'dns', 'shodan'],
        'breach data': ['breach', 'leak', 'haveibeenpwned', 'dehashed', 'leaked'],
        'geolocation': ['geolocation', 'geotagging', 'google maps', 'coordinates'],
        'dark web': ['dark web', 'tor', 'onion', 'i2p'],
        'blockchain': ['blockchain', 'bitcoin', 'cryptocurrency', 'wallet'],
        'automation': ['api', 'scraping', 'automation', 'python', 'selenium'],
        'sock puppets': ['sock puppet', 'fake identity', 'persona', 'burner']
    }
    
    for domain, keywords in domains.items():
        count = sum(full_text.count(kw) for kw in keywords)
        print(f"{domain}: {count} mentions")
