import pandas as pd


# ---------- Settings ----------

folder = r'C:\Users\oybek\Downloads\IDX\csv'   # folder with the CSV files

# Core columns are kept even if many values are missing (the handbook says to do this)
core_columns = ['ClosePrice', 'CloseDate', 'PurchaseContractDate', 'ContractStatusChangeDate',
                'ListingContractDate', 'ListPrice', 'LivingArea', 'Latitude', 'Longitude']


# ---------- Load the data ----------

# Sold Residential data with the mortgage rate (Week 3)
sold = pd.read_csv(folder + r'\sold_with_rates.csv', low_memory=False)
rows_start = len(sold)
print("Rows loaded:", rows_start)   # should be 414,054

# Check for repeated column names (they show up as .1)
print("Duplicate (.1) columns in sold:", [c for c in sold.columns if c.endswith('.1')])   # should be []


# ---------- Convert date columns ----------

date_columns = ['CloseDate', 'PurchaseContractDate', 'ListingContractDate', 'ContractStatusChangeDate']

for col in date_columns:
    sold[col] = pd.to_datetime(sold[col], errors='coerce')

print("\nData types after conversion:\n", sold[date_columns].dtypes)
print("\nMissing dates after conversion:\n", sold[date_columns].isnull().sum())


# ---------- Drop columns that are more than 90% missing ----------

missing_percent = sold.isnull().mean() * 100
drop_columns = missing_percent[missing_percent > 90].index.tolist()
drop_columns = [c for c in drop_columns if c not in core_columns]

print("\nColumns to drop (more than 90% missing):", len(drop_columns))
print(drop_columns)

sold = sold.drop(columns=drop_columns)


# ---------- Convert numeric columns ----------

numeric_columns = ['ClosePrice', 'ListPrice', 'OriginalListPrice', 'LivingArea', 'LotSizeAcres',
                   'BedroomsTotal', 'BathroomsTotalInteger', 'DaysOnMarket', 'YearBuilt']

for col in numeric_columns:
    sold[col] = pd.to_numeric(sold[col], errors='coerce')

print("\nData types after numeric conversion:\n", sold[numeric_columns].dtypes)


# ---------- Invalid numeric values ----------

# Count each problem first
print("\nClosePrice <= 0:", (sold['ClosePrice'] <= 0).sum())
print("LivingArea <= 0:", (sold['LivingArea'] <= 0).sum())
print("DaysOnMarket < 0:", (sold['DaysOnMarket'] < 0).sum())
print("BedroomsTotal < 0:", (sold['BedroomsTotal'] < 0).sum())
print("BathroomsTotalInteger < 0:", (sold['BathroomsTotalInteger'] < 0).sum())

# These values cannot be real, so the rows are removed
invalid_rows = ((sold['ClosePrice'] <= 0) | (sold['LivingArea'] <= 0) | (sold['DaysOnMarket'] < 0) |
                (sold['BedroomsTotal'] < 0) | (sold['BathroomsTotalInteger'] < 0))
print("\nInvalid rows to remove:", invalid_rows.sum())

sold = sold[~invalid_rows].copy()
print("Rows remaining after removing invalid values:", len(sold))


# ---------- Date order flags (flagged only, not removed) ----------

# If a date is missing, the comparison is False, so the row is not flagged
sold['listing_after_close_flag'] = sold['ListingContractDate'] > sold['CloseDate']
sold['purchase_after_close_flag'] = sold['PurchaseContractDate'] > sold['CloseDate']

# True if any date is out of order (listing -> purchase -> close)
sold['negative_timeline_flag'] = ((sold['ListingContractDate'] > sold['PurchaseContractDate']) |
                                  (sold['PurchaseContractDate'] > sold['CloseDate']) |
                                  (sold['ListingContractDate'] > sold['CloseDate']))

print("\nListing after close:", sold['listing_after_close_flag'].sum())
print("Purchase after close:", sold['purchase_after_close_flag'].sum())
print("Negative timeline:", sold['negative_timeline_flag'].sum())


# ---------- Geographic flags (flagged only, not removed) ----------

sold['missing_coordinates_flag'] = sold['Latitude'].isnull() | sold['Longitude'].isnull()
sold['zero_coordinates_flag'] = (sold['Latitude'] == 0) | (sold['Longitude'] == 0)
sold['positive_longitude_flag'] = sold['Longitude'] > 0   # longitude should be negative in California

# Out of state flag: the state is not CA OR the coordinates are outside the California box
has_coordinates = ~sold['missing_coordinates_flag']
state_not_ca = sold['StateOrProvince'] != 'CA'
state_missing = sold['StateOrProvince'].isnull()
outside_california = has_coordinates & ((sold['Longitude'] > -114.1312) | (sold['Longitude'] < -124.4096) |
                                        (sold['Latitude'] < 32.5343) | (sold['Latitude'] > 42.0095))
sold['out_of_state_flag'] = outside_california | state_not_ca

print("\nGeographic validation counts:")
print("Missing coordinates:", sold['missing_coordinates_flag'].sum())
print("Zero coordinates:", sold['zero_coordinates_flag'].sum())
print("Positive longitude:", sold['positive_longitude_flag'].sum())
print("Out of state:", sold['out_of_state_flag'].sum())

print("\nOut of state breakdown:")
print("State is not CA:", state_not_ca.sum())
print("  - state is missing:", state_missing.sum())
print("  - state is another value:", (state_not_ca & ~state_missing).sum())
print("Coordinates outside the California box:", outside_california.sum())
print("In both groups:", (state_not_ca & outside_california).sum())

print("\nTop state values:\n", sold['StateOrProvince'].value_counts(dropna=False).head())


# ---------- Save ----------

print("\nRows: start =", rows_start, "| final =", len(sold))

sold.to_csv(folder + r'\sold_cleaned_with_rates.csv', index=False)


# ---------- Summary of Week 4 ----------

# Method
# - Loaded the sold Residential data with the mortgage rate (Week 3).
# - Converted the four date columns to datetime and the numeric columns to numbers.
# - Dropped columns that were more than 90% missing (core columns are always kept).
# - Removed rows with invalid values. Date and coordinate problems were only flagged, not removed.
# - Checked sold for repeated column names (.1). None found.

# Row counts
# - Started with 414,054 rows.
# - Removed 199 rows with invalid values, so 413,855 rows are left.
#   (1 row had ClosePrice <= 0, 150 rows had LivingArea <= 0, 48 rows had DaysOnMarket < 0)
# - No row had a negative number of bedrooms or bathrooms.

# Columns
# - Dropped 15 columns that were more than 90% empty (the same ones found in Week 2).

# Missing dates
# - PurchaseContractDate: 194 missing
# - ListingContractDate: 1 missing
# - ContractStatusChangeDate: 594 missing
# - CloseDate: none missing

# Date order checks (flagged only, not deleted)
# - listing_after_close_flag: 61 rows
# - purchase_after_close_flag: 239 rows
# - negative_timeline_flag: 506 rows
#   This flag is True when the dates are in the wrong order (listing -> purchase -> close).
#   If a date is missing, the row is not flagged.

# Coordinate checks (flagged only, not deleted)
# - Missing latitude or longitude: 4,102 rows
# - Latitude or longitude equal to 0: 27 rows
# - Positive longitude: 31 rows
# - Out of state or outside the California area: 104 rows
#   - 29 rows have a state that is not CA (none have a missing state)
#   - 93 rows have coordinates outside the California box
#   - 18 rows are in both groups, so 11 + 75 + 18 = 104
