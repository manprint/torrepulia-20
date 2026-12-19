from odoo import http
from odoo.addons.website_blog.controllers.main import WebsiteBlog


class TorrepuliaBlog(WebsiteBlog):
    # Odoo lists the Atom feed in the sitemap while its robots.txt disallows /blog/*/feed:
    # Search Console reports it as blocked. Readers of the feed find it in the page head.
    @http.route(sitemap=False)
    def blog_feed(self, blog, limit='15', **kwargs):
        return super().blog_feed(blog, limit=limit, **kwargs)
