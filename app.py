
from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="PhonePe Pulse | Analytics", page_icon="💜", layout="wide")
ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"
PURPLE, NAVY = "#5F259F", "#17153B"

@st.cache_data
def load(name):
    return pd.read_csv(DATA / name)

tx = load("aggregated_transaction_clean.csv")
geo_tx = load("map_transaction_clean.csv")
geo_users = load("map_user_clean.csv")
top_users = load("top_user_clean.csv")
top_tx = load("top_transaction_clean.csv")
brands = load("aggregated_user_clean.csv")

st.markdown(f"<h1 style='color:{PURPLE}'>PhonePe Pulse | Data Intelligence</h1>", unsafe_allow_html=True)
st.caption("FinTech transaction, adoption and geographical exploration • Source data: supplied PhonePe Pulse extracts")
with st.sidebar:
    st.header("Interactive filters")
    years = sorted(tx.year.dropna().unique().tolist())
    selected_years = st.multiselect("Year", years, default=years)
    quarters = sorted(tx.quarter.dropna().unique().tolist())
    selected_q = st.multiselect("Quarter", quarters, default=quarters)
    states = sorted(tx.states.dropna().unique().tolist())
    selected_states = st.multiselect("State", states, default=states)
    types = sorted(tx.trans_type.dropna().unique().tolist())
    selected_types = st.multiselect("Transaction Type", types, default=types)
    amount_min, amount_max = float(tx.amount.min()), float(tx.amount.max())
    amount_range = st.slider("Transaction Amount Range", amount_min, amount_max, (amount_min, amount_max))
    count_min, count_max = int(tx.trans_counts.min()), int(tx.trans_counts.max())
    count_range = st.slider("Transaction Count Range", count_min, count_max, (count_min, count_max))
    agg_level = st.selectbox("Aggregation Level", ["Transaction Type", "State", "District"])
    user_year = st.selectbox("User Snapshot Year", sorted(geo_users.year.unique()), index=len(sorted(geo_users.year.unique()))-1)
    user_qs = sorted(geo_users[geo_users.year==user_year].quarter.unique())
    user_q = st.selectbox("User Snapshot Quarter", user_qs, index=len(user_qs)-1)
    district_options = sorted(geo_tx[geo_tx.states.isin(selected_states)].district.unique())
    selected_districts = st.multiselect("District", district_options, default=district_options)
    brands_list = sorted(brands.brand.dropna().unique())
    selected_brands = st.multiselect("User Device Brand", brands_list, default=brands_list)
    region_filter = st.selectbox("Geographic Region", ["All India", "North", "South", "East", "West", "Central", "North-East"])
    # The category/engagement-related controls are only relevant to the source's available dimensions.
    st.caption("Brand filter applies to aggregated user/device data; district and region controls apply to geographic views.")

f = tx[tx.year.isin(selected_years) & tx.quarter.isin(selected_q) & tx.states.isin(selected_states) & tx.trans_type.isin(selected_types)]
f = f[f.amount.between(*amount_range) & f.trans_counts.between(*count_range)]
total_count = int(f.trans_counts.sum()); total_amount = float(f.amount.sum())
avg = total_amount/total_count if total_count else 0
c1,c2,c3 = st.columns(3)
c1.metric("Transactions", f"{total_count:,}")
c2.metric("Transaction Value", f"₹{total_amount:,.0f}")
c3.metric("Average Ticket Size", f"₹{avg:,.2f}")
tab1,tab2,tab3,tab4,tab5 = st.tabs(["Executive Overview","Transaction Analysis","User Analysis","Geographical Analysis","Growth & Insights"])
with tab1:
    a=f.groupby("year",as_index=False).agg(transactions=("trans_counts","sum"),amount=("amount","sum"))
    left,right=st.columns(2)
    left.plotly_chart(px.line(a,x="year",y="transactions",markers=True,title="Annual Transaction Volume"),use_container_width=True)
    right.plotly_chart(px.bar(f.groupby("states",as_index=False).trans_counts.sum().nlargest(10,"trans_counts"),x="states",y="trans_counts",title="Top States by Transaction Count"),use_container_width=True)
with tab2:
    left,right=st.columns(2)
    left.plotly_chart(px.pie(f.groupby("trans_type",as_index=False).trans_counts.sum(),names="trans_type",values="trans_counts",title="Transaction Mix"),use_container_width=True)
    right.plotly_chart(px.bar(f.groupby("trans_type",as_index=False).amount.sum(),x="trans_type",y="amount",title="Transaction Amount by Type"),use_container_width=True)
    st.dataframe(f.groupby(["year","quarter","trans_type"],as_index=False).agg(transactions=("trans_counts","sum"),amount=("amount","sum")),use_container_width=True)
with tab3:
    u=geo_users[(geo_users.year==user_year)&(geo_users.quarter==user_q)&geo_users.states.isin(selected_states)]
    if selected_districts: u=u[u.district.isin(selected_districts)]
    b=brands[brands.year.isin(selected_years)&brands.quarter.isin(selected_q)&brands.states.isin(selected_states)&brands.brand.isin(selected_brands)]
    c1,c2=st.columns(2)
    c1.plotly_chart(px.bar(u.groupby("states",as_index=False).registered_user_counts.sum().nlargest(10,"registered_user_counts"),x="states",y="registered_user_counts",title=f"Registered Users by State • {user_year} Q{user_q}"),use_container_width=True)
    c2.plotly_chart(px.pie(b.groupby("brand",as_index=False).user_counts.sum(),names="brand",values="user_counts",title="Device Brand User Counts"),use_container_width=True)
    st.caption("Registered-user counts are quarterly snapshots, not additive unique people across multiple quarters. Device-brand user counts are a separate source measure.")
with tab4:
    g=geo_tx[geo_tx.year.isin(selected_years)&geo_tx.quarter.isin(selected_q)&geo_tx.states.isin(selected_states)]
    if selected_districts: g=g[g.district.isin(selected_districts)]
    if region_filter!="All India":
        region_map={"North":["jammu-&-kashmir","ladakh","himachal-pradesh","punjab","chandigarh","uttarakhand","haryana","delhi","uttar-pradesh"],"South":["andhra-pradesh","telangana","karnataka","kerala","tamil-nadu","puducherry"],"East":["bihar","jharkhand","odisha","west-bengal"],"West":["rajasthan","gujarat","maharashtra","goa"],"Central":["madhya-pradesh","chhattisgarh"],"North-East":["assam","arunachal-pradesh","manipur","meghalaya","mizoram","nagaland","sikkim","tripura"]}
        g=g[g.states.isin(region_map[region_filter])]
    st.plotly_chart(px.treemap(g.groupby(["states","district"],as_index=False).trans_counts.sum(),path=["states","district"],values="trans_counts",title="District Transaction Distribution"),use_container_width=True)
    st.dataframe(g.groupby("states",as_index=False).agg(transactions=("trans_counts","sum"),amount=("amount","sum")).sort_values("transactions",ascending=False),use_container_width=True)
    st.info("This supplied extract contains state/district names but no latitude/longitude or polygon geometry. Use Power BI Shape Map/filled map with a verified India state/district boundary file, or Tableau geographic roles, to render a true choropleth. The treemap is a geography-based interactive fallback.")
with tab5:
    q=f.groupby(["year","quarter"],as_index=False).agg(transactions=("trans_counts","sum"),amount=("amount","sum")).sort_values(["year","quarter"])
    q["QoQ transactions %"]=q.transactions.pct_change()*100
    q["QoQ amount %"]=q.amount.pct_change()*100
    st.plotly_chart(px.line(q,x=q.year.astype(str)+" Q"+q.quarter.astype(str),y="transactions",markers=True,title="Quarterly Transaction Trend"),use_container_width=True)
    st.dataframe(q,use_container_width=True)
    st.markdown("**Business interpretation:** Compare high-volume and high-value regions separately; transaction count and transaction value can rank states differently. Review quarter-on-quarter movement alongside year-on-year trends.")
