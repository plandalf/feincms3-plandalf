from types import SimpleNamespace
import unittest
from .core import context, settings_for, slug


class Tests(unittest.TestCase):
    def test_settings(self):
        self.assertEqual(settings_for({}), ('admin.plandalf.dev', 'live'))
        for host in ['plandalf.dev', 'a.plandalf.dev/', 'evil.plandalf.dev.x', 'bad-.plandalf.dev', None, 'a.plandalf.dev\n']:
            with self.assertRaisesRegex(ValueError, 'Plandalf host'):
                settings_for({'host': host})

    def test_content(self):
        self.assertEqual(slug(" https://test.org/item/slug/?a=1 ", True), "slug")
        self.assertFalse(slug('https://[', True))
        for value in ['<img>', '', '"', 'bad slug']:
            self.assertFalse(context(SimpleNamespace(kind='timer', timer=value), {}))
            self.assertFalse(context(SimpleNamespace(kind='inline', link=value), {}))
        data = SimpleNamespace(kind='inline', link='abc', mode='')
        self.assertEqual(context(data, {'mode':'test'})['mode'], 'test')
        data.mode = 'bad'
        self.assertFalse(context(data, {}))


    def test_policy(self):
        from .csp import sources
        policy = sources()
        self.assertEqual({k:len(v) for k,v in policy.items()}, {
            'script-src-elem':5, 'frame-src':5, 'connect-src':6,
            'style-src-elem':2, 'font-src':2, 'img-src':5})
        self.assertIn("https://hooks.stripe.com", policy["frame-src"])
        self.assertIn("'unsafe-inline'", policy["style-src-elem"])
