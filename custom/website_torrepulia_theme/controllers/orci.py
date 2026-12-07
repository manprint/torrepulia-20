from odoo import http
from odoo.http import request


class TorrepuliaOrci(http.Controller):
    @http.route('/torrepulia/orci', type='jsonrpc', auth='public', website=True)
    def orci(self):
        """The collection for logged-in users (visitors get it in the page, models/orci.py)."""
        website = request.env.website
        if not website.torrepulia_theme_enabled:
            return {'html': ''}
        return {'html': str(website._torrepulia_orci_html())}
