from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
df = pd.read_csv(ROOT / "data" / "iris_dataset.csv")

print("Dataset shape:", df.shape)
print("\nData types:\n", df.dtypes)
print("\nMissing values:\n", df.isna().sum())
print("\nDuplicate rows:", df.duplicated().sum())
print("\nSummary statistics:\n", df.describe())
print("\nSpecies counts:\n", df["species"].value_counts())

numeric = df.select_dtypes(include="number")
(ROOT / "outputs").mkdir(exist_ok=True)
numeric.describe().to_csv(ROOT / "outputs" / "summary_statistics.csv")
numeric.corr().to_csv(ROOT / "outputs" / "correlation_matrix.csv")
df["species"].value_counts().to_csv(ROOT / "outputs" / "species_counts.csv")

plt.figure(figsize=(7, 4))
df["species"].value_counts().plot(kind="bar")
plt.title("Number of Iris Samples by Species")
plt.xlabel("Species")
plt.ylabel("Number of samples")
plt.tight_layout()
plt.savefig(ROOT / "outputs" / "species_counts.png", dpi=150)
plt.close()

plt.figure(figsize=(7, 4))
for species, group in df.groupby("species"):
    plt.scatter(group["petal_length"], group["petal_width"], label=species, alpha=0.75)
plt.title("Petal Length vs Petal Width")
plt.xlabel("Petal length (cm)")
plt.ylabel("Petal width (cm)")
plt.legend()
plt.tight_layout()
plt.savefig(ROOT / "outputs" / "petal_relationship.png", dpi=150)
plt.close()

plt.figure(figsize=(7, 4))
df.boxplot(column="sepal_length", by="species")
plt.title("Sepal Length Distribution by Species")
plt.suptitle("")
plt.xlabel("Species")
plt.ylabel("Sepal length (cm)")
plt.tight_layout()
plt.savefig(ROOT / "outputs" / "sepal_length_boxplot.png", dpi=150)
plt.close()

print("\nAnalysis complete. Results saved in outputs/.")
