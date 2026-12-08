from datetime import date, timedelta

from odoo.tests import HttpCase, tagged

M = 'website_torrepulia_theme.'


@tagged('post_install', '-at_install')
class TestOrci(HttpCase):
    def setUp(self):
        super().setUp()
        self.website = self.env['website'].search([('torrepulia_theme_enabled', '=', True)], limit=1)
        if not self.website:
            self.website = self.env['website'].search([], limit=1)
            self.website.torrepulia_theme_enabled = True
        self.env['website']._torrepulia_install_orci()

    def test_install_is_idempotent(self):
        products = self.env['product.template'].search([('public_categ_ids', 'in', self.env.ref(M + 'public_category_orci').ids)])
        self.env['website']._torrepulia_install_orci()
        again = self.env['product.template'].search([('public_categ_ids', 'in', self.env.ref(M + 'public_category_orci').ids)])
        self.assertEqual(products, again)
        self.assertGreaterEqual(len(products), 9)
        self.assertEqual(self.env['website.menu'].search_count([('website_id', '=', self.website.id), ('url', '=', '/orci-d-autore')]), 1)
        self.assertTrue(self.env.ref(M + 'orcio_parole_olio')._torrepulia_has_dedication())
        self.assertFalse(self.env.ref(M + 'orcio_magia_natale')._torrepulia_has_dedication())

    def test_visitors_get_the_collection_in_the_page(self):
        jar = self.env.ref(M + 'orcio_magia_natale')
        jar.is_published = True
        self.website.write({'torrepulia_gift_order_by': date.today() + timedelta(days=3),
                            'torrepulia_gift_dedication_by': date.today() - timedelta(days=1)})
        page = self.url_open('/orci-d-autore').text
        self.assertIn('tp-orci-grid', page)
        self.assertIn('Magia di Natale', page)
        self.assertIn('Per riceverlo entro Natale', page)
        self.assertNotIn('Con la dedica, entro', page)  # the date has passed
        self.assertNotIn('Stiamo preparando la collezione', page)

    def test_the_jars_stay_out_of_the_shop_rows(self):
        jar = self.env.ref(M + 'orcio_magia_natale')
        jar.is_published = True
        shop = self.url_open('/shop').text
        self.assertIn('href="/orci-d-autore"', shop)
        self.assertNotIn('tp-shop-row-photo" href="%s"' % jar.website_url, shop)
        category = self.url_open(self.env.ref(M + 'public_category_orci').website_url if hasattr(self.env.ref(M + 'public_category_orci'), 'website_url') else '/shop/category/%s' % self.env.ref(M + 'public_category_orci').id).text
        self.assertIn('Magia di Natale', category)

    def test_the_home_gets_the_band_once(self):
        from odoo.addons.website_torrepulia_theme.models.orci import add_home_band
        add_home_band(self.env)
        add_home_band(self.env)
        page = self.env['website.page'].search([('url', '=', '/'), ('website_id', '=', self.website.id)], limit=1)
        if not page.view_id or 's_cinematic_2' not in page.view_id.arch_db:
            self.skipTest('No Torrepulia home in this database')
        self.assertEqual(page.view_id.arch_db.count('data-snippet="s_torrepulia_home_orci"'), 1)
        home = self.url_open('/').text
        self.assertLess(home.index('tp-home-orci'), home.index('data-snippet="s_cinematic_2"'))

    def test_every_jar_has_its_photo_and_the_year_round_ones_their_group(self):
        from odoo.addons.website_torrepulia_theme.models.orci import DEDICATION, ORCI, YEAR_ROUND
        for key, *_ in ORCI + YEAR_ROUND + (DEDICATION,):
            self.assertTrue(self.env.ref(M + key).image_1920, key)
            # One piece each: never sold twice.
            self.assertEqual(self.env.ref(M + key).allow_out_of_stock_order, key == DEDICATION[0], key)
        christmas, olive = self.env.ref(M + 'orcio_magia_natale'), self.env.ref(M + 'orcio_rami_ulivo')
        (christmas | olive).is_published = True
        self.assertTrue(olive._torrepulia_is_orcio())
        page = self.url_open('/orci-d-autore').text
        self.assertIn('Tutto l’anno', page)
        self.assertLess(page.index('Magia di Natale'), page.index('Tutto l’anno'))
        self.assertLess(page.index('Tutto l’anno'), page.index('Rami d&#39;ulivo'))
        self.assertGreater(self.env.ref(M + 'orcio_parole_olio').website_sequence,
                           self.env.ref(M + 'orcio_auguri_oro').website_sequence)

    def test_the_saved_pages_get_the_new_media_once(self):
        from odoo.addons.website_torrepulia_theme.models.orci import refresh_orci_media
        refresh_orci_media(self.env)
        backups = self.env['ir.ui.view'].with_context(active_test=False).search_count([('key', 'like', 'before_orci_photos')])
        refresh_orci_media(self.env)
        self.assertEqual(self.env['ir.ui.view'].with_context(active_test=False).search_count([('key', 'like', 'before_orci_photos')]), backups)
        page = self.env['website.page'].search([('url', '=', '/orci-d-autore'), ('website_id', '=', self.website.id)], limit=1)
        arch = page.view_id.arch_db
        self.assertNotIn('orci-tavola-512', arch)
        self.assertNotIn('pennellata', arch)
        self.assertIn('data-tp-clip="orci-ramo-ulivo"', arch)

    def test_write_a_dedication_goes_straight_to_the_text_field(self):
        from odoo.addons.website_torrepulia_theme.models.orci import link_dedication
        jar = self.env.ref(M + 'orcio_parole_olio')
        jar.is_published = True
        response = self.url_open('/orci-d-autore/dedica', allow_redirects=False)
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.headers['Location'].endswith(jar.website_url + '#scrivi-dedica'), response.headers['Location'])
        jar.is_published = False
        response = self.url_open('/orci-d-autore/dedica', allow_redirects=False)
        self.assertTrue(response.headers['Location'].endswith('/orci-d-autore#dedica'))
        link_dedication(self.env)
        for url in ('/orci-d-autore', '/'):
            page = self.env['website.page'].search([('url', '=', url), ('website_id', '=', self.website.id)], limit=1)
            if not page.view_id:
                continue
            arch = page.view_id.arch_db
            self.assertNotIn('href="#tp-orcio-dedica"', arch)
            self.assertNotIn('href="/orci-d-autore#dedica"', arch)
            if url == '/orci-d-autore':
                self.assertIn('href="/orci-d-autore/dedica"', arch)

    def test_the_reindeer_is_renamed_and_the_heart_photo_refreshed(self):
        from odoo.addons.website_torrepulia_theme.models.orci import OLD_LINES, OLD_NAMES, refresh_orci_details
        reindeer = self.env.ref(M + 'orcio_musetto_rosso')
        reindeer.write({'name': OLD_NAMES['orcio_musetto_rosso'], 'description_sale': OLD_LINES['orcio_musetto_rosso']})
        heart = self.env.ref(M + 'orcio_filo_amore')
        heart.image_1920 = False
        self.website._torrepulia_install_orci()
        refresh_orci_details(self.env)
        self.assertEqual(reindeer.name, 'Orcio Renna sognante')
        self.assertIn('sogna già la notte di Natale', reindeer.description_sale)
        self.assertTrue(heart.image_1920)
        # A name the owner chose is kept.
        reindeer.name = 'Orcio Rudi'
        self.website._torrepulia_install_orci()
        self.assertEqual(reindeer.name, 'Orcio Rudi')
        page = self.env['website.page'].search([('url', '=', '/'), ('website_id', '=', self.website.id)], limit=1)
        if page.view_id and 'tp-home-orci-name' in page.view_id.arch_db:
            self.assertNotIn('Musetto rosso', page.view_id.arch_db)
        for url in ('/orci-d-autore', '/'):
            page = self.env['website.page'].search([('url', '=', url), ('website_id', '=', self.website.id)], limit=1)
            self.assertNotIn('amica della nostra', page.view_id.arch_db or '')
        self.assertNotIn('amica della nostra', heart.description_ecommerce)
