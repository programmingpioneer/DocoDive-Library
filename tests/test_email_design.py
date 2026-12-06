"""Pure email rendering and legacy notification text; no delivery or app import."""
from html.parser import HTMLParser
import unittest

from email_design import (build_account_email, build_invitation_email,
                          build_security_email, email_button, email_layout,
                          email_text)
from notification_text import notification_text


class Markup(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.tags, self.links, self.tables = [], [], []
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        self.tags.append(tag)
        if tag == 'a':
            self.links.append(values)
        if tag == 'table':
            self.tables.append(values)


class EmailDesignTests(unittest.TestCase):
    def test_security_email_keeps_code_expiry_and_complete_plain_alternative(self):
        for minutes in (5, 10):
            mail = build_security_email('DocoDive team sign-in code', '012345', minutes=minutes)
            self.assertIn('012345', mail['html'])
            self.assertIn('012345', mail['text'])
            self.assertIn(f'{minutes} minutes', mail['text'])
            self.assertIn('Never share', mail['text'])
            self.assertEqual(mail['subject'], 'DocoDive team sign-in code')
            self.assertNotIn('<', mail['text'])

    def test_invitation_has_both_alternatives_roles_expiry_and_original_link(self):
        link = 'https://example.test/official-support/invitation/abc?x=1&y=2'
        mail = build_invitation_email(link, ('support', 'studio'))
        self.assertIn(link, mail['text'])
        self.assertIn(link, [item['href'] for item in Markup(mail['html']).links])
        for phrase in ('48 hours', 'verified personal account', 'Official Support', 'Studio'):
            self.assertIn(phrase, mail['text'])
        self.assertIn('Accept team invitation', mail['html'])

    def test_all_families_share_accessible_table_shell_without_remote_dependencies(self):
        for mail in (build_invitation_email('https://example.test/invite/abc'),
                     build_security_email('Confirm deletion', '123456'),
                     build_account_email('Account restored', ['Your account is active.'])):
            parser = Markup(mail['html'])
            self.assertTrue(parser.tables)
            self.assertTrue(all(t.get('role') == 'presentation' for t in parser.tables))
            self.assertTrue(all(tag not in parser.tags for tag in ('script', 'svg', 'iframe', 'img', 'form')))
            self.assertEqual(mail['html'].count('data-docodive-email="v1"'), 1)
            self.assertIn('lang="en"', mail['html'])
            self.assertIn('#4F46E5', mail['html'])
            self.assertIn('#2563EB', mail['html'])

    def test_dynamic_title_body_and_role_values_are_text(self):
        mail = build_account_email('<img src=x onerror=alert(1)>', ['A & B <script>oops</script>'])
        parser = Markup(mail['html'])
        self.assertNotIn('script', parser.tags)
        self.assertNotIn('img', parser.tags)
        self.assertIn('&lt;script&gt;', mail['html'])
        invitation = build_invitation_email('https://example.test/invite', ['<script>'])
        self.assertNotIn('script', Markup(invitation['html']).tags)

    def test_email_button_rejects_non_web_and_malformed_links(self):
        for link in ('javascript:alert(1)', '/user/reset', 'https:///reset',
                     'https://user:pass@example.test/', 'https://example.test/\r\ninject',
                     'https://example.test\\@evil.test/'):
            with self.subTest(link=link), self.assertRaises(ValueError):
                email_button(link, 'Continue')

    def test_html_alternative_preserves_urls_and_hides_styles_and_preheader(self):
        html = email_layout('Private inbox preview', 'Account', 'A title',
                            '<p>Read this update.</p>' + email_button('https://example.test/action', 'Continue'))
        plain = email_text(html)
        self.assertIn('Read this update.', plain)
        self.assertIn('https://example.test/action', plain)
        self.assertNotIn('Private inbox preview', plain)
        self.assertNotIn('@media', plain)
        self.assertNotIn('font-family', plain)

    def test_support_address_cannot_inject_a_link_or_mail_header(self):
        html = email_layout('Preview', 'Account', 'Title', '<p>Hello</p>',
                            support_email='help@example.test\r\nBcc: evil@example.test')
        self.assertNotIn('Bcc:', html)
        self.assertFalse(any(a['href'].startswith('mailto:') for a in Markup(html).links))


class NotificationTextTests(unittest.TestCase):
    def test_legacy_review_and_reply_messages_become_readable_plain_text(self):
        self.assertEqual(notification_text('<strong>A &amp; B</strong> has been approved ✅'),
                         'A & B has been approved ✅')
        self.assertEqual(notification_text('<strong>Reader</strong> replied on <em>Book</em><br><small>“Hello”</small>'),
                         'Reader replied on Book “Hello”')
        self.assertEqual(notification_text('&lt;strong&gt;Book&lt;/strong&gt; has been rejected ❌'),
                         'Book has been rejected ❌')

    def test_plain_text_comparisons_and_unknown_angle_brackets_are_preserved(self):
        self.assertEqual(notification_text('C++ <T> & 2 < 3'), 'C++ <T> & 2 < 3')
        self.assertEqual(notification_text(None), '')

    def test_unsafe_blocks_are_discarded_without_executing_markup(self):
        self.assertEqual(notification_text('Book<script>alert(1)</script> approved'), 'Book approved')
        self.assertNotIn('onerror', notification_text('<img src=x onerror=alert(1)>Book approved'))


if __name__ == '__main__':
    unittest.main()
