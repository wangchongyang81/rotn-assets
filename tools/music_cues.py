"""The game's music cues: what each one should sound like, its tempo, key and loop length.

Read by tools/music_gen_job.py (generation on a GPU) and tools/music_loop.py (loop crafting and encoding).
Realm order and elements follow rotn-src src/game/realms.ts; only the element and terrain words are used.
"""
from __future__ import annotations

STYLE = ("instrumental video game background music for a fantasy RPG, Indian classical instruments blended with a "
         "cinematic orchestra, steady tempo and even energy from start to end, no vocals, no intro, no ending, no fade")

ELEMENT = {
    "earth": "tanpura drone, pakhawaj and frame drums, sarod, low strings, warm and grounded",
    "fire": "dhol and taiko drums, shehnai, brass ostinato, driving and fierce",
    "water": "santoor, bansuri flute, harp arpeggios, soft strings, flowing and calm",
    "air": "bansuri flute, sitar, light hand percussion, airy strings, open and bright",
    "aether": "swarmandal shimmer, tanpura drone, glassy synth pads, distant choir, ethereal",
    "holy": "veena, temple bells, warm choir pads, strings, serene and majestic",
    "dark": "deep drones, sarangi, low taiko, dissonant strings, ominous and tense",
}

# id, element, terrain words, mood, bpm, key
REALMS = [
    (1, "earth", "red canyon", "steady, ancient", 84, "D minor"),
    (2, "aether", "frozen tundra under a fixed star", "still, cold, wondering", 72, "E minor"),
    (3, "water", "moonlit lake", "dreamy, tidal", 76, "F major"),
    (4, "air", "sunlit steppe", "hopeful, travelling", 100, "G major"),
    (5, "air", "floating sky islands", "soaring, free", 104, "A major"),
    (6, "fire", "volcanic temple", "intense, sacred", 96, "C minor"),
    (7, "holy", "dawn forest", "gentle awakening", 80, "D major"),
    (8, "holy", "crystal caverns", "radiant, glittering", 88, "E major"),
    (9, "fire", "ash wastes", "wrathful, smouldering", 92, "B minor"),
    (10, "earth", "marble halls of law", "stately, solemn", 78, "G minor"),
    (11, "water", "drowned city at night", "dark, mysterious", 70, "C# minor"),
    (12, "aether", "desert of titan bones", "vast, ancient, haunting", 74, "F# minor"),
    (13, "holy", "high mountain peaks", "balanced, meditative", 76, "C major"),
    (14, "air", "spiral of turning seasons", "cyclical, lilting", 96, "A minor"),
    (15, "fire", "great forge", "hammering, mighty", 100, "D minor"),
    (16, "earth", "dense jungle", "lush, rhythmic, alive", 98, "E minor"),
    (17, "dark", "clockwork of devouring time", "ticking, uneasy", 90, "B minor"),
    (18, "water", "healing hot springs", "soothing, tender", 72, "Bb major"),
    (19, "holy", "white spires of a vow", "noble, resolute", 84, "Eb major"),
    (20, "earth", "ordered farm plains", "peaceful, pastoral", 88, "F major"),
    (21, "holy", "royal court", "dignified, courtly", 82, "Ab major"),
    (22, "holy", "twin cities of friendship", "warm, festive", 102, "G major"),
    (23, "water", "boundless open ocean", "expansive, rolling", 80, "D minor"),
    (24, "air", "storm-wracked thunder peaks", "stormy, heroic", 108, "C minor"),
    (25, "earth", "busy bazaar of fortune", "lively, playful", 106, "A minor"),
    (26, "fire", "hall of sun mirrors", "blazing, proud", 94, "E major"),
    (27, "earth", "crossroads of ten thousand roads", "wandering, curious", 92, "D major"),
    (28, "holy", "solar sanctuary", "luminous, uplifting", 86, "B major"),
    (29, "earth", "divine foundry of the artificer", "industrious, inventive", 98, "F minor"),
    (30, "aether", "lotus lake of peace", "tranquil, floating", 68, "Eb major"),
    (31, "air", "miniature world of giants' steps", "whimsical, light", 110, "C major"),
    (32, "aether", "genesis of all things", "cosmic, awe-struck", 72, "A major"),
    (33, "dark", "throne of the final offering", "grim, climactic, dread", 80, "C minor"),
]

# cue, caption, bpm, key, loop seconds (0 = stinger), generated seconds
SPECIAL = [
    ("title", "main title theme, sweeping and mysterious, solo bansuri melody over tanpura drone, sitar, swelling strings, "
              "a sense of an epic journey across thirty-three worlds", 76, "D minor", 64),
    ("nexus", "a mystical hub between worlds, shimmering swarmandal, glassy pads, slow sitar phrases, tanpura drone, "
              "calm and wondering", 80, "A minor", 60),
    ("haven", "a cosy home village, gentle santoor and bansuri, soft tabla, warm strings, safe and peaceful", 72, "F major", 60),
    ("battle", "fast heroic battle music, driving dhol and tabla rhythm, aggressive strings ostinato, sitar riffs, brass hits, "
               "urgent and exciting", 140, "E minor", 48),
    ("boss", "epic boss battle, massive taiko and dhol, full orchestra, dark choir, distorted sarangi, relentless and menacing", 150,
             "C minor", 52),
]
STINGERS = [
    ("victory", "short triumphant victory fanfare, brass and strings, shehnai flourish, bright final chord", 112, "C major"),
    ("defeat", "short sorrowful defeat motif, solo sarangi over low strings, falling phrase, sombre final chord", 64, "A minor"),
]


# Cues whose first takes came back mostly silent or with long rests: the sparse moods ("boundless", "solo ... mysterious") let the
# model leave long rests. The extra words ask for a full ensemble from the first bar.
DENSER = {
    "realm-23": "constant rolling rhythm from the first bar, full ensemble playing throughout, tabla and santoor ostinato",
    "title": "full ensemble playing throughout, steady tabla pulse under the melody, no pauses",
    "realm-07": "steady rhythm from the first bar, full ensemble playing throughout, no pauses",
    "realm-32": "steady rhythm from the first bar, full ensemble playing throughout, no pauses",
    "realm-33": "steady rhythm from the first bar, full ensemble playing throughout, no pauses",
}
# A caption that replaces the cue's own: the title's "solo ... over tanpura drone ... mysterious" came back as
# long rests in six takes of six.
RECAPTION = {
    "title": "main title theme of an epic fantasy RPG, heroic and mysterious, full orchestra with strings and brass, "
             "bansuri lead melody, sitar countermelody, tabla and dhol rhythm driving every bar, a journey across "
             "thirty-three worlds, full ensemble playing throughout, no pauses",
    # "gentle awakening" with the holy palette came back near-silent or full of rests in eight takes of eight.
    "realm-07": "sunrise in a sacred forest, warm and uplifting, veena melody over strings, temple bells, soft choir pads, "
                "gentle tabla rhythm in every bar, full ensemble playing throughout, no pauses",
}


def bar_seconds(bpm: int) -> float:
    return 240.0 / bpm


def loop_bars(bpm: int, target_s: float) -> int:
    """Whole bars, a multiple of four, nearest the target length."""
    return max(8, 4 * round(target_s / bar_seconds(bpm) / 4))


def cues() -> list[dict]:
    out = []
    for rid, el, terrain, mood, bpm, key in REALMS:
        caption = f"{terrain}, {mood}, {ELEMENT[el]}, {STYLE}"
        bars = loop_bars(bpm, 68)
        out.append({"cue": f"realm-{rid:02d}", "caption": caption[:510], "bpm": bpm, "key": key, "bars": bars, "loop": True})
    for cue, cap, bpm, key, target in SPECIAL:
        out.append({"cue": cue, "caption": f"{cap}, {STYLE}"[:510], "bpm": bpm, "key": key, "bars": loop_bars(bpm, target), "loop": True})
    for cue, cap, bpm, key in STINGERS:
        out.append({"cue": cue, "caption": f"{cap}, instrumental, no vocals, video game jingle", "bpm": bpm, "key": key, "bars": 0, "loop": False})
    for c in out:
        if c["cue"] in RECAPTION:
            c["caption"] = f"{RECAPTION[c['cue']]}, {STYLE}"[:510]
        elif c["cue"] in DENSER:
            c["caption"] = f"{DENSER[c['cue']]}, {c['caption']}"[:510]
        # Room for a skipped opening and a search margin around the loop's end.
        c["duration"] = 12.0 if not c["loop"] else round(c["bars"] * bar_seconds(c["bpm"]) + 10 * bar_seconds(c["bpm"]) + 4, 1)
    return out


if __name__ == "__main__":
    import json
    print(json.dumps(cues(), indent=1))
