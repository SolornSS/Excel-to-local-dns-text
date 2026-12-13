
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

    return processed_data


def generate_hosts_file(
    processed_data: ProcessedData,
    output_file: str
) -> None:

    output_lines = []

    seen_hostnames = set()
    seen_ips = set()

    for vlan, devices in processed_data.items():

        output_lines.append(f"# {vlan}")

        sorted_devices = sorted(
            devices.items(),
            key=lambda item: (
                ipaddress.ip_address(item[0]).version,
                int(ipaddress.ip_address(item[0]))
            )
        )

        for ip, hostname in sorted_devices:

            if hostname in seen_hostnames:
                logging.warning(
                    "Duplicate hostname skipped: %s",
                    hostname
                )
                continue

            if ip in seen_ips:
                logging.warning(
                    "Duplicate IP skipped: %s",
                    ip
                )
                continue

            seen_hostnames.add(hostname)
            seen_ips.add(ip)

            # Windows HOSTS format: IP TAB Hostname
            output_lines.append(f"{ip}\t{hostname}")

        output_lines.append("")

    Path(output_file).write_text(
        "\n".join(output_lines) + "\n",
        encoding="ascii",
        newline="\r\n"
    )

    logging.info("HOSTS file generated: %s", output_file)


def main():

    input_file = "network_data.xlsx"
    output_file = "hosts_output.txt"

    data = open_excel_process(input_file)

    total_devices = sum(
        len(devices)
        for devices in data.values()
    )

    logging.info("VLANs processed: %d", len(data))
    logging.info("Devices processed: %d", total_devices)

    generate_hosts_file(data, output_file)


if __name__ == "__main__":
    main()
