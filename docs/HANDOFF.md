# Handoff Torrepulia: stato al 25/10/2026

Documento di ripresa per la prossima sessione di lavoro. Tutto il lavoro del 23-25/10 è su
`main` e deployato (ultimo: tema `20.0.3.26.0`). Versioni: tema `20.0.3.26.0`,
richieste `20.0.1.16.0`, richieste-tema `20.0.1.6.0`, campagne `20.0.1.9.0`.
Apertura pubblica prevista **entro fine ottobre 2026**. **Dal 25/10 la produzione è su
https://torrepulia.it** (spostata dall'utente; www → dominio senza www e http → https in 301,
CSS/JS in gzip). Il vecchio indirizzo http://212.227.88.91:10000/ non risponde più.
**Da sistemare:** canonical, `og:url`, `og:image` e la sitemap in robots.txt escono in
`http://`: Odoo non sa di essere dietro HTTPS. Servono `proxy_mode = True` in `odoo.conf`,
il dominio del sito `https://torrepulia.it` (Website → Impostazioni → Dominio) e
`web.base.url` = `https://torrepulia.it` con `web.base.url.freeze` = True.

## 8/12: modalità richiesta allineata al tema (richieste 1.20.0, richieste-tema 1.13.0)

- **Sintomo:** passando il sito in modalità `request` lo shop tornava alla griglia nativa (in produzione
  impostata a lista: miniature minuscole, colonne sbilanciate) e gli orci rientravano tra i formati; lo
  snippet rosa della home usava un template a parte (`request_formats`) senza stato del formato né prezzo al
  litro e con "Consigliato" doppio (nastro nativo + badge).
- **Ora:** le righe dello shop restano in ogni modalità; in `request` la colonna dell'azione mostra
  `request_card_controls` (variante, quantità, "Aggiungi alla richiesta"; prezzi nascosti se
  `torrepulia_request_show_prices` è spento) — template `request_shop_rows`. Lo snippet rosa usa
  `cinematic_formats` del tema anche in `request` (`request_cinematic_formats`): cambia solo l'azione dei
  formati non in prenotazione; il nastro nativo compare solo se non ripete un badge
  (`_torrepulia_request_ribbon`). `request_formats` eliminato; `request_promoted` resta.
- **Spedizione gratuita** (come nel carrello normale): barra e "Ti mancano X…" / "La spedizione è gratuita."
  nel cassetto "La tua richiesta", nel pannello "Aggiunto alla richiesta" (legge `/torrepulia/request/preview`)
  e nel riepilogo della richiesta (il riepilogo della prenotazione l'aveva già). Helper JS `freeShipping` in
  `request_drawer.js`; lato server `free_shipping_reached` in `_request_review_shipping`.
- Locale: provato in `request` e riportato in `hybrid` (scelta dell'utente).

## 25/10 sera: SEO e monitoraggio (tema 3.27.0-3.28.0)

- **/llms.txt** (nativo in Odoo 20, campo `website.llms_txt`, Impostazioni → "Edit llms.txt"): la
  migrazione 3.27.0 lo scrive una volta sola se vuoto (`_torrepulia_llms_txt`, testo in
  `data/llms.txt` con fatti, formati, prenotazione, spedizione dal campo del sito, pagine e contatti
  dall'azienda; niente prezzi né analisi 2024). Poi lo modifica l'utente.
- **Dati strutturati:** Organization con ragione sociale, descrizione, email, telefono, indirizzo e
  social (`sameAs`) dell'azienda; prodotti con `brand` (nome del sito) e descrizione di ripiego.
- **robots.txt e sitemap in https (tema 3.28.0):** la VM usa un suo `odoo.conf` (il `proxy_mode = True`
  messo in `config/odoo.conf` non arriva) e l'utente non ha accesso alla VM. `controllers/crawlers.py`
  riscrive `http://<dominio>/` in `https://<dominio>/` in robots.txt e sitemap quando il dominio del
  sito è https e la richiesta arriva in http dallo stesso host. Diventa inutile (senza danni) quando
  sulla VM ci saranno `proxy_mode = True` e `X-Forwarded-Proto https` da Apache.
- **A cura dell'utente:** GA4 (ID G-… in Sito web → Impostazioni → Google Analytics, il consenso c'è
  già; prima completare la cookie policy), Search Console (proprietà Dominio già valida se verificata
  via DNS; altrimenti file HTML nel campo "Google Search Console"), invio della sitemap
  `https://torrepulia.it/sitemap.xml`, descrizioni delle 4 categorie shop (oggi senza).

## 25/10 notte: piano SEO/prestazioni (tema 3.29.0, richieste-tema 1.7.0, campagne 1.10.0)

Dall'audit di torrepulia.it del 25/10 (misure con curl e Playwright; PageSpeed senza quota).
- **Dati prodotto:** i formati della campagna aperta escono `PreOrder` (Odoo diceva `OutOfStock`);
  `shippingDetails` dal corriere pubblicato a prezzo fisso (gratis sopra la soglia `free_over`,
  destinazione dai paesi del corriere o IT, 0-1 + 1-3 giorni, niente tempi per le prenotazioni);
  `hasMerchantReturnPolicy` 14 giorni sull'Organization (`models/seo.py`).
- **Indirizzi prodotto senza codice interno:** `ir.http._slug` con `display_default_code=False` sul
  sito Torrepulia (`/shop/la-regina-6-bottiglie-7` al posto di `/shop/larg6bt500-…-7`; il vecchio
  indirizzo arriva comunque per ID). La migrazione aggiorna i 301 del vecchio sito che puntavano al
  prodotto (`_torrepulia_refresh_product_redirects`, solo se il target è ancora quel prodotto).
- **Categorie con un solo prodotto:** `noindex` (`views/shop_templates.xml`) e fuori dalla sitemap
  (`_enumerate_pages` in `models/seo.py`); tutte le categorie hanno una descrizione di ripiego.
- **Hero su telefono:** due ritagli verticali (`hero-foglie-portrait-648/1080.webp`, 61 e 88 KB al
  posto dei 187 KB del 1920, tagliati al 65 % come l'`object-position`), `<source media>` aggiunti
  alla home salvata (`add_portrait_hero`, backup `before_portrait_hero_*`). Paesaggio di chiusura
  ricompresso (531 → 233 KB, stesso nome). Logo dell'header `loading="eager"`.
- **Prenotazione nell'HTML:** `website.page._get_response` (campagne, `models/page.py`) mette i
  formati nella pagina per i visitatori anonimi a ogni visita (anche dalla cache); la pagina salvata
  e la cache tengono il segnaposto, il JS ricarica come prima. Contenuto da `campaign_content()`
  in `controllers/campaign.py`, lo stesso dell'endpoint JSON.
- **/olio-nuovo** → 301 `/prenotailtuoolio` (creato da `_install_request_campaign_pages`).
- **Profilo sensoriale delle schede** (campo prodotto, richieste-tema 1.7.0): i testi con "appena
  colta", erba, grano o "fruttato medio" passano alle parole del 25/10; il vecchio testo resta come
  nota nel chatter del prodotto.
- Verificato: sulla scheda in prenotazione l'unica azione visibile è "Prenota l'olio nuovo".
- **A cura dell'utente:** certificato HTTPS anche per `www.torrepulia.it` (oggi errore di nome sul
  certificato); termini di vendita con caratteri rovinati ("propriet�") e 10.1 (10 giorni) contro
  10.2 (14 giorni); Merchant Center, Profilo dell'attività Google, metodi di pagamento online.

## 26/10: conversione (tema 3.30.0, richieste-tema 1.8.0, campagne 1.11.0)

- **Spedizione gratuita nel carrello:** sotto il totale "Ti mancano X € per la spedizione gratuita"
  con barra, oppure "La spedizione è gratuita." (`cart_free_shipping` su `website_sale.total`, che
  Odoo rigenera a ogni modifica del carrello; `sale.order._torrepulia_free_shipping`, stesso corriere
  dei dati strutturati e stesso importo del checkout).
- **Conversioni** (`static/src/js/conversions.js`): sulla ricevuta della richiesta/prenotazione
  `generate_lead` per GA4 e `Lead` per il Pixel (marcatore `data-tp-conversion` in richieste-tema);
  sulla conferma d'ordine `Purchase` per il Pixel (GA4 ha già `purchase` dal tracking nativo di
  Odoo, insieme a view_item, add_to_cart, view_cart, begin_checkout). Una volta per riferimento
  nella scheda del browser; il Pixel parte solo dopo il consenso.
- **FAQ della prenotazione** nel contenuto della campagna (sei domande, giorni dalla campagna e
  spedizione dal campo del sito). **Da far verificare all'utente** la risposta "Filtrato o non
  filtrato?" (velato, gusto più pieno, da consumare nei primi mesi).
- Sitemap rigenerata e inviata, termini corretti dall'utente (26/10). I "caratteri rovinati"
  segnalati il 25/10 erano un errore di lettura della console: il file era in UTF-8 corretto.

## 26/10 sera: cookie policy e Merchant Center (tema 3.31.0, campagne 1.12.0)

- **Consenso verificato in locale con ID di prova:** con la barra attiva Odoo blocca gtag.js e il
  Pixel fino ad "Accetta" (`block_third_party_domains`); prima del consenso solo `session_id`,
  `frontend_lang`, `tz`; dopo `_ga`, `_ga_<ID>` (400 giorni), `website_cookies_bar` (180 giorni).
  `conversions.js` non manda né salva nulla senza il consenso registrato nel cookie della barra.
- **Cookie policy riscritta** (`docs/source/cookie-policy.html`, migrazione `recopy_cookie_policy`
  solo se la pagina ha ancora il vecchio testo con "Internet Explorer", backup
  `before_cookie_policy_*`): titolare, scelta e revoca ("Preferenze cookie"), tabelle dei cookie
  tecnici, di statistica (GA4) e di marketing (Pixel, utm_*), fornitori, Data Privacy Framework,
  browser, diritti. Titoli `h2` delle pagine legali a misura di lettura.
- **Preordini per Merchant Center:** campo campagna "Consegna prevista dal" (`delivery_from`) →
  `availabilityStarts` nell'offerta; politica di reso con `returnFees` a carico del cliente (10.3).
- **Da rivedere con chi ha scritto i termini:** 10.4 esclude le spese di spedizione dal rimborso e
  rimborsa entro 30 giorni; il Codice del Consumo (art. 56) chiede la consegna standard inclusa ed
  entro 14 giorni. Privacy Policy da rifare (generica: cita widget Facebook/YouTube/Maps non usati,
  non cita il Pixel né basi giuridiche e conservazione).

- **Feed Merchant Center** (nativo Odoo 20, `/gmc.xml`, `models/product_feed.py`, tema 3.32.0): sul
  sito Torrepulia i formati della campagna escono `preorder` con `availability_date` (da "Consegna
  prevista dal", ora di Roma), `brand` = nome del sito, descrizione di ripiego come la scheda.
  Attivazione: Sito web → Impostazioni → "Google Merchant Center" → feed con URL e token da dare
  a Merchant Center.
- **Termini 10.4 e Privacy Policy (tema 3.33.0):** il 10.4 segue l'art. 56 del Codice del Consumo
  (rimborso con consegna standard inclusa, entro 14 giorni, stesso mezzo di pagamento, trattenuta
  fino al rientro dei Prodotti), riscritto solo se ha ancora "ECCEZIONE delle spese di spedizione"
  (`retext_refund_clause`, backup `before_refund_clause_*`). Privacy Policy dai trattamenti reali
  (ordini, prenotazioni, contatti, area personale, avviso di disponibilità, GA4/Pixel con consenso,
  log), conservazione, destinatari (IONOS SE, Zoho EU, corrieri, banca, commercialista), diritti
  (`recopy_privacy_policy`, solo sul vecchio modello "Questa Applicazione raccoglie").
  **Da confermare dall'utente:** conservazione di prenotazioni non concluse e richieste (12 mesi,
  scelta nostra); GA4 a 14 mesi va impostato in Analytics. Restano da far rivedere nei termini:
  10.2 (raccomandata obbligatoria: l'art. 54 ammette qualsiasi dichiarazione esplicita), 10.5
  (decadenza totale: l'art. 57 prevede solo la responsabilità per la diminuzione di valore), 10.6.
- **Test locali lenti:** il `odoo.conf` del container ha `dev_mode = reload,qweb,xml` (template
  ricompilati a ogni richiesta) e il PC ha poca RAM libera: le schede prodotto nei test arrivano a
  10-14 s e superano il timeout di `url_open` (12 s) in modo intermittente. La CI non esegue i test
  Torrepulia (solo moduli dummy). In produzione la scheda risponde in circa 0,55 s.

## 26/10 notte: formati a righe che si aprono (tema 3.34.0, richieste-tema 1.9.0)

Decisione dell'utente (soluzione A): ogni formato è una riga a fisarmonica (`.format-row`:
pulsante `aria-expanded` + pannello `data-summary` subito sotto) con il suo pulsante Prenota /
Acquista, la nota (nessun anticipo o spedizione) e "Dettagli"; una sola riga aperta, la prima
aperta all'arrivo; niente pulsante unico in fondo. Lo stato comune a tutti i formati
(`mc-formats-state`) compare una volta sopra la lista, sulla riga solo se gli stati differiscono.
Telefono: foto grande nascosta (bastano le miniature). Desktop: foto ferma accanto alla lista
(`position: sticky`). Stessa struttura nella modalità solo richieste (`request_formats`). Sulla
scheda prodotto (`mc-product-formats`) le righe restano link e i pannelli nascosti.

## 26/10 notte: pagina di prenotazione (richieste 1.17.0, richieste-tema 1.10.0, campagne 1.13.0)

- **Ancora sul formato:** `_torrepulia_preorder_product_url` restituisce
  `/prenotailtuoolio#tp-format-<template>` (home, shop, scheda prodotto); la card ha quell'id, il JS
  la segna `is-chosen` (segnale d'arrivo, sparisce al primo +/−), la porta in vista una volta e dà il focus
  al suo "+"; poi sono incorniciate (`has-quantity`) le card con almeno una confezione.
  Menu "Olio nuovo" e fascia dello shop restano senza ancora.
- **Barra di completamento** (`tp-campaign-dock`) a tutte le larghezze, non più solo su telefono:
  compare al primo "+", sparisce quando il modulo è in vista.
- **FAQ dopo il modulo:** template `campaign_faq` in un contenitore proprio
  (`data-campaign-faq`, aggiunto una volta alle pagine salvate da `replace_legacy`, riempito lato
  server come i formati e dall'endpoint `faq_html`); link "Hai dubbi?" sotto "Come funziona".
  Grafica: due colonne su desktop (titolo e contatti dell'azienda, domande), "+" che diventa "×".
- **Riepilogo con i totali:** prodotti, spedizione (o "Gratuita"), "Ti mancano X € per la
  spedizione gratuita" con barra, totale alla conferma d'ordine; "Totale da pagare oggi: 0,00 €"
  resta. Aggancio `_request_review_shipping` (richieste, vuoto) compilato da richieste-tema con il
  corriere di `_torrepulia_shipping_carrier`; la nota di spedizione del sito si nasconde quando
  ci sono le cifre.

## 27/10: richiesta di recensione (tema 3.35.0)

- Su "Richiedi valutazioni" di Odoo (Sito web → Impostazioni, sezione Shop), `models/reviews.py`: sul
  sito Torrepulia i giorni contano dall'ultima consegna al corriere completata (`picking_ids.date_done`,
  finestra di 14 giorni), non dalla data dell'ordine; flag `torrepulia_review_sent`; gli ordini
  Torrepulia sono marcati `is_rating_email_sent` prima del passaggio nativo, che resta per gli altri
  siti. Email `mail_order_review` (corpo `mail_order_review_body`, stessa cornice delle email d'ordine):
  "Com'è La Regina?", pulsante Google (campo "Link recensioni Google"), "Valuta" per ogni formato se le
  recensioni sulle schede sono attive, aiuto in caso di problemi, una sola email per ordine.
- Migrazione: modello Torrepulia al posto di quello di Odoo, ritardo 5 → 7 giorni; paragrafo
  "Richiesta di recensione" nella privacy policy (legittimo interesse, opposizione rispondendo).
- **A cura dell'utente:** spuntare "Richiedi valutazioni" (accende anche le recensioni con stelle
  sulle schede) e incollare il link del Profilo dell'attività su Google ("Chiedi recensioni").

## 27/10: recensioni nello stile del sito e prima guida del blog (tema 3.36.0-3.37.0)

- **Recensioni sulle schede** (portal chatter in shadow DOM): `static/src/xml/reviews.xml` nel pacchetto
  `portal.assets_chatter` (testi italiani, stato vuoto "Ancora nessuna recensione" al posto di 0 e barre
  vuote, "Accedi per scrivere una recensione"), `scss/reviews_chatter.scss` in
  `portal.assets_chatter_style` sotto `:host(.tp-chatter)`; `js/reviews.js` mette la classe sull'host solo
  sul sito Torrepulia. I testi OWL valgono per tutto il database (Odoo 20 non li traduce). Per scrivere
  una recensione sul sito serve l'accesso: la via principale resta Google.
- **Blog** (`website_blog` installato dall'utente, ora dipendenza del tema; in produzione si chiama
  "Radici d'olio", `/blog/radici-d-olio-1`): `views/blog.xml` traduce "On this page"/"Table of contents",
  `scss/blog.scss` lo stile di lettura (titoli Caslon, riquadro "In breve", invito ai formati, fonti).
- **Prima guida** "Come conservare l'olio extravergine di oliva" (`docs/source/guida-conservare-olio.html`,
  `models/guides.py`, migrazione 3.37.0): creata **non pubblicata**, una volta sola (xmlid
  `blog_post_storage_guide`), poi è dell'editor. Fonti: COI/CBPS/Doc. n. 1 (2020), Reg. UE 2022/2104 e
  1169/2011, L. 9/2013 art. 7, studi Bari 2025, Ioannina 2019/2020, Perugia 2026, Barcellona 2023,
  rassegna 2023 sulla filtrazione. Copertina `uliveto-file-1920.webp`.
- **A cura dell'utente:** rileggere e pubblicare la guida; decidere se tenere "Blog" nel menu principale
  (aggiunto dal modulo) o spostarlo nel footer, e con che nome.

## 27/10 (giorno): guide pubblicate e collegate (tema 3.38.0-3.43.0, richieste-tema 1.11.0, campagne 1.14.0)

- **Menu e footer:** "Blog" nascosto dal menu (`torrepulia_navigation_hidden`, reversibile), "Guide
  all'olio" nel footer (gruppo L'olio) solo con almeno una guida pubblicata.
- **Prima guida** pubblicata dall'utente; titolo/descrizione SEO entro 60/160 caratteri (3.38.0).
  Collegata da /l-olio ("Il confezionamento", 3.39.0) e dalle schede in "Spedizione e conservazione".
- **Seconda guida** "Olio filtrato o non filtrato" (`docs/source/guida-filtrato-non-filtrato.html`,
  xmlid `blog_post_filter_guide`, 3.40.0), pubblicata dall'utente. Fonti: rassegna Tuscia 2023,
  Barcellona 2023, Firenze 2020, Castilla-La Mancha 2006, Molise 2021, COI (conservazione e metodo
  sensoriale Rev. 11), Reg. UE 1308/2013. Collegata dalla prima guida e dalle FAQ della prenotazione
  (3.41.0). Sezione "Come filtriamo noi: il filtro a cartoni" con le foto del frantoio dell'utente e
  lo schema `static/src/cinematic/guides/filtro-cartoni-schema.svg` (3.43.0, `guida-filtro-cartoni.html`).
- Fatti dell'utente: non filtrato solo in campagna, su richiesta, in latta e Bag in Box, si chiede
  dalla prenotazione; filtrato tutto l'anno con filtro a cartoni (pressa MORI-TEM). Didascalie foto
  lasciate generiche su richiesta.
- "Read next" del riquadro consigliato tradotto in "Leggi anche" (3.42.0).
- Le migrazioni sulle guide toccano solo il testo originale: le modifiche dall'editor restano.

## 5/12: Orci d'Autore (tema 3.55.0–3.57.0, richieste-tema 1.12.0), solo in locale, non committato

- **Pagina `/orci-d-autore`** (seme `orci` in `data/pages.xml`, sezioni in `views/snippets/s_orci.xml`, stile
  `scss/orci.scss`): apertura, collezione, come nascono (clip `orci-dipinti` dal video dell'utente), dedica,
  bomboniere (→ /contactus). La collezione è un segnaposto `data-tp-orci-collection` riempito a ogni visita
  dal server per i visitatori (`models/orci.py`, `website.page._get_response`) e da `js/orci.js` per chi è
  collegato (il Builder non salva mai prezzi o giacenze).
- **Prodotti** (migrazione 3.55.0, `_torrepulia_install_orci`, una volta sola): categoria shop "Orci d'Autore",
  8 orci a 29,90 € e "Parole d'Olio, con la tua dedica" a 34,90 € (attributi senza varianti "Disegno" e
  "Dedica" a testo libero; non a magazzino, si dipinge su ordine). **Creati pubblicati (prezzi confermati
  dall'utente il 7/12), con foto e un pezzo ciascuno.** Collegati alla carta "Raccolto 2026".
- Voce di menu "Orci d'Autore" dopo lo Shop; in /shop gli orci escono dalle righe dell'olio e c'è una fascia
  che porta alla pagina; tolta la barra categorie nativa. Etichette sulle card: "Pezzo unico", "Ultimi N",
  "Esaurito". Per gli orci niente "Prenota il nuovo raccolto".
- **Date di Natale** (Impostazioni → eCommerce → "Torrepulia — Orci d'Autore"): 17/12 per tutti, 13/12 per la
  dedica; la nota sparisce da sola dopo la data.
- Artista **anonima** ("un'artista amica della nostra famiglia"). Foto provvisorie: fotogramma e clip dal video
  in `../Orci`; la foto "Immagine ChatGPT" non va usata (testo sbagliato sull'orcio). In locale le schede hanno
  ritagli del video e giacenze di prova, solo nel database locale.
- **Fascia in home** (tema 3.56.0, `add_home_band`, una volta sola, backup `before_home_orci_*`): sezione
  `s_torrepulia_home_orci` prima di "Prima dell'olio, una famiglia". "Un regalo che resta.", tre orci in nicchie
  ad arco su una mensola (quello centrale più grande), ingresso legato allo scroll solo in CSS
  (`animation-timeline: view()`, niente con "riduci movimento"), sollevamento al passaggio del mouse. Foto: vedi 7/12.
- **7/12, foto dopo la cottura** (tema 3.57.0, `refresh_orci_media` + `_torrepulia_install_orci`, backup
  `before_orci_photos_*`): le foto con lo sfondo tolto dall'utente (`../Orci/Edited`) sono ricomposte tutte uguali
  (fondo avorio, ombra d'appoggio, 1200×1500, `static/src/cinematic/orci/cards/<chiave>.webp`) e caricate da
  sole sui prodotti senza foto. Apertura e fascia dello shop: `orci-trio.webp`; archi in home: `home-*.webp`;
  "Come nascono": clip `orci-ramo-ulivo` (dal video del ramo d'ulivo). Testo: "a mano libera, un tratto alla
  volta" (sono pennarelli per ceramica, non pennelli). Scartate le foto con sfondi generati dall'IA (candela,
  finestra) e i video mossi o bruciati. Le mani dell'artista nei video vanno bene (decisione dell'utente).
- 3 orci nuovi (nomi approvati): "Auguri d'oro" (Natale), "Rami d'ulivo" e "Torrepulia" nella sottocategoria
  **"Tutto l'anno"**, che sulla pagina ha un suo gruppo sotto la collezione di Natale. **Un pezzo per orcio**:
  la creazione mette 1 a magazzino e vieta gli ordini oltre la giacenza (tranne la dedica, dipinta su ordine).
  La card della dedica chiude la griglia di Natale (primo piano della scritta, non un altro orcio).
- **8/12, dedica in un clic** (tema 3.58.0, `link_dedication`, backup `before_orci_dedication_links_*` e
  `before_home_orci_dedication_link_*`): "Scrivi una dedica" (home), "Scrivi la tua dedica" e "Crea il tuo orcio"
  (pagina) portano a `/orci-d-autore/dedica`, che reindirizza all'orcio con dedica pubblicato + `#scrivi-dedica`;
  `js/orci.js` mette il cursore nel campo "Dedica" (website_sale riscrive l'indirizzo e toglie il cancelletto: si
  legge l'indirizzo d'arrivo da `performance.getEntriesByType('navigation')`). Senza orcio con dedica pubblicato:
  `/orci-d-autore#dedica`. Anche "Scrivi la dedica" sulla card ha `#scrivi-dedica`.
- **8/12, ritocchi** (stessa migrazione 3.58.0, `refresh_orci_details`, backup `before_orci_artist_*` e
  `before_home_orci_names_*`): nuova foto del cuore turchese (`Orci/Bottiglia d'olio in ceramica con cuore
  turchese.png`; il cuore della prima era rovinato) per "Un filo d'amore", per la dedica (primo piano), per la
  nicchia in home e per il trio; "Musetto rosso" diventa **"Renna sognante"** (prodotto rinominato solo se il nome è
  ancora quello vecchio, e il nome sotto la nicchia in home); tolto "amica della nostra famiglia" da pagina e schede:
  resta solo "un'artista", in attesa di un capitolo dedicato a lei. Test: 8 in `tests/test_orci.py`.
- **7/12: in produzione** (merge di `feat/orci-d-autore` su `main`). Test: `tests/test_orci.py` (6 test, verdi in locale; il primo
  giro subito dopo `-u` può andare in timeout HTTP mentre si compilano gli asset, il secondo passa).

## 4/12: prenotazioni respinte da Cloudflare Turnstile (richieste 1.19.0)

- **Sintomo:** su /prenotailtuoolio l'invio rispondeva 422 "La verifica umana di CloudFlare non è
  riuscita." (`missing-input-response`: token assente). /contactus e /la-tua-richiesta funzionavano.
- **Causa:** il modulo della pagina di prenotazione è caricato dopo l'apertura della pagina
  (`data-review-lazy`, `review.js`) e Odoo 20 avvia le interazioni solo su ciò che c'è al
  caricamento: `TurnstileCaptcha` (`form[data-captcha]`) non partiva, quindi niente widget e niente
  token. Il guasto c'è da quando l'utente ha attivato Turnstile (`website_cf_turnstile`).
- **Correzione:** `review.js` avvia le interazioni native sul markup inserito (e le ferma alla
  chiusura); l'invio si ferma con "Completa la verifica di sicurezza prima di inviare." anche quando
  il widget c'è ma il token manca (es. subito dopo il reset che segue un errore).
- **Verifica in produzione senza invii:** `form[data-tp-review-form] .s_turnstile_container` deve
  esistere su /prenotailtuoolio dopo il caricamento del modulo (prima: 0).
- Il login `/web/login` chiede Turnstile a ogni accesso con password (`_should_captcha_login`), anche
  per lo staff: chi non vede passare il widget non entra.

## 5/11 pomeriggio: guida alla Peranzana e titolo della guida all'olio nuovo (tema 3.54.0)

- **Search Console (5/11):** "olio torremaggiore" e "olio peranzana torremaggiore" hanno 44 impressioni e
  5 clic; "quanto costa l'olio nuovo quest'anno" ha 41 impressioni e 0 clic.
- **Quarta guida** "La Peranzana: l'oliva di Torremaggiore e dell'Alto Tavoliere"
  (`docs/source/guida-peranzana.html`, xmlid `blog_post_peranzana_guide`), creata e **pubblicata dalla migrazione** (l'utente l'ha riletta in locale e ha chiesto di pubblicarla).
  Fonti solo ufficiali o scientifiche: disciplinare DOP Dauno (valori dell'Alto Tavoliere verificati sul testo:
  Peranzana ≥80%, acidità ≤0,6, perossidi ≤12, polifenoli ≥100 ppm, molitura entro 3 giorni, brucatura),
  documento unico e regolamento dell'Oliva Alta Daunia DOP (ottobre 2026), catalogo COI, Molecules 2026,
  Foods 2022. Il legame con i di Sangro è raccontato come tradizione. Il nostro olio non viene presentato
  come DOP (la raccolta con l'abbacchiatore non è brucatura). Nuovo segnaposto `__NEW_OIL_GUIDE_URL__`.
- **Guida all'olio nuovo:** meta title "Olio nuovo 2026: quanto costa, quando arriva, perché pizzica",
  sostituito solo se il gestore non l'aveva cambiato (`refresh_guide_meta`).
- **Verifica dopo il deploy:** la guida alla Peranzana è online e compare in /blog.

## 5/11: estrazione a 21 °C e analisi 2026 (tema 3.53.0)

- **Estrazione a freddo a 21 °C** (deciso dall'utente il 5/11, prima "sotto i 27 °C"): file del tema
  (`home_copy.PROCESS`, `cinematic.xml`, `s_production_process.xml`, guida olio nuovo) e, con
  `extraction_at_21_everywhere`, viste attive, articoli del blog, descrizioni prodotto e `llms.txt`.
  La frase della guida sul **limite di legge** («estratto a freddo» riservato agli oli ottenuti sotto i
  27 °C) resta: ha un'altra formulazione e la regex non la tocca.
- **Analisi del raccolto 2026** (rapporto del frantoio del 4/11/2026, `static/src/docs/rapporto-di-prova-raccolto-2026.pdf`):
  acidità 0,14 %, perossidi 4,71, K232 1,84, K270 0,12, ΔK 0,00, acido oleico 70,64 %, polifenoli totali
  505 mg/kg, tocoferoli totali 285 mg/kg (alfa 273), esteri etilici 6,53 mg/kg. `add_analysis_2026` crea la
  carta "Raccolto 2026" (o riempie una carta 2026 vuota) e ci collega i formati che erano sulla carta 2024 o
  senza carta; una carta 2025 messa dall'utente resta. /l-olio la mostra da sola (`_torrepulia_published_analysis`).
  Il rapporto viene da un analizzatore rapido in frantoio (XDS Rapid Liquid Analyzer): la nota
  `analysis_note` è lasciata vuota, la scrive l'utente se vuole.
- **Video del 4/11** (`Social/olio-nuovo-2026/`): `Video.mov`, `Video_1.mov` (olive nel cassone dal basso,
  320×568) e `olio_separatore_2026.mp4` (separatore in campo largo, 464×832). Il separatore **non** sostituisce
  la clip `olio-frantoio` del sito: risoluzione più bassa, sfondo con piastrelle, portarotoli e panno, giallo
  più acceso. Usati nel Reel `reel-raccolto-2026.mp4` (`monta_reel_raccolto.py`). Servono gli originali dal
  telefono per una qualità piena.

## 1/11: errore 500 con il carrello pieno (tema 3.52.0)

- Trovato nel collaudo dei flussi, era già in produzione: un visitatore con un prodotto nel
  carrello riceveva 500 su tutte le pagine in cache (Home, La famiglia, L'olio, Territorio,
  Contatti, Prenota). `website_sale` riscrive nella pagina in cache il
  `<sup class="my_cart_quantity">` dell'header; il tema aveva uno `<span>` e la regex non trovava
  nulla. Ora l'header ha il `<sup>` con `data-order-id` (come Odoo: le pagine con il conteggio di
  un visitatore non entrano in cache) e il CSS ne annulla l'allineamento da apice. La migrazione
  3.52.0 (`cart_count_for_the_cache`) aggiorna anche la copia dell'header salvata dal Builder.
- Collaudo nel browser in locale (Playwright): visita senza bozze, carrello normale, prenotazione
  su /prenotailtuoolio fino alla conferma, nuova selezione svuotata con "−", /contactus respinto
  entro 3 secondi e accettato dopo.

## 1/11: bozze richieste e spam dei moduli (richieste 1.18.0, tema 3.51.0)

- **Bozze:** prima ogni visita a una pagina col selettore (anche i bot di Google) creava una
  bozza vuota. Ora la lettura non crea nulla: la bozza nasce al primo prodotto (payload con
  `selection_id: null` e revisione 0); un tentativo ripetuto dopo l'invio non la ricrea
  (`operation_id` già usato). Dopo l'invio non si prepara più una bozza vuota. Le bozze svuotate si
  cancellano dopo 24 h (`EMPTY_DRAFT_HOURS`), quelle con prodotti dopo i giorni d'impostazione;
  la migrazione 1.18.0 elimina subito le vuote. "Richieste website" si apre filtrata su "Inviate".
- **Spam da /contactus** (76 lead con nomi a caso, 1/11): il modulo non aveva captcha e Odoo non
  chiede il CSRF ai visitatori. `js/form_guard.js` aggiunge `tp_human=1` 3 secondi dopo
  l'apertura della pagina; senza, `_handle_website_form` del tema non crea la lead.
  **A cura dell'utente:** modulo Cloudflare Turnstile (`website_cf_turnstile`) con le chiavi in
  Impostazioni → Sito web; eliminare le lead di spam.
- Test in locale: alcuni test HTTP vanno in timeout (12 s) per la lentezza del PC, anche sul
  codice precedente; fa fede la CI.

## 1/11: olio ai colori originali (tema 3.50.0)

- Il video verde e il filo d'olio ricolorato sembravano fluo sul telefono: tornano ai colori
  originali. Clip rinominata `olio-frantoio` (cache del browser), foto `process-bottling`;
  i file `olio-verde*` e `process-bottling-verde*` sono eliminati. Migrazione
  `original_oil_colours` su tutte le viste, backup compresi.

## 31/10: foto e video della raccolta 2026 (tema 3.49.0, campagne 1.15.0)

- **Clip** (`static/src/cinematic/clips/`, MP4 H.264 + poster webp): `olio-verde` (WhatsApp
  13.17.07, olio dal separatore, 4:5, ricolorato verso il verde con `hue=h=12:s=0.9` perché
  WhatsApp lo aveva spinto sul giallo, 180 KB) e `raccolta-michele` (originale IMG_9966.MOV 1080p,
  papà Michele con l'asta, 3:2 960x640, 7 s, 1,8 MB). La pagina salva un
  `<img data-tp-clip="nome">` col poster; `js/clips.js` la trasforma in video muto in loop solo
  se visibile, mai con "riduci movimento" o risparmio dati, con pulsante pausa.
- **Dove:** /prenotailtuoolio apertura = olio-verde (campagne, `harvest_clip`, una volta sola:
  flag `harvest_clip_v1`); /l-olio: foto d'apertura `chioma-carica`, foto del processo =
  raccolta-michele, passo "La raccolta" = `olive-cassone` (olive col guanto), passo "La molitura" = olio-verde,
  passo "Il confezionamento" = `process-bottling-verde` (filo d'olio ricolorato come il video);
  /aboutus: una foto 4:5 in cima a ogni capitolo (`tp-about-chapter-photo`): 1945
  `ulivo-secolare-bn` (FOT_9639 in bianco e nero), 1980 `michele-raccolta`, 2020
  `franco-raccolta` (Franco di spalle); fascia stagione dello shop = `mani-olive`; guida olio
  nuovo, "Perché è amaro" = `olive-ramo` (foto 246651144).
- Migrazione `20.0.3.49.0`: sostituisce solo foto del tema, mai `/web/image/...` caricate dal
  gestore; copia di backup della vista.
- Locale: Odoo era lentissimo (RAM del PC quasi esaurita, log debug, `--dev=xml`). Si avvia
  più leggero con `ODOO_LOG_LEVEL=info ODOO_DEV_MODE=reload docker compose up -d odoo` da
  `torrepulia-20-local-dev`.
- **Molitura entro 6 ore** (non più 8), deciso dall'utente il 31/10: file del tema, richieste,
  campagne, guida, llms.txt; nel database `six_hour_milling` (viste attive, articoli del blog,
  `website.llms_txt`; i backup inattivi restano come sono).
- Michele Leone è il padre di Franco e Salvatore e titolare dell'azienda.
- **Da fare a mano in produzione:** /l-olio, passo "La raccolta" ha ancora la foto caricata dal
  gestore (`/web/image/.../process-harvest.webp`): sostituirla dal Builder con `olive-cassone-1600`.
- **Campagne 1.16.0:** su richiesta dell'utente la foto caricata in testata a /prenotailtuoolio
  (`olive-cassone`) diventa il video olio-verde, una volta sola (flag `harvest_clip_owner_v1`).

## 30/10: piano editoriale da Google Trends e terza guida (tema 3.46.0)

- **Google Trends** (export dell'utente in `../Google_Trends_Report`, Italia, 5 anni): "olio nuovo"
  ha il picco tra ottobre e novembre (ottobre 2026 = 100, il massimo) ed è quasi a zero da gennaio ad
  agosto; "polifenoli" resta tra 35 e 75 tutto l'anno; conservazione, frittura e prezzo
  dell'extravergine sono quasi a zero al confronto. Scaletta: 1) olio nuovo (ora), 2) polifenoli,
  cosa sono e dove si trovano (dicembre-gennaio), 3) polifenoli nell'olio e analisi (febbraio),
  4) sezione "olio appena spremuto" nella guida alla conservazione.
- **Terza guida** "Olio nuovo: quando arriva, perché pizzica e quanto costa"
  (`docs/source/guida-olio-nuovo.html`, xmlid `blog_post_new_oil_guide`, migrazione 3.46.0), creata
  non pubblicata. Nome senza anno (l'indirizzo resta valido ogni stagione), anno nel titolo SEO.
  Fonti: COI (metodo sensoriale Rev. 11, bicchiere Doc. 5 Rev. 2), Nature 2005 e J. Neurosci 2011
  sull'oleocantale, Pisa 2026 (maturazione), Molise 2022 (amaro della Coratina in decantazione),
  Ismea (4,75 €/kg all'origine a metà ottobre 2026, −48%), Reg. UE 2022/2104 e 1308/2013. Niente
  valori delle analisi 2024 né claim salutistici. Collegata alle guide su conservazione e filtrazione
  e alla prenotazione (`__FILTER_GUIDE_URL__` nuovo segnaposto in `guide_content`).
- **A cura dell'utente:** rileggere e pubblicare entro inizio novembre; aggiornare il prezzo Ismea e
  l'anno ogni ottobre.
- **31/10, correzioni dell'utente (tema 3.47.0):** retro dell'etichetta da 0,5 L con 7 richiami
  (`static/src/cinematic/guides/etichetta-retro-500ml-1200.webp`, dal PDF `../Retro_etichetta_500ml.pdf`
  renderizzato a 600 dpi: tolte le righe dello stabilimento di confezionamento e la riga di
  conservazione, che sull'etichetta ha un refuso: "al riparo dalla e dal calore"); TMC di 18 mesi
  (L. 9/2013 art. 7), non una scadenza; sezione sull'acidità (0,8% limite di legge, sotto 0,5%
  qualità, sotto 0,3% eccellenza, regola pratica dell'utente); prezzo spiegato con il valore
  (sfuso Ismea vs olio del produttore); niente "olio novello". In produzione il post esiste già: la
  migrazione riscrive solo le sezioni ancora come nella prima versione (`refresh_guide_sections`).
- **31/10 notte (tema 3.48.0):** foto della raccolta del 30/10 (`Torrepulia foto webp/Nuove foto raccolta`,
  nella foto con l'asta c'è Michele Leone): `owner/raccolta-michele-960.webp` in "Quando arriva", le olive
  verdi sul ramo spostate in "Perché è amaro", `owner/olive-reti-960.webp` nel prezzo. Restano da usare
  l'ulivo carico (22.01.19) e le versioni in bianco e nero (22.02.57, 22.03.19).

## Prossima sessione: verso l'apertura

1. **HTTPS e compressione** (rinviato dall'utente il 24/10, bloccante per l'apertura): oggi
   CSS 1,3 MB e JS 2,7 MB arrivano senza compressione. Proposta: Caddy nel compose della VM
   (`encode zstd gzip`, Let's Encrypt automatico), DNS di torrepulia.it verso 212.227.88.91,
   porte 80/443 fino al container `dind-to20`, `proxy_mode = True`, `web.base.url` in https
   con `web.base.url.freeze`, redirect www → dominio senza www. In `odoo.conf` della VM anche
   `list_db = False` (la master password l'utente l'ha impostata il 23/10). È il giorno in
   cui si spegne il vecchio sito ed entrano in gioco i redirect 301.
2. **Configurazione a cura dell'utente** (fatto: master password, attributo Filtrazione,
   corriere):
   - **server di posta in uscita (SMTP) + SPF/DKIM su torrepulia.it: senza, nessuna email
     parte** (conferma prenotazione, notifiche, ordini);
   - team commerciale con almeno un membro con email (notifica interna);
   - pagamenti: per ora **solo bonifico** (pubblicare "Bonifico bancario" con IBAN e
     nascondere "paga su fattura", che il footer mostra). Altri metodi online solo dopo un
     benchmark dell'utente;
   - giacenze dei formati a scorte dopo la molitura (oggi "Temporaneamente esaurito");
   - campagna: "Prezzo" oggi "Prezzo bloccato garantito" → "Bloccato per tutta la stagione"
     o vuoto; "Consegna" oggi "Consegna prevista tra…" ripete l'etichetta → "Tra novembre e
     dicembre";
   - prodotti (testi preparati il 24/10, vedi sotto): nome con il formato, titolo web vuoto,
     un solo paragrafo di descrizione; 6 bottiglie: formato "6 bottiglie", contenuto "6
     bottiglie da 500 ml"; Bag in Box: "5 litri" minuscolo; latta: unità L e quantità 5 sulla
     variante (oggi "13,80 € / Unità"); attributo "Non Filtrato" → "Non filtrato";
   - scheda azienda: via "Contrada Pagliara Vecchia SNC" (oggi "Pagliara Vecchia SNC
     Contrada Torremaggiore");
   - menu di produzione: c'è "Home" e "Acquista" (in locale niente Home, "Acquista olio");
   - shop: filtri per attributo visibili in produzione (in locale spenti). Nel Builder il
     menu "Filtri" della pagina prodotti, oppure attributo Filtrazione → Visibilità →
     Nascosto (da verificare l'opzione esatta del menu "Filtri" in Odoo 20);
   - **termini e condizioni**: incollare l'articolo 6-BIS (testo sotto) dopo il punto 6.2;
     far rivedere 7.1 (refuso "per interno"), 7.2 (PayPal non attivo), 10.4 (rimborso su
     carta) a chi ha scritto i termini;
   - cookie policy da completare con GA4 e Meta prima di inserirne gli ID (GA4: Impostazioni
     sito → Google Analytics; Meta: campo "Meta Pixel" subito sotto).
3. **Collaudo finale in produzione:** un ordine dalle scorte e una prenotazione veri (email
   comprese), poi apertura.
4. Facoltativo, dopo l'apertura: modello di email per la conferma d'ordine (preventivo
   dall'opportunità) con scadenza e istruzioni di pagamento.

## Flusso della prenotazione (deciso il 24/10)

Prenoti (zero anticipo, non è un ordine) → email di riepilogo → qualche giorno prima della
molitura conferma d'ordine (prezzo bloccato, spedizione, totale) → **7 giorni** per
confermarla e completare il pagamento (campo campagna `confirmation_days`) → ricevuto il
pagamento, spedizione da Torremaggiore. Modifica o annullamento senza costi fino alla
conferma d'ordine. Spese di spedizione lette da `website.torrepulia_shipping_note` (lo
stesso campo dello shop). Regole di testo: mai "paghi alla spedizione", mai il metodo di
pagamento nei testi del sito e delle email (solo nella conferma d'ordine), tono morbido
("Prenoti · Confermi l'ordine · Lo ricevi a casa", "Ricevuto il pagamento, ti spediamo
l'olio nuovo direttamente da Torremaggiore").

Articolo da incollare nei termini (dopo 6.2, titolo con lo stile di "6. CONFERMA
DELL'ORDINE"):

> **6-BIS. PRENOTAZIONE DELL'OLIO NUOVO**
> 6-bis.1 Durante la campagna di raccolta l'utente può prenotare i Prodotti del nuovo
> raccolto dalla pagina "Olio nuovo" del Sito. La prenotazione è gratuita, non comporta
> alcun pagamento e non costituisce un ordine ai sensi dei punti 5 e 6.
> 6-bis.2 Al ricevimento della prenotazione MICHELE LEONE invia all'utente un'e-mail di
> riepilogo. Fino all'invio della conferma d'ordine di cui al punto 6-bis.3, l'utente può
> modificare o annullare la prenotazione senza alcun costo, rispondendo a tale e-mail o
> contattando MICHELE LEONE ai recapiti indicati sul Sito.
> 6-bis.3 Prima della molitura MICHELE LEONE invia all'utente, tramite e-mail, una conferma
> d'ordine con i Prodotti prenotati, il prezzo indicato sul Sito al momento della
> prenotazione, le spese di spedizione calcolate secondo le tariffe indicate sul Sito e
> l'importo totale.
> 6-bis.4 L'ordine si intende concluso con il pagamento dell'importo totale, da effettuarsi
> entro 7 (sette) giorni dall'invio della conferma d'ordine con le modalità in essa
> indicate, tra quelle previste al punto 7. Per gli ordini derivanti da una prenotazione
> tale termine sostituisce quello indicato al punto 7.2. Decorso il termine senza che il
> pagamento sia stato effettuato, la prenotazione decade senza alcun costo per l'utente.
> 6-bis.5 La spedizione avviene dopo il ricevimento del pagamento, secondo quanto previsto
> al punto 8. Dalla conclusione dell'ordine si applicano integralmente le presenti
> Condizioni generali di vendita, compreso il diritto di recesso di cui al punto 10.

## Testi dei prodotti (preparati il 24/10, da inserire dall'utente)

| | Nome prodotto | Formato | Contenuto | Per chi è questo formato |
|---|---|---|---|---|
| Duetto | La Regina, Duetto | Duetto | 2 bottiglie da 500 ml | Per un regalo, o per assaggiarla la prima volta. |
| 6 bottiglie | La Regina, 6 bottiglie | 6 bottiglie | 6 bottiglie da 500 ml | Per la tavola di ogni giorno, una bottiglia alla volta. |
| Latta | La Regina, latta 5 litri | Latta | 5 litri | Per la dispensa di casa, da travasare poco alla volta. |
| Bag in Box | La Regina, Bag in Box 5 litri | Bag in Box | 5 litri | Per chi usa l'olio ogni giorno, fino all'ultima goccia. |

Descrizioni (un paragrafo, sotto il titolo):
- Duetto: «Due bottiglie da 500 ml di La Regina nella confezione regalo. Per far assaggiare
  la nostra Peranzana a chi non la conosce ancora, o per tenerne una in tavola e una di
  scorta.»
- 6 bottiglie: «Sei bottiglie da 500 ml in vetro scuro, che ripara l'olio dalla luce. Se ne
  apre una alla volta e le altre restano intatte: la scorta per la cucina di tutti i giorni.»
- Latta: «Cinque litri di La Regina in latta, che tiene l'olio al buio. Il formato della
  dispensa: si travasa poco alla volta in un'oliera e si conserva al fresco, lontano da
  fonti di calore.»
- Bag in Box: «Cinque litri di La Regina in una sacca che si richiude su sé stessa a ogni
  erogazione e lascia entrare poca aria, dentro una scatola che ripara dalla luce. Il
  formato per chi usa l'olio ogni giorno, a crudo e in cucina.»

In produzione l'utente ha usato " - " al posto della virgola nei nomi: il titolo non va a
capo dopo "La Regina" (va bene comunque).

## Fatto il 25/10: testi e analisi da un'unica fonte (tema 3.22.0)

Migrazione `recopy_pages` (`models/editorial_pages.py`, `home_copy.recopy_section`): per
elementi, backup `before_copy_2510_*`, rieseguibile. Decisioni dell'utente, valgono su tutto il sito:
- **Fruttato medio-intenso** (sostituisce "medio" del 23/10), profilo elegante e armonico,
  morbido e rotondo, amaro e piccante delicati e ben bilanciati, finale pulito; **niente erba
  e grano**. Raccolta: "Raccogliamo … è il momento in cui l'oliva è più ricca di polifenoli e
  di profumi" (mai "antiossidanti").
- **"Frantoio di fiducia"** (non più "partner"). **Niente magazzino**: "confezioniamo
  direttamente in frantoio e lo spediamo a casa tua".
- **Oltre 1.500 ulivi** (non 1000). Franco non ha studiato economia.
- Home: "Il carattere della nostra terra.", didascalia "Solo Peranzana, solo dai nostri
  ulivi.", famiglia "Tre generazioni, gli stessi ulivi.", gusto "Morbido. Equilibrato.",
  fatto "Dal 1945 · tre generazioni sulla stessa terra" al posto di "0,17 %".
- /aboutus: i tre capitoli 1945/1980/2020 con i testi dell'utente (vecchio sito come fonte).
- /l-olio: apertura "duplice attitudine", "dalle loro olive nasce La Regina", meta
  description senza "raccolto 2024".
- **Analisi:** `s_torrepulia_oil_analysis` ora è un contenitore (`.tp-analysis-content`,
  `static/src/js/oil_analysis.js`) riempito da `/torrepulia/analisi` con
  `oil_analysis_content`. Mostra `_torrepulia_published_analysis()`: l'ultima carta d'identità
  con valori, solo se `harvest_year >= stagione - 1` (stagione = anno da settembre),
  altrimenti "Le analisi del raccolto <stagione>" in arrivo. Nuovi campi della carta:
  `report_file` (PDF, servito da `/torrepulia/analisi/<id>/rapporto.pdf`) e `analysis_note`.
  **Da fare dall'utente:** carta "Raccolto 2025" senza valori collegata ai prodotti a scorte
  (oggi mostrano la tabella 2024); a dicembre carta "Raccolto 2026" con valori e PDF.
- Fascia stagionale dello shop con `olive-cassone-*`.

### 25/10 (mattina), tema 3.23.0
- Profumo senza "oliva appena colta" (`retext_aroma`, backup `before_aroma_*`).
- Barra fissa della scheda prodotto su telefono: `#product_details { z-index: auto }` (lo
  `z-index: 0` di Odoo la faceva finire sotto carta d'identità e footer).
- **Conferma d'ordine nel portale** (`views/portal_order.xml`, `scss/portal.scss`, solo sul sito
  Torrepulia): "Conferme d'ordine", "Conferma e paga" (neutro sul metodo, Stripe arriverà),
  "Paga con un altro metodo" se c'è già una transazione, "Da confermare entro il", "IVA inclusa",
  "Il tuo referente", niente "Powered by Odoo", finestra di rifiuto "Annulla l'ordine", dettagli
  del bonifico Beneficiario/IBAN/Importo/Causale. Nuova dipendenza `payment_custom`.
- La firma online è già un campo nativo per ordine (`require_signature`, "Firma online" nella
  scheda dell'ordine); il predefinito si toglie in Vendite → Impostazioni → Firma online.
- Verificato: una conferma d'ordine creata dal backend con olio in campagna si paga col bonifico
  (transazione pending). Il blocco "olio del nuovo raccolto" vale solo per i carrelli del sito.
- **Configurazione in produzione:** conto bancario (IBAN) sull'azienda, collegato al fornitore
  "Bonifico bancario"; messaggio "In attesa" del fornitore in italiano (oggi "Please find the
  payment details below."); Vendite → Impostazioni: Firma online spenta, Pagamento online acceso
  al 100 %; nome delle imposte in italiano (oggi in locale "0% Exports", "Tax 15%").
- **Email in pochi secondi:** l'invio della richiesta sveglia `cron_prepare_request_notifications`
  e la preparazione sveglia `mail.ir_cron_mail_scheduler_action` (nativo: ogni ora). I turni
  periodici restano come rete di sicurezza (`_trigger_cron` in `submission.py`).
- **Indirizzo nella prenotazione:** il modulo della campagna chiede via, CAP (5 cifre), città e
  provincia (elenco `res.country.state` IT) al posto di "CAP o Città"; il modulo richieste generico
  resta con "CAP o Città". L'indirizzo va in `torrepulia.request.address` e nei campi nativi
  dell'opportunità (`_shipping_lead_values`): "Nuovo preventivo → crea cliente" lo copia sul contatto.
- Email: Zoho piano gratuito, SMTP `smtp.zoho.eu` 465 SSL, filtro FROM `info@torrepulia.it`,
  dominio alias torrepulia.it con mittente e catchall `info`. DNS su Aruba: SPF `spf.zoho.eu`,
  DKIM selettore `zoho` (1024 bit), DMARC `p=none`. Team destinatario configurato il 25/10 (senza,
  l'invio della prenotazione si annulla e resta bozza).
- **Conferma d'ordine (tema 3.24.0):** `sale.order._find_mail_template` sceglie sul sito Torrepulia
  `mail_order_confirmation` (corpo `mail_order_confirmation_body`, cornice `mail_layout_bare`, oggetto
  "La tua conferma d'ordine S000xx", PDF "Conferma d'ordine S000xx.pdf" da `action_report_order_confirmation`);
  `type_name` "Conferma d'ordine"; PDF con titolo "Conferma d'ordine", "Data", "Da confermare entro".
  Il modello email e' noupdate (oggetto e mittente modificabili dal backend), il corpo e' una vista.
- **Email di pagamento e di ordine confermato (tema 3.25.0):** sul sito Torrepulia
  `_send_payment_succeeded_for_order_mail` usa `mail_order_payment` (al posto di "Pending Order": con il
  bonifico beneficiario, IBAN, importo, causale e scadenza; oggetto "Completa il bonifico per l'ordine…")
  e `_get_confirmation_template` usa `mail_order_confirmed` ("Il tuo ordine … è confermato", indirizzo
  di spedizione), inviata quando un pagamento con carta conferma l'ordine o con "Invia per email" su un
  ordine confermato. Un solo corpo `mail_order_confirmation_body` con `kind`; `message_post_with_source`
  sostituisce la cornice "light" che Odoo forza con `mail_layout_bare`. Conferma manuale dopo il bonifico:
  Odoo non invia email, usare "Invia per email" sull'ordine confermato.
- **Email di spedizione (tema 3.60.0, 15/12):** alla convalida della consegna, se in Inventario →
  Impostazioni è attiva "Email di conferma", sul sito Torrepulia il modello nativo "Shipping: Send by
  Email" diventa `mail_picking_shipped` ("Il tuo ordine … è partito", stessa cornice delle email
  d'ordine, niente prezzi né PDF). Lo scambio avviene in `stock.picking.message_post_with_source`
  (`models/stock_picking.py`): gli altri siti e un modello scelto a mano restano come sono. Le
  spedizioni partono con un corriere privato tramite Packlink, che dà solo il riferimento
  (IT2026COM…, 19 caratteri) senza un link che lo contenga: il cliente lo inserisce su packlink.it,
  "Traccia la spedizione". Il codice va in "Riferimento di tracciamento" **prima** di convalidare;
  l'email lo mostra in evidenza con il testo "Come seguire la spedizione"
  (`delivery.carrier.torrepulia_tracking_note`) e il pulsante "Vai al tracciamento" verso il
  "Link di tracciamento" del metodo di spedizione (con `<shipmenttrackingnumber>` diventa "Segui la
  spedizione", link diretto). Consegna senza metodo di spedizione (ordine da backend): vale quello
  del checkout (`_torrepulia_shipping_carrier`). Senza codice: pulsante "Vedi il tuo ordine".
  Da configurare dall'utente: link `https://www.packlink.it/` e testo sul metodo di spedizione.
  In fondo "Quando l'avrai assaggiato": pulsante Google (`torrepulia_google_review_url`) e
  "Recensisci sul sito" per formato (se le recensioni prodotto sono attive), come l'email di recensione.
  Il tema ora dipende da `stock_delivery` (già installato in automatico). Test: `tests/test_shipping_email.py`.
- **Indirizzo completo nella richiesta (richieste 1.22.0, 19/12):** anche il form di richiesta del
  negozio chiede via, CAP, città e provincia (prima solo "CAP o Città", e il preventivo partiva senza
  via: il cliente dal link del preventivo non può modificarla). Stesso percorso della prenotazione:
  l'indirizzo va sull'opportunità e "Nuovo preventivo" lo copia sul cliente. Il server accetta
  ancora `delivery_area` (pagine vecchie in cache) ma non obbliga l'indirizzo: è obbligatorio nel form.
- **Invito all'area clienti (tema 3.61.0, 19/12):** "Concedi accesso al portale" sul contatto invia
  `mail_portal_invite` ("Il tuo accesso a Torrepulia", cornice delle email d'ordine) al posto di
  "New Portal User Invite" (`portal.wizard.user._send_email`, `models/portal_invite.py`). Il link
  "Scegli la password" porta, se c'è una conferma d'ordine da pagare senza via, a `/my/account` e poi
  all'ordine; con l'indirizzo, direttamente all'ordine; senza ordini, a `/my`. Le pagine
  `/web/signup` e `/my/account` restano quelle di Odoo (non rifinite nel tema).
- **Quinta guida "Polifenoli dell'olio extravergine: cosa sono e dove si trovano"** (tema 3.62.0,
  19/12; `docs/source/guida-polifenoli.html`, xmlid `blog_post_polyphenols_guide`), creata **non
  pubblicata** per la rilettura dell'utente. Su richiesta dell'utente niente legge né salute (sembrava
  che non fossimo a norma): solo il nostro numero, 505 mg/kg di polifenoli totali, con il rapporto di
  prova, e il minimo DOP Dauno (100 mg/kg); i metodi di misura spiegati senza giudicare il nostro. Fonti
  verificate su PubMed/Crossref: Servili 2004, Pérez-Jiménez 2010, Lucci 2020 (raffinazione),
  Rotondi 2021 (attesa prima della molitura), Olmo-Cunillera 2021 (gramolatura), Lozano-Castellón
  2020 (padella), Pisa 2026. Nuovo segnaposto `__PERANZANA_GUIDE_URL__` in `guide_content`.
  Nota: la guida alla conservazione chiama i polifenoli «antiossidanti naturali» (da rivedere con l'utente).
- **Analisi del 19/12 e ritocchi SEO (tema 3.63.0):** export Search Console e GA4 dell'utente in
  `../report2026_11` (vedi memoria). Su Google "olio torremaggiore" e "olio peranzana torremaggiore"
  erano in posizione ~10: il titolo della home diventa "Olio extravergine Peranzana di Torremaggiore |
  Torrepulia" (`data/pages.xml`; la migrazione sostituisce solo il titolo del lancio,
  `FIRST_HOME_TITLE` in `models/seo.py`). Il feed Atom del blog esce dalla sitemap (robots.txt di Odoo
  lo blocca: `controllers/blog.py`); le pagine private della richiesta (`/la-tua-richiesta`, conferma)
  rispondono con `X-Robots-Tag: noindex` (`_private_page`: il layout di Odoo ricalcola `no_index`). Restano da vedere con l'utente
  gli elenchi "404" e "scansionata ma non indicizzata" di Search Console. Proposte non ancora decise:
  social con UTM, mail ai clienti a gennaio, recensioni Google, spedizioni UE, eventi GA4.
- **Pagina intermedia del bonifico (tema 3.26.0):** `/payment/status` resta (in Odoo 20 e' lei che avvia
  l'elaborazione asincrona della transazione: saltarla vorrebbe dire rifare blocchi ed elaborazione del
  core), ma per il bonifico sugli ordini Torrepulia dice "Stiamo registrando la tua conferma d'ordine";
  carte e altri siti mantengono i testi di Odoo con le loro traduzioni (`portal_order_transfer_status`).
- **Popup di pagamento:** difetto di Odoo 20 (`portal_prepayment.js` legge `data-is-partially-paid="false"`
  come vero e apre la finestra a ogni visita); patch in `static/src/js/portal_prepayment.js`.
- PDF: lo stile viene dal "Layout documenti" dell'azienda (configurazione dell'utente).
- La chat del portale ("Hai una domanda? Scrivici") è un componente isolato con stile proprio
  (pulsante "Invia" viola di Odoo): non raggiungibile dal tema.

## Fatto il 24/10 (pomeriggio e sera)

- **Foto della raccolta (tema 3.21.0):** da `Foto Raccolta/` (WhatsApp 24/10, collaboratori
  con consenso) tre scatti convertiti in `cinematic/owner/`: `olive-cassone-*` (testata di
  /prenotailtuoolio, messa dall'utente nel Builder e predefinita dello snippet campagna),
  `process-harvest*` ("La raccolta" su /l-olio, messa dall'utente nel Builder e predefinita
  dello snippet), `raccolta-reti-*` (telo sotto gli ulivi, colonna dell'introduzione del
  processo: la migrazione `add_process_photos` aggiunge solo la foto, backup
  `before_process_photo_*`). L'introduzione resta fissa solo su schermi alti almeno 820 px.
  Scartati: scatti con tubi e parafango (16.11.36, 16.17.47) e i doppioni del trattore.
- **Video Instagram:** servono i file originali (non i link); taglio 6-10 s muto in
  MP4/WebM + poster come `hero-desktop/mobile`, niente embed di Instagram (cookie di Meta).

- **Home in `noindex` (fix 3.19.0):** la 3.18.0 cercava la home senza lingua (l'url di
  `website.page` è tradotto) e correggeva un altro record. Ora `_torrepulia_launch_seo` usa
  la stessa ricerca di `website.page._get_page_info` (lingua del sito, `website_domain()`,
  `order='website_id asc'`). Verificato in produzione.
- **Menu stagionale:** "Olio nuovo" (menu e footer) visibile solo con lo switch del sito
  **e** la campagna aperta (`website._torrepulia_seasonal_visible()`,
  `_torrepulia_seasonal_open()` nel modulo campagne). La 3.19.0 ha messo il flag
  `torrepulia_seasonal` sulla voce di produzione (bordo oro) e acceso lo switch.
- **Filtrazione:** la 3.19.0 imposta l'attributo "Filtrazione" a `pills` (in produzione era
  radio); il tema lo disegna come interruttore.
- **Footer su una griglia a 12 colonne** (`footer.scss`, `.mc-footer-identity`): marchio
  sulla metà sinistra, contatti allineati alla terza colonna, quattro colonne uguali, oro
  solo ai titoli, email/telefono/indirizzo 16 px stesso colore, città in maiuscolo resa
  leggibile (`navigation.py`). Il footer resta allineato all'header (cornice a tutta
  larghezza, come la home): le pagine editoriali hanno contenitori più stretti.
- **Scheda prodotto:** titolo con scala propria (`boutique.scss`, 52 px desktop / 32 px
  telefono, `calc()` dentro `clamp()` per libsass), a capo dopo la virgola da 768 px
  (`.tp-title-format`). Sottotitolo composto: formato (solo se non nel titolo) ·
  `torrepulia_denomination` (nuovo campo, predefinito "Olio extravergine di oliva
  Peranzana", vuoto = omesso) · contenuto. La pagina prodotto ha anche la classe `.mc-page`:
  serve la specificità di `#product_details`.
- **Flusso prenotazione (campagne 1.9.0, tema 3.20.0):** testi di pagina, riepilogo,
  pagina di conferma, email cliente/team, riquadro scheda prodotto, fascia shop, riga dei
  formati in home e chiusure editoriali (migrazione con backup `before_payment_wording_*`).
  Fatti della campagna centralizzati in `campaign._public_facts()`. La migrazione campagne
  svuota i vecchi `payment_note`/`shop_band_text` "paghi alla spedizione".

## Fatto il 23-24/10: verso l'apertura

- **Verifica produzione (23/10):** pagine 200, nessuno scorrimento a 1440/390, caratteri
  locali, nessun errore JS. Il gestore database era pubblico senza master password:
  sistemato dall'utente.
- **Testi:** via "lo spediamo entro 48 ore" (scheda prodotto, fascia shop): ora "Lo moliamo
  entro 8 ore dalla raccolta e te lo spediamo appena è pronto". Plurale "1 confezione".
- **Email di prenotazione** (`website_torrepulia_request`, `views/mail.xml`): le notifiche
  esistenti (coda `torrepulia.request.notification`, cron ogni 5 minuti, coda email nativa)
  ora usano un template QWeb per client email (tabelle, stili in linea). La ricevuta salva
  `reservation` (stagione + fatti della campagna) all'invio tramite
  `website._request_receipt_context()` (vuoto nella base, campagna in modalità ibrida).
  Oggetto calcolato `_mail_subject()` (migrazione 1.16.0 sui template noupdate). Anche
  `/la-tua-richiesta/conferma` parla di prenotazione.
- **SEO** (`website_torrepulia_theme/models/seo.py`, migrazione 3.18.0,
  `_torrepulia_launch_seo`, rieseguibile): home di nuovo indicizzata (in produzione aveva
  `noindex`) con titolo/descrizione del seed; /shop "Acquista olio extravergine Peranzana";
  descrizione predefinita delle schede prodotto; immagine di condivisione
  `torrepulia-condivisione.jpg`; `/terms` (testo Odoo in inglese) → 301
  `/termini-e-condizioni` (`controllers/terms.py`); `/privacy` → `/privacy-policy`, fuori
  sitemap. Redirect 301 dal vecchio sito (anch'esso Odoo, indirizzi dalla sua sitemap):
  schede prodotto per codice LARGBIB5/LARG6BT500/LARG2BT500/LARGLAT5, /home, blog,
  livechat, /brand-listing. Nessun valore del gestore viene sovrascritto. Odoo 20 applica i
  301 solo se nessuna rotta risponde; i dati strutturati prodotto sono già nativi.
- **Cookie** (`views/consent.xml`, `scss/consent.scss`): barra accesa sul sito, testi
  italiani, Rifiuta/Accetta con lo stesso peso, la X rifiuta, scelta valida 180 giorni,
  "Preferenze cookie" nel footer. GA4 nativo con Consent Mode. Meta Pixel
  (`website.torrepulia_meta_pixel_id`) caricato solo dopo il consenso.
- **Prenotazione bloccata da righe archiviate (24/10):** dopo l'aggiunta della Filtrazione
  le bozze vecchie contenevano varianti archiviate senza modo di toglierle sulla pagina
  campagna. Ora "Rimuovi" nel riepilogo compatto, un solo avviso in alto, campi chiusi
  riconoscibili.

Facoltativo, rinviato dall'utente: filestore nel backup del deploy, backup giornaliero
separato e copia fuori dalla VM (oggi: solo `pg_dump` del DB sulla VM, ultimi 10 deploy).

Contenuti che aspettano l'utente: frasi vere di papà o del nonno per i due segnaposto;
analisi del raccolto 2026 (nuovo profilo olio + PDF + blocco analisi nel Builder); prezzi,
badge e nomi prodotto definitivi (oggi di prova); foto della testata dell'olio nuovo (in
produzione c'è il tramonto scelto nel Builder; `olive-raccolta-1280.webp` è disponibile).

## Fatto il 23/10 (sera): pagina olio nuovo e menu

- **/prenotailtuoolio** (modulo campagne `20.0.1.8.0`, `views/snippet.xml`, `models/page.py`
  passo `opening_facts_v2` / attributo `data-hero-facts`): testata con testo "moliamo entro
  8 ore", pulsante "Scegli i formati"; tre fatti nella testata letti dalla campagna
  (`delivery_period`, `price_note`, `payment_note`, con testi predefiniti); "Come funziona"
  in tre passi; via "PREZZO BLOCCATO / FILIERA PROTETTA / ZERO ANTICIPO" e "produzione
  limitata" (si produce in base alle prenotazioni). Su schermi ≥768 px una sola griglia a
  1320 px con `display: contents` su testata e contenuto (nessun nodo spostato via JS). La
  foto predefinita del tema viene sostituita, quella scelta nel Builder resta.
- **Bag in Box:** il link della home punta a `<scheda>#come-funziona`. Il sanitizer di Odoo
  toglie gli `id` dalla descrizione prodotto e la scheda riscrive l'URL con la variante:
  l'ancora la mette `static/src/js/bag_in_box.js`, che legge l'hash al caricamento.
- **Menu:** voce stagionale "Olio nuovo" come pulsante con bordo oro (pieno sulla sua
  pagina, bianco sopra la foto della home); su telefono prima voce con "Prenotazioni aperte"
  solo se la campagna è aperta (`design_system.scss`, `navigation.xml`).

## Fatto il 23/10 (notte): pagine editoriali dopo la critica

Migrazione `20.0.3.13.0` (`models/editorial_pages.py`): ricostruisce le sezioni salvate nel
Builder dagli snippet, con copia disattivata di ogni vista (`before_editorial_pages_*`,
`before_family_alignment_*`); tiene le sezioni aggiunte dal gestore; si può rieseguire.
In locale è già applicata (`refresh_editorial_pages`, `align_home_family` da `odoo shell`).

- **/l-olio**: apertura con link a processo e analisi; storia + mappa della home (SVG
  inline, mai `t-call` nelle pagine: toglie la sezione al Builder); processo a elenco
  ("Raccogliamo, moliamo, spediamo.": entro 8 ore, frantoio partner, molitura seguita di
  persona, estrazione sotto i 27 °C, confezionato poi in magazzino); nuovo blocco
  `s_torrepulia_oil_analysis` (#analisi, valori 2024 statici e modificabili, nota "analisi
  rapida, non laboratorio accreditato", PDF intero
  `static/src/docs/rapporto-di-prova-raccolto-2024.pdf`); Bag in Box tolto; chiusura
  `s_torrepulia_choice_oil`.
- **Bag in Box**: spiegazione nella descrizione del suo prodotto (`website_description`,
  solo se vuota), senza kicker né CTA.
- **Carta d'identità** sulla scheda prodotto: non nomina più il frantoio ("Rapporto di
  prova del frantoio del …"); nuovo campo `report_url` (link al PDF). Il campo `lab` resta
  interno.
- **/aboutus**: "Tre generazioni, la stessa terra."; anni leggibili; capitoli 1945/1980/2020
  (ulivi ereditati "alcuni già secolari", oltre 1000 piante, ricordo delle olive appena
  frante); fascia `s_torrepulia_roots_trees` "Gli ulivi del nonno." (FOT_9550, FOT_9561);
  foto del trattore con didascalia; "Come lavoriamo" (Curiamo, Raccogliamo, Moliamo,
  Spediamo, Misuriamo); chiusura firmata `s_torrepulia_choice_family` con FOT_9704.
- **Home, sezione famiglia**: testi allineati ad /aboutus (sostituzioni esatte), firma
  "Torremaggiore, dal 1945.". La chiusura della home mantiene "ulivi secolari" (veri).
- **/territorio**: apertura FOT_9842 (vigneti e orizzonte, sono dell'azienda); "Nel nord
  della Puglia." con mappa; `s_torrepulia_land_history` "1710 · Il castello e la
  Peranzana." (Raimondo di Sangro nato nel castello ducale il 30/1/1710; il legame con la
  Peranzana solo come tradizione; origine del nome Torrepulia); fascia FOT_9507; chiusura
  `s_torrepulia_choice_land`. Tolta la storia di famiglia ripetuta.
- **Segnaposto citazioni** (processo su /l-olio, foto del trattore su /aboutus):
  `[SEGNAPOSTO, NON PUBBLICATO]`, classi `o_snippet_desktop_invisible
  o_snippet_mobile_invisible d-none`. L'utente li sostituisce nel Builder ("Elementi
  invisibili") e li rende visibili.

### Home e profilo sensoriale (migrazione `20.0.3.14.0`)

`0744143` ha portato in produzione la `20.0.3.13.0`; la `20.0.3.14.0` tocca solo la home
(`align_home_family` → `refine_home`, logica pura in `models/home_copy.py`, per elementi e non
per frasi: la versione `it_IT` della home salvata è diversa da `en_US`) e ricostruisce la
sezione sensoriale di /l-olio e i capitoli di /aboutus (`SENSORY_ONLY`).

- Hero invariata ("La nostra terra. Il tuo olio." resta per scelta dell'utente).
- Tre valori → `s_torrepulia_home_facts`, fascia centrata di tre fatti con link (oltre 1000
  ulivi → /territorio; entro 8 ore → /l-olio#processo; 0,17 % raccolto 2024 → #analisi).
- Bag in Box → `s_torrepulia_bib_line`, scheda "Il formato che consigliamo" sotto i formati,
  link alla scheda prodotto calcolato dal catalogo.
- Tolti: fascia "Da Torremaggiore alla tua tavola", note vuote de La Regina, sottotitolo
  dei formati. Testo de La Regina centrato accanto alla bottiglia.
- Profilo sensoriale dalla scheda di assaggio dell'utente, **riscritto con la voce della
  famiglia** (non copiare la scheda): fruttato medio, oliva appena colta, pomodoro verde,
  carciofo, mandorla fresca, erba e grano appena tagliati; amaro e piccante delicati in
  equilibrio; fluido, pulito, acidità bassa. Mai mela, lattuga, foglia di pomodoro,
  "medio-intenso".
- Ulivi secolari: "gli stessi che oggi sono secolari", "dai secolari del nonno a quelli
  piantati da poco"; mai "alcuni secolari".
- Chiusura della home: link a /territorio (non più email).

### Footer e menu (`20.0.3.15.0`)

- Footer nuovo: `views/footer_editorial.xml` (eredita `website.layout`, priorità 95, sostituisce
  `#mc-footer`, quindi vale anche sulla copia del sito di `cinematic_chrome`) e
  `static/src/scss/footer.scss`. Fascia marca + contatti; gruppi L'olio, Chi siamo,
  Spedizione e pagamento, Seguici; barra © anno · ragione sociale · P. IVA + documenti legali.
- Dati dall'azienda (`website._torrepulia_footer_company`): nome, indirizzo, P. IVA (prefisso
  paese tolto), email, telefono, social (`social_*` di `res.company`, icone `oi_*` di Odoo).
  Righe vuote nascoste. **In produzione compilare la scheda azienda e i social.**
- Pagamenti (`_torrepulia_footer_payments`): solo provider pubblicati; oggi "bonifico
  bancario" in testo. Loghi dei metodi (`payment.method.image`) solo quando ci saranno carte.
- Menu: migrazione 3.15 rende visibile "Il territorio" (sequenza 35, tra La famiglia e
  Contatti).
- Corretto uno scorrimento orizzontale di 9 px tra 768 e 1320 px: sezioni con righe `.gx-5`
  e contenitore a 15 px (regola in `editorial_facts.scss`).

### Altri siti nello stesso database (`20.0.3.16.0`)

In produzione la creazione di un nuovo sito falliva ("L'elemento '<xpath expr=//header/t[@t-call='website.navbar']>'
non può esser localizzato"): `navigation_layout` era generico e lo stile di intestazione "boxed" di Odoo
annida la chiamata a `website.navbar`. Ora `navigation_layout` e `footer_editorial` appartengono al sito
Torrepulia (`website._torrepulia_scope_navigation`, provisioning + migrazione 3.16) e gli agganci usano
`//header//t[...]`. Test `test_other_websites`: un sito nuovo prova tutti gli stili di intestazione e footer.

### Pagina olio nuovo in produzione (23/10)

- Prodotti non visibili su /prenotailtuoolio: la modalità commerciale del sito di produzione era
  "Acquisto online standard". Va impostata a "Acquisto online + prenotazione stagionale" (con
  team commerciale), oltre a campagna "Aperta" e date valide.
- "crypto.randomUUID is not a function": su HTTP il browser non offre `randomUUID`;
  `website_torrepulia_request/static/src/js/random_uuid.js` lo ricrea con `getRandomValues`
  (test `test_random_uuid.mjs`). **La produzione va comunque messa in HTTPS** (Let's Encrypt
  sul proxy + `web.base.url` in https) prima dell'apertura.

Regole sui testi decise con l'utente: mai nominare il frantoio (scrivere "frantoio
partner"); niente superlativi non dimostrabili, "biologico", "certificata", frasi
salutistiche; "secolari" solo per gli alberi; concime, irrigazione e difesa non si citano.

Foto: `C:\Users\salvatore.leone\Downloads\torrepulia_odoo20\Torrepulia foto webp\Foto campagna`
utilizzabili; le foto di prodotto mostrano bottiglie vecchie, non usarle.

## Obiettivo e vincoli

- Sito Odoo 20 dell'Azienda agricola Leone (olio EVO Peranzana "La Regina"), marchio
  di qualità premium. Apertura pubblica **entro fine ottobre 2026**.
- Modello di vendita **ibrido**: le scorte si comprano con checkout nativo; l'olio
  nuovo si prenota (zero anticipo, paghi alla spedizione) e diventa opportunità CRM.
- L'utente installa da sé in produzione i moduli `website_torrepulia_request*`.
- GA4 e Meta Pixel si collegano solo a sviluppo finito.
- Prezzi, badge e nomi prodotto nel catalogo sono dati di prova dell'utente: non
  segnalarli come difetti.
- Skill di design: Impeccable (audit, polish), Taste (`design-taste-frontend`,
  `redesign-existing-projects`; non `gpt-taste`), Emil Kowalski (`animate`,
  `review-animations`, `emil-design-eng`). Sono in `~/.codex/skills`: leggere i
  rispettivi `SKILL.md` e adattarli a Odoo (QWeb, SCSS, Interactions, Builder).

## Fatto e in produzione

| Commit | Contenuto |
|---|---|
| `c73df32` | Moduli richiesta, campagna e bridge nel repository |
| `a751a59`, `5cc75c4` | Deploy: verifica immagine, traceback completi, **backup DB + `-u` dei moduli Torrepulia installati** a ogni deploy |
| `156a4df` | Modalità commerciale `hybrid`: `_torrepulia_request_enabled()` (catalogo a richiesta) separato da `_torrepulia_selection_enabled()` (request o hybrid); prodotti della campagna aperta solo prenotabili |
| `ef7a55c` | Audit P1: foto prodotto WebP riconvertite (Odoo non ridimensiona il WebP), logo e diagramma alleggeriti, nastri nella palette, gutter mobile, aree cliccabili, velatura Territorio |
| `43bb212` | Fase 1: home ripulita via migrazione con backup vista, H2 corretti, etichette italiane, pulsanti in minuscolo |
| `def0c78` | Fase 2, scheda prodotto: selettore formati, filtrazione a interruttore, rassicurazioni, carta d'identità dell'olio (`torrepulia.oil.profile`, profilo "Raccolto 2024") |
| Fase 2.1 | Shop a righe (fascia "Olio nuovo" a campagna aperta, etichetta di stato, frase "per chi", prezzo al litro; via ricerca, ordinamento, wishlist) e `/prenotailtuoolio` con una card per formato e contatori Filtrato / Non filtrato, riepilogo fisso su telefono, stato vuoto con ancora `#tp-campaign-formats` |

Proposta di direzione approvata: https://claude.ai/artifact/LKRhjcMZMbsqV8AX7T8xx8

## Decisioni dell'utente

- Spedizioni: proposta A, gratuita da 89 €, altrimenti 9,90 €, 24-72 ore lavorative
  (testo in Website → Siti → "Nota spedizione sulla scheda prodotto").
- Filtrato e non filtrato: stesso prezzo, filtrato proposto di default; il cliente
  può volerli misti nello stesso formato. Modello: attributo "Filtrazione" (varianti).
- Analisi 2024 (Frantoio Sacco Oliveti, 19/11/2024): acidità 0,17 %, perossidi 4,91,
  K232 1,87, K270 0,12, polifenoli 589 mg/kg, acido oleico 70,2 %, tocoferoli 244 mg/kg.
  Mostrarla sempre come raccolto 2024.
- Testi editoriali salvati nel Builder: autorizzato a correggerli via migrazione con backup.

## Prossimi passi (piano verso l'apertura)

1. **Fatto il 23/10: shop a righe e pagina olio nuovo.**
   - Shop: un formato per riga, foto grande, frase "per chi", prezzo al litro,
     etichetta di stato ("Disponibile subito" / "Raccolto 2026 · in prenotazione"),
     fascia "Olio nuovo 2026" in apertura; via ricerca, ordinamento e wishlist.
   - `/prenotailtuoolio`: per ogni formato **due contatori Filtrato / Non filtrato**
     in un'unica scheda (oggi il modulo campagna fa una card per variante);
     riepilogo fisso su mobile; lo stato vuoto non deve rimandare fuori pagina;
     card più brevi.
2. **Fatto il 23/10:** home e checkout (vedi sotto, Fase 2.2).
3. **Fatto il 23/10:** microinterazioni, token di colore, audit (vedi Fase 3).
4. **Fatto il 23/10 in locale:** collaudo end-to-end (vedi Fase 3). Restano: correzione
   Google Fonts, verifica in produzione (serve l'URL della VM), poi SEO di base e analytics.
5. **Fatto il 23/10 (notte):** La Peranzana, La famiglia e Il territorio (critica del 23/10: analisi
   2024 in pagina, Bag in Box nella sua scheda, affermazioni non documentate da togliere,
   errori "vendemmie" / "secolare" / nome del nonno, sentence case, chiusure con
   "Prenota l'olio nuovo"). Materiali chiesti: PDF analisi, ettari o piante e contrada,
   foto del trattore (chi, anno), documento per "certificata", chi fa cosa, una frase vera.

Residui dell'audit: token completati il 23/10. In locale CSS 1,3 MB e JS lazy 2,7 MB non
compressi (gzip: 166 KB e 607 KB): verificare la compressione del proxy in produzione.

## Fase 3 e collaudo (23/10)

- Microinterazioni: battito del contatore carrello (`static/src/js/cart_feedback.js`),
  accordion della scheda con `::details-content` + `interpolate-size`, riquadro carrello
  e pulsanti nel tema, zoom delle righe shop solo con puntatore. Nessuna animazione su
  contatori e prezzi (dati letti).
- Token nuovi in `design_system.scss` (`--tp-photo`, `--tp-paper`, `--tp-field`,
  `--tp-alert`, `--tp-scrim`, `--tp-shadow`, `--tp-on-dark*`, `--tp-gold-line`,
  `--tp-focus-on-dark`); i moduli richiesta/campagna usano `var(--tp-x, fallback)`.
- Scheda prodotto: via confronto, accordion in sentence case, avviso di esaurimento
  ripulito anche con vendita da esaurito consentita (`commerce.py`, `availability.xml`).
- Collaudo locale (script `collaudo.py purchase|preorder|closed` nella scratchpad della
  sessione): 33/33. Ordini di prova S00019, S00020; opportunità 106 e 108.
- Google Fonts: risolto in `740277b` (migrazione 20.0.3.12.0, test `test_brand_fonts_are_self_hosted`).

## Fase 2.2 (home e checkout)

- Home, sezione "La tua tavola. Il tuo formato.": stessa etichetta di stato dello shop
  (template `format_state`), frase "per chi", prezzo al litro, "Prenota" in stagione;
  nastri nativi e freccia nelle righe tolti (i badge "Badge nei formati" restano).
- Checkout: titoli Caslon, "Nome e cognome", "Azienda", identificativo fiscale in italiano
  (patch JS in `static/src/js/checkout.js`), via "Riordina velocemente", "Il tuo ordine"
  su telefono. Migrazione 20.0.3.11.0: passi "Carrello › Consegna › Pagamento", pulsanti
  "Procedi all'acquisto" / "Vai al pagamento", etichetta "Conferma l'ordine" per i metodi
  da pagare dopo (il bonifico lo è sul sito Torrepulia).
- Configurazione locale (da replicare in produzione a mano): metodo "Corriere espresso"
  a prezzo fisso 9,90, gratuito oltre 89, prodotto servizio dedicato, "Standard delivery"
  non pubblicato; fornitore "Wire Transfer" rinominato "Bonifico bancario" e pubblicato
  (in produzione serve l'IBAN sui conti bancari dell'azienda). Account: default Odoo.
- Indirizzo del nuovo sito di produzione: da chiedere all'utente (torrepulia.it è il vecchio).

## Configurazione introdotta con la Fase 2.1

- Prodotto → scheda Torrepulia → "Per chi è questo formato" (frase nello shop; migrazione
  20.0.3.10.0 l'ha compilata per i tre formati solo dove vuota).
- Website → "Etichetta shop: disponibile" / "Etichetta shop: esaurito".
- Campagna → gruppo "Shop durante la campagna": etichetta in prenotazione, titolo e testo
  della fascia. Vuoti = testo predefinito con l'anno di apertura della campagna.
- Prezzo al litro: impostazione "Prezzo di riferimento" del sito + quantità e unità L su
  ogni variante (5 L latta e Bag in Box, 3 L le 6 bottiglie).
- "Acquista" nelle righe apre la scheda prodotto (la filtrazione si sceglie lì). Dall'8/12 anche in
  modalità `request` lo shop resta a righe (vedi sezione 8/12, modalità richiesta).
- Campagna chiusa + prodotto esaurito: nessuna richiesta possibile (scelta attuale);
  restano "Avvisami" nativo e il messaggio di esaurimento del prodotto.
- Locale: l'utente ha chiuso la campagna "Nuovo raccolto" il 22/10 per prova.

## Ambiente e comandi

- Repository: `C:\Users\salvatore.leone\Downloads\torrepulia_odoo20\torrepulia-20`,
  branch `main`. Ogni push su `main` fa build, test, pubblicazione GHCR e deploy
  sulla VM (backup + `-u`). Niente `[skip ci]` su commit con codice.
- Stack locale: container `torrepulia-20-local-dev-odoo-1` (repo montato in
  `/mnt/torrepulia`, sola lettura per l'utente del container) e `...-db-1`.
  Database: `torrepulia_cinematic_install` (sito locale, porta 8069) e
  `torrepulia_request_test` (test). Dal 15/12 `odoo_dev` è cancellato e il config locale ha
  `db_name = torrepulia_cinematic_install`: a localhost compare solo il sito (non usare `dbfilter`:
  rompe i test HTTP anche con `--db-filter` da riga di comando; i test con `-d` funzionano).
- Test Odoo (147 al 25/10):
  `docker exec torrepulia-20-local-dev-odoo-1 bash -c 'odoo --db_host "$HOST" --db_user "$USER" --db_password "$PASSWORD" -d torrepulia_request_test -u website_torrepulia_theme,website_torrepulia_request,website_torrepulia_request_theme,website_torrepulia_request_campaign --stop-after-init --http-port=8079 --max-cron-threads=0 --test-enable --test-tags=/website_torrepulia_theme,/website_torrepulia_request,/website_torrepulia_request_theme,/website_torrepulia_request_campaign --log-level=test'`
- Test JS (48): `MSYS_NO_PATHCONV=1 docker exec -w /mnt/torrepulia/custom torrepulia-20-local-dev-odoo-1 bash -c 'node --test website_torrepulia_request*/tests/*.mjs'`
- Aggiornare il sito locale: stesso comando con `-d torrepulia_cinematic_install`,
  senza `--test-enable`, poi `docker restart torrepulia-20-local-dev-odoo-1`.
- Verifica visiva: Playwright in Python locale. Per servire il database giusto senza
  toccare la configurazione si usa un proxy locale su `:8090` che inoltra a `:8069`
  con una sessione legata a `torrepulia_cinematic_install` (script nella scratchpad
  della sessione precedente: ricrearlo se serve).

## Insidie già incontrate

- Log locali in DEBUG: i traceback `ir_access ... failed to evaluate domain` sono
  rumore del core, non errori.
- Odoo 20: i campi binari vogliono `BinaryValue`/stringa base64; Pillow in Odoo non
  carica il WebP finché non si importa `WebPImagePlugin`; per le cache dei template
  usare `env.transaction.invalidate_ormcache('templates')`.
- Aggiungere un attributo a un prodotto con una variante **archivia la variante** e
  ne crea di nuove; unità base e quantità vanno impostate su ogni variante.
- Le pillole delle varianti cambiano il radio selezionato, non la classe `active`.
- Nel Git Bash usare `MSYS_NO_PATHCONV=1` con percorsi `/mnt/...` e non chiamare
  `inspect.py` uno script Python (oscura il modulo standard).
- Il database locale è in modalità **ibrida** per scelta dell'utente: non ripristinarlo.
  Vi sono già l'attributo Filtrazione e le varianti 58-63 in campagna.
- libsass interpreta `max()`/`min()` con `env()` come funzioni Sass e la compilazione
  fallisce ("A css error occurred"): scrivere `Max(...)` come fa già il tema.
- Le migrazioni non devono forzare `lang='it_IT'`: il database di test non ha l'italiano.
  Usare la lingua predefinita del sito.
- Un template nuovo richiede `-u` del modulo: il solo riavvio con dev_mode non lo registra.
- La home salvata ha versioni `en_US`, `it_IT` (quella pubblica) e `_en_US` diverse: le
  migrazioni lavorano per elementi (`models/home_copy.py`), non per frasi esatte.
- Il sanitizer delle descrizioni prodotto (`website_description`) toglie gli `id`, anche
  scritti dal sistema: ancore da impostare via JS.
- La scheda prodotto riscrive l'URL con la variante (`?filtrazione-…`) e cancella l'hash.
- Se la versione del modulo in locale è già quella nuova, una migrazione aggiunta dopo non
  riparte: eseguirla a mano da `odoo shell`. In produzione parte normalmente.
- Odoo 20: i redirect 301/302 di `website.rewrite` valgono solo se nessuna rotta risponde
  (fallback 404); `/shop/<slug>-<id>` usa l'ID finale, quindi un vecchio ID esistente vince.
- Il popup di Odoo mette il focus sul secondo elemento attivabile (presume che il primo sia
  la X): nella barra dei cookie la X va per prima.
- Il metodo `get_current_website()` non esiste in Odoo 20: usare `self.env.website`.
- L'url di `website.page` è tradotto: cercare le pagine nella lingua del sito, come fa
  `_get_page_info`.
- libsass calcola `1.25rem + 2.2vw` dentro `clamp()` e fallisce: scrivere `calc(...)`.
- Odoo mette in cache le pagine pubbliche e la sitemap (12 ore): dopo un cambio, le verifiche
  da anonimo possono vedere la versione vecchia.
- Lo script di collaudo deve impostare il cookie `website_cookies_bar`: la barra dei
  cookie copre i pulsanti.
- Il modulo campagne esegue `_install_request_campaign_pages` a ogni `-u`: i cambi di testo
  vanno resi "una volta sola" con un passo nel backup (`visual_bullets_copy_v1`,
  `opening_facts_v2`) o un attributo sullo snippet (`data-hero-facts`).
- Template generici del tema che ereditano `website.layout` valgono per tutti i siti del
  database: agganci xpath robusti (`//header//t[...]`) e template di intestazione/footer
  legati al sito Torrepulia (`_torrepulia_scope_navigation`).
- In Git Bash gli heredoc con apici e caratteri speciali (€) si rompono: scrivere gli script
  in un file nella scratchpad ed eseguirlo.
- Odoo 20, carrello: dopo ogni modifica `updateQuickReorderSidebar` clicca `#quick_reorder_button`;
  se il tema lo toglie dalla pagina la rimozione resta in caricamento (errore JS). Nasconderlo
  (`d-none`, `views/checkout.xml`), mai rimuoverlo (22/12, tema 3.65.0).
