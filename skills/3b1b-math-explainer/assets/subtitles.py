"""Single-line captions cut only at observed word boundaries."""
import math
import re
import unicodedata


def canonical(text):
    # Normalize for matching provider tokens only. Displayed text stays byte-for-byte equivalent.
    return ''.join(c for c in unicodedata.normalize('NFKC', text).casefold()
                   if not c.isspace() and not unicodedata.category(c).startswith('P'))


def single(text):
    if not isinstance(text, str) or not text.strip() or text.splitlines() != [text]:
        raise ValueError("Expected one nonempty line")
    return text


def split_verbatim(text, limit=20):
    single(text)
    phrases = re.findall(r'[^，。！？：；]+[，。！？：；]*', text)
    if ''.join(phrases) != text:
        raise ValueError("Provide explicit chunks for this punctuation")
    chunks = []
    for phrase in phrases:
        if len(phrase) > limit:
            raise ValueError("Split at an observed phrase boundary: "+phrase)
        if chunks and len(chunks[-1]+phrase) <= limit and chunks[-1][-1] not in '。！？：；':
            chunks[-1] += phrase
        else:
            chunks.append(phrase)
    return chunks


def align_captions(text, alignment, chunks=None):
    single(text)
    if alignment['source_text'] != text:
        raise ValueError("Source and narration differ")
    duration = float(alignment['duration'])
    if not math.isfinite(duration) or duration <= 0:
        raise ValueError("Invalid duration")
    chunks = split_verbatim(text) if chunks is None else chunks
    if not isinstance(chunks, list) or ''.join(single(t) for t in chunks) != text:
        raise ValueError("Displayed chunks differ from narration")
    words = [w for s in alignment['sentences'] for w in s['words'] if canonical(w['word'])]
    if not words or canonical(''.join(w['word'] for w in words)) != canonical(text):
        raise ValueError("Provider tokens differ from narration")
    spans = []
    cursor, last_end = 0, 0.
    for w in words:
        start, end = float(w['startTime']), float(w['endTime'])
        if not (0 <= start < end <= duration+.005 and start >= last_end-.005):
            raise ValueError(f"Invalid word timing at {w['word']}")
        size = len(canonical(w['word']))
        spans.append((cursor, cursor+size, start, min(end, duration)))
        cursor += size
        last_end = end
    captions = []
    cursor = 0
    for chunk in chunks:
        stop = cursor+len(canonical(chunk))
        matching = [s for s in spans if s[0] < stop and s[1] > cursor]
        if not matching or matching[0][0] != cursor or matching[-1][1] != stop:
            raise ValueError("Caption crosses a timed token")
        captions.append(dict(text=chunk, start=matching[0][2], speech_end=matching[-1][3]))
        cursor = stop
    for i, cue in enumerate(captions):
        deadline = captions[i+1]['start'] if i+1 < len(captions) else duration
        cue['end'] = min(deadline, cue['speech_end']+.18)
        if cue['end'] <= cue['start'] or cue['speech_end'] > deadline+.005:
            raise ValueError("Spoken words extend beyond caption")
    return captions
