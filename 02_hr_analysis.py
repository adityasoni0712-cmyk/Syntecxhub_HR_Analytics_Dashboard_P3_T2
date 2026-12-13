"""
Syntecxhub Data Analysis Internship - Project 2: HR Analytics Dashboard
STEP 2: Attrition analysis, KPIs, correlation analysis, charts, dashboard image

Input : data/clean_hr_data.csv
Output: charts/*.png, data/summary_stats.json, data/attrition_by_*.csv

Run: python 02_hr_analysis.py
"""
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import FancyBboxPatch, Rectangle

df = pd.read_csv("data/clean_hr_data.csv")
BLUE, PINK, GREEN, ORANGE, GREY, INK, DARK, BG = "#4C6EF5", "#F06595", "#2F9E44", "#FFA94D", "#868E96", "#212529", "#1B1F3B", "#F3F2F1"
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
                     "grid.alpha": 0.2, "axes.axisbelow": True, "figure.dpi": 110})

ORD = {"AgeBand": ["18-25", "26-35", "36-45", "46-55", "56+"], "IncomeBand": ["<3K", "3K-6K", "6K-9K", "9K-12K", "12K+"],
       "TenureBand": ["0-2 yrs", "3-5 yrs", "6-10 yrs", "11-20 yrs", "20+ yrs"],
       "ExperienceBand": ["0-2 yrs", "3-5 yrs", "6-10 yrs", "11-20 yrs", "20+ yrs"],
       "DistanceBand": ["1-5 km", "6-10 km", "11-20 km", "20+ km"],
       "JobSatisfactionLabel": ["Low", "Medium", "High", "Very High"],
       "WorkLifeBalanceLabel": ["Bad", "Good", "Better", "Best"],
       "EnvironmentSatisfactionLabel": ["Low", "Medium", "High", "Very High"],
       "StockOptionLevel": [0, 1, 2, 3]}


def rate(by):
    g = df.groupby(by).agg(Employees=("AttritionFlag", "size"), Left=("AttritionFlag", "sum"))
    g["AttritionRate"] = (g.Left / g.Employees * 100).round(1)
    g["RetentionRate"] = (100 - g.AttritionRate).round(1)
    if by in ORD:
        g = g.reindex(ORD[by])
    return g


def save(name):
    plt.tight_layout(); plt.savefig(f"charts/{name}.png", dpi=130, facecolor="white"); plt.close()


# ------------------------------------------------------------------ KPIs
total, left = len(df), int(df.AttritionFlag.sum())
att = left / total * 100
K = {"employees": total, "left": left, "stayed": total - left, "attrition_rate": round(att, 1), "retention_rate": round(100 - att, 1),
     "avg_income": round(df.MonthlyIncome.mean()), "avg_income_left": round(df[df.AttritionFlag == 1].MonthlyIncome.mean()),
     "avg_income_stayed": round(df[df.AttritionFlag == 0].MonthlyIncome.mean()),
     "avg_tenure": round(df.YearsAtCompany.mean(), 1), "avg_tenure_left": round(df[df.AttritionFlag == 1].YearsAtCompany.mean(), 1),
     "avg_age": round(df.Age.mean(), 1), "overtime_pct": round((df.OverTime == "Yes").mean() * 100, 1)}
print("KPIs:", K)

tables = {b: rate(b) for b in ["Department", "JobRole", "OverTime", "BusinessTravel", "MaritalStatus", "Gender", "EducationField",
                               "AgeBand", "IncomeBand", "TenureBand", "ExperienceBand", "DistanceBand", "JobSatisfactionLabel",
                               "WorkLifeBalanceLabel", "EnvironmentSatisfactionLabel", "StockOptionLevel", "JobLevel"]}
for b, t in tables.items():
    t.to_csv(f"data/attrition_by_{b}.csv")
role = tables["JobRole"].sort_values("AttritionRate", ascending=False)
dept = tables["Department"]
print(dept, role, sep="\n")

# ------------------------------------------------------------------ CORRELATION
df["OverTimeFlag"] = (df.OverTime == "Yes").astype(int)   # Yes/No columns become 1/0 so they can be correlated
num = df.select_dtypes("number").drop(columns=["EmployeeNumber", "Education"])
corr = num.corr()
cy = corr["AttritionFlag"].drop("AttritionFlag").sort_values()
print("\nTop correlations with attrition:\n", cy.reindex(cy.abs().sort_values(ascending=False).index).head(10).round(3))

# ------------------------------------------------------------------ CHARTS
# 1 department
fig, ax = plt.subplots(figsize=(7.5, 4.6))
b = ax.bar(dept.index, dept.AttritionRate, color=[BLUE, PINK, ORANGE][:len(dept)], width=0.55)
for r, (_, row) in zip(b, dept.iterrows()):
    ax.text(r.get_x() + r.get_width() / 2, r.get_height() + 0.4, f"{row.AttritionRate}%\n({int(row.Left)} of {int(row.Employees)})", ha="center", fontsize=9)
ax.axhline(att, color=GREY, ls="--", lw=1); ax.text(2.45, att + 0.4, f"company avg {att:.1f}%", ha="right", color=GREY, fontsize=9)
ax.set_ylabel("Attrition rate (%)"); ax.set_ylim(0, dept.AttritionRate.max() * 1.3); ax.set_title("Attrition Rate by Department")
save("1_attrition_by_department")

# 2 job role
fig, ax = plt.subplots(figsize=(8.5, 5))
r_ = role.sort_values("AttritionRate")
b = ax.barh(r_.index, r_.AttritionRate, color=[PINK if v > att else BLUE for v in r_.AttritionRate])
for y, v, n in zip(range(len(r_)), r_.AttritionRate, r_.Employees):
    ax.text(v + 0.4, y, f"{v}%  (n={n})", va="center", fontsize=9)
ax.axvline(att, color=GREY, ls="--", lw=1); ax.set_xlabel("Attrition rate (%)"); ax.set_xlim(0, r_.AttritionRate.max() * 1.25)
ax.set_title("Attrition Rate by Job Role (pink = above company average)"); ax.grid(axis="y", visible=False)
save("2_attrition_by_job_role")

# 3 overtime / travel / marital
fig, axs = plt.subplots(1, 3, figsize=(13, 4.4))
for ax, k, c in zip(axs, ["OverTime", "BusinessTravel", "MaritalStatus"], [PINK, ORANGE, BLUE]):
    t = tables[k]; bb = ax.bar(t.index, t.AttritionRate, color=c, width=0.55)
    ax.bar_label(bb, fmt="%.1f%%", padding=3, fontsize=9); ax.set_ylim(0, 35); ax.set_title(k); ax.tick_params(axis="x", labelsize=8.5)
axs[0].set_ylabel("Attrition rate (%)"); fig.suptitle("Attrition by Overtime, Business Travel and Marital Status", fontweight="bold")
save("3_attrition_overtime_travel_marital")

# 4 income
fig, axs = plt.subplots(1, 2, figsize=(12, 4.6))
t = tables["IncomeBand"]; bb = axs[0].bar(t.index, t.AttritionRate, color=BLUE, width=0.6)
axs[0].bar_label(bb, fmt="%.1f%%", padding=3, fontsize=9); axs[0].set_xlabel("Monthly income band ($)"); axs[0].set_ylabel("Attrition rate (%)")
axs[0].set_ylim(0, t.AttritionRate.max() * 1.25); axs[0].set_title("Attrition by Salary Band")
dd = df.groupby(["Department", "Status"]).MonthlyIncome.mean().unstack()[["Stayed", "Left"]]
x = np.arange(len(dd)); w = 0.38
axs[1].bar(x - w / 2, dd.Stayed, w, color=BLUE, label="Stayed"); axs[1].bar(x + w / 2, dd.Left, w, color=PINK, label="Left")
for i, (s_, l_) in enumerate(zip(dd.Stayed, dd.Left)):
    axs[1].text(i - w / 2, s_ + 80, f"${s_:,.0f}", ha="center", fontsize=8.5); axs[1].text(i + w / 2, l_ + 80, f"${l_:,.0f}", ha="center", fontsize=8.5)
axs[1].set_xticks(x); axs[1].set_xticklabels(dd.index, fontsize=9); axs[1].set_ylabel("Average monthly income ($)"); axs[1].legend(frameon=False)
axs[1].set_title("Average Salary: Stayed vs Left")
save("4_attrition_and_salary")

# 5 tenure / experience / age
fig, axs = plt.subplots(1, 3, figsize=(14, 4.4))
for ax, k, c in zip(axs, ["TenureBand", "ExperienceBand", "AgeBand"], [PINK, BLUE, ORANGE]):
    t = tables[k]; ax.plot(t.index, t.AttritionRate, marker="o", color=c, lw=2.5, ms=7)
    for xx, v in zip(t.index, t.AttritionRate): ax.annotate(f"{v}%", (xx, v), textcoords="offset points", xytext=(0, 8), ha="center", fontsize=9)
    ax.set_ylim(0, max(t.AttritionRate) * 1.3); ax.set_title({"TenureBand": "Years at company", "ExperienceBand": "Total working years", "AgeBand": "Age"}[k])
axs[0].set_ylabel("Attrition rate (%)"); fig.suptitle("Attrition by Tenure, Experience and Age", fontweight="bold")
save("5_attrition_tenure_experience_age")

# 6 satisfaction
fig, axs = plt.subplots(1, 3, figsize=(13.5, 4.4))
for ax, k, ttl in zip(axs, ["JobSatisfactionLabel", "WorkLifeBalanceLabel", "EnvironmentSatisfactionLabel"],
                      ["Job satisfaction", "Work-life balance", "Environment satisfaction"]):
    t = tables[k]; bb = ax.bar(t.index, t.AttritionRate, color=GREEN, width=0.55)
    ax.bar_label(bb, fmt="%.1f%%", padding=3, fontsize=9); ax.set_ylim(0, 35); ax.set_title(ttl)
axs[0].set_ylabel("Attrition rate (%)"); fig.suptitle("Attrition by Satisfaction Scores", fontweight="bold")
save("6_attrition_by_satisfaction")

# 7 correlation: ranked bars + heatmap
fig, ax = plt.subplots(figsize=(8, 7))
c2 = cy.reindex(cy.abs().sort_values().index)
c2 = c2.iloc[-14:]
ax.barh(c2.index, c2.values, color=[PINK if v > 0 else BLUE for v in c2.values])
for y, v in enumerate(c2.values): ax.text(v + (0.003 if v > 0 else -0.003), y, f"{v:+.2f}", va="center", ha="left" if v > 0 else "right", fontsize=9)
ax.axvline(0, color=INK, lw=0.8); ax.set_xlim(-0.25, 0.32); ax.grid(axis="y", visible=False)
ax.set_title("Correlation with Attrition (pink = more attrition, blue = less)"); ax.set_xlabel("Pearson correlation with AttritionFlag")
save("7_correlation_with_attrition")

keys = ["AttritionFlag", "Age", "MonthlyIncome", "JobLevel", "TotalWorkingYears", "YearsAtCompany", "YearsInCurrentRole",
        "YearsWithCurrManager", "YearsSinceLastPromotion", "StockOptionLevel", "JobSatisfaction", "WorkLifeBalance", "DistanceFromHome", "PercentSalaryHike"]
cm = num[keys].corr()
fig, ax = plt.subplots(figsize=(9.5, 8)); im = ax.imshow(cm, cmap="RdBu_r", vmin=-1, vmax=1)
ax.set_xticks(range(len(keys))); ax.set_xticklabels(keys, rotation=60, ha="right", fontsize=8.5); ax.set_yticks(range(len(keys))); ax.set_yticklabels(keys, fontsize=8.5)
for i in range(len(keys)):
    for j in range(len(keys)): ax.text(j, i, f"{cm.values[i, j]:.1f}", ha="center", va="center", fontsize=7, color="white" if abs(cm.values[i, j]) > 0.6 else INK)
ax.grid(False); plt.colorbar(im, fraction=0.04); ax.set_title("Correlation Heatmap of Key Numeric Factors")
save("8_correlation_heatmap")

# 9 salary by department / job level box
fig, ax = plt.subplots(figsize=(8.5, 4.8))
order = df.groupby("JobRole").MonthlyIncome.median().sort_values().index
ax.boxplot([df[df.JobRole == r].MonthlyIncome for r in order], vert=False, tick_labels=order, patch_artist=True,
           boxprops={"facecolor": "#DBE4FF"}, medianprops={"color": PINK})
ax.set_xlabel("Monthly income ($)"); ax.set_title("Salary Distribution by Job Role"); ax.grid(axis="y", visible=False)
save("9_salary_by_job_role")

# ------------------------------------------------------------------ DASHBOARD IMAGE
ot, noot = tables["OverTime"].loc["Yes", "AttritionRate"], tables["OverTime"].loc["No", "AttritionRate"]
worst_role, best_role = role.index[0], role.index[-1]
ten0 = tables["TenureBand"].iloc[0].AttritionRate
inc0, inc4 = tables["IncomeBand"].iloc[0].AttritionRate, tables["IncomeBand"].iloc[-1].AttritionRate
fig = plt.figure(figsize=(16, 9), dpi=120, facecolor=BG)
bg = fig.add_axes([0, 0, 1, 1]); bg.set_xlim(0, 1); bg.set_ylim(0, 1); bg.axis("off")
def card(x, y, w, h): bg.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.006", fc="white", ec="#DEE2E6", lw=1))
bg.add_patch(Rectangle((0, 0.925), 1, 0.075, fc=DARK, ec="none"))
bg.text(0.014, 0.962, "HR Analytics Dashboard: Employee Attrition", color="white", fontsize=19, fontweight="bold", va="center")
bg.text(0.986, 0.962, "Generated with Python  |  IBM HR dataset (1,470 employees)", color="#ADB5BD", fontsize=10, ha="right", va="center")
kp = [("Total Employees", f"{total:,}", BLUE), ("Attrition Rate", f"{att:.1f}%", PINK), ("Retention Rate", f"{100 - att:.1f}%", GREEN),
      ("Avg Monthly Income", f"\\${K['avg_income']:,}", ORANGE), ("Avg Tenure", f"{K['avg_tenure']} yrs", "#845EF7")]
kw, gap = (0.98 - 4 * 0.01) / 5, 0.01
for i, (t, v, c) in enumerate(kp):
    x = 0.01 + i * (kw + gap); card(x, 0.80, kw, 0.108); bg.add_patch(Rectangle((x, 0.80), 0.005, 0.108, fc=c, ec="none"))
    bg.text(x + 0.016, 0.885, t, fontsize=10.5, color=GREY, va="center"); bg.text(x + 0.016, 0.833, v, fontsize=25, fontweight="bold", color=INK, va="center")
cw, ch, cg = (0.98 - 2 * 0.0125) / 3, 0.35, 0.0125
pos = [(0.01 + c * (cw + cg), r) for r in (0.425, 0.04) for c in range(3)]
for (cx, cy_) in pos: card(cx, cy_, cw, ch)
def axp(i, title):
    cx, cy_ = pos[i]; a = fig.add_axes([cx + 0.032, cy_ + 0.065, cw - 0.048, ch - 0.14]); fig.text(cx + 0.012, cy_ + ch - 0.03, title, fontsize=11.5, fontweight="bold", color=INK); return a
a = axp(0, "Attrition Rate by Department"); bb = a.bar(["R&D", "Sales", "HR"], dept.loc[["Research & Development", "Sales", "Human Resources"], "AttritionRate"], color=[BLUE, PINK, ORANGE], width=0.5)
a.bar_label(bb, fmt="%.1f%%", padding=3); a.axhline(att, color=GREY, ls="--", lw=1); a.set_ylim(0, 28); a.set_ylabel("%", fontsize=9)
a = axp(1, "Attrition Rate by Job Role"); a.set_position([pos[1][0] + 0.09, pos[1][1] + 0.065, cw - 0.105, ch - 0.14]); r_ = role.sort_values("AttritionRate")
short = {"Healthcare Representative": "Healthcare Rep.", "Laboratory Technician": "Lab Technician", "Manufacturing Director": "Mfg Director",
         "Sales Representative": "Sales Rep.", "Research Scientist": "Research Sci.", "Research Director": "Research Dir."}
a.barh([short.get(n, n) for n in r_.index], r_.AttritionRate, color=[PINK if v > att else BLUE for v in r_.AttritionRate])
for y, v in enumerate(r_.AttritionRate): a.text(v + 0.4, y, f"{v}%", va="center", fontsize=8.5)
a.tick_params(axis="y", labelsize=8.5); a.set_xlim(0, 48); a.grid(axis="y", visible=False)
a = axp(2, "Attrition Rate by Salary Band"); t = tables["IncomeBand"]; bb = a.bar(t.index, t.AttritionRate, color=BLUE, width=0.6); a.bar_label(bb, fmt="%.0f%%", padding=3, fontsize=9); a.set_ylim(0, 32)
a = axp(3, "Attrition by Overtime"); t = tables["OverTime"]; bb = a.bar(["No overtime", "Overtime"], t.loc[["No", "Yes"], "AttritionRate"], color=[BLUE, PINK], width=0.5); a.bar_label(bb, fmt="%.1f%%", padding=3); a.set_ylim(0, 40)
a = axp(4, "Attrition by Years at Company"); t = tables["TenureBand"]; a.plot(t.index, t.AttritionRate, marker="o", color=PINK, lw=2.5, ms=7)
for xx, v in zip(t.index, t.AttritionRate): a.annotate(f"{v:.0f}%", (xx, v), textcoords="offset points", xytext=(0, 8), ha="center", fontsize=9)
a.set_ylim(0, 40); a.tick_params(axis="x", labelsize=8.5)
cx, cy_ = pos[5]; fig.text(cx + 0.012, cy_ + ch - 0.03, "Key Insights", fontsize=11.5, fontweight="bold", color=INK)
ins = [("Overtime is the strongest signal", f"{ot:.1f}% attrition with overtime vs {noot:.1f}% without"),
       ("Early-tenure risk", f"{ten0:.1f}% of employees with 0-2 years leave"),
       ("Pay matters", f"{inc0:.1f}% attrition under \\$3K a month vs {inc4:.1f}% above \\$12K"),
       ("Hot spot", f"{worst_role}: {role.AttritionRate.iloc[0]}% (company {att:.1f}%)")]
yy = cy_ + ch - 0.085
for n, (h, bdy) in enumerate(ins, 1):
    bg.add_patch(FancyBboxPatch((cx + 0.012, yy - 0.012), 0.022, 0.04, boxstyle="round,pad=0,rounding_size=0.004", fc=BLUE, ec="none"))
    bg.text(cx + 0.023, yy + 0.008, str(n), color="white", fontsize=11, fontweight="bold", ha="center", va="center")
    bg.text(cx + 0.042, yy + 0.018, h, fontsize=10.5, fontweight="bold", color=INK, va="center"); bg.text(cx + 0.042, yy - 0.006, bdy, fontsize=8.8, color=GREY, va="center"); yy -= 0.068
fig.savefig("charts/0_hr_dashboard_overview.png", dpi=120, facecolor=BG); plt.close()

# ------------------------------------------------------------------ STATS
K.update({"corr_top": {k: round(float(v), 3) for k, v in cy.reindex(cy.abs().sort_values(ascending=False).index).head(8).items()},
          "dept": dept[["Employees", "Left", "AttritionRate"]].to_dict("index"),
          "roles": role[["Employees", "Left", "AttritionRate"]].to_dict("index"),
          "overtime": tables["OverTime"][["Employees", "Left", "AttritionRate"]].to_dict("index"),
          "income": tables["IncomeBand"][["Employees", "Left", "AttritionRate"]].to_dict("index"),
          "tenure": tables["TenureBand"][["Employees", "Left", "AttritionRate"]].to_dict("index"),
          "travel": tables["BusinessTravel"][["Employees", "Left", "AttritionRate"]].to_dict("index"),
          "marital": tables["MaritalStatus"][["Employees", "Left", "AttritionRate"]].to_dict("index"),
          "stock": {str(k): v for k, v in tables["StockOptionLevel"][["Employees", "Left", "AttritionRate"]].to_dict("index").items()},
          "jobsat": tables["JobSatisfactionLabel"][["Employees", "Left", "AttritionRate"]].to_dict("index"),
          "wlb": tables["WorkLifeBalanceLabel"][["Employees", "Left", "AttritionRate"]].to_dict("index"),
          "age": tables["AgeBand"][["Employees", "Left", "AttritionRate"]].to_dict("index")})
json.dump(K, open("data/summary_stats.json", "w"), indent=2, default=lambda o: o.item() if hasattr(o, "item") else str(o))
print("Done.")
