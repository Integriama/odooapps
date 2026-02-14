from odoo import models
from datetime import date


class AccountPayment(models.Model):
    _inherit = "account.payment"

    def action_post(self):
        res = super().action_post()

        for payment in self:
            journal = payment.journal_id

            # Journaux concern�s
            if journal.type not in ('cash', 'bank'):
                continue

            # �viter doublons
            if self.env['account.bank.statement.line'].search([
                ('journal_id', '=', journal.id),
                ('payment_ref', '=', payment.memo),
            ], limit=1):
                continue

            # Sens du montant
            amount = payment.amount
            if payment.partner_type == 'supplier':
                amount = -amount

            self.env['account.bank.statement.line'].create({
                'journal_id': journal.id,
                'date': payment.date or date.today(),
                'amount': amount,
                'partner_id': payment.partner_id.id,

                # ? CE QUE TU VEUX EXACTEMENT
                'payment_ref': payment.memo or '',   # ? MEMO DU PAIEMENT CLIENT

                # Champs techniques / visuels
                'name': payment.name,               # ex: PAY/2026/0276
            })

        return res
