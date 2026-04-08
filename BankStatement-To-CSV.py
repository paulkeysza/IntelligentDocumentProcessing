from azure.ai.documentintelligence import DocumentIntelligenceClient
from azure.core.credentials import AzureKeyCredential
import sys
import os
import csv

# --------------------------------------------------
# CONFIG
# --------------------------------------------------
endpoint = "https://YOUR-ENDPOINT.cognitiveservices.azure.com/"
key = "YOUR_API_KEY"

INPUT_FOLDER = r"C:\WorkSpace\IDP\Input"
OUTPUT_FOLDER = r"C:\WorkSpace\IDP\Output"

MODEL_ID = "prebuilt-bankStatement.us"

# --------------------------------------------------
# HELPERS
# --------------------------------------------------
def safe_value(field, default=""):
    if not field:
        return default
    value = getattr(field, "value", None)
    if value is None:
        return default
    return value

def safe_str(field, default=""):
    value = safe_value(field, default)
    return str(value) if value != "" else default

def get_pdf_argument():
    for arg in sys.argv:
        if arg != "," and arg.lower().endswith(".pdf"):
            return arg
    return None

# --------------------------------------------------
# MAIN
# --------------------------------------------------
def main():
    statement_file = get_pdf_argument()

    if not statement_file:
        raise ValueError("No PDF file argument supplied.")

    input_path = os.path.join(INPUT_FOLDER, statement_file)
    output_path = os.path.join(OUTPUT_FOLDER, statement_file + ".csv")

    if not os.path.exists(input_path):
        raise FileNotFoundError(f"Input file not found: {input_path}")

    os.makedirs(OUTPUT_FOLDER, exist_ok=True)

    client = DocumentIntelligenceClient(
        endpoint=endpoint,
        credential=AzureKeyCredential(key)
    )

    with open(input_path, "rb") as fd:
        bank_statement = fd.read()

    poller = client.begin_analyze_document(
        model_id=MODEL_ID,
        body=bank_statement
    )
    result = poller.result()

    with open(output_path, "w", newline="", encoding="utf-8") as csvfile:
        writer = csv.writer(csvfile)

        # Flat transaction-level output
        writer.writerow([
            "AccountName",
            "AccountNumber",
            "StatementStartDate",
            "StatementEndDate",
            "StatementBeginningBalance",
            "StatementEndingBalance",
            "StatementBalance",
            "TransactionDate",
            "TransactionDescription",
            "TransactionDebit",
            "TransactionCredit",
            "TransactionBalance"
        ])

        for doc in result.documents:
            fields = doc.fields or {}

            account_name = safe_str(fields.get("AccountHolderName"))
            statement_start_date = safe_str(fields.get("StatementStartDate"))
            statement_end_date = safe_str(fields.get("StatementEndDate"))

            accounts = fields.get("Accounts")
            if not accounts or not getattr(accounts, "value", None):
                writer.writerow([
                    account_name,
                    "",
                    statement_start_date,
                    statement_end_date,
                    "",
                    "",
                    "",
                    "",
                    "",
                    "",
                    "",
                    ""
                ])
                continue

            for account in accounts.value:
                account_obj = account.value if hasattr(account, "value") else {}
                account_number = safe_str(account_obj.get("AccountNumber"))
                beginning_balance = safe_str(account_obj.get("BeginningBalance"))
                ending_balance = safe_str(account_obj.get("EndingBalance"))

                # StatementBalance is not an official model field.
                # Best practical mapping = EndingBalance.
                statement_balance = ending_balance

                transactions = account_obj.get("Transactions")

                if transactions and getattr(transactions, "value", None):
                    for txn in transactions.value:
                        txn_obj = txn.value if hasattr(txn, "value") else {}

                        transaction_date = safe_str(txn_obj.get("Date"))
                        transaction_description = safe_str(txn_obj.get("Description"))
                        transaction_debit = safe_str(txn_obj.get("WithdrawalAmount"))
                        transaction_credit = safe_str(txn_obj.get("DepositAmount"))

                        # TransactionBalance is not provided by the official schema.
                        transaction_balance = ""

                        writer.writerow([
                            account_name,
                            account_number,
                            statement_start_date,
                            statement_end_date,
                            beginning_balance,
                            ending_balance,
                            statement_balance,
                            transaction_date,
                            transaction_description,
                            transaction_debit,
                            transaction_credit,
                            transaction_balance
                        ])
                else:
                    writer.writerow([
                        account_name,
                        account_number,
                        statement_start_date,
                        statement_end_date,
                        beginning_balance,
                        ending_balance,
                        statement_balance,
                        "",
                        "",
                        "",
                        "",
                        ""
                    ])

    print(f"CSV output created: {output_path}")

if __name__ == "__main__":
    main()