// Solomon Reed book ads (Joseph, 2026-12-02: "Make book ads for Solomon's two books"). 30 s BookAd grammar, two ads per book,
// every line taken from the book. Hooks = his forest photos / cover scenes; outro circle = his porch photo.
import { Book, words } from './BookAd';

const base = { name: 'Solomon Reed', tag: 'AI creator', price: '$9.99', url: 'appplanetusa.com/solomon/store', face: 'book/solomon-face.jpg',
  note: 'Solomon is an AI-generated digital creator. Not medical advice. Always consult your physician.' };
const green = { bg: '#0D1A12', bg2: '#1E3A26', accent: '#E0AE52', text: '#F4EFE2', muted: '#B4C0A8', ink: '#0D1A12' };
const amber = { bg: '#14110A', bg2: '#2E2614', accent: '#E8B65A', text: '#F6EFDF', muted: '#C2B59A', ink: '#14110A' };

export const SOL_ADS: Record<string, Book> = {
  kitchen: { ...base, id: 'solomon1', photo: 'book/sol-forest-hook-1.jpg', sub: 'Root & Gut · 26-page PDF',
    hook: words('A happier gut starts in the kitchen, not the pharmacy aisle.', ['kitchen,'], ['kitchen,']),
    coverLine: words('Root & Gut: The Old Ways to a Happier Gut.', ['Old', 'Ways'], ['Gut:']),
    pages: [
      { src: 'book/solomon1-p5.png', line: words('How digestion works, step by step.', ['step', 'by', 'step.'], ['works,']) },
      { src: 'book/solomon1-p9.png', line: words('Broth, bitter greens and how our grandparents ate.', ['grandparents'], ['greens']) },
      { src: 'book/solomon1-p14.png', line: words('A simple crock of sauerkraut.', ['sauerkraut.'], ['simple']) },
      { src: 'book/solomon1-p21.png', line: words('A food and symptom journal.', ['journal.'], ['symptom']) },
    ], theme: green, music: 'audio/house-vibez.mp3', startFrom: 3, beat: 14.754 },
  herbs: { ...base, id: 'solomon1', photo: 'book/sol-forest-hook-2.jpg', sub: 'Root & Gut · 21-day gentle plan',
    hook: words('Ginger, peppermint and chamomile, the way grandmother kept them.', ['grandmother'], ['chamomile,']),
    coverLine: words('Herbs with long traditions, and who should avoid them.', ['who', 'should', 'avoid'], ['traditions,']),
    pages: [
      { src: 'book/solomon1-p12.png', line: words('Fennel, licorice and slippery elm.', ['slippery', 'elm.'], ['licorice']) },
      { src: 'book/solomon1-p15.png', line: words('A warm cup and a cool bowl.', ['cool', 'bowl.'], ['cup']) },
      { src: 'book/solomon1-p17.png', line: words('The habits that cost nothing.', ['cost', 'nothing.'], ['habits']) },
      { src: 'book/solomon1-p21.png', line: words('Notice what works for you.', ['for', 'you.'], ['works']) },
    ], theme: green, music: 'audio/bgm-tech-house.mp3', startFrom: 454, beat: 14.63 },
  forgotten: { ...base, id: 'solomon2', photo: 'book/sol-forest-hook-3.jpg', sub: '25 remedies · safety on every card',
    hook: words('Old remedies, written down before they are forgotten.', ['forgotten.'], ['down']),
    coverLine: words('25 Old-Time Remedies: Plant Wisdom for Everyday Comfort.', ['Plant', 'Wisdom'], ['Remedies:']),
    pages: [
      { src: 'book/solomon2-p9.png', line: words('Colds and throat: honey, lemon and steam.', ['honey,', 'lemon'], ['throat:']) },
      { src: 'book/solomon2-p13.png', line: words('Tummy: ginger, peppermint and fennel.', ['ginger,'], ['Tummy:']) },
      { src: 'book/solomon2-p16.png', line: words('Rest and calm: chamomile and lemon balm.', ['chamomile'], ['calm:']) },
      { src: 'book/solomon2-p24.png', line: words('What the research says, honestly.', ['honestly.'], ['says,']) },
    ], theme: amber, music: 'audio/tonight-hiphop.mp3', startFrom: 11, beat: 17.145 },
  safety: { ...base, id: 'solomon2', photo: 'book/solomon2-hook.jpg', sub: 'Who should avoid it · when to see a doctor',
    hook: words('Our grandparents had remedies. This book adds the safety notes.', ['safety', 'notes.'], ['remedies.']),
    coverLine: words('Every card: who should avoid it, and when to see a doctor.', ['see', 'a', 'doctor.'], ['it,']),
    pages: [
      { src: 'book/solomon2-p3.png', line: words('Read this first: safety.', ['safety.'], ['first:']) },
      { src: 'book/solomon2-p6.png', line: words('Eight simple old-time preparations.', ['old-time'], ['simple']) },
      { src: 'book/solomon2-p10.png', line: words('Saltwater gargle and steam, done right.', ['done', 'right.'], ['steam,']) },
      { src: 'book/solomon2-p27.png', line: words('An herb-and-medicine check for your doctor.', ['your', 'doctor.'], ['check']) },
    ], theme: amber, music: 'audio/house-vibez.mp3', startFrom: 3, beat: 14.754 },
};
