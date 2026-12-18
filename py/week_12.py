import pandas as pd


# ---------- Settings ----------

folder = r'C:\Users\oybek\Downloads\IDX\csv'   # folder with the CSV files

AREA = 'Orange'   # same county as Week 11


# ---------- Sold data for the area ----------

sold = pd.read_csv(folder + r'\sold_flagged.csv', low_memory=False)

# Same rows as the dashboards: outliers removed, one county
sold = sold[(sold['any_outlier_flag'] == False) & (sold['CountyOrParish'] == AREA)].copy()

# Same upper/lower case fix as the Tableau fields (UPPER(TRIM(...)))
sold['Office'] = sold['ListOfficeName'].str.upper().str.strip()
sold['Agent'] = sold['ListAgentFullName'].str.upper().str.strip()

print("Sales in", AREA, ":", len(sold))


# ---------- Competitive landscape: top offices and agents ----------

def top_five(column):
    """Total volume and number of sales for the top 5, sorted by volume."""
    return sold.groupby(column)['ClosePrice'].agg(['sum', 'count']).sort_values('sum', ascending=False).head(5)


top_offices_volume = top_five('Office')
top_offices_units = sold['Office'].value_counts().head(5)
top_agents = top_five('Agent')

print("\nTop offices by volume:\n", top_offices_volume)
print("\nTop offices by units:\n", top_offices_units)
print("\nTop agents by volume:\n", top_agents)


# ---------- Summary of Week 12 ----------

# Method
# - Ranked the offices and agents in Orange County for the competitive landscape part of the report.
# - Used the same rows as the dashboards (outliers removed, names set to upper case).

# Top offices
# - By units: First Team Real Estate (3,147), Coldwell Banker Realty (2,896), Compass (1,835)
# - By volume: Coldwell Banker Realty (about $3.98B), First Team (about $3.95B), Compass (about $2.91B)

# Top agents
# - Cesi Pagano: 375 sales, about $505M
# - Lily Campbell: 239 sales, about $327M
# - John Katnik: 172 sales, about $255M

# Key takeaways in the report
# - Prices are up about 19% since Jan 2024, and sales are strongest in summer.
# - Price per sqft grew slower (+11%) than the price (+19%).
# - Homes sell at about 98-100% of the list price, less competitive than spring 2024.
# - Listings are growing faster than sales, so buyers have more choice.
# - First Team and Coldwell Banker lead the county, and Cesi Pagano leads all agents by a wide margin.

# Notes
# - Office names are as spelled in the MLS data. Some firms appear under more than one name
#   (for example "COLDWELL BANKER REALTY" and "COLDWELL BANKER WEST"), and I did not merge them.
# - Sales above about $3.5M were removed as outliers, so luxury volume is understated.
# - The final presentation (5 minutes) used the published Tableau dashboards, so it has no code.