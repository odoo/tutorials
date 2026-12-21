from odoo import models, Command


class EstateProperty(models.Model):
    _inherit = ["estate.property"]
    _name = "estate.property"
    _description = "Inheritance of the estate property model for the estate.account module"

    def sell_property(self):
        sales = super().sell_property()
        for record in self:
            journal_entry = record.env["account.journal"].search([("type", "=", "sale")], limit=1)
            price = record.selling_price * 0.06
            first_line = {'name': record.name, 'quantity': 1, 'price_unit': price}
            second_line = {'name': "Administrative fees", 'quantity': 1, 'price_unit': 100}
            move_vals_list = {'journal_id': journal_entry.id, 'partner_id': record.buyer_id.id, 'move_type': 'out_invoice', 'invoice_line_ids': [Command.create(first_line), Command.create(second_line)]}
            record.env["account.move"].create(move_vals_list)
        return sales
