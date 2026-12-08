import React from "react";
import {Composition, registerRoot} from "remotion";
import {DocumentaryPreview} from "./DocumentaryPreview";

const Root = () => (
  <Composition
    id="DocumentaryPreview"
    component={DocumentaryPreview}
    durationInFrames={300}
    fps={30}
    width={1920}
    height={1080}
  />
);

registerRoot(Root);
