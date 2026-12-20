"""Sentence-level local audio timing; no forced word alignment is implied."""
from pathlib import Path
import json, math, wave
from manim import Scene, config
from style import caption, assert_caption_separation

class NarratedScene(Scene):
    def init_narration(self, version_root, topic, *, preview=False):
        if not config.disable_caching:
            raise RuntimeError("Narrated final render requires --disable_caching: CE 0.22.1 may skip add_sound after a cached play")
        if not preview and (config.from_animation_number != 0
                or config.upto_animation_number != math.inf or config.save_last_frame
                or self.renderer.skip_animations):
            raise RuntimeError("Production narration requires a complete render; use preview=True only for explicitly labelled previews")
        self.narration_preview = preview
        self.version_root = Path(version_root)
        selection_file = self.version_root/"tts-selection.json"
        selection = json.loads(selection_file.read_text(encoding="utf-8")) if selection_file.exists() else {}
        self.audio_root = self.version_root/selection.get("audio_subdir", "audio")
        self.cues = [c for c in json.loads((self.version_root/"narration.json").read_text(encoding="utf-8")) if c["topic"]==topic]
        self.cue_log = []
        self.current_caption = None
        self.topic = topic

    def segment(self, index, *animations, intro=(), rate_func=None,
                action_duration=None, action_start=None, intro_duration=0.7, tail=0.25, min_duration=0):
        if not self.narration_preview and self.renderer.skip_animations:
            raise RuntimeError('Production audio cannot be added while animations are skipped')
        cue = self.cues[index-1]
        if 'subtitle' in cue and cue['subtitle'] != cue['text']:
            raise ValueError('Subtitle must equal the complete narration text. Split long text with measured timestamps; never substitute a summary.')
        sound = self.audio_root/(cue["id"]+".wav")
        with wave.open(str(sound), "rb") as audio:
            duration = audio.getnframes()/audio.getframerate()
        if animations and action_duration is None:
            raise ValueError("Specify action_duration from the visual event; do not stretch an action to fill narration")
        values = [duration, intro_duration, tail, min_duration]
        if action_duration is not None: values.append(action_duration)
        if action_start is not None: values.append(action_start)
        if any(not math.isfinite(v) or v < 0 for v in values):
            raise ValueError("Narration timing values must be finite and nonnegative")
        if animations and action_duration <= 0:
            raise ValueError("A visible action needs a positive duration")
        if intro and intro_duration <= 0:
            raise ValueError("Intro animations need a positive duration")
        if action_start is not None and not animations:
            raise ValueError("action_start requires a visible action")
        if action_start is not None and intro and action_start < intro_duration:
            raise ValueError("action_start must not overlap intro animations")
        fps = config.frame_rate
        frames = lambda seconds: math.ceil(seconds * fps - 1e-9)
        intro_frames = frames(intro_duration) if intro else 0
        action_frames = frames(action_duration) if animations else 0
        action_start_frames = frames(action_start) if action_start is not None else intro_frames
        delay_frames = action_start_frames - intro_frames
        tail_frames = frames(tail)
        total_frames = max(frames(duration) + tail_frames,
                           action_start_frames + action_frames + tail_frames, frames(min_duration))
        hold_frames = total_frames - action_start_frames - action_frames - tail_frames
        timing = dict(intro=intro_frames/fps, action=action_frames/fps,
                      delay=delay_frames/fps, action_start=action_start_frames/fps,
                      hold=hold_frames/fps, tail=tail_frames/fps, total=total_frames/fps)
        if self.current_caption is not None: self.remove(self.current_caption)
        self.current_caption = caption(cue["text"])
        assert_caption_separation(*self.mobjects, subtitle=self.current_caption)
        self.add(self.current_caption)
        start = self.time
        self.add_sound(str(sound))
        def wait_until(deadline):
            # Keep updaters active. A half-frame interior duration yields the
            # requested number of CE frames without floating-point boundaries.
            while self.time + 1e-8 < deadline:
                count = max(1, math.ceil((deadline - self.time) * fps - 1e-8))
                self.wait(max(1/fps, (count-.5)/fps), frozen_frame=False)
        intro_start = self.time
        if intro:
            if intro_frames <= 0: raise ValueError("Intro animations need a positive duration")
            self.play(*intro, run_time=timing['intro'])
            assert_caption_separation(*(m for m in self.mobjects if m is not self.current_caption), subtitle=self.current_caption)
        intro_end = self.time
        if delay_frames: wait_until(start + action_start_frames/fps)
        actual_action_start = self.time
        if animations:
            options = {"run_time":timing['action']}
            if rate_func is not None: options["rate_func"] = rate_func
            self.play(*animations, **options)
        actual_action_end = self.time
        assert_caption_separation(*(m for m in self.mobjects if m is not self.current_caption), subtitle=self.current_caption)
        hold_start = self.time
        hold_deadline = max(actual_action_end, start + max(frames(duration),frames(min_duration)-tail_frames)/fps)
        wait_until(hold_deadline)
        hold_end = self.time
        wait_until(hold_end + tail_frames/fps)
        assert_caption_separation(*(m for m in self.mobjects if m is not self.current_caption), subtitle=self.current_caption)
        timing = dict(intro=intro_end-intro_start, delay=actual_action_start-intro_end,
                      action_start=actual_action_start-start, action=actual_action_end-actual_action_start,
                      hold=hold_end-hold_start, tail=self.time-hold_end, total=self.time-start)
        self.cue_log.append(dict(cue, start=start, audio_duration=duration, end=self.time,
                                 timing=timing, preview=self.narration_preview))

    def save_timeline(self):
        target = self.version_root / 'cases'
        target.mkdir(exist_ok=True)
        (target/(self.topic+"-timeline.json")).write_text(json.dumps(self.cue_log,ensure_ascii=False,indent=2),encoding="utf-8")
