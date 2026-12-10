# Testing checklist

- [ ] Install on a disposable Odoo 19 database.
- [ ] Analyze a vendor bill with a unique reference.
- [ ] Analyze a bill with a missing reference.
- [ ] Create a second bill with the same vendor and reference.
- [ ] Compare same-amount bills inside and outside the seven-day window.
- [ ] Verify score is capped at 100.
- [ ] Confirm customer invoices are excluded.
- [ ] Confirm analysis does not post or pay a bill.
- [ ] Run the included TransactionCase tests.

Example:
```powershell
python odoo-bin -c odoo.conf -d YOUR_TEST_DB -i payguard_ai --test-enable --stop-after-init
```
