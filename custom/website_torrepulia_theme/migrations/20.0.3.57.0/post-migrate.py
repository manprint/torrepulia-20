from odoo import api, SUPERUSER_ID

from odoo.addons.website_torrepulia_theme.models.orci import refresh_orci_media


def migrate(cr, version):
    env = api.Environment(cr, SUPERUSER_ID, {})
    # The photos after the kiln: three new jars (two for all year), a photo on every jar,
    # the olive-branch clip and the new stills in the saved page and home.
    env['website']._torrepulia_install_orci()
    refresh_orci_media(env)
