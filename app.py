
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

# -------------------------------
# PAGE CONFIGURATION
# -------------------------------
st.set_page_config(
    page_title="Bluestock Mutual Fund Dashboard",
    page_icon="📊",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data" / "processed"

# -------------------------------
# LOAD DATA
# -------------------------------
@st.cache_data
def load_data(filename):
    path = DATA_DIR / filename
    if not path.exists():
        return pd.DataFrame()
    return pd.read_csv(path)

aum = load_data("aum_by_fund_house.csv")
fund = load_data("scheme_performance.csv")
investor = load_data("investor_transactions.csv")
sip = load_data("monthly_sip_inflows.csv")
folios = load_data("industry_folio_count.csv")
category = load_data("category_inflows.csv")
benchmark = load_data("benchmark_indices.csv")

# -------------------------------
# SIDEBAR NAVIGATION
# -------------------------------
st.sidebar.title("📊 BLUESTOCK")
st.sidebar.caption("Mutual Fund Analytics")

page = st.sidebar.radio(
    "Select Dashboard",
    [
        "Industry Overview",
        "Fund Performance",
        "Investor Analytics",
        "SIP & Market Trends"
    ]
)

st.sidebar.divider()
st.sidebar.caption("Bluestock Mutual Fund Capstone")

# -------------------------------
# HELPER
# -------------------------------
def metric(label, value):
    st.metric(label, value)

# -------------------------------
# PAGE 1 INDUSTRY OVERVIEW
# -------------------------------
if page == "Industry Overview":

    st.title("🏢 Industry Overview")
    st.caption("Indian Mutual Fund Industry Analysis")

    if not aum.empty and not folios.empty and not fund.empty:

        latest_aum_date = aum["date"].max()
        latest_aum = aum[aum["date"] == latest_aum_date]

        total_aum = latest_aum["aum_crore"].sum()
        total_schemes = fund["amfi_code"].nunique()

        latest_folios = folios.sort_values("month").iloc[-1]

        c1, c2, c3 = st.columns(3)

        with c1:
            metric("Total AUM", f"₹{total_aum:,.0f} Cr")

        with c2:
            metric("Total Schemes", f"{total_schemes:,}")

        with c3:
            metric(
                "Total Folios",
                f"{latest_folios['total_folios_crore']:.2f} Cr"
            )

        st.divider()

        col1, col2 = st.columns(2)

        with col1:
            st.subheader("AUM by Fund House")

            fig = px.bar(
                latest_aum,
                x="fund_house",
                y="aum_crore",
                title="Fund House AUM"
            )
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            st.subheader("Folio Composition")

            fig = px.pie(
                names=["Equity", "Debt", "Hybrid", "Others"],
                values=[
                    latest_folios["equity_folios_crore"],
                    latest_folios["debt_folios_crore"],
                    latest_folios["hybrid_folios_crore"],
                    latest_folios["others_folios_crore"]
                ],
                hole=0.45
            )
            st.plotly_chart(fig, use_container_width=True)

        st.subheader("AUM Trend")

        aum_trend = aum.groupby("date", as_index=False)["aum_crore"].sum()

        fig = px.line(
            aum_trend,
            x="date",
            y="aum_crore",
            markers=True,
            title="Total Industry AUM Trend"
        )
        st.plotly_chart(fig, use_container_width=True)

    else:
        st.warning("Industry Overview-এর প্রয়োজনীয় CSV পাওয়া যায়নি।")

# -------------------------------
# PAGE 2 FUND PERFORMANCE
# -------------------------------
elif page == "Fund Performance":

    st.title("📈 Fund Performance")
    st.caption("Mutual Fund Returns and Risk Analysis")

    if not fund.empty:

        c1, c2, c3, c4 = st.columns(4)

        with c1:
            metric("Average 1Y Return",
                   f"{fund['return_1yr_pct'].mean():.2f}%")

        with c2:
            metric("Average 3Y Return",
                   f"{fund['return_3yr_pct'].mean():.2f}%")

        with c3:
            metric("Average 5Y Return",
                   f"{fund['return_5yr_pct'].mean():.2f}%")

        with c4:
            metric("Average Sharpe",
                   f"{fund['sharpe_ratio'].mean():.2f}")

        st.divider()

        st.subheader("Fund Return Comparison")

        fig = px.bar(
            fund,
            x="scheme_name",
            y="return_5yr_pct",
            color="category",
            title="5 Year Fund Returns"
        )
        fig.update_layout(xaxis_tickangle=-45)
        st.plotly_chart(fig, use_container_width=True)

        st.subheader("Beta vs 5 Year Return")

        fig = px.scatter(
            fund,
            x="beta",
            y="return_5yr_pct",
            color="category",
            hover_name="scheme_name",
            size="aum_crore",
            title="Risk vs Return"
        )
        st.plotly_chart(fig, use_container_width=True)

        st.subheader("Fund Performance Table")

        st.dataframe(
            fund[
                [
                    "scheme_name",
                    "fund_house",
                    "return_1yr_pct",
                    "return_3yr_pct",
                    "return_5yr_pct",
                    "sharpe_ratio",
                    "beta",
                    "expense_ratio_pct"
                ]
            ],
            use_container_width=True
        )

    else:
        st.warning("scheme_performance.csv পাওয়া যায়নি।")

# -------------------------------
# PAGE 3 INVESTOR ANALYTICS
# -------------------------------
elif page == "Investor Analytics":

    st.title("👥 Investor Analytics")
    st.caption("Investor Transactions and Demographics")

    if not investor.empty:

        total_transactions = len(investor)
        total_value = investor["amount_inr"].sum()
        median_value = investor["amount_inr"].median()

        c1, c2, c3 = st.columns(3)

        with c1:
            metric("Total Transactions", f"{total_transactions:,}")

        with c2:
            metric("Transaction Value", f"₹{total_value:,.0f}")

        with c3:
            metric("Median Transaction", f"₹{median_value:,.0f}")

        st.divider()

        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Transaction Type")

            fig = px.pie(
                investor,
                names="transaction_type",
                values="amount_inr",
                hole=0.4
            )
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            st.subheader("Investor Age Group")

            age_data = investor.groupby(
                "age_group"
            ).size().reset_index(name="count")

            fig = px.bar(
                age_data,
                x="age_group",
                y="count",
                title="Transactions by Age Group"
            )
            st.plotly_chart(fig, use_container_width=True)

        col3, col4 = st.columns(2)

        with col3:
            st.subheader("Gender Analysis")

            gender_data = investor.groupby(
                "gender"
            ).size().reset_index(name="count")

            fig = px.pie(
                gender_data,
                names="gender",
                values="count",
                hole=0.4
            )
            st.plotly_chart(fig, use_container_width=True)

        with col4:
            st.subheader("State-wise Transactions")

            state_data = investor.groupby(
                "state"
            )["amount_inr"].sum().reset_index()

            fig = px.bar(
                state_data,
                x="state",
                y="amount_inr"
            )
            st.plotly_chart(fig, use_container_width=True)

        st.subheader("Investor Transaction Details")
        st.dataframe(investor, use_container_width=True)

    else:
        st.warning("investor_transactions.csv পাওয়া যায়নি।")

# -------------------------------
# PAGE 4 SIP & MARKET TRENDS
# -------------------------------
elif page == "SIP & Market Trends":

    st.title("💹 SIP & Market Trends")
    st.caption("Monthly SIP and Market Analysis")

    if not sip.empty:

        latest_sip = sip.sort_values("month").iloc[-1]

        c1, c2, c3, c4 = st.columns(4)

        with c1:
            metric(
                "SIP Inflow",
                f"₹{latest_sip['sip_inflow_crore']:,.0f} Cr"
            )

        with c2:
            metric(
                "Active SIP Accounts",
                f"{latest_sip['active_sip_accounts_crore']:.2f} Cr"
            )

        with c3:
            metric(
                "SIP AUM",
                f"₹{latest_sip['sip_aum_lakh_crore']:.2f} Lakh Cr"
            )

        with c4:
            metric(
                "YoY Growth",
                f"{latest_sip['yoy_growth_pct']:.2f}%"
            )

        st.divider()

        st.subheader("Monthly SIP Inflow")

        fig = px.line(
            sip,
            x="month",
            y="sip_inflow_crore",
            markers=True,
            title="Monthly SIP Inflow (₹ Crore)"
        )
        st.plotly_chart(fig, use_container_width=True)

        st.subheader("Active SIP Accounts")

        fig = px.line(
            sip,
            x="month",
            y="active_sip_accounts_crore",
            markers=True
        )
        st.plotly_chart(fig, use_container_width=True)

    if not folios.empty:

        st.subheader("Industry Folio Growth")

        fig = px.line(
            folios,
            x="month",
            y=[
                "total_folios_crore",
                "equity_folios_crore",
                "debt_folios_crore"
            ],
            markers=True
        )
        st.plotly_chart(fig, use_container_width=True)

    if not benchmark.empty:

        st.subheader("Benchmark Market Trends")

        fig = px.line(
            benchmark,
            x="date",
            y="close_value",
            color="index_name"
        )
        st.plotly_chart(fig, use_container_width=True)

    if not category.empty:

        st.subheader("Category-wise Net Inflow")

        fig = px.bar(
            category,
            x="category",
            y="net_inflow_crore",
            color="category"
        )
        st.plotly_chart(fig, use_container_width=True)

# -------------------------------
# FOOTER
# -------------------------------
st.divider()
st.caption(
    "Bluestock Mutual Fund Analytics | Educational Project Dashboard"
)
