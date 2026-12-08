from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import BaseDocTemplate, Frame, PageTemplate, Paragraph, PageBreak, Spacer, Table, TableStyle


ROOT = Path(__file__).resolve().parent
OUT_DIR = ROOT / "output" / "pdf"
OUT_DIR.mkdir(parents=True, exist_ok=True)
OUT = OUT_DIR / "AquaShield_Notebook10_11_Reviewer.pdf"

NAVY = colors.HexColor("#17324D")
BLUE = colors.HexColor("#246B9A")
TEAL = colors.HexColor("#157A78")
ORANGE = colors.HexColor("#D97824")
INK = colors.HexColor("#1E2933")
MUTED = colors.HexColor("#52606D")
LIGHT_BLUE = colors.HexColor("#EAF3F8")
LIGHT_TEAL = colors.HexColor("#E8F6F3")
LIGHT_ORANGE = colors.HexColor("#FFF1E5")
LIGHT_GRAY = colors.HexColor("#F2F5F7")
GRID = colors.HexColor("#D5DEE5")

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name="CoverTitle", parent=styles["Title"], fontName="Helvetica-Bold", fontSize=28, leading=33, alignment=TA_CENTER, textColor=NAVY, spaceAfter=10))
styles.add(ParagraphStyle(name="CoverSub", parent=styles["Normal"], fontName="Helvetica", fontSize=13, leading=18, alignment=TA_CENTER, textColor=MUTED, spaceAfter=16))
styles.add(ParagraphStyle(name="H1x", parent=styles["Heading1"], fontName="Helvetica-Bold", fontSize=18, leading=22, textColor=NAVY, spaceBefore=2, spaceAfter=8))
styles.add(ParagraphStyle(name="H2x", parent=styles["Heading2"], fontName="Helvetica-Bold", fontSize=12.5, leading=16, textColor=BLUE, spaceBefore=7, spaceAfter=4))
styles.add(ParagraphStyle(name="H3x", parent=styles["Heading3"], fontName="Helvetica-Bold", fontSize=10, leading=13, textColor=TEAL, spaceBefore=5, spaceAfter=3))
styles.add(ParagraphStyle(name="Bodyx", parent=styles["BodyText"], fontName="Helvetica", fontSize=8.8, leading=12.2, textColor=INK, spaceAfter=5))
styles.add(ParagraphStyle(name="Smallx", parent=styles["BodyText"], fontName="Helvetica", fontSize=7.6, leading=10, textColor=INK, spaceAfter=3))
styles.add(ParagraphStyle(name="TableHead", parent=styles["BodyText"], fontName="Helvetica-Bold", fontSize=7.2, leading=8.6, textColor=colors.white, alignment=TA_LEFT))
styles.add(ParagraphStyle(name="TableCell", parent=styles["BodyText"], fontName="Helvetica", fontSize=7.1, leading=8.6, textColor=INK))
styles.add(ParagraphStyle(name="TableCellSmall", parent=styles["BodyText"], fontName="Helvetica", fontSize=6.5, leading=7.8, textColor=INK))
styles.add(ParagraphStyle(name="Quote", parent=styles["BodyText"], fontName="Helvetica-Oblique", fontSize=9, leading=12.5, textColor=NAVY, leftIndent=8, rightIndent=8, spaceAfter=4))


def P(text, style="Bodyx"):
    return Paragraph(escape(str(text)).replace("\n", "<br/>"), styles[style])


def bullets(items, style="Bodyx"):
    rows = [[P("-", style), P(item, style)] for item in items]
    table = Table(rows, colWidths=[5 * mm, 165 * mm])
    table.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TEXTCOLOR", (0, 0), (0, -1), BLUE),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 2),
        ("TOPPADDING", (0, 0), (-1, -1), 1),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 1),
    ]))
    return table


def data_table(data, widths, small=False):
    cell_style = "TableCellSmall" if small else "TableCell"
    converted = []
    for row_index, row in enumerate(data):
        style_name = "TableHead" if row_index == 0 else cell_style
        converted.append([Paragraph(escape(str(value)), styles[style_name]) for value in row])
    table = Table(converted, colWidths=widths, repeatRows=1, hAlign="LEFT")
    commands = [
        ("GRID", (0, 0), (-1, -1), 0.35, GRID),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
    ]
    for row_index in range(1, len(converted)):
        if row_index % 2 == 0:
            commands.append(("BACKGROUND", (0, row_index), (-1, row_index), LIGHT_GRAY))
    table.setStyle(TableStyle(commands))
    return table


def callout(title, body, fill, accent):
    table = Table([[P(title, "H3x")], [P(body, "Bodyx")]], colWidths=[170 * mm])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), fill),
        ("BOX", (0, 0), (-1, -1), 0.8, accent),
        ("LINEBEFORE", (0, 0), (0, -1), 4, accent),
        ("LEFTPADDING", (0, 0), (-1, -1), 9),
        ("RIGHTPADDING", (0, 0), (-1, -1), 9),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    return table


def graph_box(title, body):
    return callout("Graph guide: " + title, body, LIGHT_TEAL, TEAL)


def answer_box(body):
    return callout("Presentation answer", body, LIGHT_ORANGE, ORANGE)


def section_title(number, title):
    return [P(f"{number}. {title}", "H1x"), Spacer(1, 1)]


def header_footer(canvas, doc):
    canvas.saveState()
    width, height = A4
    if doc.page > 1:
        canvas.setStrokeColor(GRID)
        canvas.setLineWidth(0.5)
        canvas.line(18 * mm, height - 13 * mm, width - 18 * mm, height - 13 * mm)
        canvas.setFont("Helvetica-Bold", 7)
        canvas.setFillColor(NAVY)
        canvas.drawString(18 * mm, height - 10 * mm, "AquaShield reviewer")
        canvas.setFont("Helvetica", 7)
        canvas.setFillColor(MUTED)
        canvas.drawRightString(width - 18 * mm, height - 10 * mm, "Notebook 10 + Notebook 11 Sections 3-5")
    canvas.setStrokeColor(GRID)
    canvas.line(18 * mm, 12 * mm, width - 18 * mm, 12 * mm)
    canvas.setFont("Helvetica", 7)
    canvas.setFillColor(MUTED)
    canvas.drawString(18 * mm, 8 * mm, "Study reviewer - practise the presentation answers aloud")
    canvas.drawRightString(width - 18 * mm, 8 * mm, f"Page {doc.page}")
    canvas.restoreState()


class ReviewerDoc(BaseDocTemplate):
    def __init__(self, filename, **kwargs):
        super().__init__(filename, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=18 * mm, bottomMargin=17 * mm, **kwargs)
        frame = Frame(self.leftMargin, self.bottomMargin, self.width, self.height, id="normal", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
        self.addPageTemplates([PageTemplate(id="review", frames=frame, onPage=header_footer)])


story = []

# Cover
story += [Spacer(1, 25 * mm), P("AquaShield", "CoverTitle"), P("Presentation Reviewer", "CoverSub"), P("Notebook 10 and Notebook 11 Sections 3-5", "CoverSub"), Spacer(1, 6 * mm)]
flow = Table([
    [P("Notebook 9", "H3x"), P("->", "H2x"), P("Notebook 10", "H3x"), P("->", "H2x"), P("Notebook 11", "H3x")],
    [P("Clean and evaluate features", "Smallx"), P("", "Smallx"), P("Compare v2, v3-A, v3-B", "Smallx"), P("", "Smallx"), P("Tune settings and check stability", "Smallx")],
], colWidths=[32 * mm, 10 * mm, 42 * mm, 10 * mm, 48 * mm])
flow.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (0, -1), LIGHT_BLUE),
    ("BACKGROUND", (2, 0), (2, -1), LIGHT_ORANGE),
    ("BACKGROUND", (4, 0), (4, -1), LIGHT_TEAL),
    ("BOX", (0, 0), (-1, -1), 0.8, GRID),
    ("INNERGRID", (0, 0), (-1, -1), 0.4, GRID),
    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ("ALIGN", (0, 0), (-1, -1), "CENTER"),
    ("TOPPADDING", (0, 0), (-1, -1), 8),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
]))
story += [flow, Spacer(1, 12 * mm), callout("How to use this reviewer", "Read the big ideas first. Then practise the orange presentation answers aloud. For every graph, identify the x-axis, y-axis, comparison, and what a better result looks like.", LIGHT_BLUE, BLUE), Spacer(1, 7 * mm), P("Core project idea", "H2x"), P("AquaShield learns normal sensor behavior in a water-distribution SCADA system. The LSTM Autoencoder reconstructs time windows. A high reconstruction error means the sequence looks unusual and may need investigation.", "Bodyx"), PageBreak()]

# Map
story += section_title("Quick map", "The story you should remember")
story += [P("Notebook 9 asks which columns are reliable and useful. Notebook 10 asks whether the cleaned feature sets improve the model. Notebook 11 asks whether changing the LSTM settings improves the v3-A model.", "Bodyx"), data_table([
    ["Notebook", "Main question", "Output used next"],
    ["9", "Which measurements should be kept?", "v3-A (27 features) and v3-B (25 features)"],
    ["10", "Do the new feature sets improve detection?", "v3-A selected over v3-B; rare-pump limitation"],
    ["11 Sec. 3", "Which of 8 model settings perform well?", "Scores, thresholds, ROC-AUC and PR-AUC"],
    ["11 Sec. 4", "Which setting should be selected?", "W24-U32-D0.0 by Training Dataset 2 ROC-AUC"],
    ["11 Sec. 5", "Does the model stay stable over time?", "Time-series cross-validation warning"],
], [22 * mm, 68 * mm, 80 * mm]), Spacer(1, 5 * mm), callout("One-sentence answer", "Notebook 10 compares feature sets under the same LSTM process. Notebook 11 tunes the v3-A model settings and checks whether the selected configuration remains reliable across time.", LIGHT_ORANGE, ORANGE), P("Key words", "H2x"), bullets([
    "Reconstruction error: the average squared difference between the original and reconstructed sequence.",
    "Threshold: the boundary that turns a score into a normal or potential-anomaly decision.",
    "ROC-AUC: how well scores rank attack-labeled hours above normal hours, independent of one threshold.",
    "F1-score: a balance between precision and recall at one chosen threshold.",
    "False positive: a normal hour incorrectly flagged. False negative: an attack-labeled hour missed.",
]), PageBreak()]

# Notebook 10 purpose
story += section_title("Notebook 10", "Purpose and controlled experiment")
story += [P("Notebook 10 tests whether the cleaning and feature selection from Notebook 9 improved the LSTM Autoencoder. It is a controlled experiment: the model architecture, training procedure, sequence length, threshold rule, and random seed stay the same while the input feature set changes.", "Bodyx"), data_table([
    ["Version", "Features", "Meaning"],
    ["v2", "40", "Older revised baseline from Notebook 7."],
    ["v3-A", "27", "Cleaned Version 3 data; keeps rare PU6 and PU11."],
    ["v3-B", "25", "Same Version 3 data, but removes rare PU6 and PU11."],
], [22 * mm, 22 * mm, 126 * mm]), P("Every version uses normal training data. ATT_FLAG is not an input and is not used to train the LSTM. It is used afterward to evaluate the anomaly flags.", "Bodyx"), P("Shared process", "H2x"), bullets([
    "Create 12-hour sliding windows.",
    "Train the LSTM Autoencoder to reconstruct normal sequences.",
    "Calculate validation reconstruction errors.",
    "Set the threshold at the 99th percentile of normal validation errors.",
    "Flag windows whose errors exceed the threshold.",
    "Compare LSTM results with Isolation Forest using the same evaluated hours.",
]), answer_box("Notebook 10 tests whether revised data cleaning and feature selection improved anomaly detection. It compares v2, v3-A, and v3-B under the same LSTM settings so performance differences mainly reflect the feature sets."), PageBreak()]

# Notebook 10 results
story += section_title("Notebook 10", "Results, rare pumps, and graphs")
story += [P("Training Dataset 2 selection results", "H2x"), data_table([
    ["Model", "Precision", "Recall", "F1", "False-positive rate"],
    ["v2", "76.5%", "55.7%", "0.645", "2.3%"],
    ["v3-A", "75.6%", "52.2%", "0.618", "2.3%"],
    ["v3-B", "68.1%", "49.0%", "0.570", "3.1%"],
], [30 * mm, 28 * mm, 28 * mm, 24 * mm, 48 * mm]), P("v3-A was selected over v3-B because its Training Dataset 2 F1-score was higher. v2 is the baseline. The Test Dataset is not used to choose between v3-A and v3-B.", "Bodyx"), P("Rare-pump interpretation", "H2x"), P("PU6 and PU11 were active in very few normal training hours but appeared more often in Training Dataset 2. v2 and v3-A flagged all 119 hours where either rare pump was active in Training Dataset 2. In the Test Dataset, similar PU6 activity occurred during a non-attack-labeled period, so v3-A produced a false alarm. This is distribution shift: the same behavior has different meanings in different datasets.", "Bodyx"), graph_box("Notebook 10 loss graph", "Each subplot is one feature version. The x-axis is epoch and the y-axis is Mean Squared Error. The training and validation lines show whether the model learns normal reconstruction and whether validation loss begins to worsen, which could indicate overfitting."), graph_box("Notebook 10 test bar chart", "The x-axis contains model-feature versions and the y-axis contains metric values from 0 to 1. Higher precision, recall, and F1 are better; lower false-positive rate is better. v3-B catches more attack-labeled hours but creates more false alarms."), graph_box("Notebook 10 reconstruction-error graph", "The x-axis is time. The line is reconstruction error, the red horizontal line is the threshold, and shaded regions are attack-labeled hours. Above-red-line points are potential anomalies. Above the line outside shading may be a false alarm; shaded points below the line are missed labels."), PageBreak()]

# Notebook 10 numbers
story += section_title("Notebook 10", "Numbers and professor questions")
story += [data_table([
    ["Test LSTM version", "Precision", "Recall", "F1", "False-alarm rate"],
    ["v2, 40 features", "85.7%", "33.9%", "0.486", "1.4%"],
    ["v3-A, 27 features", "86.3%", "29.5%", "0.440", "1.1%"],
    ["v3-B, 25 features", "79.3%", "51.8%", "0.627", "3.3%"],
], [42 * mm, 28 * mm, 24 * mm, 22 * mm, 42 * mm]), P("v3-B has the best Test F1-score, but it is not the selected official v3 model. Choosing it because of the Test result would use Test labels for model selection and create test-data leakage. It is reported as a sensitivity analysis.", "Bodyx"), P("Professor questions", "H2x"), data_table([
    ["Question", "Short answer"],
    ["Why compare v3-A and v3-B?", "To isolate whether rare PU6 and PU11 features help or distort detection."],
    ["Why train all versions the same way?", "So differences mainly come from the features, not from a different training procedure."],
    ["Why not use ATT_FLAG for training?", "The project is unsupervised anomaly detection; ATT_FLAG is reserved for evaluation."],
    ["Why was v3-A selected?", "Its Training Dataset 2 F1-score was higher than v3-B under the predefined rule."],
    ["Does a flag prove an attack?", "No. It means the sequence is unusual to the model and needs investigation."],
], [58 * mm, 110 * mm], small=True), PageBreak()]

# Notebook 11 section 3
story += section_title("Notebook 11 - Section 3", "Train and evaluate eight configurations")
story += [P("Notebook 11 keeps v3-A fixed and changes only three model settings.", "Bodyx"), data_table([
    ["Hyperparameter", "Values", "Plain meaning"],
    ["Window length", "12 or 24 hours", "How much past behavior the LSTM sees at once."],
    ["LSTM units", "32 or 64", "The capacity or memory size of the encoder and decoder."],
    ["Dropout", "0.0 or 0.2", "Randomly switches off 20% of connections during training to reduce memorization."],
], [35 * mm, 30 * mm, 105 * mm]), P("Eight models are created because 2 x 2 x 2 = 8. Adam, Mean Squared Error, batch size 64, no shuffling, early stopping, and the 99th-percentile threshold rule stay the same.", "Bodyx"), P("ROC-AUC evaluates ranking without committing to one threshold. PR-AUC focuses on precision and recall and is useful when attack-labeled hours are a minority. The notebook also records F1, precision, recall, and false-positive rate at the threshold.", "Bodyx"), data_table([
    ["Configuration", "TD2 ROC-AUC", "TD2 PR-AUC", "TD2 F1"],
    ["W12-U32-D0.0", "0.837", "0.627", "0.642"],
    ["W12-U32-D0.2", "0.816", "0.615", "0.636"],
    ["W12-U64-D0.0", "0.866", "0.646", "0.620"],
    ["W12-U64-D0.2", "0.853", "0.624", "0.614"],
    ["W24-U32-D0.0", "0.899", "0.621", "0.512"],
    ["W24-U32-D0.2", "0.894", "0.619", "0.507"],
    ["W24-U64-D0.0", "0.897", "0.613", "0.556"],
    ["W24-U64-D0.2", "0.889", "0.616", "0.504"],
], [48 * mm, 35 * mm, 35 * mm, 32 * mm], small=True), callout("What Section 3 is asking", "Which settings give the model useful anomaly scores, and which settings produce useful normal-versus-anomaly decisions at the chosen threshold? These are not always the same answer.", LIGHT_BLUE, BLUE), PageBreak()]

# Notebook 11 section 4
story += section_title("Notebook 11 - Section 4", "Select the best configuration")
story += [P("The selection rule is fixed before the models are run: choose the highest ROC-AUC on Training Dataset 2. F1-score breaks a tie. The winner is W24-U32-D0.0.", "Bodyx"), data_table([
    ["Selected setting", "Meaning"],
    ["W24", "The model sees one full day of consecutive data."],
    ["U32", "The encoder and decoder use 32 LSTM units."],
    ["D0.0", "No dropout is used."],
    ["ROC-AUC", "0.8985 on Training Dataset 2."],
], [42 * mm, 110 * mm]), P("The 24-hour models rank attack hours better on Training Dataset 2, but their F1-scores are lower. Their normal reconstruction errors are larger and more variable, so their 99th-percentile thresholds become higher. They therefore raise fewer alarms at the fixed threshold.", "Bodyx"), graph_box("ROC-AUC and PR-AUC bar charts", "The horizontal bars compare the eight configurations. The selected model is highlighted in orange. A longer ROC-AUC bar means better ranking. PR-AUC shows how precision behaves as recall increases. Do not read PR-AUC as a one-threshold result; it summarizes many possible thresholds."), graph_box("Eight training-loss mini-graphs", "Each mini-graph shows training loss and validation loss across epochs for one configuration. Falling lines mean the model is learning to reconstruct. A training line that falls while validation rises can indicate overfitting. The selected configuration is highlighted in the title."), P("Average effect of each setting", "H2x"), data_table([
    ["Change", "What happened", "Interpretation"],
    ["12 to 24 hours", "ROC-AUC 0.843 to 0.895; F1 0.628 to 0.519", "Better daily-cycle ranking, but a more conservative threshold."],
    ["32 to 64 units", "ROC-AUC 0.861 to 0.876; F1 nearly unchanged", "More capacity improves reconstruction slightly, not final alarms."],
    ["0.0 to 0.2 dropout", "ROC-AUC 0.875 to 0.863", "Dropout did not help within this training budget."],
], [35 * mm, 65 * mm, 52 * mm], small=True), answer_box("W24-U32-D0.0 was selected because it achieved the highest Training Dataset 2 ROC-AUC. The selection rule prioritized ranking quality, even though another configuration could have a better F1-score at one fixed threshold."), PageBreak()]

# Notebook 11 section 5
story += section_title("Notebook 11 - Section 5", "Time-series cross-validation")
story += [P("Section 5 checks whether the two best configurations remain reliable across different periods of normal operation. A single split could be unusually easy or unusually similar to the training period, so the notebook repeats the experiment across time-ordered folds.", "Bodyx"), P("Random k-fold is not used because it could train on later hours and test on earlier hours. Time-series cross-validation always trains on earlier data and evaluates on a later unseen block.", "Bodyx"), P("For each fold, earlier normal months are used for fitting, the last 10% of that fitting portion is used for early stopping and threshold calibration, and the next unseen block measures reconstruction loss and false-alarm rate.", "Bodyx"), data_table([
    ["Configuration", "Fold", "Held-out loss", "False-alarm rate"],
    ["W24-U32-D0.0", "1", "0.8246", "8.68%"],
    ["W24-U32-D0.0", "2", "0.5075", "0.00%"],
    ["W24-U32-D0.0", "3", "0.4614", "3.70%"],
    ["W24-U64-D0.0", "1", "0.7582", "9.31%"],
    ["W24-U64-D0.0", "2", "0.4542", "0.00%"],
    ["W24-U64-D0.0", "3", "0.3842", "4.80%"],
], [46 * mm, 20 * mm, 45 * mm, 50 * mm]), P("Held-out loss falls as more normal data is used for training. That is good: more normal operating history helps the model reconstruct later normal periods.", "Bodyx"), P("The false-alarm rate is unstable: it ranges from 0% to over 9%, even though the threshold was intended to flag only about 1% of normal validation windows. A threshold learned from one period does not transfer reliably to every later period.", "Bodyx"), PageBreak()]

# Section 5 graph and final sheet
story += section_title("Notebook 11 - Section 5", "Graph interpretation and conclusion")
story += [graph_box("Held-out reconstruction loss by fold", "The x-axis is Fold 1, 2, or 3. The y-axis is reconstruction loss on the later unseen normal block. Lower is better. Both configurations generally decline across folds, meaning more normal training months improve reconstruction of later normal data."), graph_box("Held-out false-alarm rate by fold", "The x-axis is fold number. The y-axis is false-alarm percentage. The dashed horizontal line is the intended 1% level. Points far above the line show that the threshold is producing too many alarms on that later normal period."), P("What this means", "H2x"), bullets([
    "The selected 24-hour model is good at ranking unusual observations on Training Dataset 2.",
    "The threshold is not equally reliable across all periods of normal operation.",
    "Seasonal or operational changes can make later normal data look different from earlier normal data.",
    "A future system should calibrate thresholds using normal data from multiple periods or seasons.",
    "Model selection should consider both ranking metrics and fixed-threshold metrics such as recall, F1, and false-alarm rate.",
]), answer_box("Time-series cross-validation showed that reconstruction improved when more normal data was available, but false-alarm rates varied widely across time. The model can learn normal behavior better with more data, yet its threshold may still need recalibration for different operating periods."), P("Three-sentence final presentation", "H2x"), P("Notebook 10 compared feature sets and selected v3-A. Notebook 11 then tested eight LSTM configurations using different window lengths, unit counts, and dropout values. W24-U32-D0.0 was selected by Training Dataset 2 ROC-AUC, but cross-validation showed that its threshold was not stable across time.", "Quote"), PageBreak()]

# Q&A
story += section_title("Last-minute sheet", "Professor questions and answers")
story += [data_table([
    ["Question", "Answer"],
    ["Why was Notebook 10 made?", "To test whether Notebook 9's cleaning and feature selection improved anomaly detection."],
    ["Why make v3-A and v3-B?", "To isolate whether rare PU6 and PU11 features help or distort detection."],
    ["Why train all versions the same way?", "So differences mainly come from the features, not from a different training procedure."],
    ["Why not use ATT_FLAG for training?", "The project is unsupervised anomaly detection; ATT_FLAG is reserved for evaluation."],
    ["Why was v3-A selected?", "Its Training Dataset 2 F1-score was higher than v3-B under the predefined rule."],
    ["What does W24-U32-D0.0 mean?", "24-hour window, 32 LSTM units, and no dropout."],
    ["Why test eight configurations?", "There are 2 window choices x 2 unit choices x 2 dropout choices."],
    ["Why select using ROC-AUC?", "It measures how well anomaly scores rank attack hours above normal hours without fixing one threshold."],
    ["Why can ROC-AUC be good while F1 is poor?", "The model may rank scores well but use a threshold that is too high or too low for the evaluated period."],
    ["Why use time-series cross-validation?", "To test later time blocks without letting future data leak into training."],
    ["What did cross-validation reveal?", "More normal data lowered reconstruction loss, but false-alarm rates were unstable across periods."],
    ["Does a flag prove an attack?", "No. It means the sequence is unusual to the model and needs investigation."],
], [62 * mm, 100 * mm], small=True), Spacer(1, 6 * mm), callout("Numbers to memorize", "Notebook 10: v3-A Training Dataset 2 F1 = 0.618; v3-B F1 = 0.570. Notebook 11: selected W24-U32-D0.0; Training Dataset 2 ROC-AUC = 0.899. Cross-validation false alarms ranged from 0% to 9.3%.", LIGHT_ORANGE, ORANGE), Spacer(1, 7 * mm), P("If you forget a number during presentation, explain the direction and reason: 24-hour windows improved ranking, but the threshold became less reliable across time.", "Bodyx")]

doc = ReviewerDoc(str(OUT), title="AquaShield Reviewer", author="Codex")
doc.build(story)
print(OUT)
