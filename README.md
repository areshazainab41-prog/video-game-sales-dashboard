# Video Game Sales and Industry Analysis

Student: Aresha Zainab (SAP ID 70180924)
Course: Exploratory Data Analysis. Instructor: Ali Hassan Sherazi

## How to install and run
1. Install Python 3.10 or newer.
2. `pip install -r requirements.txt`
3. `streamlit run app.py`

## Dataset
- Name: Video Game Sales (`vgchartz-2024.csv`), 64,016 rows and 14 columns
- Authors: orpyugver and revguypro (2025), *Video Game Sales*, Version 1, Mendeley Data
- Source: https://doi.org/10.17632/bh3dkzy74y.1
- License: CC BY 4.0 (as stated on the dataset page)
- Changes made: cleaned and filtered as described below

## Data cleaning
- Checked for exact duplicate rows (none found).
- Dropped the image path and last update columns.
- Converted the release date to a date and added a release year column.
- Removed extra spaces and labelled a missing developer as "Unknown".
- Left missing sales, scores and dates empty instead of inventing values.

## Limitations
Only 18,922 rows have total sales and 6,678 have a critic score.
Sales data after 2018 is very incomplete.
Some well-known games (for example many Nintendo titles) have no sales figure.

## Main insights
1. Sports is the best-selling genre (18% of recorded sales), and Activision is the top publisher.
2. North America has the highest recorded sales, and they peaked around 2008.
3. Games with higher critic scores tend to sell more, but the relationship is weak (correlation 0.28).