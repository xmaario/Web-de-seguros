"""Site generator: assembles the static HTML pages from tools/content/*.html.

Usage (from the repo root):  python3 tools/build.py
Output is plain static HTML written to the repo root; hosting needs no build step.
Add --html-links to keep .html links (for local static previews)."""
import os, sys, glob, re, json, html, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "content")
args = [a for a in sys.argv[1:] if not a.startswith("--")]
OUT = args[0] if args else os.path.dirname(HERE)
# Clean URLs (no .html) for the live site; --html-links keeps .html for static previews.
CLEAN = "--html-links" not in sys.argv
SITE = "https://unpackinsurance.com"
BRAND = "UnpackInsurance"
AUTHOR = "Mario González Ordóñez"
AUTHOR_LINKEDIN = "https://www.linkedin.com/in/mario-gonzalez-08722b44b"
ADSENSE = "ca-pub-1518517555331596"
OG_IMAGE = SITE + "/images/og-image.png"


def og_image(meta):
    """Per-article social image (images/og/<slug>.jpg, made by tools/og_images.js) or the site default."""
    slug = os.path.splitext(os.path.basename(meta["path"]))[0]
    if meta.get("type") == "article" and os.path.exists(os.path.join(os.path.dirname(HERE), "images", "og", slug + ".jpg")):
        return SITE + "/images/og/" + slug + ".jpg"
    return OG_IMAGE

NAV = [
    ("car-insurance.html", "Car Insurance"),
    ("home-insurance.html", "Home Insurance"),
    ("tools.html", "Tools"),
    ("guides/index.html", "Guides"),
    ("glossary.html", "Glossary"),
    ("about.html", "About"),
    ("contact.html", "Contact"),
]

DISCLOSURE = (f"{BRAND} is not an insurance company or agency. We don't sell insurance, collect leads "
              "or accept paid placements. The site may show ads, which never affect what we write. "
              "Calculator estimates are illustrative and not offers of coverage.")

LOGO_SVG = ('<svg class="brand-mark" viewBox="0 0 32 32" aria-hidden="true" focusable="false">'
            '<rect width="32" height="32" rx="8" fill="currentColor"/>'
            '<path d="M9 15.5h14V24H9z M9 15.5L6.5 11h7l2.5 4.5 2.5-4.5h7L23 15.5" fill="none" stroke="#fff" '
            'stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/></svg>')

ART = {"Car insurance": "images/illustration-car.svg", "Home insurance": "images/illustration-home.svg"}

CAT_CLASS = {"Car insurance": "cat-car", "Home insurance": "cat-home"}

CUR = ' aria-current="page"'

# Official and authoritative sources listed at the end of guides ("sources:" header, comma-separated ids).
# Only stable pages of government agencies, state regulators' association and nonprofit institutes.
SOURCES = {
    "naic-doi": ("Find your state insurance department",
                 "National Association of Insurance Commissioners (NAIC)",
                 "https://content.naic.org/state-insurance-departments"),
    "naic": ("Consumer insurance information and complaint tools",
             "National Association of Insurance Commissioners (NAIC)",
             "https://content.naic.org/"),
    "iii-auto": ("Auto insurance basics",
                 "Insurance Information Institute (Triple-I)",
                 "https://www.iii.org/publication/insurance-handbook/insurance-basics/auto-insurance-basics"),
    "cfpb-auto": ("Auto loans: tools and guides",
                  "Consumer Financial Protection Bureau (CFPB)",
                  "https://www.consumerfinance.gov/consumer-tools/auto-loans/"),
    "cfpb-crc": ("List of consumer reporting companies, including insurance claims history reports",
                 "Consumer Financial Protection Bureau (CFPB)",
                 "https://www.consumerfinance.gov/consumer-tools/credit-reports-and-scores/consumer-reporting-companies/companies-list/"),
    "nhtsa-recalls": ("Check your vehicle for safety recalls",
                      "National Highway Traffic Safety Administration (NHTSA)",
                      "https://www.nhtsa.gov/recalls"),
    "floodsmart": ("National Flood Insurance Program (NFIP)",
                   "FEMA, FloodSmart.gov",
                   "https://www.floodsmart.gov/"),
    "iii-compulsory": ("Background on: Compulsory auto/uninsured motorists (state minimum limits table)",
                       "Insurance Information Institute (Triple-I)",
                       "https://www.iii.org/article/background-on-compulsory-auto-uninsured-motorists"),
    "nj-dobi-auto": ("Everything Auto 2026: New Jersey auto insurance guide",
                     "New Jersey Department of Banking and Insurance",
                     "https://www.nj.gov/dobi/division_consumers/pdf/everythingauto2026.pdf"),
    "ca-dmv-fr": ("Financial responsibility and insurance requirements",
                  "California Department of Motor Vehicles",
                  "https://www.dmv.ca.gov/portal/driver-education-and-safety/financial-responsibility-insurance-requirements/"),
    "ca-cdi": ("California Department of Insurance", "State of California", "https://www.insurance.ca.gov/"),
    "tx-dps-sr22": ("Financial Responsibility Insurance Certificate (SR-22)", "Texas Department of Public Safety",
                    "https://www.dps.texas.gov/node/676"),
    "tx-tdi": ("How to shop smart for auto insurance", "Texas Department of Insurance",
               "https://tdi.texas.gov/consumer/auto-insurance-shopping-guide.html"),
    "fl-hsmv": ("Florida insurance requirements", "Florida Department of Highway Safety and Motor Vehicles",
                "https://flhsmv.gov/insurance/"),
    "ny-dmv": ("Auto liability insurance requirements", "New York State Department of Motor Vehicles",
               "https://dmv.ny.gov/insurance/auto-liability-insurance"),
    "pa-dmv": ("Insurance law overview and frequently asked questions", "Pennsylvania Department of Transportation (PennDOT)",
               "https://www.pa.gov/agencies/dmv/faqs/motor-vehicle-faqs/insurance-law-faqs.html"),
    "pa-pid": ("Auto insurance", "Pennsylvania Insurance Department",
               "https://www.pa.gov/agencies/insurance/consumer-help-center/learn-about-insurance/auto-insurance"),
    "il-doi": ("Illinois Department of Insurance", "State of Illinois", "https://idoi.illinois.gov/"),
    "oh-bmv": ("Insurance non-compliance suspensions", "Ohio Bureau of Motor Vehicles",
               "https://bmv.ohio.gov/susp-ins-noncomply.aspx"),
    "ga-dor": ("Registration suspension for insurance lapses", "Georgia Department of Revenue, Motor Vehicle Division",
               "https://dor.georgia.gov/motor-vehicles/insurance/registration-suspension"),
    "nc-dmv": ("Insurance requirements", "North Carolina Division of Motor Vehicles",
               "https://www.ncdot.gov/dmv/title-registration/insurance-requirements"),
    "mi-auto": ("Michigan auto insurance: frequently asked questions", "Michigan Department of Insurance and Financial Services",
                "https://www.michigan.gov/autoinsurance/frequently-asked-questions"),
    "nj-mvc": ("Insurance requirements", "New Jersey Motor Vehicle Commission",
               "https://nj.gov/mvc/vehicles/insurancerequirements.htm"),
    "va-dmv": ("Insurance requirements: general information", "Virginia Department of Motor Vehicles",
               "https://www.dmv.virginia.gov/businesses/insurance/general-info"),
    "wa-oic": ("What's covered under an auto policy", "Washington State Office of the Insurance Commissioner",
               "https://www.insurance.wa.gov/whats-covered-under-auto-policy"),
    "az-mvd": ("Vehicle insurance information", "Arizona Department of Transportation, Motor Vehicle Division",
               "https://azdot.gov/mvd/services/vehicle-services/vehicle-insurance-information"),
    "ma-doi": ("Auto Insurance 101 and 102: A crash course in coverage and claims", "Massachusetts Division of Insurance",
               "https://www.mass.gov/info-details/auto-insurance-101-and-102-a-crash-course-in-coverage-and-claims"),
    "tn-safety": ("Financial responsibility laws", "Tennessee Department of Safety and Homeland Security",
                  "https://www.tn.gov/safety/driver-services/reinstatements-and-moving-violations/reinstatements/frlawindex.html"),
    "in-bmv": ("Proof of financial responsibility", "Indiana Bureau of Motor Vehicles",
               "https://www.in.gov/bmv/licenses-permits-ids/suspension-and-reinstatement/proof-of-financial-responsibility/"),
    "co-doi": ("Auto insurance", "Colorado Division of Insurance",
               "https://doi.colorado.gov/insurance-products/auto-insurance"),
    "mn-commerce": ("Auto insurance basics", "Minnesota Department of Commerce",
                    "https://mn.gov/commerce/insurance/auto/basics"),
    "mn-169797": ("Minnesota Statutes 169.797: Penalties for failure to provide vehicle insurance", "Minnesota Office of the Revisor of Statutes",
                  "https://www.revisor.mn.gov/statutes/cite/169.797"),
    "sc-doi": ("Automobile insurance", "South Carolina Department of Insurance",
               "https://www.doi.sc.gov/690/Automobile-Insurance"),
    "al-dor": ("Mandatory liability insurance", "Alabama Department of Revenue",
               "https://www.revenue.alabama.gov/tax-types/mandatory-liability-insurance/"),
    "la-hb431": ("House Bill 431 (2025 Regular Session): comparative fault", "Louisiana State Legislature",
                 "https://www.legis.la.gov/Legis/ViewDocument.aspx?d=1405618"),
    "ky-drive": ("Mandatory insurance", "Kentucky Transportation Cabinet, Division of Motor Vehicle Licensing",
                 "https://drive.ky.gov/Vehicles/Pages/Mandatory-Insurance.aspx"),
    "ky-nofault": ("No-fault rejection and verification (PIP)", "Kentucky Department of Insurance",
                   "https://insurance.ky.gov/ppc/newstatic_info.aspx?static_id=24"),
    "or-dmv": ("Insurance requirements", "Oregon Driver and Motor Vehicle Services",
               "https://www.oregon.gov/odot/dmv/pages/driverid/insurance.aspx"),
    "ok-7606": ("47 O.S. 7-606: Failure to maintain insurance or security, penalties", "Oklahoma State Courts Network",
                "https://www.oscn.net/applications/oscn/DeliverDocument.asp?CiteID=82234"),
    "ok-oid": ("Consumer resource guide", "Oklahoma Insurance Department",
               "https://www.oid.ok.gov/wp-content/uploads/2024/12/241220_ResourceGuide.pdf"),
    "ct-cid": ("What is auto insurance?", "Connecticut Insurance Department",
               "https://portal.ct.gov/cid/knowledge-base/articles/what-is-auto-insurance"),
    "ct-olr": ("Penalties for driving without auto insurance", "Connecticut General Assembly, Office of Legislative Research",
               "https://cga.ct.gov/2017/rpt/pdf/2017-R-0315.pdf"),
    "ut-dmv": ("Vehicle insurance requirements", "Utah Division of Motor Vehicles",
               "https://dmv.utah.gov/register/insurance/"),
    "ut-304": ("Utah Code 31A-22-304: Motor vehicle liability policy minimum limits", "Utah State Legislature",
               "https://le.utah.gov/xcode/Title31A/Chapter22/31A-22-S304.html"),
    "ia-iid": ("Auto insurance", "Iowa Insurance Division",
               "https://iid.iowa.gov/consumers/insurance/auto"),
    "ia-516a": ("Iowa Code 516A.1: Uninsured and underinsured motorist coverage", "Iowa Legislature",
                "https://www.legis.iowa.gov/docs/code/516A.1.pdf"),
    "nv-dmv": ("Nevada liability insurance requirements", "Nevada Department of Motor Vehicles",
               "https://dmv.nv.gov/insurance.htm"),
    "nv-doi": ("Automobile insurance", "Nevada Division of Insurance",
               "https://doi.nv.gov/Consumers/Automobile-Insurance/"),
    "ar-aid": ("Consumers FAQ", "Arkansas Insurance Department",
               "https://www2.insurance.arkansas.gov/pages/consumer-services/consumer-services/consumers-faq/"),
    "ms-mid": ("Auto insurance", "Mississippi Insurance Department",
               "https://www.mid.ms.gov/mississippi-insurance-department/consumers/auto-insurance/"),
    "ms-vivs": ("Mississippi Vehicle Insurance Verification System: help", "Mississippi Department of Public Safety",
                "https://msvivs.dps.ms.gov/help"),
    "ks-kid": ("Auto insurance", "Kansas Insurance Department",
               "https://www.insurance.kansas.gov/consumers/auto"),
    "ks-3117": ("K.S.A. 40-3117: Conditions for recovery of damages for pain and suffering", "Kansas Legislature",
                "https://kslegislature.gov/b2025_26/laws/040_000_0000_chapter/040_031_0000_article/040_031_0017_section/040_031_0017_k"),
    "nm-mvd": ("What automobile insurance am I required to have in New Mexico?", "New Mexico Motor Vehicle Division",
               "https://www.mvd.newmexico.gov/what-automobile-insurance-am-i-required-to-have-in-new-mexico/"),
    "nm-osi": ("Insurance tip of the month: auto insurance", "New Mexico Office of Superintendent of Insurance",
               "https://osi.state.nm.us/en/wp-content/uploads/2022-april-insurance-tip-of-the-month-auto-insurance.pdf"),
    "ne-doi": ("Importance of auto insurance and types of coverage", "Nebraska Department of Insurance",
               "https://doi.nebraska.gov/important-auto-insurance-and-types-coverage"),
    "ne-6408": ("Neb. Rev. Stat. 44-6408: Uninsured and underinsured motorist coverages", "Nebraska Legislature",
                "https://nebraskalegislature.gov/laws/statutes.php?statute=44-6408"),
    "ne-sr22": ("SR-22 for revocations and suspensions", "Nebraska DMV",
                "https://dmv.nebraska.gov/fr/sr-22-revocationssuspensions"),
    "id-doi": ("Required auto coverage", "Idaho Department of Insurance",
               "https://doi.idaho.gov/consumers/auto-insurance/required-auto-coverage/"),
    "id-1232": ("Idaho Code 49-1232: Proof of liability insurance", "Idaho Legislature",
                "https://legislature.idaho.gov/statutesrules/idstat/title49/t49ch12/sect49-1232/"),
    "id-itd": ("Vehicle insurance", "Idaho Transportation Department",
               "https://itd.idaho.gov/dmv/registrations-plates-titles/vehicle-insurance/"),
    "wv-oic": ("Auto mandatory limits", "West Virginia Offices of the Insurance Commissioner",
               "https://www.wvinsurance.gov/Consumer_Services_mandatory_limits"),
    "hi-faq": ("FAQ: Auto insurance minimum limits", "Hawaii Department of Commerce and Consumer Affairs, Insurance Division",
               "https://cca.hawaii.gov/wp-content/uploads/2026/01/Auto-Minimum-Limits-FAQs.pdf"),
    "hi-mvi": ("Motor vehicle insurance information", "Hawaii Department of Commerce and Consumer Affairs, Insurance Division",
               "https://cca.hawaii.gov/ins/consumers-mvi/"),
    "hi-117": ("HRS 431:10C-117: Penalties", "Hawaii State Legislature",
               "https://www.capitol.hawaii.gov/hrscurrent/Vol09_Ch0431-0435H/HRS0431/HRS_0431-0010C-0117.htm"),
    "nh-guide": ("Automobile insurance consumer guide", "New Hampshire Insurance Department",
                 "https://mm.nh.gov/files/uploads/nhid/documents/nh-auto-guide.pdf"),
    "nh-264-20": ("RSA 264:20: Amount of proof of financial responsibility", "New Hampshire General Court",
                  "https://gc.nh.gov/rsa/html/xxi/264/264-20.htm"),
    "nh-dmv": ("New Hampshire Driver's Manual", "New Hampshire Division of Motor Vehicles",
               "https://www.dmv.nh.gov/sites/g/files/ehbemt416/files/inline-documents/nhdm.pdf"),
    "me-boi": ("Insurance required by law", "Maine Bureau of Insurance",
               "https://www.maine.gov/pfr/insurance/consumers/auto-insurance/insurance-required-by-law"),
    "me-1601": ("Title 29-A, Section 1601: Required maintenance of financial responsibility", "Maine Legislature",
                "https://legislature.maine.gov/statutes/29-A/title29-Asec1601.html"),
    "mt-103": ("MCA 61-6-103: Motor vehicle liability policy minimum limits", "Montana Legislature",
               "https://leg.mt.gov/bills/mca/title_0610/chapter_0060/part_0010/section_0030/0610-0060-0010-0030.html"),
    "mt-304": ("MCA 61-6-304: Penalties", "Montana Legislature",
               "https://leg.mt.gov/bills/mca/title_0610/chapter_0060/part_0030/section_0040/0610-0060-0030-0040.html"),
    "ri-dmv": ("Affidavit of compliance for insurance or other financial responsibility", "Rhode Island Division of Motor Vehicles",
               "https://dmv.ri.gov/media/331/download?language=en"),
    "ri-um": ("Uninsured and underinsured motorist insurance (230-RICR-20-05-1)", "Rhode Island Department of State",
              "https://rules.sos.ri.gov/regulations/part/230-20-05-1"),
    "de-dmv": ("Insurance requirements for vehicle registration", "Delaware Division of Motor Vehicles",
               "https://dmv.de.gov/VehicleServices/registration/index.shtml?dc=ve_reg_insurance"),
    "de-doi": ("The instant insurance guide: auto", "Delaware Department of Insurance",
               "https://insurance.delaware.gov/wp-content/uploads/sites/15/2022/09/Auto-Insurance-Guide.pdf"),
    "sd-doi": ("Consumer information: automobile insurance", "South Dakota Division of Insurance",
               "https://dlr.sd.gov/insurance/general_guidance/auto.aspx"),
    "sd-113": ("SDCL 32-35-113: Financial responsibility required", "South Dakota Legislature",
               "https://sdlegislature.gov/Statutes/32-35-113"),
    "nd-doi": ("Auto insurance", "North Dakota Insurance Department",
               "https://www.insurance.nd.gov/consumers/insurance/auto"),
    "nd-dot": ("Motor vehicle registration manual", "North Dakota Department of Transportation",
               "https://www.dot.nd.gov/sites/www/files/documents/Motor%20Vehicle%20Services/registration-manual.pdf"),
    "nd-offenses": ("Classification of offenses", "North Dakota Highway Patrol",
                    "https://www.statepatrol.nd.gov/sites/www/files/documents/Resources/Classification%20of%20Offenses.August2025.FINAL_.8.29UPDATE.pdf"),
    "ak-dmv": ("Mandatory insurance", "Alaska Division of Motor Vehicles",
               "https://dmv.alaska.gov/driver-services-adjudication/mandatory-insurance/"),
    "dc-dmv": ("Vehicle insurance", "DC Department of Motor Vehicles",
               "https://dmv.dc.gov/service/vehicle-insurance"),
    "dc-26-155": ("D.C. Law 26-155: Motor Vehicle Insurance Modernization Amendment Act of 2026", "Council of the District of Columbia",
                  "https://code.dccouncil.gov/us/dc/council/laws/26-155"),
    "dc-2413": ("D.C. Code 31-2413: Penalties; adjudications", "Council of the District of Columbia",
                "https://code.dccouncil.gov/us/dc/council/code/sections/31-2413"),
    "vt-dmv": ("Insurance", "Vermont Department of Motor Vehicles",
               "https://dmv.vermont.gov/enforcement-and-safety/laws/insurance"),
    "vt-800": ("23 V.S.A. 800: Maintenance of financial responsibility", "Vermont Legislature",
               "https://legislature.vermont.gov/statutes/section/23/011/00800"),
    "vt-dfr": ("Personal and commercial auto requirements", "Vermont Department of Financial Regulation",
               "https://dfr.vermont.gov/sites/finreg/files/2024-01/Personal-and-Commercial-Auto-Reqs-March2024.pdf"),
    "wy-dot": ("Driver license suspensions: frequently asked questions", "Wyoming Department of Transportation",
               "https://www.dot.state.wy.us/home/driver_license_records/suspensionsignition-interlock/Frequently%20Asked%20Questions.html"),
    "wy-accident": ("Accident procedures", "Wyoming Department of Transportation",
                    "https://www.dot.state.wy.us/home/driver_license_records/suspensionsignition-interlock/accident_procedures.html"),
    "mo-dor": ("Driver responsibilities and penalties", "Missouri Department of Revenue",
               "https://dor.mo.gov/driver-license/insurance/driver-penalties.html"),
    "md-mva": ("Auto insurance violation penalties and payments", "Maryland Motor Vehicle Administration",
               "https://mva.maryland.gov/title-registration/auto-insurance-requirements/auto-insurance-violation-penalties-payments"),
    "wi-dot": ("Minimum insurance requirements", "Wisconsin Department of Transportation",
               "https://wisconsindot.gov/Pages/dmv/license-drvs/rcd-crsh-rpt/auto-insurance.aspx"),
    "wi-oci": ("Frequently asked questions: automobile insurance", "Wisconsin Office of the Commissioner of Insurance",
               "https://oci.wi.gov/Pages/Consumers/PI-233.aspx"),
    "fl-627-7288": ("Florida Statutes 627.7288: comprehensive coverage, deductible not to apply to motor vehicle glass",
                    "The Florida Senate", "https://www.flsenate.gov/Laws/Statutes/2024/627.7288"),
    "sc-38-77": ("South Carolina Code of Laws, Title 38 Chapter 77 (automobile insurance)",
                 "South Carolina Legislature", "https://www.scstatehouse.gov/code/t38c077.php"),
    "ky-doi": ("Kentucky Department of Insurance", "Commonwealth of Kentucky", "https://insurance.ky.gov/"),
    "fema-msc": ("Flood Map Service Center",
                 "Federal Emergency Management Agency (FEMA)",
                 "https://msc.fema.gov/portal/home"),
}
# Topic clusters inside each category ("topic:" header in every guide).
TOPICS = {
    "Car insurance": ["Coverage basics", "Costs and savings", "Claims and accidents",
                      "Car loans and leases", "Drivers and special situations"],
    "Home insurance": ["What homeowners insurance covers", "Costs and deductibles",
                       "Renters and condo owners", "Extra protection"],
}

# Glossary terms linked to the guide that explains them (only where the definition has no link yet).
# Terms linked to the glossary from guides (first mention only). Longer phrases first.
GLOSSARY_TERMS = [
    ("comprehensive coverage", "comprehensive"), ("comprehensive", "comprehensive"),
    ("collision coverage", "collision"), ("collision", "collision"),
    ("liability coverage", "liability-coverage"), ("deductible", "deductible"),
    ("actual cash value", "actual-cash-value"), ("personal injury protection", "pip"),
    ("uninsured motorist", "uninsured-motorist"), ("declarations page", "declarations-page"),
    ("adjuster", "adjuster"), ("subrogation", "subrogation"), ("total loss", "total-loss"),
    ("endorsement", "endorsement"), ("exclusion", "exclusion"), ("premium", "premium"),
]
GLOSSARY_LINKS = {
    "accident-forgiveness": "guides/how-long-does-an-accident-stay-on-your-insurance.html",
    "actual-cash-value": "guides/replacement-cost-vs-actual-cash-value.html",
    "adjuster": "guides/how-to-file-a-car-insurance-claim.html",
    "claim": "guides/how-to-file-a-car-insurance-claim.html",
    "clue-report": "guides/how-long-does-an-accident-stay-on-your-insurance.html",
    "collision": "guides/comprehensive-vs-collision-coverage.html",
    "comprehensive": "guides/comprehensive-vs-collision-coverage.html",
    "condo-insurance": "guides/condo-insurance-ho6-explained.html",
    "deductible": "guides/car-insurance-deductibles-explained.html",
    "depreciation": "guides/upside-down-car-loan.html",
    "dwelling-coverage": "guides/what-does-homeowners-insurance-cover.html",
    "fr-44": "guides/what-is-an-sr-22.html",
    "gap-coverage": "guides/what-is-gap-insurance.html",
    "ho-3": "guides/what-does-homeowners-insurance-cover.html",
    "ho-4": "guides/renters-insurance-basics.html",
    "liability-coverage": "guides/how-much-car-insurance-do-you-need.html",
    "limit": "liability-coverage-calculator.html",
    "loss-assessment": "guides/condo-insurance-ho6-explained.html",
    "master-policy": "guides/condo-insurance-ho6-explained.html",
    "nfip": "guides/do-you-need-flood-insurance.html",
    "premium": "guides/why-did-my-car-insurance-go-up.html",
    "replacement-cost": "guides/replacement-cost-vs-actual-cash-value.html",
    "sr-22": "guides/what-is-an-sr-22.html",
    "total-loss": "guides/what-is-gap-insurance.html",
    "umbrella": "guides/what-is-umbrella-insurance.html",
    "water-backup": "guides/does-homeowners-insurance-cover-water-damage.html",
    "wind-hail-deductible": "guides/home-insurance-deductibles-explained.html",
}


def link_glossary(body, prefix):
    def fix(m):
        tid, dt, dd = m.group(1), m.group(2), m.group(3)
        target = GLOSSARY_LINKS.get(tid)
        if target and "<a " not in dd:
            name = by_path[target]["h1"] if target in by_path else "Liability limits calculator"
            dd = dd.rstrip() + f' See <a href="{rel(prefix, target)}">{name}</a>.'
        return f'<dt id="{tid}">{dt}</dt>\n        <dd>{dd}</dd>'
    return re.sub(r'<dt id="([^"]+)">(.*?)</dt>\s*<dd>(.*?)</dd>', fix, body, flags=re.S)


DEFAULT_SOURCES = {
    "Car insurance": ["naic-doi", "iii-auto"],
    "Home insurance": ["naic-doi", "naic"],
}


def guide_sources(meta):
    ids = [x.strip() for x in meta.get("sources", "").split(",") if x.strip()]
    for d in DEFAULT_SOURCES.get(meta.get("category"), []):
        if d not in ids:
            ids.append(d)
    return [SOURCES[i] for i in ids]

AD_SLOT = ('<aside class="ad-slot" data-ad-key="{key}" aria-label="Advertisement" hidden>'
           '<p class="ad-label">Advertisement</p></aside>')


def parse(path):
    with open(path, encoding="utf-8") as f:
        raw = f.read()
    head, body = raw.split("\n---\n", 1)
    meta = {}
    for line in head.strip().splitlines():
        k, v = line.split(":", 1)
        meta[k.strip()] = v.strip()
    meta["body"] = body.strip("\n")
    m = re.search(r"<h1[^>]*>(.*?)</h1>", body, re.S)
    meta["h1"] = re.sub("<[^>]+>", "", m.group(1)).strip()
    text = re.sub(r'<p class="note">.*?</p>', "", body, flags=re.S)
    text = re.sub("<[^>]+>", " ", text)
    meta["words"] = len(text.split())
    return meta


pages = [parse(f) for f in sorted(glob.glob(os.path.join(SRC, "*.html")))]
by_path = {p["path"]: p for p in pages}
# "listed: no" pages (such as state requirement pages) render as articles but stay out of guide lists.
articles = [p for p in pages if p.get("type") == "article" and p.get("listed", "yes") != "no"]
POPULAR = [
    "guides/what-is-gap-insurance.html",
    "guides/how-to-file-a-car-insurance-claim.html",
    "guides/how-much-car-insurance-do-you-need.html",
    "guides/what-is-full-coverage-car-insurance.html",
    "guides/what-does-homeowners-insurance-cover.html",
    "guides/do-you-need-flood-insurance.html",
]


def canonical(path):
    if path == "index.html":
        return SITE + "/"
    if path.endswith("index.html"):
        return SITE + "/" + path[: -len("index.html")]
    if CLEAN and path.endswith(".html"):
        path = path[:-5]
    return SITE + "/" + path


def version_assets(html_text):
    """Append ?v=<content hash> to illustration, CSS and JS URLs so browsers fetch new versions after changes."""
    import hashlib

    def fix(m):
        attr, url = m.group(1), m.group(2)
        local = os.path.normpath(os.path.join(OUT, url.lstrip("./").replace("../", "")))
        if not os.path.isfile(local):
            return m.group(0)
        h = hashlib.md5(open(local, "rb").read()).hexdigest()[:8]
        return f'{attr}="{url}?v={h}"'

    return re.sub(r'(src|href)="((?:\.\./|/)*(?:images/illustration-[a-z-]+\.svg|css/styles\.css|js/[a-z]+\.js))"', fix, html_text)


def clean_links(html_text):
    """Rewrite internal .html links to clean URLs (about.html -> about, guides/index.html -> guides/)."""
    if not CLEAN:
        return html_text

    def fix(m):
        attr, url, frag = m.group(1), m.group(2), m.group(3) or ""
        if url.startswith(("http:", "https:", "mailto:", "data:", "#")):
            return m.group(0)
        if url == "index.html":
            url = "./"
        elif url.endswith("/index.html"):
            url = url[: -len("index.html")]
        else:
            url = url[:-5]
        return f'{attr}="{url}{frag}"'

    return re.sub(r'(href)="([^"#]*?\.html)(#[^"]*)?"', fix, html_text)


def rel(prefix, target):
    return prefix + target


def read_time(meta):
    return max(1, round(meta["words"] / 230))


def nice_date(d):
    return datetime.date.fromisoformat(d).strftime("%B %-d, %Y")


def guide_cards(prefix, items, heading_level=3, show_meta=True, show_cat=True):
    out = ['        <div class="card-grid">']
    for a in items:
        out.append(f'''          <article class="card card-link">
            {f'<p class="card-eyebrow {CAT_CLASS.get(a["category"], "")}">{a["category"]}</p>' if show_cat else ''}
            <h{heading_level}><a href="{rel(prefix, a["path"])}">{a["h1"]}</a></h{heading_level}>
            <p>{html.escape(a["description"], quote=False)}</p>
            {f'<p class="card-meta"><time datetime="{a["date"]}">{nice_date(a["date"])}</time> · {read_time(a)} min read</p>' if show_meta else ''}
          </article>''')
    out.append("        </div>")
    return "\n".join(out)


def expand_guides(body, prefix, current=None):
    def repl(m):
        cat, n = m.group(1), int(m.group(2))
        if cat == "all":
            items = [by_path[p] for p in POPULAR]
        elif cat == "latest":
            items = sorted(articles, key=lambda a: a["date"], reverse=True)
        else:
            items = [a for a in articles if a["category"] == cat]
        items = [a for a in items if a["path"] != current][:n]
        return guide_cards(prefix, items)
    body = re.sub(r"<!--GUIDES:([^:]+):(\d+)-->", repl, body)

    def topics(m):
        cat, level = m.group(1), int(m.group(2))
        out = []
        for topic in TOPICS[cat]:
            items = [a for a in articles if a["category"] == cat and a.get("topic") == topic and a["path"] != current]
            if items:
                slug = re.sub(r"[^a-z0-9]+", "-", topic.lower()).strip("-")
                out.append(f'        <h{level} class="topic-title" id="topic-{slug}">{topic}</h{level}>\n'
                           + guide_cards(prefix, items, heading_level=level + 1, show_meta=False, show_cat=False))
        missing = [a["path"] for a in articles if a["category"] == cat and a.get("topic") not in TOPICS[cat]]
        if missing:
            sys.exit(f"ERROR: missing or unknown 'topic:' in {missing}. Use one of {TOPICS[cat]}")
        return "\n".join(out)
    return re.sub(r"<!--TOPICS:([^:]+):(\d)-->", topics, body)


def breadcrumbs(meta):
    path = meta["path"]
    crumbs = [("Home", "index.html")]
    if path.startswith("guides/") and path != "guides/index.html":
        crumbs.append(("Guides", "guides/index.html"))
    elif meta.get("section") == "tools.html" and path != "tools.html":
        crumbs.append(("Tools", "tools.html"))
    crumbs.append((meta["h1"], path))
    return crumbs


def jsonld(meta):
    org = {
        "@type": "Organization",
        "@id": SITE + "/#organization",
        "name": BRAND,
        "url": SITE + "/",
        "logo": SITE + "/images/icon-512.png",
    }
    graph = []
    t = meta.get("type")
    if t == "home":
        graph += [org, {
            "@type": "WebSite",
            "@id": SITE + "/#website",
            "url": SITE + "/",
            "name": BRAND,
            "description": meta["description"],
            "publisher": {"@id": SITE + "/#organization"},
            "inLanguage": "en-US",
        }]
    elif t == "article":
        graph.append({
            "@type": "Article",
            "headline": meta["h1"],
            "description": meta["description"],
            "image": [og_image(meta)],
            "datePublished": meta["date"],
            "dateModified": meta.get("updated", meta["date"]),
            "author": {"@type": "Person", "@id": SITE + "/author#person", "name": AUTHOR, "url": canonical("author.html"), "image": SITE + "/images/author-mario.jpg", "sameAs": [AUTHOR_LINKEDIN], "jobTitle": "Founder and editor", "worksFor": {"@id": SITE + "/#organization"}},
            "publisher": org,
            "mainEntityOfPage": canonical(meta["path"]),
            "articleSection": meta["category"],
            "wordCount": meta["words"],
            "citation": [{"@type": "CreativeWork", "name": t_, "publisher": {"@type": "Organization", "name": o_}, "url": u_}
                         for t_, o_, u_ in guide_sources(meta)],
            "inLanguage": "en-US",
        })
    else:
        graph.append({
            "@type": "CollectionPage" if t == "collection" else "WebPage",
            "name": meta["h1"],
            "description": meta["description"],
            "url": canonical(meta["path"]),
            "isPartOf": {"@type": "WebSite", "name": BRAND, "url": SITE + "/"},
            "inLanguage": "en-US",
        })
    # Free calculators and quizzes: describe them as web applications (no ratings or prices).
    if meta.get("section") == "tools.html" or meta["path"] == "calculator.html":
        graph.append({
            "@type": "WebApplication",
            "@id": canonical(meta["path"]) + "#app",
            "name": meta["h1"],
            "url": canonical(meta["path"]),
            "description": meta["description"],
            "applicationCategory": "FinanceApplication",
            "browserRequirements": "Requires a web browser with JavaScript enabled",
            "isAccessibleForFree": True,
            "inLanguage": "en-US",
            "publisher": {"@type": "Organization", "name": BRAND, "url": SITE + "/"},
        })
    if meta["path"] == "author.html":
        graph[-1]["@type"] = "ProfilePage"
        graph[-1]["mainEntity"] = {
            "@type": "Person",
            "@id": SITE + "/author#person",
            "name": AUTHOR,
            "jobTitle": "Founder and editor",
            "image": SITE + "/images/author-mario.jpg",
            "url": canonical("author.html"),
            "sameAs": [AUTHOR_LINKEDIN],
            "worksFor": {"@id": SITE + "/#organization"},
        }
    if t == "glossary":
        terms = re.findall(r'<dt id="([^"]+)">(.*?)</dt>\s*<dd>(.*?)</dd>', meta["body"], re.S)
        graph.append({
            "@type": "DefinedTermSet",
            "@id": canonical(meta["path"]) + "#terms",
            "name": meta["h1"],
            "url": canonical(meta["path"]),
            "hasDefinedTerm": [
                {
                    "@type": "DefinedTerm",
                    "name": html.unescape(re.sub("<[^>]+>", "", name)).strip(),
                    "description": html.unescape(re.sub(r"\s+", " ", re.sub("<[^>]+>", "", desc))).strip(),
                    "url": canonical(meta["path"]) + "#" + tid,
                    "inDefinedTermSet": canonical(meta["path"]) + "#terms",
                }
                for tid, name, desc in terms
            ],
        })
    if t != "home":
        graph.append({
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": i + 1, "name": name, "item": canonical(href)}
                for i, (name, href) in enumerate(breadcrumbs(meta))
            ],
        })
    data = {"@context": "https://schema.org", "@graph": graph}
    return ('  <script type="application/ld+json">\n'
            + json.dumps(data, indent=2, ensure_ascii=False).replace("</", "<\\/")
            + "\n  </script>\n")


def article_body(meta, body, prefix):
    crumbs = breadcrumbs(meta)
    bc = ['      <nav class="breadcrumb" aria-label="Breadcrumb"><ol>']
    for name, href in crumbs[:-1]:
        bc.append(f'        <li><a href="{rel(prefix, href)}">{name}</a></li>')
    bc.append(f'        <li aria-current="page">{crumbs[-1][0]}</li>')
    bc.append("      </ol></nav>")
    hub = {"Car insurance": "car-insurance.html", "Home insurance": "home-insurance.html"}.get(meta.get("category"))
    chip_text = (f'<a href="{rel(prefix, hub)}">{meta.get("category", "")}</a>' if hub else meta.get("category", ""))
    chip = f'      <p class="category-chip {CAT_CLASS.get(meta.get("category"), "")}">{chip_text}</p>\n'
    body = body.replace("      <h1>", "\n".join(bc) + "\n" + chip + "      <h1>", 1)
    published = meta["date"]
    updated = meta.get("updated")
    has_update = bool(updated and updated != published)
    dates = (f'<span class="published-on{" has-update" if has_update else ""}">Published '
             f'<time datetime="{published}">{nice_date(published)}</time>'
             f'{" <span aria-hidden=\"true\">·</span>" if has_update else ""}</span>')
    if has_update:
        dates += f' Updated <time datetime="{updated}">{nice_date(updated)}</time>'
    author_link = f'By <a href="{rel(prefix, "author.html")}" rel="author">{AUTHOR}</a>'
    byline = (f'\n      <p class="byline">{author_link} <span aria-hidden="true">·</span> {dates} '
              f'<span aria-hidden="true">·</span> {read_time(meta)} min read</p>')
    body = body.replace("</h1>", "</h1>" + byline, 1)

    # Answer first: lift the "The short answer" section (heading, answer, any table) to sit right under the byline.
    has_answer = False
    am = re.search(r"\n      <h2>The short answer</h2>.*?(?=\n      <h2>)", body, re.S)
    if am:
        has_answer = True
        section = am.group(0)
        body = body[:am.start()] + body[am.end():]
        section = section.replace("<h2>The short answer</h2>", '<h2 class="answer-title">The short answer</h2>', 1)
        answer_cls = "answer answer-home" if meta.get("category") == "Home insurance" else "answer"
        body = body.replace(byline, byline + f'\n      <section class="{answer_cls}" aria-labelledby="the-short-answer">'
                            + section + "\n      </section>", 1)

    # Section ids for the table of contents
    toc, used = [], set()

    def add_id(m):
        text = m.group(1)
        plain = re.sub("<[^>]+>", "", text)
        slug = re.sub(r"[^a-z0-9]+", "-", html.unescape(plain).lower()).strip("-") or "section"
        base, n = slug, 2
        while slug in used:
            slug, n = f"{base}-{n}", n + 1
        used.add(slug)
        toc.append((slug, plain))
        return f'<h2 id="{slug}">{text}</h2>'

    body = re.sub(r"<h2>(.*?)</h2>", add_id, body)
    body = body.replace('<h2 class="answer-title">The short answer</h2>',
                        '<h2 class="answer-title" id="the-short-answer">The short answer</h2>', 1)

    # The questions checklist is each guide's signature block: numbered, copyable.
    def checklist(m):
        items = m.group(4)
        label = "Copy these questions" if m.group(2).startswith("questions") else "Copy this checklist"
        return (m.group(1) + '\n      <div class="checklist">\n        <ol>' + items + '</ol>\n'
                f'        <button type="button" class="copy-list" data-copy-list hidden>{label}</button>\n      </div>')
    body = re.sub(r'(<h2 id="((?:questions-to-ask|[a-z0-9-]*checklist)[^"]*)">.*?</h2>)\s*<(ul|ol)>(.*?)</\3>',
                  checklist, body, count=1, flags=re.S)

    # Glossary: link the first mention of key terms in body paragraphs and list items (at most 6 per page).
    if GLOSSARY_TERMS:
        linked = 0
        done = set()
        def link_terms(block):
            nonlocal linked
            open_tag, inner, close = block.group(1), block.group(2), block.group(3)
            if "class=\"note\"" in open_tag:
                return block.group(0)
            for term, gid in GLOSSARY_TERMS:
                if linked >= 6 or gid in done:
                    continue
                parts = re.split(r"(<a\b.*?</a>|<[^>]+>)", inner, flags=re.S)
                for i, part in enumerate(parts):
                    if part.startswith("<"):
                        continue
                    mm = re.search(r"\b(" + re.escape(term) + r")\b", part, re.I)
                    if mm:
                        href = rel(prefix, "glossary.html") + "#" + gid
                        parts[i] = (part[:mm.start()] + f'<a class="term" href="{href}">{mm.group(1)}</a>' + part[mm.end():])
                        done.add(gid); linked += 1
                        break
                inner = "".join(parts)
            return open_tag + inner + close
        body = re.sub(r"(<(?:p|li)(?: [^>]*)?>)(.*?)(</(?:p|li)>)", link_terms, body, flags=re.S)



    # Illustration, key takeaways and table of contents after the lead paragraph
    art = ART.get(meta.get("category"))
    extras = ""
    takeaways = [x.strip() for x in meta.get("takeaways", "").split("|") if x.strip()]
    if takeaways and not has_answer:
        items = "\n".join(f"          <li>{x}</li>" for x in takeaways)
        extras += ('\n      <aside class="takeaways" aria-labelledby="takeaways-h">\n'
                   '        <h2 class="takeaways-title" id="takeaways-h">Key takeaways</h2>\n'
                   f'        <ul>\n{items}\n        </ul>\n      </aside>')
    if len(toc) >= 4:
        items = "\n".join(f'          <li><a href="#{i}">{txt}</a></li>' for i, txt in toc)
        open_attr = " open" if len(toc) <= 6 else ""
        extras += ('\n      <nav class="toc" id="contents" aria-label="On this page">\n'
                   f'        <details{open_attr}>\n          <summary><span class="toc-title">On this page</span> <span class="toc-count">{len(toc)} sections</span></summary>\n'
                   f'        <ol>\n{items}\n        </ol>\n        </details>\n      </nav>')
    m = re.search(r'<p class="lead">.*?</p>', body, re.S)
    if m and has_answer:
        body = body[:m.start()] + '<span class="lead-anchor"></span>' + body[m.end():]
        m = re.search(r'<span class="lead-anchor"></span>', body)
    if m:
        figure = ""
        if art and False:  # generic illustration removed (design review 2026-12): lead text comes first
            figure = f'<img class="guide-art" src="{rel(prefix, art)}" alt="" width="1200" height="360">\n      '
        body = body[:m.start()] + figure + m.group(0) + extras + body[m.end():]
        body = body.replace('<span class="lead-anchor"></span>', "")

    # Ad slots: before the 3rd H2 and before "The bottom line".
    h2s = [m.start() for m in re.finditer(r"\n      <h2 id=", body)]
    if len(h2s) >= 4:
        i = h2s[3]
        body = body[:i] + "\n      " + AD_SLOT.format(key="inArticle") + body[i:]
    body = body.replace('\n      <h2 id="the-bottom-line">',
                        "\n      " + AD_SLOT.format(key="inArticle2") + '\n      <h2 id="the-bottom-line">', 1)

    # Tables: label each cell with its column heading so small screens can show rows as cards.
    def label_table(m):
        t = m.group(0)
        heads = [re.sub("<[^>]+>", "", h).strip() for h in re.findall(r"<th scope=\"col\">(.*?)</th>", t)]
        def row(rm):
            cells = re.findall(r"<(t[hd])([^>]*)>(.*?)</t[hd]>", rm.group(0))
            out, col = [], 0
            for tag, attrs, inner in cells:
                if tag == "td" and col == 0 and "colspan" not in attrs:
                    # The first cell names the row: make it the row header (the card title on phones).
                    tag, attrs = "th", attrs + ' scope="row"'
                if tag == "td" and col < len(heads) and heads[col] and "data-label" not in attrs:
                    label = re.sub(r"[\s.…:]+$", "", heads[col])
                    attrs += f' data-label="{html.escape(label)}"'
                out.append(f"<{tag}{attrs}>{inner}</{tag}>")
                span = re.search(r'colspan="(\d+)"', attrs)
                col += int(span.group(1)) if span else 1
            return "<tr>" + "".join(out) + "</tr>"
        t = re.sub(r"<tbody>.*?</tbody>", lambda b: re.sub(r"<tr>.*?</tr>", row, b.group(0), flags=re.S), t, flags=re.S)
        cells_text = [re.sub("<[^>]+>", "", x).strip() for x in re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", t, re.S)]
        if len(heads) <= 2 and cells_text and max(len(x) for x in cells_text) <= 60:
            t = t.replace('<div class="table-wrap">', '<div class="table-wrap compact">', 1)
        # Explicit roles keep table semantics when small screens display rows as cards.
        t = t.replace("<table>", '<table role="table">').replace("<tr>", '<tr role="row">')
        t = t.replace('<th scope="col"', '<th role="columnheader" scope="col"').replace('<th scope="row"', '<th role="rowheader" scope="row"')
        t = re.sub(r"<td(?=[ >])", '<td role="cell"', t)
        # Wide tables scroll sideways: make the scroll area reachable and named for keyboard users.
        label = html.escape("Table: " + ", ".join(h for h in heads if h)) if heads else "Table"
        t = re.sub(r'<div class="(table-wrap[^"]*)">', rf'<div class="\1" tabindex="0" role="region" aria-label="{label}">', t, count=1)
        return t
    body = re.sub(r'<div class="table-wrap">.*?</div>', label_table, body, flags=re.S)

    src = guide_sources(meta)
    if src:
        items = "\n".join(f'          <li><a href="{u}" rel="noopener">{t_}</a> <span class="source-org">{o_}</span></li>'
                          for t_, o_, u in src)
        block = ('      <section class="sources" aria-labelledby="sources-h">\n'
                 '        <h2 id="sources-h">Sources and official resources</h2>\n'
                 '        <p>Rules and requirements vary by state. These official and nonprofit resources can help you check details for your situation.</p>\n'
                 f'        <ul>\n{items}\n        </ul>\n      </section>\n\n')
        body = _after_note(body, block)

    # "Keep reading": guides the text does not already link to (new paths, not repeats).
    def linked(a):
        slug = os.path.splitext(os.path.basename(a["path"]))[0]
        return re.search(r'href="[^"]*' + re.escape(slug) + r'(\.html)?"', body) is not None
    chosen = [by_path[p.strip()] for p in meta.get("related", "").split(",") if p.strip() in by_path]
    pool = chosen + sorted((a for a in articles if a.get("topic") == meta.get("topic")), key=lambda a: a["date"], reverse=True)
    related, seen = [], {meta["path"]}
    for a in pool:
        if a["path"] in seen or (a not in chosen and linked(a)):
            continue
        seen.add(a["path"]); related.append(a)
        if len(related) == 3:
            break
    if related:
        block = ('      <section class="related" aria-labelledby="related-h">\n'
                 '        <h2 id="related-h">Keep reading</h2>\n'
                 + guide_cards(prefix, related, show_meta=False) + "\n      </section>\n\n")
        body = _after_note(body, block)
    body = _after_note(body, '      <p class="back-to-top"><a href="#main">Back to top</a></p>\n')
    return body


def _after_note(body, block):
    """Append a block at the end of the article (after the disclaimer note, before </article>)."""
    i = body.rfind("</article>")
    if i == -1:
        return body.replace('      <p class="note">', block + '      <p class="note">', 1)
    return body[:i] + block + body[i:]


def footer(prefix):
    def col(title, links):
        items = "\n".join(f'              <li><a href="{rel(prefix, h)}">{l}</a></li>' for h, l in links)
        return f'''          <div class="footer-col">
            <h2 class="footer-heading">{title}</h2>
            <ul>
{items}
            </ul>
          </div>'''
    cols = "\n".join([
        col("Car insurance", [("car-insurance.html", "Car insurance basics"),
                              ("guides/liability-limits-explained.html", "Liability limits explained"),
                              ("guides/how-to-compare-car-insurance-quotes.html", "Comparing quotes"),
                              ("guides/rideshare-insurance-explained.html", "Rideshare insurance"),
                              ("guides/how-to-file-a-car-insurance-claim.html", "Filing a claim"),
                              ("car-insurance-questions.html", "Questions answered"),
                              ("guides/state-minimum-car-insurance.html", "Requirements by state")]),
        col("Home insurance", [("home-insurance.html", "Home insurance basics"),
                               ("guides/what-does-homeowners-insurance-cover.html", "What it covers"),
                               ("guides/renters-insurance-basics.html", "Renters insurance"),
                               ("guides/how-to-file-a-home-insurance-claim.html", "Filing a home claim")]),
        col("Tools", [("calculator.html", "Car insurance calculator"),
                      ("gap-insurance-quiz.html", "Gap insurance quiz"),
                      ("liability-coverage-calculator.html", "Liability insurance calculator"),
                      ("insurance-basics-quiz.html", "Insurance basics quiz"),
                      ("guides/index.html", "All guides"),
                      ("glossary.html", "Glossary")]),
        col("Company", [("about.html", "About us"),
                        ("author.html", "Our editor"),
                        ("contact.html", "Contact"),
                        ("sitemap.xml", "Sitemap")]),
    ])
    return f'''  <footer class="site-footer">
    <div class="container">
      <p class="disclosure">{DISCLOSURE}</p>
      <nav class="footer-grid" aria-label="Footer">
{cols}
      </nav>
      <div class="footer-bottom">
        <p class="copyright">Copyright &copy; <span data-year>2026</span> {BRAND}. All rights reserved.</p>
        <ul class="footer-legal">
          <li><a href="{rel(prefix, "legal-notice.html")}">Legal Notice</a></li>
          <li><a href="{rel(prefix, "privacy-policy.html")}">Privacy Policy</a></li>
          <li><a href="{rel(prefix, "cookie-policy.html")}">Cookie Policy</a></li>
          <li><a href="{rel(prefix, "terms.html")}">Terms of Use</a></li>
          <li><a href="{rel(prefix, "do-not-sell.html")}">Do Not Sell or Share My Personal Information</a></li>
          <li><button type="button" class="link-button" data-privacy-settings>Privacy settings</button></li>
        </ul>
      </div>
    </div>
  </footer>'''


def render(meta):
    path = meta["path"]
    t = meta.get("type")
    prefix = "/" if t == "error" else "../" * path.count("/")
    section = meta.get("section", path)
    body = meta["body"]

    if t == "article" and path.endswith("-car-insurance-requirements.html"):
        # Cross-link every state requirements page to the others (they are unlisted elsewhere).
        others = sorted((p for p in pages if p["path"].endswith("-car-insurance-requirements.html") and p["path"] != path),
                        key=lambda p: p["path"])
        if others:
            items = "\n".join(f'        <li><a href="{rel(prefix, p["path"])}">{p["h1"].replace(" Car Insurance Requirements", "")}</a></li>'
                              for p in others)
            block = ('      <h2>Car insurance requirements in other states</h2>\n'
                     '      <ul class="state-links">\n' + items + '\n      </ul>\n')
            body = body.replace('      <p class="note">', block + '\n      <p class="note">', 1)
    if t == "article":
        body = article_body(meta, body, prefix)
    body = expand_guides(body, prefix, current=path)
    if t == "glossary":
        body = link_glossary(body, prefix)
    if "<!--GLOSSARY-JSON-->" in body:
        gl = by_path["glossary.html"]["body"]
        terms = [{"id": i, "name": html.unescape(re.sub("<[^>]+>", "", n)).strip(),
                  "text": html.unescape(re.sub(r"\s+", " ", re.sub("<[^>]+>", "", d))).strip()}
                 for i, n, d in re.findall(r'<dt id="([^"]+)">(.*?)</dt>\s*<dd>(.*?)</dd>', gl, re.S)]
        body = body.replace("<!--GLOSSARY-JSON-->",
                            '<script type="application/json" id="glossary-data">'
                            + json.dumps(terms, ensure_ascii=False).replace("</", "<\\/") + "</script>")
    body = body.replace("<!--COUNT:guides-->", str(len(articles)))
    # Compact topic lists for hub pages (titles only, grouped by topic).
    def topiclist(m):
        cat = m.group(1)
        out = []
        for topic in TOPICS[cat]:
            items = [x for x in articles if x["category"] == cat and x.get("topic") == topic]
            if not items:
                continue
            lis = "\n".join(f'          <li><a href="{rel(prefix, x["path"])}">{x["h1"]}</a></li>' for x in items)
            out.append(f'        <h3 class="topic-title">{topic}</h3>\n        <ul class="topic-list">\n{lis}\n        </ul>')
        return "\n".join(out)
    body = re.sub(r"<!--TOPICLIST:([^>]+)-->", topiclist, body)
    if "<!--STATES-->" in body:
        states = sorted((p for p in pages if p["path"].endswith("-car-insurance-requirements.html")), key=lambda p: p["h1"])
        items = "\n".join(f'          <li><a href="{rel(prefix, p["path"])}">{p["h1"].replace(" Car Insurance Requirements", "")}</a></li>' for p in states)
        body = body.replace("<!--STATES-->", '        <ul class="state-links">\n' + items + "\n        </ul>")
    if "<!--COUNT:terms-->" in body:
        gl = by_path.get("glossary.html")
        body = body.replace("<!--COUNT:terms-->", str(len(re.findall(r"<dt id=", gl["body"])) if gl else 0))
    body = body.replace("<!--AD-->", "      " + AD_SLOT.format(key="inContent"))

    nav_html = "\n".join(
        f'          <li><a href="{rel(prefix, h)}"{CUR if h == section else ""}>{l}</a></li>'
        for h, l in NAV)

    scripts = f'  <script src="{prefix}js/main.js" defer></script>\n'
    if meta.get("script"):
        scripts += f'  <script src="{prefix}{meta["script"]}" defer></script>\n'
    scripts += f'  <script src="{prefix}js/integrations.js" defer></script>\n'

    title = meta["title"]
    # Long titles lose the brand suffix so search results show the full topic.
    if len(title) > 60 and title.endswith(" | " + BRAND):
        title = title[: -len(" | " + BRAND)]
    desc = meta["description"]
    url = canonical(path)
    robots = "noindex, follow" if t == "error" else "index, follow, max-image-preview:large"
    og_type = "article" if t == "article" else "website"
    canonical_tag = "" if t == "error" else f'  <link rel="canonical" href="{url}">\n'
    article_meta = ""
    if t == "article":
        article_meta = (f'  <meta property="article:published_time" content="{meta["date"]}">\n'
                        f'  <meta property="article:modified_time" content="{meta.get("updated", meta["date"])}">\n'
                        f'  <meta property="article:section" content="{meta["category"]}">\n')

    return f"""<!DOCTYPE html>
<html lang="en-US" class="no-js">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <title>{html.escape(title, quote=False)}</title>
  <meta name="description" content="{html.escape(desc)}">
  <meta name="robots" content="{robots}">
{canonical_tag}  <meta name="theme-color" content="#f5f5f7" media="(prefers-color-scheme: light)">
  <meta name="theme-color" content="#000000" media="(prefers-color-scheme: dark)">
  <meta name="color-scheme" content="light dark">
  <meta name="google-adsense-account" content="{ADSENSE}">
  <script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={ADSENSE}" crossorigin="anonymous"></script>
  <meta property="og:site_name" content="{BRAND}">
  <meta property="og:type" content="{og_type}">
  <meta property="og:title" content="{html.escape(title)}">
  <meta property="og:description" content="{html.escape(desc)}">
  <meta property="og:url" content="{url}">
  <meta property="og:image" content="{og_image(meta)}">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="{html.escape(meta.get("h1") or title)}">
  <meta property="og:locale" content="en_US">
{article_meta}  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{html.escape(title)}">
  <meta name="twitter:description" content="{html.escape(desc)}">
  <meta name="twitter:image" content="{og_image(meta)}">
  <link rel="icon" href="{prefix}favicon.ico" sizes="32x32">
  <link rel="icon" href="{prefix}images/favicon.svg" type="image/svg+xml">
  <link rel="apple-touch-icon" href="{prefix}images/apple-touch-icon.png">
  <link rel="manifest" href="{prefix}site.webmanifest">
  <link rel="alternate" type="application/rss+xml" title="{BRAND} guides" href="{SITE}/feed.xml">
  <link rel="stylesheet" href="{prefix}css/styles.css">
{scripts}{jsonld(meta)}</head>
<body class="page-{t or 'page'}">
  <a class="skip-link" href="#main">Skip to main content</a>
  <header class="site-header">
    <div class="container header-inner">
      <a class="brand" href="{prefix}index.html">{LOGO_SVG}<span>{BRAND}</span></a>
      <div class="header-actions">
        <a class="header-search" href="{prefix}guides/index.html#search" aria-label="Search guides and glossary">
          <svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" focusable="false"><circle cx="10.5" cy="10.5" r="6.5" fill="none" stroke="currentColor" stroke-width="2"/><path d="M15.5 15.5L21 21" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>
        </a>
        <button class="nav-toggle" type="button" aria-expanded="false" aria-controls="site-nav">
          <span class="nav-toggle-icon" aria-hidden="true"></span>
          <span class="visually-hidden">Menu</span>
        </button>
      </div>
      <nav id="site-nav" class="site-nav" aria-label="Main">
        <ul>
{nav_html}
        </ul>
      </nav>
    </div>
  </header>

  <main id="main">
{body}
  </main>

{footer(prefix)}
</body>
</html>
"""


for meta in pages:
    dest = os.path.join(OUT, meta["path"])
    os.makedirs(os.path.dirname(dest) or ".", exist_ok=True)
    with open(dest, "w", encoding="utf-8") as fh:
        fh.write(version_assets(clean_links(render(meta))))
    print("wrote", meta["path"], meta["words"], "words")

# sitemap.xml
urls = []
for meta in pages:
    if meta.get("type") == "error":
        continue
    lastmod = meta.get("updated", meta.get("date", "2026-11-03"))
    urls.append(f"  <url>\n    <loc>{canonical(meta['path'])}</loc>\n    <lastmod>{lastmod}</lastmod>\n  </url>")
with open(os.path.join(OUT, "sitemap.xml"), "w") as fh:
    fh.write('<?xml version="1.0" encoding="UTF-8"?>\n'
                          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
             + "\n".join(urls) + "\n</urlset>\n")
print("wrote sitemap.xml", len(urls), "urls")

# feed.xml (RSS 2.0): the 20 newest guides. Search engines and readers use it to find new pages fast.
from email.utils import format_datetime
def rfc822(d):
    return format_datetime(datetime.datetime.fromisoformat(d + "T09:00:00+00:00"))
items = []
for a in sorted(articles, key=lambda a: (a.get("updated", a["date"]), a["date"]), reverse=True)[:20]:
    items.append(f"""    <item>
      <title>{html.escape(a["h1"])}</title>
      <link>{canonical(a["path"])}</link>
      <guid isPermaLink="true">{canonical(a["path"])}</guid>
      <pubDate>{rfc822(a["date"])}</pubDate>
      <category>{a["category"]}</category>
      <description>{html.escape(a["description"])}</description>
    </item>""")
newest = max(a.get("updated", a["date"]) for a in articles)
with open(os.path.join(OUT, "feed.xml"), "w", encoding="utf-8") as fh:
    fh.write(f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
  <channel>
    <title>{BRAND} guides</title>
    <link>{SITE}/</link>
    <atom:link href="{SITE}/feed.xml" rel="self" type="application/rss+xml"/>
    <description>Plain-English guides to US car and home insurance.</description>
    <language>en-us</language>
    <lastBuildDate>{rfc822(newest)}</lastBuildDate>
""" + "\n".join(items) + """
  </channel>
</rss>
""")
print("wrote feed.xml", len(items), "items")
