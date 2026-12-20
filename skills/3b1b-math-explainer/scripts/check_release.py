"""Check local voice placement and a single bright caption band on a dark background.

Designed for short, dark, hard-subbed videos with no music. Does not OCR glyphs.
"""
import argparse
import math
import subprocess
import wave
from pathlib import Path

import av
import numpy as np
from scipy.signal import correlate
from build_track import read, validate, stamp


def track_data(root, folder):
    cues = read(root/'narration.json')
    timing = read(root/'timeline.json')
    plan = read(folder/'caption-plan.json')
    ids = [c['id'] for c in cues]
    if not all(isinstance(i,str) and i and all(c.isalnum() or c in '-_' for c in i) for i in ids):
        raise ValueError("Invalid clip IDs")
    observed = {k:read(root/'audio'/'alignments'/f'{k}.json') for k in ids}
    validate(cues,plan,observed)
    if ids != [t['id'] for t in timing]:
        raise ValueError("Timeline order or IDs differ")
    flat = []
    end = 0.
    for t in timing:
        if not end <= t['start'] < t['end'] or not math.isfinite(t['end']):
            raise ValueError("Invalid timeline")
        end = t['end']
        for part in plan[t['id']]:
            if t['start']+part['end'] > end+.001:
                raise ValueError("Truncated caption")
            flat.append(dict(cue_id=t['id'],text=part['text'],
                             **{k:t['start']+part[k] for k in ('start','speech_end','end')}))
    if read(folder/'captions.json') != flat:
        raise ValueError("Global captions differ from validated cuts")
    expected = '\n\n'.join(f"{i}\n{stamp(c['start'])} --> {stamp(c['end'])}\n{c['text']}"
                            for i,c in enumerate(flat,1))+'\n'
    if (folder/'subtitles.srt').read_text(encoding='utf-8-sig') != expected:
        raise ValueError("SRT differs from validated captions")
    return timing,flat


def check_sound(video,root,timing,fps,stream_offset):
    import hashlib
    with wave.open(str(root/'audio'/f"{timing[0]['id']}.wav"),'rb') as first:
        hz = first.getframerate()
    raw = subprocess.check_output(['ffmpeg','-v','error','-i',str(video),'-map','0:a:0',
                                   '-ac','1','-ar',str(hz),'-f','s16le','-'])
    samples = np.frombuffer(raw,dtype='<i2').astype(float)
    results = []
    for t in timing:
        key = t['id']
        path = root/'audio'/f'{key}.wav'
        info = read(root/'audio'/'alignments'/f'{key}.json')
        if hashlib.sha256(path.read_bytes()).hexdigest() != info['audio_sha256']:
            raise ValueError(f"{key}: stale recording")
        with wave.open(str(path),'rb') as clip:
            if (clip.getframerate(),clip.getnchannels(),clip.getsampwidth()) != (hz,1,2):
                raise ValueError("Expected consistent mono PCM16")
            orig = np.frombuffer(clip.readframes(clip.getnframes()),dtype='<i2').astype(float)
        pred = round((t['start']-stream_offset)*hz)
        margin = round(hz*.15)
        left = max(0,pred-margin)
        local = samples[left:pred+len(orig)+margin]
        if len(local)<len(orig) or not orig.size or orig.std() < 1:
            raise ValueError(f"{key}: silent or truncated")
        i = int(np.argmax(correlate(local,orig,mode='valid',method='fft')))
        score = float(np.corrcoef(orig,local[i:i+len(orig)])[0,1])
        delay = (left+i-pred)/hz
        if not (score > .90 and abs(delay) <= 1/fps):
            raise ValueError(f"{key}: check audio delay {delay:.4f}s, correlation {score:.3f}")
        results.append([key,score,delay])
    return results


def check(video,root,track):
    timing,caps = track_data(root,track)
    proof = [0]*len(caps)
    index = 0
    with av.open(str(video)) as src:
        v = src.streams.video[0]
        if not src.streams.audio:
            raise ValueError("Audio track missing")
        a = src.streams.audio[0]
        fps = float(v.average_rate)
        offset = float((a.start_time or 0)*a.time_base-(v.start_time or 0)*v.time_base)
        sounds = check_sound(video,root,timing,fps,offset)
        h,w = v.height,v.width
        count = 0
        for f in src.decode(v):
            if not count:
                start = f.time
            t = f.time-start
            count += 1
            y = f.to_ndarray(format='gray')
            band = y[round(h*.84):] > 110
            if np.count_nonzero(y[round(h*.81):round(h*.84)] > 85) > 5:
                raise ValueError(f"{t:.3f}s: foreground inside caption gap")
            while index < len(caps) and t >= caps[index]['end']:
                index += 1
            covered = index < len(caps) and caps[index]['start'] <= t
            visible = np.count_nonzero(band) > 12
            if covered != visible:
                if not any(min(abs(t-c[k]) for k in ('start','end')) <= 1/fps+.011 for c in caps):
                    raise ValueError(f"{t:.3f}s: unexpected caption visibility")
            if visible:
                rows,cols = np.where(band)
                if (rows.max()-rows.min() > h*.085 or cols.min() < w*.025 or
                        cols.max() > w*.975 or rows.max() >= len(band)-1):
                    raise ValueError(f"{t:.3f}s: inspect margins or second line")
                if covered:
                    proof[index] += 1
        if not count or abs(t+1/fps-timing[-1]['end']) > 1.05/fps or not all(proof):
            raise ValueError("Check total duration and caption coverage")
    return dict(frames=count,fps=fps,width=w,height=h,visible_frames_per_caption=proof,
                min_correlation=min(x[1] for x in sounds),max_shift_s=max(abs(x[2]) for x in sounds),
                clips=len(sounds),captions=len(caps))


if __name__ == '__main__':
    import json
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('video',type=Path)
    cli.add_argument('version',type=Path)
    cli.add_argument('track',type=Path)
    args = cli.parse_args()
    print(json.dumps(check(args.video,args.version,args.track),indent=2))
