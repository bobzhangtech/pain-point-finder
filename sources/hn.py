import httpx
import html
import re

URL = "https://hn.algolia.com/api/v1/search"


def clean(text):
    text = re.sub(r"<[^>]+>", " ", text)
    text = html.unescape(text)
    return " ".join(text.split())


def search(query, limit=10):
    params = {"query": query, "tags": "comment", "hitsPerPage": limit}
    response = httpx.get(URL, params=params)
    response.raise_for_status()
    data = response.json()
    return data["hits"]


if __name__ == "__main__":
    hits = search("frustrated with spreadsheets", limit=20)

    for hit in hits:
        title = hit.get("story_title") or ""
        if "who is hiring" in title.lower():
            continue
        print(title)
        print(clean(hit.get("comment_text", ""))[:200])
        print(hit.get("objectID"))
        print("---")
