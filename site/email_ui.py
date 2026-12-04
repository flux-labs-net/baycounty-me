"""Python twin of api/_email_ui.js: the shared BayCounty.me email layout (the "Briefing" look), for the senders written
in Python (the agenda watcher and the workflow alerts). Only the pieces those notices use. Keep it in step with the JS
file: api/__tests__/email-ui.test.js renders the same notice with both and fails if the HTML differs."""
import html as _html

SITE = 'https://baycounty.me'
F = "Inter,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "'IBM Plex Mono',Consolas,'Courier New',monospace"
C = {'bg': '#E9EDF2', 'card': '#FFFFFF', 'sunken': '#F3F5F8', 'ink': '#111827', 'muted': '#4B5563', 'faint': '#6B7280', 'line': '#E5E8EE',
     'link': '#1E3A76', 'btn': '#1E3A76', 'btnTx': '#FFFFFF', 'salmon': '#FF8C82', 'accent': '#1E3A76'}
TONES = {'blue': ('#E8EEF8', '#1E3A76'), 'teal': ('#E3F4F1', '#0F766E'), 'amber': ('#FDF3DF', '#8A5A0B'), 'salmon': ('#FCE9E7', '#B3261E'),
         'green': ('#E7F5EC', '#15803D')}
TONES_DARK = {'blue': ('#1C2A40', '#A9C1F0'), 'teal': ('#0F2E2A', '#5ED0C0'), 'amber': ('#33270F', '#FFC86B'), 'salmon': ('#3A1714', '#FF8A80'),
              'green': ('#12301F', '#5FD38A')}
BANDS = {'blue': ('#1E3A76', '#C9D6F0'), 'teal': ('#0F766E', '#C5E8E3'), 'amber': ('#8A5A0B', '#F5E1BF'), 'salmon': ('#B3261E', '#F8D3CF'),
         'green': ('#15803D', '#CDEBD7')}
BANDS_DARK = {'blue': ('#1B2C4F', '#B7C3DA'), 'teal': ('#0C3D39', '#A9D6CF'), 'amber': ('#3D2A0B', '#E8D2AC'), 'salmon': ('#5C1A16', '#F0C2BD'),
              'green': ('#123B22', '#B5DEC2')}
DARK = [
    ('bc-bg', 'background-color', '#0B0F14'), ('bc-card', 'background-color', '#141A22'), ('bc-sk', 'background-color', '#1A212B'),
    ('bc-btn', 'background-color', '#A9C1F0'), ('bc-ln', 'border-color', '#252E3A'), ('bc-rule', 'border-color', '#A9C1F0'),
    ('bc-ink', 'color', '#E8EDF4'), ('bc-mu', 'color', '#A2ACBA'), ('bc-fa', 'color', '#8590A0'), ('bc-lk', 'color', '#A9C1F0'),
    ('bc-btx', 'color', '#0B0F14'), ('bc-sal', 'color', '#FF8C82'), ('bc-acc', 'color', '#A9C1F0'),
] + [x for t, (bg, fg) in TONES_DARK.items() for x in (('bc-tb-' + t, 'background-color', bg), ('bc-tf-' + t, 'color', fg), ('bc-tr-' + t, 'border-color', fg))] \
  + [x for t, (bg, fg) in BANDS_DARK.items() for x in (('bc-band-' + t, 'background-color', bg), ('bc-ob-' + t, 'color', fg))]
ABOUT = 'BayCounty.me puts Bay County, Florida public records in plain view. Built by Flux Labs in Panama City.'


def esc(s):
    return _html.escape('' if s is None else str(s), quote=True).replace('&#x27;', '&#39;')


def dark_css():
    rules = ''.join('.%s{%s:%s!important}' % r for r in DARK)
    ogs = ''.join('[data-%s] .%s{%s:%s!important}' % ('ogsc' if p == 'color' else 'ogsb', c, p, v) for c, p, v in DARK if p != 'border-color')
    return '@media (prefers-color-scheme:dark){%s}%s' % (rules, ogs)


HEAD_CSS = ('body{margin:0;padding:0;-webkit-text-size-adjust:100%}a{text-decoration:none}table{border-collapse:separate}'
            '@media (max-width:620px){.bc-px{padding-left:20px!important;padding-right:20px!important}.bc-h1{font-size:27px!important;line-height:32px!important}'
            '.bc-out{padding-left:0!important;padding-right:0!important;padding-top:0!important}.bc-sheet{border-radius:0!important}.bc-stat{font-size:22px!important;line-height:26px!important}}') + dark_css()


def _tone(t):
    return t if t in TONES else 'blue'


def _t(cls='', style=''):
    return '<table role="presentation" %swidth="100%%" cellpadding="0" cellspacing="0" border="0"%s>' % (
        'class="%s" ' % cls if cls else '', ' style="%s"' % style if style else '')


def p(html, muted=False, mb=14, size=15, lh=24, center=False):
    return '<p class="%s" style="margin:0 0 %dpx 0;%sfont-family:%s;font-size:%dpx;line-height:%dpx;color:%s">%s</p>' % (
        'bc-mu' if muted else 'bc-ink', mb, 'text-align:center;' if center else '', F, size, lh, C['muted'] if muted else C['ink'], html)


def small(html, mb=0):
    return p(html, muted=True, mb=mb, size=13, lh=20)


def band(tone='blue', eyebrow='', title='', sub='', kicker=''):
    t = tone if tone in BANDS else 'blue'
    bg, fg2 = BANDS[t]
    head = (_t() + '<tr><td style="font-family:%s;font-size:16px;line-height:20px;font-weight:800;letter-spacing:-0.2px">'
            '<a href="%s" style="color:#FFFFFF;text-decoration:none">BayCounty<span class="bc-sal" style="color:%s">.me</span></a></td>'
            '<td class="bc-ob-%s" align="right" style="font-family:%s;font-size:11px;line-height:20px;font-weight:700;letter-spacing:0.8px;text-transform:uppercase;color:%s">%s</td></tr></table>'
            % (F, SITE, C['salmon'], t, F, fg2, kicker or ''))
    body = ''
    if title:
        body = ('<div style="height:26px;line-height:26px;font-size:1px">&nbsp;</div>' +
                (('<div class="bc-ob-%s" style="font-family:%s;font-size:12px;line-height:16px;font-weight:700;letter-spacing:1.3px;text-transform:uppercase;color:%s;margin-bottom:8px">%s</div>'
                  % (t, F, fg2, eyebrow)) if eyebrow else '') +
                '<div class="bc-h1" style="font-family:%s;font-size:31px;line-height:37px;font-weight:800;letter-spacing:-0.8px;color:#FFFFFF">%s</div>' % (F, title) +
                (('<div class="bc-ob-%s" style="font-family:%s;font-size:15px;line-height:23px;color:%s;margin-top:8px">%s</div>' % (t, F, fg2, sub)) if sub else ''))
    return '<td class="bc-band-%s bc-px" bgcolor="%s" style="background-color:%s;padding:%s">%s%s</td>' % (
        t, bg, bg, '24px 36px 28px 36px' if title else '20px 36px', head, body)


def a(href, label, style=''):
    return '<a class="bc-lk" href="%s" style="color:%s;text-decoration:none;%s">%s</a>' % (esc(href), C['link'], style, label)


def foot_link(href, label):
    return '<a class="bc-mu" href="%s" style="color:%s;text-decoration:underline">%s</a>' % (esc(href), C['muted'], label)


def pill(t, text):
    t = _tone(t)
    return ('<span class="bc-tb-%s bc-tf-%s" style="display:inline-block;font-family:%s;font-size:12px;line-height:16px;font-weight:700;padding:4px 9px;'
            'border-radius:3px;background-color:%s;color:%s;white-space:nowrap">%s</span>' % (t, t, F, TONES[t][0], TONES[t][1], text))


def button(href, label, mt=8, mb=18):
    return (_t('', 'margin:%dpx 0 %dpx 0' % (mt, mb)) + '<tr><td class="bc-btn" align="center" bgcolor="%s" style="background-color:%s;border-radius:4px;padding:15px 20px">'
            '<a class="bc-btx" href="%s" style="font-family:%s;font-size:15px;line-height:18px;font-weight:700;color:%s;text-decoration:none;display:inline-block">%s</a></td></tr></table>'
            % (C['btn'], C['btn'], esc(href), F, C['btnTx'], esc(label)))


def _box(inner, m, cls, s):
    return (_t('', 'margin:%s' % m) + '<tr><td class="bc-sk %s" bgcolor="%s" style="background-color:%s;border-radius:4px;%s">%s</td></tr></table>'
            % (cls, C['sunken'], C['sunken'], s, inner))


def note(html):
    return _box(html, '6px 0 16px 0', 'bc-mu', 'padding:13px 16px;font-family:%s;font-size:13px;line-height:20px;color:%s' % (F, C['muted']))


def quote(text):
    return _box(esc(text).replace('\r\n', '<br>').replace('\n', '<br>'), '2px 0 18px 0', 'bc-ink',
                'padding:16px 18px;font-family:%s;font-size:14px;line-height:22px;color:%s' % (F, C['ink']))


def facts(rows):
    out = []
    for i, (k, v) in enumerate(rows):
        top = 'border-top:1px solid %s;' % C['line'] if i else ''
        out.append('<tr><td class="bc-fa bc-ln" width="110" valign="top" style="padding:10px 12px 10px 0;%sfont-family:%s;font-size:11px;line-height:20px;font-weight:700;'
                   'letter-spacing:0.8px;text-transform:uppercase;color:%s">%s</td>'
                   '<td class="bc-ink bc-ln" valign="top" style="padding:10px 0;%sfont-family:%s;font-size:14px;line-height:20px;font-weight:500;color:%s;word-break:break-word">%s</td></tr>'
                   % (top, F, C['faint'], k, top, F, C['ink'], v))
    return _t('', 'margin:4px 0 16px 0') + ''.join(out) + '</table>'


def list_rows(rows):
    """Rows with a status pill: [(tone, label, html), ...]."""
    return (_t('', 'margin:0 0 16px 0') + ''.join(
        '<tr><td class="bc-ln" style="padding:11px 0;border-bottom:1px solid %s"><table role="presentation" cellpadding="0" cellspacing="0" border="0"><tr>'
        '<td valign="top" style="padding:1px 10px 0 0;white-space:nowrap">%s</td>'
        '<td class="bc-ink" valign="top" style="font-family:%s;font-size:14px;line-height:21px;color:%s;word-break:break-word">%s</td></tr></table></td></tr>'
        % (C['line'], pill(t, label), F, C['ink'], html) for t, label, html in rows) + '</table>')


def preheader(text):
    if not text:
        return ''
    return ('<div style="display:none;max-height:0;overflow:hidden;mso-hide:all;font-size:1px;line-height:1px;opacity:0">%s%s</div>'
            % (esc(text), '&#8199;&#65279;&#847; ' * 40))


def admin_footer(why='Admin notice. Sent to BayCounty.me admins only.'):
    return '%s %s' % (why, foot_link(SITE + '/admin', 'Open admin'))


def layout(title, body, preheader_text='', kicker='', hero_args=None, footer=ABOUT):
    """hero_args: (tone, icon, eyebrow, title) or None (a slim navy band). The icon is ignored, as in the JS layout."""
    pad = 'padding-left:36px;padding-right:36px'
    tone, _ic, eyebrow, htitle = hero_args if hero_args else ('blue', None, '', '')
    return ('<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="X-UA-Compatible" content="IE=edge">'
            '<meta name="color-scheme" content="light dark"><meta name="supported-color-schemes" content="light dark"><title>' + esc(title) + '</title>'
            '<!--[if !mso]><!--><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&amp;family=IBM+Plex+Mono:wght@600&amp;display=swap"><!--<![endif]-->'
            "<!--[if mso]><style>*{font-family:'Segoe UI',Arial,sans-serif!important}</style><![endif]-->"
            '<style>' + HEAD_CSS + '</style></head>\n'
            '<body class="bc-bg" style="margin:0;padding:0;background-color:' + C['bg'] + '">' + preheader(preheader_text) + '\n'
            '<table class="bc-bg" role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="' + C['bg'] + '" style="background-color:' + C['bg'] + '"><tr><td class="bc-out" align="center" style="padding:28px 12px 36px 12px">\n'
            '<table role="presentation" width="600" cellpadding="0" cellspacing="0" border="0" style="width:100%;max-width:600px">\n'
            '<tr><td><table role="presentation" class="bc-sheet" width="100%" cellpadding="0" cellspacing="0" border="0" style="border-radius:4px;overflow:hidden">\n'
            '<tr>' + band(tone, eyebrow, htitle, '', kicker) + '</tr>\n'
            '<tr><td class="bc-card bc-px" bgcolor="' + C['card'] + '" style="background-color:' + C['card'] + ';padding-top:' + ('24' if hero_args else '28') + 'px;padding-bottom:22px;' + pad + '">' + body + '</td></tr>\n'
            '</table></td></tr>\n'
            '<tr><td class="bc-mu bc-px" style="padding:20px 36px 0 36px;font-family:' + F + ';font-size:12px;line-height:19px;color:' + C['muted'] + '">' + footer + '</td></tr>\n'
            '</table></td></tr></table></body></html>')


def admin_notice(subject, body, preheader_text='', kicker='', tone='blue', ic='bell', eyebrow='', title='', footer=None):
    """Full HTML for an admin notice (the plain-text part is the caller's)."""
    return layout(subject, body, preheader_text, kicker, (tone, ic, eyebrow, title), footer or admin_footer())
