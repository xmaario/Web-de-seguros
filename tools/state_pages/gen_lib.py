import os, sys
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "content")
TODAY = "2026-12-01"

def page(st):
    n = st["name"]; slug = st["slug"]
    rows = "\n".join(f'            <tr><th scope="row">{k}</th><td>{v}</td></tr>' for k, v in st["table"])
    def ul(items): return "      <ul>\n" + "\n".join(f"        <li>{i}</li>" for i in items) + "\n      </ul>"
    faqs = "\n".join(f"      <h3>{q}</h3>\n      <p>{a}</p>" for q, a in st["faq"])
    head = f"""title: {st['title']}
description: {st['desc']}
path: guides/{slug}.html
section: guides/index.html
type: article
listed: no
category: Car insurance
date: {TODAY}
related: guides/state-minimum-car-insurance.html, guides/liability-limits-explained.html, guides/how-much-car-insurance-do-you-need.html
takeaways: {' | '.join(st['takeaways'])}
sources: {st['sources']}
topic: Coverage basics
---"""
    body = f"""
    <article class="container prose">
      <h1>{n} Car Insurance Requirements</h1>
      <p class="lead">{st['lead']}</p>

      <h2>The short answer</h2>
      <p>{st['short']}</p>
      <div class="table-wrap">
        <table>
          <thead><tr><th scope="col">Requirement</th><th scope="col">{n}</th></tr></thead>
          <tbody>
{rows}
          </tbody>
        </table>
      </div>

      <h2>What the minimum covers, and what it doesn't</h2>
      <p>{st['covers']}</p>
{ul(st['not_covered'])}

      <h2>{st['system_h2']}</h2>
{st['system']}

      <h2>Penalties for driving without insurance in {n}</h2>
      <p>{st['penalties_intro']}</p>
{ul(st['penalties'])}
      <p>{st['penalties_note']}</p>

      <h2>Is the {n} minimum enough?</h2>
      <p>{st['enough']}</p>
      <aside class="callout example"><span class="callout-title">Example</span><p>{st['example']}</p></aside>
      <p>Many drivers choose higher limits such as 100/300/100, especially if they own a home or have savings. Our <a href="../liability-coverage-calculator.html">liability insurance calculator</a> gives you a starting point, and <a href="how-much-car-insurance-do-you-need.html">How Much Car Insurance Do You Need?</a> walks through the decision.</p>

      <h2>Before you buy: a quick checklist</h2>
      <ol>
        <li>Confirm the policy meets {n}'s current minimum: {st['min']}{st['checklist_extra']}.</li>
        <li>Decide whether you want limits above the minimum to protect your savings.</li>
        <li>Add collision and comprehensive if your car is financed, leased or hard to replace.</li>
        <li>Keep proof of insurance in the car or on your phone.</li>
        <li>Compare at least three quotes with the same coverage. See <a href="how-to-compare-car-insurance-quotes.html">how to compare car insurance quotes</a>.</li>
      </ol>

      <h2>Common questions</h2>
{faqs}

      <h2>The bottom line</h2>
      <p>{st['bottom']} See how {n} compares with other states in our <a href="state-minimum-car-insurance.html">minimum car insurance by state</a> table, and confirm current rules with the {st['agency']} before you buy.</p>

      <p class="note">This page is general information, not insurance, legal, or financial advice. Requirements, fines and procedures change and can depend on your situation. Check with {n} authorities and your insurer. Reviewed {TODAY[:7].replace('-12',' December').replace('2026','2026')}.</p>
    </article>
"""
    body = body.replace("Reviewed 2026 December.", "Last reviewed December 2026.")
    return head + "\n" + body.lstrip("\n")

