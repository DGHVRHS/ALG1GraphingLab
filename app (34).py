import streamlit as st
import pandas as pd
import numpy as np

st.set_page_config(page_title="Algebra 1 Lab: Linear Inequalities & Systems", layout="wide")

# ==============================================================================
# HELPER FUNCTIONS FOR INTERACTIVE CHARTS (VEGA-LITE / BUILT-IN)
# ==============================================================================
def render_inequality_graph(
    x_min, x_max, y_min, y_max,
    m, b,
    student_line_style, student_shade,
    test_points=None,
    show_answer_overlay=False,
    true_solid=True, true_shade_above=False,
    x_title="x", y_title="y", title="Linear Inequality Grapher"
):
    xs = np.linspace(x_min, x_max, 120)
    ys_line = m * xs + b

    layers = []

    # 1. Student's chosen shaded half-plane
    if student_shade in ["Shade Above", "Shade Below"]:
        shade_df = pd.DataFrame({
            "x": xs,
            "y_line": ys_line,
            "y_bound": [y_max if student_shade == "Shade Above" else y_min] * len(xs)
        })
        layers.append({
            "data": {"values": shade_df.to_dict(orient="records")},
            "mark": {"type": "area", "color": "#3b82f6", "opacity": 0.25},
            "encoding": {
                "x": {"field": "x", "type": "quantitative", "scale": {"domain": [x_min, x_max]}},
                "y": {"field": "y_line", "type": "quantitative", "scale": {"domain": [y_min, y_max]}},
                "y2": {"field": "y_bound"}
            }
        })

    # 2. Optional Answer Key Overlay
    if show_answer_overlay:
        ans_shade_df = pd.DataFrame({
            "x": xs,
            "y_line": ys_line,
            "y_bound": [y_max if true_shade_above else y_min] * len(xs)
        })
        layers.append({
            "data": {"values": ans_shade_df.to_dict(orient="records")},
            "mark": {"type": "area", "color": "#10b981", "opacity": 0.22},
            "encoding": {
                "x": {"field": "x", "type": "quantitative"},
                "y": {"field": "y_line", "type": "quantitative"},
                "y2": {"field": "y_bound"}
            }
        })

    # 3. Coordinate axes (x = 0 and y = 0) if within view
    if x_min <= 0 <= x_max:
        layers.append({
            "data": {"values": [{"x": 0}]},
            "mark": {"type": "rule", "color": "#111827", "strokeWidth": 1.8},
            "encoding": {"x": {"field": "x", "type": "quantitative"}}
        })
    if y_min <= 0 <= y_max:
        layers.append({
            "data": {"values": [{"y": 0}]},
            "mark": {"type": "rule", "color": "#111827", "strokeWidth": 1.8},
            "encoding": {"y": {"field": "y", "type": "quantitative"}}
        })

    # 4. Boundary Line (Solid vs Dashed)
    line_df = pd.DataFrame({"x": xs, "y": ys_line})
    line_mark = {"type": "line", "color": "#dc2626", "strokeWidth": 3}
    if student_line_style == "Dashed Line (< or >)":
        line_mark["strokeDash"] = [8, 6]

    layers.append({
        "data": {"values": line_df.to_dict(orient="records")},
        "mark": line_mark,
        "encoding": {
            "x": {"field": "x", "type": "quantitative", "title": x_title, "scale": {"domain": [x_min, x_max]}},
            "y": {"field": "y", "type": "quantitative", "title": y_title, "scale": {"domain": [y_min, y_max]}}
        }
    })

    # 5. Test Points / Plotted Ordered Pairs
    if test_points:
        pts_df = pd.DataFrame(test_points)
        layers.append({
            "data": {"values": pts_df.to_dict(orient="records")},
            "mark": {"type": "circle", "size": 120, "stroke": "#111827", "strokeWidth": 1.5},
            "encoding": {
                "x": {"field": "x", "type": "quantitative"},
                "y": {"field": "y", "type": "quantitative"},
                "color": {
                    "field": "status",
                    "type": "nominal",
                    "scale": {
                        "domain": ["Valid Solution", "Not a Solution", "On Boundary Line"],
                        "range": ["#16a34a", "#dc2626", "#f59e0b"]
                    },
                    "legend": {"title": "Point Status"}
                },
                "tooltip": [
                    {"field": "label", "type": "nominal", "title": "Point"},
                    {"field": "status", "type": "nominal", "title": "Result"}
                ]
            }
        })

    spec = {
        "title": title,
        "height": 420,
        "layer": layers
    }
    st.vega_lite_chart(spec, use_container_width=True)


def render_system_graph(x_min, x_max, y_min, y_max, eq1, eq2, x_title="x", y_title="y", title="System of Two Linear Equations"):
    xs = np.linspace(x_min, x_max, 120)
    layers = []

    if x_min <= 0 <= x_max:
        layers.append({
            "data": {"values": [{"x": 0}]},
            "mark": {"type": "rule", "color": "#111827", "strokeWidth": 1.5},
            "encoding": {"x": {"field": "x", "type": "quantitative"}}
        })
    if y_min <= 0 <= y_max:
        layers.append({
            "data": {"values": [{"y": 0}]},
            "mark": {"type": "rule", "color": "#111827", "strokeWidth": 1.5},
            "encoding": {"y": {"field": "y", "type": "quantitative"}}
        })

    df1 = pd.DataFrame({"x": xs, "y": eq1["m"] * xs + eq1["b"], "Equation": [eq1["label"]] * len(xs)})
    df2 = pd.DataFrame({"x": xs, "y": eq2["m"] * xs + eq2["b"], "Equation": [eq2["label"]] * len(xs)})
    both_df = pd.concat([df1, df2], ignore_index=True)

    layers.append({
        "data": {"values": both_df.to_dict(orient="records")},
        "mark": {"type": "line", "strokeWidth": 3.5},
        "encoding": {
            "x": {"field": "x", "type": "quantitative", "title": x_title, "scale": {"domain": [x_min, x_max]}},
            "y": {"field": "y", "type": "quantitative", "title": y_title, "scale": {"domain": [y_min, y_max]}},
            "color": {
                "field": "Equation",
                "type": "nominal",
                "scale": {"range": ["#2563eb", "#ea580c"]}
            },
            "strokeDash": {
                "field": "Equation",
                "type": "nominal",
                "scale": {"range": [[1, 0], [8, 5]]}
            }
        }
    })

    spec = {"title": title, "height": 360, "layer": layers}
    st.vega_lite_chart(spec, use_container_width=True)


# ==============================================================================
# SESSION STATE
# ==============================================================================
if "mystery_guesses" not in st.session_state:
    st.session_state.mystery_guesses = pd.DataFrame({
        "Guess #": [1, 2, 3, 4, 5],
        "First Number (x)": [None, None, None, None, None],
        "Second Number (y)": [None, None, None, None, None]
    })

if "workshop_table" not in st.session_state:
    st.session_state.workshop_table = pd.DataFrame({
        "Classmate": [1, 2, 3, 4, 5, 6],
        "Tutoring Time, t (min)": [None, None, None, None, None, None],
        "Advising Time, a (min)": [None, None, None, None, None, None]
    })


# ==============================================================================
# SIDEBAR & HEADER
# ==============================================================================
with st.sidebar:
    st.header("🧑‍🎓 Algebra 1 Interactive Lesson")
    student_name = st.text_input("Student Name:", placeholder="Enter your name")
    st.markdown(
        "**Worksheets Covered:**\n"
        "1. *Can You Guess My Numbers?* & Graphing Linear Inequalities in Two Variables\n"
        "2. *Planning the Class Workshop* & Determining Number of Solutions Algebraically"
    )
    st.divider()
    st.subheader("📐 Quick Inequality & Systems Guide")
    st.markdown(
        "- **Dashed Boundary ($<$ or $>$):** Points *on* the line are **not** included.\n"
        "- **Solid Boundary ($\\le$ or $\\ge$):** Points *on* the line **are** included.\n"
        "- **0 Solutions:** Parallel lines (same slope, different intercepts; false statement like $0 = -4$).\n"
        "- **1 Solution:** Intersecting lines (different slopes).\n"
        "- **Infinitely Many Solutions:** Identical lines (same slope and same intercept; true identity like $0 = 0$)."
    )

st.title("📘 Interactive Algebra 1 Lab: Linear Inequalities & Number of Solutions")

tab1, tab2, tab3, tab4 = st.tabs([
    "1️⃣ Opener: Can You Guess My Numbers?",
    "2️⃣ Graphing Linear Inequalities",
    "3️⃣ Workshop: Number of Solutions",
    "4️⃣ Algebraic Systems Practice"
])

# ==============================================================================
# TAB 1: CAN YOU GUESS MY NUMBERS? (WORKSHEET 1, PAGES 1-2)
# ==============================================================================
with tab1:
    st.header("🎲 Activity 1: Can You Guess My Numbers?")
    st.info(
        "**Game Rules:** I'm thinking of two mystery numbers. **The second number ($y$) is more than double the first number ($x$)** ($y > 2x$). "
        "If you guess my two mystery numbers, you win a \\$100 prize!"
    )

    col_g1, col_g2 = st.columns([1, 1.35])

    with col_g1:
        st.subheader("1. Enter Your 5 Guesses $(x, y)$")
        edited_guesses = st.data_editor(
            st.session_state.mystery_guesses,
            hide_index=True,
            use_container_width=True,
            column_config={
                "Guess #": st.column_config.NumberColumn(disabled=True),
                "First Number (x)": st.column_config.NumberColumn(min_value=-6.0, max_value=6.0, step=1.0),
                "Second Number (y)": st.column_config.NumberColumn(min_value=-6.0, max_value=6.0, step=1.0),
            },
            key="editor_mystery"
        )
        st.session_state.mystery_guesses = edited_guesses

        include_clues = st.checkbox("Include Teddy (15, 30) & Gio (-3, -5) in checks", value=True)
        show_y2x = st.checkbox("7. Graph the boundary line y = 2x", value=True)
        show_region_y2x = st.checkbox("8. Shade the winning region (y > 2x)", value=False)

    with col_g2:
        st.subheader("6–8. Coordinate Grid Visualization ($-6 \\le x, y \\le 6$)")
        plotted_pts = []

        # Add student guesses that fit on [-6, 6]
        for _, row in edited_guesses.iterrows():
            gx, gy = row["First Number (x)"], row["Second Number (y)"]
            if pd.notna(gx) and pd.notna(gy):
                gx, gy = float(gx), float(gy)
                if gy > 2 * gx:
                    st_lbl = "Valid Solution"
                elif np.isclose(gy, 2 * gx):
                    st_lbl = "On Boundary Line"
                else:
                    st_lbl = "Not a Solution"
                plotted_pts.append({"x": gx, "y": gy, "status": st_lbl, "label": f"Your Guess ({gx:g}, {gy:g})"})

        # Add Gio (-3, -5) since it fits on the [-6, 6] grid
        if include_clues:
            plotted_pts.append({"x": -3.0, "y": -5.0, "status": "Valid Solution", "label": "Gio (-3, -5): -5 > 2(-3)"})

        render_inequality_graph(
            -6, 6, -6, 6,
            m=2.0, b=0.0,
            student_line_style="Dashed Line (< or >)" if show_y2x else "None",
            student_shade="Shade Above" if show_region_y2x else "None",
            test_points=plotted_pts,
            x_title="First Number (x)",
            y_title="Second Number (y)",
            title="Mystery Numbers Graph: y > 2x"
        )

    st.divider()
    st.subheader("📝 Worksheet Questions (1–8) & Reinforcement")

    q1_c1, q1_c2 = st.columns(2)
    with q1_c1:
        with st.container(border=True):
            st.markdown("**Question 2:** Jenin guessed **23** as the first number and **40** as the second number. Is this a reasonable guess?")
            ans_q2 = st.radio(
                "Jenin (23, 40):",
                [
                    "No — double 23 is 46, and 40 is NOT more than 46 (40 < 46).",
                    "Yes — 40 is larger than 23, so it satisfies the rule.",
                    "Yes — 23 + 40 is greater than 50."
                ],
                index=None, key="m_q2"
            )
            if ans_q2:
                if ans_q2.startswith("No"):
                    st.success("✅ Correct! $2(23) = 46$, and $40$ is less than $46$.")
                else:
                    st.error("❌ Check the rule: 'second number is MORE than double the first number.' Double 23 is 46, and 40 is not more than 46.")

        with st.container(border=True):
            st.markdown("**Question 4:** Teddy guessed **15** as the first number and **30** as the second number. Is this a reasonable guess?")
            ans_q4 = st.radio(
                "Teddy (15, 30):",
                [
                    "No — 30 is EQUAL to double 15 (30 = 2 × 15), not MORE than double 15.",
                    "Yes — 30 is exactly double 15, which wins the prize.",
                    "No — 15 is too small to be the first number."
                ],
                index=None, key="m_q4"
            )
            if ans_q4:
                if ans_q4.startswith("No — 30"):
                    st.success("✅ Spot on! Because 'more than' is strict ($y > 2x$), points ON the line $y = 2x$ like $(15, 30)$ are NOT solutions.")
                else:
                    st.error("❌ Careful! 'More than double' means strictly greater ($y > 2x$), not equal ($y = 2x$).")

    with q1_c2:
        with st.container(border=True):
            st.markdown("**Question 5:** Gio guessed **-3** as the first number and **-5** as the second number. Is this a reasonable guess?")
            ans_q5 = st.radio(
                "Gio (-3, -5):",
                [
                    "Yes — double -3 is -6, and -5 is greater than -6 (-5 > -6).",
                    "No — negative numbers cannot be mystery numbers.",
                    "No — -5 is further from zero than -3, so it is smaller than -6."
                ],
                index=None, key="m_q5"
            )
            if ans_q5:
                if ans_q5.startswith("Yes"):
                    st.success("✅ Correct! On a number line, $-5$ is to the right of $-6$, so $-5 > 2(-3)$.")
                else:
                    st.error("❌ Calculate $2(-3) = -6$. Since $-5 > -6$, Gio's guess satisfies the rule!")

        with st.container(border=True):
            st.markdown("**Questions 3, 7 & 8 (Big Idea & Follow-Up):** Where are all valid guesses located relative to $y = 2x$, and how many guesses would guarantee winning?")
            ans_q8 = st.radio(
                "Geometric pattern:",
                [
                    "All valid guesses lie strictly ABOVE the dashed line y = 2x, and there are infinitely many possible pairs (so even 1,000 guesses wouldn't guarantee a win!).",
                    "All valid guesses lie ON the solid line y = 2x, so 10 guesses will guarantee a win.",
                    "All valid guesses lie BELOW the line y = 2x in Quadrant IV."
                ],
                index=None, key="m_q8"
            )
            if ans_q8:
                if ans_q8.startswith("All valid guesses lie strictly ABOVE"):
                    st.success("✅ Exactly! A linear inequality in two variables has infinitely many solutions forming a shaded half-plane.")
                else:
                    st.error("❌ Toggle checkboxes 7 & 8 above to see that valid solutions form an entire shaded region above the dashed line $y = 2x$.")


# ==============================================================================
# TAB 2: GRAPHING LINEAR INEQUALITIES IN TWO VARIABLES (WORKSHEET 1, PAGES 4-5)
# ==============================================================================
with tab2:
    st.header("📈 Activity 2: Interactive Linear Inequality Graphing Studio")
    st.markdown(
        "Use the interactive graphing tool below to build the boundary line, choose **Solid vs. Dashed**, shade the correct "
        "half-plane, and test ordered pairs for each **Check Your Understanding** problem."
    )

    graph_presets = {
        "Problem 1: y ≤ -3x + 8": {
            "m": -3.0, "b": 8.0,
            "x_min": -8, "x_max": 8, "y_min": -12, "y_max": 12,
            "x_title": "x", "y_title": "y",
            "true_solid": True, "true_shade_above": False,
            "default_pts": [(0, 0), (2, 2), (4, 0)],
            "eval_fn": lambda x, y: y <= -3 * x + 8,
            "eq_fn": lambda x, y: np.isclose(y, -3 * x + 8),
            "desc": "Graph all solutions to $y \\le -3x + 8$ on $[-8, 8] \\times [-12, 12]$."
        },
        "Problem 2c: School Musical Tickets (12x + 8y > 800)": {
            "m": -1.5, "b": 100.0,
            "x_min": 0, "x_max": 160, "y_min": 0, "y_max": 140,
            "x_title": "Adult tickets (x)", "y_title": "Student tickets (y)",
            "true_solid": False, "true_shade_above": True,
            "default_pts": [(50, 40), (40, 40), (60, 20)],
            "eval_fn": lambda x, y: 12 * x + 8 * y > 800,
            "eq_fn": lambda x, y: np.isclose(12 * x + 8 * y, 800),
            "desc": "Adult tickets ($x$) are \\$12 and student tickets ($y$) are \\$8. Goal: more than \\$800 ($12x + 8y > 800$, or $y > -1.5x + 100$)."
        },
        "Problem 3: Test Points in 2x - 5y > 10": {
            "m": 0.4, "b": -2.0,
            "x_min": -6, "x_max": 10, "y_min": -6, "y_max": 6,
            "x_title": "x", "y_title": "y",
            "true_solid": False, "true_shade_above": False,
            "default_pts": [(8, 1), (0, -2), (-2, -4)],
            "eval_fn": lambda x, y: 2 * x - 5 * y > 10,
            "eq_fn": lambda x, y: np.isclose(2 * x - 5 * y, 10),
            "desc": "Boundary line: $2x - 5y = 10 \\Rightarrow y = 0.4x - 2$. Testing $(8, 1)$, $(0, -2)$, and $(-2, -4)$."
        }
    }

    ctrl_c, viz_c = st.columns([1, 1.55])

    with ctrl_c:
        chosen_gp = st.selectbox("Select Worksheet Inequality to Graph:", list(graph_presets.keys()))
        gp = graph_presets[chosen_gp]
        st.info(gp["desc"])

        line_choice = st.radio(
            "Step 1 — Boundary Line Type:",
            ["Solid Line (≤ or ≥)", "Dashed Line (< or >)"],
            index=0,
            key=f"line_{chosen_gp}"
        )
        shade_choice = st.radio(
            "Step 2 — Shading Direction:",
            ["None", "Shade Above", "Shade Below"],
            index=0,
            key=f"shade_{chosen_gp}"
        )

        st.markdown("**Step 3 — Plot a Custom Test Point $(x, y)$:**")
        tp_c1, tp_c2 = st.columns(2)
        with tp_c1:
            custom_tx = st.number_input("Test x:", value=float(gp["default_pts"][0][0]), step=1.0, key=f"tx_{chosen_gp}")
        with tp_c2:
            custom_ty = st.number_input("Test y:", value=float(gp["default_pts"][0][1]), step=1.0, key=f"ty_{chosen_gp}")

        show_presets = st.checkbox("Show problem's reference points on grid", value=True, key=f"ref_{chosen_gp}")
        check_graph = st.button("✅ Check My Graph Setup", type="primary", use_container_width=True, key=f"chk_{chosen_gp}")

        if check_graph:
            user_solid = line_choice.startswith("Solid")
            user_above = (shade_choice == "Shade Above")
            if shade_choice == "None":
                st.warning("⚠️ Remember to select **Shade Above** or **Shade Below** in Step 2!")
            elif user_solid == gp["true_solid"] and user_above == gp["true_shade_above"]:
                st.success("🎉 **Perfect Graph!** Both your boundary line style and shaded half-plane are 100% accurate!")
            else:
                if user_solid != gp["true_solid"]:
                    st.error(f"❌ Boundary line check: Because the inequality is {'inclusive (≤/≥)' if gp['true_solid'] else 'strict (</>)'}, use a **{'Solid' if gp['true_solid'] else 'Dashed'} Line**.")
                if user_above != gp["true_shade_above"]:
                    st.error(f"❌ Shading check: Test $(0, 0)$ (or a point off the line) — you should **{'Shade Above' if gp['true_shade_above'] else 'Shade Below'}** the boundary line.")

    with viz_c:
        pts_to_plot = []
        raw_pts = list(gp["default_pts"]) if show_presets else []
        if (custom_tx, custom_ty) not in raw_pts:
            raw_pts.append((custom_tx, custom_ty))

        for px, py in raw_pts:
            if gp["eval_fn"](px, py):
                st_str = "Valid Solution"
            elif gp["eq_fn"](px, py):
                st_str = "On Boundary Line"
            else:
                st_str = "Not a Solution"
            pts_to_plot.append({"x": float(px), "y": float(py), "status": st_str, "label": f"({px:g}, {py:g})"})

        render_inequality_graph(
            gp["x_min"], gp["x_max"], gp["y_min"], gp["y_max"],
            m=gp["m"], b=gp["b"],
            student_line_style=line_choice,
            student_shade=shade_choice,
            test_points=pts_to_plot,
            show_answer_overlay=check_graph,
            true_solid=gp["true_solid"],
            true_shade_above=gp["true_shade_above"],
            x_title=gp["x_title"],
            y_title=gp["y_title"],
            title=chosen_gp
        )

    st.divider()
    st.subheader("📝 Check Your Understanding & Follow-Up Questions (Worksheet 1, Pages 4–5)")

    cyu1, cyu2 = st.columns(2)
    with cyu1:
        with st.container(border=True):
            st.markdown("**Problem 2a & 2b (School Musical Tickets):** Which inequality models making *more than* \\$800 with adult tickets ($x$) at \\$12 and student tickets ($y$) at \\$8, and which ticket bundle meets the goal?")
            ans_p2 = st.radio(
                "Musical Tickets:",
                [
                    "12x + 8y > 800; selling 50 adult and 40 student tickets makes $920 (> $800).",
                    "12x + 8y ≥ 800; selling 40 adult and 40 student tickets makes $800, which is strictly more than $800.",
                    "8x + 12y > 800; selling 30 adult and 30 student tickets makes $600."
                ],
                index=None, key="cyu_p2"
            )
            if ans_p2:
                if ans_p2.startswith("12x + 8y > 800"):
                    st.success("✅ Correct! $12(50) + 8(40) = 600 + 320 = \\$920 > \\$800$. Notice $(40, 40)$ gives exactly \\$800, which lies on the dashed boundary line.")
                else:
                    st.error("❌ Check the wording: 'more than $800' means strictly greater (`>`), so $12x + 8y > 800$.")

        with st.container(border=True):
            st.markdown("**Problem 3 (Testing Ordered Pairs in $2x - 5y > 10$):** Which of the three worksheet points—**(a) $(8, 1)$**, **(b) $(0, -2)$**, **(c) $(-2, -4)$**—are solutions?")
            ans_p3 = st.radio(
                "Ordered pairs for 2x - 5y > 10:",
                [
                    "Only (a) (8, 1) and (c) (-2, -4) are solutions; (b) (0, -2) gives 10 > 10 (False).",
                    "All three points (a), (b), and (c) are solutions.",
                    "Only (a) (8, 1) is a solution; (-2, -4) gives -24 > 10 (False)."
                ],
                index=None, key="cyu_p3"
            )
            if ans_p3:
                if ans_p3.startswith("Only (a)"):
                    st.success("✅ Nailed it! (a) $2(8)-5(1)=11>10$ (True); (b) $2(0)-5(-2)=10>10$ (False, on dashed line); (c) $2(-2)-5(-4)=-4+20=16>10$ (True).")
                else:
                    st.error("❌ Watch the negative signs in (c): $2(-2) - 5(-4) = -4 - (-20) = -4 + 20 = 16 > 10$!")

    with cyu2:
        with st.container(border=True):
            st.markdown("**Problem 4 (Solid vs. Dashed Boundary):** What is the difference between a dashed and solid boundary line?")
            ans_p4 = st.radio(
                "Boundary rule:",
                [
                    "Solid lines (≤, ≥) include points on the line as solutions; Dashed lines (<, >) exclude points on the line.",
                    "Solid lines mean shade above; Dashed lines mean shade below.",
                    "Solid lines are used when the slope is positive; Dashed lines when the slope is negative."
                ],
                index=None, key="cyu_p4"
            )
            if ans_p4:
                if ans_p4.startswith("Solid lines"):
                    st.success("✅ Correct! Inclusive inequalities ($\\le, \\ge$) include the boundary; strict inequalities ($<, >$) do not.")
                else:
                    st.error("❌ Boundary style depends solely on whether the inequality symbol includes 'or equal to' ($\\le, \\ge$ vs. $<, >$).")

        with st.container(border=True):
            st.markdown("**Follow-Up Reinforcement Question:** A student graphs $3x - 2y \\ge 12$ and automatically shades **above** because the sign is $\\ge$. Why is that a trap?")
            ans_fu1 = st.radio(
                "Shading trap:",
                [
                    "Dividing by -2 to isolate y flips the inequality to y ≤ 1.5x - 6, so the true shading is BELOW the line!",
                    "Because 12 is positive, you never shade when graphing ≥.",
                    "It is not a trap — ≥ always means shade above regardless of the coefficient on y."
                ],
                index=None, key="cyu_fu1"
            )
            if ans_fu1:
                if ans_fu1.startswith("Dividing by -2"):
                    st.success("✅ Great catch! Always test a point like $(0,0)$ ($0 \\ge 12$ is False) or solve for $y$ carefully when $y$ has a negative coefficient.")
                else:
                    st.error("❌ Solve for $y$: $-2y \\ge -3x + 12 \\Rightarrow y \\le 1.5x - 6$. Dividing by a negative reverses the inequality!")


# ==============================================================================
# TAB 3: PLANNING THE CLASS WORKSHOP (WORKSHEET 2, PAGES 1-2)
# ==============================================================================
with tab3:
    st.header("🗓️ Activity 3: Planning the Class Workshop")
    st.markdown(
        "Your math club is hosting a peer-tutoring and college-prep workshop with **tutoring sessions ($t$ minutes each)** and "
        "**advising sessions ($a$ minutes each)**."
    )

    ws_c1, ws_c2 = st.columns([1.15, 1.35])

    with ws_c1:
        st.subheader("Step 1: Classmate Preferences Table")
        st.caption("Enter 6 classmate preferences for tutoring ($t$) and advising ($a$) minutes (or load sample responses):")
        if st.button("📥 Load Sample Classmate Data", key="load_ws"):
            st.session_state.workshop_table = pd.DataFrame({
                "Classmate": [1, 2, 3, 4, 5, 6],
                "Tutoring Time, t (min)": [15, 30, 45, 60, 20, 35],
                "Advising Time, a (min)": [40, 30, 20, 10, 35, 25]
            })
            st.rerun()

        edited_ws = st.data_editor(
            st.session_state.workshop_table,
            hide_index=True,
            use_container_width=True,
            column_config={
                "Classmate": st.column_config.NumberColumn(disabled=True),
                "Tutoring Time, t (min)": st.column_config.NumberColumn(min_value=0, max_value=120, step=5),
                "Advising Time, a (min)": st.column_config.NumberColumn(min_value=0, max_value=120, step=5),
            },
            key="editor_ws"
        )
        st.session_state.workshop_table = edited_ws

        # Compute 2t + 3a live
        calc_df = edited_ws.copy()
        calc_df["Total Minutes (2t + 3a)"] = calc_df.apply(
            lambda r: int(2 * r["Tutoring Time, t (min)"] + 3 * r["Advising Time, a (min)"])
            if pd.notna(r["Tutoring Time, t (min)"]) and pd.notna(r["Advising Time, a (min)"]) else None,
            axis=1
        )
        st.dataframe(calc_df, hide_index=True, use_container_width=True)

    with ws_c2:
        st.subheader("Visualizing the Three Schedule Blocks")
        block_compare = st.radio(
            "Compare Equations on the $(t, a)$ Coordinate Plane:",
            [
                "Block 1 (2t + 3a = 150) vs. Block 2 (4t + 6a = 300)",
                "Block 1 (2t + 3a = 150) vs. Block 3 (6t + 9a = 420)"
            ]
        )
        if block_compare.startswith("Block 1 (2t + 3a = 150) vs. Block 2"):
            render_system_graph(
                0, 80, 0, 60,
                eq1={"m": -2/3, "b": 50.0, "label": "Block 1: 2t + 3a = 150"},
                eq2={"m": -2/3, "b": 50.0, "label": "Block 2: 4t + 6a = 300"},
                x_title="Tutoring Session Length, t (min)",
                y_title="Advising Session Length, a (min)",
                title="Coincident Lines → Infinitely Many Solutions (0 = 0)"
            )
            st.info("Notice the two lines overlap completely! Every $(t, a)$ pair on Block 1 also satisfies Block 2.")
        else:
            render_system_graph(
                0, 80, 0, 60,
                eq1={"m": -2/3, "b": 50.0, "label": "Block 1: 2t + 3a = 150"},
                eq2={"m": -2/3, "b": 140/3, "label": "Block 3: 6t + 9a = 420"},
                x_title="Tutoring Session Length, t (min)",
                y_title="Advising Session Length, a (min)",
                title="Parallel Lines → 0 Solutions (0 = -30, False)"
            )
            st.warning("Notice the two lines have the exact same slope ($-2/3$) but different intercepts ($50$ vs. $46.7$). They never intersect!")

    st.divider()
    st.subheader("📝 Workshop Questions (1–3)")
    wq1, wq2, wq3 = st.columns(3)
    with wq1:
        with st.container(border=True):
            st.markdown("**Question 1:** Block 1 has 2 tutoring and 3 advising sessions totaling 150 min ($2t + 3a = 150$). If $t = 30\\text{ min}$, what is $a$, and how many solutions exist?")
            ans_w1 = st.radio(
                "Block 1:",
                [
                    "a = 30 min; infinitely many pairs (t, a) satisfy this single linear equation.",
                    "a = 45 min; only 1 solution exists.",
                    "a = 20 min; 0 solutions exist."
                ],
                index=None, key="ws_q1"
            )
            if ans_w1:
                if ans_w1.startswith("a = 30"):
                    st.success("✅ Correct! $2(30) + 3(30) = 60 + 90 = 150$, and $(15, 40)$ or $(45, 20)$ also work.")
                else:
                    st.error("❌ Substitute $t = 30$: $2(30) + 3a = 150 \\Rightarrow 3a = 90 \\Rightarrow a = 30$.")

    with wq2:
        with st.container(border=True):
            st.markdown("**Question 2:** Block 2 has $4t + 6a = 300$. When you solve the system $\\{2t + 3a = 150,\\ 4t + 6a = 300\\}$ by elimination, what happens?")
            ans_w2 = st.radio(
                "Block 1 & Block 2 System:",
                [
                    "Both variables cancel to give 0 = 0 (always true), meaning infinitely many solutions because Equation 2 is just 2 × Equation 1.",
                    "Both variables cancel to give 0 = 150 (false), meaning 0 solutions.",
                    "You get a single unique solution t = 30, a = 30."
                ],
                index=None, key="ws_q2"
            )
            if ans_w2:
                if ans_w2.startswith("Both variables cancel to give 0 = 0"):
                    st.success("✅ Spot on! Multiplying $2t + 3a = 150$ by $2$ gives $4t + 6a = 300$—they are the exact same constraint.")
                else:
                    st.error("❌ Multiply Equation 1 by $-2$: $-4t - 6a = -300$. Adding to $4t + 6a = 300$ yields $0 = 0$.")

    with wq3:
        with st.container(border=True):
            st.markdown("**Question 3:** Block 3 has 6 tutoring and 9 advising sessions totaling **420 minutes** ($6t + 9a = 420$). Is this possible with session lengths from Block 1?")
            ans_w3 = st.radio(
                "Block 3 Feasibility:",
                [
                    "No (0 solutions) — 3 × (2t + 3a) must equal 3 × 150 = 450 min, not 420 min (0 = -30, False).",
                    "Yes — t = 25 and a = 30 works for both blocks.",
                    "Yes — infinitely many solutions work."
                ],
                index=None, key="ws_q3"
            )
            if ans_w3:
                if ans_w3.startswith("No"):
                    st.success("✅ Exactly! Multiplying Block 1 by 3 gives $6t + 9a = 450$, which contradicts $6t + 9a = 420$.")
                else:
                    st.error("❌ Multiply $2t + 3a = 150$ by $3$: $6t + 9a = 450 \\neq 420$, leaving $0 = -30$ (no solution).")


# ==============================================================================
# TAB 4: DETERMINING NUMBER OF SOLUTIONS ALGEBRAICALLY (WORKSHEET 2, PAGES 4-5)
# ==============================================================================
with tab4:
    st.header("🧮 Activity 4: Determining Number of Solutions Algebraically")
    st.markdown("Complete all **5 Check Your Understanding problems** from the worksheet below, then try the **Reinforcement Challenge**.")

    sys_problems = [
        {
            "id": "s1a",
            "title": "Problem 1a: Solve Algebraically",
            "prompt": r"Determine the number of solutions for the system: $\begin{cases} 3x - 5y = 8 \\ -3x + 5y = -12 \end{cases}$",
            "options": [
                "0 solutions (Adding the equations gives 0 = -4, a false statement; parallel lines)",
                "Infinitely many solutions (Adding the equations gives 0 = 0)",
                "1 solution: (x, y) = (4, 0)"
            ],
            "answer": "0 solutions (Adding the equations gives 0 = -4, a false statement; parallel lines)",
            "explanation": "Add the two equations directly: (3x - 3x) + (-5y + 5y) = 8 + (-12) → 0 = -4 (False), so there are 0 solutions."
        },
        {
            "id": "s1b",
            "title": "Problem 1b: Solve Algebraically",
            "prompt": r"Determine the number of solutions for the system: $\begin{cases} 7x - y = -21 \\ 3x - 2y = 4 \end{cases}$",
            "options": [
                "1 solution: (-4.18, -8.27) — the lines have different slopes (7 vs. 1.5) and intersect once",
                "0 solutions — the lines are parallel",
                "Infinitely many solutions — one equation is a multiple of the other"
            ],
            "answer": "1 solution: (-4.18, -8.27) — the lines have different slopes (7 vs. 1.5) and intersect once",
            "explanation": "Multiplying the first equation by -2 gives -14x + 2y = 42. Adding 3x - 2y = 4 yields -11x = 46 → x = -46/11 ≈ -4.18, y = -91/11 ≈ -8.27 (1 unique intersection)."
        },
        {
            "id": "s2",
            "title": "Problem 2: Jayne, Hector & Rodrigo's Burger Order",
            "prompt": (
                "Jayne ordered **2 shakes and 4 hamburgers for \\$25.98**. Hector ordered **1 shake and 2 hamburgers for \\$12.99**. "
                "Rodrigo ordered **3 shakes and 6 hamburgers for \\$46.76** and thinks the cashier made a mistake. Which analysis is correct?"
            ),
            "options": [
                "Hector's order is half of Jayne's (infinitely many solutions, so we cannot find individual prices), AND Rodrigo is right — 3 shakes + 6 burgers should cost 3 × $12.99 = $38.97, not $46.76!",
                "We can solve the system to find shakes cost $3.99 and burgers cost $4.50, so Rodrigo's bill of $46.76 is accurate.",
                "Jayne and Hector's equations contradict each other (0 solutions), while Rodrigo's order has 1 unique solution."
            ],
            "answer": "Hector's order is half of Jayne's (infinitely many solutions, so we cannot find individual prices), AND Rodrigo is right — 3 shakes + 6 burgers should cost 3 × $12.99 = $38.97, not $46.76!",
            "explanation": "2s + 4h = 25.98 is just 2 × (s + 2h = 12.99), giving infinitely many price pairs. Tripling Hector's order gives 3s + 6h = 3($12.99) = $38.97, so the cashier overcharged Rodrigo by $7.79."
        },
        {
            "id": "s3",
            "title": "Problem 3: Simplifying a System",
            "prompt": r"Determine the number of solutions for: $\begin{cases} 2x + 3y = 9 \\ 4x + 6y = 18 \end{cases}$",
            "options": [
                "Infinitely many solutions (Multiplying Eq. 1 by -2 gives -4x - 6y = -18, which cancels to 0 = 0)",
                "0 solutions (Parallel lines)",
                "1 solution: (3, 1)"
            ],
            "answer": "Infinitely many solutions (Multiplying Eq. 1 by -2 gives -4x - 6y = -18, which cancels to 0 = 0)",
            "explanation": "Every term in 4x + 6y = 18 is double 2x + 3y = 9. Elimination gives 0 = 0 (always true), meaning infinitely many solutions."
        },
        {
            "id": "s4",
            "title": "Problem 4: Substitution Method",
            "prompt": r"Use substitution on $\begin{cases} y = 4x - 7 \\ 8x - 2y = 14 \end{cases}$. What does the resulting equation tell you?",
            "options": [
                "Infinitely many solutions — substituting y = 4x - 7 gives 8x - 2(4x - 7) = 14 → 14 = 14 (an identity that is always true).",
                "0 solutions — substituting gives 0 = 14 (false).",
                "1 solution — substituting gives x = 7."
            ],
            "answer": "Infinitely many solutions — substituting y = 4x - 7 gives 8x - 2(4x - 7) = 14 → 14 = 14 (an identity that is always true).",
            "explanation": "8x - 8x + 14 = 14 simplifies to 14 = 14. Because all variables cancel into a true identity, both equations represent the same line."
        },
        {
            "id": "s5",
            "title": "Problem 5: School Candle Fundraiser",
            "prompt": (
                "At a school fundraiser, **3 small candles and 2 large candles cost \\$26.00** ($3s + 2l = 26$). "
                "A second customer buys **6 small candles and 4 large candles for \\$48.00** ($6s + 4l = 48$). "
                "How many solutions does this system have, and what does it mean?"
            ),
            "options": [
                "0 solutions (0 = -4, False) — the pricing is inconsistent because doubling the first order should cost $52.00, not $48.00.",
                "Infinitely many solutions — small candles are $4 and large candles are $7.",
                "1 solution — small candles cost $6.00 and large candles cost $4.00."
            ],
            "answer": "0 solutions (0 = -4, False) — the pricing is inconsistent because doubling the first order should cost $52.00, not $48.00.",
            "explanation": "Multiplying 3s + 2l = 26 by -2 gives -6s - 4l = -52. Adding to 6s + 4l = 48 leaves 0 = -4 (no solution / inconsistent prices)."
        },
        {
            "id": "s_followup",
            "title": "🌟 Reinforcement Follow-Up Challenge",
            "prompt": r"For what value of $k$ will the system $\begin{cases} 4x - 6y = 10 \\ -6x + 9y = k \end{cases}$ have **infinitely many solutions** (instead of 0 solutions)?",
            "options": [
                "k = -15 (multiplying Equation 1 by -1.5 gives -6x + 9y = -15)",
                "k = 15 (keeping the constant positive)",
                "k = -10 (matching the original constant)"
            ],
            "answer": "k = -15 (multiplying Equation 1 by -1.5 gives -6x + 9y = -15)",
            "explanation": "Notice -6x = -1.5(4x) and +9y = -1.5(-6y). For the lines to be identical (infinitely many solutions), k must equal -1.5(10) = -15; any other k gives 0 solutions!"
        }
    ]

    for sp in sys_problems:
        with st.container(border=True):
            st.markdown(f"**{sp['title']}:** {sp['prompt']}")
            user_pick = st.radio(
                f"Select answer for {sp['title']}:",
                sp["options"],
                index=None,
                key=f"radio_{sp['id']}",
                label_visibility="collapsed"
            )
            if user_pick is not None:
                if user_pick == sp["answer"]:
                    st.success(f"✅ **Correct!** {sp['explanation']}")
                else:
                    st.error(f"❌ **Not quite.** {sp['explanation']}")
