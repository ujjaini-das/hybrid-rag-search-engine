from app.classification.ml_classifier import train_classifier


if __name__ == "__main__":
    model, metrics = train_classifier()

    print("\nBusiness Classification Model")
    print("=" * 40)
    print("Dataset records:", metrics["dataset_records"])
    print("Training records:", metrics["training_records"])
    print("Testing records:", metrics["testing_records"])
    print("Accuracy:", metrics["accuracy"])

    print("\nClassification Report")

    for category, values in metrics["classification_report"].items():
        if isinstance(values, dict):
            print(
                f"{category}: "
                f"Precision={values['precision']:.2f}, "
                f"Recall={values['recall']:.2f}, "
                f"F1={values['f1-score']:.2f}"
            )

    print("\nModel saved successfully.")