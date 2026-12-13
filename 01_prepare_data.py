"""
Syntecxhub Data Analysis Internship - Project 2: HR Analytics Dashboard
STEP 1: Clean and prepare the employee dataset

Input : data/raw_hr_employee_attrition.csv   (IBM HR Analytics Employee Attrition & Performance, Kaggle)
Output: data/clean_hr_data.csv

Run: python 01_prepare_data.py
"""
import pandas as pd

df = pd.read_csv("data/raw_hr_employee_attrition.csv")
print("Loaded:", df.shape)

# ---- checks
print("Missing values:", int(df.isnull().sum().sum()), "| duplicate rows:", int(df.duplicated().sum()),
      "| duplicate EmployeeNumber:", int(df.EmployeeNumber.duplicated().sum()))
df = df.drop_duplicates("EmployeeNumber").dropna()

# ---- drop columns with a single value (no information)
const = [c for c in df.columns if df[c].nunique() == 1]
print("Dropping constant columns:", const)
df = df.drop(columns=const)

# ---- readable labels for coded columns (per the dataset documentation)
df["EducationLevel"] = df.Education.map({1: "Below College", 2: "College", 3: "Bachelor", 4: "Master", 5: "Doctor"})
sat = {1: "Low", 2: "Medium", 3: "High", 4: "Very High"}
for c in ["EnvironmentSatisfaction", "JobSatisfaction", "RelationshipSatisfaction", "JobInvolvement"]:
    df[c + "Label"] = df[c].map(sat)
df["WorkLifeBalanceLabel"] = df.WorkLifeBalance.map({1: "Bad", 2: "Good", 3: "Better", 4: "Best"})
df["PerformanceLabel"] = df.PerformanceRating.map({1: "Low", 2: "Good", 3: "Excellent", 4: "Outstanding"})

# ---- target flags
df["AttritionFlag"] = (df.Attrition == "Yes").astype(int)
df["Status"] = df.Attrition.map({"Yes": "Left", "No": "Stayed"})

# ---- bands so charts read left to right
df["AgeBand"] = pd.cut(df.Age, [17, 25, 35, 45, 55, 100], labels=["18-25", "26-35", "36-45", "46-55", "56+"])
df["IncomeBand"] = pd.cut(df.MonthlyIncome, [0, 3000, 6000, 9000, 12000, 100000],
                          labels=["<3K", "3K-6K", "6K-9K", "9K-12K", "12K+"])
df["TenureBand"] = pd.cut(df.YearsAtCompany, [-1, 2, 5, 10, 20, 100], labels=["0-2 yrs", "3-5 yrs", "6-10 yrs", "11-20 yrs", "20+ yrs"])
df["ExperienceBand"] = pd.cut(df.TotalWorkingYears, [-1, 2, 5, 10, 20, 100], labels=["0-2 yrs", "3-5 yrs", "6-10 yrs", "11-20 yrs", "20+ yrs"])
df["DistanceBand"] = pd.cut(df.DistanceFromHome, [0, 5, 10, 20, 100], labels=["1-5 km", "6-10 km", "11-20 km", "20+ km"])
print("Bands with missing values:", int(df[["AgeBand", "IncomeBand", "TenureBand", "ExperienceBand", "DistanceBand"]].isnull().sum().sum()))

df.to_csv("data/clean_hr_data.csv", index=False)
print("Saved data/clean_hr_data.csv", df.shape, "| attrition rate: %.1f%%" % (df.AttritionFlag.mean() * 100))
