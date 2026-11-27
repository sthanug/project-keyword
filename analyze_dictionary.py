import json
from collections import Counter
from math import sqrt

with open("dictionary.json", "r", encoding="utf-8") as file:
    dictionary = json.load(file)

frequency = Counter()
breadth = Counter()

for entry in dictionary:
    words = entry["definition_words"]

    frequency.update(words)
    breadth.update(set(words))


def get_ranks(counter):
    sorted_words = sorted(counter.items(), key=lambda item: item[1], reverse=True)
    ranks = {}
    position = 1

    for i, (word, score) in enumerate(sorted_words):
        if i > 0 and score != sorted_words[i - 1][1]:
            position = i + 1

        ranks[word] = position

    return ranks


frequency_ranks = get_ranks(frequency)
breadth_ranks = get_ranks(breadth)

# Compare the top 100 words
top_frequency = set(frequency_ranks.keys())
top_frequency = set(word for word, count in frequency.most_common(100))

top_breadth = set(word for word, count in breadth.most_common(100))

overlap = top_frequency & top_breadth

# Calculate rank correlation
words = list(frequency_ranks.keys())

rank_differences = [
    frequency_ranks[word] - breadth_ranks[word]
    for word in words
]

mean_frequency_rank = sum(frequency_ranks.values()) / len(words)
mean_breadth_rank = sum(breadth_ranks.values()) / len(words)

frequency_deviations = [
    frequency_ranks[word] - mean_frequency_rank
    for word in words
]

breadth_deviations = [
    breadth_ranks[word] - mean_breadth_rank
    for word in words
]

numerator = sum(
    a * b for a, b in zip(frequency_deviations, breadth_deviations)
)

frequency_squared = sum(a * a for a in frequency_deviations)
breadth_squared = sum(b * b for b in breadth_deviations)

correlation = numerator / sqrt(frequency_squared * breadth_squared)

# Find words that improve the most in breadth ranking
rank_changes = []

for word in words:
    change = frequency_ranks[word] - breadth_ranks[word]
    rank_changes.append((word, change))

rank_changes.sort(key=lambda item: item[1], reverse=True)

print(f"Total words analyzed: {len(words):,}")
print(f"Top 100 overlap: {len(overlap)}/100")
print(f"Rank correlation: {correlation:.4f}")

print("\nWords gaining the most positions in breadth ranking:")
for word, change in rank_changes[:25]:
    print(f"{word}: +{change:,} positions")

print("\nWords losing the most positions in breadth ranking:")
for word, change in rank_changes[-25:]:
    print(f"{word}: {change:,} positions")