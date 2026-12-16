"""Custom 1.65px editorial line + terracotta/marsh-teal SVG icon system (24x24 grid) for Civic Ledger web pages."""


_PATHS = {
    'home': (
        '<path class="cl-ink" d="M3.5 10.5L12 3.5L20.5 10.5V20H3.5V10.5Z"/>'
        '<path class="cl-teal" d="M9.5 20V13.5H14.5V20"/>'
        '<circle class="cl-red-fill" cx="12" cy="9.2" r="1"/>'
    ),
    'tax': (
        '<rect class="cl-ink" x="4.5" y="3" width="15" height="18" rx="2.5"/>'
        '<path class="cl-ink" d="M8.5 8H15.5M8.5 16H11.5"/>'
        '<path class="cl-red" d="M8.5 12H13.5" stroke-width="2"/>'
        '<circle class="cl-teal-fill" cx="15" cy="16" r="1.2"/>'
    ),
    'dining': (
        '<path class="cl-ink" d="M4.5 15.5H19.5M10.5 6.2H13.5"/>'
        '<path class="cl-ink" d="M5.5 15.5C5.5 11.4 8.4 8.2 12 8.2C15.6 8.2 18.5 11.4 18.5 15.5"/>'
        '<path class="cl-teal" d="M9.5 12.2L11.2 13.9L14.8 10.5" stroke-width="1.9"/>'
        '<path class="cl-red" d="M6.5 18.5H17.5" stroke-width="1.9"/>'
    ),
    'events': (
        '<rect class="cl-ink" x="3.5" y="5" width="17" height="15.5" rx="2.5"/>'
        '<path class="cl-ink" d="M3.5 9.5H20.5M8 3.2V6.2M16 3.2V6.2"/>'
        '<rect class="cl-red-fill" x="8" y="12.5" width="3.5" height="3.5" rx="0.8"/>'
        '<path class="cl-teal" d="M14.5 14.2H17"/>'
    ),
    'beach': (
        '<path class="cl-teal" d="M3 16.5C5 14.8 7 14.8 9 16.5C11 18.2 13 18.2 15 16.5C17 14.8 19 14.8 21 16.5"/>'
        '<path class="cl-ink" opacity="0.55" d="M3 20C5 18.5 7 18.5 9 20C11 21.5 13 21.5 15 20C17 18.5 19 18.5 21 20"/>'
        '<path class="cl-ink" d="M9 14.5V4.5"/>'
        '<path class="cl-red-both" d="M9 4.8L17 7.6L9 10.6Z"/>'
    ),
    'parks': (
        '<path class="cl-ink" d="M12 3.5L6.5 12H10L5.5 17.5H18.5L14 12H17.5L12 3.5Z"/>'
        '<path class="cl-ink" d="M12 17.5V21"/>'
        '<path class="cl-teal" d="M6 20.5C8.5 19.3 15.5 19.3 18 20.5"/>'
    ),
    'schools': (
        '<path class="cl-ink" d="M3.5 5.8C6 5 9 5.3 12 7C15 5.3 18 5 20.5 5.8V18.5C18 17.7 15 18 12 19.6C9 18 6 17.7 3.5 18.5V5.8Z"/>'
        '<path class="cl-ink" d="M12 7V19.6"/>'
        '<path class="cl-teal" d="M15.5 6.4V12L17 10.9L18.5 12V6"/>'
    ),
    'meetings': (
        '<path class="cl-ink" d="M4.5 20H19.5M6.5 20V13.5H17.5V20"/>'
        '<circle class="cl-ink" cx="12" cy="8" r="2.8"/>'
        '<path class="cl-teal" d="M8.5 16.5H12"/>'
        '<path class="cl-red" d="M14.5 16.5H16" stroke-width="2.2"/>'
    ),
    'town': (
        '<path class="cl-ink" d="M3.5 9.5L12 4L20.5 9.5H3.5Z"/>'
        '<path class="cl-ink" d="M6.5 9.5V18.5M12 9.5V18.5M17.5 9.5V18.5"/>'
        '<path class="cl-red" d="M3.5 19.5H20.5" stroke-width="1.9"/>'
        '<circle class="cl-teal-fill" cx="12" cy="7.2" r="0.9"/>'
    ),
    'ask': (
        '<path class="cl-ink" d="M4.5 6.5C4.5 5.1 5.6 4 7 4H17C18.4 4 19.5 5.1 19.5 6.5V14C19.5 15.4 18.4 16.5 17 16.5H10.5L6 20V16.5H7C5.6 16.5 4.5 15.4 4.5 14V6.5Z"/>'
        '<path class="cl-red" d="M8.5 9.2H15.5" stroke-width="1.8"/>'
        '<path class="cl-teal" d="M8.5 12.2H12.5" stroke-width="1.8"/>'
    ),
    'alerts': (
        '<path class="cl-ink" d="M12 4L20.2 18.5H3.8L12 4Z"/>'
        '<path class="cl-red" d="M12 9.5V13.5" stroke-width="2"/>'
        '<circle class="cl-red-fill" cx="12" cy="16" r="1"/>'
    ),
    'library': (
        '<rect class="cl-ink" x="5" y="4.5" width="12.5" height="17" rx="2"/>'
        '<path class="cl-ink" d="M5 8H14M5 12H11"/>'
        '<path class="cl-teal" d="M17.5 7.5H20V16.5L18.75 15.6L17.5 16.5"/>'
        '<path class="cl-red" d="M8.5 16H14" stroke-width="2"/>'
    ),
    'search': (
        '<circle class="cl-ink" cx="10.8" cy="10.8" r="6.2"/>'
        '<path class="cl-red" d="M15.4 15.4L20 20" stroke-width="2"/>'
    ),
}


def civic_svg(name, size=20, cls=''):
    """Render an inline 24x24 custom Civic Ledger vector SVG."""
    body = _PATHS.get(name, '')
    extra = f' {cls}' if cls else ''
    return (
        f'<svg class="civic-ico{extra}" width="{size}" height="{size}" viewBox="0 0 24 24" '
        f'fill="none" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{body}</svg>'
    )
