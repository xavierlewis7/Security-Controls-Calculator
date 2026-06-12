import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Security Controls Calculator", page_icon="🔒", layout="wide")

st.title(" Security Controls Cost Calculator")
st.caption("A GRC tool for assessing security control costs, risk exposure, and ROI")

# ── Sidebar navigation ──────────────────────────────────────────────────────
page = st.sidebar.radio("Navigate", ["📋 Controls", "⚠️ Risk Assessment", "📊 Cost-Benefit"])

# ── Session state defaults ───────────────────────────────────────────────────
if "controls" not in st.session_state:
    st.session_state.controls = pd.DataFrame([
        {"Control": "Next-gen firewall",    "Category": "Network",     "Annual Cost (£)": 2400,  "Priority": "High",     "Status": "Active"},
        {"Control": "MFA platform",         "Category": "Identity",    "Annual Cost (£)": 9600,  "Priority": "Critical", "Status": "Active"},
        {"Control": "Endpoint detection",   "Category": "Endpoint",    "Annual Cost (£)": 10800, "Priority": "High",     "Status": "In progress"},
        {"Control": "Annual pen test",      "Category": "Compliance",  "Annual Cost (£)": 8000,  "Priority": "Medium",   "Status": "Planned"},
        {"Control": "SIEM (cloud)",         "Category": "Cloud",       "Annual Cost (£)": 14400, "Priority": "High",     "Status": "In progress"},
    ])


# PAGE 1 — CONTROLS

if page == "📋 Controls":
    st.header("Security Controls")
    st.write("Add and manage your security controls. Edit directly in the table below.")

    # ── Summary metrics ──────────────────────────────────────────────────────
    df = st.session_state.controls
    total = df["Annual Cost (£)"].sum()
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total annual cost", f"£{total:,.0f}")
    col2.metric("Monthly spend",     f"£{total/12:,.0f}")
    col3.metric("Controls tracked",  len(df))
    col4.metric("Active controls",   len(df[df["Status"] == "Active"]))

    st.divider()

    # ── Editable table ───────────────────────────────────────────────────────
    edited = st.data_editor(
        df,
        num_rows="dynamic",
        use_container_width=True,
        column_config={
            "Control":         st.column_config.TextColumn("Control name", width="large"),
            "Category":        st.column_config.SelectboxColumn("Category", options=["Network","Identity","Endpoint","Data","Cloud","Compliance","Other"]),
            "Annual Cost (£)": st.column_config.NumberColumn("Annual cost (£)", min_value=0, format="£%d"),
            "Priority":        st.column_config.SelectboxColumn("Priority", options=["Critical","High","Medium","Low"]),
            "Status":          st.column_config.SelectboxColumn("Status", options=["Active","In progress","Planned"]),
        },
        key="controls_editor"
    )
    st.session_state.controls = edited

    st.divider()

    # ── Spend by category chart ──────────────────────────────────────────────
    st.subheader("Spend by category")
    by_cat = edited.groupby("Category")["Annual Cost (£)"].sum().reset_index()
    by_cat = by_cat.sort_values("Annual Cost (£)", ascending=False)
    fig = px.bar(
        by_cat, x="Category", y="Annual Cost (£)",
        color="Category",
        text_auto=True,
        labels={"Annual Cost (£)": "Annual cost (£)"},
    )
    fig.update_traces(texttemplate="£%{y:,.0f}", textposition="outside")
    fig.update_layout(showlegend=False, plot_bgcolor="white", yaxis_tickprefix="£", yaxis_tickformat=",")
    st.plotly_chart(fig, use_container_width=True)

    # ── Export ───────────────────────────────────────────────────────────────
    csv = edited.to_csv(index=False).encode()
    st.download_button("⬇ Download controls as CSV", csv, "security_controls.csv", "text/csv")



# PAGE 2 — RISK ASSESSMENT
elif page == "⚠️ Risk Assessment":
    st.header("Risk Assessment")
    st.write("Enter your organisation's risk profile to calculate exposure and annual loss expectancy.")

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Risk inputs")
        breach_cost   = st.number_input("Estimated breach cost (£)",       value=2_100_000, step=100_000, format="%d")
        breach_prob   = st.slider("Annual breach probability (%)",         min_value=1, max_value=100, value=23)
        records       = st.number_input("Customer records at risk",         value=50_000, step=1000, format="%d")
        downtime_hrs  = st.number_input("Max tolerable downtime (hours)",   value=4, step=1)
        revenue_hr    = st.number_input("Revenue per hour (£)",             value=12_000, step=1000, format="%d")

    # ── Calculations ─────────────────────────────────────────────────────────
    ale             = breach_cost * (breach_prob / 100)
    downtime_loss   = downtime_hrs * revenue_hr
    total_exposure  = ale + downtime_loss
    cost_per_record = breach_cost / records if records else 0

    with col2:
        st.subheader("Risk metrics")
        st.metric("Annual loss expectancy (ALE)", f"£{ale:,.0f}",
                  help="Breach cost × annual probability. The expected yearly cost of a breach.")
        st.metric("Downtime exposure",            f"£{downtime_loss:,.0f}",
                  help="Revenue lost if systems are down for the tolerated duration.")
        st.metric("Total risk exposure",          f"£{total_exposure:,.0f}")
        st.metric("Cost per record breached",     f"£{cost_per_record:,.0f}")

    st.divider()

    # ── Risk heatmap ─────────────────────────────────────────────────────────
    st.subheader("Control risk heatmap")
    st.caption("Likelihood and impact scored 1–5 based on control priority.")

    SCORES = {"Critical": 5, "High": 4, "Medium": 3, "Low": 2}
    df = st.session_state.controls.copy()
    df["Likelihood"] = df["Priority"].map(SCORES)
    df["Impact"]     = df["Priority"].map(SCORES)
    df["Risk score"] = df["Likelihood"] * df["Impact"]

    fig2 = px.scatter(
        df, x="Likelihood", y="Impact", size="Risk score",
        color="Risk score", color_continuous_scale=["#3B6D11","#BA7517","#A32D2D"],
        hover_name="Control", hover_data={"Risk score": True, "Category": True},
        range_x=[0, 6], range_y=[0, 6],
        labels={"Likelihood": "Likelihood (1–5)", "Impact": "Impact (1–5)"},
    )
    fig2.update_layout(plot_bgcolor="#f9f9f9")
    st.plotly_chart(fig2, use_container_width=True)

    st.subheader("Risk register")
    df["Residual risk"] = (df["Risk score"] * 0.4).round(0).astype(int)
    df["Risk reduction"] = ((1 - df["Residual risk"] / df["Risk score"]) * 100).round(0).astype(int).astype(str) + "%"
    st.dataframe(
        df[["Control", "Category", "Priority", "Likelihood", "Impact", "Risk score", "Residual risk", "Risk reduction"]],
        use_container_width=True, hide_index=True
    )


# PAGE 3 — COST-BENEFIT

elif page == "📊 Cost-Benefit":
    st.header("Cost-Benefit Analysis")
    st.write("3-year view of investment cost versus expected security benefits.")

    df          = st.session_state.controls
    total_ann   = df["Annual Cost (£)"].sum()
    impl_cost   = total_ann * 0.15

    col1, col2 = st.columns(2)
    with col1:
        breach_cost = st.number_input("Estimated breach cost (£)", value=2_100_000, step=100_000, format="%d")
        breach_prob = st.slider("Annual breach probability (%)", 1, 100, 23)
    with col2:
        risk_reduction = st.slider("Expected risk reduction from controls (%)", 10, 90, 65)

    # ── Benefit components ────────────────────────────────────────────────────
    ale              = breach_cost * (breach_prob / 100)
    risk_saving      = ale * (risk_reduction / 100)
    compliance_save  = total_ann * 0.20
    productivity     = total_ann * 0.10
    insurance_save   = total_ann * 0.08
    total_ann_benefit = risk_saving + compliance_save + productivity + insurance_save

    payback_months = ((impl_cost + total_ann) / total_ann_benefit * 12) if total_ann_benefit else 0
    roi_3yr = ((total_ann_benefit * 3 - (impl_cost + total_ann * 3)) / (impl_cost + total_ann * 3) * 100) if total_ann else 0

    st.divider()
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Annual benefit",    f"£{total_ann_benefit:,.0f}")
    col2.metric("3-year net benefit", f"£{(total_ann_benefit*3 - impl_cost - total_ann*3):,.0f}")
    col3.metric("3-year ROI",        f"{roi_3yr:.0f}%")
    col4.metric("Payback period",    f"{payback_months:.0f} months")

    st.divider()

    # ── Cumulative chart ──────────────────────────────────────────────────────
    st.subheader("Cumulative cost vs benefit (3 years)")
    years = ["Year 1", "Year 2", "Year 3"]
    cum_cost    = [impl_cost + total_ann, impl_cost + total_ann*2, impl_cost + total_ann*3]
    cum_benefit = [total_ann_benefit, total_ann_benefit*2, total_ann_benefit*3]

    chart_df = pd.DataFrame({
        "Year":             years * 2,
        "Amount (£)":       cum_cost + cum_benefit,
        "Series":           ["Cumulative cost"]*3 + ["Cumulative benefit"]*3,
    })
    fig3 = px.line(
        chart_df, x="Year", y="Amount (£)", color="Series",
        markers=True,
        color_discrete_map={"Cumulative cost": "#E24B4A", "Cumulative benefit": "#1D9E75"},
    )
    fig3.update_layout(plot_bgcolor="white", yaxis_tickprefix="£", yaxis_tickformat=",")
    st.plotly_chart(fig3, use_container_width=True)

    # ── Benefit breakdown ─────────────────────────────────────────────────────
    st.subheader("Annual benefit breakdown")
    ben_df = pd.DataFrame({
        "Benefit":    ["Risk reduction savings", "Compliance savings", "Productivity gains", "Insurance reduction"],
        "Amount (£)": [risk_saving, compliance_save, productivity, insurance_save],
    })
    fig4 = px.bar(
        ben_df, x="Amount (£)", y="Benefit", orientation="h",
        color="Benefit",
        color_discrete_sequence=["#1D9E75","#185FA5","#534AB7","#BA7517"],
        text_auto=True,
    )
    fig4.update_traces(texttemplate="£%{x:,.0f}", textposition="outside")
    fig4.update_layout(showlegend=False, plot_bgcolor="white", xaxis_tickprefix="£", xaxis_tickformat=",")
    st.plotly_chart(fig4, use_container_width=True)

    # ── Executive summary ─────────────────────────────────────────────────────
    st.divider()
    st.subheader("Executive summary")
    st.info(f"""
    This organisation is investing **£{total_ann:,.0f}** annually across **{len(df)} security controls**,
    with an estimated one-time implementation cost of **£{impl_cost:,.0f}**.

    Based on a **{breach_prob}%** annual breach probability and a **£{breach_cost:,.0f}** potential breach cost,
    the programme is expected to reduce risk exposure by **{risk_reduction}%**, generating an estimated
    **£{total_ann_benefit:,.0f}** in annual benefits.

    The investment achieves payback within **{payback_months:.0f} months** and delivers
    a **{roi_3yr:.0f}% three-year ROI**.
    """)
