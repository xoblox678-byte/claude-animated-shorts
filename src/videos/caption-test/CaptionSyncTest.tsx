import React, { useEffect, useRef, useState } from "react";
import {
  AbsoluteFill,
  Audio,
  cancelRender,
  continueRender,
  delayRender,
  staticFile,
} from "remotion";
import { Captions } from "../../captions/Captions";

export const CaptionSyncTest: React.FC = () => {
  const [words, setWords] = useState<unknown>(null);
  const [handle] = useState(() =>
    delayRender("Loading generated word timings"),
  );
  const released = useRef(false);

  useEffect(() => {
    let active = true;
    const release = () => {
      if (active && !released.current) {
        released.current = true;
        continueRender(handle);
      }
    };

    fetch(staticFile("caption-test/words.json"))
      .then((response) => {
        if (!response.ok) {
          throw new Error(`Could not load caption-test/words.json: ${response.status}`);
        }
        return response.json();
      })
      .then((data: unknown) => {
        if (active) {
          setWords(data);
          release();
        }
      })
      .catch((error: unknown) => {
        if (active) cancelRender(error instanceof Error ? error : new Error(String(error)));
      });

    return () => {
      active = false;
    };
  }, [handle]);

  return (
    <AbsoluteFill style={{ backgroundColor: "#171717" }}>
      <Audio src={staticFile("caption-test/voice.wav")} />
      {words !== null ? (
        <Captions
          data={words}
          strict
          style={{
            maxWordsPerPage: 2,
            verticalPositionPercent: 68,
            fontFamily: "Arial Black",
            fontWeight: 900,
            fontSizePx: 84,
            textColor: "#FFFFFF",
            strokeColor: "#000000",
            strokeWidthPx: 10,
          }}
        />
      ) : null}
    </AbsoluteFill>
  );
};
