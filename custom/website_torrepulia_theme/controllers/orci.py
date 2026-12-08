from odoo import http
from odoo.http import request

from odoo.addons.website_torrepulia_theme.models.orci import DEDICATION_FIELD


class TorrepuliaOrci(http.Controller):
    @http.route('/torrepulia/orci', type='jsonrpc', auth='public', website=True)
    def orci(self):
        """The collection for logged-in users (visitors get it in the page, models/orci.py)."""
        website = request.env.website
        if not website.torrepulia_theme_enabled:
            return {'html': ''}
        return {'html': str(website._torrepulia_orci_html())}

    @http.route('/orci-d-autore/dedica', type='http', auth='public', website=True, sitemap=False)
    def orci_dedication(self):
        """One click from the home or the page to the dedication field: the product's address differs per database."""
        website = request.env.website
        jar = website._torrepulia_orci_products().filtered(lambda p: p._torrepulia_has_dedication())[:1]
        return request.redirect(jar.website_url + DEDICATION_FIELD if jar else '/orci-d-autore#dedica', code=302)
