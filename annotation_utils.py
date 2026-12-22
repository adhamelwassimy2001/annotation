from IPython.display import display, clear_output
import ipywidgets as widgets
from gspread.utils import rowcol_to_a1

LEVEL1_LABELS       = ["Mental health", "Physical health", "Environmental/Life", "Social", "Other"]
LEVEL2_LABELS       = ["seeking information", "seeking emotional support", "seeking experienced matched support", "help giving", "no support request"]
NO_EXPLICITNESS = ["no support request"]
EXPLICITNESS_LABELS = ["Explicit request", "Implicit request", "Not identifiable"]
CONFIDENCE_LABELS   = ["Low", "Medium", "High"]

WORKSHEET_NAME  = "posts"
ANNOTATION_COL  = 3   
ANNOTATION_COL2 = 4   
EXPL_START_COL = 5   
ANNOTATION_COL4 = 10   

ANNOTATOR_SHEETS = {
    "izzysen01@icloud.com":   "https://docs.google.com/spreadsheets/d/15gCzdh4nFh8wQqV9uyEM7hTnx_7Qov2B8t8XHHSRD00/edit?gid=1113246356#gid=1113246356",
    "izzysen33@gmail.com": "https://docs.google.com/spreadsheets/d/15gCzdh4nFh8wQqV9uyEM7hTnx_7Qov2B8t8XHHSRD00/edit?gid=1113246356#gid=1113246356",
    "izzysen7@gmail.com": "https://docs.google.com/spreadsheets/d/15gCzdh4nFh8wQqV9uyEM7hTnx_7Qov2B8t8XHHSRD00/edit?gid=1113246356#gid=1113246356",
    "amberheaynn@gmail.com":   "https://docs.google.com/spreadsheets/d/1goNlaSWEGbMFQ0PoeBwfgtjDG5j97kqqVNu-timMPpA/edit?gid=229651070#gid=229651070",
    "harrietsoper2007@gmail.com": "https://docs.google.com/spreadsheets/d/1I40s2QkZAKldjtI2t9AaP-5jkBZJhGqMWWXlSKVF78Y/edit?gid=2090053598#gid=2090053598",
    "hkittyching@gmail.com": "https://docs.google.com/spreadsheets/d/1F6BCkgWllCCWEgaPhD78R2ukzO8xhlPBz95XR2NOSOY/edit?gid=147903632#gid=147903632",
    "greanfunnell@gmail.com": "https://docs.google.com/spreadsheets/d/1TOcaOU-OHkTuuMh1_JC2L4gxTi_pE492Tx4e_ALYlpo/edit?gid=45445693#gid=45445693",
    "akaalsimar.kaur@gmail.com": "https://docs.google.com/spreadsheets/d/1XIKIvqeFEUqrl65Xv_fStgsYq7s6zC7Y_lvBN5LmgCA/edit?gid=1290981424#gid=1290981424",
    "michael.actolentino@gmail.com": "https://docs.google.com/spreadsheets/d/11w9Tj2xWkWxiKwD4wrW6IJMKEZ1Xcadvg-XiyRLoDBw/edit?gid=782004913#gid=782004913",
    "roodenbergash@gmail.com": "https://docs.google.com/spreadsheets/d/1V_UFnNdbcwhG0h_PbImR-guT_03CTEfKt8SjB2RPkNA/edit?gid=56166252#gid=56166252",
    "snehaashish887@gmail.com": "https://docs.google.com/spreadsheets/d/1P8yiZhO5t00y5ybW9H00jN7YohjfAO2nNj1nEcwyrPc/edit?gid=371402872#gid=371402872",
    "marcusrashford891@gmail.com": "https://docs.google.com/spreadsheets/d/1U8o7c9AQQRckYWyFf4tH-8oYzmV74xJpIGsJSOOgsUI/edit?gid=1723427786#gid=1723427786",
}

def find_resume_index(rows, annotation_key):
    for i, row in enumerate(rows):
        if not str(row.get(annotation_key, "")).strip():
            return i
    return len(rows) - 1

def launch(client):
    container = widgets.VBox()
    email_input = widgets.Text(
        placeholder="Enter your Gmail address",
        description="Your email:",
        layout=widgets.Layout(width="400px"),
        style={"description_width": "initial"}
    )

    login_btn = widgets.Button(
        description="Load my sheet",
        layout=widgets.Layout(height="40px", width="180px")
    )
    login_btn.style.button_color = "#2471a3"
    login_btn.style.text_color   = "#ffffff"
    login_btn.style.font_weight  = "bold"

    login_status = widgets.Output()

    def on_login(b):
        email = email_input.value.strip().lower()

        if email not in ANNOTATOR_SHEETS:
            with login_status:
                clear_output()
                print(f"⚠️  Email '{email}' not found. Check with your supervisor.")
            return

        try:
            spreadsheet     = client.open_by_url(ANNOTATOR_SHEETS[email])
            sheet           = spreadsheet.worksheet(WORKSHEET_NAME)
            rows            = sheet.get_all_records()
            keys            = list(rows[0].keys()) if rows else []
            annotation_key  = keys[ANNOTATION_COL - 1]
            annotation_key2 = keys[ANNOTATION_COL2 - 1]
            annotation_key3 = keys[EXPL_START_COL - 1 : EXPL_START_COL - 1 + len(LEVEL2_LABELS)]
            annotation_key4 = keys[ANNOTATION_COL4 - 1]
            text_key        = keys[1]
            current_ref     = [find_resume_index(rows, annotation_key)]

            container.children = [_make_ui(container, sheet, rows,
                                           annotation_key, annotation_key2,
                                           annotation_key3, annotation_key4,
                                           text_key, email, current_ref)]
        except Exception as e:
            with login_status:
                clear_output()
                print(f"Error loading sheet: {e}")

    login_btn.on_click(on_login)
    login_screen = widgets.VBox([
        widgets.HTML("""
            <div style="background:#2c3e50; padding:16px; border-radius:8px; margin-bottom:12px">
                <h2 style="color:white; margin:0; font-family:Helvetica">Annotation Tool</h2>
                <p style="color:#bdc3c7; margin:4px 0 0 0; font-family:Helvetica">
                    Enter your email to load your assigned sheet.
                </p>
            </div>
        """),
        email_input,
        login_btn,
        login_status
    ])

    container.children = [login_screen]
    display(container)

def _make_ui(container, sheet, rows,
             annotation_key, annotation_key2,
             annotation_key3, annotation_key4,
             text_key, annotator_name, current_ref):

    total = len(rows)
    done  = sum(1 for r in rows if str(r.get(annotation_key, "")).strip())
    row   = rows[current_ref[0]]

    header = widgets.HTML(value=f"""
        <div style="background:#2c3e50; padding:16px; border-radius:8px; margin-bottom:12px">
            <h2 style="color:white; margin:0; font-family:Helvetica">
                Annotation Tool — {annotator_name}
            </h2>
            <p style="color:#bdc3c7; margin:4px 0 0 0; font-family:Helvetica">
                Record {current_ref[0] + 1} of {total} &nbsp;•&nbsp; {done} annotated
            </p>
        </div>
    """)

    post_text = widgets.HTML(value=f"""
        <div style="background:#f0f0f0; border:1px solid #ddd; border-radius:6px;
                    padding:16px; margin-bottom:12px; font-family:Helvetica;
                    font-size:14px; color:#1a1a1a; line-height:1.6">
            <b style="color:#2c3e50">Post</b><br><br>
            {row.get(text_key, "")}
        </div>
    """)

    l1_label = widgets.HTML(value="""
        <div style="background:#eaf0fb; padding:8px 12px; border-radius:6px; margin-bottom:4px">
            <b style="font-family:Helvetica; color:#2c3e50">Level 1 — Select one</b>
        </div>
    """)

    existing1 = str(row.get(annotation_key, "")).strip()
    radio_l1  = widgets.RadioButtons(
        options=LEVEL1_LABELS,
        value=existing1 if existing1 in LEVEL1_LABELS else None,
        layout=widgets.Layout(margin="4px 0 12px 12px")
    )

    l1_box = widgets.VBox(
        [l1_label, radio_l1],
        layout=widgets.Layout(
            border="1px solid #aac4f0",
            border_radius="6px",
            margin="0 0 12px 0",
            padding="8px"
        )
    )

    l2_label = widgets.HTML(value="""
        <div style="background:#fffbe6; padding:8px 12px; border-radius:6px; margin-bottom:4px">
            <b style="font-family:Helvetica; color:#2c3e50">Level 2 — Select all that apply</b>
        </div>
    """)

    existing2      = str(row.get(annotation_key2, "")).strip()
    existing2_list = [s.strip() for s in existing2.split(",")] if existing2 else []

    checkboxes = {
        label: widgets.Checkbox(
            value=label in existing2_list,
            description=label,
            style={"description_width": "initial"},
            layout=widgets.Layout(margin="0 16px 0 0")
        )
        for label in LEVEL2_LABELS
    }

    cb_box = widgets.VBox(
        list(checkboxes.values()),
        layout=widgets.Layout(padding="4px 12px 8px 12px")
    )

    l2_box = widgets.VBox(
        [l2_label, cb_box],
        layout=widgets.Layout(
            border="1px solid #ffe082",
            border_radius="6px",
            margin="0 0 12px 0",
            padding="8px"
        )
    )

        # ── Explicitness: one group per selected Level 2 label ────────
    ex_label = widgets.HTML(value="""
        <div style="background:#eafaf1; padding:8px 12px; border-radius:6px; margin-bottom:4px">
            <b style="font-family:Helvetica; color:#2c3e50">Explicitness of Support-Seeking — select one for each Level 2 label chosen</b>
        </div>
    """)

    ex_radios = {}
    ex_cols   = {}
    for i, lab in enumerate(LEVEL2_LABELS):
        saved = str(row.get(annotation_key3[i], "")).strip()
        rb = widgets.RadioButtons(
            options=EXPLICITNESS_LABELS,
            value=saved if saved in EXPLICITNESS_LABELS else None
        )
        title = widgets.HTML(
            value=f'<div style="background:#eafaf1; padding:4px 10px; border-radius:6px; margin-bottom:4px"><b style="font-family:Helvetica; color:#1b4332">{lab}</b></div>'
        )
        ex_radios[lab] = rb
        ex_cols[lab] = widgets.VBox(
            [title, rb],
            layout=widgets.Layout(
                border="1px solid #a9dfbf", border_radius="6px",
                padding="8px", margin="0 8px 8px 0", min_width="170px",
                display="flex" if (lab in existing2_list and lab not in NO_EXPLICITNESS) else "none"
            )
        )

    ex_row = widgets.HBox(list(ex_cols.values()),
                          layout=widgets.Layout(flex_flow="row wrap"))
    ex_box = widgets.VBox([ex_label, ex_row], layout=widgets.Layout(
        border="1px solid #a9dfbf", border_radius="6px",
        margin="0 0 12px 0", padding="8px",
        display="flex" if any(l not in NO_EXPLICITNESS for l in existing2_list) else "none"))

    def update_ex(change=None):
        any_shown = False
        for lab, cb in checkboxes.items():
            show = cb.value and lab not in NO_EXPLICITNESS
            ex_cols[lab].layout.display = "flex" if show else "none"
            if show:
                any_shown = True
            else:
                ex_radios[lab].value = None
        ex_box.layout.display = "flex" if any_shown else "none"

    for cb in checkboxes.values():
        cb.observe(update_ex, names="value")

    conf_label = widgets.HTML(value="""
        <div style="background:#f5eef8; padding:8px 12px; border-radius:6px; margin-bottom:4px">
            <b style="font-family:Helvetica; color:#2c3e50">Annotator Confidence — Select one</b>
        </div>
    """)

    existing4 = str(row.get(annotation_key4, "")).strip()
    radio_conf = widgets.RadioButtons(
        options=CONFIDENCE_LABELS,
        value=existing4 if existing4 in CONFIDENCE_LABELS else None,
        layout=widgets.Layout(margin="4px 0 12px 12px")
    )

    conf_box = widgets.VBox(
        [conf_label, radio_conf],
        layout=widgets.Layout(
            border="1px solid #d2b4de",
            border_radius="6px",
            margin="0 0 12px 0",
            padding="8px"
        )
    )

    save_btn = widgets.Button(
        description="✓  Save and continue",
        layout=widgets.Layout(height="44px", width="220px")
    )
    save_btn.style.button_color = "#1e8449"   # strong green
    save_btn.style.text_color   = "#ffffff"   # white text
    save_btn.style.font_weight  = "bold"

    skip_btn = widgets.Button(
        description="Skip (no label)",
        layout=widgets.Layout(height="44px", width="180px")
    )
    skip_btn.style.button_color = "#c0392b"   
    skip_btn.style.text_color   = "#ffffff"   
    skip_btn.style.font_weight  = "bold"

    back_btn = widgets.Button(
        description="← Back",
        layout=widgets.Layout(height="44px", width="120px"),
        disabled=(current_ref[0] == 0)
    )
    back_btn.style.button_color = "#34495e"
    back_btn.style.text_color   = "#ffffff"
    back_btn.style.font_weight  = "bold"

    status = widgets.Output()

    def go_next():
        current_ref[0] += 1
        if current_ref[0] < len(rows):
            container.children = [_make_ui(container, sheet, rows,
                                           annotation_key, annotation_key2,
                                           annotation_key3, annotation_key4,
                                           text_key, annotator_name, current_ref)]
        else:
            container.children = [widgets.HTML("""
                <div style="background:#2c3e50; padding:24px;
                            border-radius:8px; text-align:center">
                    <h2 style="color:white; font-family:Helvetica">
                         All records completed! Great work.
                    </h2>
                </div>
            """)]

    def go_back(b):
        if current_ref[0] > 0:
            current_ref[0] -= 1
            container.children = [_make_ui(container, sheet, rows,
                                           annotation_key, annotation_key2,
                                           annotation_key3, annotation_key4,
                                           text_key, annotator_name, current_ref)]

    def save(b):
        level1       = radio_l1.value
        level2       = ", ".join(l for l, cb in checkboxes.items() if cb.value)
        eligible    = [l for l, cb in checkboxes.items() if cb.value and l not in NO_EXPLICITNESS]
        missing     = [l for l in eligible if not ex_radios[l].value]
        expl_values = [ex_radios[l].value if l in eligible else "" for l in LEVEL2_LABELS]
        confidence   = radio_conf.value

        error = None
        if not level1:
            error = "⚠️  Please select a Level 1 label."
        elif not level2:
            error = "⚠️  Please select at least one Level 2 label."
        elif missing:
            error = f"⚠️  Please select an option for: {', '.join(missing)}"
        elif not confidence:
            error = "⚠️  Please select your Annotator Confidence."

        if error:
            with status:
                clear_output()
                print(error)
            return

        sheet_row = current_ref[0] + 2
        first_cell = rowcol_to_a1(sheet_row, ANNOTATION_COL)
        last_cell  = rowcol_to_a1(sheet_row, ANNOTATION_COL4)
        sheet.update(values=[[level1, level2] + expl_values + [confidence]],
        range_name=f"{first_cell}:{last_cell}")

        rows[current_ref[0]][annotation_key]  = level1
        rows[current_ref[0]][annotation_key2] = level2
        for i, v in enumerate(expl_values):
            rows[current_ref[0]][annotation_key3[i]] = v
        rows[current_ref[0]][annotation_key4] = confidence

        go_next()

    def skip(b):
        sheet_row = current_ref[0] + 2
        sheet.update_cell(sheet_row, ANNOTATION_COL, "skip")
        rows[current_ref[0]][annotation_key] = "skip"
        go_next()


    back_btn.on_click(go_back)
    save_btn.on_click(save)
    skip_btn.on_click(skip)

    btn_row = widgets.HBox([back_btn, save_btn, skip_btn], layout=widgets.Layout(gap="12px"))

    return widgets.VBox(
        [header, post_text, l1_box, l2_box, ex_box, conf_box, btn_row, status],
        layout=widgets.Layout(max_width="750px", padding="8px")
    )
