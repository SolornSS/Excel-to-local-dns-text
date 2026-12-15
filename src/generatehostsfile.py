import ipaddress
import logging

from pathlib import Path
from typing import Dict


ProcessedData = Dict[str, Dict[str, str]]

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
