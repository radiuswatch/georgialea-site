#!/usr/bin/env python3
"""Darius Cole, weekly series #1: Holiday Spending Without Debt -> plan.html (render with render.cjs).
Facts checked December 3, 2026 (sources on the 'sources' page)."""
import os, re

D = os.path.dirname(os.path.abspath(__file__))
css = open(os.path.join(D, 'style.css')).read()
BOOK = 'Holiday Spending Without Debt'
LABEL = 'Darius Cole is an AI-generated digital creator'
CHECKED = 'December 3, 2026'

# Federal Reserve G.19, release of Nov 6, 2026 (Q3 2026, preliminary)
APR_ALL = 21.19        # average APR, all credit card accounts
APR_INT = 22.36        # average APR, accounts assessed interest

PAGES = []          # list of (id, cls, html)


def page(pid, body, cls=''):
    PAGES.append((pid, cls, body))


def band(num, title, desc):
    return (f'<div class="band"><div class="pn">Part {num}</div><div class="pt">{title}</div>'
            f'<div class="pd">{desc}</div></div>')


def head(kick, title, dek=None):
    h = f'<div class="kick">{kick}</div><h2>{title}</h2>'
    if dek:
        h += f'<p class="dek">{dek}</p>'
    return h + '<div class="rule"></div>'


def money(x, cents=False):
    return f'${x:,.2f}' if cents else f'${x:,.0f}'


# ---------------------------------------------------------------- hypothetical numbers (computed, not invented)
def payoff(balance, apr, pay=None, minimum=False):
    """Monthly simulation. minimum=True: pay 1% of balance + that month's interest, at least $25."""
    months = interest = 0
    while balance > 0.005:
        i = balance * apr / 12
        interest += i
        p = max(25, balance * 0.01 + i) if minimum else pay
        p = min(p, balance + i)
        balance += i - p
        months += 1
    return months, interest


def yrs(m):
    y, r = divmod(m, 12)
    if y == 0:
        return f'{m} months'
    if (y, r) == (1, 0):
        return '1 year'
    return f'{y} yr{"s" if y > 1 else ""} {r} mo' if r else f'{y} years'


# ================================================================= COVER
page('cover', '''<img src="cover.jpg" alt=""><div class="topshade"></div><div class="botshade"></div><div class="frame"></div>
<div class="cv"><div class="kick">Darius Cole · Weekly Money Series · No. 1</div><div class="orn"></div>
<h1>Holiday Spending<span class="amp">without</span><em>Debt</em></h1>
<p class="sub">A clear plan to give, host and travel this season, and still start the new year with nothing new on the card</p></div>
<div class="aifoot">Darius Cole is an AI-generated digital creator. Educational only, not financial advice.</div>''', 'cover')

# ================================================================= WELCOME
page('welcome', head('A note before we begin', 'The best gift is a clean January') + '''
<p class="lead">I'm Darius Cole. Every December I watch the same story play out: good people, generous people, spending money they don't have yet so the season feels the way they hoped it would. Then January arrives with the statements.</p>
<p>This book is about breaking that pattern without becoming the person who skips the holidays. I don't think generosity and discipline are opposites. The most generous households I've studied are usually the most organized ones, because they decide in advance what the season costs and then enjoy it without a knot in their stomach.</p>
<p>The method is simple. You set one number before you shop. You split it across gifts, food, travel and the extras everyone forgets. You pay with money you already have. You protect yourself from the traps that are busiest this time of year: high-interest balances, stacked "pay in 4" plans and scammers who know exactly when you are rushed and distracted. Then, in January, you clean up and start next year's fund so the whole thing gets easier.</p>
<h3>What you'll find inside</h3>
<p><b>Part I</b> builds your holiday number, your gift list and your sinking funds. <b>Part II</b> covers how to pay: cash and debit versus credit, what a balance really costs (with the math shown) and the fine print of Buy Now, Pay Later. <b>Part III</b> covers holiday scams and safe online shopping. <b>Part IV</b> handles travel, hosting, returns and the January clean-up. The <b>worksheets</b> at the back turn it all into a plan on paper.</p>
<h3>How to use this book</h3>
<ul><li>Read Part I tonight and fill in Worksheet A before you buy anything else.</li>
<li>Keep the gift list (Worksheet B) and the tracker (Worksheet C) on your phone or fridge and update them as you go.</li>
<li>Put a reminder in your calendar for the first week of January to work through Chapter 12.</li></ul>
<div class="callout"><span class="t">What you'll need</span><p>A pen or pencil, your most recent bank and card statements, the login for each account you'll shop with, and about an hour for Part I. Honest numbers matter more than neat ones.</p></div>
<p class="sig">Let's get you through December in one piece. <span>Darius</span></p>''')

page('notice', head('Before you start', 'Straight talk about this book') + f'''
<div class="straight" style="margin-top:0"><span class="t">Educational, not financial advice</span>
<p><b>This book is general education, not financial, legal or tax advice.</b> I don't know your income, your debts or your family, and I'm not recommending any specific card, lender, app or product. Nothing in these pages promises you any savings, income or result. For decisions about your own situation, talk to a qualified professional, such as a nonprofit credit counselor or a licensed financial planner.</p>
<p>Every example with numbers in it is a <b>hypothetical illustration</b> and is labeled that way. Real interest rates, fees and store policies vary, so always check the terms in front of you.</p>
<p>And for the record: I'm an AI-generated digital creator, a fictional character. The ideas here should stand or fall on their own merits, so test them against your own judgment.</p></div>
<div class="callout" style="margin-top:16px"><span class="t">Facts checked {CHECKED}</span>
<p>Interest-rate figures, Buy Now, Pay Later rules and scam guidance were checked against official sources on {CHECKED}. These things change. Where a number moves often, I tell you where to <b>check the current figure</b>, and the sources page at the back lists where each fact came from.</p></div>
<h3>Three promises I can make</h3>
<div class="grid3" style="margin-top:8px">
<div class="card"><span class="t">1 · No shame</span><p>If you already have holiday debt from last year, you are in good company. This book starts from where you are.</p></div>
<div class="card"><span class="t">2 · No gimmicks</span><p>No secret hacks, no "one weird trick." Just a plan, the math behind it and the traps to avoid.</p></div>
<div class="card"><span class="t">3 · Plain English</span><p>Every term is explained the first time it appears. If a page needs a calculator, the numbers are already worked out.</p></div></div>
<h3>The one rule behind every chapter</h3>
<p class="lead" style="margin-top:6px">Decide what the season costs <em>before</em> the season decides for you.</p>
<p>Most holiday debt isn't one big mistake. It is a hundred small, reasonable-feeling purchases made without a total in mind. A number written down in early December is the single most effective tool in this book.</p>''')

# ================================================================= CONTENTS
TOC = [
    (None, [('', 'A note before we begin', 'welcome'), ('', 'Straight talk about this book', 'notice')]),
    ('Part I · Plan the Season', [('1', 'The holiday number method', 'ch1'), ('2', 'Building your number: a worked example', 'ch1b'),
                                  ('3', 'Gift lists and limits', 'ch2'), ('4', 'Sinking funds: next year starts in January', 'ch3')]),
    ('Part II · How You Pay', [('5', 'Cash and debit versus credit', 'ch4'), ('6', 'The real cost of carrying a balance', 'ch5'),
                               ('7', 'Buy Now, Pay Later: read the fine print', 'ch6')]),
    ('Part III · Shop Safely', [('8', 'The holiday scams to know', 'ch7'), ('9', 'Online shopping safety', 'ch8')]),
    ('Part IV · Travel, Hosting &amp; January', [('10', 'Travel and hosting on a budget', 'ch9'), ('11', 'Returns, receipts and price adjustments', 'ch10'),
                                                 ('12', 'The January clean-up plan', 'ch11'), ('13', 'Your season at a glance', 'ch12')]),
    ('Worksheets', [('A', 'Holiday budget', 'ws1'), ('B', 'Gift list and limits', 'ws2'), ('C', 'Holiday spending tracker', 'ws3'),
                    ('D', 'Sinking fund planner', 'ws4'), ('E', 'January clean-up', 'ws5')]),
    (None, [('', 'Sources', 'sources'), ('', 'A closing note', 'close')]),
]
toc_html = ''
for part, rows_ in TOC:
    if part:
        toc_html += f'<div class="part">{part}</div>'
    for n, t, pid in rows_:
        toc_html += f'<div class="row"><span class="lbl"><i>{n}</i>{t}</span><span class="dots"></span><span class="pg">{{{{pg:{pid}}}}}</span></div>'
page('contents', head('Contents', 'What\'s in this book') + f'<div class="toc">{toc_html}</div>')

# ================================================================= PART I
page('ch1', band('I', 'Plan the Season', 'A holiday that is planned in early December costs less, and feels better, than one that is improvised in a checkout line.') +
     head('Chapter 1', 'The holiday number method') + '''
<div class="cols2">
<p>Most people budget for the holidays backwards. They start with the list of people and plans, estimate what each will cost, add it up and hope. The total is whatever it turns out to be, and the gap is filled with a credit card.</p>
<p>I want you to work the other direction. Start with <b>the money you actually have</b>, decide the total, and only then divide it up. That total is your <b>holiday number</b>. Everything else in this book serves it.</p>
<h3>Step 1 · Count what's really available</h3>
<p>Add up three things: any money you already set aside for the holidays, what your December budget can spare <em>after</em> rent, bills, groceries and minimum debt payments, and any one-time money you know is coming before you shop, such as a confirmed bonus. Do not count your emergency fund. Do not count money you hope to get. Do not count available credit. Credit is not money you have; it is money you will owe.</p>
<h3>Step 2 · Hold back a buffer</h3>
<p>Set aside about 10 percent for the things you will forget: wrapping paper, a last-minute guest, shipping, batteries, a tip for the person who delivers your mail. A buffer you don't spend becomes the first deposit in next year's fund.</p>
<h3>Step 3 · Split it into four buckets</h3>
<p><b>Gifts</b> (people on your list), <b>Food and hosting</b> (meals, treats, parties you attend or throw), <b>Travel</b> (gas, fares, pet care, a hotel night) and <b>Extras</b> (decorations, cards, tips, charitable giving, outfits). Your mix is your own. A family hosting dinner will weight food heavily; someone flying home will weight travel.</p>
<h3>Step 4 · Assign every dollar</h3>
<p>Give each bucket a limit, then give each person and event its own line inside that limit. Chapter 3 and Worksheet B do this for gifts. When a line is used up, it is used up. If something new comes along, money moves <em>between</em> lines; the total does not grow.</p>
</div>
<div class="callout"><span class="t">The rule that makes it work</span><p>Your holiday number is a <b>ceiling, not a target</b>. Coming in under it is not a failure of generosity; it is a head start on next year.</p></div>''', 'has-band')

# worked example
avail = [('Holiday savings already set aside', 450), ('Spare from December budget (after all bills)', 300), ('Confirmed one-time money (small year-end bonus)', 150)]
tot = sum(v for _, v in avail)
buf = round(tot * 0.10)
spend = tot - buf
BK = [('Gifts', .50), ('Food and hosting', .22), ('Travel', .16), ('Extras (decor, cards, tips, giving)', .12)]
bk_amt = [(n, round(spend * s)) for n, s in BK]
bk_amt[-1] = (bk_amt[-1][0], spend - sum(a for _, a in bk_amt[:-1]))
av_rows = ''.join(f'<tr><td>{n}</td><td class="num">{money(v)}</td></tr>' for n, v in avail)
bk_rows = ''.join(f'<tr><td>{n}</td><td class="num">{s * 100:.0f}%</td><td class="num">{money(a)}</td></tr>' for (n, a), (_, s) in zip(bk_amt, BK))
page('ch1b', head('Chapter 2', 'Building your number: a worked example', 'Here is the whole method applied to one household, start to finish. Swap in your own numbers on Worksheet A.') + f'''
<div class="callout"><span class="hypo">Hypothetical illustration</span>
<p style="margin-bottom:8px"><b>Jordan</b> is a made-up single parent with two kids, a sister and parents nearby, and a December work party. Jordan isn't hosting the main dinner this year but is bringing two dishes and driving three hours to see family.</p>
<div class="grid2">
<div><h4 style="margin-top:0">Steps 1 and 2 · What's available</h4>
<table class="data"><tr><th>Source</th><th class="num">Amount</th></tr>{av_rows}
<tr class="hl"><td>Total available</td><td class="num">{money(tot)}</td></tr>
<tr><td>Buffer held back (10%)</td><td class="num">−{money(buf)}</td></tr>
<tr class="hl"><td>Holiday number</td><td class="num">{money(spend)}</td></tr></table></div>
<div><h4 style="margin-top:0">Step 3 · Four buckets</h4>
<table class="data"><tr><th>Bucket</th><th class="num">Share</th><th class="num">Limit</th></tr>{bk_rows}
<tr class="hl"><td>Total</td><td class="num">100%</td><td class="num">{money(spend)}</td></tr></table></div></div></div>
<h3>What Jordan did <em>not</em> count</h3>
<p>Jordan has a $2,000 credit limit with nothing on it and a $1,200 emergency fund. Neither one appears in the table. The credit line is not money Jordan has, and the emergency fund is for emergencies, not for the season. If the car breaks down on the drive home, that fund is what keeps a bad day from becoming a balance.</p>
<h3>Step 4 · Assigning the gift bucket</h3>
<p>Jordan's {money(bk_amt[0][1])} gift bucket becomes lines: $110 for each child, $40 each for the sister and both parents, $25 for a work gift exchange, $30 for teachers and the bus driver together, and the rest held for the unexpected. Each line goes on Worksheet B, and each purchase goes on Worksheet C the day it happens.</p>
<div class="straight"><span class="t">What if the number feels too small?</span><p>That feeling is information, not failure. You have three honest options: <b>reduce</b> (fewer people, smaller gifts, a group exchange), <b>replace</b> (homemade, experiences, time) or <b>delay</b> (a "January gift" bought in post-holiday sales with January money). The option I'm asking you to take off the table is <b>borrow</b>, because Chapter 6 shows what it really costs.</p></div>''')

page('ch2', head('Chapter 3', 'Gift lists and limits', 'A written list with a dollar limit on every name is the difference between a plan and a wish.') + '''
<div class="cols2">
<h3>Write the list first</h3>
<p>Before you open a shopping app, write down every person you plan to give to, including the easy-to-forget ones: teachers, coaches, coworkers, a neighbor who watches your house, hosts of parties you'll attend. Most budget surprises come from people who weren't on the list on December 1 and were very much on it by December 20.</p>
<h3>Put a limit on every name</h3>
<p>Next to each name, write a dollar limit that fits inside your gift bucket. Then write an idea, and only then go shopping. The limit includes tax and shipping. A $40 limit is not a $40 price tag plus $9 shipping.</p>
<h3>Five ways to give well for less</h3>
<p><b>Draw names.</b> A family or office gift exchange turns ten small gifts into one good one. Suggest it early; many relatives are quietly relieved.</p>
<p><b>Agree on a cap.</b> "Let's keep it to $25 each this year" is a kind thing to say. It protects everyone, not just you.</p>
<p><b>Give time or skill.</b> An evening of babysitting, a home-cooked meal, help with a résumé or a repair. Write it on a card with a date so it actually happens.</p>
<p><b>Give experiences together.</b> A picnic, a hike, a free museum day or a movie night at home often becomes the memory that lasts longest.</p>
<p><b>Shop with a list, not a feed.</b> Ads and "deals of the day" are designed to add names and items to your list. If it isn't on the list, it waits a day.</p>
<h3>The conversation with kids</h3>
<p>Children notice far more about how money is handled than about any single gift. A simple, honest framing works: "We decided how much we're spending this year, and we're sticking to it, so January is calm too." Older kids can help by choosing within a limit, which is one of the most useful money lessons there is.</p>
</div>
<div class="callout keep"><span class="t">The 24-hour rule</span><p>For any unplanned item over $25, put it in the cart and walk away for 24 hours. If you still want it tomorrow and there's room on the list, buy it. Real deals almost always survive a day; pressure tactics depend on you not waiting.</p></div>''')

sf_rows = ''
for goal in (600, 900, 1200, 1800):
    sf_rows += f'<tr{" class=hl" if goal == 900 else ""}><td>{money(goal)}</td><td class="num">{money(goal / 11, True)}</td><td class="num">{money(goal / 24, True)}</td><td class="num">{money(goal / 48, True)}</td></tr>'
page('ch3', head('Chapter 4', 'Sinking funds: next year starts in January', 'The holidays come on the same date every year. A sinking fund turns a December shock into a small monthly habit.') + f'''
<p>A <b>sinking fund</b> is money you set aside, a little at a time, for a cost you know is coming. It is different from an emergency fund. An emergency fund is for the surprise you can't predict; a sinking fund is for the expense you can see on the calendar. The holidays are the most predictable large expense most households have, which makes them the perfect place to start.</p>
<div class="callout"><span class="hypo">Hypothetical illustration</span>
<p style="margin-bottom:6px"><b>How much to set aside to have a holiday fund ready by early December 2027,</b> starting in January 2027 (about 11 months, 24 semimonthly paychecks or 48 weeks). Figures are simple division; interest, if any, would be a small bonus.</p>
<table class="data"><tr><th>Goal for next season</th><th class="num">Per month (11)</th><th class="num">Per paycheck (24)</th><th class="num">Per week (48)</th></tr>{sf_rows}</table></div>
<div class="grid2" style="margin-top:6px">
<div><h3 style="margin-top:4px">How to set one up</h3>
<ul><li><b>Pick the goal.</b> Use this year's actual spending (Worksheet C) as your starting point.</li>
<li><b>Give it a home.</b> A separate savings account, or a named "bucket" inside one, keeps it from blending into everyday money. Look for a federally insured account with no monthly fee.</li>
<li><b>Automate it.</b> Schedule a transfer for payday. Money you never see is money you don't miss.</li>
<li><b>Leave it alone.</b> It is for December. If you raid it in July, write down how you'll refill it.</li></ul></div>
<div><h3 style="margin-top:4px">Other funds worth having</h3>
<p>Once the holiday fund is running, the same method works for every predictable "surprise":</p>
<ul><li>Birthdays and celebrations through the year</li><li>Car maintenance, registration and tires</li><li>Annual subscriptions and insurance premiums</li><li>Back-to-school costs</li><li>Travel to family events</li></ul>
<p>Worksheet D lets you plan up to six funds on one page.</p></div></div>
<div class="straight"><span class="t">Late to start this year?</span><p>That's fine. Use Chapter 1 for this season with the money you have, and start the fund in January. Even $20 a paycheck adds up to $480 by next December, money that would otherwise have gone on a card.</p></div>''')

# ================================================================= PART II
page('ch4', band('II', 'How You Pay', 'The same $100 gift can cost $100 or a good deal more, depending entirely on how and when you pay for it.') +
     head('Chapter 5', 'Cash and debit versus credit') + '''
<div class="cols2">
<p>There's an old piece of advice that says "use cash and you'll spend less." There's a newer one that says "always use credit for the protections and rewards." Both contain some truth. The honest answer is that the best method depends on one question: <b>will you pay the full statement balance by the due date?</b></p>
<h3>Cash and the envelope method</h3>
<p>Cash is the most physical way to stick to a limit. Some people withdraw each bucket's limit and put it in a labeled envelope. When the envelope is empty, that bucket is done. It is old-fashioned and very effective. The downsides: cash can be lost or stolen, it can't be used for most online shopping, and it has no dispute rights if a seller doesn't deliver.</p>
<h3>Debit cards</h3>
<p>Debit spends money you already have, which keeps you out of debt by design. The trade-off is that the money leaves your checking account right away. If a debit card number is stolen, the money is gone while the bank investigates, and that can mean bounced bills. Federal rules limit your liability for unauthorized debit transactions, but the limit depends on <b>how quickly you report</b>, so check your account often and report problems immediately.</p>
<h3>Credit cards</h3>
<p>Used well, a credit card is a useful tool. The Federal Trade Commission notes that credit cards generally give you the most protection when shopping, including the right to dispute charges for items never delivered or billed incorrectly. Your own money isn't touched while a dispute is reviewed. Under federal billing rules, you generally have <b>60 days</b> from when the statement with the error was sent to dispute in writing.</p>
<p>Used badly, it is the most expensive way to celebrate. If you carry a balance, interest is charged on it, month after month. That's Chapter 6.</p>
</div>
<table class="data" style="margin-top:4px"><tr><th style="width:22%">Method</th><th>Strength</th><th>Watch out for</th><th style="width:25%">Best for</th></tr>
<tr><td>Cash / envelopes</td><td>Hard limit you can see</td><td>Loss, theft, no online use, no dispute rights</td><td>In-person shopping, food, tips</td></tr>
<tr><td>Debit card</td><td>Spends only what you have</td><td>Stolen numbers drain checking; report fast</td><td>Trusted stores, everyday buys</td></tr>
<tr><td>Credit card, paid in full</td><td>Strongest dispute rights, no interest if paid by the due date</td><td>Easy to overspend; you must pay in full</td><td>Online orders, travel, larger items</td></tr>
<tr class="hl"><td>Credit card, balance carried</td><td colspan="2">Interest at rates that recently averaged above 21% a year (Chapter 6)</td><td>Avoid for the holidays</td></tr></table>''', 'has-band')

bal = 1500
r = APR_INT / 100
first = bal * r / 12
scen = [('Minimum payment*', None, True), ('$75 a month', 75, False), ('$150 a month', 150, False), ('$300 a month', 300, False)]
pay_rows = ''
res = {}
for lbl, p, mn in scen:
    m, i = payoff(bal, r, p, mn)
    res[lbl] = (m, i)
    pay_rows += f'<tr{" class=hl" if mn else ""}><td>{lbl}</td><td class="num">{yrs(m)}</td><td class="num">{money(i)}</td><td class="num">{money(bal + i)}</td></tr>'
m75, i75 = res['$75 a month']
g100 = 100 * (1 + i75 / bal)
mmin, imin = res['Minimum payment*']
page('ch5', head('Chapter 6', 'The real cost of carrying a balance', 'Interest is the price of time. On a credit card, time is expensive.') + f'''
<p>A credit card's <b>APR</b> (annual percentage rate) is the yearly interest rate on a balance you don't pay off. If you pay the full statement balance by the due date, most cards charge no interest on purchases. Carry any part of it past the due date and interest starts to build, usually on your average daily balance, and usually you lose that interest-free grace period on new purchases too until the balance is paid in full.</p>
<div class="grid2" style="margin:4px 0 6px">
<div class="card"><span class="t">Facts checked {CHECKED}</span><p>The Federal Reserve's G.19 release of November 6, 2026 reports an average credit card APR of <b>{APR_ALL:.2f}%</b> across all accounts and <b>{APR_INT:.2f}%</b> on accounts that were actually charged interest, for the third quarter of 2026 (preliminary figures).</p></div>
<div class="card"><span class="t">Your card is what counts</span><p>Averages hide a wide range. Store cards and cards for people rebuilding credit are often much higher. Your exact APR is printed on your statement and in your account online. Check the current figure before you use the tables below.</p></div></div>
<div class="callout"><span class="hypo">Hypothetical illustration</span>
<p style="margin-bottom:6px"><b>A {money(bal)} holiday balance at {APR_INT:.2f}% APR</b> (the Q3 2026 average for accounts charged interest), with no new purchases. Interest is figured monthly for simplicity; real cards compute it daily, so actual numbers differ slightly.</p>
<table class="data"><tr><th>If you pay…</th><th class="num">Time to pay off</th><th class="num">Total interest</th><th class="num">Total paid</th></tr>{pay_rows}</table>
<p class="small" style="margin:6px 0 0">*Minimum assumed here as 1% of the balance plus that month's interest, or $25, whichever is more. Card formulas vary; your statement shows your own minimum and how long it would take.</p></div>
<h3>Reading the table</h3>
<p>Interest in the first month alone is about <b>{money(first, True)}</b> ({money(bal)} × {APR_INT:.2f}% ÷ 12). Paying only the minimum, this one season takes about <b>{yrs(mmin)}</b> to clear and costs about <b>{money(imin)}</b> in interest, long after the decorations are packed away. At $75 a month, every $100 gift really costs about <b>{money(g100, True)}</b>. Doubling or quadrupling the payment shrinks both the time and the interest dramatically.</p>
<div class="straight" style="margin-top:6px"><span class="t">The takeaway</span><p>If you already have a balance, the fastest win is paying more than the minimum. If you don't, the cheapest holiday is one you pay for with money you already have. Your statement includes a "minimum payment warning" box showing your own payoff time; it is worth reading.</p></div>''')

page('ch6', head('Chapter 7', 'Buy Now, Pay Later: read the fine print', '"Pay in 4" feels like it isn\'t debt. It is. It is just debt with a friendlier checkout button.') + '''
<div class="cols2">
<p><b>Buy Now, Pay Later</b> (BNPL) splits a purchase into installments. The most common version is "pay in 4": a quarter at checkout, then three more payments every two weeks, often with no interest if every payment is on time. Longer plans, spread over months, can carry interest much like a credit card. BNPL is offered at checkout by most large online stores, and it is busiest in exactly the season when budgets are tightest.</p>
<h3>Where the trouble starts</h3>
<p><b>Stacking.</b> One plan is easy to track. Five plans with different lenders and different due dates are not. A Consumer Financial Protection Bureau (CFPB) study of 2022 lending data, published in January 2025, found that about 63 percent of BNPL borrowers had more than one loan open at the same time, and about a third used more than one BNPL company.</p>
<p><b>Autopay from checking.</b> Payments are usually pulled automatically from a debit card or bank account. If several land the same week as rent, you can face overdraft fees from your bank on top of any late fees from the lender.</p>
<p><b>Late fees and lost protections.</b> Fees and policies differ by company. Some charge late fees, some may stop letting you use the service, and some report to credit bureaus. Read the terms for the specific plan.</p>
<p><b>Returns and disputes.</b> Returning an item doesn't always pause the payment schedule, and refunds can take time to reach the plan. In 2024 the CFPB said BNPL lenders should give users credit-card-style dispute rights. It <b>withdrew that interpretive rule on May 12, 2025</b>, so dispute and refund protections now depend largely on each lender's own policies and on state law. Check the current terms before you rely on them.</p>
<p><b>It hides the total.</b> Seeing "$25 today" instead of "$100" is the whole point of the design. Your holiday number counts the full price of the item on the day you buy it, not the first installment.</p>
</div>
<div class="grid2" style="margin-top:6px">
<div class="callout" style="margin:0"><span class="t">If you use BNPL anyway</span><ul style="margin:0"><li>Only for an item already on your list and inside its limit</li><li>One plan at a time, never stacked</li><li>Write every due date on Worksheet C</li><li>Make sure the money will be in the account on each date</li></ul></div>
<div class="callout" style="margin:0"><span class="t">Questions before you click</span><ul style="margin:0"><li>What is the total, and is there interest?</li><li>What happens if a payment is late?</li><li>How are returns and refunds handled?</li><li>Does this lender report to credit bureaus?</li></ul></div></div>''')

# ================================================================= PART III
page('ch7', band('III', 'Shop Safely', 'Scammers love the holidays for the same reason stores do: everyone is shopping, rushed and expecting packages.') +
     head('Chapter 8', 'The holiday scams to know') + '''
<p>The Federal Trade Commission reports that people told it about a record <b>$15.9 billion</b> in fraud losses in 2025, and it believes the true figure is far higher because most fraud is never reported. Holiday scams aren't new or clever. They are the same few patterns in seasonal costumes.</p>
<div class="cols2">
<div class="keep" style="margin-bottom:9px"><h3 style="margin-top:0">Fake stores and too-good deals</h3><p style="margin-bottom:3px">Polished websites and social-media ads offer popular items at prices far below everyone else. The item never arrives, or something cheap and different does.</p><p class="small" style="margin:0"><b style="color:var(--red)">The tell:</b> a store you've never heard of, a price that seems impossible, and no real contact information.</p></div>
<div class="keep" style="margin-bottom:9px"><h3 style="margin-top:0">Delivery texts and emails</h3><p style="margin-bottom:3px">"Your package couldn't be delivered. Update your address here." The link leads to a page that asks for card details or a small "redelivery fee."</p><p class="small" style="margin:0"><b style="color:var(--red)">The tell:</b> an unexpected message with a link. Check tracking in the carrier's or store's own app instead.</p></div>
<div class="keep" style="margin-bottom:9px"><h3 style="margin-top:0">Gift card payment demands</h3><p style="margin-bottom:3px">A "seller," "utility company" or "relative in trouble" asks to be paid with gift cards, a wire transfer, a payment app or cryptocurrency.</p><p class="small" style="margin:0"><b style="color:var(--red)">The tell:</b> the FTC's warning is blunt: only scammers insist on payment that way.</p></div>
<div class="keep" style="margin-bottom:9px"><h3 style="margin-top:0">Fake charities</h3><p style="margin-bottom:3px">Season-of-giving appeals use names that sound like real charities, emotional stories and pressure to give right now.</p><p class="small" style="margin:0"><b style="color:var(--red)">The tell:</b> urgency, vague answers about where money goes, and requests for cash, gift cards or wire transfers.</p></div>
<div class="keep" style="margin-bottom:9px"><h3 style="margin-top:0">Marketplace and resale scams</h3><p style="margin-bottom:3px">Hard-to-find toys, game consoles and event tickets sold by strangers who want payment before you see the item, often through a payment app with no buyer protection.</p><p class="small" style="margin:0"><b style="color:var(--red)">The tell:</b> a seller who won't meet, won't use the platform's checkout or wants a deposit.</p></div>
<div class="keep" style="margin-bottom:9px"><h3 style="margin-top:0">Account and refund alerts</h3><p style="margin-bottom:3px">A message claims there's a problem with your order or that you're owed a refund, then asks you to call a number, log in through a link or let "support" access your screen.</p><p class="small" style="margin:0"><b style="color:var(--red)">The tell:</b> any request for passwords, codes, screen sharing or remote access.</p></div>
</div>
<div class="straight" style="margin-top:4px"><span class="t">If it happens to you</span><p>Stop paying and stop replying. Contact your bank or card company right away using the number on the back of your card. Change any password you shared. Report it to the FTC at <b>ReportFraud.ftc.gov</b>. Then be on guard for "recovery" offers: people who've lost money are often targeted again by someone promising to get it back for a fee.</p></div>''', 'has-band')

SAFE = ['Type the store\'s address yourself or use its official app, instead of clicking ads or links in messages',
        'Look up an unfamiliar store\'s name plus "scam," "complaints" or "reviews" before buying',
        'Make sure the store lists a real phone number, address and return policy',
        'Pay with a credit card (paid in full) for the strongest dispute rights',
        'Never pay a seller by gift card, wire transfer, payment app or cryptocurrency',
        'Use a strong, unique password and turn on two-step verification for shopping and email accounts',
        'Avoid entering card details on public Wi-Fi; use your phone\'s data instead',
        'Turn on purchase alerts from your bank and card so you see every charge as it happens',
        'Save order confirmations, receipts and screenshots of the listing until the item arrives and works',
        'Track packages only in the store\'s or carrier\'s own app or website',
        'Ship valuable items to a place where someone will be home, or use a pickup locker',
        'Check every December and January statement line by line']
page('ch8', head('Chapter 9', 'Online shopping safety', 'Most fraud can be avoided with a handful of habits. Set them up once, before the busiest week.') + f'''
<p>The safest online shopper isn't the most tech-savvy one. It's the one who slows down. Scams work by creating urgency: a countdown timer, a "last one in stock," a message that says your package is stuck. When you feel rushed, that's the signal to pause and check.</p>
<h4>The safe-shopping checklist</h4>
<ul class="check cols2" style="column-gap:.3in">{''.join(f'<li>{s}</li>' for s in SAFE)}</ul>
<div class="grid3" style="margin-top:10px">
<div class="card"><span class="t">1 · Pause</span><p>Wait before you click a link, pay a stranger or share a code. Real deals and real problems survive an hour.</p></div>
<div class="card"><span class="t">2 · Verify</span><p>Contact the store, bank or carrier yourself, through an address or number you looked up, never one in the message.</p></div>
<div class="card"><span class="t">3 · Protect</span><p>Pay in a way you can dispute. Keep records until the item arrives, works and the return window closes.</p></div></div>
<div class="callout" style="margin-top:12px"><span class="t">If an order never shows up</span><p>Contact the seller first and keep a written record. If that fails, dispute the charge with your card company promptly; billing-error disputes generally must be made in writing within 60 days of the statement. If you think it was a scam, also report it at ReportFraud.ftc.gov.</p></div>''')

# ================================================================= PART IV
page('ch9', band('IV', 'Travel, Hosting &amp; January', 'The parts of the season that never make it into the gift budget, and the month that decides whether the plan worked.') +
     head('Chapter 10', 'Travel and hosting on a budget') + '''
<div class="cols2">
<h3>Getting there</h3>
<p><b>Price the whole trip, not the ticket.</b> Fares are only the start: bags, seat fees, parking or rides to the airport, pet care, meals on the road and a gift for your host all belong in the travel bucket.</p>
<p><b>Be flexible where you can.</b> Traveling a day or two away from the busiest dates, or flying early in the morning, can cost less and is often less stressful. Set price alerts rather than refreshing a booking site.</p>
<p><b>Compare driving honestly.</b> Gas, tolls and a hotel night add up, but for a family of four, driving is often cheaper than four plane tickets. Write both totals down before you choose.</p>
<p><b>Read the rules on cheap fares.</b> Basic fares may not allow changes, seat selection or a carry-on bag. A low price with three add-ons can cost more than a standard fare.</p>
<p><b>Skip the travel splurge to "make it worth it."</b> A trip home is already the point. The souvenir and the airport upgrade are where travel budgets quietly break.</p>
<h3>Hosting</h3>
<p><b>Plan the menu around the budget.</b> Decide the food bucket first, then the menu. One centerpiece dish and simple, seasonal sides go further than six ambitious recipes.</p>
<p><b>Make it a potluck.</b> Assign dishes by category so you don't end up with four desserts. Most guests want to contribute; letting them is generous, not cheap.</p>
<p><b>Shop your pantry first.</b> Check what you already have, then shop from a list. Store brands for staples, and buy the one ingredient that matters most at good quality.</p>
<p><b>Plan for leftovers.</b> Containers for guests to take food home mean less waste and fewer meals to buy the following week.</p>
<p><b>Decorate from what you have.</b> Candles, greenery from outside, family photos and lights you already own make a room feel like the holidays. Buy new decorations after the holiday, on clearance, with next year's fund.</p>
</div>
<div class="callout keep"><span class="t">The guest's budget matters too</span><p>If you're attending rather than hosting, put the host gift, your dish, a new outfit and transport to each party on your list. A busy December can hold five or six of these, and they add up faster than any one gift.</p></div>''', 'has-band')

page('ch10', head('Chapter 11', 'Returns, receipts and price adjustments', 'The season doesn\'t end on the 25th. A little organization now can bring real money back in January.') + '''
<div class="cols2">
<h3>Keep every receipt in one place</h3>
<p>Make one folder, paper or digital, for the season. Save receipts, order confirmations and gift receipts there, along with a note of the payment method. If you shop mostly online, set up an email folder or label and file each order the moment it arrives. You can't return, dispute or adjust what you can't prove you bought.</p>
<h3>Know the return window before you buy</h3>
<p>Many large retailers extend return windows for holiday purchases, so items bought in November or December can often be returned into January. Not all do, and policies vary widely: some items, such as electronics, opened media or clearance goods, may have shorter windows, restocking fees or no returns at all. Read the policy at checkout, and write the last return date on the receipt.</p>
<h3>Price adjustments</h3>
<p>Some stores will refund the difference if an item you bought goes on sale within a set period. Many others have dropped this policy or limit it to their own sales, not competitors'. Some card issuers used to offer "price protection" as a benefit and many have discontinued it. The only way to know is to check the current policy of the specific store or card. If a store won't adjust and the item is unopened, returning it and buying it again at the lower price is sometimes allowed.</p>
<h3>Gift receipts</h3>
<p>Include a gift receipt with anything that might not fit or might be a duplicate. It lets the recipient exchange the item for store credit without seeing the price, and it saves you a January trip.</p>
<h3>Returning things you don't need</h3>
<p>If you bought extras "just in case," return them within the window and record the refund on Worksheet C. Watch for the refund to appear on your account; refunds to a card can take a statement cycle or more, and if you carry a balance, interest may run in the meantime.</p>
<h3>Beware the return scam</h3>
<p>Fake "refund" emails and calls spike after the holidays. A real refund never requires you to pay a fee, buy a gift card, give a login code or let anyone access your computer.</p>
</div>
<div class="callout keep"><span class="t">A simple January return checklist</span><p>Gather the receipt folder → list items to return and their last return dates → return the earliest deadlines first → confirm each refund on your statement → move any refund straight to your card balance or next year's fund, not back into spending.</p></div>''')

page('ch11', head('Chapter 12', 'The January clean-up plan', 'The first two weeks of January decide whether this season becomes a lesson or a balance. Here is the plan, one step at a time.') + '''
<div class="pr"><div class="n">1</div><div><h3>Gather the numbers</h3><p>Pull together every card statement, BNPL schedule and the tracker (Worksheet C). Total what the season actually cost and compare it with your holiday number. No judgment, just facts.</p></div></div>
<div class="pr"><div class="n">2</div><div><h3>Stop the leaks</h3><p>Pause new card spending until you have a plan. Cancel any free trials or subscriptions that started over the holidays before they renew. Finish your returns (Chapter 11).</p></div></div>
<div class="pr"><div class="n">3</div><div><h3>List what's owed</h3><p>On Worksheet E, list every balance with its APR, minimum payment and due date, including each BNPL plan. Set up autopay for at least the minimum on every account so you never miss one; a missed payment can bring late fees and, on many cards, a higher penalty rate.</p></div></div>
<div class="pr"><div class="n">4</div><div><h3>Choose a payoff order</h3><p>The <b>avalanche</b> method pays extra toward the highest interest rate first and usually costs the least. The <b>snowball</b> method pays the smallest balance first, which clears whole debts sooner and can help motivation. Both work if you stick with them. Pay every minimum, then put every extra dollar on one target.</p></div></div>
<div class="pr"><div class="n">5</div><div><h3>Ask for help if you need it</h3><p>It's reasonable to call your card issuer and ask whether a lower rate or a hardship plan is available. If the debt feels unmanageable, a nonprofit credit counseling agency can review your options; the CFPB's website explains how to choose one. Be wary of any company that charges large fees upfront or promises to make debt disappear.</p></div></div>
<div class="pr"><div class="n">6</div><div><h3>Start next year's fund</h3><p>Open or rename the sinking fund (Chapter 4) and schedule the first transfer, even if it's small, even while you're paying down a balance. Breaking the cycle means next December is paid for in advance.</p></div></div>
<div class="callout"><span class="t">The honest review</span><p>Answer three questions on Worksheet E: What did I spend that I'm glad I did? What would I happily skip next year? What one change would make next season easier? Your answers are next year's plan.</p></div>''')

TL = [('Early December', 'Set your holiday number (Worksheet A). Write the gift list with limits (Worksheet B). Turn on purchase alerts. Talk to family about name draws or spending caps.'),
      ('Mid-December', 'Shop from the list. Log every purchase the same day (Worksheet C). Book or finalize travel. Order online items early enough to avoid rush shipping fees.'),
      ('The week of', 'Keep the buffer for real surprises. Watch for delivery-text and charity scams. Plan leftovers. Enjoy it: the planning was so you could.'),
      ('Late December', 'File receipts. Note return deadlines. Check card and bank activity for anything unfamiliar.'),
      ('First half of January', 'Run the clean-up plan (Chapter 12). Make returns. Pay the statement in full if you can; otherwise set a payoff order.'),
      ('By January 31', 'Set up next year\'s sinking fund and schedule the transfer. Write down what you learned while you remember it.')]
page('ch12', head('Chapter 13', 'Your season at a glance', 'Everything in this book on one page. Tear it out, photograph it, or stick it on the fridge.') +
     '<table class="data"><tr><th style="width:24%">When</th><th>What to do</th></tr>' + ''.join(f'<tr><td>{a}</td><td>{b}</td></tr>' for a, b in TL) + '</table>' + f'''
<div class="map" style="margin-top:18px">
<div><span class="s">Step 1</span><h3>Decide</h3><p>One holiday number, from money you have. A buffer held back.</p></div>
<div><span class="s">Step 2</span><h3>Divide</h3><p>Four buckets, then a limit on every name and event.</p></div>
<div><span class="s">Step 3</span><h3>Pay safely</h3><p>Cash, debit or a card paid in full. No stacked plans, no strangers paid by gift card.</p></div>
<div><span class="s">Step 4</span><h3>Reset</h3><p>Clean up in January and start next year's fund.</p></div></div>
<div class="grid2">
<div class="callout" style="margin:0"><span class="t">Three numbers to know</span><p>Your <b>holiday number</b>. Your <b>card's APR</b>, from your statement (recent averages: {APR_ALL:.2f}% to {APR_INT:.2f}%). The <b>date</b> your statement balance is due.</p></div>
<div class="callout" style="margin:0"><span class="t">Three things to never do</span><p>Count available credit as money you have. Pay a seller with gift cards or a wire. Share a login code with anyone who contacts you.</p></div></div>''')

# ================================================================= WORKSHEETS
def ws(letter, title, intro):
    return f'<div class="kick">Worksheet {letter}</div><h2>{title}</h2><p class="ws-intro">{intro}</p>'


def rows(labels, cols):
    return ''.join(f'<tr><td class="lab">{l}</td>' + '<td></td>' * cols + '</tr>' for l in labels)


BUD = [('Gifts', ['Family', 'Friends', 'Work, teachers, helpers', 'Gift wrap, cards, shipping']),
       ('Food &amp; hosting', ['Holiday meals and groceries', 'Dishes for parties', 'Host gifts, drinks, treats']),
       ('Travel', ['Fares, gas, tolls', 'Lodging, parking, pet care', 'Meals on the road']),
       ('Extras', ['Decorations', 'Clothes for events', 'Tips and thank-yous', 'Charitable giving'])]
bud = ''
for sec, items in BUD:
    bud += f'<tr><th colspan="4" style="background:var(--navy2)">{sec}</th></tr>' + ''.join(f'<tr><td class="lab">{i}</td><td></td><td></td><td></td></tr>' for i in items)
page('ws1', ws('A', 'Holiday budget', 'Fill in the top table first: this is your holiday number. Then give every line below a planned amount that fits inside it. Fill in actual amounts after the season.') + f'''
<table class="ruled"><tr><th style="width:52%">My holiday number</th><th>Amount</th></tr>
<tr><td class="lab">Holiday savings already set aside</td><td></td></tr><tr><td class="lab">Spare from December budget, after all bills</td><td></td></tr>
<tr><td class="lab">Confirmed one-time money</td><td></td></tr><tr><td class="lab">Minus 10% buffer</td><td></td></tr>
<tr class="tot"><td>Holiday number (not including credit or emergency fund)</td><td></td></tr></table>
<table class="ruled tight" style="margin-top:12px"><tr><th style="width:40%">Bucket and line</th><th>Planned</th><th>Actual</th><th>Difference</th></tr>{bud}
<tr class="tot"><td>Total (must not exceed the holiday number)</td><td></td><td></td><td></td></tr></table>''')

page('ws2', ws('B', 'Gift list and limits', 'Every name gets a limit before it gets an idea. Limits include tax and shipping. Check the last box when the gift is wrapped and ready.') +
     '<table class="ruled"><tr><th style="width:24%">Name</th><th style="width:12%">Limit</th><th>Idea</th><th style="width:13%">Actual</th><th style="width:15%">Return by</th><th style="width:.5in;text-align:center">Done</th></tr>' +
     ''.join('<tr><td></td><td></td><td></td><td></td><td></td><td class="box"></td></tr>' for _ in range(20)) +
     '<tr class="tot"><td>Totals</td><td></td><td></td><td></td><td></td><td></td></tr></table>' +
     '<p class="small" style="margin-top:8px">Total of all limits must fit inside your gift bucket on Worksheet A. Need more rows? Use a group gift or a name draw before you add a page.</p>')

page('ws3', ws('C', 'Holiday spending tracker', 'Write down every holiday purchase the same day you make it, including BNPL plans and their due dates. Keep a running total so you always know what\'s left.') +
     '<table class="ruled"><tr><th style="width:11%">Date</th><th>What / for whom</th><th style="width:15%">Bucket</th><th style="width:13%">Paid with</th><th style="width:11%">Amount</th><th style="width:15%">Left in number</th></tr>' +
     ''.join('<tr>' + '<td></td>' * 6 + '</tr>' for _ in range(17)) + '</table>' + '''
<h4 style="margin-top:12px">Payment plans and card due dates</h4>
<table class="ruled"><tr><th style="width:28%">Card or BNPL plan</th><th>Amount due</th><th>Due date</th><th>Due date</th><th>Due date</th><th style="width:.5in;text-align:center">Paid</th></tr>''' +
     ''.join('<tr><td></td><td></td><td></td><td></td><td></td><td class="box"></td></tr>' for _ in range(3)) + '</table>')

page('ws4', ws('D', 'Sinking fund planner', 'Plan the predictable "surprises" for the year ahead. Divide each goal by the number of paychecks or months until it is due, then automate the transfer.') +
     '<table class="ruled"><tr><th style="width:26%">Fund</th><th>Goal</th><th>Due by</th><th>Months or paychecks</th><th>Per transfer</th><th>Account</th></tr>' +
     '<tr><td class="lab">Next holiday season</td><td></td><td></td><td></td><td></td><td></td></tr>' +
     ''.join('<tr><td class="lab"></td><td></td><td></td><td></td><td></td><td></td></tr>' for _ in range(5)) +
     '<tr class="tot"><td>Total per transfer</td><td></td><td></td><td></td><td></td><td></td></tr></table>' +
     '<h4 style="margin-top:16px">Holiday fund progress (shade one box per deposit)</h4>' +
     '<table class="trk"><tr><th class="h">Month</th>' + ''.join(f'<th>{m}</th>' for m in ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov']) + '</tr>' +
     ''.join(f'<tr><td class="h">{x}</td>' + '<td></td>' * 11 + '</tr>' for x in ['Planned deposit', 'Actual deposit', 'Running total']) + '</table>' + '''
<table class="ruled" style="margin-top:16px"><tr><th>Where will each fund live, and how will I keep from spending it on something else?</th></tr><tr><td style="height:1.05in"></td></tr></table>''')

page('ws5', ws('E', 'January clean-up', 'Work through this in the first two weeks of January. List every balance, choose a payoff order, and write down what you learned while it\'s fresh.') +
     '<table class="ruled"><tr><th style="width:24%">Card, loan or BNPL plan</th><th>Balance</th><th>APR</th><th>Minimum</th><th>Due date</th><th>Autopay on?</th><th>Order</th></tr>' +
     ''.join('<tr>' + '<td></td>' * 7 + '</tr>' for _ in range(7)) +
     '<tr class="tot"><td>Totals</td><td></td><td></td><td></td><td></td><td></td><td></td></tr></table>' + '''
<table class="ruled" style="margin-top:12px"><tr><th style="width:52%">The season in numbers</th><th>Amount</th></tr>
<tr><td class="lab">My holiday number (Worksheet A)</td><td></td></tr><tr><td class="lab">What I actually spent</td><td></td></tr>
<tr><td class="lab">Refunds still coming</td><td></td></tr><tr class="tot"><td>Over / under</td><td></td></tr></table>
<table class="ruled" style="margin-top:12px"><tr><th>What I'm glad I spent on</th></tr><tr><td style="height:.55in"></td></tr>
<tr><th>What I'd happily skip next year</th></tr><tr><td style="height:.55in"></td></tr>
<tr><th>One change that would make next season easier</th></tr><tr><td style="height:.55in"></td></tr></table>''')

# ================================================================= SOURCES
SRC = [('Federal Reserve Board', 'Consumer Credit – G.19, release of November 6, 2026: average credit card interest rates, Q3 2026 (preliminary): 21.19% for all accounts and 22.36% for accounts assessed interest.', 'federalreserve.gov/releases/g19'),
       ('Consumer Financial Protection Bureau', '"Consumer Use of Buy Now, Pay Later and Other Unsecured Debt," January 2025 (based on 2022 data from six lenders): share of borrowers with more than one loan at a time and using more than one lender.', 'consumerfinance.gov'),
       ('Consumer Financial Protection Bureau', 'Buy Now, Pay Later (BNPL) products, compliance resources: withdrawal of the 2024 BNPL interpretive rule on May 12, 2025.', 'consumerfinance.gov/compliance'),
       ('Consumer Financial Protection Bureau', '"How to fix mistakes in your credit bill" and Ask CFPB: written billing-error disputes within 60 days; choosing a credit counselor.', 'consumerfinance.gov/ask-cfpb'),
       ('Federal Trade Commission', '"How to avoid an online shopping scam this holiday season" (November 2025); "Using credit cards and disputing charges"; online shopping tips: pay by credit card, never by gift card, wire, payment app or cryptocurrency.', 'consumer.ftc.gov'),
       ('Federal Trade Commission', '2025 Consumer Sentinel fraud data, reported in 2026: a record $15.9 billion in reported fraud losses in 2025.', 'ftc.gov'),
       ('US Department of the Treasury', '2026 Seasonal Scam Advisory: shopping, charity and gift card scams; contacting your bank promptly.', 'home.treasury.gov')]
page('sources', head('Sources', 'Where the facts come from', f'Facts checked {CHECKED}. Figures change; check the current figure before relying on any of them.') +
     '<table class="data"><tr><th style="width:26%">Source</th><th>What it supports</th><th style="width:24%">Where to find it</th></tr>' +
     ''.join(f'<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>' for a, b, c in SRC) + '</table>' + '''
<h3 style="margin-top:16px">Notes on the numbers</h3>
<ul><li>The most recent quarter's G.19 figures are preliminary and may be revised.</li>
<li>All tables marked "Hypothetical illustration" are calculations made for this book. They are not predictions, quotes or offers, and real card interest is calculated daily.</li>
<li>Store return windows, price-adjustment policies, card benefits and BNPL terms differ by company and change often. Always read the current terms for the store, card or lender in front of you.</li>
<li>Rules on BNPL protections are still developing at the federal and state level. Check the CFPB's website for the current status.</li></ul>
<div class="callout" style="margin-top:14px"><span class="t">Where to report fraud</span><p>Federal Trade Commission: <b>ReportFraud.ftc.gov</b>. Internet crime: the FBI's Internet Crime Complaint Center, <b>ic3.gov</b>. Problems with a bank, card or lender: the CFPB at <b>consumerfinance.gov/complaint</b>.</p></div>''')

# ================================================================= CLOSING
page('close', head('A closing note', 'Generous and debt-free can be the same person') + '''
<p class="lead">If you remember one thing from this book, let it be this: the holidays don't have to be paid for twice, once in December and again all year in interest.</p>
<p>Decide your number before you shop. Count only money you have. Put a limit on every name. Pay in a way that protects you, and never let a checkout button convince you that four small payments aren't a debt. Slow down when anyone rushes you. In January, clean up, learn, and start next year's fund.</p>
<p>None of this makes the season less generous. It makes it lighter. The gift the people you love will feel most is a calmer version of you, in December and in January.</p>
<div class="callout" style="margin-top:14px"><span class="t">Three steps for this week</span><ol style="margin:4px 0 0"><li>Fill in the top of Worksheet A and write your holiday number somewhere you'll see it.</li><li>Write the gift list with a limit next to every name before you buy anything else.</li><li>Turn on purchase alerts for every card and bank account you use.</li></ol></div>
<div class="quote">"Decide what the season costs before the season decides for you."<span>Darius Cole</span></div>
<p class="small" style="text-align:center;margin-top:18px">Next week in the Weekly Money Series: a new topic, the same plain talk.</p>
<div class="legal"><b>Important information.</b> This book provides general education only. It is not financial, investment, legal or tax advice, and it does not recommend any specific card, lender, store, app or product. No income, savings or result is promised or implied. All numerical examples are hypothetical illustrations, not predictions or offers. Interest rates, fees, store policies and consumer-protection rules change and differ by company and state; facts were checked on December 3, 2026, so check current figures and terms and consult qualified professionals about your situation.<br><br>
Darius Cole is an AI-generated digital creator; he and his story are fictional. © 2026 App Planet USA. All rights reserved. For personal use only; please do not copy, share or resell this book.</div>''')


# ================================================================= ASSEMBLE
def smart(html):
    parts = re.split(r'(<[^>]+>|\{\{[^}]+\}\})', html)
    out, prev = [], ''
    for seg in parts:
        if seg.startswith('<') or seg.startswith('{{'):
            out.append(seg)
            prev = seg
            continue
        s = seg
        if s and prev.startswith('</') and s[0] in '\'"':      # quote right after a closing tag closes
            s = ('’' if s[0] == "'" else '”') + s[1:]
        s = re.sub(r"(\w)'(\w)", r'\1’\2', s)
        s = re.sub(r"(^|[\s(\[—])'", r'\1‘', s)
        s = s.replace("'", '’')
        s = re.sub(r'(^|[\s(\[—/])"', r'\1“', s)
        s = s.replace('"', '”')
        out.append(s)
    return ''.join(out)


ids = [p[0] for p in PAGES]
body = ''
for n, (pid, cls, html) in enumerate(PAGES, 1):
    folio = '' if pid == 'cover' else f'<div class="folio"><span>{LABEL}</span><span>{BOOK} · <b>{n}</b></span></div>'
    body += f'<section class="page {cls}" id="{pid}">{smart(html)}{folio}</section>'
body = re.sub(r'\{\{pg:(\w+)\}\}', lambda m: str(ids.index(m.group(1)) + 1), body)
open(os.path.join(D, 'plan.html'), 'w').write(
    f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{BOOK}</title><meta name="author" content="Darius Cole"><style>{css}</style></head><body>{body}</body></html>')
print('pages', len(PAGES))
