"""Build the report (Word .docx) from report/report.md and the files in results/ and figures/.

Text comes from report.md. Every table is generated here directly from the results files, so the
tables always match the most recent run. Markers in report.md:
  [[TABLE:name]]  [[FIGURE:n]]  [[EQ:name]]  [[PAGEBREAK]]
Inline markup: **bold**, *italic*, <sub>..</sub>, <sup>..</sup>.

Run:  python report/build_report.py      (needs python-docx)
"""
import csv
import json
import re
from datetime import datetime
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_COLOR_INDEX, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
RES = ROOT / "results"
FIG = ROOT / "figures"
OUT = HERE / "Santa_Barbara_Food_Access_Report.docx"
FONT = "Times New Roman"
NAMES = ["SD 1/10", "DD 1/10", "SD 0.5/10", "DD 0.5/10", "SD 1/20", "DD 1/20"]


def load_json(name):
    return json.loads((RES / name).read_text(encoding="utf-8"))


def load_csv(name, key=None):
    rows = list(csv.DictReader(open(RES / name, encoding="utf-8")))
    return {r[key]: r for r in rows} if key else rows


MAIN = load_json("main_results.json")
COR, PUB, ALT = MAIN["corrected"], MAIN["published"], MAIN["universe"]
SENS = load_json("sensitivity_results.json")
AREA = load_json("study_area_summary.json")
PLACES = load_csv("tract_places.csv", "tract")
BURD = load_csv("tract_burdens.csv", "tract")
INCL = load_csv("inclusion_frequency.csv", "tract")


def fmt(x, d=1):
    return f"{x:,.{d}f}"


def n0(x):
    return f"{int(round(x)):,}"


def place_short(t):
    p = PLACES[t]["place_of_population_center"]
    if p == "outside any place":
        within = PLACES[t]["places_within_tract"]
        return f"Rural area ({within})" if within else "Outside any place"
    return (p.replace(" city", "").replace(" CDP", "").replace("Vandenberg AFB", "Vandenberg SFB")
            .replace("University of California-Santa Barbara", "UC Santa Barbara campus"))


# ---------------------------------------------------------------- document setup
doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Inches(8.5), Inches(11)
for side in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
    setattr(sec, side, Inches(1))
normal = doc.styles["Normal"]
normal.font.name = FONT
normal.font.size = Pt(12)
normal.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
normal.paragraph_format.space_after = Pt(6)
normal.paragraph_format.line_spacing = 1.5
for lvl, size, italic in ((1, 13, False), (2, 12, True)):
    st = doc.styles[f"Heading {lvl}"]
    st.font.name = FONT
    st.font.size = Pt(size)
    st.font.bold = True
    st.font.italic = italic
    st.font.color.rgb = RGBColor(0, 0, 0)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    rf = st.element.rPr.rFonts
    for a in ("w:ascii", "w:hAnsi", "w:cs"):
        rf.set(qn(a), FONT)
    for t in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
        if rf.get(qn(t)) is not None:
            del rf.attrib[qn(t)]
    st.paragraph_format.space_before = Pt(18 if lvl == 1 else 12)
    st.paragraph_format.space_after = Pt(6)
    st.paragraph_format.keep_with_next = True
    st.paragraph_format.line_spacing = 1.15


def add_page_number(section):
    p = section.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    for kind, text in (("begin", None), (None, "PAGE"), ("end", None)):
        if kind:
            el = OxmlElement("w:fldChar")
            el.set(qn("w:fldCharType"), kind)
        else:
            el = OxmlElement("w:instrText")
            el.set(qn("xml:space"), "preserve")
            el.text = text
        run._r.append(el)
    run.font.size = Pt(10)
    run.font.name = FONT


add_page_number(sec)

# ---------------------------------------------------------------- inline markup
TOKEN = re.compile(r"(\*\*|\*|<sub>|</sub>|<sup>|</sup>)")


def add_inline(p, text, size=None, base_bold=False, base_italic=False):
    bold = italic = sub = sup = False
    for part in TOKEN.split(text):
        if part == "**":
            bold = not bold
        elif part == "*":
            italic = not italic
        elif part in ("<sub>", "</sub>"):
            sub = part == "<sub>"
        elif part in ("<sup>", "</sup>"):
            sup = part == "<sup>"
        elif part:
            r = p.add_run(part)
            r.bold = bold or base_bold
            r.italic = italic or base_italic
            if sub:
                r.font.subscript = True
            if sup:
                r.font.superscript = True
            if size:
                r.font.size = Pt(size)
    return p


def para(text, size=None, align=None, space_after=6, line=1.5, indent_hanging=None, keep_next=False, italic=False):
    p = doc.add_paragraph()
    add_inline(p, text, size=size, base_italic=italic)
    pf = p.paragraph_format
    pf.space_after = Pt(space_after)
    pf.line_spacing = line
    if align:
        p.alignment = align
    if indent_hanging:
        pf.left_indent = Inches(indent_hanging)
        pf.first_line_indent = Inches(-indent_hanging)
    pf.keep_with_next = keep_next
    return p


# ---------------------------------------------------------------- equations (native Word math)
def m(tag):
    return OxmlElement("m:" + tag)


def mr(text, plain=False):
    r = m("r")
    if plain:
        rpr = m("rPr")
        sty = m("sty")
        sty.set(qn("m:val"), "p")
        rpr.append(sty)
        r.append(rpr)
    t = m("t")
    t.set(qn("xml:space"), "preserve")
    t.text = text
    r.append(t)
    return r


def msub(base, sub):
    s = m("sSub")
    e = m("e")
    e.append(mr(base))
    b = m("sub")
    b.append(mr(sub))
    s.extend([e, b])
    return s


def mfrac(num, den):
    f = m("f")
    a = m("num")
    a.extend(num)
    b = m("den")
    b.extend(den)
    f.extend([a, b])
    return f


def msum(lower, body):
    nary = m("nary")
    pr = m("naryPr")
    ch = m("chr")
    ch.set(qn("m:val"), "∑")
    pr.append(ch)
    lim = m("limLoc")
    lim.set(qn("m:val"), "undOvr")
    pr.append(lim)
    hide = m("supHide")
    hide.set(qn("m:val"), "1")
    pr.append(hide)
    nary.append(pr)
    lo = m("sub")
    lo.extend(lower)
    nary.append(lo)
    nary.append(m("sup"))
    e = m("e")
    e.extend(body)
    nary.append(e)
    return nary


def mdelim(body, beg="(", end=")"):
    d = m("d")
    pr = m("dPr")
    b = m("begChr")
    b.set(qn("m:val"), beg)
    en = m("endChr")
    en.set(qn("m:val"), end)
    pr.extend([b, en])
    d.append(pr)
    e = m("e")
    e.extend(body)
    d.append(e)
    return d


def equation(parts, number):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.tab_stops.add_tab_stop(Inches(3.25), WD_TAB_ALIGNMENT.CENTER)
    pf.tab_stops.add_tab_stop(Inches(6.5), WD_TAB_ALIGNMENT.RIGHT)
    pf.space_before, pf.space_after, pf.line_spacing = Pt(6), Pt(6), 1.2
    p.add_run("\t")
    om = m("oMath")
    om.extend(parts)
    p._p.append(om)
    p.add_run(f"\t({number})")
    return p


EQ_NUM = {"burden": 1, "shortfall": 2, "minimax": 3}


def eq_burden():
    equation([msub("B", "i"), mr("(s) = "), mr("round", plain=True),
              mdelim([msub("A", "i"), mr("(s) × "), mr("min", plain=True),
                      mdelim([mr("1, "), mfrac([msub("U", "i")], [msub("P", "i")])])], "[", "]")], 1)


def eq_shortfall():
    equation([mr("L(S, e, k) = 100 × "),
              mfrac([msub("O", "e"), mr("(k) − "), msum([mr("i ∈ S")], [msub("B", "i"), mr("(e)")])],
                    [msub("O", "e"), mr("(k)")])], 2)


def eq_minimax():
    equation([mr("minimize ", plain=True), mr("z"), mr("   subject to   ", plain=True), msum([mr("i")], [msub("x", "i")]), mr(" = k,   "),
              msub("x", "i"), mr(" ∈ {0, 1},")], "3a")
    equation([mr("100 "), mfrac([msum([mr("i")], [msub("B", "i"), mr("(e) "), msub("x", "i")])],
                                [msub("O", "e"), mr("(k)")]), mr(" + z ≥ 100"), mr("   for every definition ", plain=True), mr("e"), mr(".", plain=True)], "3b")


EQUATIONS = {"burden": eq_burden, "shortfall": eq_shortfall, "minimax": eq_minimax}

# ---------------------------------------------------------------- tables
def set_cell_border(cell, **kw):
    tcPr = cell._tc.get_or_add_tcPr()
    borders = tcPr.find(qn("w:tcBorders"))
    if borders is None:
        borders = OxmlElement("w:tcBorders")
        tcPr.append(borders)
    for edge, (sz, val) in kw.items():
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), val)
        el.set(qn("w:sz"), str(sz))
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), "000000")
        borders.append(el)


def caption(label, text, keep_next=True):
    p = doc.add_paragraph()
    r = p.add_run(label + " ")
    r.bold = True
    r.font.size = Pt(10.5)
    add_inline(p, text, size=10.5)
    pf = p.paragraph_format
    pf.space_before, pf.space_after, pf.line_spacing = Pt(10), Pt(4), 1.1
    pf.keep_with_next = keep_next
    return p


def table(label, title, header, rows, widths, note=None, size=9, align_first_left=True, repeat_header=False):
    caption(label, title)
    t = doc.add_table(rows=1 + len(rows), cols=len(header))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    for ri, row in enumerate([header] + rows):
        tr = t.rows[ri]._tr
        trPr = tr.get_or_add_trPr()
        cs = OxmlElement("w:cantSplit")
        trPr.append(cs)
        if ri == 0 and repeat_header:
            th = OxmlElement("w:tblHeader")
            trPr.append(th)
        for ci, val in enumerate(row):
            cell = t.cell(ri, ci)
            cell.width = Inches(widths[ci])
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(1)
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.line_spacing = 1.0
            p.paragraph_format.keep_with_next = ri < len(rows)
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if (ci == 0 and align_first_left) else WD_ALIGN_PARAGRAPH.CENTER
            add_inline(p, str(val), size=size, base_bold=(ri == 0))
            if ri == 0:
                set_cell_border(cell, top=(12, "single"), bottom=(6, "single"))
            if ri == len(rows):
                set_cell_border(cell, bottom=(12, "single"))
    if note:
        p = para(note, size=9, space_after=10, line=1.1)
        p.paragraph_format.space_before = Pt(4)
    else:
        doc.add_paragraph().paragraph_format.space_after = Pt(4)
    return t


def table_t1():
    rows = []
    thr = {"1_10": "1 / 10", "05_10": "0.5 / 10", "1_20": "1 / 20"}
    for e, nm in enumerate(NAMES):
        th = thr[["1_10", "1_10", "05_10", "05_10", "1_20", "1_20"][e]]
        rows.append([nm, th, n0(COR["lowaccess_totals"][nm]), n0(PUB["totals"][nm]), n0(COR["totals"][nm]),
                     n0(COR["rural_totals"][nm]), fmt(COR["low_income_share_of_low_access_pct"][nm]),
                     str(COR["lila_designated_tracts"][nm])])
    table("Table 1.", "Six published definitions and countywide totals, Santa Barbara County (108 tracts; persons).",
          ["Definition", "Urban / rural threshold (miles)", "Low-access population", "Low-income, low-access: as published",
           "Low-income, low-access: corrected", "Corrected: rural tracts", "Corrected low-income share of low access (%)",
           "USDA-designated tracts"],
          rows, [0.8, 0.75, 0.8, 0.85, 0.85, 0.75, 0.9, 0.8],
          note="*Note:* SD = straight-line distance; DD = driving distance. Low-access population and designated tracts are as "
               "published by USDA ERS. \"As published\" uses the TractLOWI field as released; \"corrected\" replaces it with the ACS "
               "count below 200 percent of poverty (Section 4.2). Designated tracts are USDA's low-income, low-access tract flags, "
               "which rest on a separate tract-level income criterion.")


def table_t2():
    S = COR["single_list_summary_27"]
    mm = COR["minimax"]["27"]
    rows = [[nm, fmt(S[nm]["worst_pct"]), S[nm]["worst_definition"], fmt(S[nm]["mean_pct"]),
             str(mm["shared_with_single_lists"][nm]), str(S[nm]["rural_tracts"])] for nm in NAMES]
    rows.append(["Sum of six burdens", fmt(mm["sum_rule_worst_pct"]), mm["sum_rule_worst_definition"], fmt(mm["sum_rule_mean_pct"]),
                 str(mm["sum_rule_shared_with_minimax"]), str(mm["sum_rule_rural_tracts"])])
    worst_def = max(mm["shortfalls_by_definition"], key=mm["shortfalls_by_definition"].get)
    rows.append(["**Compromise (minimax)**", f"**{fmt(mm['worst_pct'])}**", worst_def, fmt(mm["mean_pct"]), "27",
                 str(mm["rural_tracts_in_minimax"])])
    table("Table 2.", "Performance of each list of twenty-seven tracts across the six definitions (corrected counts).",
          ["List built under", "Worst shortfall (%)", "Definition where worst", "Mean shortfall (%)",
           "Tracts shared with compromise list", "Rural tracts"],
          rows, [1.55, 0.9, 1.05, 0.9, 1.15, 0.75],
          note="*Note:* Shortfall is the percentage of a definition's attainable burden that a list misses (Equation 2). "
               "Means for single-definition lists include the zero shortfall under the list's own definition.")


def table_t3():
    core = set(SENS["uncertainty"]["stable_core_ge95"])
    pers = set(COR["persistent_27"])
    tracts = sorted(core | pers, key=float)
    rows = []
    for t in tracts:
        rows.append([t, place_short(t), PLACES[t]["subregion"], BURD[t]["lists_of_6_corrected"],
                     "Yes" if BURD[t]["compromise27_corrected"] == "1" else "No",
                     fmt(100 * float(INCL[t]["inclusion_frequency"]), 0),
                     fmt(AREA["tract_details"][t]["under200_share_of_universe_pct"])])
    table("Table 3.", "Persistent tracts (on all six lists) and the stable core (selected in at least 95 percent of uncertainty draws).",
          ["Tract", "Place of population center", "Subregion", "Lists (of six)", "Compromise list",
           "Draws selected (%)", "Below 2× poverty (%)"],
          rows, [0.5, 1.5, 1.15, 0.6, 0.95, 0.7, 0.75],
          note="*Note:* Places are 2020 Census places containing the tract's 2020 center of population. \"Below 2× poverty\" is the "
               "ACS 2020–2024 share of the poverty universe below twice the poverty threshold; the county share is "
               f"{fmt(AREA['county']['under200_share_of_universe_pct'])} percent.")


def table_a1():
    def row(label, f, d=None):
        vals = [f(R) for R in (PUB, COR, ALT)]
        return [label] + vals

    def tot(nm):
        return lambda R: n0(R["totals"][nm])
    rows = [row(f"County burden, {nm}", tot(nm)) for nm in NAMES]
    rows += [
        row("Low-income share of low-access population (%)",
            lambda R: f"{fmt(min(R['low_income_share_of_low_access_pct'].values()))}–{fmt(max(R['low_income_share_of_low_access_pct'].values()))}"),
        row("SD 1/10 vs DD 1/10: tracts shared (of 27)", lambda R: str(R["sd_vs_dd_1_10"]["overlap"])),
        row("SD 1/10 list under DD 1/10: shortfall (%)", lambda R: fmt(R["sd_vs_dd_1_10"]["shortfall_pct"])),
        row("Rank correlation range, all pairs", lambda R: f"{R['spearman_range'][0]:.2f}–{R['spearman_range'][1]:.2f}"),
        row("List overlap range, all pairs (of 27)", lambda R: f"{R['overlap_range_27'][0]}–{R['overlap_range_27'][1]}"),
        row("Largest shortfall in the matrix (%)", lambda R: fmt(R["max_shortfall_27"]["pct"])),
        row("Persistent tracts (on all six lists)", lambda R: str(R["n_persistent_27"])),
        row("Tracts on at least one list", lambda R: str(R["n_union_27"])),
        row("Best single-definition list: worst shortfall (%)", lambda R: fmt(R["minimax"]["27"]["best_single_worst_pct"])),
        row("Sum-of-six list: worst shortfall (%)", lambda R: fmt(R["minimax"]["27"]["sum_rule_worst_pct"])),
        row("Compromise list: worst shortfall (%)", lambda R: fmt(R["minimax"]["27"]["worst_pct"])),
        row("Next-best distinct list: worst shortfall (%)", lambda R: fmt(R["minimax"]["27"]["next_best_distinct_pct"])),
        row("Rural tracts on compromise list", lambda R: str(R["minimax"]["27"]["rural_tracts_in_minimax"])),
        row("Persistent tracts", lambda R: ", ".join(R["persistent_27"])),
    ]
    pc = MAIN["published_vs_corrected"]
    table("Table A1.", "Main results under the low-income field as published and under the two corrections (*k* = 27).",
          ["Quantity", "As published (inverted field)", "Primary correction (main text)", "Alternative correction (poverty universe)"],
          rows, [2.3, 1.4, 1.4, 1.4], size=8.5,
          note=f"*Note:* The primary correction divides the ACS under-200-percent count by the 2020 population; the alternative divides it "
               f"by the ACS poverty universe. The published and primary-correction compromise lists share {pc['minimax27_shared']} of 27 "
               f"tracts; the two corrections share {MAIN['corrected_vs_universe']['minimax27_shared']} of 27 compromise tracts and all "
               f"{MAIN['corrected_vs_universe']['persistent_shared']} persistent tracts.")


def table_a2():
    rows = []
    for k in ("10", "20", "27", "40"):
        P = SENS["persistence_by_k"][k]
        b = SENS["by_k"][k]
        rows.append([k, str(P["persistent"]), str(P["union"]), fmt(b["compromise"]), f"{fmt(b['best_single'])} ({b['best_single_name']})",
                     fmt(b["sum_rule"]), str(b["rural_in_compromise"])])
    ru = SENS["reduced_universe"]
    rb = SENS["rate_based"]
    table("Table A2.", "Results by list size, and two alternative set-ups (corrected counts).",
          ["*k*", "Persistent tracts", "Tracts on at least one list", "Compromise: worst shortfall (%)",
           "Best single list: worst shortfall (%)", "Sum of six: worst shortfall (%)", "Rural tracts on compromise list"],
          rows, [0.45, 0.8, 0.85, 0.95, 1.35, 0.95, 0.95],
          note=f"*Note:* Persistence counts here include ties at the *k*th value and exclude tracts with zero burden. "
               f"Reduced universe ({ru['tracts']} tracts; excludes {', '.join(ru['excluded'])}): at *k* = 27, {ru['27']['persistent']} "
               f"persistent tracts, SD-to-DD shortfall at 1/10 of {fmt(ru['27']['sd_to_dd_1_10_shortfall_pct'])} percent, compromise "
               f"worst shortfall {fmt(ru['27']['compromise_worst_pct'])} percent; at *k* = 26, {ru['26']['persistent']}, "
               f"{fmt(ru['26']['sd_to_dd_1_10_shortfall_pct'])}, and {fmt(ru['26']['compromise_worst_pct'])} percent. Rate-based "
               f"ranking (burden per resident): {rb['persistent_rate']} persistent tracts, {rb['persistent_both']} of them also persistent "
               f"by count; the rate-based compromise list has a worst shortfall of {fmt(rb['compromise_rate_worst_pct'], 2)} percent and "
               f"includes rural tracts {' and '.join(rb['compromise_rate_rural_tracts'])} (9801 has three residents).")


def table_a3():
    rows = []
    for nm in NAMES:
        L = SENS["leave_one_out"][nm]
        ch = L["tracts_changed"]
        rows.append([f"Optimize without {nm}", "No change" if ch == 0 else f"{ch} tract{'s' if ch > 1 else ''} changed",
                     f"{fmt(L['worst_on_all_six_pct'])} percent worst shortfall on all six"])
    no = SENS["near_optimal"]
    nb = no["next_best_replacements"]
    rows.append(["Exclude the optimum and re-optimize", f"{nb} tract{'s' if nb > 1 else ''} replaced",
                 f"{fmt(no['next_best_pct'], 2)} percent (+{fmt(no['next_best_gap_pp'], 2)} points)"])
    for tol, v in no["max_replacements_by_allowance_pp"].items():
        if float(tol) > 0:
            rv = v["replacements"]
            rows.append([f"Allow +{tol} points of worst shortfall", f"up to {rv} tract{'s' if rv > 1 else ''} replaced",
                         f"{fmt(v['attained_worst_pct'], 2)} percent attained"])
    U = SENS["uncertainty"]
    q = lambda a: f"{fmt(a[1])} ({fmt(a[0])}–{fmt(a[2])})"
    rows += [["Uncertainty: point-estimate compromise list", f"{U['draws']} draws", f"median {q(U['point_list_worst_pct_5_50_95'])} percent"],
             ["Uncertainty: re-optimized compromise list", f"identical in {fmt(U['reoptimised_list_identical_pct'])}% of draws",
              f"median {q(U['reoptimised_worst_pct_5_50_95'])} percent"],
             ["Uncertainty: best single-definition list", f"beaten in {fmt(U['point_list_beats_best_single_pct'])}% of draws",
              f"median {q(U['best_single_worst_pct_5_50_95'])} percent"]]
    table("Table A3.", "Dependence of the compromise list (*k* = 27) on individual definitions, near-optimal alternatives, and income sampling uncertainty.",
          ["Check", "Change in membership", "Worst shortfall"], rows, [2.6, 1.7, 2.2], size=8.5,
          note="*Note:* Uncertainty rows give the median and, in parentheses, the 5th and 95th percentiles of the worst shortfall "
               "across draws of the ACS under-200-percent counts.")


def table_a4():
    best = SENS["compromise27"]["best_single"]
    enters = set(SENS["compromise27"]["enters_vs_best_single"])
    rows = []
    for t in COR["minimax"]["27"]["list"]:
        rows.append([t, place_short(t), PLACES[t]["subregion"], "No" if t in enters else "Yes", BURD[t]["lists_of_6_corrected"],
                     fmt(100 * float(INCL[t]["inclusion_frequency"]), 0)])
    table("Table A4.", "The twenty-seven tracts of the compromise list (corrected counts).",
          ["Tract", "Place of population center", "Subregion", f"Also on {best} list", "Lists (of six)", "Draws selected (%)"],
          rows, [0.6, 1.9, 1.3, 0.9, 0.8, 0.85], repeat_header=True)


def table_a5():
    rows = []
    for s, v in AREA["subregions"].items():
        rows.append([s, str(v["tracts"]), n0(v["pop2020"]), fmt(v["pop_share_pct"]),
                     "–" if v["under200_share_of_universe_pct"] is None else fmt(v["under200_share_of_universe_pct"]),
                     fmt(v["corrected_burden_share_pct"]["SD 1/10"]), fmt(v["corrected_burden_share_pct"]["DD 0.5/10"])])
    c = AREA["county"]
    rows.append(["County", str(c["tracts"]), n0(c["pop2020"]), "100.0", fmt(c["under200_share_of_universe_pct"]), "100.0", "100.0"])
    table("Table A5.", "Subregions of Santa Barbara County.",
          ["Subregion", "Tracts", "Population, 2020", "Share of population (%)", "Below 2× poverty (%)",
           "Share of burden, SD 1/10 (%)", "Share of burden, DD 0.5/10 (%)"],
          rows, [1.45, 0.6, 0.95, 0.85, 0.85, 0.9, 0.9],
          note="*Note:* The Channel Islands subregion is a single tract with three residents; its poverty share rests on five sampled persons.")


TABLES = {"t1": table_t1, "t2": table_t2, "t3": table_t3, "a1": table_a1, "a2": table_a2, "a3": table_a3,
          "a4": table_a4, "a5": table_a5}

# ---------------------------------------------------------------- figures
FIGURES = {
    1: ("Figure_1_lowincome_field.png", 6.3,
        "The published low-income field. (A) TractLOWI against the ACS 2020–2024 count of residents at or above twice the poverty "
        "level (table C17002, final row) for the 108 county tracts; the dashed line marks equality. (B) Share of each tract's 2020 "
        "population counted as low income by the published field and by the ACS count below twice the poverty level, against the "
        "tract poverty rate (tracts with at least 100 residents)."),
    2: ("Figure_2_priority_maps.png", 5.3,
        "Priority tracts in Santa Barbara County under corrected counts (*k* = 27). (A) Number of the six single-definition lists on "
        "which each tract appears; boxes show the extents of B–D. (B–D) Tracts on the compromise list only, on the DD 1/20 list only, "
        "and on both, for the Santa Maria–Orcutt area (B), the South Coast (C), and Lompoc (D). Labels give tract numbers."),
    3: ("Figure_3_shortfall_matrix.png", 5.6,
        "Shortfall (percent) when a list of twenty-seven tracts built under the row definition is evaluated under the column "
        "definition. The bottom row is the compromise list."),
    4: ("Figure_4_sensitivity.png", 5.8,
        "(A) Worst shortfall by list size for the compromise list, the best single-definition list, and the sum-of-six-burdens "
        "baseline. (B) Largest number of tracts that can be replaced for a given allowed increase in worst shortfall, *k* = 27. "
        "(C) Share of 500 uncertainty draws in which each tract is on the re-optimized compromise list; dotted lines mark 5 and 95 "
        "percent."),
}


def figure(n):
    fname, width, cap = FIGURES[n]
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.line_spacing = 1.0
    run = p.add_run()
    run.add_picture(str(FIG / fname), width=Inches(width))
    p._p.xpath(".//wp:docPr")[0].set("descr", f"Figure {n}. " + re.sub(r"[*]", "", cap))
    c = caption(f"Figure {n}.", cap, keep_next=False)
    c.paragraph_format.space_after = Pt(12)


# ---------------------------------------------------------------- read the text and build
lines = (HERE / "report.md").read_text(encoding="utf-8").splitlines()
front = {}
body_start = 0
for i, line in enumerate(lines):
    mt = re.match(r"^(TITLE|AUTHOR|AFFILIATION|DATE|ABSTRACT|KEYWORDS):\s*(.*)$", line)
    if mt:
        front[mt.group(1)] = mt.group(2)
    elif line.startswith("# "):
        body_start = i
        break

# title page
for _ in range(5):
    doc.add_paragraph().paragraph_format.space_after = Pt(0)
p = para(front["TITLE"], size=17, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=30, line=1.2)
for r in p.runs:
    r.bold = True
for key, gap in (("AUTHOR", 4), ("AFFILIATION", 4), ("DATE", 40)):
    p = para(front[key], size=12, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=gap, line=1.2)
    if key in ("AUTHOR", "AFFILIATION"):
        for r in p.runs:
            r.font.highlight_color = WD_COLOR_INDEX.YELLOW  # to be filled in
p = para("**Abstract**", size=12, align=WD_ALIGN_PARAGRAPH.LEFT, space_after=4, line=1.2)
para(front["ABSTRACT"], size=11, space_after=10, line=1.3)
para(f"**Keywords:** {front['KEYWORDS'].replace(';', ',')}", size=11, space_after=0, line=1.3)
doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

in_refs = False
buf = []


def flush():
    global buf
    if buf:
        text = " ".join(buf).strip()
        if in_refs:
            para(text, size=11, line=1.15, space_after=6, indent_hanging=0.5)
        elif re.match(r"^\d+\. ", text):
            para(text, line=1.3, indent_hanging=0.3, space_after=4)
        else:
            para(text)
        buf = []


for line in lines[body_start:]:
    s = line.strip()
    if not s:
        flush()
        continue
    if s.startswith("# "):
        flush()
        title = s[2:]
        in_refs = title == "References"
        if title.startswith("Appendix") or title == "References":
            pass
        doc.add_heading(title, level=1)
    elif s.startswith("## "):
        flush()
        doc.add_heading(s[3:], level=2)
    elif s.startswith("[[") and s.endswith("]]"):
        flush()
        kind, _, arg = s[2:-2].partition(":")
        if kind == "TABLE":
            TABLES[arg]()
        elif kind == "FIGURE":
            figure(int(arg))
        elif kind == "EQ":
            EQUATIONS[arg]()
        elif kind == "PAGEBREAK":
            doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
    elif re.match(r"^\d+\. ", s):
        flush()
        buf = [s]
        flush()
    else:
        buf.append(s)
flush()

cp = doc.core_properties
cp.title = front["TITLE"]
cp.subject = "Food-access definitions and geographic priorities, Santa Barbara County"
cp.keywords = front["KEYWORDS"]
cp.author = ""
cp.last_modified_by = ""
cp.comments = ""
cp.category = ""
cp.created = cp.modified = datetime(2026, 11, 16)
cp.revision = 1
doc.save(OUT)
print("wrote", OUT)
