import py_compile

with open("main.py", "r", encoding="utf-8") as f:
    src = f.read()

py_block = '''def _pvp_potion_png(color, highlight):
    import struct
    import zlib

    pixels = (
        "................",
        "......OOOO......",
        "......CCCC......",
        "......OOOO......",
        "......OGGO......",
        ".....OGGGGO.....",
        "....OGGGGGGO....",
        "...OGGGGGGGGO...",
        "...OGHLLLLLGO...",
        "...OHLPPPPPLO...",
        "...OLPPPPPPLO...",
        "...OLPPPPPPLO...",
        "....OLLLLLLO....",
        ".....OOOOOO.....",
        "................",
        "................",
    )
    palette = {
        ".": (0, 0, 0, 0),
        "O": (33, 28, 52, 255),
        "C": (167, 94, 50, 255),
        "G": (150, 203, 238, 255),
        "H": (235, 250, 255, 255),
        "L": (*highlight, 255),
        "P": (*color, 255),
    }
    raw = b"".join(
        b"\\0" + bytes(c for p in row for c in palette[p])
        for row in pixels
    )

    def chunk(kind, data):
        return (
            struct.pack(">I", len(data)) + kind + data
            + struct.pack(">I", zlib.crc32(kind + data) & 0xffffffff)
        )

    png = (
        b"\\x89PNG\\r\\n\\x1a\\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", 16, 16, 8, 6, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(raw))
        + chunk(b"IEND", b"")
    )
    return base64.b64encode(png).decode("ascii")


TIER_PNG["instant_health"] = _pvp_potion_png((195, 24, 42), (255, 93, 101))
TIER_PNG["regeneration"] = _pvp_potion_png((123, 42, 149), (225, 109, 202))

for _slug, _icon_key in (
    ("netherite-pot", "instant_health"),
    ("nethpot", "instant_health"),
    ("diamond-pot", "regeneration"),
    ("diapot", "regeneration"),
    ("pot", "regeneration"),
):
    TIER_ICON_OF[_slug] = (_icon_key, "\\U0001F9EA")


'''

css_block = '''
:root {
  --bg:#12101a; --panel:#1b1728; --line:#332944;
  --text:#eeeaf8; --dim:#a59bb9; --green:#ac7aff; --gold:#ffca4f;
}
body {
  background-color:var(--bg);
  background-image:linear-gradient(#ffffff06 1px,transparent 1px),
                   linear-gradient(90deg,#ffffff06 1px,transparent 1px);
  background-size:48px 48px;
}
header {
  background:#12101a;
  padding:14px max(20px,calc(50% - 660px));
}
header input { flex:1 1 200px; max-width:340px; }
header img,.row > img,.podium img,.tag img,.modes img {
  image-rendering:pixelated;
  object-fit:contain;
}
main { max-width:1360px; padding:24px 20px 56px; }
h1 { font-size:clamp(3rem,7vw,5.5rem); }
h2 { font-size:clamp(2rem,4vw,3rem); }
.btn,.box,.badge,select {
  border:2px solid #0b0911;
  box-shadow:inset 0 1px #ffffff24;
}
.btn.go,.modes .btn.on { background:#6940c8; color:#fff; }
.modes { flex-wrap:nowrap; overflow-x:auto; padding-bottom:8px; }
.modes .btn { flex:none; }
.modes img { width:26px; height:26px; }
.row { min-height:70px; border-bottom:1px solid #0b0911; }
.row:nth-of-type(even) { background:#211c30; }
.row > b:last-child { margin-left:auto; }
.podium:not(:empty) {
  background:linear-gradient(180deg,#30224f,#1b1728);
  border:2px solid #0b0911;
  padding:clamp(12px,3vw,32px);
}
.podium button { background:transparent; border:0; }
.podium .p1 img { height:clamp(100px,20vw,220px); }
.podium .p2 img,.podium .p3 img { height:clamp(80px,15vw,165px); }
footer { background:#171322; }
@media (max-width:640px) {
  header input { max-width:none; }
  nav { flex-wrap:wrap; }
  .row .tags { flex-basis:100%; order:1; }
}
'''

assert src.count("def tier_icon(mode: str) -> str:") == 1, "Could not find tier_icon"
assert src.count("</style></head><body>") == 1, "Could not find </style>"

merged = src.replace("def tier_icon(mode: str) -> str:", py_block + "def tier_icon(mode: str) -> str:", 1)
merged = merged.replace("</style></head><body>", css_block + "</style></head><body>", 1)

with open("main.py", "w", encoding="utf-8", newline="") as f:
    f.write(merged)

py_compile.compile("main.py", doraise=True)
print("Successfully merged and compiled main.py.")
