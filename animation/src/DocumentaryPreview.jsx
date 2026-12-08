import React from "react";
import {AbsoluteFill, useCurrentFrame, interpolate, Easing} from "remotion";

const Character = ({x, y, shirt, scale = 1, phase = 0, elder = false}) => {
  const frame = useCurrentFrame();
  const walk = Math.sin(frame / 12 + phase);
  const bob = Math.abs(walk) * 9;
  const arm = Math.sin(frame / 10 + phase) * 18;
  return (
    <g transform={`translate(${x} ${y - bob}) scale(${scale})`}>
      <ellipse cx="0" cy="5" rx="62" ry="12" fill="#18352e" opacity=".22" />
      <g stroke="#342b27" strokeWidth="13" strokeLinecap="round" fill="none">
        <path d={`M-18 78 L${-24 + walk * 12} 128 L${-30 + walk * 24} 151`} />
        <path d={`M18 78 L${24 - walk * 12} 128 L${30 - walk * 24} 151`} />
      </g>
      <path d="M-38 20 Q0 4 38 20 L48 91 Q0 110 -48 91 Z" fill={shirt} stroke="#342b27" strokeWidth="4"/>
      <g stroke="#d99b75" strokeWidth="13" strokeLinecap="round" fill="none">
        <path d={`M-34 34 L-58 65 L-62 88`} />
        <path d={`M34 34 L58 65 L${61 + arm * .35} 82`} />
      </g>
      <circle cx="0" cy="-18" r="39" fill="#d99b75" stroke="#342b27" strokeWidth="4"/>
      <path d="M-38 -28 Q-34 -66 0 -59 Q35 -62 39 -25 Q15 -43 -4 -39 Q-24 -35 -38 -28" fill={elder ? "#eee7d7" : "#29231f"}/>
      <ellipse cx="-13" cy="-15" rx="4" ry="6" fill="#29231f"/>
      <ellipse cx="13" cy="-15" rx="4" ry="6" fill="#29231f"/>
      <path d="M-8 4 Q0 11 9 4" stroke="#743e35" strokeWidth="3" fill="none" strokeLinecap="round"/>
      {elder ? <path d="M-17 20 Q0 39 18 20" stroke="#eee7d7" strokeWidth="8" fill="none"/> : null}
    </g>
  );
};

export const DocumentaryPreview = () => {
  const f = useCurrentFrame();
  const camera = interpolate(f, [0, 299], [0, -42], {easing: Easing.inOut(Easing.quad)});
  const sun = interpolate(f, [0, 299], [0.9, 0.72]);
  const river = Math.sin(f / 17) * 8;
  return (
    <AbsoluteFill style={{backgroundColor:"#b9d8dc", overflow:"hidden"}}>
      <svg width="1920" height="1080" viewBox="0 0 1920 1080">
        <defs>
          <linearGradient id="sky" x2="0" y2="1"><stop stopColor="#8ec7dc"/><stop offset="1" stopColor="#e8d8ad"/></linearGradient>
          <linearGradient id="river" x2="0" y2="1"><stop stopColor="#6bb4bd"/><stop offset="1" stopColor="#287c8a"/></linearGradient>
        </defs>
        <rect width="1920" height="1080" fill="url(#sky)"/>
        <circle cx="1510" cy="190" r="92" fill="#ffe3a0" opacity={sun}/>
        <g transform={`translate(${camera} 0)`}>
          <path d="M0 520 Q330 370 680 510 T1360 470 T2200 500 L2200 1080 L0 1080Z" fill="#739c68"/>
          <path d="M0 650 Q360 570 700 650 T1400 620 T2200 680 L2200 1080 L0 1080Z" fill="#4e8154"/>
          <path d={`M0 760 Q390 ${700 + river} 760 790 T1500 760 T2200 810 L2200 1080 L0 1080Z`} fill="url(#river)"/>
          <path d={`M0 825 Q390 ${770 + river} 760 850 T1500 820 T2200 870`} stroke="#b5e1d7" strokeWidth="8" opacity=".55" fill="none"/>
          <g transform="translate(300 0)">
            <path d="M80 570 L80 365 L255 245 L430 365 L430 570Z" fill="#dfbd83" stroke="#674a36" strokeWidth="12"/>
            <path d="M42 370 L255 205 L468 370Z" fill="#8e5140" stroke="#674a36" strokeWidth="12"/>
            <rect x="220" y="435" width="75" height="135" rx="5" fill="#694a36"/>
            <rect x="115" y="400" width="70" height="70" fill="#8ec5c6" stroke="#674a36" strokeWidth="9"/>
          </g>
          <g>
            <path d="M1300 660 L1300 385" stroke="#65452f" strokeWidth="34"/>
            <circle cx="1300" cy="330" r="145" fill="#39774b"/>
            <circle cx="1200" cy="380" r="95" fill="#4d8a51"/>
            <circle cx="1400" cy="385" r="105" fill="#4a884e"/>
            {Array.from({length:12},(_,i)=><circle key={i} cx={1210+(i*47)%190} cy={270+(i*31)%125} r="10" fill="#83ad60" opacity=".8"/>)}
          </g>
          <Character x={790} y={620} shirt="#315d9a" scale={1.05} phase={0}/>
          <Character x={930} y={635} shirt="#a34d45" scale={.92} phase={2.2}/>
          <Character x={1080} y={610} shirt="#526f4b" scale={1.12} phase={4.1} elder/>
          <g fill="#f5e9cf" opacity=".8">
            <path d="M180 180 q35 -42 70 0 q35 -42 70 0 q-70 35 -140 0Z"/>
            <path d="M700 130 q28 -32 56 0 q28 -32 56 0 q-56 28 -112 0Z"/>
          </g>
        </g>
        <rect y="1000" width="1920" height="80" fill="#172b2b" opacity=".12"/>
      </svg>
    </AbsoluteFill>
  );
};
