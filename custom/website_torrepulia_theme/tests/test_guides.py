import json

from odoo.tests import TransactionCase, tagged

from ..models.guides import STORAGE_GUIDE, create_guide


@tagged('post_install', '-at_install')
class TestGuides(TransactionCase):
    """The first guide is written once, unpublished, with links to the formats of this database."""

    def test_storage_guide_is_a_draft_written_once(self):
        website = self.env['website'].search([], limit=1)
        website.torrepulia_theme_enabled = True
        # As before the migration: the module update may already have written the guide here.
        existing = self.env['ir.model.data'].search([('module', '=', 'website_torrepulia_theme'), ('name', '=', STORAGE_GUIDE['xmlid'])])
        self.env['blog.post'].browse(existing.mapped('res_id')).unlink()
        existing.unlink()
        tin = self.env['product.template'].create({
            'name': 'La Regina latta di prova', 'default_code': 'LARGLAT5', 'is_published': True, 'website_id': website.id})
        post = self.env['blog.post'].browse(create_guide(self.env, STORAGE_GUIDE).res_id)
        self.assertEqual(post.name, STORAGE_GUIDE['name'])
        self.assertFalse(post.is_published)
        self.assertEqual(post.website_meta_title, STORAGE_GUIDE['meta_title'])
        self.assertIn('href="%s"' % tin.with_context(website_id=website.id).website_url, post.content)
        self.assertNotIn('__', post.content.replace('__init__', ''))
        self.assertIn('Consiglio Oleicolo Internazionale', post.content)
        # The owner's edits stay: a second run creates nothing and changes nothing.
        post.content = '<p>Testo del gestore</p>'
        create_guide(self.env, STORAGE_GUIDE)
        self.assertEqual(self.env['blog.post'].search_count([('name', '=', STORAGE_GUIDE['name'])]), 1)
        self.assertIn('Testo del gestore', post.content)

    def test_first_meta_is_replaced_unless_edited(self):
        from ..models.guides import FIRST_STORAGE_META, refresh_guide_meta
        website = self.env['website'].search([], limit=1)
        website.torrepulia_theme_enabled = True
        post = self.env['blog.post'].browse(create_guide(self.env, STORAGE_GUIDE).res_id)
        post.write({'website_meta_title': False, 'website_meta_description': 'Scritta dal gestore'})
        refresh_guide_meta(self.env, STORAGE_GUIDE, FIRST_STORAGE_META)
        self.assertEqual(post.website_meta_title, STORAGE_GUIDE['meta_title'])
        self.assertEqual(post.website_meta_description, 'Scritta dal gestore')
        self.assertLessEqual(len(STORAGE_GUIDE['meta_title']), 60)
        self.assertLessEqual(len(STORAGE_GUIDE['meta_description']), 160)

    def test_oil_page_links_the_guide_once_published(self):
        import json
        from ..models.guides import OIL_PAGE_SENTENCE, link_guide_from_oil_page
        website = self.env['website'].search([], limit=1)
        website.torrepulia_theme_enabled = True
        post = self.env['blog.post'].browse(create_guide(self.env, STORAGE_GUIDE).res_id)
        view = self.env['ir.ui.view'].create({'name': 'La Peranzana', 'type': 'qweb', 'arch': '<t t-name="oil"><p>x</p></t>',
                                              'key': 'website_torrepulia_theme.page_oil_view'})
        saved = '<t t-name="oil"><h3>Il confezionamento</h3><p>Da lì lo spediamo a casa tua.</p></t>'
        self.env.cr.execute('UPDATE ir_ui_view SET arch_db = %s WHERE id = %s', [json.dumps({'en_US': saved}), view.id])
        self.env['ir.ui.view'].invalidate_model(['arch_db'])
        post.is_published = False
        link_guide_from_oil_page(self.env, STORAGE_GUIDE)  # A draft is not linked.
        post.is_published = True
        link_guide_from_oil_page(self.env, STORAGE_GUIDE)
        link_guide_from_oil_page(self.env, STORAGE_GUIDE)
        self.env.cr.execute('SELECT arch_db FROM ir_ui_view WHERE id = %s', [view.id])
        arch = self.env.cr.fetchone()[0]['en_US']
        self.assertEqual(arch.count('href="%s"' % post.website_url), 1)
        self.assertNotIn(OIL_PAGE_SENTENCE, arch)
        self.assertEqual(website._torrepulia_storage_guide_url(), post.website_url)

    def test_filter_guide_links_the_storage_guide_and_the_reservation(self):
        from ..models.guides import FILTER_GUIDE
        website = self.env['website'].search([], limit=1)
        website.torrepulia_theme_enabled = True
        existing = self.env['ir.model.data'].search([('module', '=', 'website_torrepulia_theme'), ('name', '=', FILTER_GUIDE['xmlid'])])
        self.env['blog.post'].browse(existing.mapped('res_id')).unlink()
        existing.unlink()
        storage = self.env['blog.post'].browse(create_guide(self.env, STORAGE_GUIDE).res_id)
        storage.is_published = True
        post = self.env['blog.post'].browse(create_guide(self.env, FILTER_GUIDE).res_id)
        self.assertFalse(post.is_published)
        self.assertIn('href="%s"' % storage.website_url, post.content)
        self.assertNotIn('__', post.content)
        self.assertIn('Consiglio Oleicolo Internazionale', post.content)
        self.assertLessEqual(len(FILTER_GUIDE['meta_title']), 60)
        self.assertLessEqual(len(FILTER_GUIDE['meta_description']), 160)

    def test_storage_guide_links_the_filter_guide_once_published(self):
        from ..models.guides import FILTER_GUIDE, link_filter_guide_from_storage_guide
        website = self.env['website'].search([], limit=1)
        website.torrepulia_theme_enabled = True
        for guide in (STORAGE_GUIDE, FILTER_GUIDE):
            existing = self.env['ir.model.data'].search([('module', '=', 'website_torrepulia_theme'), ('name', '=', guide['xmlid'])])
            self.env['blog.post'].browse(existing.mapped('res_id')).unlink()
            existing.unlink()
        storage = self.env['blog.post'].browse(create_guide(self.env, STORAGE_GUIDE).res_id)
        guide = self.env['blog.post'].browse(create_guide(self.env, FILTER_GUIDE).res_id)
        link_filter_guide_from_storage_guide(self.env)  # A draft is not linked.
        self.assertNotIn('href="%s"' % guide.website_url, storage.content)
        guide.is_published = True
        link_filter_guide_from_storage_guide(self.env)
        link_filter_guide_from_storage_guide(self.env)
        self.assertEqual(storage.content.count('href="%s"' % guide.website_url), 1)
        self.assertEqual(website._torrepulia_filter_guide_url(), guide.website_url)

    def test_filter_press_section_is_added_once_before_the_polyphenols(self):
        from ..models.guides import FILTER_GUIDE, add_filter_press_section
        website = self.env['website'].search([], limit=1)
        website.torrepulia_theme_enabled = True
        existing = self.env['ir.model.data'].search([('module', '=', 'website_torrepulia_theme'), ('name', '=', FILTER_GUIDE['xmlid'])])
        self.env['blog.post'].browse(existing.mapped('res_id')).unlink()
        existing.unlink()
        post = self.env['blog.post'].browse(create_guide(self.env, FILTER_GUIDE).res_id)
        # As published before the section existed.
        self.env.cr.execute('SELECT content FROM blog_post WHERE id = %s', [post.id])
        old = {lang: text.replace('con il filtro a cartoni ', '') for lang, text in self.env.cr.fetchone()[0].items()}
        start, end = old['en_US'].index('<h2>Come filtriamo noi'), old['en_US'].index('<h2>Il non filtrato ha più polifenoli?</h2>')
        old = {lang: text[:start] + text[end:] for lang, text in old.items()}
        self.env.cr.execute('UPDATE blog_post SET content = %s WHERE id = %s', [json.dumps(old), post.id])
        post.invalidate_recordset(['content'])
        self.assertNotIn('filtro a cartoni', post.content)
        add_filter_press_section(self.env)
        add_filter_press_section(self.env)
        self.assertEqual(post.content.count('<h2>Come filtriamo noi'), 1)
        self.assertLess(post.content.index('Come filtriamo noi'), post.content.index('Il non filtrato ha più polifenoli?'))
        self.assertIn('filtrata</strong> con il filtro a cartoni', post.content)
        self.assertIn('filtro-cartoni-frantoio-900.webp', post.content)

    def test_new_oil_guide_links_the_other_guides_and_the_reservation(self):
        from ..models.guides import FILTER_GUIDE, NEW_OIL_GUIDE
        website = self.env['website'].search([], limit=1)
        website.torrepulia_theme_enabled = True
        for guide in (STORAGE_GUIDE, FILTER_GUIDE, NEW_OIL_GUIDE):
            existing = self.env['ir.model.data'].search([('module', '=', 'website_torrepulia_theme'), ('name', '=', guide['xmlid'])])
            self.env['blog.post'].browse(existing.mapped('res_id')).unlink()
            existing.unlink()
        storage = self.env['blog.post'].browse(create_guide(self.env, STORAGE_GUIDE).res_id)
        filtering = self.env['blog.post'].browse(create_guide(self.env, FILTER_GUIDE).res_id)
        (storage | filtering).is_published = True
        post = self.env['blog.post'].browse(create_guide(self.env, NEW_OIL_GUIDE).res_id)
        self.assertFalse(post.is_published)
        self.assertIn('href="%s"' % storage.website_url, post.content)
        self.assertIn('href="%s"' % filtering.website_url, post.content)
        self.assertNotIn('__', post.content)
        self.assertIn('Consiglio Oleicolo Internazionale', post.content)
        self.assertLessEqual(len(NEW_OIL_GUIDE['meta_title']), 60)
        self.assertLessEqual(len(NEW_OIL_GUIDE['meta_description']), 160)

    def test_new_oil_guide_sections_are_rewritten_unless_edited(self):
        from ..models.guides import NEW_OIL_GUIDE, NEW_OIL_GUIDE_SECTIONS, refresh_guide_sections
        website = self.env['website'].search([], limit=1)
        website.torrepulia_theme_enabled = True
        existing = self.env['ir.model.data'].search([('module', '=', 'website_torrepulia_theme'), ('name', '=', NEW_OIL_GUIDE['xmlid'])])
        self.env['blog.post'].browse(existing.mapped('res_id')).unlink()
        existing.unlink()
        post = self.env['blog.post'].browse(create_guide(self.env, NEW_OIL_GUIDE).res_id)
        # As first released (the price) and as rewritten by the owner (the questions).
        self.env.cr.execute('SELECT content FROM blog_post WHERE id = %s', [post.id])
        text = self.env.cr.fetchone()[0]['en_US']
        price = text[text.index('<h2>Quanto costa'):text.index('<h2>Come gustarlo</h2>')]
        faq = text[text.index('<h2>Domande veloci</h2>'):text.index('<h2>Fonti</h2>')]
        text = text.replace(price, '<h2>Quanto costa l’olio nuovo nel 2026</h2><p>Il prezzo è quello che ritrovi nella conferma d’ordine.</p>')
        text = text.replace(faq, '<h2>Domande veloci</h2><p>Testo del gestore</p>')
        self.env.cr.execute('UPDATE blog_post SET content = %s WHERE id = %s', [json.dumps({'en_US': text}), post.id])
        post.invalidate_recordset(['content'])
        refresh_guide_sections(self.env, NEW_OIL_GUIDE, NEW_OIL_GUIDE_SECTIONS)
        refresh_guide_sections(self.env, NEW_OIL_GUIDE, NEW_OIL_GUIDE_SECTIONS)
        self.assertIn('Cosa c’è in una latta di olio nuovo del produttore', post.content)
        self.assertEqual(post.content.count('<h2>Quanto costa'), 1)
        self.assertIn('Testo del gestore', post.content)
        self.assertIn('etichetta-retro-500ml-1200.webp', post.content)
        self.assertNotIn('novello', post.content)

    def test_new_oil_guide_gets_the_harvest_photos(self):
        from ..models.guides import NEW_OIL_GUIDE, NEW_OIL_GUIDE_PHOTO_SECTIONS, refresh_guide_sections
        website = self.env['website'].search([], limit=1)
        website.torrepulia_theme_enabled = True
        existing = self.env['ir.model.data'].search([('module', '=', 'website_torrepulia_theme'), ('name', '=', NEW_OIL_GUIDE['xmlid'])])
        self.env['blog.post'].browse(existing.mapped('res_id')).unlink()
        existing.unlink()
        post = self.env['blog.post'].browse(create_guide(self.env, NEW_OIL_GUIDE).res_id)
        # As published before the photos: the green olives where Michele is now, nothing on the nets.
        self.env.cr.execute('SELECT content FROM blog_post WHERE id = %s', [post.id])
        text = self.env.cr.fetchone()[0]['en_US']
        text = text.replace('raccolta-michele-960.webp', 'olive-raccolta-1280.webp').replace('olive-reti-960.webp', 'x.webp')
        self.env.cr.execute('UPDATE blog_post SET content = %s WHERE id = %s', [json.dumps({'en_US': text}), post.id])
        post.invalidate_recordset(['content'])
        refresh_guide_sections(self.env, NEW_OIL_GUIDE, NEW_OIL_GUIDE_PHOTO_SECTIONS)
        refresh_guide_sections(self.env, NEW_OIL_GUIDE, NEW_OIL_GUIDE_PHOTO_SECTIONS)
        self.assertEqual(post.content.count('raccolta-michele-960.webp'), 1)
        self.assertEqual(post.content.count('olive-reti-960.webp'), 1)
        self.assertEqual(post.content.count('olive-ramo-1280.webp'), 1)

    def test_new_oil_guide_gets_the_olives_on_the_branch_unless_edited(self):
        from ..models.guides import NEW_OIL_GUIDE, NEW_OIL_GUIDE_OLIVES_SECTIONS, refresh_guide_sections
        website = self.env['website'].search([], limit=1)
        website.torrepulia_theme_enabled = True
        existing = self.env['ir.model.data'].search([('module', '=', 'website_torrepulia_theme'), ('name', '=', NEW_OIL_GUIDE['xmlid'])])
        self.env['blog.post'].browse(existing.mapped('res_id')).unlink()
        existing.unlink()
        post = self.env['blog.post'].browse(create_guide(self.env, NEW_OIL_GUIDE).res_id)
        self.env.cr.execute('SELECT content FROM blog_post WHERE id = %s', [post.id])
        text = self.env.cr.fetchone()[0]['en_US']
        # As deployed on 31/10: the photo from the theme, then a photo the owner chose in the Builder.
        published = text.replace('olive-ramo-1280.webp', 'olive-raccolta-1280.webp').replace(
            'l’abbacchiatore scuote le olive, che cadono', 'l’asta scuote i rami e le olive cadono').replace(
            'Non si può mettere accanto alla bottiglia di un produttore:', 'Come il grano col pane (coltiviamo anche grano).')
        edited = published.replace('/website_torrepulia_theme/static/src/cinematic/owner/olive-raccolta-1280.webp', '/web/image/77-gestore')
        for content, photo in ((published, 'olive-ramo-1280.webp'), (edited, '/web/image/77-gestore')):
            self.env.cr.execute('UPDATE blog_post SET content = %s WHERE id = %s', [json.dumps({'en_US': content}), post.id])
            post.invalidate_recordset(['content'])
            refresh_guide_sections(self.env, NEW_OIL_GUIDE, NEW_OIL_GUIDE_OLIVES_SECTIONS)
            self.assertEqual(post.content.count(photo), 1)
            self.assertIn('l’abbacchiatore scuote le olive', post.content)
            self.assertNotIn('grano', post.content)

    def test_peranzana_guide_links_the_new_oil_guide_and_names_its_sources(self):
        from ..models.guides import NEW_OIL_GUIDE, PERANZANA_GUIDE
        website = self.env['website'].search([], limit=1)
        website.torrepulia_theme_enabled = True
        for guide in (NEW_OIL_GUIDE, PERANZANA_GUIDE):
            existing = self.env['ir.model.data'].search([('module', '=', 'website_torrepulia_theme'), ('name', '=', guide['xmlid'])])
            self.env['blog.post'].browse(existing.mapped('res_id')).unlink()
            existing.unlink()
        new_oil = self.env['blog.post'].browse(create_guide(self.env, NEW_OIL_GUIDE).res_id)
        new_oil.is_published = True
        post = self.env['blog.post'].browse(create_guide(self.env, PERANZANA_GUIDE).res_id)
        self.assertFalse(post.is_published)
        self.assertIn('href="%s"' % new_oil.website_url, post.content)
        self.assertNotIn('__', post.content)
        for source in ('Dauno', 'Oliva Alta Daunia', 'World Catalogue of Olive Varieties', 'Molecules'):
            self.assertIn(source, post.content)
        # The legend stays a legend; no health claims; the mill is never named.
        self.assertIn('è una tradizione', post.content)
        for word in ('antiossidant', 'salute', 'Sacco'):
            self.assertNotIn(word, post.content)
        self.assertLessEqual(len(PERANZANA_GUIDE['meta_title']), 60)
        self.assertLessEqual(len(PERANZANA_GUIDE['meta_description']), 160)

    def test_new_oil_guide_title_puts_the_price_first_unless_edited(self):
        from ..models.guides import NEW_OIL_FIRST_META, NEW_OIL_GUIDE, NEW_OIL_PRICE_META, refresh_guide_meta
        website = self.env['website'].search([], limit=1)
        website.torrepulia_theme_enabled = True
        existing = self.env['ir.model.data'].search([('module', '=', 'website_torrepulia_theme'), ('name', '=', NEW_OIL_GUIDE['xmlid'])])
        self.env['blog.post'].browse(existing.mapped('res_id')).unlink()
        existing.unlink()
        post = self.env['blog.post'].browse(create_guide(self.env, NEW_OIL_GUIDE).res_id)
        post.website_meta_description = 'Scritta dal gestore'
        refresh_guide_meta(self.env, NEW_OIL_PRICE_META, NEW_OIL_FIRST_META)
        self.assertTrue(post.website_meta_title.startswith('Olio nuovo 2026: quanto costa'))
        self.assertLessEqual(len(post.website_meta_title), 60)
        self.assertEqual(post.website_meta_description, 'Scritta dal gestore')

    def test_polyphenols_guide_is_a_draft_with_its_links_and_no_health_claim(self):
        from ..models.guides import NEW_OIL_GUIDE, PERANZANA_GUIDE, POLYPHENOLS_GUIDE
        website = self.env['website'].search([], limit=1)
        website.torrepulia_theme_enabled = True
        for guide in (STORAGE_GUIDE, NEW_OIL_GUIDE, PERANZANA_GUIDE, POLYPHENOLS_GUIDE):
            existing = self.env['ir.model.data'].search([('module', '=', 'website_torrepulia_theme'), ('name', '=', guide['xmlid'])])
            self.env['blog.post'].browse(existing.mapped('res_id')).unlink()
            existing.unlink()
        others = self.env['blog.post'].browse([create_guide(self.env, guide).res_id
                                               for guide in (STORAGE_GUIDE, NEW_OIL_GUIDE, PERANZANA_GUIDE)])
        others.is_published = True
        post = self.env['blog.post'].browse(create_guide(self.env, POLYPHENOLS_GUIDE).res_id)
        self.assertFalse(post.is_published)
        for other in others:
            self.assertIn('href="%s"' % other.website_url, post.content)
        self.assertNotIn('__', post.content)
        self.assertIn('505 mg/kg', post.content)
        # Only our measured number: no law, no health talk.
        for word in ('salute', '432/2012', 'legge', '5 mg di idrossitirosolo'):
            self.assertNotIn(word, post.content)
        self.assertNotIn('stress ossidativo', post.content)
        self.assertNotIn('antiossidant', post.content.lower())
        self.assertLessEqual(len(POLYPHENOLS_GUIDE['meta_title']), 60)
        self.assertLessEqual(len(POLYPHENOLS_GUIDE['meta_description']), 160)
