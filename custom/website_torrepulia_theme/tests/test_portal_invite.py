from unittest.mock import patch
from urllib.parse import parse_qs, urlparse

from odoo import fields
from odoo.tests import TransactionCase, tagged


@tagged('post_install', '-at_install')
class TestPortalInvite(TransactionCase):
    """"Grant portal access" sends our invitation: the password, then the address and the order."""

    def setUp(self):
        super().setUp()
        self.website = self.env['website'].search([('company_id', '=', self.env.company.id)], limit=1)
        self.website.torrepulia_theme_enabled = True
        self.partner = self.env['res.partner'].create({'name': 'Maria Rossi', 'email': 'maria.invito@example.invalid',
                                                       'city': 'Torremaggiore', 'zip': '71017'})

    def invite(self):
        wizard = self.env['portal.wizard'].create({'partner_ids': [fields.Command.set(self.partner.ids)],
                                                   'welcome_message': 'Ti aspettiamo!'})
        # Sent at once and deleted once sent: kept here to read it.
        with patch.object(type(self.env['mail.mail']), 'send', lambda mails, *args, **kwargs: True):
            wizard.user_ids.action_grant_access()
        return self.env['mail.mail'].search([('recipient_ids', 'in', self.partner.ids)], order='id desc', limit=1)

    def redirect(self, mail):
        link = next(part.split('"')[0] for part in str(mail.body_html).split('href="') if '/web/signup' in part.split('"')[0]
                    or '/web/login' in part.split('"')[0])
        return parse_qs(urlparse(link.replace('&amp;', '&')).query)['redirect'][0]

    def test_invite_with_an_order_to_pay_asks_the_address_then_the_order(self):
        order = self.env['sale.order'].create({
            'partner_id': self.partner.id, 'website_id': self.website.id,
            'order_line': [fields.Command.create({'product_id': self.env['product.product'].create({'name': 'Latta'}).id})]})
        mail = self.invite()
        self.assertEqual(mail.subject, 'Il tuo accesso a %s' % self.website.name)
        body = str(mail.body_html)
        for kept in ('Ecco il tuo accesso, Maria', 'maria.invito@example.invalid', 'Scegli la password',
                     'indirizzo di spedizione', order.name, 'Ti aspettiamo!'):
            self.assertIn(kept, body)
        self.assertNotIn('o_mail_notification', body)  # No Odoo frame around it.
        redirect = self.redirect(mail)
        self.assertTrue(redirect.startswith('/my/account?redirect='))
        self.assertIn('/my/orders/%s' % order.id, redirect)

    def test_invite_with_the_address_goes_straight_to_the_order(self):
        self.partner.street = 'Via Roma 12'
        order = self.env['sale.order'].create({
            'partner_id': self.partner.id, 'website_id': self.website.id,
            'order_line': [fields.Command.create({'product_id': self.env['product.product'].create({'name': 'Latta'}).id})]})
        mail = self.invite()
        self.assertNotIn('ti chiediamo l’indirizzo', str(mail.body_html).replace('&#8217;', '’'))
        self.assertTrue(self.redirect(mail).startswith('/my/orders/%s' % order.id))

    def test_invite_without_order(self):
        mail = self.invite()
        self.assertIn('Lì trovi i tuoi ordini', str(mail.body_html))
        self.assertEqual(self.redirect(mail), '/my')

    def test_other_companies_keep_odoo_invite(self):
        self.website.torrepulia_theme_enabled = False
        mail = self.invite()
        self.assertNotIn('Il tuo accesso', mail.subject or '')
