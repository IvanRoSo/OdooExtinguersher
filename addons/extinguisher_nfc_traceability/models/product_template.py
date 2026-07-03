from odoo import fields, models


class ProductTemplate(models.Model):
    _inherit = "product.template"

    is_fire_extinguisher = fields.Boolean(
        string="Is Fire Extinguisher",
        help="Marks this product as an extinguisher to enable NFC traceability.",
    )
