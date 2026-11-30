import json
import re
from collections import Counter
from pathlib import Path

INPUT_PATH = Path("data/support_tickets.json")
OUTPUT_PATH = Path("data/cleaned_tickets.json")

# Common English stop words (keeping "cannot" so negative intent isn't lost)
STOP_WORDS = {
    "a", "after", "an", "and", "are", "at", "be", "by", "can", "do",
    "for", "from", "how", "i", "in", "is", "it", "my", "of", "on",
    "or", "that", "the", "this", "to", "what", "with",
}


def clean_tickets(tickets):
    """Remove duplicates, drop empty/null queries, and strip HTML tags."""
    seen_ids = set()
    cleaned = []

    for ticket in tickets:
        ticket_id = ticket.get("ticket_id")
        query = ticket.get("query")

        # Skip missing IDs, duplicates, or empty/null queries
        if not ticket_id or ticket_id in seen_ids:
            continue
        if not isinstance(query, str) or not query.strip():
            continue

        # Remove HTML tags like <br> and collapse extra spaces
        clean_query = re.sub(r"<.*?>", " ", query)
        clean_query = " ".join(clean_query.split())

        # Skip if the query only contained HTML tags
        if not clean_query:
            continue

        # Mark ID as seen only after the ticket passes validation
        seen_ids.add(ticket_id)

        cleaned_ticket = ticket.copy()
        cleaned_ticket["query"] = clean_query
        cleaned.append(cleaned_ticket)

    return cleaned


def simple_stem(word):
    """Basic suffix stripping for the optional stemming bonus."""
    if len(word) <= 3:
        return word

    if word.endswith("ing") and len(word) > 5:
        return word[:-3]
    elif word.endswith("ied") and len(word) > 4:
        return word[:-3] + "y"
    elif word.endswith("ed") and len(word) > 4:
        return word[:-2]
    elif word.endswith("ies") and len(word) > 4:
        return word[:-3] + "y"
    elif word.endswith("s") and not word.endswith(("ss", "us", "is", "ws")):
        return word[:-1]

    return word


def preprocess_text(text):
    """Lowercase text, remove punctuation, filter stop words, and stem."""
    if not isinstance(text, str):
        return []

    # Keep only lowercase letters, numbers, and spaces
    clean_text = re.sub(r"[^a-z0-9\s]", " ", text.lower())
    words = clean_text.split()

    tokens = []
    for word in words:
        if word not in STOP_WORDS:
            stemmed = simple_stem(word)
            if stemmed not in STOP_WORDS:
                tokens.append(stemmed)

    return tokens


def analyze_tickets(cleaned_tickets, output_path=OUTPUT_PATH):
    """Count categories and top keywords, print stats, and save output JSON."""
    category_counts = Counter()
    keyword_counts = Counter()
    final_tickets = []

    for ticket in cleaned_tickets:
        tokens = preprocess_text(ticket["query"])
        category = (ticket.get("category") or "Unknown").strip() or "Unknown"

        record = ticket.copy()
        record["category"] = category
        record["tokens"] = tokens
        final_tickets.append(record)

        category_counts[category] += 1
        keyword_counts.update(tokens)

    top_5_keywords = keyword_counts.most_common(5)

    print("Valid tickets per category:")
    print(dict(category_counts))

    print("\nTop 5 most frequent keywords:")
    for word, count in top_5_keywords:
        print(f"  - {word}: {count}")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(final_tickets, f, indent=2)

    print(f"\nSaved {len(final_tickets)} cleaned tickets to {output_path}")


def main():
    try:
        with open(INPUT_PATH, "r", encoding="utf-8") as f:
            raw_tickets = json.load(f)
    except FileNotFoundError:
        print(f"Error: Could not find {INPUT_PATH}")
        return
    except json.JSONDecodeError:
        print(f"Error: {INPUT_PATH} is not valid JSON.")
        return

    cleaned = clean_tickets(raw_tickets)
    analyze_tickets(cleaned)


if __name__ == "__main__":
    main()