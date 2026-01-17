from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import declarative_base, relationship
from datetime import datetime

Base = declarative_base()

class Page(Base):
    __tablename__ = 'pages'

    id = Column(Integer, primary_key=True, autoincrement=True)
    url = Column(String(2083), unique=True, nullable=False, index=True)
    domain = Column(String(255), index=True) # New: for analytics and filtering
    status_code = Column(Integer)
    content_type = Column(String(100)) # New: e.g. 'text/html'
    title = Column(Text) # Fixed: String(Text) -> Text
    description = Column(Text)
    html_hash = Column(String(64), index=True)
    crawled_at = Column(DateTime, nullable=True, index=True)
    error_message = Column(Text, nullable=True) # New: store why (timeout, dns error)

    # Relationship to find outgoing links from this page
    outgoing_links = relationship('Link', back_populates='from_page', foreign_keys='Link.from_page_id')

    def __repr__(self):
        title_preview = (self.title[:20] + '...') if self.title else 'No Title'
        return f"<Page(id={self.id}, url='{self.url}', title='{title_preview}')>"
    
class Link(Base):
    __tablename__ = 'links'

    id = Column(Integer, primary_key=True)
    from_page_id = Column(Integer, ForeignKey('pages.id'))
    to_page_id = Column(Integer, ForeignKey('pages.id'))
    
    # Relationships for easy navigation in code
    from_page = relationship("Page", foreign_keys=[from_page_id], back_populates="outgoing_links")
    to_page = relationship("Page", foreign_keys=[to_page_id])

    def __repr__(self):
        return f"<Link({self.from_page_id} -> {self.to_page_id})>"
    
class CrawlSession(Base):
    __tablename__ = 'crawl_sessions'

    id = Column(Integer, primary_key=True)
    start_time = Column(DateTime, default=datetime.utcnow)
    end_time = Column(DateTime, nullable=True)
    root_url = Column(String)
    max_depth = Column(Integer)
    pages_count = Column(Integer, default=0)

# Database Engine Setup
def db_init(db_name="data.db"):
    # SQLite database
    engine = create_engine(f'sqlite:///{db_name}')
    # Create all tables defined above
    Base.metadata.create_all(engine)
    return engine
