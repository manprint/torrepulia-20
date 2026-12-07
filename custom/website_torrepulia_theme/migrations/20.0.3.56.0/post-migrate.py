from odoo import api, SUPERUSER_ID

from odoo.addons.website_torrepulia_theme.models.orci import add_home_band


def migrate(cr, version):
    env = api.Environment(cr, SUPERUSER_ID, {})
    # The Orci d'Autore band in the saved home, once, before "Prima dell'olio, una famiglia".
    add_home_band(env)
