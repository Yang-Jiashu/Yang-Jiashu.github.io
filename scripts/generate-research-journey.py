"""Generate the two SVGs and their accessible homepage links. Uses only Python 3."""
from html import escape
from math import exp, sin, cos
from pathlib import Path
from textwrap import indent

IMAGES = Path(__file__).resolve().parents[1] / 'images'
INK, GREEN, RED, PAPER = '#263c34', '#316654', '#a44633', '#f8f7f2'
ROUTES = [
    ('Perception', ('How can we get', 'a better view?'), GREEN, [
        ('objects', ('Open-world', 'object detection'), ''),
        ('text', ('Scene text', 'detection'), ''),
        ('space', ('3D vision',), 'EvaGaussians'),
        ('camera', ('Active perception',), 'EyeVLA'),
    ]),
    ('Models & reasoning', ('How can we interpret', 'what we see?'), RED, [
        ('document', ('Document', 'understanding'), ''),
        ('language', ('Knowledge', 'modeling'), 'Kongzi LLM'),
        ('reasoning', ('Multimodal', 'reasoning'), 'AutoThinkRAG'),
        ('agent', ('AI agents',), 'Table QA'),
    ]),
]

# Each node opens its primary source. The section below the diagram also links to related work.
LOOKING_AGAIN = 'https://arxiv.org/abs/2612.19701v1'
EYE = 'https://arxiv.org/pdf/2511.15279'
SURVEY = 'https://yang-jiashu.github.io/document-intelligence-survey/'
WORKS = {
    'street': (
        '2023 · Starting question', 'Seeing details from afar',
        'Can a robot read a label across a room without moving closer? That question led us to build EyeVLA, a system that can aim a camera and zoom in.',
        ('Look, Zoom, Understand · p. 2', EYE + '#page=2')),
    'objects': (
        'Open-world object detection', 'Localizing unfamiliar objects',
        'We trained EyeVLA on Rexverse-2M to find named objects. In Looking Again, I tested how extra views affect 3D detection.',
        ('EyeVLA · p. 8', EYE + '#page=8'),
        ('Looking Again', LOOKING_AGAIN)),
    'text': (
        'Scene text detection', 'Finding text in an image',
        'Beyond OCR covers scene text detection. In this example, a reader locates a date and its label on a scanned form.',
        ('Beyond OCR · p. 17', SURVEY + 'paper.pdf#page=17'),
        ('OCR catalog', SURVEY + 'search.html?category=ocr')),
    'space': (
        '3D vision', 'EvaGaussians',
        'We combined blurred images with event camera data to reconstruct 3D scenes and recover fine detail.',
        ('Read paper', 'https://arxiv.org/abs/2405.20224'),
        ('Looking Again', LOOKING_AGAIN),
        ('Tune-Your-Style', 'https://arxiv.org/abs/2602.00618'),
        ('Sparse views', 'https://arxiv.org/abs/2512.10369')),
    'camera': (
        'Active perception', 'EyeVLA',
        'EyeVLA uses an image and a request to decide how to pan, tilt and zoom a camera. We trained it on 500 real examples.',
        ('Read paper', 'https://arxiv.org/abs/2511.15279')),
    'document': (
        'Document understanding', 'Beyond OCR',
        'We traced how systems read a page, retrieve evidence and use it to answer questions about a document.',
        ('Interactive survey', SURVEY),
        ('Paper', SURVEY + 'paper.pdf'),
        ('DocThinker', 'https://github.com/Yang-Jiashu/Doc-thinker')),
    'language': (
        'Knowledge modeling', 'Kongzi',
        'We trained Kongzi to answer questions about Chinese history, rewarding answers that match historical records.',
        ('Read paper', 'https://arxiv.org/abs/2504.09488v2'),
        ('Models', 'https://huggingface.co/Kongzi-LLM'),
        ('Wenyuan Pavilion', 'https://wenyuan-ge.github.io/')),
    'reasoning': (
        'Multimodal reasoning', 'AutoThinkRAG',
        'A vision-language model finds evidence on a page. A language model uses it to answer the question.',
        ('Read paper', 'https://arxiv.org/abs/2603.05551'),
        ('DocThinker', 'https://github.com/Yang-Jiashu/Doc-thinker')),
    'agent': (
        'AI agents', 'Table question answering',
        'At Meituan, I worked on spreadsheet agents. Our survey examines how agents plan and check table operations.',
        ('Beyond OCR · p. 20', SURVEY + 'paper.pdf#page=20'),
        ('LongHorizonOS', 'https://github.com/Yang-Jiashu/LongHorizonOS')),
    'landscape': (
        'Current research', 'Foundation Models',
        'I study how world models and vision-language-action models connect perception, reasoning and action. In SOC, we tested which audio and video tokens to keep.',
        ('Omni-modal Compression can be Surprisingly Simple', 'https://arxiv.org/abs/2611.39519'),
        ('EyeVLA', EYE + '#page=3'),
        ('Current role', '#experience')),
}


# Original paper figures. Some nodes share a paper but illustrate different questions.
SURVEY_PDF = SURVEY + 'paper.pdf'
FIGURES = {
    'street': ('EyeVLA', 1, EYE + '#page=1',
               'A fixed camera misses the requested bottle. EyeVLA zooms in to read its label.'),
    'objects': ('Looking Again', 1, 'https://arxiv.org/pdf/2612.19701v1#page=1',
                'A detector compares the original, zoomed and mirrored views of a street.'),
    'document': ('Beyond OCR', 4, SURVEY_PDF + '#page=6',
                 'One page annotated with region boxes, reading order and a hierarchy of sections.'),
    'text': ('Beyond OCR', 6, SURVEY_PDF + '#page=10',
             'Two boxes mark the date field and the date September 22, 1997 on a scanned form.'),
    'language': ('Kongzi', 1, 'https://arxiv.org/pdf/2504.09488v2#page=1',
                 'Three models respond to a misleading question about the Battle of Changban.'),
    'space': ('EvaGaussians', 1, 'https://arxiv.org/pdf/2405.20224#page=1',
              'Blurry frames and camera events produce a sharp new view of a city block.'),
    'reasoning': ('AutoThinkRAG', 1, 'https://arxiv.org/pdf/2603.05551#page=1',
                  'AutoThinkRAG routes questions through different retrieval paths based on their complexity.'),
    'camera': ('EyeVLA', 2, EYE + '#page=4',
               'An image and a request guide the camera to locate a medicine box and zoom in.'),
    'agent': ('Beyond OCR', 9, SURVEY_PDF + '#page=18',
              'A FinQA example uses two rows of a table to calculate a $94 million change in revenue.'),
    'landscape': ('SOC', 4, 'https://arxiv.org/pdf/2611.39519#page=5',
                  'Simple Omni Compression selects audio and video tokens and uses the question to refine the selection.'),
}


def label(x, y, value, size, style='', color=INK, anchor='middle'):
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" class="{style}" '
            f'font-size="{size}" fill="{color}">{escape(value)}</text>')


def trace(d, color='currentColor', width=1.4, **attrs):
    extra = ''.join(f' {k.replace("_","-")}="{v}"' for k, v in attrs.items())
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}"{extra}/>'


def point(x, y, r, color, **attrs):
    extra = ''.join(f' {k}="{v}"' for k, v in attrs.items())
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}"{extra}/>'


def art(name, x, y, scale=1, color=INK):
    return f'<use href="#{name}" color="{color}" transform="translate({x} {y}) scale({scale})"/>'


def street():
    """A sign seen through a viewfinder, with the same lettering as the text detector."""
    return ''.join([
        trace('M-85 -32v-15h15M70 -47h15v15M-85 31v15h15M70 46h15V31', '#8b9c8f', 1),
        trace('M-74 29h148M-76 32h106M37 32h28M48 35H5', '#8b9c8f', .85),
        trace('M-76 28V-5l15 -6v38M-60 -2h9M-38 -18v-12l10 -3v60M-28 -20l15 5v43'
              'M-13 1l12 -5 14 4v29M16 28v-40l17 -7v47M33 -19l11 5v40M46 27v-32l9 2'
              'M20 -8v4M24 -10v4M28 -12v4M-71 -1v21M-66 -2v24M-23 -10v6M-18 -8v6',
              '#819688', 1, opacity=.77),
        trace('M-52 28v-48l11 -5 10 4v49M-54 -21l13 -6 12 5M-41 -24v52M-14 28V7h26v21'
              'M-16 8h30l-3 5h-24zM-11 16h12v9h-12zM4 28V16h5v12', GREEN, 1.15),
        trace(''.join(f'M{x} {y}v5' for x in (-49, -45, -38, -34) for y in (-15, -5, 5, 15)),
              GREEN, 1.5),
        trace('M-82 28h164M-59 28v-42q0 -6 5 -5M-61 28h4M-75 28v-11M-81 15q1 -12 6 -12t6 12z', INK, 1.1),
        '<rect x="-8" y="-38" width="81" height="32" rx="2" fill="url(#hatch)" stroke="#315f50" stroke-width="1.35"/>',
        f'<rect x="-3" y="-33" width="71" height="22" fill="{PAPER}" stroke="{GREEN}" stroke-width=".9"/>',
        trace('M29 -6v34h5V-6M26 29h11M6 -22h21m-6 -5 6 5 -6 5', GREEN, 1.7),
        label(49, -16, 'A7', 17, 'code', INK),
        trace('M33 -29v-6h6M59 -35h6v6M33 -15v6h6M59 -9h6v-6', RED, 1.6),
        trace('M-85 -43l116 8M-85 -1l116 -9', RED, .85, stroke_dasharray='3 4', opacity=.72),
        point(-85, -22, 2.25, RED),
    ])


def landscape():
    """An isometric terrain with a trajectory linking its sampled states."""
    def project(u, v):
        h = (31 * exp(-((u + .28)**2 + (v + .28)**2) * 4)
             + 19 * exp(-((u - .42)**2 + (v - .33)**2) * 9))
        return (round(44*(u - v), 1), round(13*(u + v) + 11 - h, 1))

    grid = []
    for axis in range(2):
        for i in range(19):
            a = i / 9 - 1
            samples = [project(a, t / 18 - 1) if axis else project(t / 18 - 1, a)
                       for t in range(37)]
            grid.append(trace('M'+' '.join(f'{x},{y}' for x, y in samples), GREEN,
                              1.1 if i in (0, 18) else .78, opacity=.52 if i % 3 else .92))
    return ''.join([
        trace('M-88 16 0 42 88 16M-88 20 0 46 88 20', '#91a394', .8),
        *grid,
        trace('M-63 17Q-42 -12 -24 -9T11 -29Q29 -52 60 -35', RED, 1.8, stroke_dasharray='4 4'),
        trace('M-24 -7v17M11 -27v31M60 -31v47', RED, 1, stroke_dasharray='2 3', opacity=.8),
        point(-63, 17, 2.5, RED), point(-24, -9, 3, RED), point(11, -29, 3, RED),
        point(60, -35, 6.5, 'none', stroke=RED, opacity=.52), point(60, -35, 3.2, RED),
        trace('M-80 -20h8M-76 -24v8M75 -8h8M79 -12v8', '#8b9c8f', 1),
    ])


def symbols():
    """Small diagrams share a 64 x 52 drawing area, centered at the origin."""
    icons = {
        'street': street(),
        'landscape': landscape(),
        'objects': (
            '<path d="M-27 14 -12 -5 1 10 11 -2 26 14Z" fill="url(#hatch)"/>'
            + trace('M-27 14 -12 -5 1 10 11 -2 26 14M-28 15h56M-11 6h-13v-19h21v9M5 5v-16h17V8h-6')
            + trace('M-31 -13v-9h10M21 -22h10v9M-31 13v9h10M21 22h10v-9', GREEN, 1)
            + point(13, -3, 3, RED)),
        'text': (
            trace('M-29 -13 28 -20V13L-29 20ZM-22 13l39 -5', width=1.5)
            + label(-1, 7, 'A7', 23, 'code', GREEN)
            + ''.join(point(x, y, 2.3, RED) for x, y in [(-29,-13), (28,-20), (28,13), (-29,20)])),
        'space': (
            '<path d="M-25 -11 0 1V25L-25 12Z" fill="url(#hatch)"/>'
            + trace('M-25 -11 0 -23 25 -11 25 12 0 25 -25 12ZM-25 -11 0 1 25 -11M0 1V25')
            + trace('M0 -23V0L-25 12M0 0 25 12', width=1, stroke_dasharray='2 3')
            + ''.join(f'<ellipse cx="{int(9*sin(i))}" cy="{int(8*cos(i))}" rx="8" ry="3.7" '
                      f'transform="rotate({19*i-53})" fill="none" stroke="{GREEN}" opacity=".7"/>' for i in range(6))
            + point(0, 0, 2.4, RED)),
        'camera': (
            '<path d="M-20 -9h24v17h-24z" fill="url(#hatch)"/>'
            + trace('M-20 -9h23v17h-23zM3 -4l13 -8V9L3 3M-10 8v9M-16 17h13'
                    'M-26 -1v6q0 15 15 15M-28 -11q14 -19 35 -7M3 -24l5 6 -7 1', width=1.7)
            + trace('M20 -9 31 -15M20 6l11 6M22 -2h9', RED, 1.4)),
        'document': (
            trace('M-22 -16v40h33M-16 -22h27l9 9v32h-36zM11 -22v10h9M-10 -13H4M-10 -7h24'
                  'M-10 0h24v12h-24zM-10 6h24M-1 0v12')
            + '<path d="M-9 1h7v4h-7zM0 7h13v4H0z" fill="currentColor" opacity=".32"/>'),
        'language': (
            trace('M-23 -9 2 -19 22 -7 15 16 -12 18 -23 -9 -3 2 2 -19M-12 18 -3 2 22 -7M-3 2 15 16')
            + ''.join(point(x, y, 4, PAPER, stroke=RED) for x,y in [(-23,-9),(2,-19),(22,-7),(15,16),(-12,18)])
            + point(-3, 2, 5, RED)),
        'reasoning': (
            '<path d="M-26 8 -17 -5 -10 3 -7 0 0 8Z" fill="url(#hatch)"/>'
            + trace('M-29 -18h35v29h-35zM-26 7l9 -12 7 8 4 -4 8 8')
            + point(-4, -10, 2.5, RED)
            + f'<rect x="-5" y="-3" width="34" height="24" fill="{PAPER}" stroke="currentColor" stroke-width="1.5"/>'
            + trace('M1 4h22M1 9h22M1 14h13')),
        'agent': (
            trace('M-27 -18h34v26h-34zM-27 -10H7M-17 -10V8M-27 -1H7'
                  'M15 -9q12 0 12 14M22 1l5 5 5 -5M-16 14q0 7 12 7h4')
            + '<rect x="-16" y="-9" width="11" height="7" fill="currentColor" opacity=".38"/>'
            + trace('M6 15l6 6 13 -13', width=2.1)),
    }
    return ('<defs><pattern id="hatch" width="4" height="4" patternUnits="userSpaceOnUse">'
            '<path d="M0 4 4 0" stroke="#638473" stroke-width=".7" opacity=".7"/></pattern>\n'
            + '\n'.join(f'<g id="{key}">{drawing}</g>' for key, drawing in icons.items())
            + '\n</defs>')


def stop(x, y, color):
    return (point(x, y, 6, PAPER, stroke=color, **{'stroke-width': 1.5})
            + point(x, y, 2.6, color))


def stage(item, x, y, color, compact=False):
    name, lines, work = item
    size, step = (15.5, 18) if compact else (18, 21)
    return ''.join([
        art(name, x, y, .82 if compact else 1, color),
        *(label(x, y+step*(i+2) + (0 if compact else 35), line, size)
          for i, line in enumerate(lines)),
        label(x, y+step*(len(lines)+2) + (0 if compact else 35),
              work, size-1.5, 'project', color) if work else '',
    ])


def group(part, *elements):
    """The homepage animates these layers. The standalone SVG stays complete."""
    return f'<g data-part="{part}">' + ''.join(elements) + '</g>'


def wide():
    bounds = {'street': (0, 90, 222, 270), 'landscape': (1026, 90, 222, 270)}
    out = [
        group('question', label(98, 117, '2023', 16, 'code', RED),
              art('street', 98, 199, .97),
              label(98, 289, 'How can a machine', 23, 'serif'),
              label(98, 316, 'see fine details', 23, 'serif'),
              label(98, 343, 'from a distance?', 23, 'serif')),
        group('answer', label(1150, 117, 'TODAY', 16, 'code', RED),
              art('landscape', 1150, 193, .99),
              label(1150, 278, 'Foundation', 29, 'serif'),
              label(1150, 309, 'Models', 29, 'serif'),
              label(1150, 338, 'World Models & VLA', 17, 'project', GREEN)),
    ]
    for (name, question, color, items), y, divider in zip(ROUTES, (121, 347), (552, 572)):
        layer = [
            group('heading', label(divider-18, y-96, name.upper(), 15, 'code', color, 'end'),
                  trace(f'M{divider} {y-109}v16', '#a6b1a5', 1),
                  label(divider+18, y-95, ' '.join(question), 20, 'question', INK, 'start')),
            trace(f'M210 234C251 234 239 {y} 299 {y}H949C1009 {y} 997 234 1038 234',
                  color, 1.7, data_part='rail'),
        ]
        for x in (444, 624, 804):
            layer.append(trace(f'M{x-4} {y-4}l5 4 -5 4', color, 1.7, data_part='arrow'))
        for x, item in zip((354, 534, 714, 894), items):
            bounds[item[0]] = (x-84, y-81, 168, 164)
            layer.append(group('station', stop(x, y, color), stage(item, x, y-45, color)))
        out.append(group('branch', *layer))
    out += [group('split', trace('M195 234h15', INK, 1.7), stop(210, 234, INK)),
            group('merge', trace('M1038 234h17M1049 229l6 5 -6 5', INK, 1.7), stop(1038, 234, INK))]
    return 1248, 462, out, bounds


def narrow():
    bounds = {'street': (0, 2, 360, 137), 'landscape': (0, 680, 360, 153)}
    out = [
        group('question', art('street', 66, 65, .73),
              label(246, 24, '2023', 13, 'code', RED),
              label(246, 52, 'How can a machine', 20, 'serif'),
              label(246, 75, 'see fine details', 20, 'serif'),
              label(246, 98, 'from a distance?', 20, 'serif')),
        group('answer', art('landscape', 76, 780, .8),
              label(253, 732, 'TODAY', 13, 'code', RED),
              label(253, 762, 'Foundation', 25, 'serif'),
              label(253, 789, 'Models', 25, 'serif'),
              label(253, 816, 'World Models & VLA', 15, 'project', GREEN)),
    ]
    for (name, question, color, items), rail, x in zip(ROUTES, (11, 349), (96, 264)):
        first, second = question
        layer = [
            group('heading', label(x, 180, name.upper(), 12, 'code', color),
                  label(x, 201, first, 15, 'question'),
                  label(x, 218, second, 15, 'question')),
            trace(f'M180 130C180 167 {rail} 118 {rail} 193V626C{rail} 705 180 647 180 691',
                  color, 1.55, data_part='rail'),
        ]
        for y in (319, 429, 539):
            layer.append(trace(f'M{rail-4} {y-3}l4 5 4 -5', color, 1.6, data_part='arrow'))
        for item, y in zip(items, (255, 365, 475, 585)):
            bounds[item[0]] = (2 if rail < x else 182, y-28, 176, 106)
            layer.append(group('station', stop(rail, y+16, color), stage(item, x, y, color, True)))
        out.append(group('branch', *layer))
    out += [group('split', trace('M180 117v13', INK, 1.6), stop(180, 130, INK)),
            group('merge', trace('M180 691v18m-5 -6 5 6 5 -6', INK, 1.6), stop(180, 691, INK))]
    return 360, 835, out, bounds


def svg_links(bounds):
    # These native links also work when the full-size SVG opens in a separate tab.
    for key, (topic, title, summary, primary, *_) in WORKS.items():
        x, y, w, h = bounds[key]
        yield (f'<a href="{escape(primary[1])}" target="_blank" rel="noopener noreferrer" '
               f'aria-label="{escape(topic)} · {escape(title)}">'
               f'<title>{escape(title)} — {escape(summary)}</title>'
               f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6"/></a>')


def render(name, width, height, body, bounds):
    layout = '\n'.join([*body, *svg_links(bounds)])
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="group" aria-labelledby="title" aria-describedby="desc" stroke-linejoin="round" stroke-linecap="round">
<title id="title">Research journey of Jiashu Yang</title>
<desc id="desc">In 2023 I began studying how to see fine details at a distance. Open-world object detection, scene text detection and 3D vision led me to active perception with EyeVLA. In parallel, I explored document understanding, language models, multimodal reasoning and agents. Both paths now inform my research on foundation models, including world models and vision-language-action systems.</desc>
<style>
text {{font-family:Arial,Helvetica,sans-serif}}
.code {{font-family:Consolas,"Liberation Mono",monospace;letter-spacing:1px;font-weight:600}}
.serif,.question,.project {{font-family:"Times New Roman",Times,serif}}
.question,.project {{font-style:italic}}
a rect {{fill:transparent}}
a:hover rect,a:focus rect {{fill:#316654;fill-opacity:.07;stroke:#316654}}
</style>
<rect width="{width}" height="{height}" fill="{PAPER}"/>
{symbols()}
{layout}
</svg>
'''
    (IMAGES / f'{name}.svg').write_text(svg, encoding='utf-8')



def inset(layout, key):
    width, height, _, bounds = layout
    x, y, w, h = bounds[key]
    return ' '.join(f'{p:.4f}%' for p in (
        100*y/height, 100*(width-x-w)/width, 100*(height-y-h)/height, 100*x/width))


def link(url, text, attrs=''):
    target = '' if url.startswith('#') else ' target="_blank" rel="noopener noreferrer"'
    return f'<a href="{escape(url)}"{target}{attrs}>{escape(text)}</a>'


# The two routes reach each column together, so both works stay visible for a full step.
STEPS = [
    ('street',),
    *(tuple(item[0] for item in pair) for pair in zip(ROUTES[0][-1], ROUTES[1][-1])),
    ('landscape',),
]


def homepage_links(desktop, mobile):
    """Hit regions stay linked to their primary sources even without JavaScript."""
    for step, keys in enumerate(STEPS):
        for i, key in enumerate(keys):
            topic, title, _, primary, *_ = WORKS[key]
            name = escape(f'{topic} — {title} · {primary[0]}')
            attrs = f' class="journey-target" aria-label="{name}" aria-describedby="note-{key}" aria-keyshortcuts="ArrowDown"'
            yield f'''<div class="journey-node" data-work="{key}" data-step="{step}" style="--wide: {inset(desktop, key)}; --narrow: {inset(mobile, key)}; --accent: {RED if i else GREEN}">
    {link(primary[1], '', attrs)}
</div>'''


def homepage_details():
    for step, keys in enumerate(STEPS):
        yield f'<div class="journey-step" data-step="{step}">'
        for key in keys:
            topic, title, summary, *sources = WORKS[key]
            paper, number, pdf, alt = FIGURES[key]
            image = f'images/journey-teasers/{key}'
            resources = ''.join(link(url, text) for text, url in sources)
            yield f'''    <article class="journey-work" data-entry="{key}">
        <header><span>{escape(topic)}</span><h3>{escape(title)}</h3></header>
        <p id="note-{key}">{escape(summary)}</p>
        <div class="journey-resources">{resources}</div>
        <a class="journey-teaser" href="{image}.webp" data-paper="{escape(pdf)}" aria-label="Enlarge {escape(paper)} figure {number}" aria-haspopup="dialog" aria-controls="research-art-modal">
            <img src="{image}-small.webp" alt="{escape(alt)}" decoding="async" fetchpriority="low">
            <span><span>{escape(paper)} · </span>Fig. {number}<svg width="14" height="14" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" aria-hidden="true"><circle cx="6.5" cy="6.5" r="5"/><path d="M10 10l4.5 4.5M4.5 6.5h4m-2-2v4"/></svg></span>
        </a>
    </article>'''
        yield '</div>'


def replace_block(html, name, lines):
    start, end = f'<!-- Generated journey {name} -->', f'<!-- End journey {name} -->'
    before, rest = html.split(start)
    _, after = rest.split(end)
    padding = before.split('\n')[-1]
    return f'{before}{start}\n' + indent('\n'.join(lines), padding) + f'\n{padding}{end}{after}'


if __name__ == '__main__':
    desktop, mobile = wide(), narrow()
    render('research-journey', *desktop)
    render('research-journey-mobile', *mobile)
    page = IMAGES.parent / 'index.html'
    html = replace_block(page.read_text(encoding='utf-8'), 'links', homepage_links(desktop, mobile))
    page.write_text(replace_block(html, 'details', homepage_details()), encoding='utf-8')
