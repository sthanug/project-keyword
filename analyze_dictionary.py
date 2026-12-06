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

top_frequency = set(word for word, count in frequency.most_common(100))
top_breadth = set(word for word, count in breadth.most_common(100))

overlap = top_frequency & top_breadth

words = list(frequency_ranks.keys())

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

correlation = numerator / (frequency_squared * breadth_squared) ** 0.5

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


# Coverage experiment

total_tokens = sum(frequency.values())
total_entries = len(dictionary)

entry_word_sets = [
    set(entry["definition_words"])
    for entry in dictionary
]

sizes = [10, 25, 50, 100, 250, 500, 1000]

print("\n--- Keyword Coverage ---")
print(f"Total definition word occurrences: {total_tokens:,}")
print(f"Dictionary entries: {total_entries:,}")

for ranking_name, ranking in [
    ("Frequency", frequency),
    ("Breadth", breadth)
]:
    print(f"\nRanking by {ranking_name}:")

    ranked_words = [
        word for word, count in ranking.most_common()
    ]

    for size in sizes:
        keywords = set(ranked_words[:size])

        covered_tokens = sum(
            frequency[word] for word in keywords
        )

        covered_entries = sum(
            1 for entry_words in entry_word_sets
            if entry_words & keywords
        )

        token_percentage = covered_tokens / total_tokens * 100
        entry_percentage = covered_entries / total_entries * 100

        print(
            f"Top {size:>4}: "
            f"Token coverage {token_percentage:>6.2f}% | "
            f"Entry coverage {entry_percentage:>6.2f}%"
        )


# Experiment 2: Remove dictionary-style words

dictionary_filler_words = {
    "having",
    "used",
    "pertaining",
    "called",
    "etc",
    "especially",
    "usually",
    "hence",
    "see"
}

filtered_frequency = Counter()
filtered_breadth = Counter()
filtered_entry_word_sets = []

for entry in dictionary:
    words = [
        word for word in entry["definition_words"]
        if word not in dictionary_filler_words
    ]

    filtered_frequency.update(words)
    filtered_breadth.update(set(words))
    filtered_entry_word_sets.append(set(words))

filtered_total_tokens = sum(filtered_frequency.values())

print("\n--- Filtered Keyword Coverage ---")
print(f"Words excluded: {len(dictionary_filler_words)}")
print(f"Remaining word occurrences: {filtered_total_tokens:,}")

for ranking_name, ranking in [
    ("Frequency", filtered_frequency),
    ("Breadth", filtered_breadth)
]:
    print(f"\nFiltered ranking by {ranking_name}:")

    ranked_words = [
        word for word, count in ranking.most_common()
    ]

    for size in sizes:
        keywords = set(ranked_words[:size])

        covered_tokens = sum(
            filtered_frequency[word] for word in keywords
        )

        covered_entries = sum(
            1 for entry_words in filtered_entry_word_sets
            if entry_words & keywords
        )

        token_percentage = (
            covered_tokens / filtered_total_tokens * 100
        )

        entry_percentage = (
            covered_entries / total_entries * 100
        )

        print(
            f"Top {size:>4}: "
            f"Token coverage {token_percentage:>6.2f}% | "
            f"Entry coverage {entry_percentage:>6.2f}%"
        )
print("\n--- Top 25 Filtered Keywords ---")

print("\nFrequency:")
for word, count in filtered_frequency.most_common(25):
    print(f"{word}: {count}")

print("\nBreadth:")
for word, count in filtered_breadth.most_common(25):
    print(f"{word}: {count}")   


# Experiment 3: Sensitivity Analysis

base_exclusions = dictionary_filler_words

filter_scenarios = {
    "Original": set(),
    "Current filter": base_exclusions,
    "Plus abbreviation": base_exclusions | {"esp"},
    "Plus taxonomy": base_exclusions | {"genus", "species"},
    "Combined": base_exclusions | {"esp", "genus", "species"}
}

print("\n--- Sensitivity Analysis ---")

for scenario_name, excluded_words in filter_scenarios.items():
    frequency = Counter()
    breadth = Counter()
    entry_word_sets = []

    for entry in dictionary:
        words = {
            word for word in entry["definition_words"]
            if word not in excluded_words
        }

        frequency.update(entry["definition_words"][i]
                         for i, word in enumerate(entry["definition_words"])
                         if word not in excluded_words)
        breadth.update(words)
        entry_word_sets.append(words)

    total_tokens = sum(frequency.values())

    print(f"\n{scenario_name}")
    print(f"Excluded words: {len(excluded_words)}")

    for ranking_name, ranking in [
        ("Frequency", frequency),
        ("Breadth", breadth)
    ]:
        top_words = [
            word for word, count in ranking.most_common(1000)
        ]
        selected = set(top_words)

        covered_tokens = sum(frequency[word] for word in selected)
        covered_entries = sum(
            1 for words in entry_word_sets if words & selected
        )

        token_percentage = covered_tokens / total_tokens * 100
        entry_percentage = covered_entries / total_entries * 100

        print(
            f"{ranking_name}: "
            f"Top 1,000 cover {token_percentage:.2f}% of tokens "
            f"and {entry_percentage:.2f}% of entries"
        )

# Experiment 4: Compare Against Random Word Selection

import random

random.seed(42)

sizes = [10, 25, 50, 100, 250, 500, 1000]
trials = 1000

all_words = list(filtered_frequency.keys())

print("\n--- Random Baseline Comparison ---")

for size in sizes:
    random_token_results = []
    random_entry_results = []

    for _ in range(trials):
        selected_words = set(random.sample(all_words, size))

        covered_tokens = sum(
            filtered_frequency[word]
            for word in selected_words
        )

        covered_entries = sum(
            1 for words in filtered_entry_word_sets
            if words & selected_words
        )

        random_token_results.append(
            covered_tokens / filtered_total_tokens * 100
        )

        random_entry_results.append(
            covered_entries / total_entries * 100
        )

    average_tokens = sum(random_token_results) / trials
    average_entries = sum(random_entry_results) / trials

    top_frequency_words = {
        word for word, count in filtered_frequency.most_common(size)
    }

    top_breadth_words = {
        word for word, count in filtered_breadth.most_common(size)
    }

    frequency_entries = sum(
        1 for words in filtered_entry_word_sets
        if words & top_frequency_words
    ) / total_entries * 100

    breadth_entries = sum(
        1 for words in filtered_entry_word_sets
        if words & top_breadth_words
    ) / total_entries * 100

    print(f"\nTop {size} words:")
    print(f"Random average entry coverage: {average_entries:.2f}%")
    print(f"Frequency entry coverage:      {frequency_entries:.2f}%")
    print(f"Breadth entry coverage:        {breadth_entries:.2f}%")
