// "New Release" promos for the three Dec 2026 books (Joseph, 2026-12-02: "create the promotion for each book and add New Release
// on it in the corner … 30 sec"). Same 30 s BookAd grammar, with a gold NEW RELEASE corner ribbon on every frame.
// Posted on ALL three creators' accounts (cross-promotion), so the on-screen link is the author's store.
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { Book, BookAd, words, SANS } from './BookAd';
import { ramp, EASE } from './Polish';

const Ribbon: React.FC = () => {
  const f = useCurrentFrame(); const t = 1;   // visible from frame 0 (thumbnails show the first frame)
  const shine = (f % 90) / 90;
  return (
    <div style={{ position: 'absolute', left: 330, top: 175, width: 1100, transform: `rotate(40deg) scale(${0.85 + 0.15 * t})`, opacity: Math.min(1, t * 1.5), transformOrigin: '50% 50%' }}>
      <div style={{ position: 'relative', overflow: 'hidden', textAlign: 'center', padding: '22px 0', background: 'linear-gradient(180deg,#FBE08A,#E2AE3A)', color: '#2A1B00',
        fontFamily: SANS, fontWeight: 900, fontSize: 50, letterSpacing: '0.16em', boxShadow: '0 12px 30px rgba(0,0,0,0.55)', borderTop: '3px solid #FFF3C4', borderBottom: '3px solid #A87A14' }}>
        NEW RELEASE
        <div style={{ position: 'absolute', top: 0, bottom: 0, width: 120, left: `${shine * 160 - 30}%`, background: 'linear-gradient(90deg,transparent,rgba(255,255,255,0.55),transparent)' }} />
      </div>
    </div>
  );
};

export const NewRelease: React.FC<{ b: Book; bgm?: boolean }> = ({ b, bgm = true }) => (
  <AbsoluteFill><BookAd b={b} bgm={bgm} /><Ribbon /></AbsoluteFill>
);

export const NEW_BOOKS: Record<string, Book> = {
  zuri: {
    id: 'zuri2', photo: 'book/zuri2-hook.jpg', face: 'book/zuri-photo.jpg', name: 'Zuri Vale', tag: 'New book', price: '$9.99', url: 'appplanetusa.com/zuri/store', sub: '30 days · one real meal, every day',
    hook: words('One meal a day, done gently and safely.', ['gently', 'and', 'safely.'], ['day,']),
    coverLine: words('OMAD: The One Meal A Day Reset.', ['Reset.'], ['OMAD:']),
    pages: [
      { src: 'book/zuri2-p4.png', line: words('Safety first, always.', ['always.'], ['first,']) },
      { src: 'book/zuri2-p8.png', line: words('One complete, nourishing meal.', ['nourishing', 'meal.'], ['complete,']) },
      { src: 'book/zuri2-p11.png', line: words('A 30-day roadmap, step by step.', ['step', 'by', 'step.'], ['roadmap,']) },
      { src: 'book/zuri2-p12.png', line: words('Start gently with 12:12.', ['12:12.'], ['gently']) },
    ],
    note: 'Zuri is an AI-generated digital creator. Not medical advice. Talk to your doctor before you start.',
    theme: { bg: '#071A1E', bg2: '#0E3940', accent: '#F2C46B', text: '#F4F1EA', muted: '#A9C3C2', ink: '#071A1E' },
    music: 'audio/bgm-tech-house.mp3', startFrom: 454, beat: 14.63,
  },
  darius: {
    id: 'darius2', photo: 'book/darius2-hook.jpg', face: 'book/darius-photo.jpg', name: 'Darius Cole', tag: 'New book', price: '$6.66', url: 'appplanetusa.com/darius/store', sub: 'Old money · New money · 7 worksheets',
    hook: words('Old money thinks in generations. Here is how it works.', ['generations.'], ['generations.']),
    coverLine: words('The Mechanics of Old Money & the New Money System.', ['Old', 'Money', 'New', 'Money'], ['&']),
    pages: [
      { src: 'book/darius2-p4.png', line: words('Ownership, not just income.', ['not', 'just', 'income.'], ['Ownership,']) },
      { src: 'book/darius2-p8.png', line: words('1971 changed money for good.', ['for', 'good.'], ['changed']) },
      { src: 'book/darius2-p13.png', line: words('Wallets, keys and custody, made clear.', ['made', 'clear.'], ['custody,']) },
      { src: 'book/darius2-p16.png', line: words('Protect, own, grow, pass on.', ['pass', 'on.'], ['own,']) },
    ],
    note: 'Darius is an AI-generated digital creator. Educational only, not advice. No income promises; digital currency is risky.',
    theme: { bg: '#0A1328', bg2: '#13254A', accent: '#E6B24C', text: '#F3F1EA', muted: '#A9B3C7', ink: '#0A1328' },
    music: 'audio/tonight-hiphop.mp3', startFrom: 11, beat: 17.145,
  },
  elena: {
    id: 'elena2', photo: 'book/elena2-hook.jpg', face: 'book/elena-photo.jpg', name: 'Elena Brooks', tag: 'New book', price: '$3.33', url: 'appplanetusa.com/elena/store', sub: '12 conversations · 7 worksheets',
    hook: words('Becoming a wife starts long before the wedding.', ['long', 'before'], ['starts']),
    coverLine: words('The Mindset of Becoming a Wife in 2027.', ['Wife', 'in', '2027.'], ['of']),
    pages: [
      { src: 'book/elena2-p5.png', line: words('Know your values first.', ['values', 'first.'], ['your']) },
      { src: 'book/elena2-p8.png', line: words('Know the red flags, and stay safe.', ['stay', 'safe.'], ['flags,']) },
      { src: 'book/elena2-p9.png', line: words('Speak to be understood.', ['understood.'], ['to']) },
      { src: 'book/elena2-p17.png', line: words('Twelve conversations before "I do".', ['"I', 'do".'], ['conversations']) },
    ],
    note: 'Elena is an AI-generated digital creator. Not counseling or professional advice.',
    theme: { bg: '#170812', bg2: '#3A1530', accent: '#EC93BC', text: '#F8EEF3', muted: '#C3A7B6', ink: '#2A0B1E' },
    music: 'audio/house-vibez.mp3', startFrom: 3, beat: 14.754,
  },
  solomon1: {
    id: 'solomon1', photo: 'book/solomon1-hook.jpg', face: 'book/solomon-face.jpg', name: 'Solomon Reed', tag: 'New book', price: '$9.99', url: 'appplanetusa.com/solomon/store', sub: 'Foods · herbs · a gentle 21-day plan',
    hook: words('My grandmother kept a crock by the stove. Here is why.', ['crock'], ['stove.']),
    coverLine: words('Root & Gut: The Old Ways to a Happier Gut.', ['Old', 'Ways'], ['Gut:']),
    pages: [
      { src: 'book/solomon1-p4.png', line: words('Safety first. Always.', ['Always.'], ['first.']) },
      { src: 'book/solomon1-p8.png', line: words('The old-fashioned pantry.', ['old-fashioned'], ['The']) },
      { src: 'book/solomon1-p11.png', line: words('Herbs with long traditions.', ['long', 'traditions.'], ['with']) },
      { src: 'book/solomon1-p19.png', line: words('A gentle 21-day plan.', ['21-day'], ['gentle']) },
    ],
    note: 'Solomon is an AI-generated digital creator. Not medical advice. Always consult your physician.',
    theme: { bg: '#0D1A12', bg2: '#1E3A26', accent: '#E0AE52', text: '#F4EFE2', muted: '#B4C0A8', ink: '#0D1A12' },
    music: 'audio/house-vibez.mp3', startFrom: 3, beat: 14.754,
  },
  solomon2: {
    id: 'solomon2', photo: 'book/solomon2-hook.jpg', face: 'book/solomon-face.jpg', name: 'Solomon Reed', tag: 'New book', price: '$9.99', url: 'appplanetusa.com/solomon/store', sub: '25 remedies · safety on every card',
    hook: words('Long-forgotten remedies, with the safety notes our grandparents never had.', ['safety', 'notes'], ['remedies,']),
    coverLine: words('25 Old-Time Remedies: Plant Wisdom for Everyday Comfort.', ['Plant', 'Wisdom'], ['Remedies:']),
    pages: [
      { src: 'book/solomon2-p3.png', line: words('Know when to call a doctor.', ['call', 'a', 'doctor.'], ['when']) },
      { src: 'book/solomon2-p6.png', line: words('Eight simple old-time preparations.', ['old-time'], ['simple']) },
      { src: 'book/solomon2-p10.png', line: words('One card for every remedy.', ['every', 'remedy.'], ['card']) },
      { src: 'book/solomon2-p14.png', line: words('Who should avoid it, every time.', ['every', 'time.'], ['it,']) },
    ],
    note: 'Solomon is an AI-generated digital creator. Not medical advice. Always consult your physician.',
    theme: { bg: '#0D1A12', bg2: '#2A2414', accent: '#E0AE52', text: '#F4EFE2', muted: '#B9B39A', ink: '#0D1A12' },
    music: 'audio/tonight-hiphop.mp3', startFrom: 11, beat: 17.145,
  },
  // week 1 of the weekly books (released Wed Dec 9, 2026); each has its own music bed
  zuriw1: {
    id: 'zuriw1', photo: 'book/zuriw1-hook.jpg', face: 'book/zuri-photo.jpg', name: 'Zuri Vale', tag: 'Out now', price: '', url: 'appplanetusa.com/zuri/store', sub: '20 minutes a day · all December',
    hook: words('Twenty minutes a day can carry you through December.', ['Twenty', 'minutes'], ['December.']),
    coverLine: words('The Holiday-Season Movement Plan.', ['Movement', 'Plan.'], ['Holiday-Season']),
    pages: [
      { src: 'book/zuriw1-p5.png', line: words('Small sessions, real benefits.', ['real', 'benefits.'], ['sessions,']) },
      { src: 'book/zuriw1-p11.png', line: words('Five sessions, no gym needed.', ['no', 'gym'], ['sessions,']) },
      { src: 'book/zuriw1-p12.png', line: words('Travel and party-week options.', ['party-week'], ['Travel']) },
      { src: 'book/zuriw1-p14.png', line: words('A 31-day roadmap for the season.', ['31-day'], ['roadmap']) },
    ],
    note: 'Zuri is an AI-generated digital creator. Not medical advice. Talk to your doctor before you start.',
    theme: { bg: '#071A1E', bg2: '#0E3940', accent: '#F2C46B', text: '#F4F1EA', muted: '#A9C3C2', ink: '#071A1E' },
    music: 'audio/m3-funky.mp3', startFrom: 23, beat: 13.932,
  },
  dariusw1: {
    id: 'dariusw1', photo: 'book/dariusw1-hook.jpg', face: 'book/darius-photo.jpg', name: 'Darius Cole', tag: 'Out now', price: '', url: 'appplanetusa.com/darius/store', sub: 'Give · host · travel · no new debt',
    hook: words('The best gift you can give yourself is a clean January.', ['clean', 'January.'], ['gift']),
    coverLine: words('Holiday Spending without Debt.', ['without', 'Debt.'], ['Spending']),
    pages: [
      { src: 'book/dariusw1-p5.png', line: words('Find your holiday number first.', ['holiday', 'number'], ['your']) },
      { src: 'book/dariusw1-p7.png', line: words('Gift lists with real limits.', ['real', 'limits.'], ['lists']) },
      { src: 'book/dariusw1-p11.png', line: words('Buy Now, Pay Later: read the fine print.', ['fine', 'print.'], ['Later:']) },
      { src: 'book/dariusw1-p20.png', line: words('Track every dollar, all season.', ['every', 'dollar,'], ['Track']) },
    ],
    note: 'Darius is an AI-generated digital creator. Educational only, not financial advice.',
    theme: { bg: '#0A1328', bg2: '#13254A', accent: '#E6B24C', text: '#F3F1EA', muted: '#A9B3C7', ink: '#0A1328' },
    music: 'audio/g-eazy-nba-type.mp3', startFrom: 451, beat: 20.884,
  },
  elenaw1: {
    id: 'elenaw1', photo: 'book/elenaw1-hook.jpg', face: 'book/elena-photo.jpg', name: 'Elena Brooks', tag: 'Out now', price: '', url: 'appplanetusa.com/elena/store', sub: 'Plans · scripts · a two-week plan',
    hook: words('The holidays can test a couple. Stay on the same team.', ['same', 'team.'], ['couple.']),
    coverLine: words('A Gentle Guide to Holiday Stress as a Couple.', ['as', 'a', 'Couple.'], ['Holiday']),
    pages: [
      { src: 'book/elenaw1-p6.png', line: words('Talk about expectations first.', ['expectations'], ['about']) },
      { src: 'book/elenaw1-p8.png', line: words('Money and gifts, as a team.', ['as', 'a', 'team.'], ['gifts,']) },
      { src: 'book/elenaw1-p14.png', line: words('A two-week plan for the two of you.', ['two-week'], ['plan']) },
      { src: 'book/elenaw1-p16.png', line: words('Conversation cards to share.', ['Conversation'], ['cards']) },
    ],
    note: 'Elena is an AI-generated digital creator. Not counseling or professional advice.',
    theme: { bg: '#170812', bg2: '#3A1530', accent: '#EC93BC', text: '#F8EEF3', muted: '#C3A7B6', ink: '#2A0B1E' },
    music: 'audio/m2-piano.mp3', startFrom: 21, beat: 18.808,
  },
  solomonw1: {
    id: 'solomonw1', photo: 'book/solomonw1-hook.jpg', face: 'book/solomon-face.jpg', name: 'Solomon Reed', tag: 'Out now', price: '', url: 'appplanetusa.com/solomon/store', sub: 'Warm cups · soups · fireside ways',
    hook: words('Warm cups and honest soups, the old fireside ways.', ['fireside', 'ways.'], ['soups,']),
    coverLine: words('The Winter Herbal: Old-Time Comfort for the Cold Season.', ['Winter', 'Herbal:'], ['Comfort']),
    pages: [
      { src: 'book/solomonw1-p5.png', line: words('Know when the kitchen is not enough.', ['not', 'enough.'], ['kitchen']) },
      { src: 'book/solomonw1-p8.png', line: words('Warm cups for cold nights.', ['Warm', 'cups'], ['cold']) },
      { src: 'book/solomonw1-p14.png', line: words('The soup pot and the fireside.', ['soup', 'pot'], ['fireside.']) },
      { src: 'book/solomonw1-p20.png', line: words('Stock a winter cupboard.', ['winter', 'cupboard.'], ['Stock']) },
    ],
    note: 'Solomon is an AI-generated digital creator. Not medical advice. Always consult your physician.',
    theme: { bg: '#0D1A12', bg2: '#1E3A26', accent: '#E0AE52', text: '#F4EFE2', muted: '#B4C0A8', ink: '#0D1A12' },
    music: 'audio/m4-folk.mp3', startFrom: 2, beat: 18.112,
  },
};
