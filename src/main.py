import logging

from openexcelfile import open_excel_process
from generatehostsfile import generate_hosts_file
from setuplogging import setup_logging

INPUT_FILE = "./BootDev_Test_Excel.xlsx"
OUTPUT_FILE = "./host_output.txt"

def main():
    #Set up logging
    setup_logging()

    #Begin logging
    logging.info("=========================================")
    logging.info("Program started successfully.")

    #Open the excel file and return the data here
    data = open_excel_process(INPUT_FILE)

    #Gather data for logger
    total_devices = sum(
        len(devices)
        for devices in data.values()
    )

    logging.info("VLANs processed: %d", len(data))
    logging.info("Devices processed: %d", total_devices)

    #Generate WinDNS text file
    generate_hosts_file(data, OUTPUT_FILE)

main()