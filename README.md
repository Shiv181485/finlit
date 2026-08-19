# 📊 Credit Card Bank Risk Analytics Dashboard

An interactive Streamlit dashboard created from the analysis in `Team_C_Risk_Analytics.ipynb`.

## Features

- Customer risk segmentation
- Default customer analysis
- Missed and late payment analysis
- Analytical risk scoring
- Risk category distribution
- Credit score and debt-to-income analysis
- Occupation and age-group risk analysis
- Fraud flag analysis
- High-risk customer monitoring
- Correlation analysis
- Interactive filters
- CSV export for high-risk customers
- Excel and CSV dataset upload support

> **Note:** The Risk Score is for analytical segmentation and dashboard purposes. It is not a bank underwriting, lending, or production credit decision score.

## Project Structure

```text
credit-card-risk-dashboard/
│
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
│
└── data/
    └── Credir_Card_Bank.xlsx   # Optional local dataset
```

## Required Dataset Columns

The dashboard expects these columns:

- `Customer_ID`
- `Age`
- `Occupation`
- `Annual_Income`
- `Credit_Score`
- `Missed_Payments`
- `Late_Payment_Count`
- `Number_of_Defaults`
- `Debt_To_Income_Ratio`
- `Credit_Utilization`
- `Fraud_Flag`

Optional columns used in the high-risk table:

- `Gender`
- `Employment_Type`

## Installation

Clone or download the project and install dependencies:

```bash
pip install -r requirements.txt
```

Run the application:

```bash
streamlit run app.py
```

## Dataset Options

### Option 1: Upload
Run the app and upload your `.xlsx`, `.xls`, or `.csv` dataset from the sidebar.

### Option 2: Local Dataset
Create a `data` folder and place the dataset here:

```text
data/Credir_Card_Bank.xlsx
```

Then run:

```bash
streamlit run app.py
```

## Deploy on Streamlit Community Cloud

1. Upload all project files to GitHub.
2. Open Streamlit Community Cloud.
3. Select your GitHub repository.
4. Set the main file path to:

```text
app.py
```

5. Deploy.

## Main Risk Score Logic

The dashboard uses the same analytical scoring logic from the notebook:

- Default history: 40 points
- Missed payments >= 4: 20 points
- Late payments >= 6: 15 points
- Credit score < 650: 15 points
- Debt-to-income ratio >= 0.50: 5 points
- Credit utilization >= 80: 5 points

Risk categories:

| Score | Category |
|---|---|
| 0–19 | Low Risk |
| 20–39 | Moderate Risk |
| 40–59 | High Risk |
| 60+ | Very High Risk |

## Tech Stack

- Python
- Streamlit
- Pandas
- NumPy
- Plotly
- OpenPyXL
