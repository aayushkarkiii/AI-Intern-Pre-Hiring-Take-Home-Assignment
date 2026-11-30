# AI Intern — Pre-Hiring Take-Home Assignment

This repository contains my submission for the AI Intern take-home assignment, covering Python data cleaning and basic NLP (`task1_nlp_cleaner.py`), resilient REST API integration (`task2_api_client.py`), and prompt engineering, RAG, and AI safety case studies (`ANSWERS.md`).

## Project Structure

```text
.
├── data/
│   ├── support_tickets.json    # Raw input dataset (9 helpdesk tickets)
│   └── cleaned_tickets.json    # Generated output (6 cleaned & tokenized tickets)
├── task1_nlp_cleaner.py        # Part 1: Data cleaning, NLP preprocessing & stats
├── task2_api_client.py         # Part 2: Public API client with error handling & fallback
├── ANSWERS.md                  # Part 3: Prompt engineering, RAG & AI safety responses
├── requirements.txt            # External Python dependencies
├── .gitignore                  # Excludes venv/, __pycache__/, and .env files
└── README.md                   # Setup, usage, and design notes
```

## Environment Setup

**Prerequisites:** Python 3.8 or higher.

1. **Clone the repository** and move into the project root:
   ```bash
   git clone https://github.com/aayushkarkiii/AI-Intern-Pre-Hiring-Take-Home-Assignment.git
   cd AI-Intern-Pre-Hiring-Take-Home-Assignment
   ```

2. **Create and activate a virtual environment:**

   **macOS / Linux:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

## Running the Scripts

> **Note:** Run both scripts from the repository root directory so relative paths (`data/support_tickets.json` and `data/cleaned_tickets.json`) resolve correctly.

### Part 1: Data Cleaning & Basic NLP

```bash
python task1_nlp_cleaner.py
```

**What it does:**

- Reads `data/support_tickets.json` and drops duplicate `ticket_id` records (keeping the first valid entry) along with null, empty, or whitespace-only queries.
- Strips HTML tags (such as `<br>`) and normalizes whitespace.
- Lowercases text, removes punctuation, tokenizes words, filters stop words, and applies lightweight suffix stemming.
- Prints valid ticket counts per category (`{'IT': 3, 'HR': 2, 'Finance': 1}`) and the Top 5 keywords, then writes the 6 processed records to `data/cleaned_tickets.json`.

### Part 2: Public API Client & Error Handling

```bash
python task2_api_client.py
```

**What it does:**

- Sends a GET request to `https://jsonplaceholder.typicode.com/posts` with a 10-second timeout and retrieves the first 5 posts.
- Formats each post into `{"doc_id": ..., "title": ..., "content": ..., "word_count": ...}`, replacing newline characters (`\n`) with spaces and trimming whitespace.
- Logs timestamped `INFO`, `ERROR`, and `WARNING` messages using Python's `logging` module.
- Returns 2 fallback mock documents in the same schema if a timeout, connection error, HTTP error, or invalid JSON response occurs.

**Testing the Fallback Path:** To verify error handling without disconnecting from the internet, temporarily pass a broken endpoint to `fetch_posts()` (for example, `fetch_posts(url="https://jsonplaceholder.typicode.com/invalid-endpoint")` for HTTP 404 or `fetch_posts(url="https://does-not-exist.invalid")` for a connection error) and confirm that an error and warning are logged while the 2 fallback documents print cleanly.

### Part 3: Prompt Engineering, RAG & AI Safety

Written answers for Scenarios A, B, and C are documented in [ANSWERS.md](./ANSWERS.md).

## Assumptions & Challenges

- **Preserving Negations in Stop-Word Removal:** Words like "cannot" were intentionally excluded from `STOP_WORDS`. In helpdesk queries (e.g., "Cannot connect to the office Wi-Fi"), stripping negations alters the core meaning of the ticket.

- **Deduplication Order:** A `ticket_id` is added to `seen_ids` only after its query passes validation. This prevents an invalid first occurrence (such as a null or whitespace-only query) from blocking a valid duplicate appearing later in the file.

- **HTML & Punctuation Replacement Tradeoffs:** HTML tags (`<.*?>`) and non-alphanumeric characters are replaced with spaces rather than empty strings so adjacent words do not merge (e.g., `password?? <br>Urgent!!`). A known tradeoff is that hyphenated terms like `Wi-Fi` and `full-time` split into separate tokens (`wi`, `fi`, `full`, `time`); for a production pipeline, a dedicated HTML parser (BeautifulSoup) and tokenizer (spaCy) would handle nested markup and compound terms more cleanly.

- **Lightweight Rule-Based Stemming:** `simple_stem()` uses simple suffix rules (with guards against trimming words like `windows` or short words) to earn the stemming bonus without introducing heavy NLP dependencies. While fast and transparent, a dictionary-backed lemmatizer (`WordNetLemmatizer` or spaCy) would better handle irregular forms in production.

- **Category & JSON Resilience:** Missing or whitespace-only categories default to `"Unknown"`, and `task1_nlp_cleaner.py` catches `FileNotFoundError` and `json.JSONDecodeError` to fail with clear messages rather than raw tracebacks.

- **API Safety Boundaries:** `task2_api_client.py` enforces `timeout=10` to avoid indefinite hangs and calls `response.raise_for_status()` because `requests.get()` does not raise exceptions on HTTP 4xx/5xx responses by default.
