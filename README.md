# Intelligent Document Processing (IDP)

A lightweight Python-based solution for extracting structured data from documents using Azure Document Intelligence.

## Overview

This repository contains scripts that process documents (PDFs) such as invoices and bank statements, and convert them into structured outputs like CSV and JSON.

The solution is designed for:

* Rapid prototyping of document extraction pipelines
* Integration with automation platforms (e.g., Nintex RPA, workflows)
* Simple, local execution without complex infrastructure

## Features

* 📄 Supports PDF document input
* 🤖 Uses Azure Document Intelligence prebuilt models
* 📊 Outputs structured data in CSV and JSON formats
* 🔧 Easily extensible for additional document types
* ⚡ Minimal setup and fast execution

## Supported Document Types

### Invoices

Uses the `prebuilt-invoice` model to extract:

* Vendor Name
* Invoice Number
* Invoice Date
* Subtotals, Tax, Total
* Line Items (description, quantity, price)

### Bank Statements

Uses the `prebuilt-bankStatement.us` model to extract:

* Account Name
* Account Number
* Statement Date Range
* Beginning and Ending Balances
* Transactions:

  * Date
  * Description
  * Debit / Credit amounts

> Note: Some fields (e.g., transaction running balance) may not be available depending on the model output.

## Project Structure

```
C:\DEV\IDP
│
├── Input\          # Source documents (PDFs)
├── Output\         # Generated CSV / JSON files
├── *.py            # Processing scripts
└── README.md
```

## Requirements

* Python 3.10+
* Azure Document Intelligence resource

Install dependencies:

```
pip install azure-ai-documentintelligence
```

## Configuration

Update the following in each script:

```
endpoint = "https://YOUR-ENDPOINT.cognitiveservices.azure.com/"
key = "YOUR_API_KEY"
```

## Usage

Run a script by passing a PDF file name:

```
python script-name.py sample.pdf
```

Output will be generated in the `Output` folder.

## Use Cases

* Document digitization and data extraction
* Financial data processing (invoices, statements)
* Automation workflows (RPA, BPM, integrations)
* Proof-of-concept implementations for IDP solutions

## Future Enhancements

* Custom model support
* OCR fallback handling
* API wrapper for service-based execution
* Integration with storage (SharePoint, Blob, S3)

---

## License

This project is provided as-is for development and prototyping purposes.
