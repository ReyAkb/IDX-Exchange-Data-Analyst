# IDX Exchange Data Analyst Internship

I used Python to clean and analyze California MLS data (CRMLS sold and listing sales, Jan 2024 to Apr 2026). Then I made Tableau dashboards and a market report from the results.

## Tools
Python (pandas, geopandas), Tableau Public

## Data
The data comes from CRMLS (provided through the IDX Exchange program) and is for program use only. No data files or Tableau workbooks are included in this repo, only the code, summaries, and screenshots.

## Python scripts (`py/`)

| Week | Script | What it does |
|---|---|---|
| 1 | `week_1.py` | Combines the monthly sold and listing files, keeps Residential only |
| 2 | `week_2.py` | Checks the structure, missing values, and numeric fields |
| 3 | `week_3.py` | Adds the monthly 30-year mortgage rate from FRED |
| 4 | `week_4.py` | Cleans the sold data (dates, invalid values, date and location flags) |
| 5 | `week_5.py` | Cleans the listing data the same way |
| 6 | `week_6.py` | Adds price ratio, price per sqft, date metrics, and school districts |
| 7 | `week_7.py` | Flags outliers with the IQR method (multiplier 3.0) |
| 8 | `week_8.py` | Prepares slim files for Tableau |
| 11 | `week_11.py` | Orange County report numbers: market overview, pricing, activity, volume |
| 12 | `week_12.py` | Orange County report numbers: top offices and agents, key takeaways |

Each script has a "Summary of Week X" at the bottom with the method, row counts, and notes.

## Tableau dashboards (Weeks 9-10)

**market_analysis** ([Tableau Public link]([https://public.tableau.com/app/profile/oybek.akbarov/viz/market_analysis_17968780478950/MarketAnalysis](https://public.tableau.com/views/market_analysis_17968780478950/MarketAnalysis?:language=en-US&:sid=&:redirect=auth&:display_count=n&:origin=viz_share_link)))
- Market Analysis: monthly median price, days on market, close-to-list ratio, new listings, closed sales (filter by county, city, zip, property type)
- County Comparison (my own design): median price by county, bar chart and map


![Market Analysis](images/Market%20Analysis.png)

![County Comparison](images/County%20Comparison.png)

**competitive_analysis** ([Tableau Public link]([https://public.tableau.com/app/profile/oybek.akbarov/viz/competitive_analysis_17973095442550/BrokerageMarketShare](https://public.tableau.com/views/competitive_analysis_17973095442550/AgentOfficeRankings?:language=en-US&:sid=&:redirect=auth&:display_count=n&:origin=viz_share_link)))
- Agent & Office Rankings: top 100 agents and offices by volume and units
- Zip Heat Maps: median price and homes sold by zip code
- Brokerage Market Share (my own design): treemap and top 5 office trend

![Agent & Office Rankings](images/Agent%20&%20Office%20Rankings.png)

![Brokerage Market Share](images/Brokerage%20Market%20Share.png)

## Orange County Market Intelligence Report (Weeks 11-12)

The 1-page report is in the `report/` folder: [Market Intelligence Report on Orange County.pdf](report/Market%20Intelligence%20Report%20on%20Orange%20County.pdf)

Main findings:
- The median price rose from $1.0M (Jan 2024) to $1.19M (Apr 2026), about 19%.
- Price per square foot grew slower, about 11%.
- Homes sell at about 98-100% of the list price.
- New listings are higher than closed sales, so buyers have more choice.
- First Team Real Estate and Coldwell Banker Realty lead the county.

## Presentation (Weeks 11-12)
I gave a 5-minute live presentation walking through the Tableau dashboards and the Orange County findings.

## Data notes
- Some monthly source files are incomplete (Listing 2024-01, 2024-03, 2026-01 and Sold 2026-01), so those months look low.
- Sales above about $3.5M were removed as outliers, so luxury volume is understated.
- Some offices appear under more than one spelling in the MLS data.
