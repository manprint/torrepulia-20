"""Orci d'Autore: hand-painted 500 ml jars filled with La Regina, sold from /orci-d-autore.

The page is an ordinary Builder page (data/pages.xml, snippets in views/snippets/s_orci.xml).
Its collection is a placeholder the server fills on every visit with the published products
of the "Orci d'Autore" shop category, like the reservation page does with its formats: the
saved page and the page cache never hold prices or stock. Logged-in users get it from
static/src/js/orci.js, so the Builder never saves it into the page.
"""
import copy
import re
from datetime import date, datetime

from lxml import etree

from odoo import api, fields, models
from odoo.fields import Domain
from odoo.http import Response
from odoo.tools import file_open
from odoo.tools.binary import BinaryBytes
from odoo.tools.translate import StoredTranslations

MODULE = 'website_torrepulia_theme'
CATEGORY = MODULE + '.public_category_orci'
PAGE_URL = '/orci-d-autore'
# The holder as the snippet saves it: one loading paragraph.
PLACEHOLDER = re.compile(r'(<div[^>]*\bdata-tp-orci-collection\b[^>]*>)\s*<p[^>]*>[^<]*</p>\s*(</div>)')
WEEKDAYS = ('lunedì', 'martedì', 'mercoledì', 'giovedì', 'venerdì', 'sabato', 'domenica')
MONTHS = ('gennaio', 'febbraio', 'marzo', 'aprile', 'maggio', 'giugno', 'luglio', 'agosto',
          'settembre', 'ottobre', 'novembre', 'dicembre')

# Created once, published, with their photo and one piece each (prices confirmed by the owner on 7/12).
# Name, short line for the card, price.
ORCI = (
    ('orcio_filo_amore', "Orcio Un filo d'amore",
     "Cuore turchese e «Ancora un filo d'olio per favore». Per chi mette il cuore anche a tavola.", 29.9),
    ('orcio_magia_natale', 'Orcio Magia di Natale',
     "Albero verde a spirale con la stella rossa. Per chi ama la magia delle piccole cose.", 29.9),
    ('orcio_piccoli_desideri', 'Orcio Piccoli desideri',
     "Albero a righe verdi e azzurre con la stella dorata. Per augurare qualcosa di speciale.", 29.9),
    ('orcio_bosco_inverno', "Orcio Bosco d'inverno",
     "Tre abeti a mano libera e un Merry Christmas. Per chi sogna una passeggiata nella neve.", 29.9),
    ('orcio_sotto_vischio', 'Orcio Sotto il vischio',
     "Rametto di vischio con il fiocco rosso. Per chi aspetta un bacio sotto il vischio.", 29.9),
    ('orcio_casa_feste', 'Orcio Casa per le feste',
     "Un abete a pois, la sua stella e una casetta. Per chi torna a casa per Natale.", 29.9),
    ('orcio_aspettando_natale', 'Orcio Aspettando Natale',
     "Palline colorate e pacchetti regalo. Per chi conta i giorni che mancano.", 29.9),
    ('orcio_musetto_rosso', 'Orcio Renna sognante',
     "Occhi chiusi, corna nere e il naso rosso: sogna già la notte di Natale. Per i bambini di ogni età.", 29.9),
    ('orcio_auguri_oro', "Orcio Auguri d'oro",
     "Merry Christmas in oro e un bosco di abeti colorati. Per fare gli auguri in grande.", 29.9),
)
# Not Christmas: the brand and the olive tree, in the "Tutto l'anno" subcategory.
YEAR_ROUND = (
    ('orcio_rami_ulivo', "Orcio Rami d'ulivo",
     "Due rami d'ulivo con le olive e il nostro marchio. Un regalo dalla nostra terra, in ogni stagione.", 29.9),
    ('orcio_torrepulia', 'Orcio Torrepulia',
     "Il nostro albero dorato, il marchio di Torrepulia. Semplice ed elegante, tutto l'anno.", 29.9),
)
# Lines first written for the video stills, rewritten after the photos: replaced only if still untouched.
OLD_LINES = {
    'orcio_filo_amore': "Cuore rosso e «Ancora un filo d'olio per favore». Per chi mette il cuore anche a tavola.",
    'orcio_bosco_inverno': "Abeti verdi dipinti a pennellate libere. Per chi sogna una passeggiata nella neve.",
    'orcio_casa_feste': "Una casetta e il suo abete. Per chi torna a casa per Natale.",
    'orcio_musetto_rosso': "La renna dal naso rosso. Per i bambini di ogni età.",
}
# Names changed after the launch (8/12: the reindeer is named as one), replaced only if untouched.
OLD_NAMES = {'orcio_musetto_rosso': 'Orcio Musetto rosso'}
# Photos taken again after the launch (8/12: the first heart was smudged), replaced on upgrade.
NEW_PHOTOS = ('orcio_filo_amore', 'orcio_parole_olio')
CATEGORY_YEAR = MODULE + '.public_category_orci_anno'
PHOTOS = MODULE + '/static/src/cinematic/orci/cards/%s.webp'
MEDIA = '/website_torrepulia_theme/static/src/cinematic/'
# Where "Scrivi una dedica" leads: the dedication jar, its text field focused (js/orci.js).
DEDICATION_URL = PAGE_URL + '/dedica'
DEDICATION_FIELD = '#scrivi-dedica'
DEDICATION = ('orcio_parole_olio', "Orcio Parole d'Olio, con la tua dedica",
              "Scegli il disegno e scrivi una frase, un nome o una data: lo dipingiamo per te.", 34.9)
DECORATIONS = ('Cuore', 'Albero di Natale', "Ramo d'ulivo", 'Stella')
DESCRIPTION = (
    "<p>Un orcio in ceramica da 500 ml, dipinto a mano uno per uno da un'artista e riempito con La Regina, il nostro olio extravergine Peranzana del raccolto 2026. "
    "La decorazione è fissata con la cottura in forno.</p>"
    "<p>Ogni orcio è un pezzo unico: il tuo può avere piccole differenze rispetto alla foto. "
    "Quando l'olio finisce, l'orcio resta.</p>"
)
DEDICATION_DESCRIPTION = DESCRIPTION + (
    "<p>Scrivi la dedica così come vuoi vederla sull'orcio: la dipingiamo a mano dopo il tuo ordine, "
    "quindi servono qualche giorno in più.</p>"
)


def italian_day(day):
    return '%s %d %s' % (WEEKDAYS[day.weekday()], day.day, MONTHS[day.month - 1])


class ProductTemplate(models.Model):
    _inherit = 'product.template'

    def _torrepulia_is_orcio(self):
        self.ensure_one()
        category = self.env.ref(CATEGORY, raise_if_not_found=False)
        return bool(category) and bool(self.sudo().public_categ_ids.filtered(
            lambda c: c == category or category in c.parents_and_self))

    def _torrepulia_has_dedication(self):
        """A jar with a free-text attribute value: the customer writes the dedication."""
        self.ensure_one()
        return any(self.attribute_line_ids.value_ids.mapped('is_custom'))


class Website(models.Model):
    _inherit = 'website'

    torrepulia_gift_order_by = fields.Date(
        'Orci: ultimo giorno per Natale',
        help="Ultimo giorno per ordinare un orcio e riceverlo entro Natale. Vuoto o passato: la nota sparisce.")
    torrepulia_gift_dedication_by = fields.Date(
        'Orci: ultimo giorno per la dedica',
        help="Ultimo giorno per ordinare un orcio con dedica e riceverlo entro Natale (va dipinto dopo l'ordine).")

    def _torrepulia_orci_products(self):
        self.ensure_one()
        category = self.env.ref(CATEGORY, raise_if_not_found=False)
        if not category:
            return self.env['product.template']
        domain = (Domain(self.sale_product_domain()) & Domain('public_categ_ids', 'child_of', category.id)
                  & Domain('is_published', '=', True))
        return self.env['product.template'].search(domain, order='website_sequence, id')

    def _torrepulia_orci_deadlines(self):
        """Christmas notes still open today, as sentences."""
        self.ensure_one()
        today = fields.Date.context_today(self)
        notes = []
        if self.torrepulia_gift_order_by and self.torrepulia_gift_order_by >= today:
            notes.append('Per riceverlo entro Natale, ordina entro %s.' % italian_day(self.torrepulia_gift_order_by))
        if self.torrepulia_gift_dedication_by and self.torrepulia_gift_dedication_by >= today:
            notes.append('Con la dedica, entro %s: la dipingiamo dopo il tuo ordine.'
                         % italian_day(self.torrepulia_gift_dedication_by))
        return notes

    def _torrepulia_orci_cards(self):
        self.ensure_one()
        cards = []
        year = self.env.ref(CATEGORY_YEAR, raise_if_not_found=False)
        for product in self._torrepulia_orci_products():
            info = product._get_combination_info(product_id=product.product_variant_id.id)
            sold_out = product._is_sold_out()
            # Pieces counted only for jars painted ahead; the dedication jar is painted on order.
            counted = product.is_storable and not product.allow_out_of_stock_order
            remaining = product.product_variant_id._get_free_qty(warehouse_id=self.warehouse_id.id) if counted else 0
            if sold_out:
                stock = 'Esaurito'
            elif counted and remaining == 1:
                stock = 'Pezzo unico'
            elif counted and 1 < remaining <= 3:
                stock = 'Ultimi %d' % remaining
            else:
                stock = ''
            # The card already sits under "Orci d'Autore": "Magia di Natale" reads better than "Orcio Magia di Natale".
            title = product.name[len('Orcio '):] if product.name.startswith('Orcio ') else product.name
            cards.append({'product': product, 'title': title, 'info': info, 'sold_out': sold_out, 'stock': stock,
                          'dedication': product._torrepulia_has_dedication(),
                          'year_round': bool(year) and year in product.sudo().public_categ_ids.parents_and_self})
        return cards

    def _torrepulia_orci_html(self):
        self.ensure_one()
        cards = self._torrepulia_orci_cards()
        return self.env['ir.qweb']._render(MODULE + '.orci_collection', {
            'website': self, 'deadlines': self._torrepulia_orci_deadlines(),
            'cards': [card for card in cards if not card['year_round']],
            'year_cards': [card for card in cards if card['year_round']]})

    def _torrepulia_shop_formats(self, products, category=None, search=None):
        """The shop's own rows: on the plain /shop the jars leave room to the oil (a band links them)."""
        self.ensure_one()
        if category or search:
            return products
        return products.filtered(lambda product: not product._torrepulia_is_orcio())

    # ------------------------------------------------------------------ installation

    @api.model
    def _torrepulia_install_orci(self):
        """Category, attributes, published products, menu entry and Christmas dates, once each."""
        for website in self.search([('torrepulia_theme_enabled', '=', True)]):
            category = self.env.ref(CATEGORY, raise_if_not_found=False)
            if not category:
                category = self.env['product.public.category'].create({
                    'name': "Orci d'Autore", 'website_id': website.id,
                    'website_meta_title': "Orci d'Autore dipinti a mano con olio Peranzana | Torrepulia"})
                website._torrepulia_xmlid('public_category_orci', category)
            year = self.env.ref(CATEGORY_YEAR, raise_if_not_found=False)
            if not year:
                year = self.env['product.public.category'].create({
                    'name': "Tutto l'anno", 'parent_id': category.id, 'website_id': website.id})
                website._torrepulia_xmlid('public_category_orci_anno', year)
            profile = self.env['torrepulia.oil.profile'].search([('harvest_year', '=', 2026)], limit=1)
            created = False
            for key, name, line, price in ORCI + YEAR_ROUND + (DEDICATION,):
                product = self.env.ref(MODULE + '.' + key, raise_if_not_found=False)
                if product:
                    for lang in [code for code, _name in self.env['res.lang'].get_installed()]:
                        localized = product.with_context(lang=lang)
                        if localized.name == OLD_NAMES.get(key):
                            localized.name = name
                        if localized.description_sale == OLD_LINES.get(key):
                            localized.description_sale = line
                    if not product.image_1920:
                        product.image_1920 = website._torrepulia_orci_photo(key)
                    continue
                product = self.env['product.template'].create({
                    # The dedication jar is painted on order: no stock to count.
                    'name': name, 'type': 'consu', 'is_storable': key != DEDICATION[0], 'list_price': price,
                    'sale_ok': True, 'is_published': True, 'website_id': website.id,
                    'image_1920': website._torrepulia_orci_photo(key),
                    'public_categ_ids': [(4, (year if key in [row[0] for row in YEAR_ROUND] else category).id)],
                    'description_sale': line,
                    'description_ecommerce': DEDICATION_DESCRIPTION if key == DEDICATION[0] else DESCRIPTION,
                    'show_availability': True, 'available_threshold': 3,
                    # A painted jar is one piece: no orders beyond it. The dedication jar is painted on order.
                    'allow_out_of_stock_order': key == DEDICATION[0],
                    'torrepulia_oil_profile_id': profile.id or False,
                })
                if key == DEDICATION[0]:
                    product.attribute_line_ids = [
                        (0, 0, {'attribute_id': website._torrepulia_orci_attribute(
                            'orci_attribute_decoration', 'Disegno', [(value, False) for value in DECORATIONS]).id,
                            'value_ids': [(6, 0, self.env.ref(MODULE + '.orci_attribute_decoration').value_ids.ids)]}),
                        (0, 0, {'attribute_id': website._torrepulia_orci_attribute(
                            'orci_attribute_dedication', 'Dedica', [('La tua dedica', True)]).id,
                            'value_ids': [(6, 0, self.env.ref(MODULE + '.orci_attribute_dedication').value_ids.ids)]}),
                    ]
                website._torrepulia_xmlid(key, product)
                created = True
                # Each painted jar is one piece; the dedication jar is painted on order.
                warehouse = website.warehouse_id or self.env['stock.warehouse'].search(
                    [('company_id', '=', website.company_id.id)], limit=1)
                if product.is_storable and warehouse:
                    self.env['stock.quant'].with_context(inventory_mode=True).create({
                        'product_id': product.product_variant_id.id, 'location_id': warehouse.lot_stock_id.id,
                        'inventory_quantity': 1}).action_apply_inventory()
            if created:
                # The dedication card closes the Christmas grid, after the jars added later.
                dedication = self.env.ref(MODULE + '.' + DEDICATION[0])
                others = self.env['product.template'].with_context(active_test=False).search(
                    [('public_categ_ids', 'child_of', category.id), ('id', '!=', dedication.id)])
                dedication.website_sequence = max(others.mapped('website_sequence') or [0]) + 1
            if not self.env.ref(MODULE + '.menu_orci', raise_if_not_found=False):
                menus = self.env['website.menu'].search([('website_id', '=', website.id),
                                                         ('parent_id', '=', website.menu_id.id)])
                menu = menus.filtered(lambda m: (m.url or '').rstrip('/') == PAGE_URL)[:1]
                if not menu:
                    shop = menus.filtered(lambda m: (m.url or '').rstrip('/') == '/shop')[:1]
                    sequence = shop.sequence + 1 if shop else 15
                    # Room right after the shop: the entries after it move one step down.
                    for other in menus.filtered(lambda m: m.sequence >= sequence):
                        other.sequence += 1
                    menu = self.env['website.menu'].create({
                        'name': "Orci d'Autore", 'url': PAGE_URL, 'website_id': website.id,
                        'parent_id': website.menu_id.id, 'sequence': sequence})
                website._torrepulia_xmlid('menu_orci', menu)
            if not website.torrepulia_gift_order_by and date.today() <= date(2026, 12, 17):
                website.write({'torrepulia_gift_order_by': date(2026, 12, 17),
                               'torrepulia_gift_dedication_by': date(2026, 12, 13)})

    def _torrepulia_orci_photo(self, key):
        """The jar's catalogue photo, shipped with the module: same ivory set, same framing."""
        try:
            with file_open(PHOTOS % key, 'rb') as photo:
                return BinaryBytes(photo.read())
        except FileNotFoundError:
            return False

    def _torrepulia_orci_attribute(self, name, label, values):
        attribute = self.env.ref(MODULE + '.' + name, raise_if_not_found=False)
        if not attribute:
            attribute = self.env['product.attribute'].create({
                'name': label, 'create_variant': 'no_variant', 'display_type': 'radio',
                'value_ids': [(0, 0, {'name': value, 'is_custom': custom}) for value, custom in values]})
            self._torrepulia_xmlid(name, attribute)
        return attribute


def rewrite_page(env, url, change, label):
    """Apply change(root) -> bool to the saved page at url, in every language, keeping a disabled copy."""
    stamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    for website in env['website'].search([('torrepulia_theme_enabled', '=', True)]):
        view = env['website.page'].search([('url', '=', url), ('website_id', '=', website.id)], limit=1).view_id
        if not view:
            continue
        stored = dict(view._fields['arch_db']._get_stored_translations(view) or {})
        updated = {}
        for lang, arch in stored.items():
            root = etree.fromstring(arch.encode())
            updated[lang] = etree.tostring(root, encoding='unicode') if change(root) else arch
        if updated != stored:
            view.copy({'name': 'Before ' + label, 'active': False, 'arch_fs': False,
                       'key': '%s.before_%s_%s_%s' % (MODULE, re.sub(r'\W+', '_', label.lower()), view.id, stamp)})
            view.with_context(lang='en_US').write({'arch_db': StoredTranslations(updated), 'arch_fs': False, 'arch_updated': True})


def add_home_band(env):
    """The Orci d'Autore band goes into the saved home once, before the family section.

    A home that already has the band (or no family and no formats section to anchor it)
    is left alone. Afterwards the band is the owner's.
    """
    snippet = etree.fromstring(env.ref(MODULE + '.s_torrepulia_home_orci').arch_db.encode())[0]

    def change(root):
        if root.xpath('.//section[@data-snippet="s_torrepulia_home_orci"]'):
            return False
        family = root.xpath('.//section[@data-snippet="s_cinematic_2"]')
        formats = root.xpath('.//section[@data-snippet="s_torrepulia_bib_line"]') or root.xpath('.//section[@data-snippet="s_cinematic_5"]')
        if family:
            family[0].addprevious(copy.deepcopy(snippet))
        elif formats:
            formats[0].addnext(copy.deepcopy(snippet))
        else:
            return False
        return True
    rewrite_page(env, '/', change, 'home orci')


# The first images were stills from the painting video; the photos after the kiln replace them.
# old file -> (new file, width, height, alt or None to keep it)
NEW_MEDIA = {
    'orci/orci-tavola-512.webp': ('orci/orci-trio.webp', 960, 1200,
                                  "Tre orci dipinti a mano: un albero di Natale a spirale, il cuore con la scritta "
                                  "Ancora un filo d'olio per favore e il musetto di una renna"),
    'orci/orcio-filo-amore-512.webp': ('orci/home-filo-amore.webp', 600, 840,
                                       "Orcio con un cuore turchese e la scritta Ancora un filo d'olio per favore"),
    'orci/orcio-magia-natale-512.webp': ('orci/home-magia-natale.webp', 600, 840, None),
    'orci/orcio-musetto-rosso-512.webp': ('orci/home-musetto-rosso.webp', 600, 840, None),
    'clips/orci-dipinti-poster.webp': ('clips/orci-ramo-ulivo-poster.webp', 480, 600,
                                       "Una mano dipinge un ramo d'ulivo con le olive su un orcio bianco"),
}
# The videos show ceramic markers, not brushes.
NEW_WORDS = {'una pennellata alla volta': 'a mano libera, un tratto alla volta'}


# The first links went to the dedication section of the page: one step too many.
NEW_LINKS = {'#dedica': DEDICATION_URL, '#tp-orcio-dedica': DEDICATION_URL, PAGE_URL + '#dedica': DEDICATION_URL}


def link_dedication(env):
    """The dedication buttons of the saved page and home lead straight to the product's text field."""
    def change(root):
        changed = False
        for link in root.iter('a'):
            if link.get('href') in NEW_LINKS:
                link.set('href', NEW_LINKS[link.get('href')])
                changed = True
        return changed
    rewrite_page(env, PAGE_URL, change, 'orci dedication links')
    rewrite_page(env, '/', change, 'home orci dedication link')


# The home band names three jars under their arches.
NEW_NAMES = {'Musetto rosso': 'Renna sognante'}
# 8/12: the artist is only "an artist" until her own chapter; the family tie is left out.
ARTIST_WORDS = {
    'Li dipinge a mano un’artista amica della nostra famiglia, a mano libera, un tratto alla volta.':
        'Li dipinge a mano un’artista, un tratto alla volta.',
    ' amica della nostra famiglia': '',
}


def refresh_orci_details(env):
    """8/12: the new heart photo, the reindeer's name in the home band, the artist without the family tie."""
    website = env['website']
    for key in NEW_PHOTOS:
        product = env.ref(MODULE + '.' + key, raise_if_not_found=False)
        photo = website._torrepulia_orci_photo(key)
        if product and photo:
            product.image_1920 = photo
    langs = [code for code, _name in env['res.lang'].get_installed()]
    for key, *_ in ORCI + YEAR_ROUND + (DEDICATION,):
        product = env.ref(MODULE + '.' + key, raise_if_not_found=False)
        for lang in langs if product else ():
            localized = product.with_context(lang=lang)
            text = localized.description_ecommerce or ''
            if ' amica della nostra ' in text:
                localized.description_ecommerce = re.sub(r' amica della nostra\s+famiglia', '', text)

    def change(root):
        changed = False
        for name in root.xpath('.//*[contains(concat(" ", @class, " "), " tp-home-orci-name ")]'):
            if (name.text or '').strip() in NEW_NAMES:
                name.text = NEW_NAMES[name.text.strip()]
                changed = True
        for element in root.iter():
            for attribute in ('text', 'tail'):
                for old, new in ARTIST_WORDS.items():
                    value = getattr(element, attribute)
                    if value and old in value:
                        setattr(element, attribute, value.replace(old, new))
                        changed = True
        return changed
    rewrite_page(env, PAGE_URL, change, 'orci artist')
    rewrite_page(env, '/', change, 'home orci names')


def refresh_orci_media(env):
    """Swap the provisional stills and the wrong words in the saved page and home, where still untouched."""
    def change(root):
        changed = False
        for image in root.iter('img'):
            src = image.get('src') or ''
            if not src.startswith(MEDIA) or src[len(MEDIA):] not in NEW_MEDIA:
                continue
            path, width, height, alt = NEW_MEDIA[src[len(MEDIA):]]
            image.set('src', MEDIA + path)
            image.set('width', str(width))
            image.set('height', str(height))
            if alt:
                image.set('alt', alt)
            if image.get('data-tp-clip'):
                image.set('data-tp-clip', path.split('/')[-1][:-len('-poster.webp')])
            changed = True
        for element in root.iter():
            for attribute in ('text', 'tail'):
                value = getattr(element, attribute)
                for old, new in NEW_WORDS.items():
                    if value and old in value:
                        setattr(element, attribute, value.replace(old, new))
                        changed = True
                        value = getattr(element, attribute)
        return changed
    rewrite_page(env, PAGE_URL, change, 'orci photos')
    rewrite_page(env, '/', change, 'home orci photos')


class WebsitePage(models.Model):
    _inherit = 'website.page'

    def _get_response(self, request):
        """Visitors and search engines get the collection in the page (see the module docstring)."""
        response = super()._get_response(request)
        website = request.env.website
        if (not response or response.status_code != 200 or not website.torrepulia_theme_enabled
                or not request.env.user._is_public() or 'data-tp-orci-collection' not in (self.view_id.sudo().arch or '')):
            return response
        if hasattr(response, 'flatten'):
            response.flatten()
        html = response.get_data(as_text=True)
        if not PLACEHOLDER.search(html):
            return response
        content = str(website._torrepulia_orci_html())
        html = PLACEHOLDER.sub(lambda match: match.group(1) + content + match.group(2), html, count=1)
        # A new response: the one from super() may be the object kept in the page cache.
        headers = response.headers.copy()
        headers.pop('Content-Length', None)
        served = Response(headers=headers, mimetype=response.mimetype, status=response.status, response=[html])
        for name in ('_cached_view_id', '_cached_page'):
            if hasattr(response, name):
                setattr(served, name, getattr(response, name))
        return served


class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    torrepulia_gift_order_by = fields.Date(related='website_id.torrepulia_gift_order_by', readonly=False)
    torrepulia_gift_dedication_by = fields.Date(related='website_id.torrepulia_gift_dedication_by', readonly=False)
