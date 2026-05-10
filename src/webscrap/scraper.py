import requests
from bs4 import BeautifulSoup
from markdownify import markdownify as md
import time
from urllib.parse import urljoin, urlparse
import os

class Scraper:
    def __init__(self, base_url, max_pages=50):
        self.base_url = base_url
        self.domain = urlparse(base_url).netloc
        self.visited_urls = set()
        self.to_visit = [base_url]
        self.all_content = []
        self.max_pages = max_pages

    def is_internal(self, url):
        parsed = urlparse(url)
        return parsed.netloc == '' or parsed.netloc == self.domain

    def scrape_page(self, url):
        if url in self.visited_urls:
            return
        
        self.visited_urls.add(url)
        print(f"Scraping: {url}...", end="", flush=True)
        
        start_time = time.perf_counter()
        
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
        except Exception as e:
            print(f" Failed: {e}")
            return

        soup = BeautifulSoup(response.text, 'lxml')
        
        # Basic cleanup for WordPress or general sites
        # Remove scripts, styles, nav, footer, etc. to get "content"
        for element in soup(['script', 'style', 'nav', 'footer', 'header', 'aside']):
            element.decompose()

        # Try to find common content containers if it's WP
        content_container = soup.find('main') or soup.find('article') or soup.find('div', class_='content') or soup.body
        
        if content_container:
            # Extract links for crawling before markdown conversion
            for a in content_container.find_all('a', href=True):
                full_url = urljoin(url, a['href']).split('#')[0].rstrip('/')
                if self.is_internal(full_url) and full_url not in self.visited_urls:
                    if full_url not in self.to_visit:
                        self.to_visit.append(full_url)

            # Convert to markdown
            html_content = str(content_container)
            markdown_text = md(html_content, heading_style="ATX")
            
            self.all_content.append({
                'url': url,
                'content': markdown_text
            })

        end_time = time.perf_counter()
        elapsed = end_time - start_time
        print(f" Done ({elapsed:.3f}s)")

    def run(self):
        while self.to_visit and len(self.visited_urls) < self.max_pages:
            current_url = self.to_visit.pop(0)
            self.scrape_page(current_url)
            time.sleep(0.5) # Polite delay
        
        return self.all_content
