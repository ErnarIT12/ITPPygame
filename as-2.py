import os
import sys
import csv
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# =========================
# Task 1: File Setup with OS Module
# =========================
base_dir = os.path.dirname(os.path.abspath(__file__))
data_dir = os.path.join(base_dir, "data")
os.makedirs(data_dir, exist_ok=True)

filepath = os.path.join(data_dir, "students_scores.csv")

if not os.path.exists(filepath):
    print(f"Error: File not found -> {filepath}")
    print("Please run generate_data.py first or create students_scores.csv manually.")
    sys.exit(1)

print(f"File found: {filepath}")
print(f"Absolute path: {os.path.abspath(filepath)}")

# =========================
# Task 2: Reading CSV with csv Module
# =========================
print("\n" + "=" * 60)
print("TASK 2: Reading CSV with csv module")
print("=" * 60)

with open(filepath, "r", encoding="utf-8", newline="") as file:
    reader = csv.DictReader(file)

    print("Fields:", reader.fieldnames)

    rows = list(reader)

    print("\nFirst 5 rows:")
    for i, row in enumerate(rows[:5], start=1):
        print(f"Row {i}: {row}")

    print(f"\nTotal students: {len(rows)}")

# =========================
# Task 3: Data Analysis with Pandas
# =========================
print("\n" + "=" * 60)
print("TASK 3: Data Analysis with pandas")
print("=" * 60)

# 3a. Load and Inspect
df = pd.read_csv(filepath)

print("\nFirst 5 rows:")
print(df.head())

print("\nShape:", df.shape)

print("\nData types:")
print(df.dtypes)

# 3b. Descriptive Statistics
print("\nDescriptive statistics:")
print(df.describe())

score_columns = ["math_score", "python_score", "english_score"]

print("\nMean values:")
print(df[score_columns].mean())

print("\nMedian values:")
print(df[score_columns].median())

print("\nStandard deviation values:")
print(df[score_columns].std())

# 3c. New Column: Average Score
df["average_score"] = df[score_columns].mean(axis=1).round(2)

print("\nUpdated DataFrame (name, group, average_score):")
print(df[["name", "group", "average_score"]])

# 3d. Filtering
high_scorers = df[df["average_score"] >= 75]
group_101 = df[df["group"] == "SE-101"]

print("\nStudents with average_score >= 75:")
print(high_scorers[["name", "group", "average_score"]])

print("\nStudents in group SE-101:")
print(group_101)

# 3e. Group Analysis
group_means = df.groupby("group")[["math_score", "python_score", "english_score"]].mean().round(2)
gender_means = df.groupby("gender")["average_score"].mean().round(2)

print("\nMean scores by group:")
print(group_means)

print("\nMean average_score by gender:")
print(gender_means)

# =========================
# Task 4: Data Visualization with Matplotlib & Seaborn
# =========================
print("\n" + "=" * 60)
print("TASK 4: Data Visualization")
print("=" * 60)

sns.set_style("whitegrid")

# Plot 1 — Bar Chart: Average Score by Group
group_avg = df.groupby("group")["average_score"].mean().round(2)

plt.figure(figsize=(8, 5))
plt.bar(group_avg.index, group_avg.values, color=["#3498DB", "#E74C3C", "#2ECC71"])
plt.title("Average Score by Study Group")
plt.xlabel("Study Group")
plt.ylabel("Average Score")
plt.savefig(os.path.join(data_dir, "bar_group_avg.png"), dpi=150, bbox_inches="tight")
plt.close()

# Plot 2 — Histogram: Distribution of Python Scores
plt.figure(figsize=(8, 5))
plt.hist(df["python_score"], bins=10, color="#9B59B6", edgecolor="white")
plt.title("Distribution of Python Scores")
plt.xlabel("Python Score")
plt.ylabel("Number of Students")
plt.savefig(os.path.join(data_dir, "hist_python_scores.png"), dpi=150, bbox_inches="tight")
plt.close()

# Plot 3 — Box Plot: Score Distribution by Gender
plt.figure(figsize=(8, 5))
sns.boxplot(data=df, x="gender", y="average_score", palette="Set2")
plt.title("Score Distribution by Gender")
plt.xlabel("Gender")
plt.ylabel("Average Score")
plt.savefig(os.path.join(data_dir, "box_gender_scores.png"), dpi=150, bbox_inches="tight")
plt.close()

# Plot 4 — Heatmap: Correlation Matrix
plt.figure(figsize=(8, 6))
corr = df[["math_score", "python_score", "english_score", "average_score"]].corr()
sns.heatmap(corr, annot=True, cmap="Blues", fmt=".2f")
plt.title("Correlation Matrix of Student Scores")
plt.savefig(os.path.join(data_dir, "heatmap_correlation.png"), dpi=150, bbox_inches="tight")
plt.close()

print("\nAll plots were saved successfully in the 'data' folder.")

# =========================
# Bonus Task 1: Export Summary Report
# =========================
def get_grade(score):
    if score >= 90:
        return "A"
    elif score >= 75:
        return "B"
    elif score >= 60:
        return "C"
    else:
        return "F"

summary_df = df[["name", "group", "average_score"]].copy()
summary_df["Grade"] = summary_df["average_score"].apply(get_grade)

summary_path = os.path.join(data_dir, "summary_report.csv")
summary_df.to_csv(summary_path, index=False, encoding="utf-8")

print(f"Summary report saved to: {summary_path}")

# =========================
# Bonus Task 2: Scatter Plot
# =========================
plt.figure(figsize=(8, 5))
sns.scatterplot(data=df, x="math_score", y="python_score", hue="gender")
plt.title("Math Score vs Python Score")
plt.xlabel("Math Score")
plt.ylabel("Python Score")
plt.savefig(os.path.join(data_dir, "scatter_math_vs_python.png"), dpi=150, bbox_inches="tight")
plt.close()

print("Scatter plot saved successfully.")

# =========================
# Bonus Task 3: Top 3 Students
# =========================
top_3 = df.nlargest(3, "average_score")[["name", "group", "average_score"]]

print("\nTop 3 students by average_score:")
print(top_3.to_string(index=False))