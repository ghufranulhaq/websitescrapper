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
        self.page_count = 0

    def is_internal(self, url):
        parsed = urlparse(url)
        return parsed.netloc == '' or parsed.netloc == self.domain

    def scrape_page(self, url):
        if url in self.visited_urls:
            return
        
        self.visited_urls.add(url)
        self.page_count += 1
        print(f"Scraping [{self.page_count}]: {url} ", end="", flush=True)
        
        start_time = time.perf_counter()
        
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
        except Exception as e:
            print(f" Failed: {e}")
            return

        soup = BeautifulSoup(response.text, 'lxml')
        
        # Aggressive cleanup for RAG optimization
        # Remove navigation, interactive elements, and common boilerplate
        ignore_elements = [
            'script', 'style', 'nav', 'footer', 'header', 'aside', 
            'form', 'button', 'iframe', 'noscript', 'svg', 'img'
        ]
        
        # Common WordPress/Generic boilerplate classes/IDs
        boilerplate_selectors = [
            '.menu', '.sidebar', '.widget', '.comments', '.reply', 
            '.share-buttons', '.social-links', '#comments', '#respond',
            '.wp-block-buttons', '.related-posts', '.author-bio'
        ]

        for element in soup(ignore_elements):
            element.decompose()
            
        for selector in boilerplate_selectors:
            for element in soup.select(selector):
                element.decompose()

        # Try to find common content containers
        content_container = soup.find('main') or soup.find('article') or soup.find('div', class_='content') or soup.find('div', class_='entry-content') or soup.body
        
        if content_container:
            # Extract links for crawling BEFORE stripping them for markdown
            for a in content_container.find_all('a', href=True):
                full_url = urljoin(url, a['href']).split('#')[0].rstrip('/')
                if self.is_internal(full_url) and full_url not in self.visited_urls:
                    if full_url not in self.to_visit:
                        self.to_visit.append(full_url)

            # Convert to markdown with RAG optimizations:
            # - strip_links=True: keeps text but removes URL [Text](URL) -> Text
            # - heading_style="ATX": uses # instead of underlining
            markdown_text = md(
                str(content_container), 
                heading_style="ATX", 
                strip_links=True,
                bullets="-"
            )
            
            # Post-processing cleanup
            lines = [line.strip() for line in markdown_text.splitlines()]
            # Remove excessive empty lines
            cleaned_lines = []
            prev_line = ""
            for line in lines:
                if line == "" and prev_line == "":
                    continue
                cleaned_lines.append(line)
                prev_line = line
            
            final_markdown = "\n".join(cleaned_lines).strip()
            
            if final_markdown:
                self.all_content.append({
                    'url': url,
                    'content': final_markdown
                })

        end_time = time.perf_counter()
        elapsed = end_time - start_time
        print(f" ... Done ({elapsed:.3f}s)")

    def run(self):
        while self.to_visit and len(self.visited_urls) < self.max_pages:
            current_url = self.to_visit.pop(0)
            self.scrape_page(current_url)
            time.sleep(0.5) # Polite delay
        
        return self.all_content
