"""Portal invitation of the Torrepulia site, in the look of the order emails.

"Grant portal access" on a contact sends Odoo's "New Portal User Invite" (English, Odoo frame).
For a company with the Torrepulia site the email is ours: choose a password, then the address
form, and back to the order confirmation still to pay, if there is one. Other companies keep Odoo's.
"""
from urllib.parse import quote

from odoo import models

from .sale_order import mail_frame

INVITE_TEMPLATE = 'website_torrepulia_theme.mail_portal_invite'


class PortalWizardUser(models.TransientModel):
    _inherit = 'portal.wizard.user'

    def _send_email(self):
        self.ensure_one()
        user = self.user_id.sudo()
        template = self.env.ref(INVITE_TEMPLATE, raise_if_not_found=False)
        if not template or not user._torrepulia_invite_website():
            return super()._send_email()
        user.partner_id.signup_prepare()
        # No frame: the body is a complete page.
        template.with_context(lang=user.lang, welcome_message=self.wizard_id.welcome_message).send_mail(
            user.id, force_send=True, email_layout_xmlid=False)
        return True


class ResUsers(models.Model):
    _inherit = 'res.users'

    def _torrepulia_invite_website(self):
        self.ensure_one()
        return self.env['website'].sudo().search([('company_id', '=', self.company_id.id),
                                                  ('torrepulia_theme_enabled', '=', True)], limit=1)

    def _torrepulia_pending_order(self):
        """The latest order confirmation of the customer still to confirm, on the Torrepulia site."""
        self.ensure_one()
        orders = self.env['sale.order'].sudo().search([
            ('partner_id', 'child_of', self.partner_id.commercial_partner_id.id),
            ('state', 'in', ('draft', 'sent'))], order='date_order desc, id desc')
        return orders.filtered(lambda order: order._torrepulia_website())[:1]

    def _torrepulia_invite_html(self):
        """Email body: the password first; with an order to pay, the address and back to the order."""
        self.ensure_one()
        user = self.sudo()
        website = user._torrepulia_invite_website()
        order = user._torrepulia_pending_order()
        needs_address = bool(order) and not (order.partner_shipping_id.street and order.partner_shipping_id.zip)
        # Without an address, the address form first and then the order; with it, straight to the order.
        if needs_address:
            redirect = '/my/account?redirect=%s' % quote(order.get_portal_url(), safe='/')
        else:
            redirect = order.get_portal_url() if order else '/my'
        partner = user.partner_id
        return self.env['ir.qweb']._render('website_torrepulia_theme.mail_portal_invite_body', {
            'first_name': (partner.name or '').split(' ')[0],
            'login': user.login,
            'signup_url': partner._get_signup_url_for_action(url=redirect)[partner.id],
            'order_name': order.name,
            'needs_address': needs_address,
            'welcome_message': self.env.context.get('welcome_message') or '',
            **mail_frame(website, user.company_id, '/my'),
        })
