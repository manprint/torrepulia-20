from odoo import fields
from odoo.tests import TransactionCase, tagged

PACKLINK_NOTE = 'Vai su packlink.it, apri «Traccia la spedizione» e inserisci il codice.'


@tagged('post_install', '-at_install')
class TestShippingEmail(TransactionCase):
    """Validating a delivery sends our shipping email: the tracking code and how to follow it."""

    def setUp(self):
        super().setUp()
        self.website = self.env['website'].search([('company_id', '=', self.env.company.id)], limit=1)
        self.website.torrepulia_theme_enabled = True
        self.env.company.write({
            'stock_move_email_validation': True,
            'stock_mail_confirmation_template_id': self.env.ref('stock.mail_template_data_delivery_confirmation').id})
        self.partner = self.env['res.partner'].create({'name': 'Maria Rossi', 'email': 'maria@example.invalid',
                                                       'street': 'Via Roma 1', 'zip': '71017', 'city': 'Torremaggiore'})
        self.product = self.env['product.product'].create({'name': 'Latta di prova', 'type': 'consu', 'list_price': 69})
        # The site's checkout carrier: a backend order has no shipping method of its own.
        self.env['delivery.carrier'].search([]).is_published = False
        self.carrier = self.env['delivery.carrier'].create({
            'name': 'Corriere di prova', 'delivery_type': 'fixed', 'fixed_price': 9.9, 'is_published': True,
            'product_id': self.env['product.product'].create({'name': 'Spedizione di prova', 'type': 'service'}).id,
            'tracking_url': 'https://www.packlink.it/', 'torrepulia_tracking_note': PACKLINK_NOTE.rstrip('.')})

    def ship(self, website, code=False):
        order = self.env['sale.order'].create({
            'partner_id': self.partner.id, 'website_id': website.id,
            'order_line': [fields.Command.create({'product_id': self.product.id, 'product_uom_qty': 2})]})
        order.action_confirm()
        picking = order.picking_ids
        picking.carrier_tracking_ref = code
        for move in picking.move_ids:
            move.write({'quantity': move.product_uom_qty, 'picked': True})
        picking.button_validate()
        self.assertEqual(picking.state, 'done')
        return order, picking

    def message(self, picking):
        return self.env['mail.message'].search([('model', '=', 'stock.picking'), ('res_id', '=', picking.id),
                                                ('subtype_id', '=', self.env.ref('mail.mt_comment').id)])

    def test_packlink_code_with_instructions_and_page(self):
        order, picking = self.ship(self.website, 'IT2026COM0000675579')
        message = self.message(picking)
        self.assertEqual(message.subject, 'Il tuo ordine %s è partito' % order.name)
        self.assertEqual(message.partner_ids, self.partner)
        body = str(message.body)
        for kept in ('Il tuo olio è partito, Maria', 'Codice di spedizione', 'IT2026COM0000675579',
                     'Vai su packlink.it, apri «Traccia la spedizione» e inserisci il codice. Il tracciamento', 'https://www.packlink.it/', 'Vai al tracciamento',
                     'Latta di prova', 'Quantità 2', 'Via Roma 1', '71017 Torremaggiore', 'accettalo con riserva'):
            self.assertIn(kept, body)
        self.assertNotIn('Segui la spedizione', body)
        self.assertNotIn('Vedi il tuo ordine', body)

    def test_reviews_on_google_and_on_the_site(self):
        self.website.torrepulia_google_review_url = 'https://g.page/r/torrepulia/review'
        self.website.viewref('website_sale.product_comment').active = True
        self.product.is_published = True
        order, picking = self.ship(self.website, 'IT2026COM0000675579')
        body = str(self.message(picking).body)
        self.assertIn('Quando l’avrai assaggiato', body.replace('&#8217;', '’'))
        self.assertIn('https://g.page/r/torrepulia/review', body)
        self.assertIn('%s#o_product_page_reviews' % self.product.product_tmpl_id.website_url, body)
        # Neither one: no block.
        self.website.torrepulia_google_review_url = False
        self.website.viewref('website_sale.product_comment').active = False
        order, picking = self.ship(self.website, 'IT2026COM0000675579')
        self.assertNotIn('assaggiato', str(self.message(picking).body))

    def test_a_link_with_the_code_opens_the_shipment(self):
        self.carrier.tracking_url = 'https://corriere.example/track/<shipmenttrackingnumber>'
        order, picking = self.ship(self.website, 'AB 123')
        body = str(self.message(picking).body)
        self.assertIn('https://corriere.example/track/AB123', body)
        self.assertIn('Segui la spedizione', body)

    def test_without_code_the_order_button(self):
        order, picking = self.ship(self.website)
        body = str(self.message(picking).body)
        self.assertNotIn('Codice di spedizione', body)
        self.assertIn('Vedi il tuo ordine', body)
        self.assertIn(order.get_portal_url(), body)

    def test_other_websites_keep_odoo_email(self):
        other = self.env['website'].create({'name': 'Altro sito', 'company_id': self.env.company.id})
        order, picking = self.ship(other, 'IT2026COM0000675579')
        message = self.message(picking)
        self.assertEqual(len(message), 1)
        self.assertIn('Delivery Order', message.subject)

    def test_switch_off_no_email(self):
        self.env.company.stock_move_email_validation = False
        order, picking = self.ship(self.website, 'IT2026COM0000675579')
        self.assertFalse(self.message(picking))
