from openexcelfile import open_excel_pandas, open_excel_process


src_excel = "./BootDev_Test_Excel.xlsx"

def main():
    open_excel_pandas(src_excel)
    print("========")
    open_excel_process(src_excel)

main()