import pandas as pd


# ---------- Settings ----------

folder = r'C:\Users\oybek\Downloads\IDX\csv'   # folder with the CSV files

pd.set_option('display.max_columns', None)   # show all columns
pd.set_option('display.max_rows', None)      # show all rows
pd.set_option('display.width', 200)
pd.set_option('display.float_format', '{:,.2f}'.format)

# ---------- Load the data ----------

# The full sold dataset from Week 1 (all property types)
sold = pd.read_csv(folder + r'\sold_202401-202604.csv', low_memory=False)
print("Rows loaded:", len(sold))   # should be 615,707


# ---------- Property types ----------

print("\nSold property types:\n", sold['PropertyType'].value_counts(dropna=False))
print("\nSold property type share (%):\n",
      (sold['PropertyType'].value_counts(dropna=False, normalize=True) * 100).round(2))


# ---------- Filter to Residential ----------

sold_residential = sold[sold['PropertyType'] == 'Residential'].copy()

print("\nSold: all types =", len(sold), "| Residential =", len(sold_residential))


# ---------- Inspect the structure ----------

print("\nColumns:\n", sold_residential.columns.to_list())
print("\nFirst rows:\n", sold_residential.head())
print("\nRows and columns:", sold_residential.shape)
print("\nData types:\n", sold_residential.dtypes)


# ---------- Missing values ----------

missing_table = pd.DataFrame({
    'Missing Values': sold_residential.isnull().sum(),
    '% Missing': ((sold_residential.isnull().sum() / len(sold_residential)) * 100).round(2)
})
missing_table = missing_table.sort_values(by='Missing Values', ascending=False)
print("\nMissing values table:\n", missing_table)

# Columns with more than 90% missing values
missing_columns = missing_table[missing_table['% Missing'] > 90]
print("\nColumns with more than 90% missing values:", len(missing_columns))
print(missing_columns)


# ---------- Numeric summary ----------

cols = ['ClosePrice', 'LivingArea', 'DaysOnMarket']

numeric_summary = sold_residential[cols].describe(
    percentiles=[0.01, 0.05, 0.25, 0.5, 0.75, 0.95, 0.99]).transpose()
print("\nNumeric summary:\n", numeric_summary)


# ---------- Save ----------

missing_table.to_csv(folder + r'\missing_values_summary.csv', index=True)
numeric_summary.to_csv(folder + r'\numeric_summary.csv', index=True)
sold_residential.to_csv(folder + r'\sold_residential_cleaned.csv', index=False)

print("\nFiles saved.")


# ---------- Summary of Week 2 ----------

# Method
# - Loaded the full sold dataset from Week 1 (615,707 rows, all property types).
# - Checked the property types, then filtered to PropertyType == 'Residential'.
# - Checked the structure, the missing values, and the numeric fields
#   (ClosePrice, LivingArea, DaysOnMarket).

# Property types
# - Residential is 414,054 of 615,707 rows (67.25%).
# - Other types: ResidentialLease 22.89%, Land 3.25%, ManufacturedInPark 2.71%,
#   ResidentialIncome 2.68%, CommercialSale 0.62%, CommercialLease 0.52%, BusinessOpportunity 0.07%.

# Missing values (Residential, 414,054 rows)
# - 15 columns are more than 90% missing:
#   100% missing: TaxYear, FireplacesTotal, TaxAnnualAmount, AboveGradeFinishedArea,
#                 ElementarySchoolDistrict, BusinessType, CoveredSpaces, MiddleOrJuniorSchoolDistrict
#   90-100% missing: WaterfrontYN, BelowGradeFinishedArea, BasementYN, LotSizeDimensions,
#                    BuilderName, BuildingAreaTotal, CoBuyerAgentFirstName
# - These are not core fields. They are dropped in the Week 4-5 cleaning script.
# - The core fields have very few missing values: ClosePrice 2, LivingArea 234, CloseDate none.
#   They are kept.

# Numeric summary
# - ClosePrice: median 823,000, mean 1,193,864 (pulled up by extreme values),
#   min 0, max 989,500,000
# - LivingArea: median 1,642, min 0, max 17,021,321 (not realistic)
# - DaysOnMarket: median 18, min -288 (invalid), max 12,430
# - These invalid and extreme values are handled in Week 4-5 (invalid values) and Week 7 (outliers).

# Percentiles (Residential)
# - ClosePrice: 1% = 202,302 | 25% = 575,000 | 75% = 1,300,000 | 95% = 2,850,000 | 99% = 5,575,000
# - LivingArea: 1% = 604 | 25% = 1,248 | 75% = 2,219 | 95% = 3,559 | 99% = 5,282
# - DaysOnMarket: 1% = 0 | 25% = 8 | 75% = 48 | 95% = 132 | 99% = 231
# - The 99th percentile is far below the max for all three, so the max values are extreme.

# Notes
# - Columns just under 90% missing are kept: OriginatingSystemName and OriginatingSystemSubName (89.25%).
# - latfilled and lonfilled are 73.88% missing (305,897 rows). Kept.
# - CloseDate, PurchaseContractDate, ListingContractDate and ContractStatusChangeDate are text
#   in the file. They are converted to datetime in Week 4-5.
