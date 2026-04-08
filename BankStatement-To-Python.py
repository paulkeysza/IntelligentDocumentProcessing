from azure.ai.documentintelligence import DocumentIntelligenceClient
from azure.core.credentials import AzureKeyCredential
import sys
import os
import json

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
    output_path = os.path.join(OUTPUT_FOLDER, statement_file + ".json")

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

    json_output = []

    for doc in result.documents:
        fields = doc.fields or {}

        document_obj = {
            "AccountName": safe_str(fields.get("AccountHolderName")),
            "StatementStartDate": safe_str(fields.get("StatementStartDate")),
            "StatementEndDate": safe_str(fields.get("StatementEndDate")),
            "Accounts": []
        }

        accounts = fields.get("Accounts")
        if accounts and getattr(accounts, "value", None):
            for account in accounts.value:
                account_obj = account.value if hasattr(account, "value") else {}

                account_number = safe_str(account_obj.get("AccountNumber"))
                beginning_balance = safe_str(account_obj.get("BeginningBalance"))
                ending_balance = safe_str(account_obj.get("EndingBalance"))

                account_json = {
                    "AccountNumber": account_number,
                    "AccountType": safe_str(account_obj.get("AccountType")),
                    "StatementBeginningBalance": beginning_balance,
                    "StatementEndingBalance": ending_balance,
                    # Not an official model field; mapped to EndingBalance
                    "StatementBalance": ending_balance,
                    "Transactions": []
                }

                transactions = account_obj.get("Transactions")
                if transactions and getattr(transactions, "value", None):
                    for txn in transactions.value:
                        txn_obj = txn.value if hasattr(txn, "value") else {}

                        account_json["Transactions"].append({
                            "TransactionDate": safe_str(txn_obj.get("Date")),
                            "TransactionDescription": safe_str(txn_obj.get("Description")),
                            "TransactionDebit": safe_str(txn_obj.get("WithdrawalAmount")),
                            "TransactionCredit": safe_str(txn_obj.get("DepositAmount")),
                            # Not returned by official schema
                            "TransactionBalance": ""
                        })

                json_output.append({
                    "AccountName": document_obj["AccountName"],
                    "StatementStartDate": document_obj["StatementStartDate"],
                    "StatementEndDate": document_obj["StatementEndDate"],
                    "Account": account_json
                })
        else:
            json_output.append(document_obj)

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(json_output, f, indent=4, ensure_ascii=False)

    print(f"JSON output created: {output_path}")

if __name__ == "__main__":
    main()