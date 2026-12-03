// 10-second test cut built from the bridge world: hook march -> snap/fall -> river aftermath.
import React from "react";
import { AbsoluteFill, Audio, Sequence, staticFile, getInputProps } from "remotion";
import { BridgeShort } from "./Bridge";

// [out start, length, source frame]
export const SEGS: [number, number, number][] = [
  [0, 150, 0],      // hook march + town establishing (source flash at 130)
  [150, 125, 987],  // shot 8: snap on "bolt", drop on "Luckily"
  [275, 25, 1140],  // river aftermath on "nobody died"
];
export const TEST_FRAMES = 300;

const Flash: React.FC<{ at: number }> = ({ at }) => (
  <>{[1, 0.75, 0.45, 0.2].map((o, i) => (
    <Sequence key={i} from={at + i} durationInFrames={1}><AbsoluteFill style={{ background: "#fff", opacity: o }} /></Sequence>
  ))}</>
);

export const Test10: React.FC = () => {
  const audio = (getInputProps() as { audio?: boolean }).audio;
  return (
    <AbsoluteFill style={{ background: "#cfe3f2" }}>
      {SEGS.map(([a, n, src]) => (
        <Sequence key={a} from={a} durationInFrames={n}>
          <Sequence from={-src}><BridgeShort /></Sequence>
        </Sequence>
      ))}

      {audio ? <Audio src={staticFile("test10/mix.wav")} /> : null}
    </AbsoluteFill>
  );
};
