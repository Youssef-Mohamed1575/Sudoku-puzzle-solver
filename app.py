import csv
import copy
import io
import time
import streamlit as st
import backtracking
import genetic
import memetic
from backtracking import get_box_dimensions

st.set_page_config(page_title="Sudoku Solver", page_icon="🧩", layout="wide")

st.markdown(
    """
    <style>
        .stApp {
            background-color: #F0F0FD;
            color: #060606;
        }
        [data-testid="stSidebar"] {
            background-color: #016030;
        }
        [data-testid="stSidebar"] label,
        [data-testid="stSidebar"] h1,
        [data-testid="stSidebar"] h2,
        [data-testid="stSidebar"] h3,
        [data-testid="stSidebar"] p,
        [data-testid="stSidebar"] span:not([data-baseweb="tag"] span) {
            color: #F0F0FD;
        }

        /* Sidebar selectbox & dropdown menu */
        [data-testid="stSidebar"] [data-baseweb="select"] > div {
            background-color: #014824 !important;
            border: 1px solid rgba(240, 240, 253, 0.35) !important;
            border-radius: 6px !important;
        }
        [data-testid="stSidebar"] [data-baseweb="select"] span,
        [data-testid="stSidebar"] [data-baseweb="select"] svg {
            color: #F0F0FD !important;
        }
        [data-testid="stSidebar"] .stButton > button:not([kind="primary"]) {
            background-color: #014824 !important;
            color: #F0F0FD !important;
            border: 1px solid rgba(240, 240, 253, 0.35) !important;
            font-weight: 600;
        }
        [data-testid="stSidebar"] .stButton > button:not([kind="primary"]):hover {
            background-color: #01361b !important;
            border-color: #F0F0FD !important;
            color: #F0F0FD !important;
        }
        [data-testid="stPopover"] [data-baseweb="menu"],
        [data-testid="stPopover"] li,
        [data-testid="menu"] li {
            background-color: #F0F0FD !important;
            color: #060606 !important;
        }

        /* Matrix number input fields */
        [data-testid="stNumberInput"] > div > div {
            background-color: #101820 !important;
            border: 1px solid #2b3a4a !important;
            border-radius: 6px !important;
        }
        [data-testid="stNumberInput"] input {
            background-color: transparent !important;
            color: #F0F0FD !important;
            font-weight: 600;
        }
        [data-testid="stNumberInput"] button {
            background-color: transparent !important;
            color: #c5cad6 !important;
            border: none !important;
        }

        /* Primary action button */
        .stButton > button[kind="primary"] {
            background-color: #016030;
            border-color: #016030;
            color: #F0F0FD;
            font-weight: 700;
        }
        .stButton > button[kind="primary"]:hover {
            background-color: #014824;
            border-color: #014824;
            color: #F0F0FD;
        }

        /* Top header bar */
        header[data-testid="stHeader"],
        .stAppHeader {
            background-color: #F0F0FD !important;
            border-bottom: 1px solid #c5cad6 !important;
        }
        header[data-testid="stHeader"] *,
        .stAppHeader * {
            color: #060606 !important;
        }

        /* Keep metrics & slider crisp during 1s auto-play reruns */
        [data-testid="stMetricLabel"] *,
        [data-testid="stMetricValue"] *,
        [data-testid="stSlider"] label *,
        [data-testid="stSlider"] [data-testid="stThumbValue"] {
            color: #060606 !important;
            opacity: 1 !important;
        }
        [data-testid="stSlider"] [data-baseweb="slider"] > div > div:nth-child(2) {
            background: transparent !important;
        }
        [data-testid="stSlider"] div[role="slider"] {
            background-color: #016030 !important;
            border-color: #016030 !important;
        }
        /* Sidebar file uploader dropzone & Upload button */
        [data-testid="stSidebar"] [data-testid="stFileUploader"] section {
            background-color: #F0F0FD !important;
            border-radius: 8px !important;
            padding: 10px !important;
        }
        
        [data-testid="stSidebar"] [data-testid="stFileUploader"] section > div,
        [data-testid="stSidebar"] [data-testid="stFileUploader"] small,
        [data-testid="stSidebar"] [data-testid="stFileUploader"] span {
            color: #060606 !important;
        }
        
        [data-testid="stSidebar"] [data-testid="stFileUploader"] button,
        [data-testid="stSidebar"] [data-testid="stFileUploader"] button * {
            background-color: #ffffff !important;
            color: #060606 !important;
            border-color: #c5cad6 !important;
            font-weight: 600 !important;
        }
        
        [data-testid="stSidebar"] [data-testid="stFileUploader"] button:hover,
        [data-testid="stSidebar"] [data-testid="stFileUploader"] button:hover * {
            background-color: #f4f5fa !important;
            color: #060606 !important;
            border-color: #060606 !important;
        }
        [data-testid="stSidebar"] [data-testid="stAlert"],
        [data-testid="stSidebar"] [data-testid="stAlert"] * {
        color: #060606 !important;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

PRESETS = {
    "9×9 (Classic)": [
        [5, 3, 0, 0, 7, 0, 0, 0, 0],
        [6, 0, 0, 1, 9, 5, 0, 0, 0],
        [0, 9, 8, 0, 0, 0, 0, 6, 0],
        [8, 0, 0, 0, 6, 0, 0, 0, 3],
        [4, 0, 0, 8, 0, 3, 0, 0, 1],
        [7, 0, 0, 0, 2, 0, 0, 0, 6],
        [0, 6, 0, 0, 0, 0, 2, 8, 0],
        [0, 0, 0, 4, 1, 9, 0, 0, 5],
        [0, 0, 0, 0, 8, 0, 0, 7, 9],
    ],
    "4×4 (Quick Demo)": [
        [0, 0, 3, 0],
        [0, 0, 0, 1],
        [0, 0, 4, 0],
        [0, 0, 1, 0],
    ],
    "6×6 (Medium)": [
        [0, 0, 0, 0, 5, 0],
        [0, 5, 0, 0, 0, 1],
        [0, 0, 4, 0, 0, 0],
        [0, 0, 0, 2, 0, 0],
        [3, 0, 0, 0, 4, 0],
        [0, 2, 0, 0, 0, 0],
    ],
    "9×9 (Hard — Lots of Backtracks)": [
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 3, 0, 8, 5],
        [0, 0, 1, 0, 2, 0, 0, 0, 0],
        [0, 0, 0, 5, 0, 7, 0, 0, 0],
        [0, 0, 4, 0, 0, 0, 1, 0, 0],
        [0, 9, 0, 0, 0, 0, 0, 0, 0],
        [5, 0, 0, 0, 0, 0, 0, 7, 3],
        [0, 0, 2, 0, 1, 0, 0, 0, 0],
        [0, 0, 0, 0, 4, 0, 0, 0, 9],
    ],
}

ALGORITHMS = {
    "Backtracking (MRV)": backtracking.solve_with_details,
    "Genetic Algorithm": genetic.solve_with_details,
    "Memetic Algorithm": memetic.solve_with_details,
}


def parse_csv_board(uploaded_file) -> list[list[int]]:
    raw_text = uploaded_file.getvalue().decode("utf-8-sig")
    reader = csv.reader(io.StringIO(raw_text))
    rows = [
        [cell.strip() for cell in row if cell.strip() != ""]
        for row in reader
        if any(cell.strip() != "" for cell in row)
    ]

    if not rows:
        raise ValueError("The CSV file is empty.")

    size = len(rows)
    if any(len(row) != size for row in rows):
        raise ValueError(f"Expected a square {size}×{size} grid.")

    get_box_dimensions(size)

    board: list[list[int]] = []
    for r, row in enumerate(rows):
        parsed_row: list[int] = []
        for c, val_str in enumerate(row):
            if val_str in {".", "?"}:
                val = 0
            else:
                try:
                    val = int(val_str)
                except ValueError as exc:
                    raise ValueError(
                        f"Invalid value '{val_str}' at row {r + 1}, col {c + 1}."
                    ) from exc
            if not (0 <= val <= size):
                raise ValueError(
                    f"Value {val} at row {r + 1}, col {c + 1} must be between 0 and {size}."
                )
            parsed_row.append(val)
        board.append(parsed_row)

    return board


def render_board_html(
    board: list[list[int]],
    initial_board: list[list[int]],
    highlight: tuple[int, int, str] | None = None,
) -> str:
    size = len(board)
    box_rows, box_cols = get_box_dimensions(size)
    cell_px = 46 if size <= 6 else 40

    html = [
        '<table style="border-collapse: collapse; margin: 10px 0; font-family: monospace;">'
    ]
    for r in range(size):
        html.append("<tr>")
        for c in range(size):
            val = board[r][c]
            is_given = initial_board[r][c] != 0

            top = "3px solid #060606" if r % box_rows == 0 else "1px solid #c5cad6"
            left = "3px solid #060606" if c % box_cols == 0 else "1px solid #c5cad6"
            bottom = "3px solid #060606" if r == size - 1 else "1px solid #c5cad6"
            right = "3px solid #060606" if c == size - 1 else "1px solid #c5cad6"

            bg = "#e4e6f4" if is_given else "#F0F0FD"
            color = "#060606" if is_given else "#016030"
            weight = "700" if is_given else "600"

            if highlight and (r, c) == (highlight[0], highlight[1]):
                action = highlight[2]
                if action == "place":
                    bg = "#016030"
                    color = "#F0F0FD"
                elif action == "backtrack":
                    bg = "#d9e8df"
                    color = "#060606"
                elif action == "dead_end":
                    bg = "#060606"
                    color = "#F0F0FD"

            display = str(val) if val != 0 else ""
            style = (
                f"width:{cell_px}px; height:{cell_px}px; text-align:center; "
                f"font-size:18px; font-weight:{weight}; color:{color}; background:{bg}; "
                f"border-top:{top}; border-left:{left}; border-bottom:{bottom}; border-right:{right};"
            )
            html.append(f'<td style="{style}">{display}</td>')
        html.append("</tr>")
    html.append("</table>")
    return "".join(html)


def build_bt_board_at_step(initial_board: list[list[int]], steps: list[dict], step_idx: int):
    board = copy.deepcopy(initial_board)
    highlight = None
    for event in steps[: step_idx + 1]:
        r, c, action, num = event["row"], event["col"], event["action"], event["num"]
        if action in ("place", "backtrack"):
            board[r][c] = num
        highlight = (r, c, action)
    return board, highlight


def build_ga_board_at_step(initial_board: list[list[int]], steps: list[dict], step_idx: int):
    board = copy.deepcopy(initial_board)
    current_event = steps[step_idx]
    for event in steps[: step_idx + 1]:
        if "board" in event:
            board = [row[:] for row in event["board"]]
    return board, current_event


def _reset_replay_state() -> None:
    st.session_state.is_playing = False
    st.session_state.pop("_pending_step", None)
    st.session_state.pop("replay_step", None)


def _sync_board_to_widget_state(board: list[list[int]], preset: str) -> None:
    size = len(board)
    for r in range(size):
        for c in range(size):
            st.session_state[f"cell_{preset}_{size}_{r}_{c}"] = int(board[r][c])


st.sidebar.header("Puzzle Setup")
preset_name = st.sidebar.selectbox("Choose size", list(PRESETS.keys()))
algorithm_name = st.sidebar.selectbox("Choose Algorithm", list(ALGORITHMS.keys()))
record_steps = st.sidebar.checkbox("Record steps for visual replay", value=True)
uploaded_csv = st.sidebar.file_uploader("Import puzzle (CSV)", type=["csv"])

st.session_state.setdefault("initial_board", copy.deepcopy(PRESETS[preset_name]))
st.session_state.setdefault("result", None)
st.session_state.setdefault("last_csv_token", None)

if uploaded_csv is not None:
    csv_token = (uploaded_csv.name, uploaded_csv.size, uploaded_csv.getvalue())
    if st.session_state.last_csv_token != csv_token:
        try:
            imported_board = parse_csv_board(uploaded_csv)
            st.session_state.initial_board = imported_board
            st.session_state.result = None
            st.session_state.last_csv_token = csv_token
            st.session_state.current_preset = preset_name
            st.session_state.current_algo = algorithm_name
            _reset_replay_state()
            _sync_board_to_widget_state(imported_board, preset_name)
            st.rerun()
        except ValueError as err:
            st.sidebar.error(f"CSV error: {err}")
else:
    st.session_state.last_csv_token = None

if (
    st.session_state.get("current_preset") != preset_name
    or st.session_state.get("current_algo") != algorithm_name
):
    preset_changed = st.session_state.get("current_preset") != preset_name
    st.session_state.current_preset = preset_name
    st.session_state.current_algo = algorithm_name
    if preset_changed:
        st.session_state.initial_board = copy.deepcopy(PRESETS[preset_name])
        st.session_state.last_csv_token = None
        _sync_board_to_widget_state(st.session_state.initial_board, preset_name)
    st.session_state.result = None
    _reset_replay_state()

if st.sidebar.button("Reset Board"):
    st.session_state.initial_board = copy.deepcopy(PRESETS[preset_name])
    st.session_state.result = None
    st.session_state.last_csv_token = None
    _reset_replay_state()
    _sync_board_to_widget_state(st.session_state.initial_board, preset_name)
    st.rerun()

st.title("Sudoku Solver")

col_left, col_right = st.columns([1.1, 1.2], gap="large")

with col_left:
    st.subheader("1. Edit Starting Board (0 = Empty)")
    size = len(st.session_state.initial_board)
    edited_board = []

    for r in range(size):
        cols = st.columns(size)
        row_vals = []
        for c in range(size):
            val = cols[c].number_input(
                f"r{r}c{c}",
                min_value=0,
                max_value=size,
                value=int(st.session_state.initial_board[r][c]),
                step=1,
                label_visibility="collapsed",
                key=f"cell_{preset_name}_{size}_{r}_{c}",
            )
            row_vals.append(int(val))
        edited_board.append(row_vals)

    if st.button("Solve Puzzle", type="primary", use_container_width=True):
        st.session_state.initial_board = copy.deepcopy(edited_board)
        work_board = copy.deepcopy(edited_board)
        solver_fn = ALGORITHMS[algorithm_name]
        _reset_replay_state()

        with st.spinner(f"Running {algorithm_name}..."):
            if algorithm_name == "Backtracking (MRV)":
                st.session_state.result = solver_fn(
                    work_board, show_steps=False, record_steps=record_steps
                )
            elif algorithm_name == "Genetic Algorithm":
                st.session_state.result = solver_fn(
                    work_board,
                    show_steps=False,
                    record_steps=record_steps,
                    population_size=120,
                    max_generations=800,
                )
            else:  # Memetic Algorithm
                st.session_state.result = solver_fn(
                    work_board,
                    show_steps=False,
                    record_steps=record_steps,
                    population_size=80,
                    max_generations=400,
                    local_search_iterations=10,
                    local_search_neighbors=8,
                )

with col_right:
    st.subheader("2. Solution & Search Replay")
    res = st.session_state.result

    if res is None:
        st.markdown(
            """
            <div style="
                background-color: #d9e8df;
                color: #060606;
                border-left: 5px solid #016030;
                padding: 12px 16px;
                border-radius: 6px;
                margin-bottom: 12px;
                font-size: 15px;
            ">
                Edit any cell on the left or click <strong>Solve Puzzle</strong> to run the solver.
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown(
            render_board_html(edited_board, edited_board),
            unsafe_allow_html=True,
        )
    else:
        metrics = res["metrics"]
        is_backtracking = algorithm_name == "Backtracking (MRV)"

        if is_backtracking:
            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Tries", metrics.get("tries", 0))
            m2.metric("Backtracks", metrics.get("backtracks", 0))
            m3.metric("Dead Ends", metrics.get("dead_ends", 0))
            m4.metric("Time (ms)", metrics.get("elapsed_ms", 0.0))
        else:
            cols_count = 5 if algorithm_name == "Memetic Algorithm" else 4
            m_cols = st.columns(cols_count)
            m_cols[0].metric("Generations", metrics.get("generations", 0))
            m_cols[1].metric("Evaluations", metrics.get("evaluations", 0))
            m_cols[2].metric("Conflicts", metrics.get("best_conflicts", 0))
            m_cols[3].metric("Time (ms)", metrics.get("elapsed_ms", 0.0))
            if algorithm_name == "Memetic Algorithm":
                m_cols[4].metric("LS Calls", metrics.get("local_search_calls", 0))

        if not res["solved"]:
            st.warning(
                "No valid solution found (or invalid starting board). Showing best board state reached."
            )
        else:
            st.success("Solved!")

        steps = res.get("steps") or []
        if record_steps and steps:
            max_idx = len(steps) - 1

            st.session_state.setdefault("is_playing", False)
            st.session_state.setdefault("replay_step", max_idx)

            if "_pending_step" in st.session_state:
                next_val = max(0, min(max_idx, st.session_state.pop("_pending_step")))
                st.session_state.replay_step = next_val
            else:
                st.session_state.replay_step = max(
                    0, min(max_idx, st.session_state.replay_step)
                )

            def _go_prev():
                st.session_state.is_playing = False
                st.session_state._pending_step = max(0, st.session_state.replay_step - 1)

            def _toggle_play():
                if not st.session_state.is_playing and st.session_state.replay_step >= max_idx:
                    st.session_state._pending_step = 0
                st.session_state.is_playing = not st.session_state.is_playing

            def _go_next():
                st.session_state.is_playing = False
                st.session_state._pending_step = min(max_idx, st.session_state.replay_step + 1)

            def _go_end():
                st.session_state.is_playing = False
                st.session_state._pending_step = max_idx

            b_prev, b_play, b_next, b_end = st.columns(4)
            with b_prev:
                st.button(
                    "⏮ Prev",
                    key="btn_replay_prev",
                    use_container_width=True,
                    on_click=_go_prev,
                )
            with b_play:
                st.button(
                    "⏸ Pause" if st.session_state.is_playing else "▶ Play (1s)",
                    key="btn_replay_play_pause",
                    use_container_width=True,
                    on_click=_toggle_play,
                )
            with b_next:
                st.button(
                    "Next ⏭",
                    key="btn_replay_next",
                    use_container_width=True,
                    on_click=_go_next,
                )
            with b_end:
                st.button(
                    "End ⏭|",
                    key="btn_replay_end",
                    use_container_width=True,
                    on_click=_go_end,
                )

            step_idx = st.slider(
                "Scrub through solver steps / generations",
                min_value=0,
                max_value=max_idx,
                key="replay_step",
            )

            if is_backtracking:
                current_event = steps[step_idx]
                action_labels = {
                    "place": f"🟢 **Place `{current_event['num']}`** at row `{current_event['row'] + 1}`, col `{current_event['col'] + 1}`",
                    "backtrack": f"🟡 **Backtrack** (clear row `{current_event['row'] + 1}`, col `{current_event['col'] + 1}`)",
                    "dead_end": f"🔴 **Dead end** (0 options at row `{current_event['row'] + 1}`, col `{current_event['col'] + 1}`)",
                }
                st.markdown(
                    f"**Event {step_idx + 1}/{len(steps)}:** {action_labels[current_event['action']]}"
                )
                replay_board, highlight = build_bt_board_at_step(
                    st.session_state.initial_board, steps, step_idx
                )
                st.markdown(
                    render_board_html(replay_board, st.session_state.initial_board, highlight),
                    unsafe_allow_html=True,
                )
            else:
                replay_board, current_event = build_ga_board_at_step(
                    st.session_state.initial_board, steps, step_idx
                )
                if current_event["action"] == "restart":
                    st.markdown(
                        f"**Event {step_idx + 1}/{len(steps)}:** 🔄 **Restart** at generation `{current_event['generation']}`"
                    )
                else:
                    st.markdown(
                        f"**Event {step_idx + 1}/{len(steps)}:** Generation `{current_event['generation']}` • "
                        f"Best Conflicts: `{current_event['best_conflicts']}` • "
                        f"Avg Conflicts: `{current_event['avg_conflicts']}`"
                    )
                st.markdown(
                    render_board_html(replay_board, st.session_state.initial_board),
                    unsafe_allow_html=True,
                )

            if st.session_state.is_playing:
                if step_idx < max_idx:
                    time.sleep(1)
                    st.session_state._pending_step = step_idx + 1
                    st.rerun()
                else:
                    st.session_state.is_playing = False
        elif res.get("board") is not None:
            st.markdown(
                render_board_html(res["board"], st.session_state.initial_board),
                unsafe_allow_html=True,
            )