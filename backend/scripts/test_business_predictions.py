
from app.classification.ml_classifier import predict_category


test_descriptions = [
    "A restaurant serving spicy chicken burgers",
    "Premium espresso and cappuccino coffee shop",
    "Bakery selling chocolate cakes and pastries",
    "Online clothing and footwear store",
    "Medical diagnostic and healthcare centre",
    "Cloud software and cybersecurity services",
    "Professional coding and computer training institute",
    "Automobile repair and servicing centre",
    "Organic vegetable farming business",
    "Mobile application development company",
]


if __name__ == "__main__":
    print("\nBusiness Classification Predictions")
    print("=" * 65)

    for description in test_descriptions:
        result = predict_category(description)

        print("\nDescription:", description)
        print("Predicted category:", result["category"])
        print("Confidence:", result["confidence"], "%")
        print("Status:", result["status"])
