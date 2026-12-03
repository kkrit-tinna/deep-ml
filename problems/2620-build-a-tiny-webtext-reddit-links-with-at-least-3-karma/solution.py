from urllib.parse import urlsplit

def build_webtext(posts, pages, cutoff="2017-12-31"):
    """Return {"links", "documents", "bytes"} for the WebText-style filtered corpus."""
    # step 1: qualifying links
    qualifying = {}
    for post in posts:
        if post['karma'] >= 3 and post['created'] <= cutoff:
            # dedup repeated url
            qualifying.setdefault(post['url'], None)
    
    # step 2: remove Wikipedia
    links = []
    for url in qualifying:
        host = urlsplit(url).hostname or ""
        # skip wiki pages
        if host == 'wikipedia.org' or host.endswith('.wikipedia.org'):
            continue
        links.append(url)

    # step 3 & 4: extract texts and de-duplicate
    docs = []
    seen  = set() # deduplicate texts
    total_bytes = 0
    for url in links:
        text = pages.get(url)
        # missing url
        if text is None:
            continue
            # skip whitespace
        text = " ".join(text.split())
        # emptty string or repeated string
        if not text or text in seen:
            continue
        seen.add(text)
        docs.append(text)
        total_bytes += len(text.encode("utf-8"))

    return {'links': len(links), 'documents': docs, 'bytes': total_bytes}
