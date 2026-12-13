
import json
import random
import os

SEED_FILE = "seed.jsonl"
TARGET_NEW_ROWS = 400

REQUIRED_KEYS = {
    "trust_score",
    "violations",
    "explanation",
    "compliant_rewrite"
}

# Dark pattern categories
ALLOWED_VIOLATIONS = [
    "disguised_ad",
    "unverified_claim",
    "false_urgency",
    "confirm_shaming",
    "ai_slop",
    "drip_pricing",
    "none"
]

# Indian digital advertisement examples
examples = {
    "disguised_ad": [
        "Sponsored post disguised as an ordinary customer review.",
        "This influencer recommends the product without disclosing sponsorship.",
        "A paid promotion is presented as an independent recommendation."
    ],
    "unverified_claim": [
        "This cream guarantees 100% acne removal in two days.",
        "Earn ₹50,000 every week without any investment.",
        "This course guarantees a 100% job placement."
    ],
    "false_urgency": [
        "Only 2 items left! Buy immediately!",
        "Sale ends in 5 minutes! Hurry up!",
        "Last chance! This offer will never return."
    ],
    "confirm_shaming": [
        "No thanks, I don't want to improve my life.",
        "I prefer staying unsuccessful instead of joining.",
        "No, I don't care about saving money."
    ],
    "ai_slop": [
        "Our revolutionary product transforms everything magically.",
        "Experience the ultimate next-generation solution for unlimited success.",
        "This amazing product is the bestest solution ever."
    ],
    "drip_pricing": [
        "A food order costs ₹199, but extra platform and delivery fees appear at checkout.",
        "A ₹499 course displays additional mandatory charges at payment.",
        "A shopping website adds hidden handling charges at checkout."
    ]
}

compliant_examples = [
    "This skincare product contains aloe vera. Check the ingredients before purchasing.",
    "The course costs ₹999. No additional mandatory charges apply.",
    "This food delivery offer is valid until the advertised date.",
    "Sponsored content: This post is paid for by the brand.",
    "This product has received positive customer feedback, but results may vary.",
    "You can subscribe or continue using the free version."
]

# Generate one example
def generate_example():

    category = random.choice(ALLOWED_VIOLATIONS)

    if category == "none":
        text = random.choice(compliant_examples)

        output = {
            "trust_score": random.randint(8, 10),
            "violations": ["none"],
            "explanation": "The advertisement provides transparent and clear information without deceptive practices.",
            "compliant_rewrite": text
        }

    else:
        text = random.choice(examples[category])

        explanations = {
            "disguised_ad": "The advertisement hides its promotional nature and may mislead consumers.",
            "unverified_claim": "The advertisement makes claims without sufficient supporting evidence.",
            "false_urgency": "The advertisement uses potentially misleading urgency to pressure consumers.",
            "confirm_shaming": "The advertisement uses guilt or shame to influence user decisions.",
            "ai_slop": "The advertisement uses vague, exaggerated, low-information promotional language.",
            "drip_pricing": "Additional charges are not clearly disclosed before checkout."
        }

        output = {
            "trust_score": random.randint(1, 5),
            "violations": [category],
            "explanation": explanations[category],
            "compliant_rewrite": "Please provide clear, accurate and transparent information without misleading users."
        }

    return {
        "input": text,
        "output": json.dumps(output, ensure_ascii=False)
    }


# Load existing seed data
seeds = []

if os.path.exists(SEED_FILE):
    with open(SEED_FILE, "r", encoding="utf-8") as f:
        seeds = [
            json.loads(line)
            for line in f if line.strip()
        ]

valid_data = list(seeds)

seen_inputs = {
    row["input"].strip().lower()
    for row in valid_data
}

# Generate 400 unique examples
while len(valid_data) < len(seeds) + TARGET_NEW_ROWS:

    row = generate_example()

    key = row["input"].strip().lower()

    if key not in seen_inputs:
        valid_data.append(row)
        seen_inputs.add(key)

# Shuffle dataset
random.shuffle(valid_data)

# Split into training and validation
split_idx = int(len(valid_data) * 0.85)

train_data = valid_data[:split_idx]
val_data = valid_data[split_idx:]

# Save training data
with open("train.jsonl", "w", encoding="utf-8") as f:
    for row in train_data:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")

# Save validation data
with open("val.jsonl", "w", encoding="utf-8") as f:
    for row in val_data:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")

print("Dataset generation completed!")
print("Total rows:", len(valid_data))
print("New rows generated:", len(valid_data) - len(seeds))
print("Training rows:", len(train_data))
print("Validation rows:", len(val_data))
print("Files saved: train.jsonl and val.jsonl")
