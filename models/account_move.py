from datetime import timedelta

from odoo import api, fields, models, _
from odoo.tools import float_compare


class AccountMove(models.Model):
    _inherit = "account.move"

    payguard_risk_score = fields.Integer(
        string="PayGuard Risk Score", readonly=True, copy=False,
        help="Explainable risk score from 0 (low) to 100 (high).",
    )
    payguard_risk_level = fields.Selection(
        [("low", "Low"), ("medium", "Medium"), ("high", "High")],
        string="PayGuard Risk Level", readonly=True, copy=False,
    )
    payguard_risk_reasons = fields.Text(
        string="PayGuard Findings", readonly=True, copy=False,
    )
    payguard_last_analyzed = fields.Datetime(
        string="Last Risk Analysis", readonly=True, copy=False,
    )

    HIGH_AMOUNT_THRESHOLD = 100000.0
    ROUND_AMOUNT_UNIT = 1000.0
    DUPLICATE_DATE_WINDOW_DAYS = 7

    def action_payguard_analyze(self):
        for move in self:
            if move.move_type not in ("in_invoice", "in_refund"):
                continue
            score, reasons = move._payguard_compute_risk()
            level = "high" if score >= 60 else "medium" if score >= 30 else "low"
            move.write({
                "payguard_risk_score": score,
                "payguard_risk_level": level,
                "payguard_risk_reasons": "\n".join(reasons) or _("No risk indicators found."),
                "payguard_last_analyzed": fields.Datetime.now(),
            })
        return True

    def _payguard_compute_risk(self):
        self.ensure_one()
        if self.move_type not in ("in_invoice", "in_refund"):
            return 0, []

        score, reasons = 0, []
        if not self.ref or not self.ref.strip():
            score += 15
            reasons.append(_("Supplier invoice reference is missing (+15)."))

        if self._payguard_find_reference_duplicates():
            score += 65
            reasons.append(_("Another bill from this vendor has the same invoice reference (+65)."))

        if self._payguard_find_amount_date_matches():
            score += 35
            reasons.append(_("A bill from this vendor has the same total within 7 days (+35)."))

        amount = abs(self.amount_total)
        if amount >= self.HIGH_AMOUNT_THRESHOLD:
            score += 15
            reasons.append(_("Invoice total is at or above the high-value threshold (+15)."))

        if amount and float_compare(
            amount % self.ROUND_AMOUNT_UNIT, 0.0, precision_rounding=0.01
        ) == 0:
            score += 5
            reasons.append(_("Invoice total is an exact multiple of 1,000 (+5)."))

        return min(score, 100), reasons

    def _payguard_find_reference_duplicates(self):
        self.ensure_one()
        if not self.partner_id or not self.ref or not self.ref.strip():
            return self.env["account.move"]
        return self.env["account.move"].search([
            ("id", "!=", self.id),
            ("company_id", "=", self.company_id.id),
            ("move_type", "=", self.move_type),
            ("partner_id", "=", self.partner_id.id),
            ("ref", "=", self.ref),
            ("state", "!=", "cancel"),
        ], limit=1)

    def _payguard_find_amount_date_matches(self):
        self.ensure_one()
        if not self.partner_id or not self.invoice_date or not self.amount_total:
            return self.env["account.move"]
        start = self.invoice_date - timedelta(days=self.DUPLICATE_DATE_WINDOW_DAYS)
        end = self.invoice_date + timedelta(days=self.DUPLICATE_DATE_WINDOW_DAYS)
        candidates = self.env["account.move"].search([
            ("id", "!=", self.id),
            ("company_id", "=", self.company_id.id),
            ("move_type", "=", self.move_type),
            ("partner_id", "=", self.partner_id.id),
            ("currency_id", "=", self.currency_id.id),
            ("invoice_date", ">=", start),
            ("invoice_date", "<=", end),
            ("state", "!=", "cancel"),
        ])
        currency = self.currency_id or self.company_currency_id
        return candidates.filtered(
            lambda candidate: float_compare(
                abs(candidate.amount_total), abs(self.amount_total),
                precision_rounding=currency.rounding,
            ) == 0
        )[:1]

    @api.onchange("partner_id", "ref", "invoice_date", "invoice_line_ids")
    def _onchange_payguard_reset_analysis(self):
        for move in self:
            if move.payguard_last_analyzed:
                move.payguard_risk_score = 0
                move.payguard_risk_level = False
                move.payguard_risk_reasons = False
                move.payguard_last_analyzed = False
