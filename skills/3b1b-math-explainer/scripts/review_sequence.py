"""Review decoded video, excluding the caption band from motion estimates.

Cuts and holds are review candidates, never a score. Works with CFR/VFR PTS.
"""
import argparse
import json
import math
from pathlib import Path

import av
import numpy as np
from PIL import Image, ImageDraw


def inspect(video, output, times, width=390, cols=3, floor=.81, hold=1.6):
    if not times or len(times) > 60 or any(t < 0 or not math.isfinite(t) for t in times):
        raise ValueError("Use 1–60 finite, nonnegative timestamps")
    if not (128 <= width <= 960 and 1 <= cols <= 6 and .4 <= floor <= 1 and hold > 0):
        raise ValueError("Check width, columns, action area and hold threshold")
    output = Path(output)
    if output.suffix.lower() not in {'.jpg','.png','.jpeg'}:
        raise ValueError("Use a .png or .jpg output file")
    sample, indices, frames, still, changes = [], [], 0, [], []
    targets = sorted(times)
    prev = quiet = None
    with av.open(str(video)) as src:
        stream = src.streams.video[0]
        height = round(width*stream.height/stream.width)
        if height > 2000 or width*height*len(times) > 70_000_000:
            raise ValueError("Reduce sample count or width")
        canvas = Image.new('RGB', (cols*width, math.ceil(len(times)/cols)*(height+23)), '#181B20')
        draw = ImageDraw.Draw(canvas)
        for f in src.decode(stream):
            if f.time is None:
                raise ValueError("Missing video timestamps")
            if not frames:
                start = f.time
                last = 0.
            t = f.time-start
            if frames and t <= last:
                raise ValueError("Non-increasing presentation timestamps")
            # Decode the complete frame for viewing, downsample luminance for triage.
            luma = f.reformat(width=320, height=180, format="gray").to_ndarray()
            region = luma[:round(180*floor)].astype('int16')
            if prev is not None:
                changed = float(np.mean(np.abs(region-prev) > 14))
                changes.append((changed, t))
                if changed < .0007:
                    if quiet is None:
                        quiet = last
                elif quiet is not None:
                    if last-quiet >= hold:
                        still.append([round(quiet,3),round(last,3)])
                    quiet = None
            while len(sample) < len(targets) and targets[len(sample)] <= t+1e-7:
                i = len(sample)
                x, y = i%cols*width, i//cols*(height+23)
                canvas.paste(f.reformat(width=width, height=height, format="rgb24").to_image(),
                             (x, y+23))
                draw.text((x+8,y+4), f"{t:.3f}s   #{frames}",fill="#F3F6FC")
                # Keep exact float values so a JSON round trip returns the same frame.
                sample.append(t)
                indices.append(frames)
            prev, last = region, t
            frames += 1
        if not frames or len(sample) != len(targets):
            raise ValueError(f"No frame at or after {targets[len(sample)]} seconds")
        if quiet is not None and last-quiet >= hold:
            still.append([round(quiet,3),round(last,3)])
        result = dict(video=Path(video).name, frames=frames, width=stream.width, height=stream.height,
                      fps=str(stream.average_rate), audio_streams=len(src.streams.audio),
                      last_frame_s=last, requested_s=targets, actual_s=sample, frame_numbers=indices,
                      motion_top_fraction=floor, low_motion_intervals_s=still,
                      largest_changes=[dict(t=round(t,3),fraction=round(c,5))
                                       for c,t in sorted(changes,reverse=True)[:8]])
    output.parent.mkdir(exist_ok=True,parents=True)
    canvas.save(output,quality=94)
    output.with_suffix('.json').write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding='utf8')
    return result


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("video",type=Path)
    cli.add_argument("output",type=Path)
    cli.add_argument("--at",nargs="+",type=float,help="Exact seconds, sorted before sampling")
    cli.add_argument("--start",type=float,default=0)
    cli.add_argument("--duration",type=float)
    cli.add_argument("--fps",type=float,default=2,help="Sampling rate when not using --at")
    cli.add_argument("--width",type=int,default=390)
    cli.add_argument("--cols",type=int,default=3)
    cli.add_argument("--floor",type=float,default=.81,help="Fraction of frame height in motion estimate")
    cli.add_argument("--hold",type=float,default=1.6)
    cli.add_argument("--ffmpeg",help=argparse.SUPPRESS)  # Older recipes pass this. PyAV decodes directly.
    a = cli.parse_args()
    times = a.at
    if times is None:
        if a.duration is None:
            with av.open(str(a.video)) as src:
                s = src.streams.video[0]
                if not s.duration or not s.average_rate:
                    cli.error("Supply --at for unknown duration")
                a.duration = float(s.duration*s.time_base)-a.start-.99/float(s.average_rate)
        if a.fps <= 0 or a.duration <= 0 or a.duration*a.fps > 60:
            cli.error("Choose a shorter interval, lower fps, or supply --at")
        times = [a.start+i/a.fps for i in range(math.ceil(a.duration*a.fps))]
    result = inspect(a.video,a.output,times,a.width,a.cols,a.floor,a.hold)
    print(f"{result['frames']} frames, {len(times)} samples. Inspect low-motion ranges",
          result['low_motion_intervals_s'])


if __name__ == "__main__":
    main()
