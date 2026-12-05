// Shared shapes for the caption code.
// IMPORTANT: times inside words.json are in SECONDS (the unit Whisper uses).

export type CaptionWord = {
  text: string;
  start: number;
  end: number;
};

export type WordsFile = {
  version?: number;
  language?: string;
  words: CaptionWord[];
};

export type CaptionStyle = {
  maxWordsPerPage: number;
  verticalPositionPercent: number;
  fontFamily: string;
  fontWeight: number;
  fontSizePx: number;
  textColor: string;
  strokeColor: string;
  strokeWidthPx: number;
};

export const DEFAULT_CAPTION_STYLE: CaptionStyle = {
  maxWordsPerPage: 2,
  verticalPositionPercent: 68,
  fontFamily: "Arial Black",
  fontWeight: 900,
  fontSizePx: 84,
  textColor: "#FFFFFF",
  strokeColor: "#000000",
  strokeWidthPx: 10,
};

// Local font planned for B4. Font files are not added yet.
export const CAPTION_FONT_FAMILY = "Montserrat";
export const CAPTION_FONT_FILE = "fonts/Montserrat-Black.ttf";
export const CAPTION_FONT_LICENSE_FILE = "fonts/OFL.txt";
export const CAPTION_FONT_WEIGHTS: number[] = [900];

export type TimedWord = {
  text: string;
  startFrame: number;
  endFrame: number;
};

export type CaptionPage = {
  words: TimedWord[];
  startFrame: number;
  endFrame: number;
};

export type CaptionIssues = {
  errors: string[];
  warnings: string[];
};

export type NormalizeResult = { words: CaptionWord[] } & CaptionIssues;

export type CaptionSettings = {
  fps: number;
  maxWordsPerPage: number;
  offsetSeconds: number;
  leadFrames: number;
};

export type SettingsResult = { settings: CaptionSettings } & CaptionIssues;

export type PagesResult = { pages: CaptionPage[] } & CaptionIssues;
