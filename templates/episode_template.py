"""There's a Name for That — Episode NN: <Concept>.
Copy to episodes/epNN_<slug>/episode.py. Replace the cue phrases with the first words of each beat in YOUR script.
Rule: every timing is c.at("word") — the scene re-times itself if the narration is re-recorded."""
import os, math
from tnft.brand import *
from tnft.draw import *
from tnft import straw as SW          # swap for this episode's own metaphor module if needed
from tnft.rig import Track, P, cstate
from tnft.engine import Scene, Episode
from tnft.timing import Narration

HERE = os.path.dirname(os.path.abspath(__file__))
CX = 540

# 0. Cold open — a character mid-situation in frame 0; the narrator's question as kinetic type.
def s_open(c):
    t, d, A = c.t, c.d, c.A
    Q = "<opening question, exactly as narrated>"
    T = c.times(Q)
    lay = layout(Q, F("serif", 68), CX, 300, 880, 84, "center")
    words(d, lay, F("serif", 68), t, A, wtimes=T)
    sam = Track(dict(x=270, y=1950, s=1.3, seed=1, **P("relaxed", turn=.45, lookx=1)), [
        (T[2], P("defend", turn=.45, lookx=1, brow=1), .4)])
    dan = Track(dict(x=840, y=1950, s=1.3, seed=2, **P("point_l", turn=-.45, lookx=-1, angry=.8, talk=.9)), [])
    c.chars([("sam", cstate(sam, t)), ("dan", cstate(dan, t))])

# 1. Series bumper — reuse as is.
def s_title(c):
    t, d, A = c.t, c.d, c.A
    T = c.times("there's a name for that")
    f = F("serifb", 120)
    lay = layout("There’s a Name \\n for That", f, CX, 900, 1000, 130, "center")
    highlight(d, rects(lay, 2, 2), ease(ramp(t, T[2], T[2] + .35)), 120, a=A, pad=10)
    words(d, lay, f, t, A, wtimes=T)
    label(d, (CX, 1150), "episode NN · <concept>", A * E(t, T[-1]), GREY, 24, "ms")

# 2. The term as a dictionary card · 3. the episode's physical metaphor · 4. history/origin ·
# 5. everyday example with the cast · 6. show the mechanism happening · 7. definition card ·
# 8. why it happens · 9. ask yourself · 10. payoff line · 11. end card (copy from ep01).

def cues(ep):
    at = ep.narr.at
    return [(0.0, "pop", 2), (at("there's a name") - .25, "whoosh")]

def build(fmt="vertical"):
    narr = Narration(os.path.join(HERE, "words.json"), os.path.join(HERE, "narration.mp3"))
    sc = [Scene("cold open", 0, s_open, tin="cut", tout="lift"),
          Scene("series title", "there's a name", s_title, tin="rise", lead=.2)]
    return Episode("<Concept>", 0, narr, sc, fmt=fmt, cues=cues, music=dict(music_db=-25, duck_db=-8, sfx_db=-13))
