import typing

from odoo import fields, models

if typing.TYPE_CHECKING:
    from odoo.addons.base.models.ir_ui_view import Base

    from estate.models.property import Property as BaseProperty

else:
    BaseProperty = models.Model


class Property(BaseProperty):
    _inherit = 'estate.property'

    invoice_id = fields.Many2one(
        'account.move',
        'Invoice',
        readonly=True,
        copy=False,
    )
    invoice_amount_total = fields.Monetary(related='invoice_id.amount_total')

    def action_sold(self) -> bool:
        ret = super().action_sold()

        invoices = self.env['account.move'].create([
            {
                'move_type': 'out_invoice',
                'currency_id': record.currency_id.id,
                'partner_id': record.buyer_id.id,
                'invoice_line_ids': [
                    fields.Command.create(invoice_line_value)
                    for invoice_line_value in record._make_invoice_lines()
                ],
            }
            for record in self
        ])

        for record, invoice in zip(self, invoices, strict=True):
            record.invoice_id = invoice

        return ret

    def action_view_invoice(self) -> typing.Any:
        view = typing.cast('Base', self.invoice_id)
        return view._get_records_action()

    def _make_invoice_lines(self) -> list[dict[str, typing.Any]]:
        # XXX: Those could be module-level settings
        commission_percentage = 6
        administrative_fees = 100

        currency = self.currency_id

        return [
            {
                'name': self.env._(
                    'Commission (%(percentage)s%% of sale price)',
                    percentage=commission_percentage,
                ),
                'price_unit': currency.round(
                    commission_percentage / 100 * self.selling_price
                ),
                'quantity': 1,
            },
            {
                'name': self.env._(
                    'Administrative fees (%(amount)s)',
                    amount=currency.format(administrative_fees),
                ),
                'price_unit': administrative_fees,
                'quantity': 1,
            },
        ]
