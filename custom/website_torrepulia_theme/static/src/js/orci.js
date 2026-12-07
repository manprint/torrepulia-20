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
