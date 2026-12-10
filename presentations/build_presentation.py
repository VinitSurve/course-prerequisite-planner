"""
Build the four-slide presentation for Case Study No. 02:
Prerequisite Planner for University Courses.

Output:
    presentations/prerequisite_planner_presentation.pptx
"""

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt


ROOT = Path(__file__).resolve().parent.parent
RESULTS_DIR = ROOT / "results"
OUTPUT_PPTX = Path(__file__).resolve().parent / "prerequisite_planner_presentation.pptx"

SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)

FONT_FAMILY = "Arial"

# Color palette
NAVY = RGBColor(15, 23, 42)         # #0F172A
SLATE_800 = RGBColor(30, 41, 59)    # #1E293B
SLATE_600 = RGBColor(71, 85, 105)   # #475569
SLATE_300 = RGBColor(203, 213, 225) # #CBD5E1
BG_LIGHT = RGBColor(248, 250, 252)  # #F8FAFC
WHITE = RGBColor(255, 255, 255)

BLUE = RGBColor(2, 132, 199)        # #0284C7
BLUE_SOFT = RGBColor(224, 242, 254) # #E0F2FE
BLUE_LIGHT = RGBColor(147, 197, 253)# #93C5FD
DARK_BLUE = RGBColor(30, 58, 138)   # #1E3A8A

AMBER = RGBColor(217, 119, 6)       # #D97706
AMBER_SOFT = RGBColor(254, 243, 199)# #FEF3C7

RED = RGBColor(220, 38, 38)         # #DC2626
RED_SOFT = RGBColor(254, 226, 226)  # #FEE2E2

GREEN = RGBColor(5, 150, 105)       # #059669
GREEN_SOFT = RGBColor(209, 250, 229)# #D1FAE5


def set_slide_background(slide, color=BG_LIGHT):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_header_and_footer(slide, title, subtitle, slide_num, total_slides=4):
    # Top header bar
    header = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), SLIDE_W, Inches(0.92)
    )
    header.fill.solid()
    header.fill.fore_color.rgb = NAVY
    header.line.fill.background()

    # Accent underline
    accent = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0), Inches(0.92), SLIDE_W, Inches(0.04)
    )
    accent.fill.solid()
    accent.fill.fore_color.rgb = BLUE
    accent.line.fill.background()

    # Title text
    tb = slide.shapes.add_textbox(Inches(0.55), Inches(0.10), Inches(10.8), Inches(0.45))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    run = p.add_run()
    run.text = title
    run.font.name = FONT_FAMILY
    run.font.size = Pt(23)
    run.font.bold = True
    run.font.color.rgb = WHITE

    # Subtitle text
    sb = slide.shapes.add_textbox(Inches(0.55), Inches(0.54), Inches(11.0), Inches(0.30))
    stf = sb.text_frame
    stf.word_wrap = True
    stf.margin_left = stf.margin_right = stf.margin_top = stf.margin_bottom = 0
    sp = stf.paragraphs[0]
    srun = sp.add_run()
    srun.text = subtitle
    srun.font.name = FONT_FAMILY
    srun.font.size = Pt(11.5)
    srun.font.color.rgb = BLUE_LIGHT

    # Slide pill badge
    badge = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(12.05), Inches(0.24), Inches(0.80), Inches(0.42)
    )
    badge.fill.solid()
    badge.fill.fore_color.rgb = DARK_BLUE
    badge.line.color.rgb = BLUE
    badge.line.width = Pt(1)
    btf = badge.text_frame
    btf.vertical_anchor = MSO_ANCHOR.MIDDLE
    btf.margin_left = btf.margin_right = btf.margin_top = btf.margin_bottom = 0
    bp = btf.paragraphs[0]
    bp.alignment = PP_ALIGN.CENTER
    brun = bp.add_run()
    brun.text = f"{slide_num} / {total_slides}"
    brun.font.name = FONT_FAMILY
    brun.font.size = Pt(11)
    brun.font.bold = True
    brun.font.color.rgb = WHITE

    # Footer
    fb = slide.shapes.add_textbox(Inches(0.55), Inches(7.14), Inches(12.23), Inches(0.26))
    ftf = fb.text_frame
    ftf.margin_left = ftf.margin_right = ftf.margin_top = ftf.margin_bottom = 0
    fp = ftf.paragraphs[0]
    frun = fp.add_run()
    frun.text = "Case Study No. 02 — Prerequisite Planner for University Courses  |  Python 3.13.18  |  Kahn vs. Iterative DFS"
    frun.font.name = FONT_FAMILY
    frun.font.size = Pt(9.5)
    frun.font.color.rgb = SLATE_600


def add_card(
    slide,
    left,
    top,
    width,
    height,
    title,
    bullets,
    accent_color=BLUE,
    fill_color=WHITE,
    title_size=13.5,
    body_size=11,
):
    # Outer card box
    card = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height)
    )
    card.adjustments[0] = 0.03
    card.fill.solid()
    card.fill.fore_color.rgb = fill_color
    card.line.color.rgb = SLATE_300
    card.line.width = Pt(1)

    # Left accent bar inside card
    bar = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(left), Inches(top + 0.08), Inches(0.08), Inches(height - 0.16)
    )
    bar.fill.solid()
    bar.fill.fore_color.rgb = accent_color
    bar.line.fill.background()

    # Text frame
    tb = slide.shapes.add_textbox(
        Inches(left + 0.20), Inches(top + 0.12), Inches(width - 0.32), Inches(height - 0.22)
    )
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    p0 = tf.paragraphs[0]
    p0.space_after = Pt(5)
    r0 = p0.add_run()
    r0.text = title
    r0.font.name = FONT_FAMILY
    r0.font.size = Pt(title_size)
    r0.font.bold = True
    r0.font.color.rgb = NAVY

    for item in bullets:
        p = tf.add_paragraph()
        p.space_after = Pt(5.5)
        if isinstance(item, tuple):
            lead, rest = item
            r_lead = p.add_run()
            r_lead.text = f"• {lead}: "
            r_lead.font.name = FONT_FAMILY
            r_lead.font.size = Pt(body_size)
            r_lead.font.bold = True
            r_lead.font.color.rgb = SLATE_800

            r_rest = p.add_run()
            r_rest.text = rest
            r_rest.font.name = FONT_FAMILY
            r_rest.font.size = Pt(body_size)
            r_rest.font.color.rgb = SLATE_800
        else:
            r = p.add_run()
            r.text = f"• {item}"
            r.font.name = FONT_FAMILY
            r.font.size = Pt(body_size)
            r.font.color.rgb = SLATE_800

    return card


def add_node_box(slide, cx, cy, label, fill_color=BLUE_SOFT, border_color=BLUE, w=1.22, h=0.48):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(cx - w / 2),
        Inches(cy - h / 2),
        Inches(w),
        Inches(h),
    )
    shape.adjustments[0] = 0.22
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    shape.line.color.rgb = border_color
    shape.line.width = Pt(1.5)
    tf = shape.text_frame
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = label
    r.font.name = FONT_FAMILY
    r.font.size = Pt(11)
    r.font.bold = True
    r.font.color.rgb = NAVY
    return shape


def add_arrow_line(slide, x1, y1, x2, y2, color=SLATE_600, width_pt=1.75):
    conn = slide.shapes.add_connector(
        1, Inches(x1), Inches(y1), Inches(x2), Inches(y2)  # 1 = MSO_CONNECTOR.STRAIGHT
    )
    conn.line.color.rgb = color
    conn.line.width = Pt(width_pt)
    # Add triangle arrowhead on end via XML
    ln = conn.line._get_or_add_ln()
    from pptx.oxml import parse_xml
    from pptx.oxml.ns import nsdecls
    ln.append(parse_xml(f'<a:tailEnd {nsdecls("a")} type="triangle" w="med" len="med"/>'))
    return conn


def style_table_cell(cell, text, bold=False, font_size=10, color=SLATE_800, bg=None, align=PP_ALIGN.LEFT):
    if bg is not None:
        cell.fill.solid()
        cell.fill.fore_color.rgb = bg
    cell.vertical_anchor = MSO_ANCHOR.MIDDLE
    cell.margin_left = Inches(0.08)
    cell.margin_right = Inches(0.08)
    cell.margin_top = Inches(0.04)
    cell.margin_bottom = Inches(0.04)
    tf = cell.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = text
    r.font.name = FONT_FAMILY
    r.font.size = Pt(font_size)
    r.font.bold = bold
    r.font.color.rgb = color


def build_slide_1(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_background(slide)
    add_header_and_footer(
        slide,
        "Problem and Motivation",
        "Case Study No. 02 — University Course Prerequisite Planning as Directed Graph Ordering",
        1,
    )

    # Left column cards
    add_card(
        slide,
        left=0.55,
        top=1.15,
        width=6.05,
        height=1.75,
        title="1. University Course Prerequisite Problem",
        bullets=[
            ("Constraint", "Foundational courses must be completed before dependent courses."),
            ("Challenge", "Large catalogs require automated scheduling and cycle detection."),
            ("Infeasible Case", "Circular dependencies (e.g., A → B → A) prevent course completion."),
        ],
        accent_color=BLUE,
    )

    add_card(
        slide,
        left=0.55,
        top=3.05,
        width=6.05,
        height=2.00,
        title="2. Directed Graph Representation G = (V, E)",
        bullets=[
            ("Vertices (V)", "Unique course identifiers (validated non-empty strings)."),
            ("Edge Direction", "(u, v) ∈ E means prerequisite u → dependent course v."),
            ("Topological Order", "Bijection π with π(u) < π(v) for all (u, v) ∈ E; exists iff G is a DAG."),
            ("Data Structures", "Adjacency list (O(V + E)) and in-degree map built in src/graph.py."),
        ],
        accent_color=DARK_BLUE,
    )

    add_card(
        slide,
        left=0.55,
        top=5.20,
        width=6.05,
        height=1.75,
        title="3. Project Objectives",
        bullets=[
            ("Correctness", "Compute valid schedules or report cycles (including self-loops)."),
            ("Linear Efficiency", "Evaluate two O(V + E) algorithms: Kahn vs. iterative DFS."),
            ("Empirical Analysis", "Measure runtime, tracemalloc memory, and ops up to V = 50,000."),
        ],
        accent_color=GREEN,
    )

    # Right column: Visual diagram card
    panel = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.82), Inches(1.15), Inches(5.96), Inches(5.80)
    )
    panel.adjustments[0] = 0.02
    panel.fill.solid()
    panel.fill.fore_color.rgb = WHITE
    panel.line.color.rgb = SLATE_300
    panel.line.width = Pt(1)

    ptb = slide.shapes.add_textbox(Inches(7.05), Inches(1.28), Inches(5.5), Inches(0.45))
    ptf = ptb.text_frame
    ptf.margin_left = ptf.margin_top = 0
    pp = ptf.paragraphs[0]
    pr = pp.add_run()
    pr.text = "Example Prerequisite DAG (src/main.py)"
    pr.font.name = FONT_FAMILY
    pr.font.size = Pt(14)
    pr.font.bold = True
    pr.font.color.rgb = NAVY

    psub = ptf.add_paragraph()
    psr = psub.add_run()
    psr.text = "Edge direction: prerequisite → dependent course"
    psr.font.name = FONT_FAMILY
    psr.font.size = Pt(10.5)
    psr.font.color.rgb = SLATE_600

    # DAG Nodes (6 courses from src/main.py)
    # Column 1 (in-degree 0): MATH101, CS101, OS101
    add_node_box(slide, 7.80, 2.30, "MATH101", BLUE_SOFT, BLUE)
    add_node_box(slide, 7.80, 3.25, "CS101", BLUE_SOFT, BLUE)
    add_node_box(slide, 7.80, 4.18, "OS101", GREEN_SOFT, GREEN)

    # Column 2: CS201, DB101
    add_node_box(slide, 9.85, 2.75, "CS201", AMBER_SOFT, AMBER)
    add_node_box(slide, 9.85, 3.70, "DB101", AMBER_SOFT, AMBER)

    # Column 3: CS301
    add_node_box(slide, 11.85, 2.75, "CS301", BLUE_SOFT, DARK_BLUE)

    # DAG Arrows
    add_arrow_line(slide, 8.41, 2.35, 9.24, 2.68, SLATE_600)  # MATH101 -> CS201
    add_arrow_line(slide, 8.41, 3.20, 9.24, 2.82, SLATE_600)  # CS101 -> CS201
    add_arrow_line(slide, 8.41, 3.35, 9.24, 3.66, SLATE_600)  # CS101 -> DB101
    add_arrow_line(slide, 10.46, 2.75, 11.24, 2.75, SLATE_600)# CS201 -> CS301

    # Valid output callout
    ok_box = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(7.05), Inches(4.72), Inches(5.50), Inches(0.82)
    )
    ok_box.adjustments[0] = 0.08
    ok_box.fill.solid()
    ok_box.fill.fore_color.rgb = GREEN_SOFT
    ok_box.line.color.rgb = GREEN
    ok_box.line.width = Pt(1)
    otf = ok_box.text_frame
    otf.word_wrap = True
    otf.vertical_anchor = MSO_ANCHOR.MIDDLE
    otf.margin_left = Inches(0.16)
    otf.margin_right = Inches(0.16)
    otf.margin_top = Inches(0.06)
    otf.margin_bottom = Inches(0.06)
    op = otf.paragraphs[0]
    op.alignment = PP_ALIGN.LEFT
    op.space_after = Pt(2)
    or1 = op.add_run()
    or1.text = "Valid Topological Order (Kahn output):"
    or1.font.name = FONT_FAMILY
    or1.font.size = Pt(10.5)
    or1.font.bold = True
    or1.font.color.rgb = GREEN
    op2 = otf.add_paragraph()
    op2.alignment = PP_ALIGN.LEFT
    or2 = op2.add_run()
    or2.text = "MATH101 → CS101 → OS101 → CS201 → DB101 → CS301"
    or2.font.name = FONT_FAMILY
    or2.font.size = Pt(10.0)
    or2.font.bold = True
    or2.font.color.rgb = NAVY

    # Cycle detection example box
    cyc_box = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(7.05), Inches(5.72), Inches(5.50), Inches(1.02)
    )
    cyc_box.adjustments[0] = 0.08
    cyc_box.fill.solid()
    cyc_box.fill.fore_color.rgb = RED_SOFT
    cyc_box.line.color.rgb = RED
    cyc_box.line.width = Pt(1)
    ctf = cyc_box.text_frame
    ctf.word_wrap = True
    ctf.vertical_anchor = MSO_ANCHOR.MIDDLE
    ctf.margin_left = Inches(0.16)
    ctf.margin_right = Inches(0.16)
    ctf.margin_top = Inches(0.06)
    ctf.margin_bottom = Inches(0.06)
    cp = ctf.paragraphs[0]
    cp.alignment = PP_ALIGN.LEFT
    cp.space_after = Pt(2)
    cr1 = cp.add_run()
    cr1.text = "Cycle Detection Example (Invalid Curriculum):"
    cr1.font.name = FONT_FAMILY
    cr1.font.size = Pt(10.5)
    cr1.font.bold = True
    cr1.font.color.rgb = RED
    cp2 = ctf.add_paragraph()
    cp2.alignment = PP_ALIGN.LEFT
    cr2 = cp2.add_run()
    cr2.text = "A → B → C → A  (or self-loop A → A)"
    cr2.font.name = FONT_FAMILY
    cr2.font.size = Pt(10.0)
    cr2.font.bold = True
    cr2.font.color.rgb = NAVY
    cp3 = ctf.add_paragraph()
    cp3.alignment = PP_ALIGN.LEFT
    cr3 = cp3.add_run()
    cr3.text = "No valid ordering exists; returns is_possible = False."
    cr3.font.name = FONT_FAMILY
    cr3.font.size = Pt(10.0)
    cr3.font.color.rgb = SLATE_800


def build_slide_2(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_background(slide)
    add_header_and_footer(
        slide,
        "Algorithms and Implementation",
        "Two Linear-Time Topological Sorting Approaches & Modular Architecture",
        2,
    )

    # Top row: Kahn vs Iterative DFS cards
    add_card(
        slide,
        left=0.55,
        top=1.12,
        width=6.00,
        height=3.05,
        title="Kahn's Algorithm (src/kahn.py) — Primary",
        bullets=[
            ("Mechanism", "In-degree elimination using C-level collections.deque."),
            ("Initialization", "Copies indegree map; enqueues all courses with indegree == 0."),
            ("Execution Loop", "Pops left, appends to order, decrements neighbour in-degrees; enqueues when 0."),
            ("Cycle Detection", "If len(result) < |V|, unvisited nodes (indegree > 0) identify cycle_remaining."),
            ("Complexity", "O(V + E) time; O(V) auxiliary space (copy, deque, result)."),
        ],
        accent_color=BLUE,
        body_size=11.3,
    )

    add_card(
        slide,
        left=6.78,
        top=1.12,
        width=6.00,
        height=3.05,
        title="Iterative DFS (src/dfs.py) — Alternative",
        bullets=[
            ("Mechanism", "Depth-first traversal with 3-color state dict (WHITE=0, GRAY=1, BLACK=2)."),
            ("Explicit Stack", "Stack frames [course, next_idx] avoid Python's 1000-frame recursion limit."),
            ("Execution Loop", "Explores outgoing edges; appends BLACK nodes on finish, then reverses list."),
            ("Cycle Detection", "Edge to a GRAY ancestor detects a back edge; returns active GRAY nodes immediately."),
            ("Complexity", "O(V + E) time; O(V) auxiliary space (state dict, explicit stack, result)."),
        ],
        accent_color=AMBER,
        body_size=11.3,
    )

    # Middle section: Architecture pipeline
    arch_bg = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.55), Inches(4.32), Inches(12.23), Inches(1.32)
    )
    arch_bg.adjustments[0] = 0.03
    arch_bg.fill.solid()
    arch_bg.fill.fore_color.rgb = WHITE
    arch_bg.line.color.rgb = SLATE_300
    arch_bg.line.width = Pt(1)

    atb = slide.shapes.add_textbox(Inches(0.75), Inches(4.40), Inches(5.0), Inches(0.28))
    atf = atb.text_frame
    atf.margin_left = atf.margin_top = 0
    ap = atf.paragraphs[0]
    ar = ap.add_run()
    ar.text = "Implementation Architecture & Verification Pipeline"
    ar.font.name = FONT_FAMILY
    ar.font.size = Pt(12.5)
    ar.font.bold = True
    ar.font.color.rgb = NAVY

    boxes = [
        (0.75, "src/graph.py", ["build_graph()", "Validate IDs, dedup edges,", "build adjacency & indegree"], BLUE_SOFT, BLUE),
        (3.85, "src/kahn.py & src/dfs.py", ["Toposort Solvers", "Return order, cycle_remaining,", "and operation stats"], AMBER_SOFT, AMBER),
        (6.95, "tests/ (19 unit tests)", ["test_kahn.py & test_dfs.py", "DAGs, cycles, self-loops,", "1500-node chain (0.004s OK)"], GREEN_SOFT, GREEN),
        (10.05, "benchmarks/ & results/", ["CSV Logs & Plots", "run_benchmarks, workloads,", "analyze_results (32 runs)"], BLUE_SOFT, DARK_BLUE),
    ]
    for idx, (bx, btitle, bdesc_lines, bfill, bborder) in enumerate(boxes):
        box = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE, Inches(bx), Inches(4.72), Inches(2.55), Inches(0.84)
        )
        box.adjustments[0] = 0.08
        box.fill.solid()
        box.fill.fore_color.rgb = bfill
        box.line.color.rgb = bborder
        box.line.width = Pt(1.2)
        btf = box.text_frame
        btf.word_wrap = True
        btf.vertical_anchor = MSO_ANCHOR.MIDDLE
        btf.margin_left = Inches(0.08)
        btf.margin_right = Inches(0.08)
        btf.margin_top = Inches(0.04)
        btf.margin_bottom = Inches(0.04)
        bp0 = btf.paragraphs[0]
        bp0.alignment = PP_ALIGN.CENTER
        bp0.space_after = Pt(2)
        br0 = bp0.add_run()
        br0.text = btitle
        br0.font.name = FONT_FAMILY
        br0.font.size = Pt(10)
        br0.font.bold = True
        br0.font.color.rgb = NAVY

        for line in bdesc_lines:
            bp1 = btf.add_paragraph()
            bp1.alignment = PP_ALIGN.CENTER
            br1 = bp1.add_run()
            br1.text = line
            br1.font.name = FONT_FAMILY
            br1.font.size = Pt(8.8)
            br1.font.color.rgb = SLATE_800

        if idx < len(boxes) - 1:
            add_arrow_line(slide, bx + 2.58, 5.14, bx + 3.07, 5.14, SLATE_600, 1.5)

    # Bottom comparison table
    table_shape = slide.shapes.add_table(3, 5, Inches(0.55), Inches(5.78), Inches(12.23), Inches(1.22))
    table = table_shape.table
    col_widths = [Inches(1.85), Inches(2.35), Inches(2.55), Inches(2.88), Inches(2.60)]
    for i, w in enumerate(col_widths):
        table.columns[i].width = w

    headers = ["Algorithm", "Core Strategy", "Cycle Detection", "Auxiliary Data Structures", "Theoretical Complexity"]
    rows = [
        ["Kahn (src/kahn.py)", "Zero in-degree elimination", "len(result) < |V| after queue empties", "indegree copy, deque, result list", "O(V + E) time, O(V) aux space"],
        ["Iterative DFS (src/dfs.py)", "Post-order finish + reverse", "Back edge to active GRAY vertex", "3-color state dict, list stack frames", "O(V + E) time, O(V) aux space"],
    ]

    for c, h in enumerate(headers):
        style_table_cell(table.cell(0, c), h, bold=True, font_size=10, color=WHITE, bg=NAVY)
    for r_idx, row in enumerate(rows, start=1):
        bg = WHITE if r_idx == 1 else RGBColor(241, 245, 249)
        for c, val in enumerate(row):
            style_table_cell(table.cell(r_idx, c), val, bold=(c == 0), font_size=9.8, color=SLATE_800, bg=bg)


def build_slide_3(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_background(slide)
    add_header_and_footer(
        slide,
        "Experimental Results",
        "Measured Runtime, Peak Allocation (tracemalloc), and Speedup Across 5 Topologies",
        3,
    )

    # Top methodology strip
    meth = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.55), Inches(1.08), Inches(12.23), Inches(0.68)
    )
    meth.adjustments[0] = 0.08
    meth.fill.solid()
    meth.fill.fore_color.rgb = BLUE_SOFT
    meth.line.color.rgb = BLUE
    meth.line.width = Pt(1)
    mtf = meth.text_frame
    mtf.word_wrap = True
    mtf.vertical_anchor = MSO_ANCHOR.MIDDLE
    mtf.margin_left = Inches(0.16)
    mtf.margin_right = Inches(0.16)
    mtf.margin_top = Inches(0.05)
    mtf.margin_bottom = Inches(0.05)
    mp = mtf.paragraphs[0]
    mp.alignment = PP_ALIGN.LEFT
    mr1 = mp.add_run()
    mr1.text = "Methodology: "
    mr1.font.name = FONT_FAMILY
    mr1.font.size = Pt(10.5)
    mr1.font.bold = True
    mr1.font.color.rgb = DARK_BLUE
    mr2 = mp.add_run()
    mr2.text = (
        "sparse_random (V = 100–50,000; E = 3V − 6) + chain, wide, layered, cyclic (V = 100–10,000) on macOS arm64 / Python 3.13.18.  "
        "2 warm-up runs + median of 7 timed runs (perf_counter_ns).  Memory via tracemalloc peak incremental Python allocation (not total process RSS).  32/32 runs validated correct."
    )
    mr2.font.name = FONT_FAMILY
    mr2.font.size = Pt(10.0)
    mr2.font.color.rgb = NAVY

    # Three actual benchmark charts
    charts = [
        (0.55, RESULTS_DIR / "runtime_comparison.png", "Runtime Scaling (log-log)", "Linear O(V+E) growth; Kahn below DFS on all topologies"),
        (4.70, RESULTS_DIR / "memory_comparison.png", "Peak Python Allocation (tracemalloc)", "Baseline ~300 KB at V=10k; DFS spikes on chain/cyclic"),
        (8.85, RESULTS_DIR / "speedup_comparison.png", "Kahn Speedup (DFS time / Kahn time)", "1.58×–1.81× on DAGs; 4.61×–7.28× on pure cyclic"),
    ]

    for cx, img_path, ctitle, ccap in charts:
        frame = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE, Inches(cx), Inches(1.88), Inches(3.93), Inches(3.32)
        )
        frame.adjustments[0] = 0.02
        frame.fill.solid()
        frame.fill.fore_color.rgb = WHITE
        frame.line.color.rgb = SLATE_300
        frame.line.width = Pt(1)

        ctb = slide.shapes.add_textbox(Inches(cx + 0.10), Inches(1.94), Inches(3.73), Inches(0.28))
        ctf = ctb.text_frame
        ctf.margin_left = ctf.margin_top = 0
        cp = ctf.paragraphs[0]
        cp.alignment = PP_ALIGN.CENTER
        cr = cp.add_run()
        cr.text = ctitle
        cr.font.name = FONT_FAMILY
        cr.font.size = Pt(10.5)
        cr.font.bold = True
        cr.font.color.rgb = NAVY

        slide.shapes.add_picture(
            str(img_path), Inches(cx + 0.05), Inches(2.34), width=Inches(3.83)
        )

        cap_tb = slide.shapes.add_textbox(Inches(cx + 0.08), Inches(4.78), Inches(3.77), Inches(0.32))
        cap_tf = cap_tb.text_frame
        cap_tf.word_wrap = True
        cap_tf.margin_left = cap_tf.margin_top = 0
        cap_p = cap_tf.paragraphs[0]
        cap_p.alignment = PP_ALIGN.CENTER
        cap_r = cap_p.add_run()
        cap_r.text = ccap
        cap_r.font.name = FONT_FAMILY
        cap_r.font.size = Pt(9.0)
        cap_r.font.color.rgb = SLATE_600

    # Bottom summary table of key CSV figures
    table_shape = slide.shapes.add_table(6, 7, Inches(0.55), Inches(5.32), Inches(12.23), Inches(1.70))
    t = table_shape.table
    widths = [Inches(2.10), Inches(1.30), Inches(1.75), Inches(1.75), Inches(1.45), Inches(1.94), Inches(1.94)]
    for i, w in enumerate(widths):
        t.columns[i].width = w

    t_headers = ["Topology (Max V)", "Edges (E)", "Kahn Time (ms)", "DFS Time (ms)", "Speedup", "Kahn Mem (KB)", "DFS Mem (KB)"]
    t_rows = [
        ["sparse_random (50,000)", "149,994", "19.423", "32.267", "1.66×", "2,321.043", "2,816.117"],
        ["chain (10,000)", "9,999", "1.916", "3.428", "1.79×", "286.797", "984.930 (3.43×)"],
        ["wide (10,000)", "9,999", "1.928", "3.209", "1.66×", "299.684", "304.117"],
        ["layered (10,000)", "22,500", "2.938", "5.069", "1.73×", "299.684", "304.117"],
        ["cyclic (10,000)", "10,000", "0.328 (0 ops)", "2.390 (20k ops)", "7.28×", "286.664", "1,068.137 (3.73×)"],
    ]

    for c, h in enumerate(t_headers):
        align = PP_ALIGN.LEFT if c == 0 else PP_ALIGN.RIGHT
        style_table_cell(t.cell(0, c), h, bold=True, font_size=9.5, color=WHITE, bg=NAVY, align=align)
    for r_i, row in enumerate(t_rows, start=1):
        bg = WHITE if r_i % 2 == 1 else RGBColor(241, 245, 249)
        if r_i == 5:
            bg = AMBER_SOFT
        for c, val in enumerate(row):
            align = PP_ALIGN.LEFT if c == 0 else PP_ALIGN.RIGHT
            style_table_cell(t.cell(r_i, c), val, bold=(c in (0, 4)), font_size=9.2, color=SLATE_800, bg=bg, align=align)


def build_slide_4(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_background(slide)
    add_header_and_footer(
        slide,
        "Conclusion and Limitations",
        "Key Findings, Practical Guidance, Threats to Validity, and Future Improvements",
        4,
    )

    add_card(
        slide,
        left=0.55,
        top=1.15,
        width=6.00,
        height=2.82,
        title="1. Main Findings & Algorithm Comparison",
        bullets=[
            ("Asymptotic Parity", "Both algorithms scale as O(V + E) and pass all 19 unit tests + 32 benchmark validations."),
            ("Runtime Advantage", "Kahn runs 1.58×–1.81× faster on DAGs due to C-level deque vs. [node, idx] list frames & reverse()."),
            ("Memory Divergence", "Comparable (~300 KB at V=10k) on wide/layered/sparse; DFS uses 3.43× more on deep chains."),
            ("Pure-Cycle Early Exit", "Zero in-degree queue starts empty on cyclic (0 ops vs. 2V ops for DFS → 4.61×–7.28× speedup)."),
        ],
        accent_color=BLUE,
        body_size=11.0,
    )

    add_card(
        slide,
        left=6.78,
        top=1.15,
        width=6.00,
        height=2.82,
        title="2. Practical Conclusion",
        bullets=[
            ("Not Universal Proof", "Benchmarks reflect this Python 3.13 implementation and test topologies—neither is universally faster."),
            ("Primary Choice — Kahn", "Best fit for prerequisite planning: faster in Python, lower memory on deep chains, models term eligibility."),
            ("When DFS Shines", "Explicit GRAY stack directly traces active cycle paths and resists Python's recursion limit."),
            ("Language Caveat", "In compiled languages without heap-allocated stack frames, runtime gaps may narrow or reverse."),
        ],
        accent_color=GREEN,
        body_size=11.0,
    )

    add_card(
        slide,
        left=0.55,
        top=4.15,
        width=6.00,
        height=2.80,
        title="3. Limitations & Threats to Validity",
        bullets=[
            ("Memory Scope", "tracemalloc measures incremental Python heap allocations during sort, not total RSS or pre-built graphs."),
            ("Cyclic Topology Bias", "Cyclic benchmark has 0 sources; a large DAG prefix feeding a small cycle would delay Kahn's exit."),
            ("Scale & Timing Ceiling", "Workloads tested up to V=10,000 (sparse_random to 50,000); microsecond runs face OS jitter."),
            ("Synthetic Inputs", "All 5 workloads are synthetic generators (data/ has no real institutional catalog yet)."),
        ],
        accent_color=RED,
        body_size=11.0,
    )

    add_card(
        slide,
        left=6.78,
        top=4.15,
        width=6.00,
        height=2.80,
        title="4. Potential Future Improvements",
        bullets=[
            ("Real Curriculum Data", "Benchmark actual university course catalogs stored in data/."),
            ("Mixed Cycle Benchmarks", "Test large DAG prefixes connected to small localized cycles."),
            ("Semester-Aware Planning", "Extend Kahn's algorithm to level-by-level (BFS wave) scheduling with term capacity caps."),
            ("Priority Tie-Breaking", "Use a min-heap (heapq) to prioritize core courses, credits, or course codes when multiple are eligible."),
        ],
        accent_color=AMBER,
        body_size=11.0,
    )


def main():
    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H

    build_slide_1(prs)
    build_slide_2(prs)
    build_slide_3(prs)
    build_slide_4(prs)

    OUTPUT_PPTX.parent.mkdir(exist_ok=True)
    prs.save(str(OUTPUT_PPTX))
    print(f"Saved presentation ({len(prs.slides)} slides): {OUTPUT_PPTX}")


if __name__ == "__main__":
    main()
