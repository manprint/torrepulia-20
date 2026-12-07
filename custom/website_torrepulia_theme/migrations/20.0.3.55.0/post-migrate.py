from odoo import api, SUPERUSER_ID


def migrate(cr, version):
    env = api.Environment(cr, SUPERUSER_ID, {})
    # Orci d'Autore: the page comes from data/pages.xml (provisioning); here the shop category,
    # the unpublished products, the menu entry after Shop and the Christmas dates, once each.
    env['website']._torrepulia_install_orci()
