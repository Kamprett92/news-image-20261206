#!/usr/bin/env python3
"""Draw the front page of THE SUNDAY GLOBE for Sunday, 6 December 2026.

Renders a 1024x1024 newspaper front page: masthead, date line, a dominant
lead story, and a two-column grid of eighteen further stories. Deterministic:
same fonts, same text, same pixels on every run.
"""

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
MARGIN = 34
CONTENT_W = W - 2 * MARGIN

PAPER = (248, 244, 233)
INK = (26, 26, 26)
ACCENT = (140, 29, 24)
MUTED = (92, 88, 80)
HAIRLINE = (180, 174, 160)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    lines = []
    for para in text.split("\n"):
        words = para.split()
        if not words:
            lines.append("")
            continue
        cur = words[0]
        for word in words[1:]:
            trial = cur + " " + word
            if draw.textlength(trial, font=fnt) <= max_w:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        lines.append(cur)
    return lines


def draw_tracked(draw, x, y, text, fnt, fill, tracking=2):
    """Draw text with extra space between characters; returns end x."""
    cx = x
    for ch in text:
        draw.text((cx, y), ch, font=fnt, fill=fill)
        cx += draw.textlength(ch, font=fnt) + tracking
    return cx


def text_width(draw, text, fnt, tracking=0):
    w = draw.textlength(text, font=fnt)
    return w + tracking * max(0, len(text) - 1)


LEAD_HEADLINE = "Israel says it killed Hamas military chief Nafez Sabih in Gaza strike"
LEAD_STANDFIRST = (
    "Prime Minister Benjamin Netanyahu and Defence Minister Israel Katz announced "
    "on Sunday that Sabih, head of Hamas's military wing, was killed in an "
    "overnight airstrike on Gaza City by the IDF and Shin Bet. He is the fifth "
    "commander to lead the wing since the war began in October 2023; Hamas "
    "confirmed the killing."
)

# (headline, body) for the eighteen further stories.
STORIES = [
    ("US military executes Nidal Hasan by firing squad",
     "The first US military execution in 65 years, at Fort Hood, Texas. Hasan "
     "was convicted of the 2009 Fort Hood shooting, in which 13 people died."),
    ("Baloch militants kill 8 at Reko Diq mine",
     "Gunmen attacked the copper-and-gold mine in Balochistan, Pakistan, "
     "killing eight workers."),
    ("26 killed in China highway tunnel fire",
     "A truck tyre fire in the Jikeng tunnel in Fujian province killed "
     "26 people."),
    ("Five tankers ablaze near Hormuz; US jet down",
     "Iran's Revolutionary Guard says five tankers caught fire during an "
     "alleged illegal ship-to-ship oil transfer. A US F-16 went down off "
     "Oman; its pilot was rescued by an uncrewed drone boat."),
    ("Russian strikes kill 12 in Ukraine",
     "Strikes hit the Kaniv dam; five were killed and 40 injured in the "
     "south-east. The EU says recent attacks could amount to war crimes."),
    ("Gambia votes with glass marbles",
     "Voters drop glass marbles into drums in the presidential election. "
     "President Adama Barrow seeks a third term against Ousainou Darboe; "
     "results are due today."),
    ("Gaia maps two billion stars",
     "The European Space Agency's Gaia mission released half of its "
     "11-year dataset - a map of about two billion stars."),
    ("Hadjar takes maiden F1 pole in Abu Dhabi",
     "Isack Hadjar claimed his first Formula 1 pole at the season finale "
     "in Abu Dhabi, ahead of Max Verstappen."),
    ("Australia's under-16 social media ban begins",
     "The ban takes effect, affecting about 1.5 million accounts across "
     "the country's social media platforms."),
    ("Papua death toll rises to 62",
     "The death toll in Papua, Indonesia, has risen to 62."),
    ("China tested space-based missile defence",
     "China tested satellite-based missile interception in late October, "
     "Reuters reports exclusively."),
    ("TSMC breaks ground on fifth Arizona fab",
     "The chipmaker broke ground on its fifth Arizona factory, with "
     "President Trump in attendance."),
    ("Nvidia delays quarterly filing",
     "The chipmaker delayed its quarterly 10-Q filing, citing lapses in "
     "internal controls."),
    ("Trump warns of 300% tariffs",
     "President Trump warned firms not building in the United States could "
     "face tariffs of 300%."),
    ("Bitcoin falls below $42,000",
     "Bitcoin dropped below $42,000 for the first time in three years."),
    ("US payrolls fell by 6,000 in November",
     "American employers shed 6,000 jobs in November."),
    ("India's mehndi joins UNESCO heritage list",
     "Mehndi, the art of henna, joined UNESCO's intangible cultural "
     "heritage list."),
    ("Brazil's Lula undergoes two procedures",
     "President Luiz Inacio Lula da Silva had two medical procedures in "
     "Sao Paulo: removal of a basal-cell skin lesion and lower-eyelid surgery."),
]


def measure_grid(draw, head_fnt, body_fnt, col_w):
    """Return the total grid height for the given font sizes."""
    rows = []
    for i in range(0, len(STORIES), 2):
        pair = STORIES[i:i + 2]
        heights = []
        for headline, body in pair:
            hl = wrap(draw, headline, head_fnt, col_w)
            bd = wrap(draw, body, body_fnt, col_w)
            heights.append((len(hl), len(bd)))
        row_h = 0
        for n_hl, n_bd in heights:
            cell_h = n_hl * (head_fnt.size + 4) + 3 + n_bd * (body_fnt.size + 3)
            row_h = max(row_h, cell_h)
        rows.append(row_h)
    gap = 10
    return sum(rows) + gap * (len(rows) - 1), rows


def draw_page():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    y = 28
    # ---- masthead ----
    d.line([(MARGIN, y), (W - MARGIN, y)], fill=INK, width=4)
    y += 12
    mast_fnt = font(SERIF_BOLD, 64)
    mast = "THE SUNDAY GLOBE"
    mw = d.textlength(mast, font=mast_fnt)
    d.text(((W - mw) / 2, y), mast, font=mast_fnt, fill=INK)
    y += 76
    d.line([(MARGIN, y), (W - MARGIN, y)], fill=INK, width=2)
    y += 6
    d.line([(MARGIN, y), (W - MARGIN, y)], fill=INK, width=1)
    y += 12
    # ---- date line ----
    date_fnt = font(SANS_BOLD, 16)
    date_txt = "SUNDAY, 6 DECEMBER 2026"
    dw = text_width(d, date_txt, date_fnt, tracking=3)
    draw_tracked(d, (W - dw) / 2, y, date_txt, date_fnt, INK, tracking=3)
    tag_fnt = font(SANS, 13)
    left_tag = "WORLD NEWS IN ONE PAGE"
    right_tag = "19 STORIES"
    d.text((MARGIN, y + 1), left_tag, font=tag_fnt, fill=MUTED)
    rw = d.textlength(right_tag, font=tag_fnt)
    d.text((W - MARGIN - rw, y + 1), right_tag, font=tag_fnt, fill=MUTED)
    y += 26
    d.line([(MARGIN, y), (W - MARGIN, y)], fill=INK, width=2)
    y += 14

    # ---- lead story ----
    kick_fnt = font(SANS_BOLD, 14)
    kick = "MIDDLE EAST  -  GAZA CITY"
    draw_tracked(d, MARGIN, y, kick, kick_fnt, ACCENT, tracking=2)
    y += 24
    lead_fnt = font(SERIF_BOLD, 44)
    lead_lines = wrap(d, LEAD_HEADLINE, lead_fnt, CONTENT_W)
    for line in lead_lines:
        d.text((MARGIN, y), line, font=lead_fnt, fill=INK)
        y += 52
    y += 4
    stand_fnt = font(SERIF, 15)
    stand_lines = wrap(d, LEAD_STANDFIRST, stand_fnt, CONTENT_W)
    for line in stand_lines:
        d.text((MARGIN, y), line, font=stand_fnt, fill=INK)
        y += 21
    y += 12
    d.line([(MARGIN, y), (W - MARGIN, y)], fill=INK, width=2)
    y += 10

    # ---- section header ----
    sec_fnt = font(SANS_BOLD, 14)
    sec = "THE DAY IN BRIEF"
    draw_tracked(d, MARGIN, y, sec, sec_fnt, INK, tracking=2)
    y += 24

    # ---- two-column grid, font sizes chosen to fit the space left ----
    grid_top = y
    grid_bottom = H - 44  # leave room for the footer line
    col_w = (CONTENT_W - 28) // 2
    col_x = [MARGIN, MARGIN + col_w + 28]
    avail = grid_bottom - grid_top
    chosen = None
    for head_size, body_size in [(16, 13), (15, 13), (15, 12), (14, 12), (14, 11)]:
        hf = font(SANS_BOLD, head_size)
        bf = font(SANS, body_size)
        total, rows = measure_grid(d, hf, bf, col_w)
        if total <= avail:
            chosen = (hf, bf, rows)
            break
    if chosen is None:
        hf = font(SANS_BOLD, 14)
        bf = font(SANS, 11)
        total, rows = measure_grid(d, hf, bf, col_w)
        chosen = (hf, bf, rows)
    head_fnt, body_fnt, rows = chosen

    yy = grid_top
    for r, row_h in enumerate(rows):
        for c in range(2):
            idx = r * 2 + c
            if idx >= len(STORIES):
                break
            headline, body = STORIES[idx]
            x = col_x[c]
            cy = yy
            for line in wrap(d, headline, head_fnt, col_w):
                d.text((x, cy), line, font=head_fnt, fill=INK)
                cy += head_fnt.size + 4
            cy += 3
            for line in wrap(d, body, body_fnt, col_w):
                d.text((x, cy), line, font=body_fnt, fill=(52, 50, 46))
                cy += body_fnt.size + 3
        yy += row_h + 10
        if r < len(rows) - 1:
            d.line([(MARGIN, yy - 5), (W - MARGIN, yy - 5)], fill=HAIRLINE, width=1)

    # ---- footer ----
    foot_fnt = font(SANS, 11)
    foot = "THE SUNDAY GLOBE  -  Sunday, 6 December 2026  -  One day's world news in one page"
    fw = d.textlength(foot, font=foot_fnt)
    d.text(((W - fw) / 2, H - 30), foot, font=foot_fnt, fill=MUTED)

    return img


if __name__ == "__main__":
    page = draw_page()
    page.save("entry.png", format="PNG")
    print("wrote entry.png", page.size)
