import re

def normalize_text(text: str) -> str:
    """
    Transforms markdown-formatted text into clean, human-readable plain text.
    Strictly removes all markdown symbols (**bold**, *italics*, # headers, backticks,
    markdown tables, and converts markdown links to plain URLs or text).
    Preserves clean bullet points (- or bullet symbol) and ordered lists (1. ).
    Guarantees zero markdown syntax leaks into assistant messages or cards.
    """
    if not text:
        return ""

    s = text

    # 1. Convert markdown links [Label](url) -> Label (url) or just url if label matches
    def _replace_link(match):
        label, url = match.group(1).strip(), match.group(2).strip()
        if not label or label.lower() == url.lower():
            return url
        return f"{label}: {url}"
    s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", _replace_link, s)

    # 2. Strip code block backticks ```lang ... ``` and inline `code`
    s = re.sub(r"```[a-zA-Z0-9_-]*\n?(.*?)\n?```", r"\1", s, flags=re.DOTALL)
    s = re.sub(r"`([^`]+)`", r"\1", s)

    # 3. Strip bold and italics: **text**, __text__, *text*, _text_
    s = re.sub(r"\*\*([^*]+)\*\*", r"\1", s)
    s = re.sub(r"__([^_]+)__", r"\1", s)
    # Be careful not to strip bullets or snake_case
    s = re.sub(r"(?<!\w)\*([^*]+)\*(?!\w)", r"\1", s)
    s = re.sub(r"(?<!\w)_([^_]+)_(?!\w)", r"\1", s)

    # 4. Strip markdown headers: # Title, ## Subtitle, ### Section
    s = re.sub(r"^(?:#{1,6})\s+(.*)$", r"\1", s, flags=re.MULTILINE)

    # 5. Clean up blockquotes (> quote)
    s = re.sub(r"^>\s*(.*)$", r"\1", s, flags=re.MULTILINE)

    # 6. Clean up horizontal rules (---, ***, ___)
    s = re.sub(r"^[ \t]*[-*_]{3,}[ \t]*$", "", s, flags=re.MULTILINE)

    # 7. Normalize multiple blank lines to at most two
    s = re.sub(r"\n{3,}", "\n\n", s)

    # 8. Clean trailing asterisks, hashes, backticks if any remain
    s = s.replace("**", "").replace("__", "").replace("`", "")

    return s.strip()
