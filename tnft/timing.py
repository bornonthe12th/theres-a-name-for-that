"""Narration timing. Every visual event is keyed to a word the narrator says, so a new read
(different voice, pace or small wording change) re-times the whole episode automatically."""
import json, re
from functools import lru_cache

def norm(s): return re.sub(r"[^a-z0-9']", "", s.lower().replace("’", "'"))

class Narration:
    def __init__(self, words_json, audio=None):
        self.words = [(float(t), w) for t, w in json.load(open(words_json))]
        self.n = [norm(w) for _, w in self.words]
        self.audio = audio
        self.end = self.words[-1][0] + 0.8

    @lru_cache(None)
    def times(self, phrase, after=0.0):
        toks = [x for x in (norm(p) for p in phrase.split()) if x]
        for i in range(len(self.n)):
            if self.words[i][0] < after - 0.05: continue
            if all(i + j < len(self.n) and self.n[i + j] == toks[j] for j in range(len(toks))):
                return tuple(self.words[i + j][0] for j in range(len(toks)))
        raise ValueError(f"phrase not in narration after {after:.2f}s: {phrase!r}")

    def at(self, phrase, after=0.0): return self.times(phrase, after)[0]
    def end_of(self, phrase, after=0.0):
        """Approximate time the phrase finishes (start of the following word)."""
        ts = self.times(phrase, after); i = [w[0] for w in self.words].index(ts[-1])
        return self.words[i + 1][0] if i + 1 < len(self.words) else ts[-1] + .5
