import React, { useEffect, useMemo, useRef, useState } from "react";
import {
  AbsoluteFill,
  Audio,
  cancelRender,
  continueRender,
  delayRender,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
  interpolate,
} from "remotion";
import { Captions } from "../../captions/Captions";

type Word = { text: string; start: number; end: number };
type WordsData = { words: Word[] };

const clamp = (v: number) => Math.max(0, Math.min(1, v));
const norm = (s: string) => s.toLowerCase().replace(/[^a-z0-9]/g, "");
const anchorFrame = (words: Word[], token: string, occurrence = 1, fps = 30) => {
  const hits = words.filter((w) => norm(w.text) === norm(token));
  const hit = hits[occurrence - 1];
  return hit ? Math.round(hit.start * fps) : null;
};

const Person: React.FC<{
  x: number; y: number; scale?: number; coat?: string; tie?: string;
  pose?: "stand" | "sit" | "point" | "tense"; face?: "calm" | "shock" | "smirk";
}> = ({ x, y, scale = 1, coat = "#202b3c", tie = "#b94336", pose = "stand", face = "calm" }) => (
  <g transform={`translate(${x} ${y}) scale(${scale})`} stroke="#10151e" strokeWidth="12" strokeLinejoin="round" strokeLinecap="round">
    {pose === "sit" ? (
      <>
        <path d="M-72 75 Q-95 125 -128 175 L-10 175 L10 112 L92 175 L178 175 L110 78Z" fill={coat}/>
        <path d="M-55 80 L-40 170" stroke="#e6e1d7" strokeWidth="15"/>
      </>
    ) : (
      <>
        <path d={pose === "point" ? "M-55 45 Q-100 100 -75 190 L-48 260 L55 260 L74 190 Q100 112 50 45Z" : "M-58 42 Q-91 115 -72 205 L-55 260 L55 260 L72 205 Q91 115 58 42Z"} fill={coat}/>
        <path d="M-18 58 L0 210 L20 58Z" fill={tie} strokeWidth="7"/>
        <path d="M-50 260 L-58 355 M50 260 L62 355" stroke="#171d29" strokeWidth="28"/>
        {pose === "point" ? <path d="M-56 85 Q-112 38 -145 0 L-185 -18" fill="none" stroke={coat} strokeWidth="28"/> : null}
        {pose === "tense" ? <path d="M-58 85 L-110 150 M58 85 L110 150" fill="none" stroke={coat} strokeWidth="28"/> : null}
      </>
    )}
    <path d="M-27 5 L-25 48 L25 48 L27 5" fill="#d7a47f" strokeWidth="8"/>
    <ellipse cx="0" cy="-42" rx="58" ry="69" fill="#f1c6a2"/>
    <path d="M-58 -54 Q-56 -123 4 -116 Q57 -109 59 -55 Q23 -84 -7 -76 Q-35 -70 -58 -54Z" fill="#342a27" strokeWidth="9"/>
    <ellipse cx="-20" cy="-40" rx="7" ry="10" fill="#111"/>
    <ellipse cx="21" cy="-40" rx="7" ry="10" fill="#111"/>
    {face === "shock" ? <ellipse cx="1" cy="-5" rx="12" ry="17" fill="#5b2020" strokeWidth="7"/> :
      face === "smirk" ? <path d="M-17 -7 Q8 9 28 -7" fill="none" strokeWidth="8"/> :
      <path d="M-15 -8 Q0 0 15 -8" fill="none" strokeWidth="7"/>}
    {face === "shock" ? <path d="M-30 -62 L-12 -72 M12 -72 L32 -62" fill="none" strokeWidth="8"/> : null}
  </g>
);

const Plane: React.FC<{ x: number; y: number; scale?: number }> = ({ x, y, scale = 1 }) => (
  <g transform={`translate(${x} ${y}) scale(${scale})`} fill="#e7edf3" stroke="#111a2a" strokeWidth="9" strokeLinejoin="round">
    <path d="M-270 0 Q-230 -34 -155 -31 L150 -15 Q230 -7 275 12 Q220 35 145 33 L-155 23 Q-235 25 -270 0Z"/>
    <path d="M-35 -10 L45 -145 L90 -142 L75 -5Z"/>
    <path d="M-35 15 L65 105 L105 103 L70 10Z"/>
    <path d="M-210 -18 L-245 -75 L-210 -72 L-165 -15Z"/>
    <path d="M-210 16 L-240 70 L-205 68 L-165 19Z"/>
    <circle cx="165" cy="0" r="8" fill="#cf4b3e" stroke="none"/>
  </g>
);

const Parachute: React.FC<{ x: number; y: number; scale?: number; color?: string }> = ({ x, y, scale = 1, color = "#d94e43" }) => (
  <g transform={`translate(${x} ${y}) scale(${scale})`} stroke="#111827" strokeWidth="7" strokeLinejoin="round">
    <path d="M-88 0 A88 65 0 0 1 88 0 Q0 40 -88 0Z" fill={color}/>
    <path d="M-88 0 L0 110 L88 0 M-45 -36 L0 110 L45 -36" fill="none" stroke="#f6eee2" strokeWidth="4"/>
    <path d="M0 110 L0 146" stroke="#f6eee2" strokeWidth="5"/>
    <circle cx="0" cy="160" r="15" fill="#f1c6a2"/>
  </g>
);

const Backdrop: React.FC<{ id: string; top: string; bottom: string }> = ({ id, top, bottom }) => (
  <defs>
    <linearGradient id={id} x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stopColor={top}/><stop offset="100%" stopColor={bottom}/>
    </linearGradient>
    <radialGradient id="spot"><stop offset="0%" stopColor="#fff5d6" stopOpacity=".9"/><stop offset="100%" stopColor="#fff5d6" stopOpacity="0"/></radialGradient>
  </defs>
);

const SceneArt: React.FC<{ scene: number; frame: number }> = ({ scene, frame }) => {
  const bob = Math.sin(frame / 8) * 8;
  const push = interpolate(frame % 180, [0, 180], [0, 1]);
  const common = { width: 1080, height: 1920, viewBox: "0 0 1080 1920" };
  return (
    <svg {...common} style={{ width: "100%", height: "100%" }} preserveAspectRatio="xMidYMid slice">
      {scene === 1 ? (
        <>
          <Backdrop id="cabin" top="#101d35" bottom="#49647c"/>
          <rect width="1080" height="1920" fill="url(#cabin)"/>
          <path d="M0 250 Q540 120 1080 250 L1080 1350 Q540 1230 0 1350Z" fill="#25364b" stroke="#0a1220" strokeWidth="26"/>
          {[120,390,690,960].map((x) => <g key={x}><rect x={x-100} y="350" width="200" height="360" rx="80" fill="#8fb3c8" stroke="#101827" strokeWidth="24"/><path d={`M${x-85} 660 L${x+85} 400`} stroke="#d8eff8" strokeWidth="12" opacity=".5"/></g>)}
          <path d="M0 1280 Q540 1180 1080 1280 L1080 1920 L0 1920Z" fill="#182438"/>
          <Person x={260} y={1140+bob} scale={1.1} coat="#25354c" pose="sit" face="shock"/>
          <Person x={560} y={1100-bob} scale={1.32} coat="#151b27" tie="#171717" face="smirk"/>
          <Person x={850} y={1150+bob} scale={1.05} coat="#7b2835" tie="#e9d8c4" pose="tense" face="shock"/>
          <rect x="450" y="1390" width="245" height="150" rx="18" fill="#3b2b24" stroke="#080d17" strokeWidth="20" transform={`rotate(-7 570 1465)`}/>
          <rect x="540" y="1440" width="70" height="32" rx="10" fill="#c8a66c" stroke="#111" strokeWidth="10"/>
          <circle cx="540" cy="890" r="290" fill="url(#spot)" opacity=".17"/>
          <text x="540" y="220" textAnchor="middle" fill="#f4d9a4" fontSize="54" fontWeight="900" letterSpacing="10">FLIGHT 305</text>
        </>
      ) : null}
      {scene === 2 ? (
        <>
          <Backdrop id="hijack" top="#192b46" bottom="#76515a"/>
          <rect width="1080" height="1920" fill="url(#hijack)"/>
          <path d="M0 250 L1080 250 L1080 1480 L0 1480Z" fill="#26364a" stroke="#0c1523" strokeWidth="28"/>
          {[120,350,730,960].map((x)=> <rect key={x} x={x-80} y="340" width="160" height="300" rx="70" fill="#9cb9c5" stroke="#101827" strokeWidth="20"/> )}
          <path d="M0 1280 L1080 1280 L1080 1920 L0 1920Z" fill="#171e2b"/>
          <Person x={250} y={1130} scale={1.35} coat="#1b2635" face="shock" pose="tense"/>
          <Person x={555} y={1110} scale={1.6} coat="#111722" tie="#111" face="smirk"/>
          <Person x={850} y={1130} scale={1.3} coat="#8d3440" face="shock" pose="tense"/>
          <path d="M470 1390 L640 1390 L670 1550 L440 1550Z" fill="#382c24" stroke="#090e17" strokeWidth="22"/>
          <path d="M510 1410 L600 1410" stroke="#d6b16e" strokeWidth="18"/>
          <path d="M70 760 L280 760" stroke="#d6b16e" strokeWidth="10" opacity=".8"/>
          <text x="540" y="190" textAnchor="middle" fill="#f8e5c2" fontSize="50" fontWeight="900" letterSpacing="7">NOVEMBER 24, 1971</text>
        </>
      ) : null}
      {scene === 3 ? (
        <>
          <Backdrop id="ransom" top="#1b3c55" bottom="#d28a52"/>
          <rect width="1080" height="1920" fill="url(#ransom)"/>
          <Plane x={540} y={770+bob} scale={1.2}/>
          <path d="M0 1150 Q540 1030 1080 1150 L1080 1920 L0 1920Z" fill="#263b4a"/>
          <rect x="120" y="1260" width="360" height="260" rx="20" fill="#5a3b2a" stroke="#101827" strokeWidth="24"/>
          {[0,1,2,3].map(i=><g key={i} transform={`translate(${170+i*72} ${1300+(i%2)*30}) rotate(-7)`}><rect width="82" height="42" fill="#d8bd7e" stroke="#40321f" strokeWidth="6"/><circle cx="41" cy="21" r="12" fill="none" stroke="#77603a" strokeWidth="4"/></g>)}
          <Parachute x={730} y={1160} scale={1.05} color="#d74c42"/>
          <Parachute x={900} y={1320} scale={.8} color="#e1b45e"/>
          <Person x={270} y={1160} scale={.9} coat="#26384b" face="shock"/>
          <text x="540" y="260" textAnchor="middle" fill="#fff1d5" fontSize="76" fontWeight="900" letterSpacing="5">$200,000</text>
          <text x="540" y="350" textAnchor="middle" fill="#fff1d5" fontSize="42" fontWeight="800">FOUR PARACHUTES</text>
        </>
      ) : null}
      {scene === 4 ? (
        <>
          <Backdrop id="night" top="#050b1b" bottom="#263d65"/>
          <rect width="1080" height="1920" fill="url(#night)"/>
          {Array.from({length:42},(_,i)=><circle key={i} cx={(i*173)%1080} cy={(i*317)%1100+80} r={(i%3)+2} fill="#fff4d7" opacity=".7"/>)}
          <circle cx="850" cy="350" r="190" fill="#d8e3ee" opacity=".12"/>
          <Plane x={550} y={880+bob} scale={1.25}/>
          <path d="M0 1430 Q540 1250 1080 1430 L1080 1920 L0 1920Z" fill="#101a30"/>
          <Parachute x={700+push*100} y={1160+push*250} scale={.85} color="#a83c43"/>
          <path d="M0 1650 Q260 1510 480 1670 Q760 1450 1080 1650 L1080 1920 L0 1920Z" fill="#070d1a"/>
          <text x="540" y="230" textAnchor="middle" fill="#d8e8f5" fontSize="54" fontWeight="900" letterSpacing="10">SOMEWHERE IN THE DARK</text>
        </>
      ) : null}
      {scene === 5 ? (
        <>
          <Backdrop id="search" top="#152b3e" bottom="#b36b45"/>
          <rect width="1080" height="1920" fill="url(#search)"/>
          <circle cx="820" cy="480" r="230" fill="#ffd69b" opacity=".15"/>
          <path d="M0 1120 Q250 920 520 1120 Q790 940 1080 1090 L1080 1920 L0 1920Z" fill="#263e42"/>
          <path d="M0 1430 Q240 1250 470 1430 Q760 1200 1080 1410 L1080 1920 L0 1920Z" fill="#172b32"/>
          <path d="M160 300 L500 1460 L90 1460Z" fill="#f5d79a" opacity=".1"/>
          <path d="M900 260 L590 1450 L1030 1450Z" fill="#f5d79a" opacity=".12"/>
          <Person x={540} y={1190+bob} scale={1.25} coat="#263747" pose="point" face="shock"/>
          <text x="540" y="260" textAnchor="middle" fill="#f9e4c5" fontSize="64" fontWeight="900" letterSpacing="8">NO TRACE</text>
        </>
      ) : null}
      {scene === 6 ? (
        <>
          <Backdrop id="river" top="#6b8b9b" bottom="#e2a46a"/>
          <rect width="1080" height="1920" fill="url(#river)"/>
          <path d="M0 1000 Q270 870 540 1010 Q820 890 1080 1010 L1080 1920 L0 1920Z" fill="#275a68"/>
          <path d="M0 1350 Q260 1200 520 1370 Q790 1190 1080 1360 L1080 1920 L0 1920Z" fill="#b18a5b"/>
          <path d="M0 1560 Q240 1450 490 1580 Q790 1440 1080 1570" fill="none" stroke="#d8c49a" strokeWidth="18"/>
          <g transform="translate(540 1320) rotate(-9)">
            <rect x="-190" y="-90" width="380" height="230" rx="18" fill="#b7a16b" stroke="#1a2a31" strokeWidth="22"/>
            {[0,1,2,3,4].map(i=><g key={i} transform={`translate(${-150+i*62} ${-45+(i%2)*75}) rotate(8)`}><rect width="105" height="58" fill="#e4d39a" stroke="#65563a" strokeWidth="6"/><circle cx="52" cy="29" r="17" fill="none" stroke="#8b7448" strokeWidth="4"/></g>)}
          </g>
          <Person x={790} y={1160} scale={1.2} coat="#5b3940" pose="point" face="shock"/>
          <circle cx="540" cy="1260" r="360" fill="url(#spot)" opacity=".22"/>
          <text x="540" y="240" textAnchor="middle" fill="#fff0cf" fontSize="60" fontWeight="900" letterSpacing="8">1980 • COLUMBIA RIVER</text>
        </>
      ) : null}
      {scene === 7 ? (
        <>
          <Backdrop id="board" top="#111b2d" bottom="#34465c"/>
          <rect width="1080" height="1920" fill="url(#board)"/>
          <rect x="75" y="230" width="930" height="1280" rx="22" fill="#6b4c39" stroke="#0a111d" strokeWidth="28"/>
          <path d="M110 480 L960 1180 M930 430 L160 1220 M160 880 L920 850" stroke="#c9a56d" strokeWidth="7" opacity=".7"/>
          <rect x="145" y="340" width="300" height="370" fill="#d8d1bd" stroke="#171c25" strokeWidth="18"/>
          <Person x={295} y={600} scale={.82} coat="#171d2b" tie="#161616" face="smirk"/>
          <rect x="630" y="350" width="285" height="180" fill="#e7dfc9" stroke="#171c25" strokeWidth="18"/>
          <text x="772" y="430" textAnchor="middle" fill="#1a2330" fontSize="34" fontWeight="900">FLIGHT 305</text>
          <text x="772" y="480" textAnchor="middle" fill="#1a2330" fontSize="26" fontWeight="700">PORTLAND → SEATTLE</text>
          <rect x="620" y="650" width="310" height="250" fill="#d8d1bd" stroke="#171c25" strokeWidth="18"/>
          <text x="775" y="740" textAnchor="middle" fill="#1a2330" fontSize="32" fontWeight="900">RANSOM</text>
          <text x="775" y="810" textAnchor="middle" fill="#1a2330" fontSize="58" fontWeight="900">$200,000</text>
          <path d="M540 0 L540 300 M540 1500 L540 1920" stroke="#d6ad73" strokeWidth="5" opacity=".4"/>
          <text x="540" y="1660" textAnchor="middle" fill="#f2d9aa" fontSize="62" fontWeight="900" letterSpacing="8">WHO WAS</text>
          <text x="540" y="1760" textAnchor="middle" fill="#fff" fontSize="104" fontWeight="1000" letterSpacing="2">D.B. COOPER?</text>
          <text x="540" y="1840" textAnchor="middle" fill="#e1b46d" fontSize="32" fontWeight="800" letterSpacing="9">THE MYSTERY REMAINS</text>
        </>
      ) : null}
    </svg>
  );
};

export const DBCooper: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const [words, setWords] = useState<WordsData | null>(null);
  const [handle] = useState(() => delayRender("Loading D.B. Cooper word timings"));
  const released = useRef(false);

  useEffect(() => {
    let active = true;
    fetch(staticFile("db-cooper/words.json"))
      .then((r) => {
        if (!r.ok) throw new Error(`Could not load D.B. Cooper words.json: ${r.status}`);
        return r.json();
      })
      .then((data: WordsData) => {
        if (!Array.isArray(data.words) || data.words.length === 0) throw new Error("D.B. Cooper words.json is empty");
        if (active) {
          setWords(data);
          if (!released.current) { released.current = true; continueRender(handle); }
        }
      })
      .catch((err: unknown) => cancelRender(err instanceof Error ? err : new Error(String(err))));
    return () => { active = false; };
  }, [handle]);

  const cuts = useMemo(() => {
    if (!words) return [0, 180, 360, 510, 690, 870, 1050];
    return [
      0,
      anchorFrame(words.words, "November", 1, fps) ?? 180,
      anchorFrame(words.words, "His", 1, fps) ?? 360,
      anchorFrame(words.words, "Then", 1, fps) ?? 510,
      anchorFrame(words.words, "And", 2, fps) ?? 690,
      anchorFrame(words.words, "Years", 1, fps) ?? 870,
      anchorFrame(words.words, "But", 1, fps) ?? 1050,
    ];
  }, [words, fps]);

  const scene = cuts.reduce((n, start, i) => frame >= start ? i + 1 : n, 1);
  const opacity = interpolate(frame % 12, [0, 6, 12], [0.92, 1, 0.92]);
  const drift = interpolate(frame, [0, 1350], [0, -18], { extrapolateRight: "clamp" });

  return (
    <AbsoluteFill style={{ backgroundColor: "#080e19", overflow: "hidden" }}>
      <Audio src={staticFile("db-cooper/voice.wav")} />
      <AbsoluteFill style={{ transform: `translateY(${drift}px) scale(1.015)`, opacity }}>
        <SceneArt scene={scene} frame={frame}/>
      </AbsoluteFill>
      {words ? (
        <Captions
          data={words}
          strict
          style={{
            maxWordsPerPage: 2,
            verticalPositionPercent: 72,
            fontFamily: "Arial Black",
            fontWeight: 900,
            fontSizePx: 82,
            textColor: "#FFFFFF",
            strokeColor: "#080d16",
            strokeWidthPx: 12,
          }}
        />
      ) : null}
    </AbsoluteFill>
  );
};
