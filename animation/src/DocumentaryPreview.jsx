import React from "react";
import {AbsoluteFill, useCurrentFrame, interpolate, Easing} from "remotion";

const W = 1920;
const H = 1080;
const SCENE_FRAMES = 225;

const Character = ({x, y, shirt, scale = 1, phase = 0, action = "walk", elder = false}) => {
  const frame = useCurrentFrame();
  const stride = action === "run" ? 7 : 13;
  const walk = Math.sin(frame / stride + phase);
  const bob = (action === "run" ? 17 : 7) * Math.abs(walk);
  const arm = Math.sin(frame / 8 + phase) * (action === "talk" ? 34 : 22);
  const raised = action === "point";
  return (
    <g transform={`translate(${x} ${y - bob}) scale(${scale})`}>
      <ellipse cx="0" cy="7" rx="62" ry="13" fill="#17231f" opacity=".25" />
      <g stroke="#342b27" strokeWidth="14" strokeLinecap="round" fill="none">
        <path d={`M-18 78 L${-24 + walk * 13} 128 L${-30 + walk * 25} 151`} />
        <path d={`M18 78 L${24 - walk * 13} 128 L${30 - walk * 25} 151`} />
      </g>
      <path d="M-38 20 Q0 4 38 20 L48 91 Q0 110 -48 91 Z" fill={shirt} stroke="#342b27" strokeWidth="4"/>
      <g stroke="#d99b75" strokeWidth="13" strokeLinecap="round" fill="none">
        <path d={`M-34 34 L-58 65 L-62 88`} />
        <path d={raised ? "M34 34 L58 5 L82 -24" : `M34 34 L58 65 L${61 + arm * .35} 82`} />
      </g>
      <circle cx="0" cy="-18" r="39" fill="#d99b75" stroke="#342b27" strokeWidth="4"/>
      <path d="M-38 -28 Q-34 -66 0 -59 Q35 -62 39 -25 Q15 -43 -4 -39 Q-24 -35 -38 -28" fill={elder ? "#eee7d7" : "#29231f"}/>
      <ellipse cx="-13" cy="-15" rx="4" ry="6" fill="#29231f"/>
      <ellipse cx="13" cy="-15" rx="4" ry="6" fill="#29231f"/>
      <path d={action === "talk" ? "M-8 5 Q0 16 9 5" : "M-8 4 Q0 11 9 4"} stroke="#743e35" strokeWidth="3" fill="none" strokeLinecap="round"/>
      {elder ? <path d="M-17 20 Q0 39 18 20" stroke="#eee7d7" strokeWidth="8" fill="none"/> : null}
    </g>
  );
};

const Cloud = ({x, y, scale = 1}) => (
  <g transform={`translate(${x} ${y}) scale(${scale})`} fill="#fff4df" opacity=".78">
    <ellipse cx="0" cy="20" rx="90" ry="24"/>
    <circle cx="-35" cy="5" r="30"/><circle cx="5" cy="-5" r="42"/><circle cx="48" cy="8" r="30"/>
  </g>
);

const VillageScene = ({t}) => (
  <g>
    <rect width={W} height={H} fill="#91c9df"/>
    <circle cx="1510" cy="185" r="92" fill="#ffe6a6"/>
    <Cloud x={270 + t * .25} y={150}/><Cloud x={820 + t * .18} y={220} scale={.7}/>
    <path d="M0 510 Q400 370 800 500 T1600 480 T2200 500 L2200 1080 L0 1080Z" fill="#83a96b"/>
    <path d="M0 650 Q420 560 800 650 T1600 620 T2200 680 L2200 1080 L0 1080Z" fill="#4e8053"/>
    <path d="M0 850 Q500 730 950 850 T1900 820 L2200 1080 L0 1080Z" fill="#c7a16c"/>
    <g transform="translate(260 0)">
      <path d="M80 570 L80 365 L255 245 L430 365 L430 570Z" fill="#dfbd83" stroke="#674a36" strokeWidth="12"/>
      <path d="M42 370 L255 205 L468 370Z" fill="#8e5140" stroke="#674a36" strokeWidth="12"/>
      <rect x="220" y="435" width="75" height="135" fill="#694a36"/>
      <rect x="115" y="400" width="70" height="70" fill="#8ec5c6" stroke="#674a36" strokeWidth="9"/>
    </g>
    <g transform="translate(1370 0)">
      <path d="M0 670 L0 400" stroke="#65452f" strokeWidth="34"/>
      <circle cx="0" cy="330" r="150" fill="#39774b"/><circle cx="-100" cy="380" r="96" fill="#4d8a51"/><circle cx="105" cy="385" r="105" fill="#4a884e"/>
    </g>
    <path d="M0 930 Q480 840 900 930 T1920 900" fill="none" stroke="#e6d2a7" strokeWidth="30"/>
    <Character x={760} y={690} shirt="#315d9a" phase={0} action="walk"/>
    <Character x={940} y={700} shirt="#a34d45" phase={2} action="talk"/>
    <Character x={1120} y={675} shirt="#526f4b" phase={4} elder action="point"/>
  </g>
);

const MarketScene = ({t}) => (
  <g>
    <rect width={W} height={H} fill="#e8b77e"/>
    <rect y="0" width={W} height="520" fill="#d58d5c"/>
    <path d="M0 650 L1920 560 L1920 1080 L0 1080Z" fill="#a77b55"/>
    {[0,1,2,3,4].map(i => <g key={i} transform={`translate(${i*420-40} 0)`}>
      <rect x="30" y="320" width="350" height="360" fill={i%2 ? "#d6c09a" : "#b8c4a0"} stroke="#6b4c38" strokeWidth="10"/>
      <path d="M0 335 L205 210 L410 335Z" fill={i%2 ? "#8d4e3e" : "#4b6550"} stroke="#5a4132" strokeWidth="10"/>
      <rect x="80" y="410" width="230" height="100" fill="#704d37"/>
      <path d="M80 510 H310" stroke="#f2d9aa" strokeWidth="12"/>
    </g>)}
    <path d="M0 730 Q500 660 1000 740 T1920 700" fill="none" stroke="#ead2a8" strokeWidth="22"/>
    {[0,1,2,3,4,5].map(i => <g key={i} transform={`translate(${130+i*310} ${610 + Math.sin(t/12+i)*9})`}>
      <path d="M-110 0 L0 -120 L110 0Z" fill={i%2 ? "#a63f37" : "#397b73"}/>
      <path d="M-100 0 H100 V105 H-100Z" fill="#d7b47e" stroke="#624a36" strokeWidth="7"/>
      <path d="M-75 28 H75" stroke="#6b4b32" strokeWidth="12"/>
    </g>)}
    <Character x={550} y={790} shirt="#315d9a" phase={1} action="walk" scale={1.1}/>
    <Character x={940} y={780} shirt="#a34d45" phase={3} action="talk" scale={1.05}/>
    <Character x={1300} y={790} shirt="#526f4b" phase={5} action="walk"/>
    <g fill="#f0d49e"><circle cx={710} cy={610} r="24"/><circle cx={1110} cy={625} r="28"/><circle cx={1510} cy={610} r="22"/></g>
  </g>
);

const RiverScene = ({t}) => (
  <g>
    <rect width={W} height={H} fill="#b8d8df"/>
    <path d="M0 0 H1920 V460 Q1400 400 1000 470 T0 430Z" fill="#dce7d8"/>
    <path d="M0 450 Q400 390 820 470 T1600 450 T2200 470 V1080 H0Z" fill="#347f91"/>
    <path d="M0 610 Q450 540 900 625 T1920 590" stroke="#9bd2d2" strokeWidth="15" fill="none" opacity=".7"/>
    <path d="M0 800 Q450 730 900 815 T1920 780" stroke="#9bd2d2" strokeWidth="10" fill="none" opacity=".5"/>
    <g transform={`translate(${650 + Math.sin(t/20)*28} 0)`}>
      <path d="M-260 620 Q0 700 270 620 L210 740 H-200Z" fill="#714b32" stroke="#493426" strokeWidth="12"/>
      <path d="M0 610 V300" stroke="#6b4b32" strokeWidth="15"/>
      <path d="M10 315 L190 560 L10 560Z" fill="#f0e4c6" stroke="#70563d" strokeWidth="8"/>
      <path d="M-10 360 L-170 560 L-10 560Z" fill="#c8d7ce" stroke="#70563d" strokeWidth="8"/>
      <Character x={-80} y={605} shirt="#a34d45" scale={.68} phase={2} action="point"/>
      <Character x={80} y={605} shirt="#315d9a" scale={.68} phase={4} action="walk"/>
    </g>
    <path d="M0 440 Q260 350 520 440 L520 510 H0Z" fill="#5f8b58"/>
    <path d="M1430 445 Q1670 330 1920 440 V510 H1430Z" fill="#6d965c"/>
    <Cloud x={350+t*.15} y={170}/><Cloud x={1250+t*.12} y={210} scale={.8}/>
  </g>
);

const RainScene = ({t}) => (
  <g>
    <rect width={W} height={H} fill="#526878"/>
    <path d="M0 500 Q400 420 850 510 T1920 470 V1080 H0Z" fill="#344d4b"/>
    <path d="M0 740 Q500 680 1000 750 T1920 710 V1080 H0Z" fill="#263c3a"/>
    <g transform="translate(280 0)">
      <path d="M0 670 V390 L220 250 L440 390 V670Z" fill="#9a795c" stroke="#443b35" strokeWidth="12"/>
      <path d="M-30 395 L220 205 L470 395Z" fill="#51443e" stroke="#342e2a" strokeWidth="12"/>
      <rect x="175" y="500" width="95" height="170" fill="#4c382e"/>
      <rect x="55" y="445" width="85" height="85" fill="#f5c77d"/>
    </g>
    {Array.from({length:70},(_,i)=><path key={i} d={`M${(i*137)%1940} ${(i*83+t*12)%1000} l-22 58`} stroke="#b9d2d7" strokeWidth="5" opacity=".65"/>)}
    <path d="M0 890 Q500 810 1000 900 T1920 860" fill="none" stroke="#78949a" strokeWidth="25"/>
    <Character x={970} y={800} shirt="#315d9a" phase={1} action="run" scale={1.12}/>
    <Character x={1180} y={825} shirt="#a34d45" phase={3} action="run" scale={.95}/>
    <g fill="#e5d5a9" opacity=".9"><path d="M1430 650 l75 -120 l75 120Z"/><path d="M1600 650 l75 -120 l75 120Z"/></g>
  </g>
);

const CityScene = ({t}) => (
  <g>
    <rect width={W} height={H} fill="#9dbacb"/>
    {[0,1,2,3,4,5].map(i => <g key={i} transform={`translate(${i*330-40} 0)`}>
      <rect x="0" y={220+(i%3)*65} width="280" height={520-(i%3)*65} fill={["#7b8990","#c1a98c","#788d83"][i%3]} stroke="#48545a" strokeWidth="8"/>
      {Array.from({length:8},(_,j)=><rect key={j} x={28+(j%2)*120} y={260+(i%3)*65+Math.floor(j/2)*90} width="65" height="48" fill="#e9d59f" opacity=".8"/>)}
    </g>)}
    <path d="M0 760 L1920 700 V1080 H0Z" fill="#4b555b"/>
    <path d="M0 900 L1920 830" stroke="#e9dfbb" strokeWidth="12" strokeDasharray="90 65"/>
    <g transform={`translate(${500 + (t%170)*2} 0)`}>
      <rect x="0" y="690" width="340" height="135" rx="34" fill="#b64e3e" stroke="#493d38" strokeWidth="10"/>
      <rect x="55" y="640" width="210" height="90" rx="25" fill="#d5e1df" stroke="#493d38" strokeWidth="8"/>
      <circle cx="75" cy="830" r="42" fill="#242c31"/><circle cx="265" cy="830" r="42" fill="#242c31"/>
    </g>
    <Character x={1190} y={815} shirt="#315d9a" phase={0} action="walk" scale={1.08}/>
    <Character x={1390} y={830} shirt="#a34d45" phase={2} action="point"/>
    <Cloud x={450+t*.1} y={110} scale={.75}/>
  </g>
);

const NightScene = ({t}) => (
  <g>
    <rect width={W} height={H} fill="#17283e"/>
    <circle cx="1510" cy="190" r="78" fill="#e8e3c7"/>
    {Array.from({length:55},(_,i)=><circle key={i} cx={(i*173)%1920} cy={(i*97)%470} r={i%4===0?5:3} fill="#f4e9c9" opacity=".85"/>)}
    <path d="M0 650 L330 390 L620 660 L980 330 L1320 670 L1630 410 L1920 650 V1080 H0Z" fill="#354c58"/>
    <path d="M0 760 Q500 650 950 780 T1920 740 V1080 H0Z" fill="#203c37"/>
    <path d="M0 900 Q480 830 960 900 T1920 870 V1080 H0Z" fill="#152b29"/>
    <g transform="translate(960 790)">
      <path d="M-100 60 Q0 -110 100 60 Q0 130 -100 60Z" fill="#d76e36" opacity=".95"/>
      <path d="M-55 55 Q0 -40 55 55" fill="#ffd078"/>
      <path d="M-150 100 L-90 35 L-35 100 M35 100 L90 35 L150 100" stroke="#76533c" strokeWidth="20" fill="none" strokeLinecap="round"/>
    </g>
    <Character x={720} y={860} shirt="#315d9a" phase={1} action="talk" scale={.92}/>
    <Character x={1190} y={860} shirt="#a34d45" phase={3} action="talk" scale={.92}/>
    <Character x={960} y={800} shirt="#526f4b" phase={5} action="point" scale={1.05} elder/>
  </g>
);

const scenes = [
  {name:"Village morning", Component:VillageScene},
  {name:"Busy market", Component:MarketScene},
  {name:"River journey", Component:RiverScene},
  {name:"Storm and urgency", Component:RainScene},
  {name:"City sequence", Component:CityScene},
  {name:"Night conversation", Component:NightScene}
];

export const DocumentaryPreview = () => {
  const frame = useCurrentFrame();
  const sceneIndex = Math.min(scenes.length - 1, Math.floor(frame / SCENE_FRAMES));
  const localFrame = frame - sceneIndex * SCENE_FRAMES;
  const Scene = scenes[sceneIndex].Component;
  const zoom = interpolate(localFrame, [0, SCENE_FRAMES - 1], [1.02, 1.1], {easing:Easing.inOut(Easing.quad)});
  const pan = interpolate(localFrame, [0, SCENE_FRAMES - 1], [18, -18], {easing:Easing.inOut(Easing.quad)});
  const fade = Math.min(1, localFrame / 10, (SCENE_FRAMES - 1 - localFrame) / 10);
  return (
    <AbsoluteFill style={{backgroundColor:"#17283e", overflow:"hidden"}}>
      <svg width="100%" height="100%" viewBox="0 0 1920 1080" preserveAspectRatio="xMidYMid slice">
        <g transform={`translate(${pan} 0) translate(960 540) scale(${zoom}) translate(-960 -540)`}>
          <Scene t={localFrame}/>
        </g>
        <rect width="1920" height="1080" fill="#101820" opacity={Math.max(0, 1-fade) * .72}/>
      </svg>
    </AbsoluteFill>
  );
};
