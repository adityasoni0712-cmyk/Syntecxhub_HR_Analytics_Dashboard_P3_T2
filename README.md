# HR Analytics Dashboard: Employee Attrition

Syntecxhub Data Analysis Internship - Project 2 (HR Analytics Dashboard).

Which employees leave, and why? This project analyses 1,470 employees (salary, department, experience, job role and more), finds patterns in attrition, tests which factors are most related to it, and turns the result into an HR dashboard for decision-making.

![Dashboard](charts/0_hr_dashboard_overview.png)

> The image above is generated with Python (matplotlib). The interactive Power BI version is in `powerbi/` (open the `.pbip` file; see `powerbi/HOW_TO_OPEN.txt`). It has 4 pages: Attrition Overview, Attrition Drivers, Salary Analysis and Employee Details.

## Dataset
**IBM HR Analytics Employee Attrition & Performance** (Kaggle, by pavansubhash). 1,470 employees, 35 columns. It is a fictional dataset created by IBM data scientists for learning, so the findings show analysis technique, not real company facts.

## Steps (matching the task)
| Task requirement | Where |
|---|---|
| Analyse employee data (salary, department, experience) | `02_hr_analysis.py`, charts 4, 5, 9 |
| Identify patterns in attrition | charts 3, 4, 5, 6 |
| Correlation analysis to find key factors | charts 7 and 8 |
| Compare attrition across departments and roles | charts 1 and 2 |
| KPIs: attrition rate, retention rate | dashboard cards and Power BI measures |
| HR dashboard for decision-making | `charts/0_hr_dashboard_overview.png` and `powerbi/` |

## Method
1. **Clean** (`01_prepare_data.py`): checked missing values (0), duplicate rows (0) and duplicate employee numbers (0). Dropped 3 columns with a single value (`EmployeeCount`, `Over18`, `StandardHours`). Added readable labels for coded columns, an `AttritionFlag` (1 = left, 0 = stayed), and bands for age, income, tenure, total experience and commute distance.
2. **KPIs** (`02_hr_analysis.py`):
   - Attrition rate = employees who left / total employees
   - Retention rate = 100% - attrition rate
3. **Group comparisons**: attrition rate for every category (department, role, overtime, travel, marital status, salary band, tenure, age, satisfaction, stock options).
4. **Correlation**: Pearson correlation of each numeric column (and Overtime as 1/0) with `AttritionFlag`, plus a heatmap between the key numeric factors.

## Key KPIs
| KPI | Value |
|---|---|
| Employees | 1,470 |
| Left | 237 |
| **Attrition rate** | **16.1%** |
| **Retention rate** | **83.9%** |
| Average monthly income | $6,503 (stayed $6,833, left $4,787) |
| Average tenure | 7.0 years (those who left: 5.1) |

## Attrition by department
| Department | Employees | Left | Attrition rate |
|---|---|---|---|
| Human Resources | 63 | 12 | 19.0% |
| Research & Development | 961 | 133 | 13.8% |
| Sales | 446 | 92 | 20.6% |

## Attrition by job role
| Job role | Employees | Left | Attrition rate |
|---|---|---|---|
| Sales Representative | 83 | 33 | 39.8% |
| Laboratory Technician | 259 | 62 | 23.9% |
| Human Resources | 52 | 12 | 23.1% |
| Sales Executive | 326 | 57 | 17.5% |
| Research Scientist | 292 | 47 | 16.1% |
| Healthcare Representative | 131 | 9 | 6.9% |
| Manufacturing Director | 145 | 10 | 6.9% |
| Manager | 102 | 5 | 4.9% |
| Research Director | 80 | 2 | 2.5% |

## Correlation with attrition (strongest 8)
| Factor | Correlation |
|---|---|
| OverTimeFlag | +0.25 |
| TotalWorkingYears | -0.17 |
| JobLevel | -0.17 |
| YearsInCurrentRole | -0.16 |
| MonthlyIncome | -0.16 |
| Age | -0.16 |
| YearsWithCurrManager | -0.16 |
| StockOptionLevel | -0.14 |

All correlations are weak to moderate (the strongest is +0.25), so no single factor explains attrition. Overtime is the strongest. A negative value means more of that factor goes with less attrition.

## Key findings
- **Overtime is the strongest signal:** 30.5% attrition with overtime vs 10.4% without.
- **Sales Representatives leave most:** 39.8% (33 of 83), about 2.5 times the company average. Sales is the highest-attrition department (20.6%), R&D the lowest (13.8%).
- **Pay and level matter:** attrition is 28.6% for incomes under $3K a month vs 5.6% above $12K. People who left earned $4,787 on average vs $6,833 for those who stayed.
- **The first two years are the riskiest:** 29.8% of employees with 0-2 years at the company left, and the youngest group (18-25) leaves at 35.8%.
- **Travel and marital status:** frequent travellers 24.9% vs non-travellers 8.0%; single employees 25.5% vs divorced 10.1%.
- **Stock options help:** 24.4% attrition with no stock options vs 9.4% at level 1.
- **Satisfaction:** low job satisfaction 22.8% vs very high 11.3%; bad work-life balance 31.2% (only 80 employees).

## Recommendations for HR
1. Review overtime workloads, especially in Sales Representative and Laboratory Technician roles (attrition with overtime: 66.7% vs 28.8% and 50.0% vs 15.7% without; small groups, so treat as a pointer).
2. Run a retention plan for Sales Representatives (pay, career path, coaching).
3. Strengthen onboarding and mentoring in the first two years.
4. Check pay for employees under $3K a month and for job level 1 (26.3% attrition, against 4.7%-14.7% at the other levels).
5. Extend stock options or similar benefits beyond the employees who already have them.
6. Track job satisfaction and work-life balance as early-warning signals.

## Limitations
- The data is a single snapshot with no dates, so trends over time cannot be measured.
- Correlation is not causation. The patterns say where to look, not why people leave.
- Some groups are small (for example 80 employees with bad work-life balance, 66 with 20+ years), so their rates are less reliable.
- Only 237 employees left, so attrition is the minority class.

## Run it yourself
```
pip install -r requirements.txt
python 01_prepare_data.py
python 02_hr_analysis.py
```

## Folder
```
01_prepare_data.py       step 1: clean + prepare
02_hr_analysis.py        step 2: KPIs, comparisons, correlation, charts
requirements.txt
data/                    raw_hr_employee_attrition.csv, clean_hr_data.csv, summary_stats.json,
                         attrition_by_*.csv (one table per factor)
charts/                  10 PNG charts incl. dashboard overview
powerbi/                 Power BI project (.pbip) with 4 report pages
LINKEDIN_POST.txt        post text
```

Author: Aditya Soni
