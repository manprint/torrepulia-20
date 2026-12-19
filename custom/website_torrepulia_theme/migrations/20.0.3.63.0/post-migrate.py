from odoo import api, SUPERUSER_ID


def migrate(cr, version):
    # Search Console 19/12: the home title gets the town, where the launch title is still there.
    env = api.Environment(cr, SUPERUSER_ID, {})
    for website in env['website'].search([('torrepulia_theme_enabled', '=', True)]):
        website._torrepulia_refresh_home_title()
