import re
import json
from html import unescape
from pathlib import Path

stop_words = {
    "a", "an", "the", "and", "or", "but", "of", "to", "in", "on",
    "at", "by", "for", "with", "from", "as", "is", "are", "was",
    "were", "be", "been", "being", "it", "its", "this", "that",
    "these", "those", "not", "no", "any", "all", "such", "than",
    "then", "there", "their", "which", "who", "whom", "what",
    "when", "where", "while", "if", "into", "up", "down", "out",
    "over", "under", "after", "before", "about", "also", "only",
    "very", "more", "most", "less", "other", "some", "each",
    "one", "two", "three", "can", "could", "may", "might", "must",
    "will", "would", "shall", "should", "do", "does", "did",
    "have", "has", "had", "he", "she", "they", "we", "you",
    "i", "me", "him", "her", "them", "us", "my", "your",
    "his", "our", "s"
}


def get_words(text):
    text = text.lower()
    text = re.sub(r"\b[a-z]*\d+[a-z0-9]*\b", "", text)

    words = re.findall(r"[a-z]+", text)
    return [word for word in words if word not in stop_words]


dictionary = []
total_entries = 0

for file in sorted(Path("gcide").glob("CIDE.*")):
    text = file.read_text(encoding="utf-8", errors="replace")

    entries = re.findall(
        r"<ent>(.*?)</ent>(.*?)(?=\n<p><ent>|\Z)",
        text,
        flags=re.DOTALL
    )

    total_entries += len(entries)

    for headword, content in entries:
        word_match = re.search(r"<hw>(.*?)</hw>", content, re.DOTALL)

        definitions = re.findall(
            r"<def>(.*?)</def>",
            content,
            flags=re.DOTALL
        )

        if not word_match or not definitions:
            continue

        word = unescape(word_match.group(1).strip())
        cleaned_definitions = []

        for definition in definitions:
            definition = re.sub(r"<.*?>", "", definition)
            definition = unescape(definition)
            definition = " ".join(definition.split())

            cleaned_definitions.append(definition)

        definition_words = []

        for definition in cleaned_definitions:
            definition_words.extend(get_words(definition))

        dictionary.append({
            "word": word,
            "definitions": cleaned_definitions,
            "definition_words": definition_words
        })

with open("dictionary.json", "w", encoding="utf-8") as file:
    json.dump(dictionary, file, indent=2, ensure_ascii=False)

print(f"Entries scanned: {total_entries:,}")
print(f"Entries saved: {len(dictionary):,}")
print("Saved to dictionary.json")