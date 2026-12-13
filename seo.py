# -*- coding: utf-8 -*-
"""Stamp canonicals, descriptions, sitemap, robots and a 404 across the site.

BASE is the one place the site's address lives. When massachusettsdatahub.com is
connected, change BASE and re-run this - that is the whole migration. Getting
canonicals in before the domain move matters: the moment the content answers on
two addresses, a search engine treats them as duplicates and splits the ranking
between them unless every page names which one is real.

Re-runnable. Existing canonical and og:url tags are replaced rather than
duplicated, and pages that already carry a description are left alone.

    python seo.py                                     # every page
    python seo.py method.html about.html videos.html  # only these pages

The scoped form is for rebuild-generated.yml. build_method.py builds Method on
About's shell, so until this runs Method claims About's og:url, cards and
JSON-LD and has no canonical. Run over every page, though, this also restamps
each dashboard's dateModified from its last commit, so a daily job would commit
date churn across the site. The scoped form writes only the pages named: no
sitemap, robots.txt or embed key, so the job's working tree holds nothing it
does not commit (a stray change would break its pull --rebase retry).
"""
import io, re, glob, os, json, html, subprocess, sys

BASE = 'https://massachusettsdatahub.com/'
CARDS_DIR = 'cards'      # per-page social cards, rendered by build_cards.py
SITE_NAME = 'Massachusetts Data Hub'

# every address this site has answered on. Anything still naming one of
# these gets moved to BASE - og:image and twitter:image included, which
# canonical-only rewriting used to miss. Scoped to this repo's own path so
# the sibling projects on the same host, and all-things-boston's og:image
# which lives in another repository, are left where they are.
FORMER = ['https://duncanburns2013-dot.github.io/Massachusetts-Data-Hub/']

# pages that should never be indexed, and never appear in the sitemap
NOINDEX = {
    'template.html':                 'a development template, not content',
    'tax-burden-nh-comparison.html': 'a redirect stub kept so an old shared URL does not 404',
    'shelter-immigrant-spending.html':
        'a redirect stub since the 2026-10-22 merge into immigration-dashboard.html; '
        'left out of this set at the time, so the next seo.py run rewrote its '
        'canonical to point at itself and listed it in the sitemap, which is the '
        'opposite of what a redirect stub is for',
    '404.html':                      'served for URLs that do not exist; it is not one itself',
}

DESC = {
 # No count that can move. Dashboards get added, films get added, feeds get
 # added, and a description that names a total is wrong from the next commit
 # onwards without anything appearing to break. 351 is the one number safe to
 # write down, because it is fixed by statute.
 'index.html':
   'Massachusetts tax, spending, housing, energy, education and immigration data, '
   'built from primary government sources, with all 351 municipalities in one '
   'interactive instrument.',
 'about.html':
   'Who builds Massachusetts Data Hub, where every figure comes from, and the '
   'schedule each data feed refreshes on.',
 'videos.html':
   'Parody and explainers on Massachusetts politics, each labelled as one or the '
   'other so nothing here is mistaken for the record.',
 'instrument.html':
   'All 351 Massachusetts municipalities as a single interactive object: tax rates, '
   'real burden per resident, median home price and affordability, at real geometry.',
 'all-things-boston.html':
   "Boston's city budget, employee payroll, FBI crime figures, BPS education, ICE "
   'enforcement, commercial real estate, housing, 311 and pension obligations, all '
   'from official city data.',
 'energy-dashboard.html':
   'Why Massachusetts electricity costs what it does: the RGGI carbon tax, the '
   'mandates behind the charges, how the state compares with its neighbours, and '
   'where the money goes.',
 'ma-housing-dashboard.html':
   'Massachusetts MLS data for the state, Boston, Essex County and Greater '
   'Newburyport: average sale prices, days on market, sale-to-list ratios and '
   'affordability, every year since 2014.',
}

# ---------------------------------------------------------------- structured data
# Pages that are a body of figures get Dataset. The two names that a plain title
# split would mangle are overridden; the rest come from the page's own <title>.
METHOD_PAGES = {'method.html', 'corporate-ledger-method.html'}
NOT_A_DATASET = {'index.html', 'about.html', 'videos.html', 'method.html', 'corporate-ledger-method.html'}
DATASET_NAME = {
    'instrument.html':          'Massachusetts municipal tax and affordability, all 351 municipalities',
    'corporate-ledger.html':    'Corporate penalties beside state payments, employee donations and lobbying in Massachusetts',
    'tax-burden-dashboard.html': 'The five layers of Massachusetts and New Hampshire tax burden',
}
# where the figures are about, which is not always Massachusetts
COVERAGE = {
    'nh-housing-dashboard.html':  ['New Hampshire'],
    'tax-burden-dashboard.html':  ['Massachusetts', 'New Hampshire'],
    'all-things-boston.html':     ['Boston, Massachusetts'],
    'haverhill-market-report.html': ['Haverhill, Massachusetts'],
    'all-things-haverhill.html':  ['Haverhill, Massachusetts'],
    'education-merrimack-valley.html': ['Merrimack Valley, Massachusetts'],
}

# ---------------------------------------------------------------- FAQ
# The visible Q&A and the FAQPage node are rendered from this one table, so the
# markup cannot claim an answer the page does not show. Schema-only FAQ was
# always against Google's content guideline, and is now pointless as well:
# Google retired the FAQ rich result on 2026-05-07 and deleted the
# documentation in June 2026. What still reads this is the AI answer engines,
# and they read the rendered page - which is why the block is injected rather
# than the node written on its own.
#
# Three hub pages only. These are what an engine lands on to answer "what is
# this site", "where do the numbers come from" and "how do I check one"; the
# dashboards answer their own subject and already carry Dataset.
#
# Nothing here states a figure that anything maintains. 351 is safe because it
# is fixed by statute. The per-feed refresh times are deliberately NOT copied
# from About - a cadence restated in two places goes quietly wrong the day one
# of them changes, which is the whole reason prose is a bad place for a
# maintained value. The answer points at About instead.
FAQ = {
 'index.html': [
  ('What is Massachusetts Data Hub?',
   'A public record of what the Commonwealth charges, spends and reports, '
   'assembled from primary government sources and published so anyone can check '
   'the arithmetic. It covers tax and budget, housing, energy, education, '
   'immigration, healthcare, pensions, lobbying and Boston city data, and carries '
   'all 351 Massachusetts municipalities as a single interactive instrument.'),
  ('Where do the figures come from?',
   'From the bodies that produce them. Federally: the Bureau of Labor Statistics, '
   'the Bureau of Economic Analysis, the Census Bureau, the Energy Information '
   'Administration, Customs and Border Protection and Immigration and Customs '
   'Enforcement. In Massachusetts: the Department of Revenue, the Division of '
   'Local Services, DESE, the Division of Insurance, CHIA, PERAC and OCPF, with '
   'property figures from MLS and the Warren Group. Where a figure comes from a '
   'non-government compilation instead, the Method page names it.'),
  ('How often is the data updated?',
   'There is no single site-wide update date, because one would only tell you '
   'when a script last ran. Each feed refreshes on its own clock, matched to when '
   'its source actually publishes, and the About page lists that schedule feed by '
   'feed. The site itself redeploys every three hours.'),
  ('Is it free to use, and can I take the data?',
   'Yes. Every page is free and needs no account. The full source, the data files '
   'and every revision are public in the project GitHub repository, and the JSON '
   'behind each dashboard is served directly, so a script can read it.'),
  ('Who builds it?',
   'Duncan Burns, a U.S. Air Force veteran and UMass graduate who has written '
   'op-eds for The Valley Patriot since 2016. The dashboards exist because a '
   'column can make an argument but cannot show you the arithmetic.'),
 ],
 'about.html': [
  ('Who is behind Massachusetts Data Hub?',
   'It is built and maintained by Duncan Burns, a U.S. Air Force veteran and '
   'UMass graduate. He is a licensed Massachusetts real estate agent and Notary '
   'Public, working as Operations Manager at a Greater Newburyport brokerage, '
   'and has written op-eds for The Valley Patriot since 2016, taking its '
   'Editor’s Choice Award that year. A North Shore native, he lives in the '
   'Merrimack Valley.'),
  ('Is this an official government site?',
   'No. It is an independent project. The figures are drawn from official '
   'government sources, but the site is not published by, affiliated with or '
   'endorsed by the Commonwealth of Massachusetts or any of its agencies.'),
  ('How can I check a figure for myself?',
   'Every figure is listed on the Method page with the source it came from, that '
   'source’s own URL, and the date it was last verified or refreshed. The '
   'underlying JSON and the full revision history are public in the GitHub '
   'repository, so any number can be traced back to the file and the commit that '
   'set it.'),
  ('What is the difference between the dashboards and the videos?',
   'The dashboards are data. The videos are labelled either parody or explainer, '
   'so nothing on them is mistaken for the record.'),
 ],
 'method.html': [
  ('What do the labels verified, live, fixed and re-read mean?',
   'Verified means checked by hand against the source. Live means refreshed by a '
   'feed, where the JSON is authoritative. Fixed means it cannot change: a '
   'recorded vote, a statute, a closed year. Re-read means there is no API, so a '
   'human re-reads the source by the date shown.'),
  ('What happens when two official sources disagree?',
   'Both are shown rather than averaged. Averaging two official figures produces '
   'a third number that no source publishes.'),
  ('Is anything on the site estimated or modelled?',
   'Nothing is modelled, estimated or smoothed unless the dashboard says so in '
   'plain language and names the method.'),
  ('How do I trace a figure back to its source?',
   'Find it in the section for its subject on this page. Each entry names the '
   'figure, its source, that source’s URL where one exists, and the date it '
   'was verified or last refreshed, along with the script that maintains it where '
   'one does.'),
 ],
}
FAQ_HEADING = 'Questions'

def faq_block(p, s):
    """The visible Q&A. Fenced, so a re-run replaces it instead of stacking.

    No trailing "every figure, its source and the date it was checked" line:
    index.html's sources card already ends on that exact sentence and the FAQ
    landed directly beneath it, printing it twice in a row, and on method.html
    the same line would have linked the reader to the page they were already
    reading.

    The rv scroll-reveal class is taken from the page rather than hardcoded.
    index and about define .rv{opacity:0} AND the IntersectionObserver that
    adds .vis; method.html inherits the rule from about's shell but not the
    script, because build_method.py replaces the body the observer lives in.
    Marking a section rv there hides it outright - that is exactly how all
    fourteen Method h2 headings shipped invisible. Reading the page for the
    observer means the animation comes back on its own if Method ever gains
    one, and cannot hide anything if it does not.
    """
    reveal = ' rv' if ("add('vis')" in s or 'add("vis")' in s) else ''
    rows = ''.join(
        '  <details class="faq-q"><summary>%s</summary>\n'
        '    <div class="faq-a">%s</div></details>\n'
        % (html.escape(q), html.escape(a)) for q, a in FAQ[p])
    return ('<!-- faq:start -->\n'
            '<section class="faq%s" id="faq" aria-labelledby="faq-h">\n'
            '  <h2 id="faq-h">%s</h2>\n%s'
            '</section>\n<!-- faq:end -->\n' % (reveal, FAQ_HEADING, rows))

def faq_node(p, url):
    return {'@type': 'FAQPage', '@id': url + '#faq',
            'isPartOf': {'@id': BASE + '#website'},
            'mainEntity': [{'@type': 'Question', 'name': q,
                            'acceptedAnswer': {'@type': 'Answer', 'text': a}}
                           for q, a in FAQ[p]]}

def last_commit(path):
    """git's own record of when this page last changed - not a date I chose"""
    try:
        out = subprocess.run(['git', 'log', '-1', '--format=%cs', '--', path],
                             capture_output=True, text=True, timeout=15)
        d = out.stdout.strip()
        return d if re.match(r'^\d{4}-\d{2}-\d{2}$', d) else None
    except Exception:
        return None

def page_title(s):
    m = re.search(r'<title>([^<]*)</title>', s)
    if not m:
        return None
    t = html.unescape(m.group(1)).strip()
    return re.split(r'\s+[\u2014|]\s+', t)[0].strip()

def page_desc(s):
    m = re.search(r'name="description" content="([^"]*)"', s)
    return html.unescape(m.group(1)).strip() if m else None

PERSON = {
    '@type': 'Person',
    '@id': BASE + 'about.html#duncan-burns',
    'name': 'Duncan Burns',
    'url': BASE + 'about.html',
    'image': BASE + 'assets/duncan-burns.jpg',
    'sameAs': [
        'https://valleypatriot.com/category/op-eds-editorials/duncan-burns/',
        'https://github.com/duncanburns2013-dot',
    ],
}
ORG = {
    '@type': 'Organization',
    '@id': BASE + '#publisher',
    'name': 'Massachusetts Data Hub',
    'url': BASE,
    'logo': BASE + 'favicon-512.png',
    'founder': {'@id': PERSON['@id']},
}
# the logo file was removed as an orphan, so do not claim one
ORG.pop('logo')

def schema_for(p, s, url):
    title, desc = page_title(s), page_desc(s)
    if not title or not desc:
        return None
    if p == 'index.html':
        node = {'@type': 'WebSite', '@id': BASE + '#website', 'name': 'Massachusetts Data Hub',
                'url': BASE, 'description': desc, 'inLanguage': 'en-US',
                'publisher': ORG, 'creator': PERSON}
    elif p == 'about.html':
        node = {'@type': 'AboutPage', '@id': url, 'url': url, 'name': title,
                'description': desc, 'inLanguage': 'en-US',
                'isPartOf': {'@id': BASE + '#website'}, 'mainEntity': PERSON}
    elif p in METHOD_PAGES:
        # Not a Dataset - these document where the figures came from. They were
        # returning None, so the page that proves provenance carried no schema
        # at all, which is the wrong one to leave invisible.
        node = {'@type': 'WebPage', '@id': url, 'url': url, 'name': title,
                'description': desc, 'inLanguage': 'en-US',
                'isPartOf': {'@id': BASE + '#website'},
                'about': {'@id': BASE + '#website'},
                'author': {'@id': PERSON['@id']}, 'publisher': ORG}
        when = last_commit(p)
        if when:
            node['dateModified'] = when
    elif p in NOT_A_DATASET:
        return None
    else:
        node = {'@type': 'Dataset', '@id': url + '#dataset',
                'name': DATASET_NAME.get(p, title), 'description': desc, 'url': url,
                'inLanguage': 'en-US', 'isAccessibleForFree': True,
                'creator': {'@id': PERSON['@id']}, 'publisher': ORG,
                'includedInDataCatalog': {'@type': 'DataCatalog', '@id': BASE + '#website',
                                          'name': 'Massachusetts Data Hub', 'url': BASE},
                'spatialCoverage': [{'@type': 'Place', 'name': n}
                                    for n in COVERAGE.get(p, ['Massachusetts'])]}
        when = last_commit(p)
        if when:
            node['dateModified'] = when
        # A Dataset that names no distribution tells a machine nothing is
        # downloadable, which was false here: the JSON behind these pages is
        # already public and serving application/json. Derived from the page's
        # own references rather than a hand-kept map, so it cannot drift.
        files = sorted(set(re.findall(r'data/[a-z0-9-]+\.json', s)))
        if files:
            node['distribution'] = [
                {'@type': 'DataDownload', 'encodingFormat': 'application/json',
                 'contentUrl': BASE + f} for f in files]
    node['@context'] = 'https://schema.org'
    ordered = {'@context': node.pop('@context')}
    ordered.update(node)
    return ordered

pages = sorted(p for p in glob.glob('*.html') if not p.startswith('_'))
only = sys.argv[1:]
unknown = [a for a in only if a not in pages]
if unknown:
    sys.exit('not a page here: ' + ', '.join(unknown))
stamp = [p for p in pages if p in only] if only else pages
added_desc = added_canon = fixed_og = added_noindex = moved = 0
added_icons = added_card = added_ld = 0
added_faq = 0
fixed_social = 0
escaped_meta = 0

# The front page's own og:description, which is the text every page built on the
# shared shell went out carrying. It is the sentinel for "this page never had
# social copy of its own" - not DESC['index.html'], which is the curated meta
# description and a different string again.
INHERITED_SOCIAL_DESC = None
if os.path.exists('index.html'):
    _m = re.search(r'<meta property="og:description" content="([^"]*)"',
                   io.open('index.html', encoding='utf-8').read())
    INHERITED_SOCIAL_DESC = _m.group(1) if _m else None

# the tab mark is the state's own outline; the .ico is there for older
# browsers and the crawlers that still ask for it by that name
ICONS = (
    '<link rel="icon" href="%sfavicon.svg" type="image/svg+xml">',
    '<link rel="icon" href="%sfavicon-32.png" sizes="32x32" type="image/png">',
    '<link rel="icon" href="%sfavicon-16.png" sizes="16x16" type="image/png">',
    '<link rel="icon" href="%sfavicon.ico" sizes="48x48">',
    '<link rel="apple-touch-icon" href="%sapple-touch-icon.png">',
)

for p in stamp:
    s = orig = io.open(p, encoding='utf-8').read()
    url = BASE + ('' if p == 'index.html' else p)

    # --- move any address the site used to answer on
    for old in FORMER:
        if old != BASE and old in s:
            s = s.replace(old, BASE)
            moved += 1

    # --- canonical: replace any existing one rather than stacking a second
    #
    # A redirect stub is the exception. shelter-immigrant-spending.html carried
    # a canonical pointing at immigration-dashboard.html, the page it was merged
    # into - which is the whole point of a retired URL, and is what consolidates
    # an old shared link onto the page that answers it. Stripping every
    # canonical and re-stamping only non-NOINDEX pages threw that away and left
    # the stub with none at all. A canonical that already points somewhere other
    # than the page's own URL was put there deliberately; keep it.
    keep_canon = None
    mc = re.search(r'<link rel="canonical" href="([^"]+)"[^>]*>', s)
    if mc and p in NOINDEX and mc.group(1) != url:
        keep_canon = mc.group(0)
    s = re.sub(r'[ \t]*<link[^>]+rel="canonical"[^>]*>\n?', '', s)
    if keep_canon:
        m = re.search(r'(<meta[^>]+name="viewport"[^>]*>\n)', s)
        if m:
            s = s[:m.end()] + keep_canon + '\n' + s[m.end():]
    if p not in NOINDEX:
        tag = '<link rel="canonical" href="%s">\n' % url
        m = re.search(r'(<meta[^>]+name="viewport"[^>]*>\n)', s)
        if m:
            s = s[:m.end()] + tag + s[m.end():]
            added_canon += 1

    # --- og:url pointed at another repository entirely on one page
    def og(m):
        global fixed_og
        if m.group(1) != url: fixed_og += 1
        return '<meta property="og:url" content="%s">' % url
    s = re.sub(r'<meta property="og:url" content="([^"]*)"\s*/?>', og, s)

    # --- description. DESC is the curated wording and it wins rather than
    # deferring to whatever the page already carries: leaving the page's own copy
    # alone is how "Nineteen dashboards" outlived a recount that put the real
    # figure at sixteen, three of those front-page cards being other projects.
    if p in DESC:
        want = '<meta name="description" content="%s">' % DESC[p]
        if want not in s:
            s2 = re.sub(r'[ \t]*<meta[^>]+name="description"[^>]*>\n?', '', s)
            m = re.search(r'(<title>.*?</title>\n)', s2, re.S)
            if m:
                s = s2[:m.end()] + want + '\n' + s2[m.end():]
                added_desc += 1

    # --- the social title and description a page inherited from its shell
    # seo.py curated <meta name="description"> and stopped there, but no
    # platform reads that tag: Facebook, LinkedIn and X read og:*. about,
    # method and videos are built on a shared shell, so all three went out
    # carrying the front page's og:title and og:description - a link to the
    # Videos page previewed as "Massachusetts Data Hub / Official data
    # dashboards covering taxes, housing...", which is the front page's pitch
    # and tells a reader nothing about what they are about to click.
    #
    # Only inherited copy is replaced. Four dashboards carry a deliberately
    # punchier social line than their meta description - all-things-boston
    # opens on "Veterans $3.3M. DEI/Equity $28.5M." - and blanket-syncing the
    # two tags would throw that away to fix an unrelated bug.
    if p != 'index.html':
        inherited_desc = INHERITED_SOCIAL_DESC
        mine = re.search(r'<meta name="description" content="([^"]*)"', s)
        od = re.search(r'<meta property="og:description" content="([^"]*)"', s)
        if mine and od and inherited_desc and od.group(1) == inherited_desc:
            for prop, attr in (('og:description', 'property'), ('twitter:description', 'name')):
                s = re.sub(r'<meta %s="%s" content="[^"]*">' % (attr, prop),
                           '<meta %s="%s" content="%s">' % (attr, prop, mine.group(1)), s)
            fixed_social += 1

        ot = re.search(r'<meta property="og:title" content="([^"]*)"', s)
        ti = re.search(r'<title>(.*?)</title>', s, re.S)
        if ot and ti and ot.group(1).strip() == SITE_NAME:
            want_t = html.escape(re.sub(r'\s+', ' ', ti.group(1)).strip(), quote=True)
            if want_t and want_t != SITE_NAME:
                for prop, attr in (('og:title', 'property'), ('twitter:title', 'name')):
                    s = re.sub(r'<meta %s="%s" content="[^"]*">' % (attr, prop),
                               '<meta %s="%s" content="%s">' % (attr, prop, want_t), s)

    # --- a bare & in a social tag, escaped
    # The block above escapes a title, but only for a page that INHERITED the
    # shell's - the one case it was written to repair. A page whose og:title was
    # written by hand never passes that test, so six of them went out carrying a
    # raw ampersand: "Massachusetts Tax Burden & State Budget". An HTML5 parser
    # recovers from "& S" because it is not a valid entity, which is why every
    # validator passed it; a stricter reader need not, and the repair is cheap
    # enough that there is no reason to find out which readers do.
    #
    # unescape-then-escape is idempotent: "A &amp; B" and "A & B" both land on
    # "A &amp; B", so this can run on every page on every pass.
    for prop, attr in (('og:title', 'property'), ('og:description', 'property'),
                       ('og:site_name', 'property'), ('twitter:title', 'name'),
                       ('twitter:description', 'name')):
        pat = r'(<meta %s="%s" content=")([^"]*)(">)' % (attr, prop)

        def _esc(m):
            global escaped_meta
            fixed = html.escape(html.unescape(m.group(2)), quote=True)
            if fixed != m.group(2):
                escaped_meta += 1
            return m.group(1) + fixed + m.group(3)

        s = re.sub(pat, _esc, s)

    # --- the icon set, stamped once and replaced rather than stacked
    s = re.sub(r'[ \t]*<link[^>]+rel="(?:icon|shortcut icon|apple-touch-icon)"[^>]*>\n?', '', s)
    m = re.search(r'(<link rel="canonical"[^>]*>\n)', s)
    if not m:
        m = re.search(r'(<meta[^>]+name="viewport"[^>]*>\n)', s)
    if not m:
        # a noindexed stub gets no canonical, and one of them carries no viewport
        # either, so fall back to the one tag every page is guaranteed to have
        m = re.search(r'(<title>.*?</title>\n)', s, re.S)
    if m:
        block = ''.join((t % BASE) + '\n' for t in ICONS)
        s = s[:m.end()] + block + s[m.end():]
        added_icons += 1

    # --- every page points at its own card
    # Sharing any of these used to produce the same picture, because one shared
    # og-image.png was added where a page had none and then never touched again.
    # build_cards.py renders a card per page from that page's own og:title and
    # og:description, so this both plants the tags on a page that has none and
    # corrects a page still naming the shared image - or, in one case, an image
    # that lives in a different repository altogether.
    own = os.path.join(CARDS_DIR, p[:-5] + '.jpg')
    if p not in NOINDEX and os.path.exists(own):
        img = '%s%s/%s.jpg' % (BASE, CARDS_DIR, p[:-5])
        if 'og:image' in s:
            s = re.sub(r'<meta property="og:image" content="[^"]*">',
                       '<meta property="og:image" content="%s">' % img, s)
            s = re.sub(r'<meta name="twitter:image" content="[^"]*">',
                       '<meta name="twitter:image" content="%s">' % img, s)
        else:
            card = ('<meta property="og:image" content="%s">\n'
                    '<meta name="twitter:image" content="%s">\n'
                    '<meta name="twitter:card" content="summary_large_image">\n') % (img, img)
            m = re.search(r'(<link rel="canonical"[^>]*>\n)', s)
            if m:
                s = s[:m.end()] + card + s[m.end():]
        added_card += 1

    # --- the visible FAQ, before the schema that describes it
    #
    # Fenced and replaced in place, so this is re-runnable and so build_about.py
    # regenerating about.html - and build_method.py regenerating method.html off
    # its shell - cannot leave a stale copy behind. seo.py runs last in
    # rebuild-generated.yml, which is what puts the current one back.
    s = re.sub(r'\n?<!-- faq:start -->.*?<!-- faq:end -->\n?', '\n', s, flags=re.S)
    if p in FAQ and p not in NOINDEX:
        m = re.search(r'([ \t]*</main>)', s)
        if not m:
            sys.exit('%s: no </main> to put the FAQ before' % p)
        s = s[:m.start()] + faq_block(p, s) + s[m.start():]
        added_faq += 1

    # --- structured data, replaced rather than stacked
    s = re.sub(r'\n?<script type="application/ld\+json">.*?</script>', '', s, flags=re.S)
    if p not in NOINDEX:
        node = schema_for(p, s, url)
        if node and p in FAQ:
            # A FAQPage whose answers are not on the page is a structured-data
            # policy breach, and the kind nothing would ever surface: no rich
            # result to lose, so no error in Search Console either. What keeps
            # the two honest is structural, not a check - the block above and
            # the node here are rendered from FAQ[p] in the same pass, under
            # the same condition, and the injection exits if it cannot place
            # the block. An assertion here comparing the table against HTML
            # this run just wrote from that table was tried and deleted: it
            # could not fail, which is worse than no check, because it reads
            # like one.
            inner = dict(node)
            inner.pop('@context', None)
            node = {'@context': 'https://schema.org',
                    '@graph': [inner, faq_node(p, url)]}
        if node:
            tag = ('<script type="application/ld+json">\n%s\n</script>\n'
                   % json.dumps(node, indent=2, ensure_ascii=False))
            m = re.search(r'(</head>)', s)
            if m:
                s = s[:m.start()] + tag + s[m.start():]
                added_ld += 1

    # --- keep the template and the redirect stub out of the index
    if p in NOINDEX and 'name="robots"' not in s:
        m = re.search(r'(<title>.*?</title>\n)', s, re.S)
        if m:
            s = s[:m.end()] + '<meta name="robots" content="noindex,follow">\n' + s[m.end():]
            added_noindex += 1

    if s != orig:
        io.open(p, 'w', encoding='utf-8', newline='\n').write(s)

if only:
    print('stamped only       : %s' % ', '.join(stamp))
    print('og:url normalised  : %d changed' % fixed_og)
    sys.exit(0)

# ------------------------------------------------------- cache-busting the embed
# The instrument is an iframe, and Pages serves it with max-age=600. A browser
# will keep showing its cached copy for those ten minutes after the outer page
# has already updated, which looks exactly like a deploy that did not take -
# the front page gains a link that the embed inside it has never heard of.
# The src carries a short hash of the file, so any edit to the instrument is a
# different URL and the stale copy can never be reused.
import hashlib
if os.path.exists('instrument.html') and os.path.exists('index.html'):
    _h = hashlib.sha1(io.open('instrument.html', 'rb').read()).hexdigest()[:10]
    _idx = io.open('index.html', encoding='utf-8').read()
    _new = re.sub(r'src="instrument\.html\?embed=1(?:&amp;v=[0-9a-f]+)?"',
                  'src="instrument.html?embed=1&amp;v=%s"' % _h, _idx)
    if _new != _idx:
        io.open('index.html', 'w', encoding='utf-8', newline=chr(10)).write(_new)
        print('embed cache key   : %s (changed)' % _h)
    else:
        print('embed cache key   : %s' % _h)

# ---------------------------------------------------------------- sitemap
listed = [p for p in pages if p not in NOINDEX]
# the town picker and its 351 pages (update-town-profiles.py writes their own tags)
listed += sorted(f.replace('\\', '/') for f in glob.glob('towns/index.html') + glob.glob('towns/*/index.html'))
def loc(p): return BASE + ('' if p == 'index.html' else p[:-10] if p.endswith('/index.html') else p)
# lastmod, not priority. Google ignores priority outright and uses lastmod to
# schedule recrawls - on a site with daily feeds that is the only signal here
# worth sending, and it was the one missing.
sm = ['<?xml version="1.0" encoding="UTF-8"?>',
      '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for p in listed:
    sm += ['  <url>', '    <loc>%s</loc>' % loc(p)]
    when = last_commit(p)
    if when:
        sm += ['    <lastmod>%s</lastmod>' % when]
    sm += ['  </url>']
sm.append('</urlset>')
io.open('sitemap.xml', 'w', encoding='utf-8', newline='\n').write('\n'.join(sm) + '\n')

# ---------------------------------------------------------------- robots
io.open('robots.txt', 'w', encoding='utf-8', newline='\n').write(
    'User-agent: *\nAllow: /\n\nSitemap: %ssitemap.xml\n' % BASE)

print('structured data    : %d pages' % added_ld)
print('FAQ blocks         : %d pages' % added_faq)
print('icon sets stamped  : %d' % added_icons)
print('social cards added : %d' % added_card)
print('pages moved to BASE: %d' % moved)
print('canonicals stamped : %d' % added_canon)
print('descriptions added : %d' % added_desc)
print('social copy fixed  : %d (og/twitter title+description inherited from a shell)' % fixed_social)
print('og:url normalised  : %d changed' % fixed_og)
print('social tags escaped: %d (a bare & in an og/twitter title or description)' % escaped_meta)
print('noindex added      : %d (%s)' % (added_noindex, ', '.join(NOINDEX)))
print('sitemap.xml        : %d urls' % len(listed))
print('robots.txt         : written')
