// Records the Help Center screen videos: the real studio on a simulated iPhone, in demo mode (no AI key, so nothing is charged).
// Run the studio locally first (see README.md in this folder), then: H=<studio home> OUT=<dir> node record.cjs [name ...]
const {chromium, devices} = require('playwright');
const fs = require('fs');
const BASE = process.env.BASE || 'http://localhost:8099/studio/';
const IMG = __dirname + '/../../../studio/img/';
const OUT = process.env.OUT || '.';
const EMAIL = 'demo@example.com';
const LEN = process.env.LEN ? JSON.parse(fs.readFileSync(process.env.LEN, 'utf8')) : {};   // {video: [seconds of words per step]}
const PAUSE = 1300;   // calm pause after every step, ms

// A tap shows a soft circle where the finger lands, so viewers can follow.
const TAP_CSS = `.tapdot{position:fixed;width:46px;height:46px;margin:-23px 0 0 -23px;border-radius:50%;background:rgba(37,99,235,.35);
  border:3px solid rgba(37,99,235,.9);pointer-events:none;z-index:99999;animation:tapdot .7s ease-out forwards}
  @keyframes tapdot{0%{transform:scale(.4);opacity:1}100%{transform:scale(1.4);opacity:0}}
  [aria-label^="Ask Sparky"]{display:none!important}`;   /* the floating helper button would cover buttons in the recordings */

async function helpers(p) {
  const wait = ms => p.waitForTimeout(ms);
  const show = async sel => { const l = p.locator(sel).first(); await l.scrollIntoViewIfNeeded({timeout: 4000}); await p.evaluate(() => window.scrollBy(0, -120)); await wait(500); return l; };
  const tap = async (sel, after = 900) => {
    const l = await show(sel); const bx = await l.boundingBox();
    if (bx) await p.evaluate(([x, y]) => { const d = document.createElement('div'); d.className = 'tapdot'; d.style.left = x + 'px'; d.style.top = y + 'px';
      document.body.appendChild(d); setTimeout(() => d.remove(), 800); }, [bx.x + bx.width / 2, bx.y + bx.height / 2]);
    await wait(350); await p.evaluate(() => { const t = document.getElementById('toast'); if (t) t.hidden = true; });   // a hint bubble can cover the button
    await l.click({timeout: 4000}); await wait(after);
  };
  const type = async (sel, text) => { const l = await show(sel); await l.click(); await l.fill(''); await l.pressSequentially(text, {delay: 38}); await wait(600); };
  // Taps the real "Add a photo" button and picks the file, like a person would.
  const upload = async (_sel, file) => {
    const btn = '#cPhoto';
    const [fc] = await Promise.all([p.waitForEvent('filechooser', {timeout: 5000}), tap(btn, 200)]);
    await fc.setFiles(IMG + file); await wait(1800); };
  const glide = async (y) => { await p.evaluate(y => window.scrollTo({top: y, behavior: 'smooth'}), y); await wait(1200); };
  const toCreate = async () => { await p.evaluate(() => document.getElementById('create').scrollIntoView({behavior: 'smooth'})); await wait(1400); };
  const goal = async id => { await toCreate(); await tap(`[data-goal="${id}"]`, 1200); };
  const result = async () => { await wait(4500); await show('#mine'); await wait(1800); };
  const realAddress = () => p.evaluate(() => { const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    for (let t; (t = w.nextNode());) t.nodeValue = t.nodeValue.replace(/https?:\/\/localhost:\d+\/studio\//g, 'https://sparkstudiosai.com/');
    for (const i of document.querySelectorAll('input,textarea')) i.value = i.value.replace(/https?:\/\/localhost:\d+\/studio\//g, 'https://sparkstudiosai.com/'); });
  return {p, realAddress, wait, show, tap, type, upload, glide, toCreate, goal, result};
}

const RESULT = {intro: 'cinematic.jpg', start: 'character3d.jpg', pic: 'illustration.jpg', edit: 'style-illus.jpg', life: 'video-real.mp4',
  video: 'video-real.mp4', talk: 'avatar2.mp4', photo: 'product-blue.jpg'};
const mid = (h, sel) => h.p.evaluate(x => document.querySelector(x).scrollIntoView({block: 'center'}), sel).then(() => h.p.waitForTimeout(400));   // Rocket: keep the field in the middle (picking a choice redraws the form)
const shown = {};
const START = {rocket: 'rocket.html'};   // flows that start on another page
// The Episode builder needs finished clips: three sample videos are added to the demo account for that recording only.
const EPI = {ep1aaaaaaaaa: 'video-real.mp4', ep2bbbbbbbbb: 'party-scene.mp4', ep3ccccccccc: 'avatar2.mp4'}, EPI_IDS = Object.keys(EPI);
Object.assign(shown, EPI);   // creation id -> sample file, so a creation looks the same in later recordings

// Each video is a list of steps: [the words Evie says, what happens on screen]. The recorder runs one step at a time and
// waits until her words for that step are finished plus a calm pause, so nothing is rushed (Joseph 2026-12-24: "long enough
// to do the full task ... not rushed ... we will have more beginners"). Never speed a recording up to fit.
const card = sel => `#tplBox .tpl:has([data-tpl="card"]) ${sel}`, prod = sel => `#tplBox .tpl:has([data-tpl="product"]) ${sel}`;
const FLOWS = {
  intro: [
    ['Welcome to Spark Studios! Let\'s make your very first creation together. It only takes a minute.', async h => { await h.toCreate(); }],
    ['On the left, tap Start here.', async h => { await h.tap('[data-t="start"]', 800); }],
    ['Now pick what you want to make. For this one, tap A picture from my words.', async h => { await h.tap('[data-goal="pic"]', 800); }],
    ['We fill in an example for you. Change the words to say what you want, the same way you would tell a friend.', async h => { await h.type('#cIdea', 'A girl and her puppy meet a friendly dragon in a sunny forest'); }],
    ['Look at the Create button. The price always shows right there, before anything is made.', async h => { await h.show('#cGo'); }],
    ['When you are happy, tap Create.', async h => { await h.tap('#cGo', 600); }],
    ['In a moment, your creation appears under Your creations.', async h => { await h.result(); }],
    ['Everything you make is saved here. Tap Download to keep it on your phone or computer.', async h => {
      await h.p.waitForSelector("#mine a:has-text('Download')", {timeout: 20000}).catch(() => {}); await h.show('#mine'); }],
    ['Need more credits? Tap the green Top up button.', async h => { await h.toCreate(); await h.tap('a.topup:visible', 1500); }],
    ['Pick an amount. There is no subscription, your credits never expire, and if a creation ever fails, your credits come right back.', async h => { await h.show('a.go'); }],
    ['That\'s it! You are ready to make something wonderful.', async h => {}],
  ],
  start: [
    ['New here? This is the easiest way to begin.', async h => { await h.toCreate(); }],
    ['On the left, tap Start here.', async h => { await h.tap('[data-t="start"]', 800); }],
    ['You see a list of things you can make, like a picture, a video, a holiday card, or ads for your business. Take your time and look through them.', async h => { await h.glide(900); await h.toCreate(); }],
    ['Tap the one you want. Let\'s tap A picture from my words.', async h => { await h.tap('[data-goal="pic"]', 800); }],
    ['An example is already filled in. Change it to what you want.', async h => { await h.type('#cIdea', 'A cute green dinosaur toy sitting on a shelf'); }],
    ['Check the price on the Create button, then tap Create.', async h => { await h.show('#cGo'); await h.wait(800); await h.tap('#cGo', 600); }],
    ['Your creation shows up under Your creations. You can always come back to Start here when you want to make something new.', async h => { await h.result(); }],
  ],
  pic: [
    ['Let\'s make a picture from your words. Tap Start here, then tap A picture from my words.', async h => { await h.goal('pic'); }],
    ['In the box, describe your picture. Say who or what is in it, where it is, and the feeling you want.', async h => { await h.type('#cIdea', 'A girl waving to her puppy in a flower meadow on a sunny day'); }],
    ['Next, pick a style. Each style changes the look, like a photo, a cartoon, or a painting.', async h => { await h.tap('#cStyles button:nth-child(3)', 800); }],
    ['Then pick a shape. Tall is best for phones, square for social posts, and wide for computer screens.', async h => { await h.tap('#cShapes button:nth-child(1)', 800); }],
    ['The price shows on the Create button. Tap Create.', async h => { await h.tap('#cGo', 600); }],
    ['Your picture appears under Your creations. Tap Download to keep it.', async h => { await h.result(); }],
    ['Not quite right? Change a few words in the box and tap Create again.', async h => { await h.toCreate(); await h.show('#cIdea'); }],
  ],
  edit: [
    ['You can change almost anything in a photo, just by asking. Tap Start here, then tap Change something in a photo.', async h => { await h.goal('fix'); }],
    ['Tap Add a photo, and choose the photo you want to change.', async h => { await h.upload('#cFile', 'style-photo.jpg'); }],
    ['In the box, say what to change. For example: turn this photo into a hand-painted Christmas card.', async h => { await h.type('#cIdea', 'Turn this photo into a hand-painted Christmas card'); }],
    ['Check the price on the Create button, and tap Create.', async h => { await h.tap('#cGo', 600); }],
    ['Your new picture appears under Your creations. Don\'t worry, your original photo is never changed.', async h => { await h.result(); }],
  ],
  life: [
    ['Let\'s bring a still photo to life. Tap Start here, then tap Bring a photo to life.', async h => { await h.goal('life'); }],
    ['Tap Add a photo, and choose your photo.', async h => { await h.upload('#cFile', 'video-poster.jpg'); }],
    ['In the box, describe the movement you want to see. For example: she smiles at her puppy.', async h => { await h.type('#cIdea', 'She smiles at her puppy as the dragon peeks out of the cave'); }],
    ['Pick how long the video should be.', async h => { await h.show('#lenBox'); }],
    ['Check the price on the Create button, and tap Create.', async h => { await h.tap('#cGo', 600); }],
    ['Videos take a few minutes to make. You can leave the page while it works, and it will be waiting under Your creations.', async h => { await h.result(); }],
  ],
  video: [
    ['You can make a video from just your words. On the left, tap Video.', async h => { await h.toCreate(); await h.tap('[data-t="video"]', 800); }],
    ['Describe the scene, and how things move in it.', async h => { await h.type('#cIdea', 'A girl and her puppy find a friendly dragon in a forest cave, slow camera move'); }],
    ['Choose One shot for a single scene, or Storyboard to have two or three shots in one clip.', async h => { await h.tap("#sbMode button:visible:has-text('Storyboard')", 1000); await h.tap("#sbMode button:visible:has-text('One shot')", 800); }],
    ['Check the price on the Create button, and tap Create.', async h => { await h.tap('#cGo', 600); }],
    ['Videos take a few minutes. You can leave the page, and your video will be waiting under Your creations.', async h => { await h.result(); }],
  ],
  talk: [
    ['A talking photo makes a face photo say your words out loud. Tap Start here, then tap A talking photo.', async h => { await h.goal('talk'); }],
    ['Tap Add a photo, and choose a clear photo of a face, looking at the camera.', async h => { await h.upload('#cFile', 'avatar2-poster.jpg'); }],
    ['Type the words you want them to say.', async h => { await h.type('#cIdea', 'Hi everyone! Thanks for stopping by. Have a wonderful day!'); }],
    ['Pick a voice. Tap Hear this voice to listen to it first.', async h => { await h.show('#voiceBox'); await h.tap('#voicePlay', 1500); }],
    ['Check the price on the Create button, and tap Create.', async h => { await h.tap('#cGo', 600); }],
    ['Your talking photo appears under Your creations. Please only use photos of yourself, or of people who said yes.', async h => { await h.result(); }],
  ],
  voice: [
    ['Let\'s make a voiceover. Tap Start here, then tap A voiceover or a song.', async h => { await h.goal('voice'); }],
    ['Type the words you want spoken.', async h => { await h.type('#cIdea', 'Welcome to our shop. Everything is handmade with love.'); }],
    ['Pick a voice from the list. You can tap Hear this voice to listen first.', async h => { await h.show('#voiceBox'); }],
    ['For a song instead, describe the music and the mood, like: a happy birthday song with guitar.', async h => { await h.show('#cIdea'); }],
    ['Check the price on the Create button, and tap Create.', async h => { await h.tap('#cGo', 600); }],
    ['When it is ready, play it or download it from Your creations.', async h => { await h.result(); }],
  ],
  photo: [
    ['You can make a blurry photo sharper, or remove its background. Tap Start here, then tap Make a photo sharper.', async h => { await h.goal('sharp'); }],
    ['Tap Add a photo, and choose your photo.', async h => { await h.upload('#cFile', 'product-blue.jpg'); }],
    ['No words are needed. Check the price on the Create button, and tap Create.', async h => { await h.tap('#cGo', 600); }],
    ['Your sharper photo appears under Your creations. To remove a background, pick Remove a background instead, and do the same steps.', async h => { await h.result(); }],
  ],
  chars: [
    ['Want the same person, pet, or place in many pictures? Save it once. On the left, tap Image.', async h => { await h.toCreate(); await h.tap('[data-t="image"]', 800); }],
    ['Scroll down to your Brand Vault, where your characters, places and things are saved.', async h => { await h.show('#charBox'); }],
    ['Tap plus Character. Add a clear photo, and give it a name.', async h => { await h.tap('#charAdd', 1500); }],
    ['From now on, tap the character before you create, or use its name in your words, and it keeps the same look in every picture.', async h => { await h.show('#charBox'); }],
  ],
  biz: [
    ['Let\'s make a professional photo of your product. Tap Start here, then tap A product photo for my business.', async h => { await h.goal('biz'); }],
    ['Tap Use this.', async h => { await h.tap(prod('[data-tpl="product"]'), 1200); }],
    ['Tap Add a photo, and choose a clear photo of your product.', async h => { await h.upload('#cFile', 'product-blue.jpg'); }],
    ['Check the price on the Create button, and tap Create.', async h => { await h.tap('#cGo', 600); }],
    ['Your product photo appears under Your creations, on a clean, professional background, ready for your store.', async h => { await h.result(); }],
  ],
  card: [
    ['Let\'s make a holiday card with your names on it. Tap Start here, then tap A holiday or greeting card.', async h => { await h.goal('card'); }],
    ['Pick the holiday from the list.', async h => { await h.show(card('[data-tf="hol"]')); }],
    ['Type who the card is to.', async h => { await h.type(card('[data-tf="to"]'), 'Grandma and Grandpa'); }],
    ['And type who it is from.', async h => { await h.type(card('[data-tf="from"]'), 'the Johnson family'); }],
    ['Tap Use this. Your words are filled in for you.', async h => { await h.tap(card('[data-tpl="card"]'), 1500); }],
    ['Check the words and the price on the Create button, and tap Create.', async h => { await h.tap('#cGo', 600); }],
    ['Your card appears under Your creations. Download it, and share it by text or email, or print it.', async h => { await h.result(); }],
  ],
  kit: [
    ['Let\'s set up your business look: a digital business card, plus a matching letterhead and envelope. Tap Start here, then tap Your Business starts here.', async h => { await h.goal('brand'); }],
    ['Type your business name, your name, and your title.', async h => { await h.type('[data-kf="business"]', 'Smith Family Realty'); await h.type('[data-kf="name"]', 'Dana Smith'); await h.type('[data-kf="title"]', 'Owner and Broker'); }],
    ['Add your phone number, the email you want on your card, and your website.', async h => { await h.type('[data-kf="phone"]', '(404) 555-0123'); await h.type('[data-kf="website"]', 'smithrealty.com'); }],
    ['Add your business address. A slogan is optional.', async h => { await h.type('[data-kf="address"]', '120 Main St, Atlanta, GA'); }],
    ['Add your social media, like Instagram, TikTok, or YouTube. Each one becomes a button on your digital card.', async h => { await h.type('[data-kf="instagram"]', '@smithrealty'); await h.type('[data-kf="tiktok"]', '@smithrealty'); await h.type('[data-kf="youtube"]', '@SmithHomes'); }],
    ['Pick your two brand colors. If you have a logo or a headshot, you can add them too.', async h => { await h.show('[data-kf="c1"]'); await h.wait(1200); await h.show('#kfLogo'); }],
    ['When everything looks right, tap the button at the bottom. You see the price first, and you confirm before anything is made.', async h => { await h.show('#kfGo'); }],
    ['Your letterhead and envelope are ready right away under Your creations. Your digital card is designed for you, checked by a real person, and emailed to you, usually in one to two days.', async h => { await h.show('#kfGo'); }],
  ],
  book: [
    ['You can make kids\' picture books, coloring books, novels, and book covers. Tap Start here, then tap A kids\' book or coloring book.', async h => { await h.goal('book'); }],
    ['Pick the kind of book. Let\'s tap Coloring book.', async h => { await h.tap('[data-bk="coloring"]', 1000); }],
    ['Type the book title, and the author name you want on the cover.', async h => { await h.type('#bkTitle', 'Ocean Friends to Color'); await h.type('#bkAuthor', 'Dana Smith'); }],
    ['Tell us what the book is about. A few words are enough.', async h => { await h.type('#bkAbout', 'Friendly sea animals for little kids: dolphins, turtles, an octopus and a whale.'); }],
    ['Choose who it is for.', async h => { await h.show('#bkAudience'); }],
    ['Then tap Make it. You see the price on the button before anything is made.', async h => { await h.show('#bkGo'); }],
    ['In a few minutes, your pages and a print-ready file show up under Your creations. Print them at home, or sell your book on Amazon.', async h => { await h.show('#bkGo'); }],
  ],
  apps: [
    ['You can use Spark Studios right inside ChatGPT or Claude.', async h => { await h.toCreate(); }],
    ['On the left, tap More tools.', async h => { await h.tap('#moreTog', 1000); }],
    ['Then tap Available MCPs.', async h => { await h.tap('#mcpTab', 300); await h.realAddress(); }],
    ['Follow the steps on the screen to connect your account. You only do this once.', async h => { await h.wait(500); }],
    ['After that, just ask in the chat. It tells you the price, and it always asks you before it makes anything.', async h => {}],
  ],
  credits: [
    ['Your balance always shows at the top of the studio, in green.', async h => { await h.p.evaluate(() => window.scrollTo({top: 0, behavior: 'smooth'})); await h.wait(800); }],
    ['To add credits, tap the green Top up button.', async h => { await h.toCreate(); await h.tap('a.topup:visible', 1500); }],
    ['Pick an amount, and pay safely by card. There is no subscription, and your credits never expire.', async h => { await h.show('a.go'); }],
    ['And if a creation ever fails, its credits come back to you automatically.', async h => {}],
  ],
  creations: [
    ['Everything you make is saved for you under Your creations.', async h => { await h.show('#mine'); }],
    ['Tap a picture or video to see it bigger.', async h => { await h.show('#mine'); }],
    ['Tap Download to save it to your phone or computer.', async h => { await h.show("#mine a:visible:has-text('Download')"); }],
    ['Archive hides a creation you don\'t need to see, and Delete removes it for good.', async h => { await h.show("#mine button:visible:has-text('Archive')"); }],
  ],
  vault: [
    ['Want your character or product to look the same every time? Save it in your Brand Vault. On the left, tap Image.', async h => { await h.toCreate(); await h.tap('[data-t="image"]', 800); }],
    ['Scroll down to your Brand Vault.', async h => { await h.show('#charBox'); }],
    ['Tap plus Product, and add a clear photo of your product. Give it a name.', async h => {
      const [fc] = await Promise.all([h.p.waitForEvent('filechooser', {timeout: 5000}), h.tap('#prodAdd', 200)]);
      await fc.setFiles(IMG + 'product-blue.jpg'); await h.wait(1500); await h.show('#charBox'); }],
    ['You can add characters and your logo the same way.', async h => { await h.show('#charBox'); }],
    ['Tap Brand colors to save your colors, then tap Save.', async h => { await h.tap('#brandEd', 1000); await h.show('#brSave'); }],
    ['Now, before you create, tap an item in your vault, and it keeps the same look in every picture and ad.', async h => { await h.show('#charBox'); }],
  ],
  adpack: [
    ['Need ads for your product? You can get a whole pack at once. Tap Start here, then tap A pack of ads for my product.', async h => { await h.goal('adpack'); }],
    ['Tap Choose file, and add a clear photo of just your product. Then tick the box to confirm the photo is yours.', async h => {
      const [fc] = await Promise.all([h.p.waitForEvent('filechooser', {timeout: 5000}), h.tap('#adPhoto', 200)]);
      await fc.setFiles(IMG + 'product-blue.jpg'); await h.wait(800); await h.tap('#adOk', 600); }],
    ['Type your product\'s name.', async h => { await h.type('#adName', 'Blue teddy bear'); }],
    ['Write one line about it: what it is, and who it is for.', async h => { await h.type('#adAbout', 'A soft, huggable teddy bear for little ones. Machine washable.'); }],
    ['Pick your sizes. A mix gives you tall, square, and wide ads for every app.', async h => { await h.show('#adSizes'); await h.p.selectOption('#adSizes', 'mix'); }],
    ['Choose how many ads you want.', async h => { await h.show('#adN'); await h.p.selectOption('#adN', '20'); }],
    ['The price shows on the button. Tap it, and confirm.', async h => { await h.show('#adGo'); }],
    ['Your ads land in Your creations, each with its own headline and scene, ready to post.', async h => { await h.show('#adGo'); }],
  ],
  // Rocket Ads, narrated by Maya (her saved voice is Evie's). Joseph 2026-12-29: "step by step ... don't rush it give time to see and follow along".
  rocket: [
    ['Hi, I\'m Maya! Let me show you how to create U G C ads with Rocket Ads, one step at a time. Take your time, and follow along with me.', async h => { await h.wait(1500); }],
    ['First, pick your product. If it\'s already in your Brand Vault, choose it here. If it\'s new, choose Add a new product photo.', async h => { await h.show('#rProd'); await h.p.selectOption('#rProd', ''); }],
    ['Tap Choose file, and pick a clear photo of just your product.', async h => {
      const [fc] = await Promise.all([h.p.waitForEvent('filechooser', {timeout: 5000}), mid(h, '#rPhoto').then(() => h.tap('#rPhoto', 200))]);
      await fc.setFiles(IMG + 'product-blue.jpg'); await h.wait(900); }],
    ['Then tick this box, to say the photo is yours, or that you have the right to use it.', async h => { await mid(h, '#rOk'); await h.tap('#rOk', 600); }],
    ['Now type your product\'s name.', async h => { await h.type('#rName', 'Blue teddy bear'); }],
    ['Write one line about it. Say what it is, and who it is for. If you get stuck, tap Let A I help you write it.', async h => {
      await h.type('#rAbout', 'A soft, huggable teddy bear for little ones. Machine washable.'); await h.show('[data-t="rAbout"]'); }],
    ['Next, tell us how you want your ads to feel. Who they speak to, and what to show.', async h => {
      await h.type('#rStyle', 'Warm and happy, for new parents. Show bedtime cuddles and play time.'); }],
    ['If you have an offer, type it exactly as you want it to read. You can leave it empty.', async h => { await h.type('#rOffer', 'Free shipping'); }],
    ['Add the last line for the screen. Your website is a great choice.', async h => { await h.type('#rEnd', 'yourshop.com'); }],
    ['Now pick where you will post your ads. Tall is already picked for TikTok, Reels, Shorts and Stories. Tick any others you want, like Facebook. You get one set of ads for each place, each in the right size.', async h => {
      await h.show('#rSizes'); await h.tap('#rSizes input[value="facebook"]', 900); }],
    ['For the kind of ads, tap U G C. Each one is a phone style video, created from your photo, of a person from your Brand Vault holding your product and talking about it.', async h => {
      await h.tap('#rType [data-k="ugc"]', 1200); }],
    ['Choose your presenter. Their saved voice is used, so they sound the same in every ad.', async h => { await mid(h, '#rPerson'); }],
    ['Pick some music if you like, or leave it off.', async h => { await mid(h, '#rMusic'); await h.p.selectOption('#rMusic', 'chill'); await mid(h, '#rMusic'); }],
    ['Then choose how many ads you want. Ten, twenty, or thirty.', async h => { await mid(h, '#rCount'); await h.p.selectOption('#rCount', '10'); await mid(h, '#rCount'); }],
    ['The total price shows here, before anything is created. When you are happy, tap the button, and confirm.', async h => { await mid(h, '#rCount'); }],
    ['Your ads take about five to fifteen minutes. You can close the page and come back. They will be waiting for you, ready to download and post.', async h => { await mid(h, '#rCount'); }],
    ['That\'s it! You just set up a whole batch of U G C ads from one photo.', async h => { await mid(h, '#rCount'); }],
  ],
  pass: [
    ['You never need a subscription. Credits you top up never expire. But if you make things every month, the Studio Pass can save you money.', async h => { await h.p.evaluate(() => { location.hash = '#home'; scrollTo(0, 0); }); await h.wait(900); }],   // the home page (the recording starts on Create)
    ['On the home page, scroll down to Pricing. Under the top-ups, you will find the monthly Studio Pass.', async h => { const y = await h.p.evaluate(() => document.querySelector('.passwrap').getBoundingClientRect().top + scrollY - 140); await h.glide(y); }],
    ['There are three plans. Starter is nine ninety-nine a month, for eleven hundred credits.', async h => { await h.show('#passes .pass:nth-child(1)'); }],
    ['Creator is twenty-four ninety-nine a month, for twenty-nine hundred credits, our most popular.', async h => { await h.show('#passes .pass:nth-child(2)'); }],
    ['Business is forty-nine ninety-nine a month, for six thousand credits, plus ten percent off the Business suite.', async h => { await h.show('#passes .pass:nth-child(3)'); }],
    ['To join, tap Get the Pass on the plan you want, and pay safely by card. Your first month of credits is added as soon as you pay, then again every month.', async h => { await h.show('#passes .pass:nth-child(2) [data-pass]'); }],
    ['To change your card or cancel, come back here and tap Your pass, Manage or cancel.', async h => { await h.show('#passes'); }],
    ['You can cancel any time. Your pass stops at the end of the month you paid for, and you keep every credit you already have.', async h => { await h.show('#passes'); }],
  ],
  episode: [
    ['Made a few video clips? You can join them into one episode. On the left, tap More tools, then tap Episode builder.', async h => { await h.toCreate(); await h.tap('#moreTog', 1000); await h.tap('[data-t="episode"]', 1000); }],
    ['Type the episode title, and a subtitle if you like.', async h => { await h.type('#epTitle', 'The Snow Day'); await h.type('#epSub', 'Episode 1'); }],
    ['Now tap your clips in the order you want them to play. Each one gets a number.', async h => { for (const id of EPI_IDS) await h.tap(`[data-epc="${id}"]`, 900); }],
    ['You can also upload your own clips, songs, or voiceovers with the upload button.', async h => { await h.show('#epUp'); }],
    ['Add music, rolling credits, and an end card if you like.', async h => { await h.type('#epCredits', 'Written by:\nYour name'); }],
    ['Then tap Build the episode. When it is ready, it shows up in Your creations.', async h => { await h.show('#epGo'); }],
  ],
};

if (process.argv[2] === '--lines') {   // node record.cjs --lines > lines.json : the words for every video, one entry per step
  console.log(JSON.stringify(Object.entries(FLOWS).map(([name, st]) => ({name, steps: st.map(x => x[0]), text: st.map(x => x[0]).join('\n\n')})), null, 1));
  process.exit(0);
}
(async () => {
  const names = process.argv.slice(2).length ? process.argv.slice(2) : Object.keys(FLOWS);
  const b = await chromium.launch();
  // Sign in once (the sign-in code is written to the local mail file), then reuse that sign-in for every recording.
  const phone = {...devices['iPhone 14'], viewport: {width: 390, height: 844}, serviceWorkers: 'block'};
  fs.rmSync(process.env.H + '/studio-data/rate', {recursive: true, force: true});   // local test data only: lets the demo sign in again
  const sc = await b.newContext(phone); const sp = await sc.newPage();
  await sp.request.post(BASE + 'api.php?a=send_code', {data: {email: EMAIL, human: ''}});
  const code = (fs.readFileSync(process.env.H + '/mail.txt', 'utf8').match(/\b(\d{6})\b/g) || []).pop();
  const v = await (await sp.request.post(BASE + 'api.php?a=verify', {data: {email: EMAIL, code}})).json();
  if (!v.ok) throw new Error('demo sign-in failed: ' + JSON.stringify(v));
  const state = await sc.storageState(); await sc.close();
  for (const uf of fs.readdirSync(process.env.H + '/studio-data/users')) {   // local demo account only: start with no creations
    const u = JSON.parse(fs.readFileSync(process.env.H + '/studio-data/users/' + uf, 'utf8'));
    if (u.email === EMAIL) { u.jobs = []; fs.writeFileSync(process.env.H + '/studio-data/users/' + uf, JSON.stringify(u)); } }
  for (const n of names) {
    const c = await b.newContext({...phone, storageState: state, recordVideo: {dir: OUT + '/raw-' + n, size: {width: 390, height: 844}}});
    const p = await c.newPage(); const rec0 = Date.now();   // the video starts when the page opens
    p.on('dialog', d => d.type() === 'prompt' ? d.accept('Blue teddy bear') : d.dismiss());   // the Brand Vault asks for a name
    const uf = fs.readdirSync(process.env.H + '/studio-data/users').map(x => process.env.H + '/studio-data/users/' + x)
      .find(x => JSON.parse(fs.readFileSync(x, 'utf8')).email === EMAIL);
    { const u = JSON.parse(fs.readFileSync(uf, 'utf8'));   // local demo account only
      u.jobs = (n === 'episode' || n === 'creations') ? EPI_IDS.map((id, i) => { fs.copyFileSync(IMG + EPI[id], IMG + '../m/' + id + '.mp4');
        fs.mkdirSync(process.env.H + '/studio-data/jobs', {recursive: true});   // the account lists job ids; each job is its own file
        fs.writeFileSync(process.env.H + '/studio-data/jobs/' + id + '.json', JSON.stringify({id, uid: u.id, tool: 'video', kind: 'video', model: 'kling3', prompt: ['Emma and Bailey run out into the snow', 'Building a snowman together', 'Emma waves goodbye'][i],
          cost: 0, status: 'done', created: new Date(Date.now() - (3 - i) * 60000).toISOString(), demo: false, file: id + '.mp4', secs: 5})); return id; }) : [];
      if (n === 'vault' || n === 'adpack') u.chars = [];
      if (n === 'rocket') {   // local demo account only: Maya saved in the Brand Vault with her voice, as on the real account
        fs.copyFileSync(__dirname + '/../maya/maya-portrait.png', IMG + '../m/c_mayademo01.png'); fs.copyFileSync(IMG + 'voices/evie.mp3', IMG + '../m/v_mayademo01.mp3');
        u.credits = 8756;   // a believable balance on screen
        u.chars = [{id: 'mayademo01', name: 'Maya', file: 'c_mayademo01.png', voice: 'v_mayademo01.mp3', created: new Date().toISOString()}]; }
      fs.writeFileSync(uf, JSON.stringify(u)); }
    // The demo studio marks results "sample"; real creations don't say that, so leave it out of the recordings.
    await p.route(/\/app\.js(\?|$)/, async r => { const res = await r.fetch(); const body = (await res.text()).replaceAll("' · sample'", "''");
      await r.fulfill({response: res, body}); });
    await p.route(/\/m\/([A-Za-z0-9_-]+)\.(jpg|png|webp|mp4|mp3)(\?|$)/, async r => {
      const id = r.request().url().match(/\/m\/([A-Za-z0-9_-]+)\./)[1];
      if (!shown[id] && RESULT[n]) shown[id] = RESULT[n];
      if (!shown[id]) return r.continue();
      const f = shown[id], type = f.endsWith('.mp4') ? 'video/mp4' : 'image/jpeg';
      await r.fulfill({status: 200, contentType: type, body: fs.readFileSync(IMG + f)}); });
    // The Top up page is built by docs/spark-studio/pages/make_usecases.py and lives only on the server: serve a copy (TOPUP=<file>).
    if (process.env.TOPUP) await p.route(/\/topup\.html(\?|$)/, r => r.fulfill({status: 200, contentType: 'text/html', body: fs.readFileSync(process.env.TOPUP)}));
    await c.addInitScript(() => { localStorage.setItem('ownNote1', '1'); localStorage.setItem('installTip', 'no'); });   // skip the one-time notices in recordings
    await p.goto(BASE + (START[n] || 'index.html#create')); await p.addStyleTag({content: TAP_CSS}); await p.waitForTimeout(1500);
    // One step at a time: the step's words start as its action starts; the next step waits until the words are done plus a calm pause.
    const h = await helpers(p), marks = [];
    try {
      for (const [k, [words, act]] of FLOWS[n].entries()) {
        const t = Date.now(), need = (LEN[n] && LEN[n][k] ? LEN[n][k] : words.split(/\s+/).length / 2.4) * 1000 + PAUSE;
        marks.push((t - rec0) / 1000);
        await act(h);
        const left = need - (Date.now() - t); if (left > 0) await p.waitForTimeout(left);
      }
      await p.waitForTimeout(1500);
      fs.writeFileSync(OUT + '/' + n + '.steps.json', JSON.stringify(marks));
      console.log('ok', n, Math.round((Date.now() - rec0) / 100) / 10 + 's,', FLOWS[n].length, 'steps');
    } catch (e) { console.log('FAIL', n, 'step', marks.length, String(e.message).split('\n')[0]); }
    await c.close();
    const f = fs.readdirSync(OUT + '/raw-' + n).find(x => x.endsWith('.webm'));
    fs.renameSync(OUT + '/raw-' + n + '/' + f, OUT + '/' + n + '.webm'); fs.rmSync(OUT + '/raw-' + n, {recursive: true});
  }
  await b.close();
})();
