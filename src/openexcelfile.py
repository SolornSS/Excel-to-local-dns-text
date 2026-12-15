import openpyxl
import ipaddress
import logging
import re
from pathlib import Path
from typing import Dict, Optional


ProcessedData = Dict[str, Dict[str, str]]

COL_IP = 1
COL_HOST = 2

logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s: %(message)s"
)


def open_excel_process(src_excel: str) -> ProcessedData:

    processed_data: ProcessedData = {}
    current_vlan: Optional[str] = None

    workbook = openpyxl.load_workbook(
        src_excel,
        read_only=True,
        data_only=True
    )

    try:
        sheet = workbook.active

        for row_index, row in enumerate(
            sheet.iter_rows(
                min_row=1,
                min_col=COL_IP,
                max_col=COL_HOST,
                values_only=True
            ),
            start=1
        ):

            ref_cell, host_cell = row

            if ref_cell is None:
                continue

            ref_value = str(ref_cell).strip()

            if not ref_value:
                continue

            # Identify VLAN headers
            if ref_value.upper().startswith("VLAN"):
                current_vlan = ref_value
                processed_data.setdefault(current_vlan, {})
                continue

            if current_vlan is None:
                logging.warning(
                    "Row %d skipped: No VLAN defined",
                    row_index
                )
                continue

            # Validate IP address
            try:
                ipaddress.ip_address(ref_value)
            except ValueError:
                logging.warning(
                    "Row %d skipped: Invalid IP %s",
                    row_index,
                    ref_value
                )
                continue

            # Validate hostname
            hostname = (
                str(host_cell).strip().lower()
                if host_cell is not None
                else ""
            )

            if not hostname or not re.fullmatch(
                r"[a-z0-9](?:[a-z0-9-]*[a-z0-9])?",
                hostname
            ):
                logging.warning(
                    "Row %d skipped: Invalid hostname",
                    row_index
                )
                continue

            # Detect duplicate IP
            if ref_value in processed_data[current_vlan]:
                logging.warning(
                    "Duplicate IP %s in %s",
                    ref_value,
                    current_vlan
                )

            processed_data[current_vlan][ref_value] = hostname

    finally:
        workbook.close()

    print(processed_data)
    #return processed_data