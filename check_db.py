from crawler_engine.database import StorageManager
from crawler_engine.models import Page, Link, CrawlSession

def check():
    storage = StorageManager("verification.db")
    session = storage.session
    
    print("--- Stats ---")
    print(f"Sessions: {session.query(CrawlSession).count()}")
    print(f"Pages: {session.query(Page).count()}")
    print(f"Links: {session.query(Link).count()}")
    
    print("\n--- Stub Page Check ---")
    stubs = session.query(Page).filter(Page.crawled_at == None).limit(5).all()
    print(f"Found {len(stubs)} + stubs (example: {[p.url for p in stubs]})")
    
    print("\n--- Link Check ---")
    links = session.query(Link).limit(5).all()
    for l in links:
        print(f"Link: {l.from_page.url} -> {l.to_page.url}")

    storage.close()

if __name__ == "__main__":
    check()
