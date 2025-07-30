import gspread
import pandas as pd
from oauth2client.service_account import ServiceAccountCredentials

# Authenticate
scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
creds = ServiceAccountCredentials.from_json_keyfile_name("robust-caldron-463517-v1-dcc2f83fd236.json", scope)
client = gspread.authorize(creds)

# Open Google Sheet and worksheet
sheet = client.open_by_url("https://docs.google.com/spreadsheets/d/1qjYij1lCZZ05HyucLHuMx7Sl1Zp1jO1hBAscDRUpMk4/edit")
worksheet = sheet.worksheet("Medallion")
data = worksheet.get_all_records()
df = pd.DataFrame(data)
df.columns = [col.strip() for col in df.columns]

# Clean and rename columns
df = df.rename(columns={
    "Location": "Location",
    "Unit number": "Unit",
    "Subject": "Subject",
    "Details": "Description",
    "Stage": "Stage"
})[["Location", "Unit", "Subject", "Description", "Stage"]]

# Filter for "Pending" initially
df_cleaned = df[df["Stage"].fillna("").str.strip().str.lower() == "pending"].copy()

# Convert units to string to allow padding
df_cleaned["Unit"] = df_cleaned["Unit"].astype(str).str.strip()

# Format units
def format_unit(row):
    location = row["Location"].strip()
    unit_str = row["Unit"].strip()

    # Rule 1: TOWNHOMES → no leading zeros, add BLEEC
    if "TOWNHOMES" in location.upper():
        return f"{location} unit {unit_str.lstrip('0')}BLEEC"

    # Rule 2: Sherbourne or Lisgar → always 5 digits
    elif any(street in location for street in ["Sherbourne", "Lisgar"]):
        return f"{location} unit {unit_str.zfill(5)}"

    # Rule 3: Vena Way, Zappacosta Drive, or others
    else:
        # If 3 digits, pad to 4 digits with one leading zero
        if len(unit_str) == 3:
            return f"{location} unit 0{unit_str}"
        # If 4 digits, use as is
        else:
            return f"{location} unit {unit_str}"

df_cleaned["Full Unit"] = df_cleaned.apply(format_unit, axis=1)

# Load available dropdown units
available_units = pd.read_csv("available_units.csv")
available_units["Unit"] = available_units["Unit"].str.strip()
available_units_set = set(available_units["Unit"])

# Validate against dropdown
df_cleaned["Valid"] = df_cleaned["Full Unit"].isin(available_units_set)
df_cleaned["Validation Note"] = df_cleaned["Valid"].apply(lambda x: "[Yes]" if x else "[No]")

# Filter for "Validation Note" as "[Yes]" and "Stage" as "pending"
df_cleaned = df_cleaned[(df_cleaned["Validation Note"] == "[Yes]") & (df_cleaned["Stage"].fillna("").str.strip().str.lower() == "pending")]

# Drop redundant Location and Unit columns
df_cleaned = df_cleaned.drop(columns=["Location", "Unit"])

# Save cleaned DataFrame to CSV
df_cleaned.to_csv("cleaned.csv", index=False)
print("Cleaned data saved to 'cleaned.csv'")

# Display DataFrame with plain text for console compatibility
print(df_cleaned[["Full Unit", "Validation Note", "Stage"]])