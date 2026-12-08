import { Interaction } from '@web/public/interaction';
import { registry } from '@web/core/registry';
import { rpc } from '@web/core/network/rpc';

/**
 * Orci d'Autore: visitors get the collection in the page (models/orci.py). Logged-in users
 * see the saved placeholder, filled here; the cleanup puts it back, so the Builder never
 * saves prices or stock into the page.
 */
export class OrciCollection extends Interaction {
    static selector = '[data-tp-orci-collection]';
    async willStart() {
        if (this.el.querySelector('.tp-orci-grid, .tp-orci-empty')) return;
        try {
            this.data = await rpc('/torrepulia/orci', {});
        } catch {
            this.data = null;
        }
    }
    start() {
        if (!this.data?.html) return;
        const original = this.el.innerHTML;
        this.el.innerHTML = this.data.html;
        this.registerCleanup(() => { this.el.innerHTML = original; });
    }
}
registry.category('public.interactions').add('torrepulia.orci', OrciCollection);

/**
 * "Scrivi una dedica" (home, page, card) lands on the dedication jar with #scrivi-dedica:
 * the text field (added by website_sale once the custom value is selected) gets the cursor.
 */
export class OrciDedicationField extends Interaction {
    static selector = '.o_wsale_product_page';
    start() {
        // website_sale rewrites the address with the variant choices (and drops the hash): read the one we arrived with
        const arrived = performance.getEntriesByType('navigation')[0]?.name || window.location.href;
        if (!arrived.endsWith('#scrivi-dedica') && window.location.hash !== '#scrivi-dedica') return;
        const focus = () => {
            const field = this.el.querySelector('.variant_custom_value');
            if (!field) return false;
            field.scrollIntoView({ block: 'center', behavior: 'instant' });
            field.focus({ preventScroll: true });
            return true;
        };
        if (focus()) return;
        const observer = new MutationObserver(() => focus() && observer.disconnect());
        observer.observe(this.el, { childList: true, subtree: true });
        this.registerCleanup(() => observer.disconnect());
    }
}
registry.category('public.interactions').add('torrepulia.orci_dedication', OrciDedicationField);
