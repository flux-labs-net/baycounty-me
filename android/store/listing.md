# Google Play listing

Paste these into Play Console > Grow users > Store presence > Main store listing. The images are in this folder and in
the project files under `store-release/google-play/`.

## App name (30 characters max)

Civic Ledger

## Short description (80 characters max)

Local public records in plain English: taxes, beach, alerts, meetings.

## Full description (4,000 characters max)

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

## Category and tags

- Category: News & Magazines (or Education)
- Tags: Local news, Weather, Government (pick the closest Play offers)

## Contact details

- Email: hello@fluxlabs.net
- Website: https://baycounty.me
- Privacy policy: https://baycounty.me/privacy
- Delete account URL (Data safety asks for one): https://baycounty.me/account (sign in, then Delete account)

## Graphics

- App icon: `icon-512.png` (512 x 512, full square; Play rounds it).
- Feature graphic: `feature-graphic.png` (1024 x 500).
- Phone screenshots: `screenshots/` (8 shots, 1080 x 1920, 9:16). Upload in order; Play shows the first three most.
- Wear OS screenshots: `wear/` (4 shots, 384 x 384, square and unframed as Play asks). Only needed if the watch app is
  published with this release.
- No tablet set: the app isn't marked as designed for tablets.

The phone shots use made-up demo data (`.github/workflows/store-screenshots.yml`: invented restaurants, inspections
and beach day; no real person or business named) and are framed by `ios/scripts/store_screenshots.js`.

## Release notes (500 characters max)

```
<en-US>
Civic Ledger 1.0: local public records in plain English, starting with Bay County, Florida.
• My Street: beach flag, alerts, trash day and your tax bill for your address
• Ask: plain answers from public records, with the source
• Explore: five simple guides, from trash day to who runs your town
• Restaurant inspections, events, meetings and every public dataset
</en-US>
```

Your Play account needs 12 testers opted in to Closed testing for 14 days before the first Production release, so
this goes to the `alpha` (Closed testing) track first.
