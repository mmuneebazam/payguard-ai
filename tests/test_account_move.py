from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestPayGuardRisk(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.vendor = cls.env["res.partner"].create({
            "name": "PayGuard Test Vendor",
            "supplier_rank": 1,
        })
        cls.expense_account = cls.env["account.account"].search([
            ("account_type", "=", "expense"),
            ("company_ids", "in", cls.env.company.id),
        ], limit=1)
        if not cls.expense_account:
            cls.skipTest("No expense account is configured in this test company.")
        cls.bill = cls.env["account.move"].create({
            "move_type": "in_invoice",
            "partner_id": cls.vendor.id,
            "ref": "PG-TEST-001",
            "invoice_date": "2026-01-10",
            "invoice_line_ids": [(0, 0, {
                "name": "Test service",
                "quantity": 1,
                "price_unit": 1250,
                "account_id": cls.expense_account.id,
            })],
        })

    def test_missing_reference_adds_risk(self):
        self.bill.ref = False
        score, reasons = self.bill._payguard_compute_risk()
        self.assertGreaterEqual(score, 15)
        self.assertTrue(any("reference" in reason.lower() for reason in reasons))

    def test_manual_analysis_writes_result(self):
        self.bill.action_payguard_analyze()
        self.assertIn(self.bill.payguard_risk_level, ("low", "medium", "high"))
        self.assertTrue(self.bill.payguard_last_analyzed)

    def test_customer_invoice_is_not_scored(self):
        invoice = self.env["account.move"].new({"move_type": "out_invoice"})
        score, reasons = invoice._payguard_compute_risk()
        self.assertEqual(score, 0)
        self.assertEqual(reasons, [])
