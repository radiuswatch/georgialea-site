import React from 'react';
import { Composition } from 'remotion';
import { Promo, TOTAL } from './Main';
import { Promo2, TOTAL2 } from './Promo2';
import { Promo3, TOTAL3 } from './Promo3';
import { BookAd, BOOKS, BOOK_TOTAL } from './BookAd';
import { NewRelease, NEW_BOOKS } from './NewRelease';
import { MeetSolomon, MEETS, MEET_TOTAL } from './MeetSolomon';
import { SOL_ADS } from './SolomonAds';
import { ElenaDates, ElenaFuture, ElenaNotice, ElenaPause, ElenaQ, ElenaTalk } from './ElenaAds';
import { DariusFlags, DariusPlan, DariusTen } from './DariusAds';
import { ZuriFood, ZuriMoves, ZuriTwenty } from './ZuriAds';

export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="ClipNowPromo" component={Promo} durationInFrames={TOTAL} fps={30} width={1080} height={1920} defaultProps={{ bgm: true }} />
    <Composition id="ClipNowPromo2" component={Promo2} durationInFrames={TOTAL2} fps={30} width={1080} height={1920} defaultProps={{ bgm: true }} />
    <Composition id="ClipNowPromo3" component={Promo3} durationInFrames={TOTAL3} fps={30} width={1080} height={1920} defaultProps={{ bgm: true }} />
    {Object.keys(SOL_ADS).map((k) => (
      <Composition key={'s' + k} id={'Sol-' + k} component={BookAd as React.FC<any>} durationInFrames={BOOK_TOTAL} fps={30} width={1080} height={1920} defaultProps={{ b: SOL_ADS[k], bgm: true }} />
    ))}
    {Object.keys(MEETS).map((k) => (
      <Composition key={'m' + k} id={'Meet-' + k} component={MeetSolomon as React.FC<any>} durationInFrames={MEET_TOTAL} fps={30} width={1080} height={1920} defaultProps={{ m: MEETS[k], bgm: true }} />
    ))}
    {Object.keys(NEW_BOOKS).filter((k) => !(k in BOOKS)).map((k) => (
      <Composition key={'n' + k} id={'New-' + k} component={NewRelease as React.FC<any>} durationInFrames={BOOK_TOTAL} fps={30} width={1080} height={1920} defaultProps={{ b: NEW_BOOKS[k], bgm: true }} />
    ))}
    {Object.keys(BOOKS).map((k) => (
      <React.Fragment key={k}><Composition id={'Book-' + k} component={BookAd as React.FC<any>} durationInFrames={BOOK_TOTAL} fps={30} width={1080} height={1920} defaultProps={{ b: BOOKS[k], bgm: true }} />
      <Composition id={'New-' + k} component={NewRelease as React.FC<any>} durationInFrames={BOOK_TOTAL} fps={30} width={1080} height={1920} defaultProps={{ b: NEW_BOOKS[k], bgm: true }} /></React.Fragment>
    ))}
    <Composition id="Elena-tonight" component={ElenaQ} durationInFrames={BOOK_TOTAL} fps={30} width={1080} height={1920} />
    <Composition id="Elena-dates" component={ElenaDates} durationInFrames={BOOK_TOTAL} fps={30} width={1080} height={1920} />
    <Composition id="Elena-talk" component={ElenaTalk} durationInFrames={BOOK_TOTAL} fps={30} width={1080} height={1920} />
    <Composition id="Darius-flags" component={DariusFlags} durationInFrames={BOOK_TOTAL} fps={30} width={1080} height={1920} />
    <Composition id="Darius-ten" component={DariusTen} durationInFrames={BOOK_TOTAL} fps={30} width={1080} height={1920} />
    <Composition id="Darius-plan" component={DariusPlan} durationInFrames={BOOK_TOTAL} fps={30} width={1080} height={1920} />
    <Composition id="Zuri-twenty" component={ZuriTwenty} durationInFrames={BOOK_TOTAL} fps={30} width={1080} height={1920} />
    <Composition id="Zuri-moves" component={ZuriMoves} durationInFrames={BOOK_TOTAL} fps={30} width={1080} height={1920} />
    <Composition id="Zuri-food" component={ZuriFood} durationInFrames={BOOK_TOTAL} fps={30} width={1080} height={1920} />
    <Composition id="Elena-notice" component={ElenaNotice} durationInFrames={BOOK_TOTAL} fps={30} width={1080} height={1920} />
    <Composition id="Elena-future" component={ElenaFuture} durationInFrames={BOOK_TOTAL} fps={30} width={1080} height={1920} />
    <Composition id="Elena-pause" component={ElenaPause} durationInFrames={BOOK_TOTAL} fps={30} width={1080} height={1920} />
  </>
);
