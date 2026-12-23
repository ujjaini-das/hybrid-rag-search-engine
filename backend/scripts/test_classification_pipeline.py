
from app.classification.classification_pipeline import classify_business


test_descriptions = [
    "Restaurant serving chicken burgers and pizza",
    "Coffee shop serving espresso and cappuccino",
    "Bakery selling chocolate cakes and pastries",
    "Clothing and footwear retail store",
    "Hospital providing healthcare services",
    "Cloud software and cybersecurity company",
    "University providing computer science education",
    "Automobile repair and servicing centre",
    "Organic vegetable farming business",
    "Mobile application development company",
    "",
]


if __name__ == "__main__":
    print("\nIntegrated Business Classification Pipeline")
    print("=" * 75)

    for description in test_descriptions:
        result = classify_business(description)

        print("\nDescription:", description or "[EMPTY]")
        print("Category:", result["category"])
        print("Confidence:", result["confidence"], "%")
        print("Method:", result["method"])
        print("Status:", result["status"])
        print("Reason:", result["reason"])
