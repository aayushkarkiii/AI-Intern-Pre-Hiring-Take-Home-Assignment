import logging
import requests

API_URL = "https://jsonplaceholder.typicode.com/posts"

# Configure logging to show timestamps, log level, and message
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)

# Returned if the API call fails so downstream code still works
FALLBACK_DOCS = [
    {
        "doc_id": 1,
        "title": "Fallback Guide: Resetting Your Password",
        "content": "Contact the IT helpdesk or use the self-service portal to reset your password.",
        "word_count": 13,
    },
    {
        "doc_id": 2,
        "title": "Fallback Guide: Remote Work Policy",
        "content": "Employees may work remotely up to two days per week with manager approval.",
        "word_count": 13,
    },
]


def format_post(post):
    """Convert a raw API post into the clean document format."""
    body = post.get("body", "")
    return {
        "doc_id": post.get("id"),
        "title": post.get("title", "").strip(),
        "content": body.replace("\n", " ").strip(),
        "word_count": len(body.split()),
    }


def fetch_posts(url=API_URL, limit=5, timeout=10):
    """Fetch posts from the API, returning fallback mock docs on failure."""
    logging.info(f"Starting GET request to {url}")

    try:
        response = requests.get(url, timeout=timeout)
        response.raise_for_status()
        posts = response.json()

        if not isinstance(posts, list):
            raise ValueError("Expected a list of posts from the API.")

        cleaned_posts = [format_post(post) for post in posts[:limit]]
        logging.info(f"Successfully fetched and formatted {len(cleaned_posts)} posts.")
        return cleaned_posts

    except requests.exceptions.Timeout:
        logging.error(f"Request timed out after {timeout} seconds.")
    except requests.exceptions.ConnectionError:
        logging.error("Network connection error. Check your internet or URL.")
    except requests.exceptions.HTTPError as err:
        logging.error(f"HTTP error occurred: {err}")
    except (requests.exceptions.RequestException, ValueError) as err:
        logging.error(f"Unexpected error while fetching posts: {err}")

    logging.warning("API request failed. Returning fallback mock documents.")
    return FALLBACK_DOCS


def main():
    docs = fetch_posts()

    print("\n--- Retrieved Documents ---")
    for doc in docs:
        print(f"[{doc['doc_id']}] {doc['title']} ({doc['word_count']} words)")
        print(f"    {doc['content']}\n")


if __name__ == "__main__":
    main()