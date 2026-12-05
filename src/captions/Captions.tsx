
import React, { useEffect, useRef, useState } from "react";
import {
  AbsoluteFill,
  cancelRender,
  continueRender,
  delayRender,
  interpolate,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";

import {
  CAPTION_FONT_FAMILY,
  CAPTION_FONT_FILE,
  CAPTION_FONT_WEIGHTS,
  CaptionIssues,
  CaptionPage,
  CaptionSettings,
  CaptionStyle,
  CaptionWord,
  DEFAULT_CAPTION_STYLE,
  NormalizeResult, 
  PagesResult,
  SettingsResult,
  TimedWord,
} from "./types";

// Timing rules
const MAX_WORD_GAP_SECONDS = 0.35;
const HOLD_AFTER_SECONDS = 0.25;
const FALLBACK_WORD_SECONDS = 0.3;
const MIN_WORD_SECONDS = 0.02;
const MAX_SKIPPED_FRACTION = 0.2;
const ENDS_SENTENCE = /[.!?…]["')\]]*$/;

// Allowed settings
const MIN_FPS = 1;
const MAX_FPS = 240;
const DEFAULT_FPS = 30;
const DEFAULT_MAX_WORDS = 2;
const MAX_WORDS_LIMIT = 6;
const MAX_OFFSET_SECONDS = 120;
const MAX_LEAD_FRAMES = 30;

const isNum = (v: unknown): v is number =>
  typeof v === "number" && Number.isFinite(v);

// --------------------------------------------------
// Local font loading
// --------------------------------------------------

let fontLoad: Promise<void> | undefined;

function loadLocalFont(): Promise<void> {
  if (!fontLoad) {
    const face = new FontFace(
      CAPTION_FONT_FAMILY,
      `url("${staticFile(CAPTION_FONT_FILE)}") format("truetype")`,
      {
        weight: String(CAPTION_FONT_WEIGHTS[0]),
        style: "normal",
      },
    );

    fontLoad = face
      .load()
      .then((loaded) => {
       (document.fonts as unknown as { add(face: FontFace): void }).add(loaded);
      })
      .catch((err) => {
        fontLoad = undefined;
        throw err;
      });
  }

  return fontLoad;
}

function useCaptionFont(enabled: boolean, strict: boolean): void {
  const [handle] = useState(() =>
    delayRender("Loading local Montserrat font", {
      timeoutInMilliseconds: 30000,
    }),
  );

  const released = useRef(false);

  useEffect(() => {
    const release = () => {
      if (!released.current) {
        released.current = true;
        continueRender(handle);
      }
    };

    if (!enabled) {
      release();
      return;
    }

    loadLocalFont()
      .then(release)
      .catch((err) => {
        const message =
          `Cannot load local font ${CAPTION_FONT_FILE}: ${String(err)}`;

        if (strict) {
          cancelRender(new Error(message));
          return;
        }

        console.warn(
          `${message}. Using fallback font for preview only.`,
        );

        release();
      });
  }, [enabled, handle, strict]);
}

// --------------------------------------------------
// Settings validation
// --------------------------------------------------

export function validateSettings(input: {
  fps: unknown;
  maxWordsPerPage: unknown;
  offsetSeconds: unknown;
  leadFrames: unknown;
}): SettingsResult {
  const errors: string[] = [];
  const warnings: string[] = [];

  let fps = DEFAULT_FPS;

  if (
    isNum(input.fps) &&
    input.fps >= MIN_FPS &&
    input.fps <= MAX_FPS
  ) {
    fps = input.fps;
  } else {
    errors.push("fps must be between 1 and 240");
  }

  let maxWordsPerPage = DEFAULT_MAX_WORDS;

  if (isNum(input.maxWordsPerPage)) {
    const adjusted = Math.min(
      MAX_WORDS_LIMIT,
      Math.max(1, Math.floor(input.maxWordsPerPage)),
    );

    if (adjusted !== input.maxWordsPerPage) {
      warnings.push(
        `maxWordsPerPage adjusted to ${adjusted}`,
      );
    }

    maxWordsPerPage = adjusted;
  } else {
    errors.push("maxWordsPerPage must be a number");
  }

  let offsetSeconds = 0;

  if (
    isNum(input.offsetSeconds) &&
    Math.abs(input.offsetSeconds) <= MAX_OFFSET_SECONDS
  ) {
    offsetSeconds = input.offsetSeconds;
  } else {
    errors.push("offsetSeconds is outside the allowed range");
  }

  let leadFrames = 0;

  if (isNum(input.leadFrames)) {
    const adjusted = Math.min(
      MAX_LEAD_FRAMES,
      Math.max(0, Math.round(input.leadFrames)),
    );

    if (adjusted !== input.leadFrames) {
      warnings.push(`leadFrames adjusted to ${adjusted}`);
    }

    leadFrames = adjusted;
  } else {
    errors.push("leadFrames must be a number");
  }

  return {
    settings: {
      fps,
      maxWordsPerPage,
      offsetSeconds,
      leadFrames,
    },
    errors,
    warnings,
  };
}

// --------------------------------------------------
// Word timeline safety
// --------------------------------------------------

export function verifyTimeline(
  words: CaptionWord[],
): string | null {
  for (let i = 0; i < words.length; i++) {
    const word = words[i];
    const label = `word #${i + 1}`;

    if (
      !isNum(word.start) ||
      !isNum(word.end) ||
      word.start < 0
    ) {
      return `${label} has invalid timing`;
    }

    if (word.end <= word.start) {
      return `${label} does not end after it starts`;
    }

    const next = words[i + 1];

    if (next) {
      if (next.start <= word.start) {
        return `${label} has a start-order problem`;
      }

      if (word.end > next.start) {
        return `${label} overlaps the following word`;
      }
    }
  }

  return null;
}

// --------------------------------------------------
// Word normalization
// --------------------------------------------------

export function normalizeWords(
  input: unknown,
): NormalizeResult {
  const errors: string[] = [];
  const warnings: string[] = [];

  const raw = (
    input as { words?: unknown } | null | undefined
  )?.words;

  if (!Array.isArray(raw)) {
    return {
      words: [],
      errors: ['words.json has no "words" list'],
      warnings,
    };
  }

  if (raw.length === 0) {
    return {
      words: [],
      errors: ['the "words" list is empty'],
      warnings,
    };
  }

  const cleaned: CaptionWord[] = [];
  let skipped = 0;

  raw.forEach((item, i) => {
    const w =
      typeof item === "object" && item !== null
        ? (item as {
            text?: unknown;
            word?: unknown;
            start?: unknown;
            end?: unknown;
          })
        : {};

    const textRaw =
      typeof w.text === "string"
        ? w.text
        : typeof w.word === "string"
          ? w.word
          : "";

    const text = textRaw.replace(/\s+/g, " ").trim();

    const start =
      typeof w.start === "number" ? w.start : NaN;

    let end =
      typeof w.end === "number" ? w.end : NaN;

    if (!text) {
      skipped++;
      warnings.push(`word #${i + 1}: empty text, skipped`);
      return;
    }

    if (!Number.isFinite(start) || start < 0) {
      skipped++;
      warnings.push(`word #${i + 1}: invalid start, skipped`);
      return;
    }

    if (
      !Number.isFinite(end) ||
      end < start + MIN_WORD_SECONDS
    ) {
      warnings.push(`word #${i + 1}: end time repaired`);
      end = start + FALLBACK_WORD_SECONDS;
    }

    cleaned.push({ text, start, end });
  });

  if (cleaned.length === 0) {
    errors.push("no usable words in words.json");

    return {
      words: [],
      errors,
      warnings,
    };
  }

  if (skipped / raw.length > MAX_SKIPPED_FRACTION) {
    errors.push(
      `too many unusable words (${skipped} of ${raw.length})`,
    );
  }

  const sorted = [...cleaned].sort(
    (a, b) => a.start - b.start,
  );

  let nudged = 0;
  let trimmed = 0;

  for (let i = 0; i < sorted.length - 1; i++) {
    const current = sorted[i];
    let next = sorted[i + 1];

    if (next.start < current.start + MIN_WORD_SECONDS) {
      const newStart = current.start + MIN_WORD_SECONDS;

      next = {
        ...next,
        start: newStart,
        end: Math.max(
          next.end,
          newStart + MIN_WORD_SECONDS,
        ),
      };

      sorted[i + 1] = next;
      nudged++;
    }

    if (current.end > next.start) {
      sorted[i] = {
        ...current,
        end: next.start,
      };

      trimmed++;
    }
  }

  if (nudged > 0) {
    warnings.push(`${nudged} word(s) had their start adjusted`);
  }

  if (trimmed > 0) {
    warnings.push(`${trimmed} overlapping word(s) were trimmed`);
  }

  const problem = verifyTimeline(sorted);

  if (problem) {
    errors.push(`word timing could not be repaired: ${problem}`);

    return {
      words: [],
      errors,
      warnings,
    };
  }

  return {
    words: sorted,
    errors,
    warnings,
  };
}

// --------------------------------------------------
// Page validation
// --------------------------------------------------

function verifyPages(
  pages: CaptionPage[],
  maxWordsPerPage: number,
): string | null {
  for (let i = 0; i < pages.length; i++) {
    const page = pages[i];

    if (
      page.words.length === 0 ||
      page.words.length > maxWordsPerPage
    ) {
      return `page #${i + 1} has an invalid word count`;
    }

    if (
      !Number.isSafeInteger(page.startFrame) ||
      !Number.isSafeInteger(page.endFrame) ||
      page.endFrame <= page.startFrame
    ) {
      return `page #${i + 1} has invalid frame boundaries`;
    }

    if (page.startFrame !== page.words[0].startFrame) {
      return `page #${i + 1} has an invalid starting frame`;
    }

    for (let j = 0; j < page.words.length; j++) {
      const word = page.words[j];

      if (
        !Number.isSafeInteger(word.startFrame) ||
        !Number.isSafeInteger(word.endFrame) ||
        word.startFrame < 0 ||
        word.endFrame <= word.startFrame
      ) {
        return `page #${i + 1} contains an invalid word`;
      }

      const nextWord = page.words[j + 1];

      if (nextWord) {
        if (word.startFrame >= nextWord.startFrame) {
          return `page #${i + 1} has incorrect word order`;
        }

        if (word.endFrame > nextWord.startFrame) {
          return `page #${i + 1} has overlapping words`;
        }
      }
    }

    const nextPage = pages[i + 1];

    if (nextPage) {
      if (nextPage.startFrame <= page.startFrame) {
        return `page #${i + 1} has an invalid page order`;
      }

      if (page.endFrame > nextPage.startFrame) {
        return `page #${i + 1} overlaps the next page`;
      }
    }
  }

  return null;
}

// --------------------------------------------------
// Seconds to frames and page grouping
// --------------------------------------------------

export function buildPages(
  words: CaptionWord[],
  settings: CaptionSettings,
): PagesResult {
  const {
    fps,
    maxWordsPerPage,
    offsetSeconds,
    leadFrames,
  } = settings;

  const errors: string[] = [];
  const warnings: string[] = [];

  if (
    !Number.isSafeInteger(fps) ||
    fps < MIN_FPS ||
    fps > MAX_FPS ||
    !Number.isSafeInteger(maxWordsPerPage) ||
    maxWordsPerPage < 1 ||
    maxWordsPerPage > MAX_WORDS_LIMIT ||
    !isNum(offsetSeconds) ||
    Math.abs(offsetSeconds) > MAX_OFFSET_SECONDS ||
    !Number.isSafeInteger(leadFrames) ||
    leadFrames < 0 ||
    leadFrames > MAX_LEAD_FRAMES
  ) {
    return {
      pages: [],
      errors: ["buildPages received unsafe settings"],
      warnings,
    };
  }

  let beforeVideo = 0;
  let adjustedWords = 0;
  let trimmedWords = 0;

  const timed: TimedWord[] = [];

  for (const word of words) {
    const rawStart =
      Math.round((word.start + offsetSeconds) * fps) -
      leadFrames;

    const rawEnd =
      Math.round((word.end + offsetSeconds) * fps) -
      leadFrames;

    if (
      !Number.isSafeInteger(rawStart) ||
      !Number.isSafeInteger(rawEnd)
    ) {
      errors.push(`"${word.text}" has unsafe frame numbers`);

      return { pages: [], errors, warnings };
    }

    if (rawEnd <= 0) {
      beforeVideo++;
      continue;
    }

    let startFrame = Math.max(0, rawStart);

    const previous = timed[timed.length - 1];

    if (previous) {
      const earliestSafeStart = previous.startFrame + 1;

      if (startFrame < earliestSafeStart) {
        startFrame = earliestSafeStart;
        adjustedWords++;
      }

      if (previous.endFrame > startFrame) {
        previous.endFrame = startFrame;
        trimmedWords++;
      }
    }

    const endFrame = Math.max(startFrame + 1, rawEnd);

    if (
      !Number.isSafeInteger(startFrame) ||
      !Number.isSafeInteger(endFrame) ||
      endFrame <= startFrame
    ) {
      errors.push(`"${word.text}" could not be placed safely`);

      return { pages: [], errors, warnings };
    }

    timed.push({
      text: word.text,
      startFrame,
      endFrame,
    });
  }

  if (beforeVideo > 0) {
    warnings.push(
      `${beforeVideo} word(s) entirely before the video were dropped`,
    );
  }

  if (adjustedWords > 0) {
    warnings.push(
      `${adjustedWords} word(s) moved forward to avoid same-frame starts`,
    );
  }

  if (trimmedWords > 0) {
    warnings.push(
      `${trimmedWords} word(s) shortened to prevent overlap`,
    );
  }

  if (timed.length === 0) {
    errors.push("no caption words fall inside the video timeline");

    return { pages: [], errors, warnings };
  }

  const gapFrames = Math.round(MAX_WORD_GAP_SECONDS * fps);

  const groups: TimedWord[][] = [];
  let current: TimedWord[] = [];

  for (const word of timed) {
    const previous = current[current.length - 1];

    const breakHere =
      previous !== undefined &&
      (
        current.length >= maxWordsPerPage ||
        word.startFrame - previous.endFrame > gapFrames ||
        ENDS_SENTENCE.test(previous.text)
      );

    if (breakHere) {
      groups.push(current);
      current = [];
    }

    current.push(word);
  }

  if (current.length > 0) {
    groups.push(current);
  }

  const hold = Math.round(HOLD_AFTER_SECONDS * fps);

  const pages: CaptionPage[] = groups.map((group, i) => {
    const startFrame = group[0].startFrame;

    const lastEnd = group[group.length - 1].endFrame;

    const nextStart =
      i < groups.length - 1
        ? groups[i + 1][0].startFrame
        : Infinity;

    return {
      words: group,
      startFrame,
      endFrame: Math.max(
        startFrame + 1,
        Math.min(nextStart, lastEnd + hold),
      ),
    };
  });

  const problem = verifyPages(pages, maxWordsPerPage);

  if (problem) {
    errors.push(`caption pages are unsafe: ${problem}`);

    return { pages: [], errors, warnings };
  }

  return {
    pages,
    errors,
    warnings,
  };
}

// --------------------------------------------------
// Caption drawing
// --------------------------------------------------

function outlineShadow(
  radius: number,
  color: string,
): string {
  const parts: string[] = [];

  for (let i = 0; i < 16; i++) {
    const angle = (i / 16) * Math.PI * 2;

    parts.push(
      `${(Math.cos(angle) * radius).toFixed(1)}px ` +
      `${(Math.sin(angle) * radius).toFixed(1)}px ` +
      `0 ${color}`,
    );
  }

  return parts.join(", ");
}

function summarize(list: string[]): string {
  const shown = list.slice(0, 5).join("; ");

  return list.length > 5
    ? `${shown} (+${list.length - 5} more)`
    : shown;
}

function report(
  issues: CaptionIssues,
  strict: boolean,
): void {
  if (issues.errors.length > 0) {
    const message = `Captions ERROR: ${summarize(issues.errors)}`;

    if (strict) {
      throw new Error(message);
    }

    console.error(
      `${message} (PREVIEW ONLY; not for production)`,
    );
  }

  if (issues.warnings.length > 0) {
    console.warn(
      `Captions warning: ${summarize(issues.warnings)}`,
    );
  }
}

// --------------------------------------------------
// React component
// --------------------------------------------------

export type CaptionsProps = {
  data: unknown;
  style?: Partial<CaptionStyle>;
  offsetSeconds?: number;
  leadFrames?: number;
  strict?: boolean;
};

export const Captions: React.FC<CaptionsProps> = ({
  data,
  style,
  offsetSeconds = 0,
  leadFrames = 0,
  strict = true,
}) => {
  const frame = useCurrentFrame();

  const { fps, durationInFrames } = useVideoConfig();

  const s: CaptionStyle = {
    ...DEFAULT_CAPTION_STYLE,
    ...style,
  };

  useCaptionFont(s.fontFamily === CAPTION_FONT_FAMILY, strict);

  const pages = React.useMemo(() => {
    const settingsResult = validateSettings({
      fps,
      maxWordsPerPage: s.maxWordsPerPage,
      offsetSeconds,
      leadFrames,
    });

    const wordsResult = normalizeWords(data);

    const pagesResult: PagesResult =
      wordsResult.words.length > 0
        ? buildPages(
            wordsResult.words,
            settingsResult.settings,
          )
        : {
            pages: [],
            errors: [],
            warnings: [],
          };

    const extraWarnings: string[] = [];

    const pastEnd = pagesResult.pages.filter(
      (page) => page.startFrame >= durationInFrames,
    ).length;

    if (pastEnd > 0) {
      extraWarnings.push(
        `${pastEnd} caption page(s) start after the video ends`,
      );
    }

    if (
      s.fontFamily === CAPTION_FONT_FAMILY &&
      !CAPTION_FONT_WEIGHTS.includes(s.fontWeight)
    ) {
      extraWarnings.push(
        `Montserrat weight ${s.fontWeight} is not bundled`,
      );
    }

    report(
      {
        errors: [
          ...settingsResult.errors,
          ...wordsResult.errors,
          ...pagesResult.errors,
        ],
        warnings: [
          ...settingsResult.warnings,
          ...wordsResult.warnings,
          ...pagesResult.warnings,
          ...extraWarnings,
        ],
      },
      strict,
    );

    return pagesResult.pages;
  }, [
    data,
    fps,
    durationInFrames,
    s.maxWordsPerPage,
    s.fontFamily,
    s.fontWeight,
    offsetSeconds,
    leadFrames,
    strict,
  ]);

  let page: CaptionPage | undefined;

  for (let i = pages.length - 1; i >= 0; i--) {
    if (
      frame >= pages[i].startFrame &&
      frame < pages[i].endFrame
    ) {
      page = pages[i];
      break;
    }
  }

  if (!page) {
    return null;
  }

  // Reveal each word only when its own aligned start frame is reached.
  const visibleWords = page.words.filter((word) => frame >= word.startFrame);
  const text = visibleWords.map((word) => word.text).join(" ");

  const popScale = interpolate(
    frame - page.startFrame,
    [0, 4],
    [0.86, 1],
    {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    },
  );

  const fontSize =
    s.fontSizePx *
    Math.max(0.6, Math.min(1, 18 / Math.max(text.length, 1)));

  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <div
        style={{
          position: "absolute",
          left: "6%",
          right: "6%",
          top: `${s.verticalPositionPercent}%`,
          transform: `translateY(-50%) scale(${popScale})`,
          textAlign: "center",
          fontFamily:
            `"${s.fontFamily}", "Arial Black", ` +
            `"Helvetica Neue", Arial, sans-serif`,
          fontWeight: s.fontWeight,
          fontSize,
          lineHeight: 1.1,
          color: s.textColor,
          textShadow: outlineShadow(
            s.strokeWidthPx / 2,
            s.strokeColor,
          ),
        }}
      >
        {text}
      </div>
    </AbsoluteFill>
  );
};
