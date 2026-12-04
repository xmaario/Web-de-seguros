# Outreach: getting links from resource pages

Goal: 2-5 good links a month from pages that list useful consumer resources.
We offer free tools and plain-English guides. We never pay for links, never
offer link swaps, and never send the same email to everyone.

## Best pages to link to (what we offer)

- Insurance basics quiz (students, 12 questions, teacher answer key): https://unpackinsurance.com/insurance-basics-quiz
- Gap insurance quiz: https://unpackinsurance.com/gap-insurance-quiz
- Liability limits calculator: https://unpackinsurance.com/liability-coverage-calculator
- Car insurance cost calculator: https://unpackinsurance.com/calculator
- Insurance glossary (50 terms): https://unpackinsurance.com/glossary
- Car insurance for new drivers: https://unpackinsurance.com/guides/car-insurance-for-new-drivers
- What homeowners insurance covers: https://unpackinsurance.com/guides/what-does-homeowners-insurance-cover

## Where to look (Google searches)

Copy one search at a time into Google (US results work best).

Library guides (best fit, often .edu or public libraries):
- `libguides "financial literacy" insurance`
- `libguides "car insurance" OR "auto insurance"`
- `library "ready reference" insurance "homeowners"`
- `inurl:libguides insurance "renters insurance"`

Teen and new drivers:
- `"teen drivers" resources "car insurance" links`
- `driving school "useful links" insurance`
- `"parents of teen drivers" resources insurance`

Car buying and loans:
- `credit union "financial education" "car buying" resources`
- `"first car" buying guide resources "gap insurance"`

Personal finance blogs:
- `"personal finance" "resources" "insurance" "tools I use"`
- `"best financial calculators" list car insurance`

Examples already found (check they are still live before writing):
- https://libguides.uww.edu/financial_literacy/insurance (university library, insurance guide)
- https://thrall.org/readyref/Insurance.html (public library, insurance reference)
- https://www.t-driver.com/resources/links/ (teen driving program, links page)
- https://www.ket.org/education/resources/young-driver-resources/ (young driver resources)

## How to pick a page

Good: it already links to other outside resources, it was updated in the last
2-3 years, a real person or library maintains it, and our page fits its topic.
Skip: pages full of casino or loan spam, pages that sell links, pages with no contact.

Find the contact: look for "Contact", "Ask a librarian", the guide author's
name and email (LibGuides show it), or the site's general email.

## Email templates (edit each one, mention their page by name)

Send from mario@unpackinsurance.com or contact@unpackinsurance.com.

### Library guide

Subject: A free resource for your insurance guide

Hi [name],

I came across your [guide name] guide while looking for good consumer
resources on insurance. It's really well organized.

I run UnpackInsurance, a free site that explains US car and home insurance in
plain English. No sign-up, no sales. We have a few free tools your students or
patrons might find useful, like a gap insurance quiz and a liability limits
calculator:

https://unpackinsurance.com/tools

If you think it fits the guide, feel free to add it. Either way, thanks for
putting this together.

Mario González Ordóñez
Founder and Editor, UnpackInsurance

### Teen driver or driving school page

Subject: Resource for parents of new drivers

Hi [name],

I saw your [page name] page. Lots of useful stuff for families with a new
driver.

One thing parents often ask about is insurance: whether to add the teen to
their policy, what coverage to pick, how to keep costs down. I wrote a free,
plain-English guide on it, with no sales pitch:

https://unpackinsurance.com/guides/car-insurance-for-new-drivers

If it's helpful for your readers, you're welcome to link to it.

Thanks,
Mario González Ordóñez
UnpackInsurance

### Credit union or car-buying resource page

Subject: Free gap insurance quiz for your members

Hi [name],

I noticed your [page name] page for members buying a car.

I built a free 1-minute quiz that helps people figure out if they owe more
than their car is worth and whether gap coverage makes sense. It runs in the
browser and doesn't collect any data:

https://unpackinsurance.com/gap-insurance-quiz

Happy to have it listed if you think members would find it useful.

Best,
Mario González Ordóñez
UnpackInsurance

### Follow-up (only once, 7-10 days later, only if no reply)

Subject: Re: [same subject]

Hi [name], just following up on my note below in case it got buried.
No worries if it's not a fit. Thanks!

Mario

## How to send (links that work)

**Update 2026-12-04: Brevo permanently disabled sending on this account** (cold outreach is not opt-in, so it breaks
Brevo's anti-spam policy; the same applies to other bulk/transactional ESPs). Brevo DNS records and tools/send_email.py were
removed the same day. Do not look for another ESP. Outreach must go from a normal mailbox, one email at a time (for example Google Workspace for
mario@). Gmail "Send as" mario@ through Brevo SMTP no longer works. The 4 texts in tools/outreach_pending/ are
on hold. The notes below are kept as history.

Do not send outreach through the Gmail connector: it rewrites every link (HTML or plain text) into a google.com/url redirect.
Send through Brevo instead (set up 2026-12-04): `python3 tools/send_email.py TO "Subject" body.txt`.
- Plain text only, with full `https://unpackinsurance.com/...` URLs. Brevo leaves plain-text links untouched; in HTML it wraps
  links in its click-tracking redirect (account setting, Transactional > Tracking; not changeable via API or headers).
- Sent from mario@unpackinsurance.com, DKIM-signed for unpackinsurance.com (DMARC pass, tested 2026-12-04).
  No copy is kept in Gmail (the owner prefers no BCC); replies go to mario@ and reach the Gmail inbox.
  Full send log: Brevo > Transactional > Logs.
- The Brevo API key is a network secret of the cloud environment (host api.brevo.com), never in the repo.
- Free plan: 300 emails a day. New accounts are paused after the first sends until Brevo activates SMTP
  ("Your SMTP account is not yet activated", HTTP 403); this also blocks Gmail "Send as" through Brevo.

## Rules

- 5-10 emails a week, each one personalized. Quality over volume.
- One follow-up maximum. Never argue or insist.
- Never offer money, a link back, or "guest post" swaps.
- Keep a simple log: date, site, page URL, contact, sent, follow-up, result.
- When someone adds the link, say thank you.

## Log

| Date drafted | Site | Page | Contact | Status |
|---|---|---|---|---|
| 2026-11-12 | UW-Whitewater Andersen Library | Financial Literacy guide, Understanding Insurance | refdesk@uww.edu | Sent 2026-11-12; no reply, follow-up sent 2026-11-26 (from mario@); resent 2026-12-04 via Brevo with working links + state page (earlier sends failed DMARC/links). Final contact |
| 2026-11-12 | Green River College Library | Financial Literacy guide | librarian@greenriver.edu | Sent 2026-11-12; no reply, follow-up sent 2026-11-26 (from mario@); resent 2026-12-04 via Brevo with working links + state page (earlier sends failed DMARC/links). Final contact |
| 2026-11-12 | Mendocino College Library | Financial Literacy guide | librarian@mendocino.edu | Sent 2026-11-12; no reply, follow-up sent 2026-11-26 (from mario@); resend 2026-12-04 blocked (Brevo SMTP account pending activation). Text ready, send once activated |
| 2026-11-12 | Flint Hills Technical College | Financial Literacy Resources guide | lworthen@fhtc.edu | Sent 2026-11-12; no reply, follow-up sent 2026-11-26 (from mario@); resent 2026-12-04 via Brevo with working links + state page (earlier sends failed DMARC/links). Final contact |
| 2026-11-12 | Clinton Public Library (Iowa) | Financial Resources page | reference@clintonpubliclibrary.us | Bounced (group only accepts internal senders). Try another contact |
| 2026-11-12 | Miami Public Library (Oklahoma) | Financial Literacy page | librarystaff@miamiokla.net | Sent 2026-11-12 (link sent in a follow-up); no reply, follow-up sent 2026-11-26 (from mario@); resend 2026-12-04 blocked (Brevo SMTP account pending activation). Text ready, send once activated |

| 2026-11-27 | Reynolds Community College Library | Personal Finance guide | library@reynolds.edu | Sent 2026-11-30 without link; link follow-up sent 2026-12-02 (state minimums page); resend 2026-12-04 blocked (Brevo SMTP account pending activation). Text ready, send once activated |
| 2026-11-27 | Metropolitan College of New York Library | Financial life cycle guide | library@mcny.edu | Sent 2026-11-30 without link; link follow-up sent 2026-12-02 (state minimums page); resent 2026-12-04 via Brevo with working links + state page (earlier sends failed DMARC/links). Final contact |
| 2026-11-27 | Cal State East Bay Library | Personal Finance guide | libhelp@csueastbay.libanswers.com | Sent 2026-11-30 without link; link follow-up sent 2026-12-02 (state minimums page); resend 2026-12-04 blocked (Brevo SMTP account pending activation). Text ready, send once activated |
| 2026-12-02 | Central Piedmont CC Library | Personal Financial Literacy guide, Ch. 8 Home and Auto Insurance | anne.roberts@cpcc.edu | Sent 2026-12-02 (hook: NC minimums raised to 50/100/50; state table + liability calculator); resent 2026-12-04 via Brevo with working links (first send failed DMARC, links not clickable). This counts as the one follow-up |
| 2026-12-02 | UNH Library | Financial Literacy, Insurance page | elizabeth.fowler@unh.edu | Sent 2026-12-02 (hook: NH has no mandate; state table + calculator); resent 2026-12-04 via Brevo with working links (first send failed DMARC, links not clickable). This counts as the one follow-up |
| 2026-12-02 | Marist University Library | Financial Literacy for Students, Buying a Car | Askalibrarian@marist.libanswers.com | Sent 2026-12-02 (gap quiz + upside-down loan guide); resent 2026-12-04 via Brevo with working links (first send failed DMARC, links not clickable). This counts as the one follow-up |
| 2026-12-02 | Northeastern Off Campus Engagement | Rental Insurance page (links ConsumerAffairs, MoneyGeek) | OffCampus@Northeastern.edu | Sent 2026-12-02 (renters guide); resent 2026-12-04 via Brevo with working links (first send failed DMARC, links not clickable). This counts as the one follow-up |
| 2026-12-02 | Purdue Libraries | Financial Literacy guide | zmayhook@purdue.edu | Sent 2026-12-02 (Indiana page, calculator, renters guide); resent 2026-12-04 via Brevo with working links (first send failed DMARC, links not clickable). This counts as the one follow-up |

| 2026-12-03 | Washtenaw CC Bailey Library | Financial Literacy guide (libguides.wccnet.edu/financial-literacy) | mledermann@wccnet.edu | Sent 2026-12-04 via Brevo, plain text, real links (hook: insurance basics quiz) |
| 2026-12-03 | Skidmore Scribner Library | Adulting guide, Apartments & Living Spaces | helpdesk@skidmore.edu (general, asked to forward) | Sent 2026-12-04 via Brevo, plain text, real links (renters guide + quiz) |

Batch 3 notes: WashU Getting a Car / Hidden Costs guides have no email on page (find owner). Monmouth renters page: only press contact, skip.
UMich off-campus and Penn State Wilkes-Barre block bots (Cloudflare), check manually. NAU renters page 404.

Next candidates: Cal State East Bay Personal Finance guide (libhelp@csueastbay.libanswers.com),
Boston College Personal Finance guide (email via guide), Atlanta University Center Financial Literacy guide (business librarian),
Elizabethtown CTC Financial Literacy guide (Katie Meyer).
Skipped: Middletown Thrall Library (no public email, only a form).

## Batch 2 candidates (2026-11-27), hook: state minimums table
- NYPL Personal Finance guide, Insurance page: https://libguides.nypl.org/personalfinance/Insurance_Auto_Life_PropertyCasualty_Health (contact via guide owner box)
- UNH Financial Literacy, Insurance: https://libraryguides.unh.edu/finlit/insurance
- Skidmore "Adulting" guide, Cars: https://libguides.skidmore.edu/adulting/cars
- Skip credit unions: most sell their own GAP products, low fit for linking to our quiz.

## Batch 4 candidates (2026-12-03), hook: insurance basics quiz
Contacts not confirmed yet (pages could not be opened from the cloud session; check the guide's owner box):
- NYPL Personal Finance guide, Insurance page: https://libguides.nypl.org/personalfinance/insurance
- Missouri S&T Financial Literacy guide: https://libguides.mst.edu/financialliteracy (possible: Business & Engineering liaison librarian)
- University of South Alabama Financial Literacy guide: https://libguides.southalabama.edu/finlit (MCOB Library)
- University of Maryland Financial Literacy guide: https://lib.guides.umd.edu/financialliteracy (Business & Economics librarian)
- Olympic College Financial Literacy guide: https://libguides.olympic.edu/FinancialLiteracy (Ask a Librarian email)
