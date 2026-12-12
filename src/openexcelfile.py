import pandas as pd
import openpyxl
from typing import Dict

# Updated type hint to reflect the new structure
# Dict[VLAN_Value, Dict[IP_Value, Hostname_Value]]
ProcessedData = Dict[str, Dict[str, str]]

def open_excel_pandas(src_excel: str) -> None:
    df = pd.read_excel(src_excel)
    print(df)

def open_excel_process(src_excel: str) -> ProcessedData:
    """
    Loads an Excel workbook and converts data into a nested dictionary structure:
    {VLAN: {IP: Hostname}}.

    Assumes data is structured row-by-row, where:
    - Column 1 = IP
    - Column 2 = Hostname
    - Data starts from Row 2.
    """
    try:
        df = openpyxl.load_workbook(src_excel)
        sheet = df.active
    except FileNotFoundError:
        print(f"Error: The file '{src_excel}' was not found.")
        return {}
    except Exception as e:
        print(f"An error occurred while loading the workbook: {e}")
        return {}

    # Define which columns map to which parts of the new structure
    # WARNING: These are assumed to be the first two columns.
    COL_IP = 1
    COL_HOST = 2

    # Initialize the final dictionary structure
    processed_data: ProcessedData = {}

    # Iterate through rows, starting at the second row (index 2)
    for row_index in range(1, sheet.max_row + 1):
        # 1. Extract raw values based on defined column indices
        try:
            # Get the cell value for the current row and target columns
            if sheet.cell(row=row_index, column=1).value == None:
                continue
            elif sheet.cell(row=row_index, column=1).value.startswith("VLAN"):
                vlan_cell = sheet.cell(row=row_index, column=1).value
                #print (sheet.cell(row=row_index, column=1).value)
                continue
            else:
                ref_cell = sheet.cell(row=row_index, column=COL_IP).value
                value_cell = sheet.cell(row=row_index, column=COL_HOST).value
                #print (sheet.cell(row=row_index, column=1).value,sheet.cell(row=row_index, column=2).value)
        except Exception as e:
            print(f"Skipping row {row_index} due to cell reading error: {e}")
            continue
        
        # 2. Clean and validate values
        vlan_key = str(vlan_cell).strip() if vlan_cell else None
        ref_key = str(ref_cell).strip() if ref_cell else None
        data_value = str(value_cell).strip() if value_cell else ""

        # 3. Validation and Building the structure
        # Only process rows where all necessary keys are present
        if not vlan_key or not ref_key:
            print(f"Skipping row {row_index}: Missing VLAN or Reference key.")
            continue

        # Check if the top-level VLAN key exists; if not, initialize it.
        if vlan_key not in processed_data:
            processed_data[vlan_key] = {}

        # Add the new mapping: {IP: Host} to the correct VLAN group
        # Note: If the same {VLAN, IP/Host} pair appears multiple times, 
        # this last one encountered will overwrite the previous one.
        processed_data[vlan_key][ref_key] = data_value

    #print(processed_data)
    return processed_data