import re
from urllib.parse import urlparse

def extract_features(url):
    """
    Extracts 7 distinct numerical features from a raw URL string.
    0 = Safe feature indicator, 1 = Suspicious feature indicator
    """
    features = {}
    
    if not url.startswith(('http://', 'https://')):
        url = 'http://' + url
        
    try:
        parsed_url = urlparse(url)
        domain = parsed_url.netloc
    except:
        domain = ""

    # 1. URL Length
    features['url_length'] = len(url)
    features['is_long_url'] = 1 if len(url) >= 54 else 0

    # 2. @ Symbol Presence
    features['having_at_symbol'] = 1 if '@' in url else 0

    # 3. Double Slash Redirects
    features['has_double_slash'] = 1 if url.rfind('//') > 7 else 0

    # 4. Hyphen (-) in Domain
    features['prefix_suffix_domain'] = 1 if '-' in domain else 0

    # 5. Subdomain count
    dot_count = domain.count('.')
    features['subdomain_count'] = dot_count
    features['suspicious_subdomains'] = 1 if dot_count > 3 else 0

    # 6. URL Shortener Service
    shorteners = r"bit\.ly|goo\.gl|shorte\.st|go2l\.ink|x\.co|ow\.ly|t\.co|tinyurl|tr\.im|is\.gd|cli\.gs"
    features['is_shortened'] = 1 if re.search(shorteners, url) else 0

    # 7. HTTPS Token inside Domain String
    features['https_in_domain'] = 1 if 'https' in domain else 0

    return features