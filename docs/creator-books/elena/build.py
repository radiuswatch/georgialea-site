#!/usr/bin/env python3
"""Elena Brooks: The Mindset of Becoming a Wife in 2027 -> plan.html (render with render.cjs)."""
import os
D = os.path.dirname(os.path.abspath(__file__))
css = open(os.path.join(D, 'style.css'), encoding='utf-8').read()
TITLE = 'The Mindset of Becoming a Wife in 2027'

P = []        # page HTML, in order
TOC = []      # (part, label, title, page number)
NUM = {}      # key -> page number, for cross references


def page(body, cls='', toc=None, key=None, foot=True):
    n = len(P) + 1
    if toc:
        TOC.append((toc[0], toc[1], toc[2], n))
    if key:
        NUM[key] = n
    f = f'<div class="pfoot"><span>{TITLE}</span><span><b>Elena Brooks</b> &nbsp;·&nbsp; {n}</span></div>' if foot else ''
    P.append(f'<section class="page {cls}">{body}{f}</section>')


def ref(key):
    return f'{{{{{key}}}}}'   # resolved after all pages exist


def head(kick, chap, title, lead):
    c = f'<div class="chap">{chap}</div>' if chap else ''
    return f'<div class="kick">{kick}</div>{c}<h2>{title}</h2><p class="lead">{lead}</p>'


PART = {1: 'Part 1 · Know yourself first', 2: 'Part 2 · Choosing and being chosen well',
        3: 'Part 3 · The habits of a wife in a modern marriage', 4: 'Part 4 · Money and the future',
        5: 'Part 5 · Before the wedding'}

# ---------------------------------------------------------------- cover
page('''<img class="hero" src="cover.jpg" alt=""><div class="topshade"></div><div class="botshade"></div>
  <div class="cv"><div class="kick">Elena Brooks presents</div>
  <h1><span class="pre">The Mindset of</span>Becoming a Wife <em>in 2027</em></h1>
  <div class="rule"></div>
  <p class="sub">Preparing your heart, habits and home for a marriage that lasts</p></div>
  <div class="tag">Small habits, stronger love.</div>
  <div class="aifoot">Elena Brooks is an AI-generated digital creator. Not counseling or professional advice.</div>''',
     cls='cover', foot=False)

# ---------------------------------------------------------------- welcome letter
page(f'''<div class="kick">A letter before we begin</div><h2>Dear future wife,</h2>
  <p>Most of the advice you will hear this year will be about a single day: the dress, the venue, the guest list, the vows. I love a wedding
  as much as anyone. But the day, for all its beauty, is the easy part. A marriage is built afterward, slowly, out of ordinary hours: weekday
  dinners, unpaid bills, tired evenings, small kindnesses and the conversations you have when neither of you is at your best.</p>
  <p>This book is about that building. It is not a list of rules for how a wife should behave. Lists like that were usually written for a
  world that no longer exists, and they asked women to make themselves smaller in the name of love. A wife in 2027 is a full partner. She
  brings her whole self into a shared life: her work and ambitions, her history, her friendships, her faith or her honest questions. What
  I want to offer you instead of rules is a <b>mindset</b>, a way of thinking about yourself, your partner and the life you are making that
  will serve you long after the flowers have been put away.</p>
  <p>You will notice that much of this book is about you rather than your partner. That is deliberate. You cannot control the person you
  marry, but you can become someone who chooses well, speaks clearly, loves generously and protects what matters. Those are learnable
  skills, and small habits are how they are learned.</p>
  <p>Read slowly. Write in the margins. Disagree with me wherever your own life calls for it. And bring your partner into the conversation
  as often as you can, because the best preparation for marriage is practiced together.</p>
  <p style="margin:12px 0 0">With warmth,</p><div class="sign">Elena</div>
  <h3>How to use this book</h3>
  <ul class="ticks">
   <li>Read one chapter at a time, then pause. Most chapters close with questions to sit with or a small exercise to try.</li>
   <li>Use the seven worksheets at the back (pages {ref('ws1')}–{ref('ws7')}): first on your own, then together.</li>
   <li>Read every “you should” as “you might.” Keep what fits your life and leave the rest.</li>
   <li>Return to it during your first year of marriage. It reads differently once you are living it.</li></ul>
  <div class="note"><b>A gentle note.</b> This book offers general education about relationships. It is not counseling and it cannot replace a
  licensed professional who knows your situation. If something here touches a deep hurt or a serious problem, please take it to a licensed
  counselor. If you ever feel unsafe, turn to page {ref('safety')} for help that is available right now.</div>''')

# ---------------------------------------------------------------- contents (filled in at the end)
page('{{TOC}}')
TOC_INDEX = len(P) - 1

# ---------------------------------------------------------------- PART 1
page(head(PART[1], 'Chapter 1', 'The marriage begins before the wedding',
          'Weddings take months to plan. Marriages take years to build, and the building starts with the mind you bring to it.') + '''
  <p>Every couple arrives at marriage carrying a set of quiet assumptions: about who will do what, what love should feel like, what happens
  when you disagree, and what a “good wife” or a “good marriage” looks like. Most of these assumptions were never chosen. They were absorbed
  from parents, films, friends, faith communities and, more and more, from an endless scroll of other people’s highlights. They work in the
  background until the first difficult month of marriage drags them into the light.</p>
  <p>Mindset is simply the name for those background beliefs and the habits of thought that grow from them. It matters more than any single
  skill, because it shapes how you interpret everything your partner does. If you believe love should feel effortless, the first stretch of
  ordinary effort will feel like a warning. If you believe conflict means something is broken, you will either avoid it or panic inside it.
  If you believe a good wife keeps the peace at any price, you may lose yourself a little at a time and call it devotion.</p>
  <p>The reverse is also true. A woman who believes that love is a practice, that disagreement can be handled with care, and that her own
  wellbeing is part of the marriage rather than in competition with it, will meet the same difficulties with far more steadiness.</p>
  <h3>Growing on purpose</h3>
  <p>The psychologist Carol Dweck popularized the difference between a <i>fixed</i> mindset, which treats our qualities as set, and a
  <i>growth</i> mindset, which treats them as capable of development. Applied to marriage, the difference is striking. A fixed view says,
  “We’re just not good at talking about money.” A growth view says, “We haven’t learned to talk about money yet.” The second sentence
  leaves a door open.</p>
  <p>Growing on purpose means choosing, while you are still engaged, a few areas where you want to become wiser. Perhaps you want to apologize
  more cleanly, to stop going quiet when you are hurt, or to ask for help before you are exhausted. Choose one or two, not ten, and practice
  them in small daily ways. Growth in marriage rarely arrives as a breakthrough. It arrives as a slightly better response to the same old
  moment, repeated until it becomes who you are.</p>
  <div class="pull">You do not need to become a different person before your wedding. You only need to be willing to keep becoming.</div>
  <div class="ask"><h4>Ask yourself</h4><ul>
   <li>What do I believe a marriage is <i>for</i>?</li>
   <li>Which of my beliefs about love did I choose, and which did I inherit without noticing?</li>
   <li>What is one way I want to grow during my first year as a wife?</li></ul></div>''',
     toc=(1, '1', 'The marriage begins before the wedding'))

page(head(PART[1], 'Chapter 2', 'Your values and non-negotiables',
          'Values are what you want your life to stand for. Non-negotiables are the few lines you will not cross to keep a relationship. Knowing both protects you from drifting.') + f'''
  <p>Values are not rules; they are directions. Honesty, generosity, adventure, stability, faith, family, creativity, fairness, learning:
  each points somewhere. Two people can love each other deeply and still hold values that pull in different directions, and that is not a
  disaster. It is information. The couples who struggle are often those who never named their values and then spent years arguing about
  the symptoms: the trip that felt reckless to one and overdue to the other, the holiday that felt sacred to one and optional to the other.</p>
  <p>To find your values, look at your life rather than your ideals. Where do your money and your free hours actually go? What makes you
  proud when you do it, and uneasy when you neglect it? What have you defended even when it cost you something? Those answers are usually
  more honest than any list you could write from scratch.</p>
  <h3>A preference is not a non-negotiable</h3>
  <p>Most of what we want in a partner is preference: a sense of humor that matches ours, a shared love of travel, a certain tidiness.
  Preferences are worth noticing, and a good marriage can bend around nearly all of them.</p>
  <p>A non-negotiable is different. It is something you could not live without, or could not live with, and still remain yourself. Common
  examples include honesty, physical safety, fidelity, a shared decision about whether to have children, and the freedom to practice, or
  not practice, a faith. Keep this list short. Three to five items is plenty; a long list of non-negotiables is usually a list of preferences
  wearing armor.</p>
  <p>Then hold that short list with courage. It is far easier to honor a non-negotiable before the wedding than to discover, years in, that
  you quietly traded it away to avoid one uncomfortable conversation.</p>
  <div class="example"><h4>An example (illustrative)</h4>Imagine a woman who values both closeness to her family and a calm, quiet home.
  Her fiancé is warm and generous, and grew up expecting big family gatherings every weekend. Neither value is wrong. Because they name
  their values early, they can design a rhythm that honors both, perhaps one large family Sunday a month and protected quiet evenings
  during the week, instead of slowly resenting each other in silence.</div>
  <div class="try"><h4>Try this</h4>Turn to Worksheet 1 on page {ref('ws1')} and write down your five core values and your non-negotiables.
  Then ask your partner to do the same, separately, before you compare.</div>''',
     toc=(1, '2', 'Your values and non-negotiables'))

page(head(PART[1], 'Chapter 3', 'Where you come from, and who you remain',
          'The first marriage you ever studied was not your own. Seeing it clearly is how you choose, rather than repeat.') + '''
  <h3>The marriage you grew up with</h3>
  <p>As a child you watched a marriage, or several, or the absence of one: your parents, a grandparent, a stepparent, the family next door.
  You learned from it long before you had words for the lessons. You learned how people speak when they are angry, who apologizes first,
  whether affection is shown or assumed, how money is discussed or hidden, and whether a house goes loud or silent when there is trouble.</p>
  <p>Some of what you learned is a gift worth keeping. Some of it is a pattern you have promised yourself never to repeat, and promises like
  that are harder to keep than they sound, because familiar patterns return most strongly under stress. The goal is not to judge the people
  who raised you; most did the best they could with what they were given. The goal is to see clearly.</p>
  <p>Your partner arrives with an inheritance of their own. Many of the most confusing early arguments in a marriage are really two family
  cultures meeting for the first time: one family that settled things loudly and moved on, another that never raised its voice and went cold
  instead. Neither person is wrong. Each is fluent in a different language, and part of your early work is learning to translate.</p>
  <h3>Keeping your own goals and identity</h3>
  <p>“Two become one” is a lovely image, but a healthy marriage looks more like two whole people building something together. You do not have
  to give up the friendships, ambitions, interests and inner life that made you who you are. Those are part of what your partner fell in love
  with in the first place.</p>
  <p>Losing yourself rarely happens in one dramatic decision. It happens through small accommodations: skipping the class because the schedule
  is easier, letting a friendship fade because evenings are full, postponing your goal because your partner’s seems more urgent. Each choice
  may be reasonable on its own. Added together, they can leave you feeling like a guest in your own life. A wife who keeps growing as a person
  brings more to her marriage, not less, and she shows her partner that both of them are allowed to keep becoming.</p>
  <div class="ask"><h4>Ask yourself</h4><ul>
   <li>What are three things I want to carry forward from the marriages I watched growing up?</li>
   <li>What is one pattern I want to leave behind, and what will I do instead when I feel it rising?</li>
   <li>Which personal goal, friendship or interest will I protect during my first year of marriage?</li></ul></div>''',
     toc=(1, '3', 'Where you come from, and who you remain'))

# ---------------------------------------------------------------- PART 2
page(head(PART[2], 'Chapter 4', 'Signs of a healthy partner and a healthy relationship',
          'Chemistry tells you that you are drawn to someone. Character tells you what life with them will be like.') + '''
  <p>Attraction is real and it matters, but it is a poor predictor of how a person will behave on an ordinary Tuesday when they are tired,
  disappointed or wrong. The qualities that make a marriage work tend to be quieter. They reveal themselves over time, under mild pressure,
  and in how a person treats people who can do nothing for them.</p>
  <div class="two">
   <div class="wcard"><h3>A healthy partner…</h3><ul class="ticks">
    <li>Keeps their word, even in small things</li>
    <li>Can say “I was wrong” without counterattacking</li>
    <li>Is curious about your inner life and remembers it</li>
    <li>Treats servers, relatives and former partners with basic respect</li>
    <li>Handles frustration without frightening you</li>
    <li>Supports your friendships and goals, not competing with them</li>
    <li>Is honest about money, history and intentions</li></ul></div>
   <div class="wcard iv"><h3>A healthy relationship…</h3><ul class="ticks">
    <li>Lets you feel more like yourself, not less</li>
    <li>Ends disagreements with understanding, even without full agreement</li>
    <li>Lets you raise a concern without rehearsing it for days</li>
    <li>Has two people who both start plans, affection and repair</li>
    <li>Includes the people who matter to each of you</li>
    <li>Has already come through at least one real stress together</li>
    <li>Runs on calm trust rather than constant testing</li></ul></div>
  </div>
  <h3>Being chosen well</h3>
  <p>Choosing well is only half of the story. Becoming a person who is good to choose, someone reliable, honest and kind under pressure, is the
  other half, and it is entirely within your control. Read both lists again with yourself in mind. Where do you shine? Where would your partner,
  being honest and kind, say you still have growing to do?</p>
  <p>No one meets every item on these lists every day. What you are looking for is a direction of travel: two people who mostly move toward
  these qualities, and who can talk honestly about it when they fall short.</p>
  <div class="try"><h4>Try this</h4>Complete the health check on page {{ws2}} on your own, and notice where you hesitate. The hesitations are often the most useful part.</div>''',
     toc=(2, '4', 'Signs of a healthy partner and relationship'))

page(head(PART[2], 'Chapter 5', 'Red flags you should never explain away',
          'Love makes us generous interpreters. That is a beautiful quality, until it leads us to explain away behavior that is genuinely harmful.') + '''
  <p>Every relationship has friction. A red flag is something different: a pattern in which one person gains power over the other, or in which
  your safety, dignity or freedom shrinks over time. These patterns often begin subtly and are easily mistaken for intensity, protectiveness
  or devotion. This list is not meant to make you suspicious of ordinary human flaws. It is meant to help you name things clearly, because
  naming is the first step toward protecting yourself.</p>
  <ul class="flag">
   <li><b>Control.</b> Decides what you wear, where you go or whom you see; makes rules for you that do not apply to them.</li>
   <li><b>Isolation.</b> Discourages or undermines your friendships and family ties until they are the only person you can turn to.</li>
   <li><b>Jealousy presented as love.</b> Constant checking of your phone or location, accusations, anger when you spend time with others.</li>
   <li><b>Contempt.</b> Mockery, name-calling, eye-rolling or disgust, especially in private. Researchers who study couples, most notably
    John and Julie Gottman, describe contempt as one of the strongest warning signs a relationship can show.</li>
   <li><b>Financial control.</b> Keeps you from working or earning, hides money, demands every receipt, or runs up debt in your name.</li>
   <li><b>Pressure and punishment.</b> Sulking, threats or prolonged silence to get their way; making you afraid to say no.</li>
   <li><b>Any violence or threat of violence.</b> Pushing, grabbing, blocking a doorway, breaking things, hurting pets, or threatening to harm
    you or themselves. This is never a normal part of love, and it is never your fault.</li></ul>
  <p>If you recognize your relationship here, please know that you do not have to sort it out alone. A wedding does not cure these patterns;
  more often it deepens them, because leaving becomes harder. Talk with someone you trust, and consider speaking confidentially with a trained
  advocate who can help you think through your options and your safety. Couples counseling is generally not recommended where there is abuse;
  a domestic violence advocate or an individual counselor is a safer place to begin.</p>
  <div class="help"><h4>If you feel unsafe</h4>In the US, the <b>National Domestic Violence Hotline</b> is free, confidential and available
  24 hours a day: call <b>1-800-799-7233</b> or text <b>START</b> to <b>88788</b>. If you are in immediate danger, <b>call 911</b>.
  If someone may be monitoring your phone or computer, reach out from a device they cannot access.</div>''',
     toc=(2, '5', 'Red flags, and your safety'), key='safety')

# ---------------------------------------------------------------- PART 3
page(head(PART[3], 'Chapter 6', 'Speak to be understood, listen to understand',
          'Most couples do not drift apart for lack of love. They drift for lack of feeling understood, one small conversation at a time.') + '''
  <p>Communication is the habit that carries every other habit in this book. It is also the one most of us believe we already have. We tend to
  judge ourselves by our intentions and our partners by their impact, which is how two people can leave the same conversation each certain
  that the other was unreasonable.</p>
  <h3>Speak to be understood</h3>
  <p>Speaking to be understood is different from speaking to be right. It means choosing words your partner can actually take in.</p>
  <ol class="moves">
   <li><b>Lead with what you feel and need, not a verdict on their character.</b> “I felt left out when plans were made without me, and I’d
    like us to decide together” lands very differently from “You never think about me.”</li>
   <li><b>Raise one issue at a time.</b> Bundling every frustration into one conversation almost guarantees that none of them is resolved.</li>
   <li><b>Choose your moment.</b> Hard topics go better when you are both fed, rested and not rushing out the door. “Can we talk about this
    tonight after dinner?” is a perfectly loving sentence.</li>
   <li><b>Say the generous thing too.</b> Pair a concern with real appreciation, not as a sweetener, but because both are true.</li></ol>
  <h3>Listen to understand</h3>
  <p>Listening is not waiting for your turn. It is the effort to see the situation from inside your partner’s experience, especially when you
  see it differently. A simple sequence helps: let them finish; reflect back what you heard (“So it sounds like you felt…”); ask whether you
  got it right; and only then offer your own view. The heat often drains out of a conversation the moment someone feels accurately heard.</p>
  <p>It also helps to ask, early, what kind of response your partner is hoping for. “Do you want my ideas, or would you like me to just
  listen?” may be one of the most useful questions in marriage. It saves you from solving problems your partner only needed to say out
  loud, and it tells them that you care about what they need, not just about being helpful.</p>
  <div class="try"><h4>Try this</h4>This week, in one ordinary conversation, reflect back what your partner said before you respond. Notice
  how the conversation changes, and how you feel afterward.</div>''',
     toc=(3, '6', 'Speak to be understood, listen to understand'))

page(head(PART[3], 'Chapter 7', 'How to disagree well',
          'The goal of conflict in a marriage is not to win. It is to end up closer to the truth and closer to each other.') + '''
  <p>Every couple disagrees. Healthy couples are not the ones who never argue; they are the ones who argue in ways that protect the
  relationship while the disagreement is being worked out. Some differences will be resolved. Many, about tidiness, sociability, spending or
  punctuality, will simply be managed for a lifetime, and that is normal. The aim is to keep talking about them with goodwill.</p>
  <p>The Gottmans describe four patterns that tend to predict trouble when they become habits. Each has an antidote you can practice.</p>
  <table class="horse"><tr><th>Pattern</th><th>What it sounds like</th><th>What to try instead</th></tr>
   <tr><td>Criticism</td><td>“You’re so selfish.”</td><td>A gentle start: “I’m upset about…, and I need…”</td></tr>
   <tr><td>Contempt</td><td>Sarcasm, mockery, eye-rolling</td><td>A habit of appreciation and respect</td></tr>
   <tr><td>Defensiveness</td><td>“Well, you do it too.”</td><td>Own even a small part of the problem</td></tr>
   <tr><td>Stonewalling</td><td>Going silent or walking away</td><td>Ask for a break, calm your body, then come back</td></tr></table>
  <h3>Ground rules worth agreeing on now</h3>
  <ul class="ticks">
   <li><b>Either of us can call a pause</b> of at least twenty minutes. Whoever asks for it is responsible for coming back.</li>
   <li><b>No name-calling,</b> no threats to leave, and no using old wounds as weapons.</li>
   <li><b>We keep our fights between us,</b> not in front of family, in group chats or on social media.</li>
   <li><b>We look for repair, not just resolution:</b> “I’m sorry I raised my voice.” “Can we start again?” “I’m on your side.”</li>
   <li><b>If the same argument keeps returning unchanged,</b> we will ask for help rather than wait for it to wear us down.</li></ul>
  <p>A pause is not avoidance. When we feel flooded, with a racing heart and narrowing thoughts, we lose access to our best listening and
  reasoning. Stepping away to calm down, and doing something genuinely soothing rather than rehearsing your case, returns both of you to
  your better selves. Then you finish the conversation.</p>
  <p>Repair is the quiet skill underneath all of this. Every couple says things they regret. What matters is how quickly and sincerely they
  reach back toward each other: a softer tone, a touch on the arm, a moment of humor, a plain apology. A marriage with frequent, accepted
  repairs can survive a great many imperfect conversations.</p>''',
     toc=(3, '7', 'How to disagree well'))

page(head(PART[3], 'Chapter 8', 'Appreciation and closeness',
          'Love is sustained less by grand gestures than by small, frequent signals that say: I see you, and I am glad you are here.') + '''
  <h3>Daily appreciation</h3>
  <p>Early in a relationship, admiration comes easily. Over time, familiarity can make us experts at noticing what our partner does wrong and
  strangely blind to what they do right. Appreciation is the habit that corrects that drift.</p>
  <p>The most effective appreciation is specific. “Thanks for everything” is pleasant. “Thank you for handling the call with the landlord; I
  know you were dreading it” tells your partner you noticed the actual effort. Aim for one specific thank-you a day. It takes seconds, costs
  nothing, and over months it changes the emotional weather of a home.</p>
  <p>Appreciation also means respecting who your partner is, not only what they do: their patience with your mother, their humor, the way
  they show up for their friends. Saying these things aloud, and sometimes in front of others, builds a reserve of goodwill that you will
  both draw on in harder seasons.</p>
  <h3>Affection and closeness</h3>
  <p>Closeness is built in many small ways: a real hug hello, a hand on the shoulder in passing, sitting side by side instead of across the
  room, laughing at the same thing. These moments tell the body what words tell the mind, that you are safe with each other.</p>
  <p>People give and receive affection differently, shaped by temperament and by the homes they grew up in. One partner feels most loved
  through touch, another through time together, kind words or practical help. Rather than guessing, ask: “What makes you feel close to me?”
  and “What helps most when you’ve had a hard day?” Then keep asking, because the answers change with the seasons of life.</p>
  <p>Physical intimacy is a private and meaningful part of married closeness, and it deserves the same honest, respectful conversation as
  everything else: hopes, comfort, timing and consent, which matters inside marriage just as it does outside it. If this is hard to talk
  about, a qualified counselor or a trusted doctor can help you both.</p>
  <div class="pull">Appreciation is not flattery. It is the discipline of noticing what is already good, and saying so.</div>
  <div class="try"><h4>Try this</h4>Start the 30-day appreciation tracker on page {{ws5}}: one specific thank-you each day, one box each day.
  Do not announce it. Just notice what changes.</div>''',
     toc=(3, '8', 'Appreciation and closeness'))

page(head(PART[3], 'Chapter 9', 'Sharing the load, and two careers',
          'Fairness at home is not about splitting every task down the middle. It is about both partners feeling that the life you are building rests on both of you.') + '''
  <h3>Sharing the load at home</h3>
  <p>Running a home involves two kinds of work. There is the visible work: cooking, cleaning, laundry, repairs. And there is the less visible
  work of noticing, remembering and planning: knowing the dentist appointment is due, the birthday gift needs buying, the milk is almost gone.
  This second kind, often called the mental load, is easy to overlook because it happens inside one person’s head. When it falls mostly on
  one partner, resentment tends to follow, even if the visible chores look evenly shared.</p>
  <p>The healthiest approach is to make the work visible and then decide together. List the recurring tasks of your household, including
  the thinking behind them, and notice who carries each one now. Then share <i>whole</i> tasks rather than pieces: the person who owns
  meals plans them, shops for them and cooks them, rather than waiting to be told what to buy. Revisit the arrangement whenever life
  changes, with a new job, a move, a baby or an illness, because a fair split in one season can become unfair in the next.</p>
  <h3>Two careers, one marriage</h3>
  <p>Many marriages today include two working adults, often with different hours, incomes and ambitions. That brings real freedom and real
  logistical strain. These questions are worth answering before you need them:</p>
  <ul class="ticks">
   <li>How will we decide when our opportunities conflict, such as a promotion that requires a move?</li>
   <li>What does each of us need to protect: time to study, to travel for work, to rest?</li>
   <li>How will we carry the seasons when one career demands much more than the other?</li>
   <li>If one of us steps back from paid work, for children, caregiving or study, how will we honor that choice and keep that partner
    financially secure?</li></ul>
  <p>No single answer fits every couple. Some take turns leading; some decide case by case. What matters is that neither career is treated as
  the “real” one by default, and that the partner who earns less, for whatever reason, is never treated as the junior partner in the marriage.</p>
  <div class="example"><h4>An example (illustrative)</h4>A couple both work full time. She has been quietly tracking every bill, appointment and
  birthday, and feels tired without knowing why. When they list the household’s invisible tasks together, he takes full ownership of bills
  and car care, including remembering them. The chores did not shrink, but the resentment did.</div>''',
     toc=(3, '9', 'Sharing the load, and two careers'))

page(head(PART[3], 'Chapter 10', 'Family, in-laws and healthy boundaries',
          'When you marry, you gain a family. You also begin a new one, and its needs now come first.') + '''
  <p>Family can be one of the great gifts of marriage: more people to love, more traditions to enjoy, more support in hard times. It can also
  be a source of steady tension, especially in the early years while everyone adjusts to a new shape. Parents who were once at the center of
  their child’s life must make room. Siblings must learn a new name in the family story. And you must learn how to belong without
  disappearing.</p>
  <p>A boundary is not a wall or a punishment. It is a clear statement of what you will and will not do, offered so that relationships can stay
  warm. “We’ll spend Christmas Eve with your family and Christmas morning at home this year” is a boundary. So is “We keep our finances
  between the two of us,” or “Please call before you stop by.” Boundaries said kindly and kept consistently are a gift to everyone, because
  they replace guessing and hurt feelings with clarity.</p>
  <h3>Principles that serve most couples</h3>
  <ol class="moves">
   <li><b>Each partner speaks to their own family.</b> If a parent oversteps, their own child is usually the right person to say so. It is
    kinder, and it is more likely to be heard.</li>
   <li><b>Decide together, then stand together.</b> Disagree in private if you must, but do not let relatives become a third vote in your
    marriage.</li>
   <li><b>Keep private things private.</b> Venting to family about your spouse can leave them holding a grudge long after you have forgiven.</li>
   <li><b>Honor what is good.</b> Sincere gratitude toward your partner’s family makes boundaries far easier to hear.</li>
   <li><b>Be curious about differences.</b> Families have their own customs around holidays, food, faith, money and noise. Curiosity goes
    further than comparison.</li></ol>
  <p>If your families differ in faith, culture or expectations, talk early about which traditions you want to carry forward and how you will
  respond to pressure from either side. Many couples create something new from both inheritances, and their children later treasure it.
  These conversations are much gentler before the first holiday than in the middle of it.</p>
  <div class="ask"><h4>Talk about it together</h4><ul>
   <li>Which of our family traditions do we each want to keep?</li>
   <li>How often do we expect to see each family, and how will we handle the holidays?</li>
   <li>What topics are private to our marriage, and how will we say so kindly?</li></ul></div>''',
     toc=(3, '10', 'Family, in-laws and healthy boundaries'))

page(head(PART[3], 'Chapter 11', 'Phones, social media and hard seasons',
          'Two quieter tests of a modern marriage: staying present in a distracted world, and staying on the same side when life gets hard.') + '''
  <h3>Phones and social media in 2027</h3>
  <p>Your marriage will live alongside a device designed to capture attention, and it is very good at its job. Phones bring real gifts: easy
  contact through the day, shared calendars, photos of ordinary moments. They also make it easy to be together without being present, to
  compare your real marriage with other people’s edited ones, and to slip into habits of checking that slowly erode trust. A few agreements
  are worth making early:</p>
  <ul class="ticks">
   <li><b>Phone-free times and places,</b> such as meals, the first minutes after you see each other, and perhaps the bedroom.</li>
   <li><b>What stays between you.</b> Ask before posting photos or stories that involve your partner, and agree on what is private.</li>
   <li><b>What privacy means to each of you.</b> Some couples share passwords and locations; others do not. Either can be healthy when it is
    mutual and freely chosen. Demanding access or checking constantly is a sign of mistrust, not closeness.</li>
   <li><b>Online friendships and conversations</b> that would trouble your partner if they saw them.</li>
   <li><b>Comparison.</b> The couples you see online are sharing their best moments, not their whole marriages.</li></ul>
  <h3>Staying a team in hard seasons</h3>
  <p>Every marriage meets difficulty: job loss, illness, grief, infertility, money worries, a family crisis, or simply a long stretch of
  exhaustion. Hard seasons do not test whether you love each other. They test whether you can stay on the same side while the ground moves.</p>
  <p>What helps most is remembering that the problem is the opponent, not your partner. Say it aloud if you need to: “It’s us against this,
  not you against me.” Lower your expectations of each other for a while, and raise your kindness. Keep small rituals alive, a morning
  coffee, an evening walk, a goodnight, because they remind you who you are together when everything else feels uncertain. And accept help:
  from friends, from family, from your faith community if you have one, and from professionals. Asking for support is not a sign that a
  marriage is failing. It is part of how strong marriages survive.</p>
  <div class="pull">Say it aloud when you need to: “It’s us against this, not you against me.”</div>''',
     toc=(3, '11', 'Phones, social media and hard seasons'))

# ---------------------------------------------------------------- PART 4
page(head(PART[4], 'Chapter 12', 'Talking about money before marriage',
          'Money conversations are rarely only about money. They are about security, freedom, fairness and fear, and they go best before you are under pressure.') + '''
  <p>Many couples find it easier to talk about almost anything than about money. Yet money touches nearly every decision a marriage makes:
  where you live, how you rest, whether you can help family, when you can stop working. Talking about it openly, early and without judgment is
  one of the kindest things you can do for your future selves. The conversations below are not financial advice; they are a way to make sure
  nothing important stays unspoken.</p>
  <div class="two">
   <div class="wcard"><h3>Debts and obligations</h3><p style="font-size:11.8px;margin:0">Student loans, credit cards, car loans, money owed to or
    by family, and any support you give to others. Share the whole picture, including credit scores if you know them.</p></div>
   <div class="wcard"><h3>Spending and saving styles</h3><p style="font-size:11.8px;margin:0">One of you may find security in saving and the other
    joy in spending on experiences. Neither is a moral failing. Talk about what money meant in each of your homes growing up.</p></div>
   <div class="wcard"><h3>Goals</h3><p style="font-size:11.8px;margin:0">A home, travel, study, a business, helping parents, giving, retiring early. Which goals
    are shared, which are individual, and which come first?</p></div>
   <div class="wcard"><h3>Day-to-day organization</h3><p style="font-size:11.8px;margin:0">Who pays which bills, how you track spending, and how much
    each of you can spend without checking in first.</p></div>
  </div>
  <h3>Joint, separate or both?</h3>
  <p>There is no single right structure. Some couples pool everything because it reflects how they see their partnership. Others keep
  separate accounts and contribute to shared costs, often in proportion to income. Many choose a blend: a joint account for shared bills and
  goals, plus individual accounts that give each person some independence. What matters is that the arrangement is transparent, agreed by
  both of you, and protective of both of you, especially of a partner who earns less or steps away from paid work for a time.</p>
  <p>Whatever you choose, both spouses should know where the accounts are, what the household owes and owns, and how to manage the finances
  alone if they ever had to. Shared financial knowledge is a form of respect, and a form of safety. For questions about taxes, legal
  arrangements such as prenuptial agreements, or major investments, speak with a qualified professional.</p>
  <div class="try"><h4>Try this</h4>Worksheet 3 on page {{ws3}} walks you through a first money conversation. Choose a calm afternoon and agree
  beforehand that the goal is understanding, not winning.</div>''',
     toc=(4, '12', 'Talking about money before marriage'))

page(head(PART[4], 'Chapter 13', 'Home, children and the shape of your future',
          'You do not need your whole future mapped out. You do need to know whether you are walking toward the same horizon.') + '''
  <p>Some of the deepest disappointments in marriage come from hopes that were never spoken aloud. One partner pictured a city apartment and the
  other a house near family. One assumed children would come soon; the other assumed later, or not at all. These are not details to be settled
  by default. They are conversations to have with honesty and patience, ideally more than once, because people’s hopes can shift.</p>
  <p>The questions below are not a test, and you may not have answers to all of them yet. What you are listening for is whether you can talk
  about them openly, and whether your hopes are broadly compatible.</p>
  <div class="two">
   <div class="wcard iv"><h3>Home</h3><ul class="ticks">
    <li>Where do we want to live in the next five years, and why?</li>
    <li>How close do we want to be to our families?</li>
    <li>Should our home feel lively and open, or quiet and private?</li>
    <li>Rent or buy, and when? What would we trade to afford it?</li>
    <li>How does each of us recharge, and what space does that need?</li>
    <li>Pets, guests, a home office: what matters to each of us?</li></ul></div>
   <div class="wcard"><h3>Children and family</h3><ul class="ticks">
    <li>Does each of us want children? How strong, and how firm, is that wish?</li>
    <li>If so, roughly when, and how many might we hope for?</li>
    <li>How would we feel about adoption, fostering or other paths?</li>
    <li>How were we raised, and what would we keep or change?</li>
    <li>If faith or culture matters to us, how would we share it with children?</li>
    <li>How would we share the care of children, or of aging parents?</li></ul></div>
  </div>
  <h3>When you discover a real difference</h3>
  <p>If you find a genuine gap, particularly about whether to have children, take it seriously. It is one of the few disagreements that cannot
  be split down the middle. Talk it through fully, give it time, and consider asking a counselor to help you both hear each other. Facing it
  now is far kinder than hoping it will resolve itself after the wedding.</p>
  <p>Smaller differences, such as city or suburb, or two children or three, are usually workable when both partners feel heard. The question
  to ask is not “Who gets their way?” but “What future could we both be glad to wake up in?” You will find the answer easier to reach when
  each of you knows the <i>reasons</i> behind the other’s hopes, not just the hopes themselves.</p>''',
     toc=(4, '13', 'Home, children and the shape of your future'))

# ---------------------------------------------------------------- PART 5
convos = [
 ('Why we are marrying', 'What do we each hope marriage will give us, and what do we hope to give?'),
 ('Our values', 'What matters most to each of us, and where do our values differ?'),
 ('Our families', 'What did we learn about marriage growing up, and what will we keep or change?'),
 ('How we handle conflict', 'What happens to each of us under stress, and what are our ground rules?'),
 ('Money', 'Debts, savings, spending styles, goals, and how we will organize our finances.'),
 ('Work and ambition', 'How our careers fit together, and how we will decide when they conflict.'),
 ('Home and daily life', 'Where we will live, how we will share the household, and what home should feel like.'),
 ('Children', 'Whether, when and how, and the kind of parents we would hope to be.'),
 ('Faith, meaning and traditions', 'What we believe or practice, and how we will honor it together.'),
 ('Friends, family and boundaries', 'How we will protect our marriage while staying close to the people we love.'),
 ('Closeness and affection', 'What helps each of us feel loved, close and respected.'),
 ('Hard times', 'How we will support each other through illness, loss or crisis, and when we will ask for help.'),
]
cg = ''.join(f'<div><i>{i + 1}</i><b>{a}</b>{b}</div>' for i, (a, b) in enumerate(convos))
page(head(PART[5], 'Chapter 14', 'Twelve conversations before “I do”',
          'These are the conversations that quietly shape a marriage. Having them now will not make your marriage problem-free, but it will mean fewer surprises and deeper trust.') + f'''
  <p>Spread them over several weeks rather than one marathon evening. Have them somewhere comfortable, with phones away and no pressure to agree
  on everything. Understanding comes first; decisions can follow. You will find that some conversations take ten minutes and others take
  several attempts. Both are normal, and returning to a hard topic is a sign of commitment, not failure.</p>
  <div class="convos">{cg}</div>
  <p style="margin-top:12px">Listen for two things as you go. First, are your answers broadly compatible? Second, and just as important, how
  does it feel to talk about them? A couple who can discuss difficult subjects with patience and respect has a great advantage, even where
  they still disagree.</p>
  <div class="try"><h4>Try this</h4>Use the checklist on page {ref('ws4')} to track which conversations you have had, which need more time, and
  what you agreed.</div>''',
     toc=(5, '14', 'Twelve conversations before “I do”'))

page(head(PART[5], 'Chapter 15', 'Premarital counseling and a wedding-season peace plan',
          'The wedding is one day. The marriage is the point. Protect it while you plan.') + '''
  <h3>Why premarital counseling is worth considering</h3>
  <p>Premarital counseling, sometimes called premarital education or preparation, is offered by licensed counselors, many faith communities
  and some community organizations. Choosing it is not a sign that something is wrong. It is closer to a careful check before a long
  journey: a structured time to work through the subjects in this book with a trained guide who may notice what you miss.</p>
  <p>A good program often includes an assessment of your strengths and growth areas, practice with communication and conflict skills, and
  guided conversations about money, family and expectations. If you share a faith, a faith-based program may feel natural. If you do not, or
  if you come from different traditions, a licensed counselor offers neutral ground. Either way, choose someone qualified with whom you both
  feel comfortable. In some US states, completing a premarital course can also lower the cost of a marriage license; check your local rules.</p>
  <h3>A wedding-season peace plan</h3>
  <p>Planning a wedding can be joyful. It can also be one of the most demanding projects a couple has taken on together, with money, family
  expectations and hundreds of decisions in play. How you treat each other while you plan is a preview of how you will make shared decisions
  for years to come, so it is worth planning the peace as carefully as the party.</p>
  <div class="peace">
   <div><b>Agree on the big three first</b>Budget, guest count and the feeling you want the day to have. Let them guide every smaller choice.</div>
   <div><b>Hold a weekly planning hour</b>So that wedding talk does not swallow every evening and every phone call.</div>
   <div><b>Keep one wedding-free date a week</b>Talk about anything except the wedding. Remember why you are doing this.</div>
   <div><b>Welcome opinions, decide together</b>Listen graciously, then decide as a couple. Each partner speaks to their own family.</div>
   <div><b>Keep the budget honest</b>Beginning your marriage in serious debt for a single day is rarely worth it.</div>
   <div><b>Ask the anniversary question</b>When stress peaks, ask: will this matter on our tenth anniversary?</div>
  </div>
  <p style="margin-top:12px">On the day itself, something will go differently from the plan. It always does. Let it. Find your partner’s eyes
  at least once in the middle of it all, and remember that the promise you are making matters far more than how the day unfolds.</p>''',
     toc=(5, '15', 'Premarital counseling and a wedding-season peace plan'))

# ---------------------------------------------------------------- WORKSHEETS
WS = 'Worksheets'
rows5 = ''.join(f'<tr><td class="n">{i}</td><td></td><td></td></tr>' for i in range(1, 6))
nn = ''.join(f'<tr><td class="n">{i}</td><td></td><td></td></tr>' for i in range(1, 5))
page(f'''<div class="kick">Worksheet 1 of 7</div><h2>My values and non-negotiables</h2>
  <p class="wsintro">Complete this on your own first. Write what is true for you, not what sounds good. Your partner can fill in a copy
  separately; then compare and talk about what you notice.</p>
  <h3>My five core values</h3>
  <table class="ruled"><tr><th></th><th style="width:34%">Value</th><th>What it looks like in my everyday life</th></tr>{rows5}</table>
  <h3>My non-negotiables (three to five)</h3>
  <table class="ruled"><tr><th></th><th style="width:34%">Non-negotiable</th><th>Why it matters to me</th></tr>{nn}</table>
  <h3>Preferences I can hold loosely</h3>
  <table class="ruled"><tr><td style="height:.85in"></td></tr></table>
  <h3>One value of my partner’s I want to understand better</h3>
  <table class="ruled"><tr><td style="height:.7in"></td></tr></table>''',
     toc=(6, 'W1', 'My values and non-negotiables'), key='ws1')

stm = ['I feel more like myself in this relationship, not less.', 'We can disagree without fear, insults or contempt.',
       'My partner keeps their word in small things.', 'I feel free to see my friends and family.',
       'We both apologize and make repairs after conflict.', 'We can talk openly about money.',
       'I feel respected in private as well as in public.', 'We share the work of daily life fairly.',
       'My partner supports my goals, and I support theirs.', 'We have talked honestly about children and where we want to live.',
       'We laugh together often.', 'I trust my partner without needing to check up on them.',
       'Our families’ influence on us feels manageable.', 'I feel safe with my partner, physically and emotionally.']
sr = ''.join(f'<tr><td class="n">{i + 1}</td><td>{s}</td><td class="sc">1 2 3 4 5</td></tr>' for i, s in enumerate(stm))
page(f'''<div class="kick">Worksheet 2 of 7</div><h2>Relationship health check</h2>
  <p class="wsintro">Circle a number for each statement: 1 means “rarely true,” 5 means “consistently true.” There is no passing score. The
  point is to see your relationship clearly, celebrate its strengths and notice what needs attention.</p>
  <table class="ruled rate"><tr><th></th><th>Statement</th><th class="c">Rarely → Always</th></tr>{sr}</table>
  <div class="two" style="margin-top:14px"><div class="fill" style="height:1.15in"><b>What we are doing well</b></div>
   <div class="fill" style="height:1.15in"><b>What we would like to grow</b></div></div>
  <div class="note" style="margin-top:12px"><b>Please note:</b> a low score on safety, fear or freedom (statements 2, 4, 12 or 14) deserves
  attention, not a quick fix. Please read page {ref('safety')}, and reach out for confidential support if you need it.</div>''',
     toc=(6, 'W2', 'Relationship health check'), key='ws2')

mt = ['Take-home pay (monthly)', 'Savings', 'Debts (type and amount)', 'Credit score, if known', 'Regular support given to family or others', 'Money habits I am proud of', 'Money habits I want to change']
mr = ''.join(f'<tr><td class="lbl">{t}</td><td></td><td></td></tr>' for t in mt)
gr = ''.join('<tr><td></td><td></td><td></td><td></td></tr>' for _ in range(4))
page(f'''<div class="kick">Worksheet 3 of 7</div><h2>Our money talk</h2>
  <p class="wsintro">Fill this in together, at a calm moment. Honesty matters more than tidy numbers; estimates are fine. This is a
  conversation guide, not financial advice.</p>
  <h3>What we each bring</h3>
  <table class="ruled tight"><tr><th style="width:34%"></th><th style="width:33%">Me</th><th>My partner</th></tr>{mr}</table>
  <h3>Our shared goals</h3>
  <table class="ruled tight"><tr><th style="width:40%">Goal</th><th>Target date</th><th>Rough amount</th><th>Priority (1–3)</th></tr>{gr}</table>
  <h3>How we will organize our money</h3>
  <div class="opts"><span><span class="check"></span>All joint</span><span><span class="check"></span>All separate</span>
   <span><span class="check"></span>A blend: joint for shared costs, plus personal accounts</span></div>
  <table class="ruled tight"><tr><td class="lbl" style="width:50%">Each of us can spend without checking in, up to</td><td>$</td></tr>
   <tr><td class="lbl">Our regular money check-in will be on</td><td></td></tr>
   <tr><td class="lbl">The thing I most want you to understand about me and money</td><td style="height:.6in"></td></tr></table>''',
     toc=(6, 'W3', 'Our money talk'), key='ws3')

cr = ''.join(f'<tr><td class="n">{i + 1}</td><td class="lbl">{a}</td><td></td><td class="c"><span class="check"></span></td><td class="c"><span class="check"></span></td><td></td></tr>' for i, (a, _) in enumerate(convos))
page(f'''<div class="kick">Worksheet 4 of 7</div><h2>Our twelve conversations</h2>
  <p class="wsintro">Tick each conversation as you have it (Chapter 14 has a prompt for each). “Needs more time” is an honest and
  useful answer; come back to those. Note what you agreed so that you can revisit it on your first anniversary.</p>
  <table class="ruled"><tr><th></th><th style="width:28%">Conversation</th><th style="width:13%">Date</th><th class="c">Talked</th><th class="c">More time</th><th>What we agreed</th></tr>{cr}</table>
  <h3>The conversation that surprised us most</h3>
  <table class="ruled"><tr><td style="height:1in"></td></tr></table>''',
     toc=(6, 'W4', 'Our twelve conversations checklist'), key='ws4')

g30 = ''.join(f'<div><span>{d}</span></div>' for d in range(1, 31))
page(f'''<div class="kick">Worksheets 5 and 6 of 7</div><h2>Appreciation tracker and our vision</h2>
  <h3 style="margin-top:6px">30-day appreciation tracker</h3>
  <p class="wsintro" style="margin-bottom:6px">Each day, thank your partner for one specific thing, then jot a word or two in that day’s box.</p>
  <div class="grid30">{g30}</div>
  <h3 style="margin-top:14px">Our marriage vision statement</h3>
  <p class="wsintro" style="margin-bottom:8px">Answer these together, then combine your answers into a few sentences you would be glad to
  read on any anniversary. If faith is part of your life together, you may want to include it here.</p>
  <div class="two"><div class="fill" style="height:.9in"><b>Three words we want our marriage to be known for</b></div>
   <div class="fill" style="height:.9in"><b>How we want people to feel in our home</b></div>
   <div class="fill" style="height:.9in"><b>What we will do when things get hard</b></div>
   <div class="fill" style="height:.9in"><b>What we hope to give to others, together</b></div></div>
  <div class="fill lines" style="height:1.5in;margin-top:12px;padding-top:6px"><b style="background:#fff;display:inline-block;padding-right:6px">Our vision statement</b></div>''',
     toc=(6, 'W5–6', 'Appreciation tracker and marriage vision'), key='ws5')

page('''<div class="kick">Worksheet 7 of 7</div><h2>A letter to my future spouse</h2>
  <p class="wsintro">Write this in the weeks before your wedding. You might include what you love about your partner, what you promise,
  what you hope for your life together, and what you want them to remember on a hard day. Seal it, and open it together on your first
  anniversary.</p>
  <div class="lines" style="height:6.75in;margin-top:10px"></div>
  <p class="small" style="margin-top:10px">Signed ______________________________ &nbsp;&nbsp; Date ______________</p>''',
     toc=(6, 'W7', 'A letter to my future spouse'), key='ws7')

# ---------------------------------------------------------------- closing
page('''<div class="kick">Until we meet again</div><h2>Small habits, stronger love</h2>
  <p class="lead">If you have read this far, you already have what matters most: the willingness to prepare your heart, not only your wedding.</p>
  <p>You will not get everything right. No one does. There will be days when you say the wrong thing, forget the thank-you, or find an old
  pattern from childhood showing up uninvited. That is not failure; it is the ordinary material of a marriage. What counts is what you do next:
  the apology, the repair, the small habit picked up again.</p>
  <p>Come back to these pages during your first year, and again whenever life changes shape. Reread your vision statement on your anniversary.
  Open your letter. Notice how far you have come together.</p>
  <p>I wish you a beautiful wedding. More than that, I wish you a marriage in which both of you are seen, safe and still becoming.</p>
  <h3>Three habits to carry with you</h3>
  <ul class="ticks">
   <li><b>One specific thank-you, every day,</b> for as long as you are married.</li>
   <li><b>A gentle start and a willing pause,</b> whenever a conversation turns hard.</li>
   <li><b>A regular check-in</b> about money, family, plans and how each of you is really doing.</li></ul>
  <div class="ornament">✦ ✦ ✦</div>
  <div class="quote">“A good marriage is not something you find. It is something you build, one ordinary day at a time.”<span>Elena Brooks</span></div>
  <div class="legal"><b>Important.</b> This book offers general education about relationships. It is not counseling, and it is not medical or
  legal advice. Every relationship is different; please use your own judgment, and for serious problems seek a licensed counselor or another
  qualified professional. If you are in an abusive or unsafe relationship, contact the National Domestic Violence Hotline (US, free and
  confidential, 24/7): call 1-800-799-7233 or text START to 88788. In an emergency, call 911.<br><br>
  Elena Brooks is an AI-generated digital creator, and her stories and examples are fictional. © 2026 App Planet USA. All rights reserved.
  For personal use only; please do not copy, share or resell this book.</div>''')

# ---------------------------------------------------------------- contents page
parts = {1: 'Part 1 · Know yourself first', 2: 'Part 2 · Choosing and being chosen well',
         3: 'Part 3 · The habits of a wife in a modern marriage', 4: 'Part 4 · Money and the future',
         5: 'Part 5 · Before the wedding', 6: 'Worksheets to print and fill in'}
toc_html, last = '', None
for part, label, title, n in TOC:
    if part != last:
        toc_html += f'<div class="part">{parts[part]}</div>'
        last = part
    toc_html += f'<div class="row"><span class="t"><i>{label}</i>{title}</span><span class="dots"></span><span class="pg">{n}</span></div>'
toc_html += f'<div class="part">And finally</div><div class="row"><span class="t"><i>✦</i>Small habits, stronger love</span><span class="dots"></span><span class="pg">{len(P)}</span></div>'
P[TOC_INDEX] = P[TOC_INDEX].replace('{{TOC}}', f'''<div class="kick">Inside this book</div><h2>Contents</h2>
  <div class="toc"><div class="row"><span class="t"><i>✦</i>A letter before we begin</span><span class="dots"></span><span class="pg">2</span></div>{toc_html}</div>''')

html = ''.join(P)
for k, v in NUM.items():
    html = html.replace('{{' + k + '}}', str(v))
import re
assert not re.search(r'\{\{?[a-z]+[0-9]*\}\}?', html), 'unresolved reference'
open(os.path.join(D, 'plan.html'), 'w', encoding='utf-8').write(
    f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{TITLE}</title><style>{css}</style></head><body>{html}</body></html>')
print('pages', len(P))
