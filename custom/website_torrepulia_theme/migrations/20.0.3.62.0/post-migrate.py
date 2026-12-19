from odoo import api, SUPERUSER_ID

from odoo.addons.website_torrepulia_theme.models.guides import POLYPHENOLS_GUIDE, create_guide


def migrate(cr, version):
    # Fifth guide, the polyphenols: created unpublished, for the owner to read and publish.
    create_guide(api.Environment(cr, SUPERUSER_ID, {}), POLYPHENOLS_GUIDE)
