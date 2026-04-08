from azure.ai.formrecognizer import DocumentAnalysisClient
from azure.core.credentials import AzureKeyCredential
import sys
import os
import json

endpoint = "https://YOUR-ENDPOINT.cognitiveservices.azure.com/"
key = "YOUR_API_KEY"

client = DocumentAnalysisClient(endpoint, AzureKeyCredential(key))

invoice_file = None
for arg in sys.argv:
    if arg != "," and arg.lower().endswith(".pdf"):
        invoice_file = arg

input_path = os.path.join("C:\\WorkSpace\\IDP\\Input", invoice_file)
output_path = os.path.join("C:\\WorkSpace\\IDP\\Output", invoice_file + ".json")

with open(input_path, "rb") as fd:
    receipt = fd.read()

poller = client.begin_analyze_document("prebuilt-invoice", receipt)
result = poller.result()

json_output = []

for invoice in result.documents:

    items = []
    line_items = invoice.fields.get("Items")

    if line_items:
        for item in line_items.value:

            items.append({
                "Description": item.value.get("Description").value if item.value.get("Description") else "",
                "UnitPrice": item.value.get("UnitPrice").value if item.value.get("UnitPrice") else "",
                "Quantity": item.value.get("Quantity").value if item.value.get("Quantity") else "",
                "Total": item.value.get("Amount").value if item.value.get("Amount") else ""
            })

    json_output.append({
        "VendorName": invoice.fields.get("VendorName").value if invoice.fields.get("VendorName") else "",
        "InvoiceNumber": invoice.fields.get("InvoiceId").value if invoice.fields.get("InvoiceId") else "",
        "InvoiceDate": str(invoice.fields.get("InvoiceDate").value) if invoice.fields.get("InvoiceDate") else "",
        "SubTotal": invoice.fields.get("SubTotal").value if invoice.fields.get("SubTotal") else "",
        "TotalTax": invoice.fields.get("TotalTax").value if invoice.fields.get("TotalTax") else "",
        "InvoiceTotal": invoice.fields.get("InvoiceTotal").value if invoice.fields.get("InvoiceTotal") else "",
        "LineItems": items
    })

with open(output_path, "w", encoding="utf-8") as f:
    json.dump(json_output, f, indent=4)