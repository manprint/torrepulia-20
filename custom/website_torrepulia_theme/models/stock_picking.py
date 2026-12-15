"""Shipping email of the Torrepulia site, with how to follow the parcel.

Odoo sends "Shipping: Send by Email" when a delivery is validated, if Inventory's "Email
Confirmation" is on. On deliveries of the Torrepulia site that email becomes ours (same look as
the order emails); other websites, and a template chosen by hand in the settings, stay as they are.

The tracking code goes in the delivery's "Tracking Reference" before validating. The shipping
method says how to follow it: "Tracking Link" (with <shipmenttrackingnumber> the link opens the
shipment, without it the page where the code is entered) and "Come seguire la spedizione", the
instructions written in the email. Packlink's reference (IT2026COM…) has no link of its own: the
customer enters it on packlink.it.
"""
from odoo import fields, models

from .sale_order import BARE_LAYOUT, mail_frame

NATIVE_TEMPLATE = 'stock.mail_template_data_delivery_confirmation'
SHIPPED_TEMPLATE = 'website_torrepulia_theme.mail_picking_shipped'
PLACEHOLDER = '<shipmenttrackingnumber>'


class DeliveryCarrier(models.Model):
    _inherit = 'delivery.carrier'

    torrepulia_tracking_note = fields.Text(
        'Come seguire la spedizione',
        help='Scritto nell\'email di spedizione del sito Torrepulia, sotto il codice di tracciamento. '
             'Es.: "Vai su packlink.it, apri «Traccia la spedizione» e inserisci il codice."')


class StockPicking(models.Model):
    _inherit = 'stock.picking'

    def _torrepulia_website(self):
        """The Torrepulia website of the delivery: its order's, or the company's for a delivery without order."""
        self.ensure_one()
        if self.sale_id:
            return self.sale_id._torrepulia_website()
        return self.env['website'].sudo().search([('company_id', '=', self.company_id.id),
                                                  ('torrepulia_theme_enabled', '=', True)], limit=1)

    def _torrepulia_recipient(self):
        """Who ordered (the shipping address may be a contact without email)."""
        self.ensure_one()
        partner = self.sale_id.partner_id or self.partner_id
        return partner if partner.email or not partner.parent_id else partner.parent_id

    def _torrepulia_tracking(self):
        """Code, page and instructions to follow the parcel; False without a tracking code.

        The shipping method of the delivery, or the site's checkout one when the delivery has none
        (an order created in the backend). `direct`: the link already opens this shipment.
        """
        self.ensure_one()
        code = (self.carrier_tracking_ref or '').strip()
        if not code:
            return False
        carrier = self.carrier_id.sudo()
        if not (carrier.tracking_url or carrier.torrepulia_tracking_note):
            website = self._torrepulia_website()
            carrier = (website and website._torrepulia_shipping_carrier()) or carrier
        url = (carrier.tracking_url or '').strip()
        note = (carrier.torrepulia_tracking_note or '').strip()
        if note and note[-1] not in '.!?':
            note += '.'  # The email goes on with another sentence.
        direct = PLACEHOLDER in url
        url = url.replace(PLACEHOLDER, code.replace(' ', ''))
        if carrier and carrier.delivery_type not in ('fixed', 'base_on_rule'):
            # A carrier connected to Odoo computes its own link.
            url, direct = self.carrier_tracking_url or '', True
        return {
            'code': code,
            'url': url if url.startswith(('https://', 'http://')) else False,
            'direct': direct,
            'note': note,
        }

    def message_post_with_source(self, source_ref, *args, **kwargs):
        # Odoo posts its template in its "light" frame; on the Torrepulia site the email is ours, a complete page.
        if getattr(source_ref, '_name', None) == 'mail.template' and len(self) == 1:
            native = self.env.ref(NATIVE_TEMPLATE, raise_if_not_found=False)
            ours = self.env.ref(SHIPPED_TEMPLATE, raise_if_not_found=False)
            if ours and source_ref == native and self._torrepulia_website():
                source_ref = ours
            if source_ref.email_layout_xmlid == BARE_LAYOUT:
                kwargs['email_layout_xmlid'] = BARE_LAYOUT
        return super().message_post_with_source(source_ref, *args, **kwargs)

    def _torrepulia_shipped_html(self):
        """Email body: what left, where it goes and how to follow it."""
        self.ensure_one()
        website = self._torrepulia_website() or self.env['website'].sudo().search(
            [('company_id', '=', self.company_id.id)], limit=1)
        order = self.sale_id
        frame = mail_frame(website, self.company_id, order.get_portal_url() if order else False)
        moves = self.move_ids.filtered(lambda move: move.state == 'done' and move.quantity)
        address = self.partner_id
        # Reviews, as in the review request (models/reviews.py): Google first, then each format on the site.
        reviews_on_site = website.is_view_active('website_sale.product_comment')
        templates = moves.product_id.product_tmpl_id.with_context(website_id=website.id) if reviews_on_site else []
        return self.env['ir.qweb']._render('website_torrepulia_theme.mail_picking_shipped_body', {
            'reference': order.name or self.origin or self.name,
            'first_name': (self._torrepulia_recipient().name or '').split(' ')[0],
            'tracking': self._torrepulia_tracking(),
            'rows': [{
                'name': move.product_id.with_context(display_default_code=False).display_name,
                'quantity': '%g' % move.quantity,
                'thumbnail': '%s/web/image/product.product/%s/image_128' % (frame['base_url'], move.product_id.id),
            } for move in moves],
            'shipping_address': [value for value in (
                address.name, address.street, address.street2,
                ' '.join(filter(None, [address.zip, address.city, address.state_id.code and '(%s)' % address.state_id.code])),
            ) if value],
            'has_order': bool(order),
            'google_url': website.torrepulia_google_review_url,
            'review_rows': [{
                'name': template.with_context(display_default_code=False).display_name,
                'url': '%s%s#o_product_page_reviews' % (frame['base_url'], template.website_url),
            } for template in templates],
            **frame,
        })
