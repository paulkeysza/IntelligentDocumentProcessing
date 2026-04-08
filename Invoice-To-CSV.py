from azure.ai.formrecognizer import DocumentAnalysisClient
from azure.core.credentials import AzureKeyCredential
import sys
import os
import csv

endpoint = "https://YOUR-ENDPOINT.cognitiveservices.azure.com/"
key = "YOUR_API_KEY"

client = DocumentAnalysisClient(endpoint, AzureKeyCredential(key))

invoice_file = None
for arg in sys.argv:
    if arg != "," and arg.lower().endswith(".pdf"):
        invoice_file = arg

input_path = os.path.join("C:\\WorkSpace\\IDP\\Input", invoice_file)
output_path = os.path.join("C:\\WorkSpace\\IDP\\Output", invoice_file + ".csv")

with open(input_path, "rb") as fd:
    receipt = fd.read()

poller = client.begin_analyze_document("prebuilt-invoice", receipt)
result = poller.result()

with open(output_path, "w", newline="", encoding="utf-8") as csvfile:

    writer = csv.writer(csvfile)

    writer.writerow([
        "Vendor Name",
        "Invoice Number",
        "Invoice Date",
        "Invoice SubTotal",
        "Invoice Total Tax",
        "Invoice Total",
        "LineItem Description",
        "LineItem Unit Price",
        "LineItem Quantity",
        "LineItem Total"
    ])

    for invoice in result.documents:

        vendor = invoice.fields.get("VendorName")
        invoice_id = invoice.fields.get("InvoiceId")
        invoice_date = invoice.fields.get("InvoiceDate")
        subtotal = invoice.fields.get("SubTotal")
        total_tax = invoice.fields.get("TotalTax")
        total = invoice.fields.get("InvoiceTotal")

        items = invoice.fields.get("Items")

        if items:
            for item in items.value:

                desc = item.value.get("Description")
                qty = item.value.get("Quantity")
                price = item.value.get("UnitPrice")
                amount = item.value.get("Amount")

                writer.writerow([
                    vendor.value if vendor else "",
                    invoice_id.value if invoice_id else "",
                    invoice_date.value if invoice_date else "",
                    subtotal.value if subtotal else "",
                    total_tax.value if total_tax else "",
                    total.value if total else "",
                    desc.value if desc else "",
                    price.value if price else "",
                    qty.value if qty else "",
                    amount.value if amount else ""
                ])