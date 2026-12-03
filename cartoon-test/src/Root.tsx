import React from "react";
import { Composition } from "remotion";
import { BridgeShort, BRIDGE_FRAMES } from "./videos/bridge/Bridge";
import { Test10, TEST_FRAMES } from "./videos/bridge/Test10";
export const Root: React.FC = () => (<>
  <Composition id="BridgeShort" component={BridgeShort} durationInFrames={BRIDGE_FRAMES} fps={30} width={1080} height={1920} />
  <Composition id="Test10" component={Test10} durationInFrames={TEST_FRAMES} fps={30} width={1080} height={1920} />
</>);
