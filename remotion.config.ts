// All render settings come from video.config.json (single source of truth).
import { Config } from "@remotion/cli/config";
import cfg from "./video.config.json";

Config.setCodec(cfg.render.codec as "h264");
Config.setChromiumOpenGlRenderer(cfg.render.gl as "swangle");
Config.setConcurrency(cfg.render.concurrency);
Config.setOverwriteOutput(true);
