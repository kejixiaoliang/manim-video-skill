"""Check literal coverage; optionally reconstruct phrase times from observed words."""
import argparse
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'assets'))
from subtitles import single, align_captions


def unique(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError(f"Duplicate key {key}")
        obj[key] = value
    return obj


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'),object_pairs_hook=unique)


def validate(cues, plan=None, alignments=None):
    if not isinstance(cues,list) or not cues:
        raise ValueError("Empty narration")
    ids = [single(c['id']) for c in cues]
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate narration id")
    if plan is not None and (not isinstance(plan,dict) or set(plan) != set(ids)):
        raise ValueError("Caption and narration IDs differ")
    count = 0
    for c in cues:
        key = c['id']
        text = single(c['text'])
        parts = plan[key] if plan is not None else c.get('subtitles',[c.get('subtitle','')])
        if not isinstance(parts,list) or not parts:
            raise ValueError(f"{key}: no captions")
        chunks = [single(p['text'] if isinstance(p,dict) else p) for p in parts]
        if ''.join(chunks) != text:
            raise ValueError(f"{key}: caption differs from spoken source")
        timed = [isinstance(p,dict) and any(k in p for k in ('start','end','speech_end'))
                 for p in parts]
        if any(timed) or alignments is not None:
            if not all(timed):
                raise ValueError(f"{key}: missing phrase times")
            end = 0.
            for p in parts:
                if not end <= p['start'] < p['end'] or not math.isfinite(p['end']):
                    raise ValueError(f"{key}: overlapping or invalid times")
                if 'speech_end' in p and not p['start'] < p['speech_end'] <= p['end']+.005:
                    raise ValueError(f"{key}: truncated speech")
                end = p['end']
        if alignments is not None:
            expected = align_captions(text,alignments[key],chunks)
            for given, target in zip(parts,expected,strict=True):
                for field in ['start','speech_end','end']:
                    if not abs(given[field]-target[field]) <= .001:
                        raise ValueError(f"{key}: {field} does not match observed timing")
        count += len(parts)
    return count


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("narration",type=Path)
    p.add_argument("--captions",type=Path)
    p.add_argument("--alignments",type=Path)
    a = p.parse_args()
    cues = read(a.narration)
    plan = read(a.captions) if a.captions else None
    observed = None
    if a.alignments:
        observed = {}
        for c in cues:
            key = single(c["id"])
            if not all(k.isalnum() or k in "-_" for k in key):
                p.error("Use plain IDs for alignment filenames")
            observed[key] = read(a.alignments/f"{key}.json")
    n = validate(cues,plan,observed)
    print(f"PASS {len(cues)} cues, {n} exact captions.",
          "Checked provider times." if observed is not None else "Provider times not checked.")


if __name__ == '__main__':
    main()
