# WebScrap - RAG-Optimized Web Scraper

A Python-based web scraping application designed to crawl websites and extract clean, structured content for use in RAG (Retrieval-Augmented Generation) AI systems. It converts web pages into high-quality Markdown and PDF files, optimized for creating embeddings.

## 🚀 Features

- **Recursive Crawling**: Automatically follows internal links within the same domain.
- **RAG-Optimized Extraction**:
    - Aggressive removal of boilerplate (headers, footers, sidebars, social links).
    - Strips URLs from links while preserving anchor text.
    - Removes images and non-semantic elements (SVGs, scripts, styles).
    - Normalizes whitespace for dense, clean text.
- **Flexible Configuration**: Input URLs via command-line arguments or `.env` files.
- **Progress Tracking**: Real-time terminal output showing current URL and processing time (down to milliseconds).
- **Dual Output**: Generates both `.md` (Markdown) and `.pdf` files.
- **Safety Limits**: Built-in `--max-pages` parameter to prevent accidental infinite crawls.

## 🛠 Prerequisites

- Python 3.13 or higher
- [uv](https://github.com/astral-sh/uv) (recommended for dependency management)

## 📦 Installation

1. Clone the repository or navigate to the project directory.
2. Install dependencies:
   ```bash
   uv sync
   ```

## ⚙️ Configuration

Create a `.env` file in the root directory (you can use `.env.example` as a template):

```env
WEBSITE_URL=https://example.com
```

## 📖 Usage

### Using the Command Line
You can provide a URL directly to the scraper. This will override the `.env` configuration.

```bash
uv run webscrap https://quotes.toscrape.com
```

### Using Environment Variables
If no URL is provided in the command line, the scraper uses the `WEBSITE_URL` from your `.env` file.

```bash
uv run webscrap
```

### Limiting Pages
To avoid scraping a massive site entirely, use the `--max-pages` flag (default is 10):

```bash
uv run webscrap https://example.com --max-pages 20
```

## 📁 Output

Scraped results are saved to the `output/` directory:

### Output Example
During execution, you will see output like this in your terminal:
```text
Starting scraper for: https://example.com (max 5 pages)
Scraping [1]: https://example.com  ... Done (1.317s)
Scraping [2]: https://example.com/about  ... Done (0.769s)

Scraping completed! Total pages processed: 2
Total time: 0m 4s

Saving results...
Markdown saved to: output/contents.md
PDF saved to: output/contents.pdf
```
- `output/contents.md`: Cleaned markdown text, ideal for RAG pipelines.
- `output/contents.pdf`: PDF version of the scraped content.

## 🗄 Project Structure

```text
├── output/             # Generated content
├── src/
│   └── webscrap/
│       ├── main.py     # CLI and file handling
│       ├── scraper.py  # Crawling and extraction logic
│       └── __init__.py # Entry point
├── .env                # Site configuration
├── pyproject.toml      # Dependencies and metadata
└── README.md
```

## 🛡 License

MIT
