import os
import sys
import argparse
import time
from dotenv import load_dotenv
from fpdf import FPDF
from .scraper import Scraper

def save_to_markdown(contents, filepath):
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, 'w', encoding='utf-8') as f:
        for item in contents:
            f.write(f"## Source: {item['url']}\n\n")
            f.write(item['content'])
            f.write("\n\n---\n\n")

def save_to_pdf(contents, filepath):
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    
    # Use a Unicode-friendly font if possible, otherwise standard Arial
    # fpdf2 supports standard fonts, but for markdown symbols we might need more.
    # We'll stick to basic text for now to avoid font file dependencies.
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    
    for item in contents:
        pdf.set_font("Arial", 'B', 14)
        pdf.multi_cell(0, 10, f"Source: {item['url']}")
        pdf.ln(5)
        
        pdf.set_font("Arial", size=10)
        # Clean up text for PDF (fpdf2 can be picky about some chars)
        # We replace characters that can't be encoded in latin-1
        text = item['content'].encode('latin-1', 'replace').decode('latin-1')
        pdf.multi_cell(0, 5, text)
        pdf.ln(10)
        pdf.line(pdf.get_x(), pdf.get_y(), pdf.get_x() + 190, pdf.get_y())
        pdf.ln(10)
        
    pdf.output(filepath)

def main():
    load_dotenv()
    
    parser = argparse.ArgumentParser(description="Web Scraper to Markdown and PDF")
    parser.add_argument("url", nargs="?", help="URL of the website to scrape")
    parser.add_argument("--max-pages", type=int, default=10, help="Maximum number of pages to scrape (default: 10)")
    args = parser.parse_args()
    
    url = args.url or os.getenv("WEBSITE_URL")
    
    if not url:
        print("Error: No URL provided. Please provide it as a command line argument or in the .env file as WEBSITE_URL.")
        sys.exit(1)
        
    print(f"Starting scraper for: {url} (max {args.max_pages} pages)")
    
    overall_start_time = time.perf_counter()
    
    scraper = Scraper(url, max_pages=args.max_pages)
    all_contents = scraper.run()
    
    overall_end_time = time.perf_counter()
    total_elapsed = overall_end_time - overall_start_time
    minutes = int(total_elapsed // 60)
    seconds = int(total_elapsed % 60)
    
    if not all_contents:
        print("No content found.")
        return

    print(f"\nScraping completed! Total pages processed: {scraper.page_count}")
    print(f"Total time: {minutes}m {seconds}s")
    print("\nSaving results...")
    
    md_path = "output/contents.md"
    pdf_path = "output/contents.pdf"
    
    save_to_markdown(all_contents, md_path)
    print(f"Markdown saved to: {md_path}")
    
    try:
        save_to_pdf(all_contents, pdf_path)
        print(f"PDF saved to: {pdf_path}")
    except Exception as e:
        print(f"Error saving PDF: {e}")

if __name__ == "__main__":
    main()
