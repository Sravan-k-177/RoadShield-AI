"""RoadShield Streamlit interface. Start with: streamlit run app.py"""
import json
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from roadshield.corridor import INTERVENTIONS, SCENARIOS, run_one
from roadshield.storage import location

PROJECT=Path(__file__).resolve().parent


def file_path(name):
    try:
        path=location("results/"+name)
        if path.exists():return path
    except (OSError,RuntimeError):pass
    return PROJECT/"submission/sample_data"/name


@st.cache_data(show_spinner=False)
def table(name):
    path=file_path(name)
    return pd.read_csv(path) if path.exists() else pd.DataFrame()


@st.cache_data(show_spinner=False)
def document(name):
    path=file_path(name)
    return json.loads(path.read_text()) if path.exists() else {}


st.set_page_config(page_title="RoadShield AI",page_icon="🛣️",layout="wide")
st.markdown("""<style>
.stApp{background:#081d26;color:#edf5f3}.block-container{padding-top:2rem}
[data-testid="stMetric"]{background:#11333b;border:1px solid #285a61;padding:1rem;border-radius:.6rem}
[data-testid="stMetricLabel"],[data-testid="stMetricLabel"] p,[data-testid="stMetricLabel"] div{color:#b7d4d6 !important}
[data-testid="stMetricValue"],[data-testid="stMetricValue"] div{color:#8edcca !important}
[data-testid="stCaptionContainer"],[data-testid="stCaptionContainer"] p{color:#b7c9ca !important}
[data-testid="stSidebar"]{background:#0d252e;color:#edf5f3}
[data-testid="stSidebar"] *{color:#e6f2f1}
[data-testid="stHeader"]{background:#081d26}
h1,h2,h3{color:#8edcca}div[data-testid="stAlert"]{border-radius:.5rem}
</style>""",unsafe_allow_html=True)
st.title("RoadShield AI")
st.caption("Severity-aware road design research · 3 km synthetic left-hand corridor · actual SUMO runs")
pages=["Overview","Digital Twin","Scenario Builder","Safety Intelligence","Human Factors",
       "Freight & Mobility","Infrastructure Optimizer","Data Intelligence"]
page=st.sidebar.radio("Explore",pages)
comparison=table("comparison.csv")
runs=table("corridor_comparison.csv")
conflicts=table("corridor_conflicts.csv")
recommendations=document("recommendations.json")
st.sidebar.caption("Observed data, assumptions and simulation results are kept separate.")

if page=="Overview":
    st.subheader("The decision problem")
    st.write("How can a road tolerate foreseeable mistakes while keeping passenger and freight travel practical? This prototype compares real SUMO outcomes. Conflict events are surrogate measures, not observed injuries or fatality probabilities.")
    if not comparison.empty:
        selected=comparison[(comparison.scenario=="day")&(comparison.intervention.isin(["existing_damage","widened"]))]
        baseline=selected[selected.intervention=="existing_damage"].iloc[0]
        candidate=selected[selected.intervention=="widened"].iloc[0]
        a,b,c,d=st.columns(4)
        a.metric("Runs",len(runs))
        b.metric("Baseline burden / 1,000 vehicle s",f"{baseline.mean_weighted_burden_rate:.2f}")
        c.metric("Widened burden / 1,000 vehicle s",f"{candidate.mean_weighted_burden_rate:.2f}")
        d.metric("Day passenger time",f"{candidate.mean_passenger_time_s:.1f} s",delta=f"{candidate.mean_passenger_time_s-baseline.mean_passenger_time_s:.1f} s")
        st.info("Widening is a conditional simulation candidate. It assumes 3.2 m extra right-of-way and a high relative cost tier. Crossing SSM coverage is incomplete because SUMO reports junction geometry warnings.")
        fig=px.bar(comparison,x="intervention",y="mean_weighted_burden_rate",color="scenario",barmode="group",
                   template="plotly_dark",color_discrete_map={"day":"#8edcca","night_freight":"#f4b86c"},
                   labels={"mean_weighted_burden_rate":"Weighted conflict burden / 1,000 vehicle seconds","intervention":"Road design"})
        fig.update_layout(paper_bgcolor="#081d26",plot_bgcolor="#102a33")
        st.plotly_chart(fig,use_container_width=True)

elif page=="Digital Twin":
    st.subheader("Synthetic 3 km corridor")
    st.write("Local coordinates in metres. W–M–A–J–E is the main road; village and freight roads meet at J. This is a representative network, not a georeferenced OSM highway.")
    fig=go.Figure()
    fig.add_trace(go.Scatter(x=[0,700,1300,1600,3000],y=[0,0,0,0,0],mode="lines+markers+text",
       text=["W","M","A","J","E"],textposition="top center",line=dict(color="#68bdb5",width=10),name="Main road"))
    fig.add_trace(go.Scatter(x=[1600,1600,1600],y=[-400,0,400],mode="lines+markers+text",
       text=["Village","Junction","Freight access"],textposition="middle right",line=dict(color="#cf9b5b",width=6),name="Branches"))
    if not conflicts.empty:
        subset=conflicts[conflicts.run_id=="corridor_nosublane_existing_damage_day_11"].copy()
        xy=subset.position.dropna().str.split(",",expand=True)
        if len(xy):
            fig.add_trace(go.Scatter(x=pd.to_numeric(xy[0],errors="coerce"),y=pd.to_numeric(xy[1],errors="coerce"),
                mode="markers",marker=dict(color="#e87855",size=7),name="SSM events"))
    fig.update_layout(template="plotly_dark",height=480,xaxis_title="Local east-west metres",yaxis_title="Local north-south metres",legend=dict(orientation="h"))
    st.plotly_chart(fig,use_container_width=True)
    st.caption("Points are conflict locations from an actual retained baseline SUMO run. Full vehicle animation is not implemented; representative FCD trajectories are retained on the USB.")

elif page=="Scenario Builder":
    st.subheader("Execute a new SUMO scenario")
    design=st.selectbox("Network design",list(INTERVENTIONS))
    demand=st.selectbox("Demand assumption",list(SCENARIOS))
    seed=st.number_input("New random seed",min_value=1,max_value=1_000_000,value=1001,step=1)
    st.json({"design":INTERVENTIONS[design],"demand":SCENARIOS[demand]},expanded=False)
    if st.button("Run actual simulation",type="primary"):
        try:
            with st.spinner("SUMO is running on the USB workspace…"):
                summary,events=run_one(design,demand,int(seed))
            st.success(f"Completed {summary['completed_trips']}/{summary['requested_trips']} trips")
            st.json(summary)
            st.caption("This one-off run is saved on the USB and is not silently inserted into the validated comparison table. Refresh the app after rebuilding the comparison.")
        except Exception as exc:st.error(f"Simulation failed: {exc}")
    st.warning("Demand, truck share, cost tier and available width are scenario assumptions. Only the five listed network alternatives are implemented.")

elif page=="Safety Intelligence":
    st.subheader("What SUMO's SSM device recorded")
    if not conflicts.empty:
        st.metric("Deduplicated encounters",len(conflicts))
        st.plotly_chart(px.histogram(conflicts,x="conflict_type",color="conflict_type",title="Encounter categories across 20 runs"),use_container_width=True)
        a,b=st.columns(2)
        with a:st.plotly_chart(px.histogram(conflicts[conflicts.min_ttc_s.notna()],x="min_ttc_s",nbins=30,title="Minimum TTC (seconds)"),use_container_width=True)
        with b:st.plotly_chart(px.histogram(conflicts[conflicts.min_pet_s.notna()],x="min_pet_s",nbins=30,title="Minimum PET (seconds)"),use_container_width=True)
        st.dataframe(conflicts[["run_id","ego_class","foe_class","conflict_type","min_ttc_s","min_pet_s","max_drac_mps2","severity_weighted_score","higher_severity_potential"]].head(150),use_container_width=True)
    st.error("SSM reported internal junction geometry warnings, so some crossing encounters may be missed. Opposing, pedestrian and close-passing lateral conflicts are not comprehensively detected. Simulation collision codes are not real crashes.")

elif page=="Human Factors":
    st.subheader("Observable convenience proxies")
    if not comparison.empty:
        st.plotly_chart(px.bar(comparison,x="intervention",y="mean_passenger_time_s",color="scenario",barmode="group",title="Passenger journey time"),use_container_width=True)
        st.plotly_chart(px.bar(runs,x="intervention",y="queue_vehicle_seconds",color="scenario",barmode="group",title="Queue vehicle-seconds by run"),use_container_width=True)
    st.info("Queueing, journey time and hard braking are observable traffic proxies. Driver stress, familiarity and frustration were not measured.")

elif page=="Freight & Mobility":
    st.subheader("Freight and passenger trade-offs")
    st.write("Night freight truck share is a synthetic 35% assumption. The Kerala check-post file could not be downloaded from its public file endpoint, so no hourly freight model was fitted.")
    if not comparison.empty:
        st.plotly_chart(px.scatter(comparison,x="mean_passenger_time_s",y="mean_freight_time_s",color="intervention",symbol="scenario",size="mean_completion",hover_data=["mean_weighted_burden_rate"],title="Mobility across tested designs"),use_container_width=True)
        st.dataframe(comparison[["scenario","intervention","mean_freight_time_s","mean_passenger_time_s","mean_completion"]],use_container_width=True)

elif page=="Infrastructure Optimizer":
    st.subheader("Feasibility-first measured design ranking")
    st.write("The optimizer uses executed SUMO results. It excludes the damaged-road baseline from upgrade recommendations, checks trip completion, then ranks simulated collision indicators, higher-potential conflicts and weighted burden before mobility. Fresh seeds re-check the candidate.")
    for record in recommendations:
        with st.container(border=True):
            st.markdown(f"### {record['scenario']}: {record.get('candidate','none')}")
            st.write(record['status'].replace('_',' '))
            if 'fresh_seed_candidate' in record:
                a,b=st.columns(2)
                a.json(record['fresh_seed_baseline'],expanded=False)
                b.json(record['fresh_seed_candidate'],expanded=False)
            st.caption("Cost and right-of-way are relative assumptions. A road survey and engineering review are required.")
    if not comparison.empty:st.dataframe(comparison,use_container_width=True)

elif page=="Data Intelligence":
    st.subheader("Provenance and model validation")
    manifest=document("data_manifest.json")
    st.dataframe(pd.DataFrame([{"name":d["name"],"status":d["status"],"geography":d["geography"],
       "files":len(d["files"]),"bytes":sum(f.get("size_bytes",0) for f in d["files"]),
       "training":d["used_in_training"],"licence":d["license"]} for d in manifest]),use_container_width=True)
    crash=document("indian_crash_metrics.json")
    uk=document("uk_stats19_metrics.json")
    behaviour=document("chennai_behaviour.json")
    st.write("Indian corridor holdout",crash.get("models",{}))
    st.write("Separate UK temporal holdout",{k:uk.get(k) for k in ["rows","serious_or_fatal_recall","pr_auc","test_prevalence"]})
    st.write("Chennai IDM held-out check",behaviour.get("idm",{}))
    st.warning("Crash severity models predict injury outcomes among recorded collisions. They do not estimate the chance a road user will crash. The Chennai IDM fit did not beat a constant baseline.")
