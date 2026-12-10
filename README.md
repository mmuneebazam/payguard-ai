# PayGuard AI — Smart Invoice Risk Detection for Odoo 19

PayGuard AI is an Odoo 19 add-on that helps accounting teams review vendor bills before payment. It checks duplicate patterns and unusual invoice characteristics, then presents an explainable risk score.

## Features
- Exact vendor + invoice-reference duplicate detection.
- Same-vendor, same-total bills dated within seven days.
- Missing supplier invoice-reference alerts.
- High-value and round-number indicators.
- A capped 0–100 score with Low / Medium / High levels.
- Human-readable findings on the vendor bill.

## Safety
PayGuard AI is advisory. It does **not** post, pay, cancel, or reject invoices. Accounting users retain control of every financial decision.

## Installation
1. Copy the `payguard_ai` folder into an Odoo custom addons directory.
2. Restart Odoo and update the Apps list.
3. Install **PayGuard AI - Invoice Risk Detection**.

Example Windows command (adjust paths and database as needed):

```powershell
D:\odoo19\.venv\Scripts\python.exe D:\odoo19\odoo\odoo-bin -c D:\odoo19\odoo.conf -u payguard_ai --stop-after-init
```

## Usage
Open **Accounting → Vendors → Bills**, open a vendor bill, click **Analyze Risk**, and review the score and findings. The analysis is user-triggered.

## Default rules
| Signal | Points |
|---|---:|
| Same vendor and exact invoice reference | 65 |
| Same vendor and same total within 7 days | 35 |
| Missing supplier reference | 15 |
| Total at or above 100,000 company currency units | 15 |
| Exact multiple of 1,000 | 5 |

Scores are capped at 100. These are starter heuristics, not proof of fraud. The amount threshold is a code constant and must be reviewed for the company's currency and policy.

## Development
Run the included Odoo TransactionCase tests on a disposable development database with `--test-enable`. Static checks do not replace Odoo runtime testing.

## MVP limitations
No OCR/document-content matching, bank-statement reconciliation, external fraud feeds, or per-company threshold configuration. The rules can produce false positives and require accountant review.
