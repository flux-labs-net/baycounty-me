# App Store listing

Paste these into App Store Connect > Civic Ledger > App Store (iOS app, version 1.0). Every field is within Apple's
character limit (in brackets). The images are in `screenshots/`, `watch/` and `creative/` here, and in the project
files under `store-release/app-store/`.

## App Information (applies to every version)

| Field | Value |
|---|---|
| Name (30) | Civic Ledger |
| Subtitle (30) | Your county, in plain English |
| Primary category | Reference |
| Secondary category | News |
| Content rights | Yes, it shows third-party content, and you have the rights: Florida public records (Chapter 119), credited to their source |
| Age rating | See "Age rating answers" below; expect 4+ |
| Privacy policy URL | https://baycounty.me/privacy |

The store name matches the home screen name. Bay County is the first place the app covers, so the name and art
don't say "Bay County"; the description and keywords carry it so county searches still find the app. If App Store
Connect says "Civic Ledger" is taken, use "Civic Ledger: Public Records" (28).

## Version 1.0

**Promotional text (170).** Can be changed any time without a new build.

```
Your county in plain English: the beach flag, alerts near your street, trash day, your tax bill, meetings and restaurant inspections. Every answer has a source.
```

**Description (4,000)**

```
Civic Ledger puts your local public records in one place, in plain English. It's free and independent, and it covers Bay County, Florida and all nine of its local governments: Bay County, Bay District Schools, Panama City, Panama City Beach, Lynn Haven, Callaway, Springfield, Parker and Mexico Beach.

MY STREET

• Enter your address once and see what matters today: the beach flag, alerts near you, trash day and your estimated property tax.
• Tell it whether you own or rent, and the cards change to fit.
• Simple view shows four everyday answers. Switch to Full when you want everything.

ASK

• Type a question in your own words: "Why did my tax bill change?", "Is the beach safe today?", "When is the next meeting?"
• Answers come straight from public records, with the source attached. An AI assistant can write a longer answer from those records when you want one.

EXPLORE

• Five plain guides: home, utilities and trash; property taxes and bills; beaches, parks and dining; schools and meetings; your town and its officials.
• Your tax bill, slice by slice: what schools, the county, your city and each district take from every dollar, and how it changed.
• State restaurant inspections for every kitchen in the county, explained.
• Events from every town, the library and the chambers.

PUBLIC RECORDS LIBRARY

• For the deep dives: budgets by year, contracts and vendors, how every official voted, campaign money, audits, CRA spending and every dataset we keep, each with its source and a download.

WHERE IT COMES FROM

Every figure comes from a public record: budgets, audits, meeting agendas and minutes, campaign finance reports, state business filings, map layers and state inspection data. Each one links to its source. New records arrive every day without an app update.

INDEPENDENT AND PRIVATE

Civic Ledger is built in Panama City by Flux Labs, the team behind BayCounty.me. It is not run by, and does not speak for, any government, and isn't paid for by any government, candidate or campaign. No ads and no tracking. An account is optional: sign in with a code sent to your email to save your home and get alerts, and delete it in the app at any time. "Use my location" is used once on your phone and never sent to us.
```

**Keywords (100).** Commas, no spaces after them. Words in the name and subtitle are already indexed, so they're left out.

```
panama city,lynn haven,callaway,bay county,florida,beach flag,property tax,trash day,meetings,alerts
```

| Field | Value |
|---|---|
| Support URL | https://baycounty.me/about#contact |
| Marketing URL | https://baycounty.me |
| Copyright | 2026 Flux Labs |
| What's New | Leave empty for 1.0 (Apple hides it on a first release) |

## App Review information

- Sign-in required: **No**. Leave "Sign-in required" unchecked: the app works fully without an account, and the optional account signs in with a one-time code sent to any email address (no password), so reviewers can use their own email.
- Contact: Jeremy, hello@fluxlabs.net, your phone number.
- Notes:

```
Civic Ledger is a free, read-only guide to public records for Bay County, Florida. Everything works without an account. All data is published public records (budgets, contracts, votes, meetings, campaign finance reports, state inspections) from Bay County, its cities, the school district, the Supervisor of Elections and the State of Florida; each record links to its source. The app is independent and is not affiliated with any government. The Ask tab answers from those public records; its optional longer answers are written by an AI assistant from the same records and show their sources. An account is optional: tap the person icon at the top of My Street, then Sign in, which sends a one-time code to any email address; you can then save a home address and turn on alerts for emergencies and boil-water notices near it. The account can be deleted in the app (person icon > Settings > Delete account). Location is optional: "Use my location" finds the nearest address once and does not store or send it. To try address features, use 825 Ohio Ave, Lynn Haven. The Apple Watch app shows today's alerts, trash day and beach flag for the saved home.
```

## App Privacy (the "nutrition label")

The optional account and the anonymous usage counts mean the app **collects data**. Answer "Yes, we
collect data from this app", then add these four types. None is **used for tracking**.

| Category | Data type | Linked to the user? | Purpose | Why |
|---|---|---|---|---|
| Contact Info | Email Address | Yes | App Functionality | Sign-in code and home emails |
| Contact Info | Name | Yes | App Functionality | The optional first name on the account |
| Contact Info | Physical Address | Yes | App Functionality | The saved home, used to find what's nearby |
| Usage Data | Product Interaction | **No** | Analytics | Once-a-day anonymous counts: times opened, screens viewed, app version (no device id; can be turned off in About) |

Nothing else: no location (it's used on the phone and not sent), no identifiers, diagnostics or ads.
This matches `PrivacyInfo.xcprivacy` and https://baycounty.me/privacy. Account deletion is in the app
(person icon on My Street > Settings > Delete account), which Apple requires for any app with account sign-up.

## Age rating answers

Every content question (violence, sexual content, profanity, drugs, gambling, horror, medical, contests) is
**None**. Then:

- Unrestricted web access: **No** (pages open in Safari view from baycounty.me links; there's no browser or address bar).
- Messaging or chat: **No** (alerts are one-way notices from us).
- User-generated content: **No**.
- Advertising: **No**.
- Parental controls, age assurance: **No**.

Expected rating: **4+**.

## Pricing and availability

- Price: Free.
- Availability: United States is enough (it's a Bay County app); all countries is fine too.
- Device: iPhone only (iPad runs it in iPhone mode; no iPad screenshots needed).

## Screenshots and art

- `screenshots/`: 6.9" iPhone set, 9 shots, 1320 x 2868. App Store Connect scales them for every smaller iPhone, so
  no other iPhone size is needed. Upload in order; the first three show in search results.
- `watch/`: Apple Watch set, 4 shots, 416 x 496 (the app ships a watch app, so Apple asks for at least one).
- `creative/app-icon-1024.png`: the icon, also built into the app (App Store Connect takes it from the build).
- No iPad set: the app is iPhone only (an iPad runs it in iPhone mode).

The shots use made-up demo data (`.github/workflows/store-screenshots.yml` runs the app against
`store/demo_server.py`): the restaurants, inspections and beach day are invented, and no real person or business is
named. Events, meetings and tax rates are the live site's. Captions are in `captions.json`; to rebuild the framed set
from the workflow's artifacts run `python3 store/build_assets.py <store-ios dir> <store-android dir>`.
