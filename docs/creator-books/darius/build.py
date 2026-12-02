#!/usr/bin/env python3
"""Darius Cole: The Mechanics of Old Money & the New Money System -> plan.html (render with render.cjs)."""
import os, re

D = os.path.dirname(os.path.abspath(__file__))
css = open(os.path.join(D, 'style.css')).read()
BOOK = 'The Mechanics of Old Money &amp; the New Money System'

PAGES = []          # list of (id, html)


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


def money(x):
    return f'${x:,.0f}'


# ---------------------------------------------------------------- hypothetical numbers (computed, not invented)
def fv_monthly(pmt, annual, years):
    r, n = annual / 12, years * 12
    return pmt * ((1 + r) ** n - 1) / r


def payoff(balance, apr, pay):
    months = interest = 0
    while balance > 0:
        i = balance * apr / 12
        interest += i
        balance += i - pay
        months += 1
    return months, interest


# ================================================================= COVER
page('cover', '''<img src="cover.jpg" alt=""><div class="topshade"></div><div class="botshade"></div><div class="frame"></div>
<div class="cv"><div class="kick">Darius Cole presents</div><div class="orn"></div>
<h1>The Mechanics of <em>Old Money</em><span class="amp">&amp;</span>the New Money System</h1>
<p class="sub">How lasting wealth has always worked, and what digital currency changes</p></div>
<div class="aifoot">Darius Cole is an AI-generated digital creator. Educational only, not financial advice.</div>''', 'cover')

# ================================================================= WELCOME
page('welcome', head('A note before we begin', 'Wealth is a system, not a moment') + '''
<p class="lead">I'm Darius Cole. I talk about money the way I wish someone had talked to me: plainly, without a sales pitch, and with respect for how hard most people work for what they have.</p>
<p>This book starts from a simple observation. Families who keep wealth across generations rarely do it with one brilliant trade. They do it with a handful of habits: spend less than you earn, turn earnings into ownership, protect what you have before you chase more, think in decades, and teach the people who come after you. Repeated for long enough, those habits compound into something that outlives the person who started them.</p>
<p>The habits are old. The money system they now operate in is not. Within living memory the US dollar was still tied to gold. Today it is managed by a central bank, its value shaped by interest rates and inflation, and a new layer of digital currencies has grown up beside it. Some of what that new layer offers is genuinely useful. Some of it is speculation, and some of it is outright fraud. Telling them apart starts with understanding how money works in the first place.</p>
<h3>What you'll find inside</h3>
<p><b>Part I</b> takes apart the mechanics behind "old money": what it actually is and the principles that keep it intact. <b>Part II</b> explains how today's money came to be, from barter to the end of the gold standard, and why cash quietly loses value over time. <b>Part III</b> covers digital currency: what it is, how it is held, where the real risks are and how the common scams work. <b>Part IV</b> pulls it together into a simple framework, the Money Map, and a checklist for spotting fraud. The <b>worksheets</b> turn all of it into something you can write down.</p>
<h3>How to use this book</h3>
<ul><li>Read it straight through once. Each part builds on the one before it.</li>
<li>Then work through the worksheets, one per sitting, in pencil. Honest numbers matter more than neat ones.</li>
<li>Revisit your net worth snapshot and Money Map once or twice a year. Progress in wealth is measured in years, not weeks.</li></ul>
<p class="sig">Let's begin. <span>Darius</span></p>
<div class="straight"><span class="t">Straight talk</span>
<p><b>This is education, not advice.</b> I won't tell you what to buy, and nothing in these pages promises you any income or return. Every example with numbers in it is a hypothetical illustration and is labeled that way. Digital currencies in particular are volatile, and you can lose everything you put into them. For decisions about your own situation, talk to a licensed professional; there is a list of questions to bring at the back of the book.</p>
<p>And for the record: I'm an AI-generated digital creator, a fictional character. The ideas here should stand or fall on their own merits, so test them against your own judgment.</p></div>''')

# ================================================================= CONTENTS (page numbers filled in at the end)
TOC = [
    (None, [('', 'A note before we begin', 'welcome')]),
    ('Part I · Old Money Mechanics', [('1', 'What "old money" really means', 'ch1'), ('2', 'Seven principles that keep wealth intact', 'ch2')]),
    ('Part II · How Money Works', [('3', 'From barter to gold', 'ch3'), ('4', 'Bretton Woods, 1971 and the money we use now', 'ch4'),
                                   ('5', 'Inflation: the quiet tax on cash', 'ch5'), ('6', 'Compound growth, in both directions', 'ch6')]),
    ('Part III · The New Money System', [('7', 'What digital currency is', 'ch7'), ('8', 'Stablecoins and central bank digital currencies', 'ch8'),
                                         ('9', 'Wallets, keys, exchanges and custody', 'ch9'), ('10', 'Volatility and taxes', 'ch10'),
                                         ('11', 'How the common scams work', 'ch11')]),
    ('Part IV · Putting It Together', [('12', 'Old principles, new tools: the Money Map', 'ch12'), ('13', 'The red-flag checklist', 'ch13')]),
    ('Worksheets', [('A', 'Net worth snapshot', 'ws1'), ('B', 'Own vs. owe', 'ws2'), ('C', 'Monthly Money Map', 'ws3'), ('D', 'Family money values', 'ws4'),
                    ('E', 'Digital currency safety checklist', 'ws5'), ('F', '30-day money habits tracker', 'ws6'),
                    ('G', 'Questions to ask a licensed professional', 'ws7')]),
    (None, [('', 'A closing note', 'close')]),
]
toc_html = ''
for part, rows in TOC:
    if part:
        toc_html += f'<div class="part">{part}</div>'
    for n, t, pid in rows:
        toc_html += f'<div class="row"><span class="lbl"><i>{n}</i>{t}</span><span class="dots"></span><span class="pg">{{{{pg:{pid}}}}}</span></div>'
page('contents', head('Contents', 'What\'s in this book') + f'<div class="toc">{toc_html}</div>')

# ================================================================= PART I
page('ch1', band('I', 'Old Money Mechanics', 'Strip away the style and what remains is a financial structure. The structure is what\'s worth studying.') +
     head('Chapter 1', 'What "old money" really means') + '''
<div class="cols2">
<p>"Old money" usually describes a look: understated clothes, an old house, a certain reserve. The look is the least important part. Underneath it is a structure, and the structure is what lasts. A working definition: <b>old money is wealth that has survived at least two or three generations, held mainly as ownership rather than earned as income.</b></p>
<h3>Income versus ownership</h3>
<p>Income is what you are paid for your time. It is how nearly everyone starts, but it stops when you stop. Ownership is a claim on something that produces value whether or not you are working that day: a business, farmland or rental property, shares in many companies, a building.</p>
<p>A surgeon who spends everything she earns has a large income and very little wealth. A family whose holdings produce more than the family spends has wealth that can outlive any one of its members. Income builds wealth only when part of it is converted, steadily, into ownership.</p>
<h3>The three-generation problem</h3>
<p>Many cultures have a proverb about how fortunes fade. In English it is "shirtsleeves to shirtsleeves in three generations"; a Chinese saying holds that wealth does not last beyond three generations. The pattern they describe is familiar. The first generation builds, the second maintains, the third spends.</p>
<p>The proverbs persist because the forces behind them are real. A fortune divided among heirs gets smaller with each division. Spending rises to meet whatever comes in. Children inherit money without the habits that made it. Taxes, lawsuits and bad decisions take their share. Old money, in other words, is not the absence of these forces. It is what a family looks like when it has deliberately organized itself against them.</p>
<h3>Patterns from history</h3>
<p><b>Family enterprises.</b> Some of the oldest continuously operating businesses in the world are family-owned: inns, breweries, vineyards and trading houses that have passed through many generations. The business, not a pile of cash, was the inheritance.</p>
<p><b>Land.</b> For most of recorded history, land was the main store of wealth. It produced food and rent, could not easily be carried off, and could be handed down. Some aristocratic systems kept estates whole by passing them to a single heir, which preserved the land at real cost to younger siblings.</p>
<p><b>Diversified ownership.</b> As economies industrialized, durable fortunes spread across land, businesses, government bonds and company shares, so that no single failure could end them. Some nineteenth-century banking families placed relatives in different European capitals, spreading both opportunity and risk.</p>
<p><b>Governance.</b> The families that lasted tended to write things down: trusts, family charters, regular meetings, rules for who decides what. They treated the family's wealth as an institution with a purpose, not a pot to be drawn from.</p>
</div>
<div class="callout"><span class="t">The takeaway</span><p>Wealth that lasts is <b>owned, protected and governed</b>. You can borrow all three ideas without a family estate.</p></div>''', 'has-band')

PR = [
    ('Live below your means, permanently',
     'The gap between what comes in and what goes out is the raw material of all wealth. Without it, nothing else in this book is possible. The difficulty is that spending tends to rise with income, so the gap stays at zero no matter how much someone earns. Households that build lasting wealth are not necessarily frugal about everything. They tend to spend generously on a few things that last, such as education, good maintenance and quality, and very little on things that exist mainly to be seen.',
     'Decide the gap first. Move a fixed amount to savings automatically on payday, then spend what remains.'),
    ('Think in decades',
     'A family that plans in generations makes different decisions from one that plans in quarters. It can hold through a bad year because it never needs to sell in a panic. It favors things that compound slowly over things that might pay quickly. A short horizon, by contrast, turns people into forced sellers: they buy when prices are exciting and sell when they are frightening, which is the reverse of what builds wealth.',
     'Before any significant money decision, ask: "How will this look in ten years?"'),
    ('Own assets, not only a paycheck',
     'An asset, in the sense that matters here, is something that tends to put money in your pocket or grow in value over time; a liability takes money out. A car is useful and often necessary, but it usually loses value every year, so it is not an asset in the wealth-building sense. For most people, ownership begins modestly: a retirement account holding diversified investments, equity in a home, a small business, or skills that raise their earning power.',
     'Each year, aim to own a larger share of your net worth in things that produce or grow.'),
    ('Avoid high-interest debt',
     'Debt is a tool, not a sin. Wealthy families have long used moderate, low-cost borrowing to acquire productive assets, such as a mortgage on a property or a loan to expand a business. The danger is expensive debt used for consumption. In recent years, credit card interest rates in the United States have commonly run above 20 percent a year. Every dollar of such a balance you pay down stops costing you that rate, a certain benefit that very few investments can promise.',
     'List every debt with its interest rate (Worksheet B). The highest rate is usually the first to attack.'),
]
PR2 = [
    ('Protect before you grow',
     'Order matters. A family that grows its investments without protecting its base can lose years of progress to one illness, accident or lawsuit. Protection has three layers.',
     None),
    ('Teach the next generation',
     'Money can be transferred in an afternoon; the habits that preserve it cannot. Families that keep wealth tend to treat financial education as part of upbringing rather than a talk delivered at twenty-one. They discuss money openly at an age-appropriate level, let children manage small amounts and make small, survivable mistakes, explain the reasoning behind decisions, and hand over responsibility gradually.',
     'Use Worksheet D to write down your family\'s money values, then talk about them out loud.'),
    ('Choose discretion over display',
     'Money spent on visible status is money moved from your ownership into someone else\'s. Display also carries a security cost: people who advertise wealth attract salespeople, scammers and requests. This matters more online than ever. Posting account balances or digital currency holdings tells strangers exactly whom to target. The old-money instinct, quiet confidence and no need to prove anything, is also simply good security.',
     'Keep your numbers private. Share them with your partner, your adviser and your heirs, not your followers.'),
]


def pr_html(i, t, body, do):
    d = f'<p class="do"><b>In practice:</b> {do}</p>' if do else ''
    return f'<div class="pr"><div class="n">{i}</div><div><h3>{t}</h3><p>{body}</p>{d}</div></div>'


page('ch2', head('Chapter 2', 'Seven principles that keep wealth intact', 'None of these is a secret. What separates families who keep wealth from those who lose it is consistency: applying all seven, for decades, in good years and bad.') +
     ''.join(pr_html(i + 1, *p) for i, p in enumerate(PR)))

protect = '''<div class="grid3" style="margin:6px 0 6px">
<div class="card"><span class="t">1 · Emergency fund</span><p>Cash set aside for job loss or surprise bills, so a crisis does not become debt. A common guideline is three to six months of essential expenses, kept in an insured, easily reachable account.</p></div>
<div class="card"><span class="t">2 · Insurance</span><p>Transfer the risks you could not absorb: health, auto and home or renters coverage, disability coverage for your income, and term life insurance if others depend on what you earn.</p></div>
<div class="card"><span class="t">3 · Estate basics</span><p>A <b>will</b> says who receives what and names guardians for minor children. <b>Powers of attorney</b> let someone you trust act if you cannot. A <b>trust</b> holds assets under written rules a trustee must follow.</p></div></div>
<p class="small" style="margin-bottom:10px">Without a will, state law decides who inherits. Beneficiary designations on retirement accounts and insurance policies often override a will, so keep them current. Estate law varies by state; an estate attorney can explain which documents fit your situation.</p>'''
page('ch2b', '<div class="kick">Chapter 2, continued</div>' +
     f'<div class="pr"><div class="n">5</div><div><h3>{PR2[0][0]}</h3><p>{PR2[0][1]}</p></div></div>' + protect +
     ''.join(pr_html(i + 6, *p) for i, p in enumerate(PR2[1:])) + '''
<h4 style="margin-top:14px">Where do you stand today?</h4>
<table class="ruled selfck"><tr><th>Principle</th><th style="width:.95in;text-align:center">Strong</th><th style="width:1.15in;text-align:center">Working on it</th><th style="width:.95in;text-align:center">Not yet</th></tr>''' + ''.join(f'<tr><td>{i}. {t}</td><td class="box"></td><td class="box"></td><td class="box"></td></tr>' for i, t in enumerate(['Live below your means', 'Think in decades', 'Own assets, not only a paycheck', 'Avoid high-interest debt', 'Protect before you grow', 'Teach the next generation', 'Discretion over display'], 1)) + '</table>')

# ================================================================= PART II
page('ch3', band('II', 'How Money Works', 'To understand what digital currency changes, you first need to understand the system it is responding to.') +
     head('Chapter 3', 'From barter to gold') + '''
<div class="cols2">
<p>Economists describe money by three jobs it does. It is a <b>medium of exchange</b> (people accept it in trade), a <b>unit of account</b> (prices are quoted in it) and a <b>store of value</b> (it can be saved and spent later). Every form of money in history has done these jobs more or less well, and its weaknesses have usually shown up in the third.</p>
<h3>Barter and its limits</h3>
<p>Pure barter requires what economists call a "double coincidence of wants": the person with the shoes you need must also want the grain you have. That friction is the classic explanation for why money emerged. Historians and anthropologists add a useful correction: many early communities ran largely on credit and shared obligations, keeping track of who owed what, long before coins appeared. Money as a <em>record of debt</em> is at least as old as money as a thing.</p>
<h3>Commodities and coins</h3>
<p>Many societies settled on goods that were durable, divisible and widely wanted: grain, cattle, shells, salt and, above all, metals. The earliest known coins were struck in Lydia, in what is now western Turkey, around the seventh century BCE, from electrum, a natural alloy of gold and silver. A stamped coin of standard weight meant that a trader no longer had to weigh and test metal at every sale. Trust had been built into the object.</p>
<p>Coins also introduced a temptation. A ruler short of funds could mix cheaper metal into new coins and spend more than the treasury held. The silver content of the Roman denarius fell drastically over the course of the empire, especially in the third century CE, and prices rose as people learned that each coin was worth less. Debasement is the oldest form of inflation.</p>
<h3>Paper promises</h3>
<p>Government-issued paper money first appeared in China during the Song dynasty, around the eleventh century. In Europe, paper grew out of receipts: merchants deposited gold with goldsmiths and banks, and the receipts began to circulate as money themselves. Bankers soon noticed that depositors rarely withdrew everything at once, so they could lend out more receipts than they held in metal. That practice, lending against a fraction of reserves, made credit far more available. It also made banks vulnerable to "runs" whenever depositors lost confidence at the same moment.</p>
<h3>The gold standard</h3>
<p>Under a gold standard, a currency is defined as a fixed weight of gold, and paper notes can be exchanged for that gold on demand. Britain formally adopted gold in 1821, and by the 1870s most major economies had followed, creating the "classical" gold standard that lasted until the First World War. The United States formally adopted it with the Gold Standard Act of 1900.</p>
<p>Gold imposed discipline: governments could not create money much faster than gold accumulated. It also imposed rigidity. The money supply depended partly on mining discoveries, and in a crisis it could not expand to meet demand. Many economists conclude that countries which left gold earlier during the Great Depression tended to recover sooner. In 1933 and 1934 the United States restricted private gold ownership and raised the official price of gold from $20.67 to $35 an ounce.</p>
</div>''', 'has-band')

page('ch4', head('Chapter 4', 'Bretton Woods, 1971 and the money we use now') + '''
<div class="cols2">
<h3>A new order, 1944</h3>
<p>In July 1944, with the Second World War still under way, delegates from 44 Allied nations met at Bretton Woods, New Hampshire, to design the postwar monetary system. The result placed the US dollar at the center. The dollar was pegged to gold at $35 an ounce, and foreign governments and central banks could exchange their dollars for American gold at that price. Ordinary citizens could not. Other currencies were pegged to the dollar at rates that could be adjusted only occasionally. The conference also created the International Monetary Fund and what became the World Bank.</p>
<p>For two decades the system supported rapid growth in trade and rebuilding. But it contained a tension. The world needed a growing supply of dollars to finance trade, and the more dollars accumulated abroad, the less believable it became that the United States could redeem all of them in gold. Through the 1960s, government spending at home and abroad pushed more dollars into the world, and foreign holders increasingly asked for gold instead.</p>
<h3>August 15, 1971</h3>
<p>On that date President Nixon announced that the United States would suspend the conversion of dollars into gold for foreign governments, a step often called "closing the gold window." Attempts to rebuild fixed exchange rates followed, but by 1973 the major currencies were floating, their values set day to day in currency markets. The last formal link between the dollar and gold was gone.</p>
<h3>Fiat money</h3>
<p>Since then, the dollar and nearly every other national currency have been <b>fiat money</b>: money whose value rests not on a commodity but on law and trust. A government declares it legal tender and accepts it for taxes, and people accept it because they are confident others will. Most of it does not exist as paper at all. The great majority of money today consists of bank deposits, entries in accounts, much of it created when banks make loans.</p>
<h3>The role of central banks</h3>
<p>In a fiat system, someone has to manage how much money and credit flows through the economy. In the United States that is the Federal Reserve, established in 1913. Congress has given it two main goals, maximum employment and stable prices, and since 2012 it has publicly defined price stability as inflation of 2 percent a year over the longer run. Its main tool is influencing short-term interest rates. Raising them makes borrowing more expensive and cools spending; lowering them does the reverse. In a financial crisis it can also act as a lender of last resort to the banking system.</p>
<div class="callout keep"><span class="t">Gold or fiat?</span><p>Each system has a characteristic failure. Gold is disciplined but rigid, and it can deepen a crisis. Fiat is flexible enough to respond to crises, but it relies on institutions to resist creating too much money, and it has come with steady, persistent inflation. Neither is free of trade-offs.</p></div>
</div>
<div class="straight" style="margin-top:8px"><span class="t">Why this matters to you</span><p>Under a fiat system with a central bank aiming for modest inflation, <b>prices are expected to rise over time</b>. Holding only cash for decades is therefore a quiet decision to lose purchasing power. The next chapter shows how much.</p></div>''')

inf_rows = ''
for rate in (0.02, 0.03, 0.05):
    vals = ''.join(f'<td class="num">{money(10000 / (1 + rate) ** y)}</td>' for y in (10, 20, 30))
    inf_rows += f'<tr{" class=hl" if rate == 0.03 else ""}><td>{rate * 100:.0f}% a year</td>{vals}<td class="num">about {72 / (rate * 100):.0f} years</td></tr>'
page('ch5', head('Chapter 5', 'Inflation: the quiet tax on cash', 'Inflation rarely announces itself. It shows up as the same grocery list costing a little more each year, and over decades the difference becomes enormous.') + f'''
<p><b>Inflation</b> is a general rise in prices, which is the same thing as a fall in what each unit of money can buy. In the United States it is most often measured by the Consumer Price Index, published monthly by the Bureau of Labor Statistics. It can come from demand outrunning supply, from rising costs such as energy, and from growth in money and credit, and it is shaped by what people expect: if everyone expects prices to rise, they ask for higher wages and set higher prices, and the expectation helps fulfil itself.</p>
<p>The long-run effect is easy to underestimate. By the Consumer Price Index, US prices in 2024 were roughly seven to eight times their level in 1971, the year the dollar's last link to gold was cut. A dollar kept in a drawer since then would buy only a fraction of what it once did.</p>
<div class="callout"><span class="hypo">Hypothetical illustration</span>
<p style="margin-bottom:6px"><b>What $10,000 in cash would buy, in today's terms, if prices rose at a steady rate.</b> Real inflation is never steady; it varies year to year.</p>
<table class="data"><tr><th>Assumed inflation</th><th class="num">After 10 years</th><th class="num">After 20 years</th><th class="num">After 30 years</th><th class="num">Purchasing power halves in</th></tr>{inf_rows}</table></div>
<h3>Real versus nominal</h3>
<p>The number on your statement is the <b>nominal</b> value. What matters for your life is the <b>real</b> value: what that money can buy. A useful approximation is that your real return equals your interest rate minus inflation. If a savings account pays 1 percent while prices rise 3 percent, your balance grows but your purchasing power shrinks by about 2 percent a year. The <b>rule of 72</b> gives a quick sense of scale: divide 72 by the annual rate to estimate how many years it takes for something to double, or, with inflation, for purchasing power to halve. At 3 percent, that is about 24 years.</p>
<h3>What this means in practice</h3>
<p>None of this makes cash bad. Cash is the right tool for the short term: an emergency fund, money you will need within a few years, the cushion that keeps you from ever being a forced seller. What inflation teaches is that cash is a poor <em>long-term</em> store of wealth under a fiat system. This is why families with durable wealth have historically kept long-term capital in ownership, such as businesses, property and shares of companies, whose value has tended to rise with prices over long periods. "Tended to" is doing real work in that sentence: ownership carries its own risks, values can fall sharply and stay down for years, and nothing guarantees it will keep pace with inflation.</p>''')

cg_rows = ''
for y in (10, 20, 30, 40):
    cg_rows += f'<tr><td>{y} years</td><td class="num">{money(200 * 12 * y)}</td><td class="num">{money(fv_monthly(200, .06, y))}</td><td class="num">{money(fv_monthly(200, .06, y) - 200 * 12 * y)}</td></tr>'
m1, i1 = payoff(5000, .24, 150)
m2, i2 = payoff(5000, .24, 300)
page('ch6', head('Chapter 6', 'Compound growth, in both directions', 'Compounding is simply growth on top of growth. It is the most powerful force in personal finance, and it works exactly as hard against you as for you.') + f'''
<p>When an investment earns a return and that return stays invested, the next period's return is earned on a larger base. Early on the effect is barely visible. Given enough time, the growth on past growth becomes larger than anything you contribute. The variable that matters most is not the rate. It is time.</p>
<div class="callout"><span class="hypo">Hypothetical illustration</span>
<p style="margin-bottom:6px"><b>Setting aside $200 a month, assuming a constant 6% annual return, compounded monthly.</b> No real investment returns a steady 6%.</p>
<table class="data"><tr><th>Time</th><th class="num">Total contributed</th><th class="num">Ending value</th><th class="num">Of which, growth</th></tr>{cg_rows}</table></div>
<p>Notice the last row. In this illustration, the ten years between year 30 and year 40 add more than the first twenty years combined, even though the monthly contribution never changes. This is the mathematical heart of the "think in decades" principle, and the reason old-money families care so much about starting early and never being forced to sell.</p>
<p>Now the caveats, which are not small print. Real returns are uneven and can be negative for years at a time. Fees and taxes reduce them. Inflation reduces what the ending value can buy. The table shows how compounding works; it does not predict what any investment will do.</p>
<h3>The same math, working against you</h3>
<div class="callout"><span class="hypo">Hypothetical illustration</span>
<p>A <b>$5,000 credit card balance at 24% APR</b>, with no new purchases. Paying <b>$150 a month</b>, it takes about <b>{m1} months</b> to clear and costs roughly <b>{money(i1)} in interest</b>. Paying <b>$300 a month</b>, it takes about <b>{m2} months</b> and costs roughly <b>{money(i2)}</b>.</p></div>
<p>Doubling the payment cuts the interest by about two-thirds. That is compounding in reverse: interest charged on interest, month after month, flowing from your pocket to the lender's. It is why principle four, avoid high-interest debt, sits so close to the top of the list. Before trying to make compounding work for you, stop it from working against you.</p>''')

# ================================================================= PART III
page('ch7', band('III', 'The New Money System', 'Digital currency is a new layer on top of the old system, not a replacement for understanding it.') +
     head('Chapter 7', 'What digital currency is') + '''
<div class="cols2">
<p>Most money is already digital. Your paycheck arrives as a number in a bank's database, and your card payments move numbers between databases. What is new about <b>cryptocurrency</b>, the most common kind of "digital currency," is <em>who keeps the ledger</em>. Instead of a bank recording who owns what, a network of computers maintains a shared record according to common rules, and ownership is controlled by cryptographic keys rather than by an account at an institution.</p>
<h3>Bitcoin</h3>
<p>Bitcoin was described in a 2008 paper published under the name Satoshi Nakamoto, whose real identity has never been confirmed, and the network began running in January 2009. It set out to solve a specific problem: how to send digital value directly from one person to another, without a bank in the middle, while preventing anyone from spending the same coin twice.</p>
<h3>How a blockchain works</h3>
<p>Transactions are grouped into <b>blocks</b>. Each block contains a cryptographic fingerprint, called a hash, of the block before it, so the blocks form a chain. Changing an old transaction would change its block's fingerprint and break every link after it. In Bitcoin, computers called <b>miners</b> compete to solve a computational puzzle; the winner adds the next block and receives newly created bitcoin plus transaction fees. This process, <b>proof of work</b>, adds a block about every ten minutes on average, and rewriting history would require out-computing the rest of the network.</p>
<p>Bitcoin's supply follows a published schedule. The number of new coins created per block is cut in half roughly every four years, and the total will never exceed 21 million. The ledger is public: anyone can view every transaction. Addresses are not labeled with names, which makes Bitcoin <em>pseudonymous</em> rather than anonymous; transactions can often be traced.</p>
<h3>Beyond Bitcoin</h3>
<p>Thousands of other digital tokens exist. Ethereum, launched in 2015, added programmable "smart contracts," code that runs on the blockchain and can hold and move tokens automatically. In 2022 it switched from proof of work to <b>proof of stake</b>, in which participants lock up tokens as collateral rather than compete with computing power. Many other tokens have little real use, and a great many have failed entirely.</p>
<h3>The honest debate</h3>
<p>Supporters value Bitcoin for its fixed supply, its independence from any single government or company, and the ability to move value across borders at any hour. Critics point out that it produces no cash flows, which makes it hard to value; that its price is extremely volatile; that proof of work uses a great deal of energy; and that it has been used in crime. Both sides are describing real features.</p>
</div>
<div class="callout"><span class="t">Darius's view</span><p>Digital currency is a genuinely new kind of asset whose long-term role is still being decided. Treat confident predictions about its future, in either direction, with the same skepticism you would bring to any sales pitch.</p></div>''', 'has-band')

page('ch8', head('Chapter 8', 'Stablecoins and central bank digital currencies', 'Two attempts to combine the speed of digital currency with the stability of ordinary money, from opposite directions.') + '''
<div class="cols2">
<h3>Stablecoins</h3>
<p>A <b>stablecoin</b> is a digital token designed to hold a steady value, almost always one US dollar. Stablecoins are widely used to move money between digital currency platforms and, increasingly, to send payments across borders. They come in three broad types. <b>Reserve-backed</b> stablecoins are issued by a company that holds cash and short-term government debt to back each token. <b>Crypto-collateralized</b> stablecoins are backed by other digital assets, usually with extra collateral to absorb price swings. <b>Algorithmic</b> stablecoins try to hold their value through automated rules rather than reserves.</p>
<p>The key point is that a stablecoin's price is a promise, and a promise is only as good as what stands behind it: the quality of the reserves, the honesty of the issuer and the ability to redeem tokens when everyone wants to at once. Stablecoins have briefly lost their peg during periods of stress, and in May 2022 the algorithmic stablecoin TerraUSD collapsed almost completely, erasing tens of billions of dollars in value within days.</p>
<p>Regulation is catching up. The European Union's Markets in Crypto-Assets regulation (MiCA) began applying in 2024, and in July 2025 the United States enacted its first federal law for payment stablecoins, the GENIUS Act, which sets reserve and disclosure requirements for issuers. Detailed rules are still being written and phased in, so check the current status.</p>
<h3>Central bank digital currencies</h3>
<p>A <b>CBDC</b> is a digital form of a country's currency issued directly by its central bank. That makes it different from the money in your bank account, which is a claim on a commercial bank, and from a stablecoin, which is a claim on a private company. A CBDC would be a direct claim on the central bank itself, just like physical cash.</p>
<p>The picture varies widely by country. The Bahamas launched its "Sand Dollar" in 2020 and Nigeria its eNaira in 2021. China has run extensive pilots of its digital yuan. The European Central Bank has been preparing a possible digital euro. In the United States, a January 2025 executive order directed federal agencies not to establish or promote a CBDC. Supporters cite faster, cheaper payments and access for people without bank accounts; critics worry about government visibility into personal spending and about drawing deposits away from banks. <b>These rules and plans change often. Check the current status where you live.</b></p>
</div>
<table class="data" style="margin-top:6px"><tr><th>Form of money</th><th>Who issues it</th><th>What stands behind it</th><th>Price stability</th><th>Main risk</th></tr>
<tr><td>Cash</td><td>Central bank</td><td>Law and trust in the state</td><td>Stable; loses value to inflation</td><td>Inflation, theft</td></tr>
<tr><td>Bank deposit</td><td>Commercial bank</td><td>The bank, plus deposit insurance up to limits</td><td>Stable; loses value to inflation</td><td>Bank failure above insured limits</td></tr>
<tr><td>Stablecoin</td><td>Private company</td><td>The issuer's reserves and promises</td><td>Designed to be stable</td><td>Issuer or reserve failure, losing its peg</td></tr>
<tr><td>CBDC</td><td>Central bank</td><td>Law and trust in the state</td><td>Stable; loses value to inflation</td><td>Privacy and policy questions</td></tr>
<tr><td>Bitcoin</td><td>No issuer; network rules</td><td>Only what buyers will pay</td><td>Highly volatile</td><td>Large price swings, theft, loss of keys</td></tr></table>''')

page('ch9', head('Chapter 9', 'Wallets, keys, exchanges and custody', 'In digital currency, whoever controls the keys controls the money. Everything in this chapter follows from that one fact.') + '''
<div class="cols2">
<h3>Keys</h3>
<p>Every holding on a blockchain is controlled by a <b>private key</b>, a long secret number that authorizes spending. From it is derived a <b>public address</b>, which you can share so others can send you funds, much like an account number. Anyone who obtains your private key can move everything it controls, and in most cases there is no bank to call, no fraud department and no way to reverse the transaction. Blockchain transactions are generally final.</p>
<h3>Wallets</h3>
<p>A wallet does not actually hold coins; the coins live on the blockchain. A wallet holds the <em>keys</em>. <b>Hot wallets</b> are apps on internet-connected devices: convenient for small, frequent use, but exposed to hacking and malware. <b>Cold wallets</b>, usually small hardware devices, keep keys offline and sign transactions without exposing them, which makes them better suited to larger, long-term holdings.</p>
<p>Most wallets generate a <b>recovery phrase</b>, typically 12 or 24 words, that can rebuild every key in the wallet. It is the single most valuable piece of information you have. Never type it into a website, never share it with "support" (real support will never ask), and never store a photo of it in cloud storage or email. Write it down and keep it somewhere secure, offline.</p>
<h3>Custody: who holds the keys?</h3>
<p>With a <b>custodial</b> account, such as most exchange accounts, the company holds the keys for you. That is convenient, and you can usually recover a forgotten password. But you depend on the company's honesty and solvency. When the exchange Mt. Gox collapsed in 2014, and again when FTX failed in 2022, customers found their funds lost or frozen. The phrase "not your keys, not your coins" comes from experiences like these.</p>
<p>With <b>self-custody</b>, you hold the keys yourself. No company can freeze or lose your funds, but no one can rescue you either. Lose the key and the recovery phrase, and the holdings are gone permanently. Each model trades one risk for another; the right balance depends on the amount involved and how comfortable you are with the technology.</p>
<h3>Choosing an exchange</h3>
<p>Treat this as seriously as choosing a bank. Look for a platform that is properly registered or licensed where you live, has a long track record, publishes its fees clearly, and supports strong security such as app-based two-factor authentication. Bookmark its real web address and only log in from that bookmark. No checklist removes the risk that a platform fails; it only reduces it, which is one more reason to keep exchange balances modest.</p>
</div>
<div class="straight"><span class="t">The old-money angle: inheritance</span><p>Wealth that cannot be found cannot be inherited. If you hold digital currency and you are the only person who knows where the keys are, your family may never be able to reach it. Make a plan for access as part of your estate planning, with an attorney's help. Do not write keys or recovery phrases into a will itself, because wills can become public records during probate.</p></div>''')

page('ch10', head('Chapter 10', 'Volatility and taxes', 'Two costs that newcomers to digital currency consistently underestimate.') + '''
<h3>Volatility</h3>
<p>Bitcoin's price has fallen by more than half from a previous peak several times in its history, and smaller tokens have often fallen much further; many have become worthless. Several features combine to produce these swings. Digital currencies generate no earnings or rent to anchor their value, so prices rest heavily on sentiment. Markets trade around the clock, many traders use borrowed money that is forcibly sold when prices fall, and smaller tokens trade in thin markets where a few large orders can move the price.</p>
<div class="grid2">
<div class="callout" style="margin:4px 0"><span class="t">The arithmetic of losses</span><p>Losses and gains are not symmetrical. After a 50% fall, an asset must rise 100% just to get back to where it started. After an 80% fall, it must rise 400%. This is a fact of percentages, not a forecast, and it is why avoiding large losses matters more than catching large gains.</p></div>
<div class="callout" style="margin:4px 0"><span class="t">An old-money rule of proportion</span><p>Durable families have always kept speculative holdings small enough that losing all of them would not change the family's life. Applied here: before holding any volatile asset, decide the amount you could lose entirely without missing a bill, and never use borrowed money to buy it.</p></div></div>
<h3>Taxes in the United States</h3>
<p>The IRS has treated digital currency as <b>property</b>, not currency, since its 2014 guidance (Notice 2014-21). That single decision has broad consequences:</p>
<ul><li><b>Selling</b> digital currency for dollars, <b>trading</b> one token for another, or <b>spending</b> it on goods or services is generally a taxable event. You compare what you received with your <b>cost basis</b> (what you paid, including fees) to find a gain or loss.</li>
<li>Gains on holdings kept <b>one year or less</b> are generally taxed as short-term gains, at ordinary income rates. Holdings kept <b>longer than one year</b> generally qualify for lower long-term rates.</li>
<li>Digital currency received as <b>payment</b> for work, or as mining or staking rewards, is generally treated as <b>income</b> at its fair market value when you receive it.</li>
<li>Federal income tax returns ask directly whether you received or disposed of digital assets during the year, and new broker reporting rules (including Form 1099-DA) are being phased in.</li></ul>
<div class="callout"><span class="t">Keep records from day one</span><p>For every transaction, record the <b>date</b>, the <b>amount</b>, its <b>value in dollars at the time</b>, any <b>fees</b>, the <b>platform or wallet</b> involved and the <b>purpose</b> (purchase, sale, payment, transfer between your own wallets). Reconstructing years of trades after the fact is difficult and expensive.</p></div>
<p class="small">Tax rules change and depend on your circumstances, and other countries treat digital currency differently. This is a general overview, not tax advice. A qualified tax professional can tell you what applies to you.</p>''')

SC = [
    ('Fake giveaways', 'A video or post, often using a hacked account or an AI-generated likeness of a celebrity, promises to double any digital currency you send. Whatever you send is gone.', 'No legitimate giveaway asks you to send money first.'),
    ('Romance and "pig butchering"', 'A stranger builds a friendship or romance over weeks, often starting with a "wrong number" text or a dating app. Eventually they introduce an investment platform. Early "profits" appear and a small withdrawal may even work. Larger deposits follow, until withdrawals are blocked by sudden "taxes" or "fees." The name comes from fattening a pig before slaughter. Many of these operations are run by organized criminal groups.', 'Someone you have never met in person brings up investing.'),
    ('Fake exchanges and apps', 'Lookalike websites, ads and apps imitate real platforms or invent new ones. Dashboards show impressive balances that do not exist.', 'A link from a message, an ad or a new "friend" rather than an address you looked up yourself.'),
    ('Pump-and-dumps and rug pulls', 'Promoters hype a little-known token in group chats and on social media, then sell to the buyers they attracted. In a "rug pull," a project\'s creators disappear with investors\' money.', 'Urgency, insider hints, and a token you had never heard of last week.'),
    ('"Guaranteed returns"', 'Fixed, high, steady returns, often from an "AI trading bot" or a "mining pool". Early investors may be paid with later investors\' money until the scheme collapses.', 'Any guarantee at all. Real investments carry risk, and honest people say so.'),
    ('Impersonation and recovery scams', 'Callers posing as a bank, government agency or exchange "security team" urge you to move funds to a "safe" wallet, sometimes through a crypto ATM. Victims are then targeted again by "recovery services" that charge a fee to retrieve lost funds.', 'Government agencies do not demand payment in digital currency, and no one can promise to recover stolen crypto for an upfront fee.'),
]
sc_html = ''.join(f'<div class="keep" style="margin-bottom:9px"><h3 style="margin-top:0">{t}</h3><p style="margin-bottom:3px">{d}</p><p class="small" style="margin:0"><b style="color:var(--red)">The tell:</b> {tell}</p></div>' for t, d, tell in SC)
page('ch11', head('Chapter 11', 'How the common scams work', 'Digital currency is attractive to criminals for the same reasons it appeals to everyone else: it is fast, global and, once sent, generally irreversible.') + f'''
<p>US law enforcement agencies report that Americans lose billions of dollars a year to investment fraud, much of it involving digital currency. The schemes change their costumes constantly, but underneath they run on a small number of patterns. Learn the patterns and the costumes stop working.</p>
<div class="cols2">{sc_html}</div>
<div class="straight" style="margin-top:4px"><span class="t">If it happens to you</span><p>Stop sending money immediately, even if you are told one more payment will release your funds. Contact your bank and the platform involved. Report it to the Federal Trade Commission at <b>ReportFraud.ftc.gov</b> and to the FBI's Internet Crime Complaint Center at <b>ic3.gov</b>. Then be on guard: people who have lost money are often targeted again. Embarrassment is what scammers count on; reporting protects the next person.</p></div>''')

# ================================================================= PART IV
APPLY = [
    ('Live below your means', 'One-tap payments and buy-now-pay-later remove the friction that once made people pause. Automate saving so it happens before spending can.'),
    ('Think in decades', 'Prices now update every second, all day. Check on a schedule, not on impulse, and never make long-term decisions in response to a single day\'s move.'),
    ('Own assets', 'Ask of anything you buy as an investment: does it produce earnings or rent, or does its value depend entirely on someone paying more later?'),
    ('Avoid high-interest debt', 'Never borrow, or use leverage, to buy volatile assets. Buy-now-pay-later is still debt.'),
    ('Protect before you grow', 'Emergency fund, insurance and a will come before any speculative holding. Secure your keys and accounts.'),
    ('Teach the next generation', 'Today\'s money lessons include scams, passwords and why "free money" offers are never free.'),
    ('Discretion over display', 'Don\'t post balances or holdings. Privacy is protection.'),
]
ap = ''.join(f'<tr><td>{a}</td><td>{b}</td></tr>' for a, b in APPLY)
page('ch12', band('IV', 'Putting It Together', 'Old principles, new tools. The technology changes; the mechanics of keeping wealth do not.') +
     head('Chapter 12', 'Old principles, new tools: the Money Map') + f'''
<p>Every principle in Part I still holds in a digital economy. Most of them matter more, because digital money removes the friction and the waiting periods that used to protect people from their own impulses.</p>
<table class="data"><tr><th style="width:27%">Principle</th><th>In a digital world</th></tr>{ap}</table>
<h3 style="margin-top:16px">The Money Map</h3>
<p>Here is the whole book as one sequence. Each stage rests on the one before it, which is why the order matters more than the speed.</p>
<div class="map">
<div><span class="s">Stage 1</span><h3>Protect</h3><p>Emergency fund, insurance, will and key documents, high-interest debt under control, accounts secured.</p><p class="rdy">Ready to move on when a surprise bill would no longer become debt.</p></div>
<div><span class="s">Stage 2</span><h3>Own</h3><p>Turn part of every paycheck into ownership: retirement accounts, home equity, a business, skills.</p><p class="rdy">Ready to move on when saving and owning happen automatically, every month.</p></div>
<div><span class="s">Stage 3</span><h3>Grow</h3><p>Let time and compounding work. Diversify, keep costs low, keep speculation small.</p><p class="rdy">This stage never really ends; it runs for decades.</p></div>
<div><span class="s">Stage 4</span><h3>Pass on</h3><p>Estate plan, beneficiaries, access instructions, and the habits taught to those who follow.</p><p class="rdy">Start the paperwork early; review it after every major life event.</p></div></div>
<p class="small">In real life the stages overlap: you can contribute to a retirement plan while still building an emergency fund. The map is about priority, so if something has to give, the earlier stage wins.</p>''', 'has-band')

FLAGS = ['You are promised a guaranteed or unusually steady return', 'You are told to act now, keep it secret, or not tell your bank',
         'Someone you met online, but never in person, raises investing', 'You are asked to pay in digital currency, gift cards or wire transfer',
         'You must pay a "tax" or "fee" before you can withdraw your own money', 'The platform is unknown, new, or reached only through a link someone sent you',
         'Anyone asks for your recovery phrase, private key or a screen share', 'A celebrity, influencer or "account manager" will multiply what you send',
         'The returns come from recruiting others, not from a real product or business', 'A token is being hyped everywhere at once, with hints of "inside" information',
         'The person contacting you claims to be from a government agency, bank or exchange "security team"', 'You are offered help recovering lost funds in exchange for an upfront fee',
         'The website address is slightly misspelled or differs from the one you know', 'You feel rushed, flattered, frightened or ashamed']
page('ch13', head('Chapter 13', 'The red-flag checklist', 'Read this before you send money to anyone, for any reason, in any form.') + f'''
<p>One red flag is a reason to stop and verify. Two or more is a reason to walk away. Tick any that apply to the offer in front of you.</p>
<ul class="check cols2" style="column-gap:.3in">{''.join(f'<li>{f}</li>' for f in FLAGS)}</ul>
<h3>The pause rule</h3>
<div class="grid3">
<div class="card"><span class="t">1 · Wait</span><p>Wait 24 hours before sending money or sharing information. Real opportunities survive a day; scams depend on urgency.</p></div>
<div class="card"><span class="t">2 · Talk</span><p>Describe the offer out loud to someone you trust who has nothing to gain from it. Scams lose their power when spoken aloud.</p></div>
<div class="card"><span class="t">3 · Verify</span><p>Contact the company or agency yourself, using a phone number or web address you found independently, never one you were given.</p></div></div>
<div class="callout" style="margin-top:14px"><span class="t">Green flags</span><p>You can see clearly what you own and how it could earn money. Risks are explained plainly, in writing. Fees are disclosed. No one pressures you. You can withdraw whenever you choose. The firm and the person are registered, and you can verify that yourself.</p></div>''')

# ================================================================= WORKSHEETS
def ws(letter, title, intro):
    return f'<div class="kick">Worksheet {letter}</div><h2>{title}</h2><p class="ws-intro">{intro}</p>'


def rows(labels, cols, cls=''):
    return ''.join(f'<tr><td class="lab">{l}</td>' + '<td></td>' * cols + '</tr>' for l in labels)


A = ['Cash: checking and savings', 'Emergency fund', 'Retirement accounts', 'Other investment accounts', 'Digital currency (today\'s value)', 'Home (estimated value)', 'Vehicles (estimated value)', 'Business ownership', 'Other']
L = ['Mortgage', 'Car loans', 'Student loans', 'Credit cards', 'Buy-now-pay-later', 'Personal or family loans', 'Other']
page('ws1', ws('A', 'Net worth snapshot', 'Net worth is everything you own minus everything you owe. It is the single best number for tracking whether wealth is building. Use realistic, conservative values, and fill in a new column every six months.') + f'''
<table class="ruled"><tr><th style="width:34%">What I own (assets)</th><th>Date: ______</th><th>Date: ______</th><th>Date: ______</th></tr>{rows(A, 3)}
<tr class="tot"><td>Total assets</td><td></td><td></td><td></td></tr></table>
<table class="ruled" style="margin-top:12px"><tr><th style="width:34%">What I owe (liabilities)</th><th>Date: ______</th><th>Date: ______</th><th>Date: ______</th></tr>{rows(L, 3)}
<tr class="tot"><td>Total liabilities</td><td></td><td></td><td></td></tr></table>
<table class="ruled" style="margin-top:12px"><tr class="tot"><td class="lab" style="width:34%">Net worth (assets − liabilities)</td><td></td><td></td><td></td></tr></table>
<p class="small" style="margin-top:10px">Digital currency values can swing widely between snapshots; record the value on the day you fill this in and note the date.</p>''')

ownr = ''.join('<tr>' + '<td></td>' * 4 + '</tr>' for _ in range(6))
oweR = ''.join('<tr>' + '<td></td>' * 6 + '</tr>' for _ in range(7))
page('ws2', ws('B', 'Own vs. owe', 'Ownership works for you; expensive debt works against you. This page shows both sides of the ledger in detail, so you can see what is building wealth and what is draining it.') + f'''
<h4>What I own that produces or grows</h4>
<table class="ruled"><tr><th style="width:30%">Asset</th><th>What it does (pays income / grows / neither)</th><th style="width:17%">Value</th><th style="width:22%">Notes</th></tr>{ownr}</table>
<h4 style="margin-top:16px">What I owe</h4>
<table class="ruled"><tr><th style="width:22%">Lender / debt</th><th>Balance</th><th>Interest rate</th><th>Minimum payment</th><th>Payoff order</th><th>Target date</th></tr>{oweR}
<tr class="tot"><td>Totals</td><td></td><td></td><td></td><td></td><td></td></tr></table>
<div class="callout" style="margin-top:12px"><span class="t">Choosing a payoff order</span><p>Paying the <b>highest interest rate first</b> (the "avalanche" method) costs the least in total interest. Paying the <b>smallest balance first</b> (the "snowball" method) clears whole debts sooner, which some people find motivating. Both work if you stick with them. Always make every minimum payment.</p></div>''')

MM = [('Money in', ['Take-home pay', 'Other income']),
      ('Live', ['Housing', 'Food', 'Transportation', 'Utilities and phone', 'Everything else']),
      ('Protect', ['Emergency fund deposit', 'Insurance premiums', 'Extra debt payments']),
      ('Own &amp; grow', ['Retirement contributions', 'Other investing', 'Learning and skills']),
      ('Pass on', ['Giving', 'Family and estate costs'])]
mm = ''
for sec, items in MM:
    mm += f'<tr><th colspan="4" style="background:var(--navy2)">{sec}</th></tr>' + ''.join(f'<tr><td class="lab">{i}</td><td></td><td></td><td></td></tr>' for i in items)
page('ws3', ws('C', 'Monthly Money Map', 'A budget organized by the Money Map. Plan at the start of the month, fill in actual numbers at the end, and look at the difference without judgment. The goal is a gap between money in and money out that is positive and, over time, growing.') + f'''
<table class="ruled"><tr><th style="width:34%">Month: ____________</th><th>Planned</th><th>Actual</th><th>Difference</th></tr>{mm}
<tr class="tot"><td>Money in − everything out</td><td></td><td></td><td></td></tr></table>''')

VQ = [('Three words for what money is for in our family', 'tall'), ('What I was taught about money growing up: what I want to keep', 'tall'),
      ('...and what I want to change', 'tall'), ('Where we will spend generously', 'tall'), ('What we deliberately will not spend on', 'tall'),
      ('How we will teach our children (or younger relatives) about money', 'tall'), ('Who knows where our important documents and account access instructions are', 'tall'),
      ('Our family money meeting: when, how often, who attends', 'tall')]
page('ws4', ws('D', 'Family money values', 'Families that keep wealth agree on what it is for. Answer these alone first, then compare answers with your partner or family. Disagreements are useful: better to find them on paper than in a crisis.') +
     '<table class="ruled">' + ''.join(f'<tr><th>{q}</th></tr><tr><td class="{c}" style="height:.66in"></td></tr>' for q, c in VQ) + '</table>')

SAFE = ['My recovery phrase is written down and stored offline, somewhere secure', 'No photo or digital copy of my recovery phrase exists in email or cloud storage',
        'Every account uses app-based two-factor authentication, not text messages', 'I use a unique password for every account, kept in a password manager',
        'I log in to exchanges only from bookmarks I saved myself', 'I send a small test amount before any large transfer',
        'I keep a record of every transaction for taxes (date, amount, value, fees)', 'I never share my screen or allow remote access when accounts are open',
        'My devices and apps are kept updated', 'I don\'t post my holdings or balances online',
        'The amount I hold is an amount I could lose entirely without missing a bill', 'I have never borrowed money to buy digital currency',
        'A trusted person knows how to find access instructions if something happens to me', 'My estate plan addresses digital assets (discussed with an attorney)']
page('ws5', ws('E', 'Digital currency safety checklist', 'Whether or not you hold any digital currency, run through this list. If you do hold some, every unchecked box is a risk worth fixing this month.') +
     '<table class="ruled"><tr><th>Item</th><th style="width:.6in;text-align:center">Done</th><th style="width:1.7in">Notes / date checked</th></tr>' +
     ''.join(f'<tr><td>{s}</td><td class="box"></td><td></td></tr>' for s in SAFE) + '</table>')

HAB = ['Wrote down every purchase', 'Moved money to savings', 'No unplanned spending', 'Learned about money, 15 min', 'Checked one account or statement', '', '']


def trk(a, b):
    h = '<tr><th class="h">Habit</th>' + ''.join(f'<th>{d}</th>' for d in range(a, b + 1)) + '</tr>'
    return '<table class="trk">' + h + ''.join(f'<tr><td class="h">{x}</td>' + '<td></td>' * (b - a + 1) + '</tr>' for x in HAB) + '</table>'


page('ws6', ws('F', '30-day money habits tracker', 'Wealth is built from small actions repeated. Pick up to seven habits (examples are filled in; replace them with your own) and mark each day you complete one. Missing a day is normal. Missing two in a row is the signal to restart.') +
     '<h4>Days 1–15</h4>' + trk(1, 15) + '<h4 style="margin-top:16px">Days 16–30</h4>' + trk(16, 30) + '''
<table class="ruled" style="margin-top:16px"><tr><th>At the end of 30 days: which habit stuck, which didn't, and why?</th></tr><tr><td style="height:1in"></td></tr></table>''')

PROS = [('Financial planner', ['Are you a fiduciary, legally required to act in my best interest, at all times and for all of my accounts?', 'How are you paid: flat fee, hourly, a percentage of assets, or commissions?', 'What would you have me do first, given my Money Map?', 'What would make you advise against something I want to do?']),
        ('Tax professional (CPA or enrolled agent)', ['How should I keep records for digital currency and other investments?', 'Which accounts give me tax advantages, and what are their limits?', 'Should I be making estimated tax payments during the year?']),
        ('Estate attorney', ['Do I need a will, a trust, or both? What happens if I do nothing?', 'How do I make sure my family can access digital accounts and assets?', 'How should my beneficiary designations and my will work together?']),
        ('Insurance professional', ['Which risks could I not afford to absorb, and how are they covered?', 'Am I paying for coverage I do not need?', 'How much life and disability coverage fits my family\'s situation?'])]
pq = ''
for who, qs in PROS:
    pq += f'<tr><th colspan="2">{who}</th></tr>' + ''.join(f'<tr><td style="width:52%;font-size:11px;color:var(--ink)">{q}</td><td></td></tr>' for q in qs)
page('ws7', ws('G', 'Questions to ask a licensed professional', 'Good professionals welcome questions; evasive answers are information too. Write down the answers so you can compare more than one adviser.') +
     f'<table class="ruled"><tr><th colspan="2" style="background:var(--gold);border-color:var(--gold)">Ask everyone: What licenses or registrations do you hold, and how can I verify them?</th></tr>{pq}</table>' + '''
<p class="small" style="margin-top:10px">You can look up brokers and investment advisers on FINRA BrokerCheck (brokercheck.finra.org) and the SEC's Investment Adviser Public Disclosure site (adviserinfo.sec.gov). Licenses for attorneys, CPAs and insurance agents are checked with the relevant state board or department.</p>''')

# ================================================================= CLOSING
page('close', head('A closing note', 'The mechanics are the message') + '''
<p class="lead">If you remember one thing from this book, let it be that lasting wealth is not a matter of luck, secrets or timing. It is a set of mechanics, and mechanics can be learned.</p>
<p>Spend less than you earn and decide the gap first. Turn part of every paycheck into ownership. Protect your base before you reach for growth. Think in decades, because compounding needs time more than it needs brilliance. Keep expensive debt away from your life. Teach the people who come after you, and keep your numbers to yourself.</p>
<p>The money system will keep changing. New currencies will appear, regulations will be rewritten, and new scams will borrow whatever technology is newest. None of that changes the mechanics. A family that protects, owns, grows and passes on, in that order and for long enough, has done what the old fortunes did. You do not need to start with a fortune. You only need to start.</p>
<div class="callout" style="margin-top:14px"><span class="t">Three steps for this week</span><ol style="margin:4px 0 0"><li>Fill in Worksheet A. You cannot steer by a number you have never looked at.</li><li>Set up one automatic transfer to savings on your next payday, however small.</li><li>Pick one item from the red-flag checklist and explain it to someone you care about.</li></ol></div>
<div class="quote">"Old money isn't a balance. It's a set of habits that outlive the person who started them."<span>Darius Cole</span></div>
<div class="legal"><b>Important information.</b> This book provides general education only. It is not financial, investment, tax or legal advice, and it does not recommend buying or selling any specific digital currency, security or product. No income, return or result is promised or implied. All numerical examples are hypothetical illustrations, not predictions. Digital currencies are highly volatile and speculative; you can lose all of the money you put into them. Laws, regulations and tax rules change frequently and differ by country and state, so check current rules and consult qualified, licensed professionals about your situation. Historical descriptions are general and simplified.<br><br>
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
    folio = '' if pid == 'cover' else f'<div class="folio"><span>{BOOK}</span><span><b>{n}</b></span></div>'
    body += f'<section class="page {cls}" id="{pid}">{smart(html)}{folio}</section>'
body = re.sub(r'\{\{pg:(\w+)\}\}', lambda m: str(ids.index(m.group(1)) + 1), body)
title = 'The Mechanics of Old Money &amp; the New Money System'
open(os.path.join(D, 'plan.html'), 'w').write(
    f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{title}</title><meta name="author" content="Darius Cole"><style>{css}</style></head><body>{body}</body></html>')
print('pages', len(PAGES))
