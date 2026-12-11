import pandas as pd
import streamlit as st
from google.cloud import bigquery

PROJECT = "green-llm-observatory"
DATASET = f"{PROJECT}.observatory"

st.set_page_config(page_title="Green LLM Observatory", layout="wide")


@st.cache_data(ttl=3600)
def load_metrics():
    client = bigquery.Client(project=PROJECT)
    sql = f"SELECT * FROM `{DATASET}.run_metrics` ORDER BY run_started"
    return client.query(sql).to_dataframe()


@st.cache_data(ttl=86400)
def load_grid():
    client = bigquery.Client(project=PROJECT)
    sql = f"SELECT * FROM `{DATASET}.grid_intensity` ORDER BY grid_g_per_kwh"
    return client.query(sql).to_dataframe()


metrics = load_metrics()
grid = load_grid()

st.title("Green LLM Observatory")
st.caption(
    "Daily tests of three language models: how reliable they are, how many "
    "usable answers they give, and a relative energy and carbon footprint. "
    "Read the limits at the bottom before quoting any number."
)

models = sorted(metrics["model"].unique())
chosen = st.sidebar.multiselect("Models", models, default=models)
scheduled_only = st.sidebar.checkbox("Only the daily 09:00 UTC runs", value=True)
grid["label"] = grid["location"] + " (" + grid["grid_g_per_kwh"].astype(int).astype(str) + " g/kWh)"
default_idx = int(grid.index[grid["region"] == "europe-west1"][0])
label = st.sidebar.selectbox("Grid scenario", grid["label"].tolist(), index=default_idx)
g_per_kwh = float(grid.loc[grid["label"] == label, "grid_g_per_kwh"].iloc[0])

df = metrics[metrics["model"].isin(chosen)].copy()
if scheduled_only:
    df = df[df["run_hour_utc"] == 9]
if df.empty:
    st.warning("No runs match the current filters.")
    st.stop()

df["first_try_pct"] = 100 * df["first_try_ok"] / df["calls"]
df["final_ok_pct"] = 100 * df["answered"] / df["calls"]
df["usable_per_100"] = 100 * df["usable_answers"] / df["calls"]

st.markdown(f"**{df['run_id'].nunique()} runs** from {df['run_started'].min():%Y-%m-%d} "
            f"to {df['run_started'].max():%Y-%m-%d}, 33 short prompts per model per run.")


def trend(col, title, note):
    st.subheader(title)
    st.caption(note)
    st.line_chart(df.pivot_table(index="run_started", columns="model", values=col))


left, right = st.columns(2)
with left:
    trend("first_try_pct", "Success on the first try (%)",
          "A call counts only if the first attempt worked. Independent of our retry policy.")
with right:
    trend("usable_per_100", "Usable answers per 100 calls",
          "An answer is usable if it is correct AND follows the requested format exactly.")

agg = df.groupby("model").agg(
    runs=("run_id", "nunique"),
    calls=("calls", "sum"),
    answered=("answered", "sum"),
    first_try=("first_try_ok", "sum"),
    usable=("usable_answers", "sum"),
    format_failures=("format_failures", "sum"),
    answered_tokens=("answered_tokens", "sum"),
    thought_tokens=("thought_tokens", "sum"),
    wh_low_sum=("index_wh_low", "sum"),
    wh_central_sum=("index_wh_central", "sum"),
    wh_high_sum=("index_wh_high", "sum"),
)

table = pd.DataFrame(index=agg.index)
table["runs"] = agg["runs"]
table["first-try success %"] = 100 * agg["first_try"] / agg["calls"]
table["final success %"] = 100 * agg["answered"] / agg["calls"]
table["usable per 100 calls"] = 100 * agg["usable"] / agg["calls"]
table["format failures % of answers"] = 100 * agg["format_failures"] / agg["answered"]
table["tokens per usable answer"] = agg["answered_tokens"] / agg["usable"]
table["reported thinking share %"] = 100 * agg["thought_tokens"] / agg["answered_tokens"]
st.subheader("Summary over the selected runs")
st.dataframe(table.round(1), use_container_width=True)

st.subheader("Relative energy and carbon per 1,000 usable answers")
st.caption(f"Grid scenario: {label}. Values are an index (see limits), shown as low / central / high.")
foot = pd.DataFrame(index=agg.index)
for k in ("low", "central", "high"):
    foot[f"index Wh ({k})"] = 1000 * agg[f"wh_{k}_sum"] / agg["usable"]
for k in ("low", "central", "high"):
    foot[f"index g CO2e ({k})"] = foot[f"index Wh ({k})"] / 1000 * g_per_kwh
st.dataframe(foot.round(3), use_container_width=True)
cheapest = foot["index Wh (central)"].min()
st.caption("Relative to the cheapest model shown: " + ", ".join(
    f"{m}: {v / cheapest:.1f}x" for m, v in foot["index Wh (central)"].items()))

with st.expander("Limits: read before quoting any number", expanded=True):
    st.markdown(
        "- **The energy index is not real energy.** It applies one set of energy-per-token "
        "values, measured on a 1-billion-parameter open model on a laptop CPU, to every model. "
        "It compares token work. A larger model is likely to cost more per token.\n"
        "- **Token counts for the Gemini models report no thinking tokens.** A zero means "
        "not reported, not proven absent.\n"
        "- **Carbon uses 2025 annual grid averages** published by Google Cloud. We do not know "
        "where the API models are served, so the grid is a scenario.\n"
        "- **Only 33 short prompts, one run a day.** Correctness is saturated, so differences "
        "come mostly from format-following, reliability, token use and speed.\n"
        "- **Availability** reflects a free-tier key and one 09:00 UTC window per day. "
        "Time-of-day effects are not yet known.\n"
        "- Method notes: see the project repository, docs/energy_method.md."
    )