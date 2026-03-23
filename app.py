import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="O/I Agent Telephony Cost Simulator",
    page_icon="📞",
    layout="wide",
)

# ── Constants ─────────────────────────────────────────────────────────────────
LLM_COST_PER_MIN = 0.06275  # Fixed across all providers

PROVIDERS = {
    "Retell": {
        "number_per_month": 2.00,
        "branding_per_call": 0.10,
        "color": "#378ADD",
    },
    "Twilio": {
        "number_per_month": 1.15,
        "branding_per_call": 0.12,
        "color": "#E84135",
    },
    "First Orion": {
        "number_per_month": 1.15,
        "branding_per_call": 0.06,
        "color": "#1D9E75",
    },
}

# ── Helper functions ──────────────────────────────────────────────────────────
def avg_duration_for_attempts(attempt_num: int, answered_pct: float,
                               full_duration: float, short_duration: float) -> float:
    """Return avg minutes for an attempt beyond the first."""
    return (answered_pct * full_duration) + ((1 - answered_pct) * short_duration)

def compute_scenario(patients_per_day: int, months: int, attempts: int,
                     full_dur_min: float, short_dur_min: float,
                     answered_pct: float) -> dict:
    """Compute total calls, minutes, and per-provider costs for a scenario."""
    total_patients = patients_per_day * months * 30

    # Call and minute totals
    if attempts == 1:
        total_calls   = total_patients * 1
        total_minutes = total_patients * full_dur_min
    else:
        avg_followup  = avg_duration_for_attempts(2, answered_pct, full_dur_min, short_dur_min)
        total_calls   = total_patients * attempts
        total_minutes = total_patients * (full_dur_min + (attempts - 1) * avg_followup)

    results = {}
    for name, p in PROVIDERS.items():
        number_cost   = p["number_per_month"] * months
        branding_cost = p["branding_per_call"] * total_calls
        llm_cost      = total_minutes * LLM_COST_PER_MIN
        total         = number_cost + branding_cost + llm_cost
        results[name] = {
            "number_cost":   round(number_cost,   2),
            "branding_cost": round(branding_cost, 2),
            "llm_cost":      round(llm_cost,      2),
            "total":         round(total,          2),
        }

    return {
        "total_calls":   int(total_calls),
        "total_minutes": round(total_minutes, 2),
        "total_patients": int(total_patients),
        "results":        results,
    }

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.title("⚙️ Simulation parameters")

    patients_per_day = st.slider("Patients per day", 1, 100, 10)
    months           = st.slider("Simulation timeframe (months)", 1, 24, 6)
    full_dur         = st.slider("Answered call duration (min)", 1.0, 15.0, 5.18, step=0.01,
                                 format="%.2f min")
    short_dur        = st.slider("Unanswered call duration (min)", 0.1, 2.0, 0.5, step=0.1,
                                 format="%.1f min")
    answered_pct     = st.slider("% of follow-up calls answered", 0, 100, 25, step=5,
                                 format="%d%%") / 100

    st.divider()
    st.caption("Provider rates")
    rate_df = pd.DataFrame([
        {"Provider": k, "Number/mo": f"${v['number_per_month']:.2f}",
         "Branding/call": f"${v['branding_per_call']:.2f}"}
        for k, v in PROVIDERS.items()
    ])
    st.dataframe(rate_df, hide_index=True, use_container_width=True)
    st.caption(f"LLM cost: ${LLM_COST_PER_MIN}/min (fixed, all providers)")

# ── Compute all three scenarios ───────────────────────────────────────────────
scenarios = {
    "Best case (1 attempt)":    compute_scenario(patients_per_day, months, 1,  full_dur, short_dur, answered_pct),
    "Average case (6 attempts)": compute_scenario(patients_per_day, months, 6,  full_dur, short_dur, answered_pct),
    "Worst case (12 attempts)":  compute_scenario(patients_per_day, months, 12, full_dur, short_dur, answered_pct),
}

# ── Header ────────────────────────────────────────────────────────────────────
st.title("📞 O/I Agent Telephony Cost Simulator")
st.caption("Compares Retell, Twilio, and First Orion across best, average, and worst-case retrigger scenarios.")

# ── Top-level usage metrics ───────────────────────────────────────────────────
base = scenarios["Best case (1 attempt)"]
avg  = scenarios["Average case (6 attempts)"]
wst  = scenarios["Worst case (12 attempts)"]

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total patients (6 mo)", f"{base['total_patients']:,}")
c2.metric("Calls — best",    f"{base['total_calls']:,}")
c3.metric("Calls — average", f"{avg['total_calls']:,}")
c4.metric("Calls — worst",   f"{wst['total_calls']:,}")

st.divider()

# ── Per-scenario cost cards ───────────────────────────────────────────────────
for scenario_name, data in scenarios.items():
    st.subheader(scenario_name)
    st.caption(f"{data['total_calls']:,} total calls · {data['total_minutes']:,.1f} total minutes")

    cheapest_provider = min(data["results"], key=lambda k: data["results"][k]["total"])
    cols = st.columns(3)

    for col, (pname, costs) in zip(cols, data["results"].items()):
        with col:
            is_best = pname == cheapest_provider
            with st.container(border=True):
                if is_best:
                    st.success("✓ Lowest cost")
                st.markdown(f"**{pname}**")
                st.metric("6-month total", f"${costs['total']:,.2f}",
                          delta=f"${costs['total'] / months:,.2f}/mo avg",
                          delta_color="off")
                with st.expander("Breakdown"):
                    st.markdown(f"- Phone number: **${costs['number_cost']:,.2f}**")
                    st.markdown(f"- Branding: **${costs['branding_cost']:,.2f}**")
                    st.markdown(f"- LLM: **${costs['llm_cost']:,.2f}**")

    # Savings row
    retell_total = data["results"]["Retell"]["total"]
    fo_total     = data["results"]["First Orion"]["total"]
    tw_total     = data["results"]["Twilio"]["total"]
    st.info(
        f"First Orion saves **${retell_total - fo_total:,.2f}** vs. Retell "
        f"and **${tw_total - fo_total:,.2f}** vs. Twilio in this scenario."
    )
    st.divider()

# ── Summary comparison table ──────────────────────────────────────────────────
st.subheader("Summary across all scenarios")

summary_rows = []
for sname, data in scenarios.items():
    row = {"Scenario": sname}
    for pname, costs in data["results"].items():
        row[pname] = f"${costs['total']:,.2f}"
    fo    = data["results"]["First Orion"]["total"]
    ret   = data["results"]["Retell"]["total"]
    twil  = data["results"]["Twilio"]["total"]
    row["FO saves vs. Retell"] = f"${ret - fo:,.2f}"
    row["FO saves vs. Twilio"] = f"${twil - fo:,.2f}"
    summary_rows.append(row)

st.dataframe(pd.DataFrame(summary_rows), hide_index=True, use_container_width=True)

# ── Grouped bar chart ─────────────────────────────────────────────────────────
st.subheader("Cost comparison by scenario")

scenario_labels = ["Best (1 attempt)", "Average (6 attempts)", "Worst (12 attempts)"]
fig = go.Figure()

for pname, pdata in PROVIDERS.items():
    totals = [s["results"][pname]["total"] for s in scenarios.values()]
    fig.add_trace(go.Bar(
        name=pname,
        x=scenario_labels,
        y=totals,
        marker_color=pdata["color"],
        text=[f"${t:,.0f}" for t in totals],
        textposition="outside",
    ))

fig.update_layout(
    barmode="group",
    margin=dict(l=0, r=0, t=30, b=0),
    yaxis=dict(tickprefix="$", tickformat=",.0f",
               title="6-month total cost"),
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
    plot_bgcolor="rgba(0,0,0,0)",
    paper_bgcolor="rgba(0,0,0,0)",
)
fig.update_xaxes(showgrid=False)
fig.update_yaxes(showgrid=True, gridcolor="rgba(128,128,128,0.15)")
st.plotly_chart(fig, use_container_width=True)

# ── Cost breakdown stacked bar (First Orion deep-dive) ────────────────────────
st.subheader("First Orion — cost breakdown by component")

components  = ["Phone number", "Branding", "LLM"]
scen_labels = list(scenarios.keys())
comp_colors = ["#B5D4F4", "#378ADD", "#0C447C"]

fig2 = go.Figure()
for comp, color in zip(["number_cost", "branding_cost", "llm_cost"], comp_colors):
    values = [s["results"]["First Orion"][comp] for s in scenarios.values()]
    fig2.add_trace(go.Bar(
        name=comp.replace("_cost", "").replace("_", " ").capitalize(),
        x=scen_labels,
        y=values,
        marker_color=color,
    ))

fig2.update_layout(
    barmode="stack",
    margin=dict(l=0, r=0, t=20, b=0),
    yaxis=dict(tickprefix="$", tickformat=",.0f"),
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
    plot_bgcolor="rgba(0,0,0,0)",
    paper_bgcolor="rgba(0,0,0,0)",
)
fig2.update_xaxes(showgrid=False)
fig2.update_yaxes(showgrid=True, gridcolor="rgba(128,128,128,0.15)")
st.plotly_chart(fig2, use_container_width=True)

st.caption(
    "LLM cost ($0.06275/min) is identical across all providers and is the dominant cost driver "
    "in average and worst-case scenarios. Branding cost is the primary differentiator between providers."
)
