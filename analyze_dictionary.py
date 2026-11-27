import json
from collections import Counter

with open("dictionary.json", "r", encoding="utf-8") as file:
    dictionary = json.load(file)

frequency = Counter()
breadth = Counter()

for entry in dictionary:
    words = entry["definition_words"]

    frequency.update(words)
    breadth.update(set(words))

print("\nTop 25 words by frequency:\n")

for word, count in frequency.most_common(25):
    print(f"{word}: {count}")

print("\nTop 25 words by breadth:\n")

for word, count in breadth.most_common(25):
    print(f"{word}: {count}")