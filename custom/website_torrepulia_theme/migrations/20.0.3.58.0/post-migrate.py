from odoo import api, SUPERUSER_ID

from odoo.addons.website_torrepulia_theme.models.orci import link_dedication, refresh_orci_details


def migrate(cr, version):
    env = api.Environment(cr, SUPERUSER_ID, {})
    # "Scrivi una dedica" / "Crea il tuo orcio": straight to the dedication jar's text field.
    link_dedication(env)
    # The reindeer named as one ("Renna sognante"), the turquoise heart photographed again,
    # the artist without "amica della nostra famiglia" (she gets her own chapter later).
    env['website']._torrepulia_install_orci()
    refresh_orci_details(env)
