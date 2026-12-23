# Plandalf for feincms3

Place a Buy button to open a Checkout, an inline Checkout to pay on the page or a Deadline timer to show time remaining. Sellers need a Plandalf account. Free for your first $2k in sales. 

The visitor's browser loads a script from Plandalf at https://<host>/js/plandalf-sdk.js asynchronously on pages with an element or when Load on every page is on. It can request Checkout and timer data. No API key is needed. See https://plandalf.com/docs/help/troubleshooting#csp.

Use admin.plandalf.dev or your own subdomain of plandalf.dev without a scheme or path. Deadline timers need your shop's own host. Mode defaults to Live. For Test, add your site's address in Plandalf under Settings > Advanced > Test domains and connect a Stripe test account. Without both the checkout is live even when you choose Test.

Setup guide with screenshots: https://plandalf.com/docs/websites/feincms

## Install and use

Download [v1.0.0](https://github.com/plandalf/feincms3-plandalf/releases/download/v1.0.0/feincms3_plandalf-1.0.0-py3-none-any.whl).

Install the wheel with pip. Add "feincms3_plandalf" to INSTALLED_APPS and set PLANDALF = {"host": "admin.plandalf.dev", "mode": "live", "everywhere": False} in Django settings. Use your existing page app, Plugin base created by create_plugin_base(Page) and RegionRenderer.

In models.py after Plugin is defined

    from feincms3_plandalf import models as pd
    class Buy(pd.BuyButton, Plugin): pass
    class Checkout(pd.InlineCheckout, Plugin): pass
    class Timer(pd.DeadlineTimer, Plugin): pass

In the module defining your renderer import Buy, Checkout, Timer and pd from the page models, then register all three

    for model in (Buy, Checkout, Timer):
        renderer.register(model, pd.render)

In admin.py import the same three models and add these inlines to the page ContentEditor

    from feincms3_plandalf.admin import PlandalfInline
    # Inside PageAdmin
    inlines = [PlandalfInline.create(model=m) for m in (Buy, Checkout, Timer)]

Run python manage.py check, makemigrations, migrate and collectstatic. Use the existing regions context from renderer.regions_from_item(page). In the public template capture each rendered region and pass them together once before the closing body tag. For example

    {% load content_editor plandalf %}
    {% render_region regions "main" as body %}
    {{ body }}
    {% plandalf_sdk body %}

In page administration add a Plandalf plugin to the main region. Paste a Checkout link or slug or enter a Timer slug and save. Clear rendered page and region caches after changing settings. For a site using CSP, merge feincms3_plandalf.csp.sources(host) into the existing policy.

Back up data before removal. Remove plugin content, tag, imports, renderer registrations, inlines and concrete classes. Generate and review removal migrations and migrate before removing the app and wheel. Restart workers and purge page and region caches.

Tested with feincms3 7.8.0 and django-content-editor 11.1.1 on Django 5.2.20 (Python 3.11 to 3.14), 6.0.11 (3.12 to 3.14) and 6.1.4 (3.12 to 3.15).

MIT licence. See LICENSE.
