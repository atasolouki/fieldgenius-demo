import streamlit as st
import plotly.graph_objects as go
from plugins import installation_plugin, healthcare_plugin
from core_solver import solve

st.set_page_config(page_title="FieldGenius", layout="wide", page_icon="🚚")
st.title("🚚 FieldGenius — Pluggable Planning Platform")
st.caption("Same core solver. Different industries. Just swap the plugin + constraint modules.")

# ── Sidebar ───────────────────────────────────────────────────────────────────
st.sidebar.header("Configuration")
use_case = st.sidebar.selectbox("Industry", ["Installation Services", "Healthcare Visits"])
n_jobs = st.sidebar.slider("Number of Jobs", 4, 20, 8)
n_vehicles = st.sidebar.slider("Number of Vehicles", 2, 5, 3)

# ── Build problem ─────────────────────────────────────────────────────────────
if use_case == "Installation Services":
    problem, constraints = installation_plugin(n_jobs, n_vehicles)
else:
    problem, constraints = healthcare_plugin(n_jobs, n_vehicles)

st.sidebar.markdown("---")
st.sidebar.markdown("**Active Constraint Modules**")
for c in constraints:
    icon = "🆕" if c.name in ("SkillsConstraint", "PriorityConstraint") else "✅"
    st.sidebar.markdown(f"{icon} `{c.name}`")
if use_case == "Healthcare Visits":
    st.sidebar.info("🆕 = new modules added for this industry. Core solver unchanged.")

# ── Solve ─────────────────────────────────────────────────────────────────────
if st.button("▶  Run Solver", type="primary", use_container_width=True):
    with st.spinner("Solving..."):
        solution = solve(problem, constraints)

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Distance", f"{solution['total_dist']:,}")
    col2.metric("Routes", len(solution["routes"]))
    col3.metric("Dropped Jobs", len(solution["dropped"]))
    col4.metric("Solve Time", f"{solution['solve_ms']:.0f} ms")

    if solution["dropped"]:
        st.warning(f"Not served: {', '.join(solution['dropped'])}")

    # ── Plot ──────────────────────────────────────────────────────────────────
    fig = go.Figure()
    colors = ["crimson", "green", "royalblue", "orange", "purple"]
    locs = [(problem.depot[0], problem.depot[1])] + [(j.x, j.y) for j in problem.jobs]

    # Depot
    fig.add_trace(go.Scatter(x=[problem.depot[0]], y=[problem.depot[1]],
        mode="markers+text", marker=dict(size=18, color="black", symbol="square"),
        text=["Depot"], textposition="top center", name="Depot"))

    # Jobs
    for i, job in enumerate(problem.jobs):
        label = f"{job.id}"
        if job.required_skill:
            label += f"<br>skill: {job.required_skill}"
        if job.time_window:
            label += f"<br>TW: {job.time_window[0]}-{job.time_window[1]}"
        if job.priority > 0:
            label += f"<br>priority: {job.priority}"
        fig.add_trace(go.Scatter(x=[job.x], y=[job.y], mode="markers",
            marker=dict(size=11, color="steelblue"),
            hovertext=label, hoverinfo="text",
            name=job.id, showlegend=False))

    # Routes
    for i, route in enumerate(solution["routes"]):
        xs = [locs[n][0] for n in route["path"]]
        ys = [locs[n][1] for n in route["path"]]
        fig.add_trace(go.Scatter(x=xs, y=ys, mode="lines+markers",
            line=dict(color=colors[i % len(colors)], width=2.5),
            marker=dict(size=5),
            name=route["vehicle"]))

    fig.update_layout(height=480, title=f"{use_case} — Optimised Routes",
                      xaxis_title="X", yaxis_title="Y")
    st.plotly_chart(fig, use_container_width=True)

    # ── Architecture table ────────────────────────────────────────────────────
    with st.expander("💡 Architecture — what changed for this industry?"):
        if use_case == "Installation Services":
            st.markdown("""
| Layer | Component | Status |
|---|---|---|
| Plugin (L1) | `installation_plugin()` | industry-specific |
| Constraint modules (L3) | `CapacityConstraint`, `TimeWindowConstraint` | standard |
| Core solver (L4) | `solve()` | **unchanged** |
""")
        else:
            st.markdown("""
| Layer | Component | Status |
|---|---|---|
| Plugin (L1) | `healthcare_plugin()` | industry-specific |
| Constraint modules (L3) | `CapacityConstraint`, `TimeWindowConstraint` | standard |
| Constraint modules (L3) | `SkillsConstraint`, `PriorityConstraint` | 🆕 **new, added for healthcare** |
| Core solver (L4) | `solve()` | **unchanged** |
""")
            st.success("Two new constraint modules were added. `core_solver.py` was never touched.")
else:
    st.info("👆 Select an industry in the sidebar and click Run Solver.")
