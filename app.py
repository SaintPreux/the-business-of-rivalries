from pathlib import Path
from html import escape
import streamlit as st
import pandas as pd
import numpy as np
import duckdb
import plotly.express as px
import plotly.graph_objects as go
import plotly.io as pio
import networkx as nx

st.set_page_config(page_title="The Business of Rivalries", layout="wide", initial_sidebar_state="expanded")
NAVY = "#14243A"
GOLD = "#B38A35"
GRAY = "#667085"
LIGHT = "#D1D5DB"
FONT = "Times New Roman, Times, serif"
CATEGORY_COLORS = {"Priority opportunities": GOLD, "Established strength": NAVY,
                   "Developing opportunities": GRAY, "Lower relative priority": LIGHT}
LIMITATION = ""
pio.templates["plotly_white"].layout.font = dict(family=FONT, size=13, color="#000000")
pio.templates["plotly_white"].layout.colorway = [NAVY, GOLD, GRAY, LIGHT]
pio.templates["plotly_white"].layout.hoverlabel = dict(bgcolor="white", font=dict(family=FONT, color="#000000"))
pio.templates.default = "plotly_white"
px.defaults.template = "plotly_white"
st.markdown("""<style>
.stApp {font-family: "Times New Roman", Times, serif;}
.stApp :is(h1,h2,h3,h4,p,label,button,input,textarea,table) {font-family: "Times New Roman", Times, serif;}
.block-container {padding-top: 1.8rem; padding-bottom: 1.5rem; max-width: 1500px;}
[data-testid="stSidebar"] {background: #F5F6F8;}
.stApp h1 {font-size: 2rem; letter-spacing: normal; padding-bottom: .15rem;}
.stApp h2 {font-size: 1.35rem; padding-top: .25rem; padding-bottom: .2rem;}
.stApp h3 {font-size: 1.05rem;}
[data-testid="stMetric"] {border: 1px solid #E2E5EA; border-top: 3px solid #B38A35; padding: .55rem .8rem; border-radius: 5px;}
[data-testid="stMetricValue"] {font-size: 1.8rem; font-weight: 700;}
[data-testid="stMetricLabel"] p {font-size: .83rem; white-space: normal; overflow-wrap: normal; word-break: normal;}
[data-testid="stCaptionContainer"] {color: #000000;}
.stMarkdown p, .stMarkdown li, [data-testid="stWidgetLabel"] p {overflow-wrap: normal; word-break: normal;}
.table-scroll {overflow-x: auto; max-width: 100%;}
.compact-table {border-collapse: collapse; width: 100%; font-size: .82rem; color: #000000;}
.compact-table th, .compact-table td {white-space: nowrap; padding: .35rem .55rem; border-bottom: 1px solid #E2E5EA; text-align: left;}
.compact-table th {background: #F5F6F8; font-weight: 700;}
.compact-table tbody tr:hover {background: #FAF8F2;}

/* Typography only; retain existing chart and category colors. */
.stApp, [data-testid="stSidebar"] {color: #000000; font-family: "Times New Roman", Times, serif;}
.stApp :is(h1,h2,h3,h4,h5,h6,p,li,label,button,input,textarea,th,td,summary,a,strong,em),
.stApp [data-testid="stMarkdownContainer"],
.stApp [data-testid="stMetricValue"],
.stApp [data-testid="stMetricLabel"],
.stApp [data-testid="stCaptionContainer"],
.stApp [data-baseweb="select"] :is(div,span,input),
.stApp [role="radiogroup"] :is(div,span),
.stApp [data-testid="stSlider"] :is(p,span,div),
[data-baseweb="popover"] :is(li,div,span) {
    font-family: "Times New Roman", Times, serif !important;
    color: #000000 !important;
}
.stApp :is(h1,h2,h3,h4,h5,h6,strong,th),
.stApp [data-testid="stMetricValue"] {font-weight: 700 !important;}
.stApp [data-testid="stCaptionContainer"] p {opacity: 1 !important;}
/* Keep Streamlit icon glyphs in their native font. */
.stApp [data-testid="stIconMaterial"] {font-family: "Material Symbols Rounded" !important;}

</style>""", unsafe_allow_html=True)

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"


# 4. Create a reusable data-loading function

@st.cache_data
def load_data(table_name):

    file_path = DATA_DIR / f"{table_name}.parquet"

    with duckdb.connect(":memory:") as con:

        df = con.execute(
            "SELECT * FROM read_parquet(?)",
            [str(file_path)]
        ).df()

    return df


# 5. Load dashboard datasets

master = load_data("dashboard_master")
seasonal = load_data("dashboard_seasonal")
emerging = load_data("emerging_rivalry_watchlist")

network_nodes = load_data("rivalry_network_nodes")
network_edges = load_data("rivalry_network_edges")
network_components = load_data("rivalry_network_components")

weight_sensitivity = load_data("rsi_sensitivity")
quality_sensitivity = load_data("rsi_quality_sensitivity")
teams = load_data("teams_metadata_raw")


# Display helpers only: source columns and exported values remain unchanged.
school_names = {}
for _, row in teams.iterrows():
    name = row.get("team")
    mascot = row.get("mascot")
    if pd.notna(name) and pd.notna(mascot) and str(name).endswith(" " + str(mascot)):
        name = str(name)[:-(len(str(mascot)) + 1)]
    school_names[row["team_id"]] = name
def school(team_id, fallback):
    name = school_names.get(team_id)
    return str(name) if pd.notna(name) and str(name).strip() else str(fallback)

def chart_names(frame):
    return frame.apply(lambda r: school(r["team_a_id"], r["team_a_name"]) + " – " + school(r["team_b_id"], r["team_b_name"]), axis=1)

def compact_table(frame, formats):
    display = frame.copy()
    for col, fmt in formats.items():
        display[col] = display[col].map(lambda x: "N/A" if pd.isna(x) else fmt.format(x))
    html = display.to_html(index=False, escape=True, border=0, classes="compact-table", na_rep="N/A")
    st.markdown('<div class="table-scroll">' + html + '</div>', unsafe_allow_html=True)

def render_chart(fig):
    fig.update_layout(font=dict(family=FONT, color="#000000", size=13), paper_bgcolor="white", plot_bgcolor="white")
    fig.update_xaxes(automargin=True, gridcolor="#EDF0F3", tickfont=dict(family=FONT, color="#000000"), title_font=dict(family=FONT, color="#000000"))
    fig.update_yaxes(automargin=True, gridcolor="#EDF0F3", tickfont=dict(family=FONT, color="#000000"), title_font=dict(family=FONT, color="#000000"))
    fig.update_layout(legend_font=dict(family=FONT, color="#000000"), title_font=dict(family=FONT, color="#000000"))
    fig.update_annotations(font_family=FONT, font_color="#000000")
    st.plotly_chart(fig, use_container_width=True, theme=None, config={"displaylogo": False, "responsive": True})

with st.sidebar:
    st.title("The Business of Rivalries")
    st.caption("NCAA Women's Basketball | 2017–2026")
    page = st.radio("Dashboard navigation", ["Executive Overview", "Key Findings", "Rivalry Explorer", "Strategic Opportunities", "Methods"])
    st.divider()
    st.caption("Purdue University | Love Data Week 2027")
    st.caption("		By Jean Fritz Saint Preux")

if page == "Executive Overview":
    st.title("The Business of Rivalries")
    st.markdown("Which existing and emerging rivalries offer the greatest strategic opportunities for sports marketing, event promotion, and competitive scheduling?")
    a,b,c = st.columns(3)
    a.metric("Games analyzed", f"{master['games_played'].sum():,}")
    b.metric("Unique matchups", f"{master['rivalry_id'].nunique():,}")
    c.metric("Priority opportunities", f"{master['opportunity_score'].notna().sum():,}")
    st.subheader("Strength versus momentum")
    matrix_data = master.dropna(subset=["rsi", "rmi"]).copy()
    rsi_threshold = float(matrix_data["rsi_threshold"].iloc[0])
    rmi_threshold = float(matrix_data["rmi_threshold"].iloc[0])
    top10 = master.dropna(subset=["opportunity_score"]).sort_values("opportunity_score", ascending=False).head(10).copy()
    top10["chart_name"] = chart_names(top10)
    fig = px.scatter(matrix_data, x="rsi", y="rmi", color="opportunity_category", color_discrete_map=CATEGORY_COLORS,
                     hover_name="matchup_name", hover_data={"rsi":":.2f", "rmi":":.2f", "games_played":True,"recent_games":True},
                     labels={"rsi":"Rivalry Strength Index (RSI)","rmi":"Rivalry Momentum Index (RMI)","opportunity_category":"Category"})
    fig.update_traces(marker=dict(size=6, opacity=.65), showlegend=False)
    fig.add_vline(x=rsi_threshold,line_dash="dash",line_color=GRAY)
    fig.add_hline(y=rmi_threshold,line_dash="dash",line_color=GRAY)
    for name,x,y in [("Developing opportunities",2,98),("Priority opportunities",rsi_threshold+2,98),("Lower relative priority",2,3),("Established strength",rsi_threshold+2,3)]:
        fig.add_annotation(x=x,y=y,text=name,showarrow=False,xanchor="left",font=dict(size=11,color="#000000"),bgcolor="rgba(255,255,255,.92)")
    # Numbered point labels with a separate key avoid long, overlapping names.
    for i, (_, r) in enumerate(top10.head(5).iterrows(),1):
        fig.add_annotation(x=r.rsi,y=r.rmi,text=str(i),showarrow=True,arrowhead=0,arrowcolor=NAVY,ax=96,ay=90-(i-1)*8,axref="x",ayref="y",bgcolor="white",bordercolor=GOLD,borderwidth=1,font=dict(size=12,color="#000000"))
    fig.update_layout(height=390,margin=dict(l=15,r=20,t=10,b=15),xaxis=dict(range=[0,100],dtick=20),yaxis=dict(range=[0,100],dtick=20))
    render_chart(fig)
    st.caption("Top five point labels: " + "  ·  ".join(f"{i}. {r.chart_name}" for i,(_,r) in enumerate(top10.head(5).iterrows(),1)))
    st.caption(f"{len(matrix_data):,} jointly scored matchups | 75th-percentile thresholds: RSI {rsi_threshold:.2f}, RMI {rmi_threshold:.2f}. " + LIMITATION)
    with st.expander("About the project and additional indicators"):
        st.write("This interactive dashboard analyzes NCAA women's basketball games from 2017 to 2026 to identify, evaluate, and rank rivalry opportunities based on historical continuity, competitive balance, game excitement, and recent development. It enables decision-makers to explore individual matchups, compare rivalry performance, and identify promising opportunities for targeted marketing and event planning.")
        st.write(f"Emerging candidates: {len(emerging):,} | Seasons analyzed: {seasonal['season'].nunique()} | RSI candidates: {master['rsi'].notna().sum():,} | RMI candidates: {master['rmi'].notna().sum():,} | Excitement games: {seasonal['excitement_games'].sum():,}")
        for category in CATEGORY_COLORS:
            st.write(f"{category}: {(matrix_data['opportunity_category']==category).sum():,}")
    st.subheader("Top 10 strategic opportunities")
    dots = go.Figure()
    for _,r in top10.iterrows():
        dots.add_trace(go.Scatter(x=[r.rsi,r.rmi],y=[r.chart_name]*2,mode="lines",line=dict(color=LIGHT,width=2),showlegend=False,hoverinfo="skip"))
    for col,label,symbol,color in [("rsi","Strength (RSI)","circle",NAVY),("rmi","Momentum (RMI)","diamond",GOLD)]:
        dots.add_trace(go.Scatter(x=top10[col],y=top10.chart_name,mode="markers",name=label,marker=dict(size=11,color=color,symbol=symbol),customdata=top10.matchup_name,hovertemplate="%{customdata}<br>"+label+": %{x:.2f}<extra></extra>"))
    dots.update_layout(height=430,margin=dict(l=15,r=20,t=40,b=15),xaxis=dict(range=[0,100],title="Index score"),yaxis=dict(categoryorder="array",categoryarray=top10.chart_name.tolist(),autorange="reversed"),legend=dict(orientation="h",y=1.03,x=0))
    render_chart(dots)
    st.caption("Original opportunity-score ranking retained. Dots show the two component indices separately.")
    st.subheader("Strategic shortlist")
    shortlist = top10[
        [
            "opportunity_rank",
            "matchup_name",
            "historical_games",
            "recent_games",
            "rsi",
            "rmi",
            "opportunity_score"
        ]
    ].copy()

    shortlist.columns = [
        "Rank",
        "Matchup",
        "Games 2017-2021",
        "Games 2022-2026",
        "RSI",
        "RMI",
        "Opportunity Score"
    ]

    compact_table(shortlist, {"Rank": "{:.0f}", "RSI": "{:.2f}", "RMI": "{:.2f}", "Opportunity Score": "{:.2f}"})
    st.caption("Based on past games; confirm future scheduling.")

    st.download_button(

        label="Download strategic shortlist",

        data=shortlist.to_csv(index=False),

        file_name="top10_strategic_opportunities.csv",

        mime="text/csv"

    )

    st.markdown("#### Business recommendation")

    st.info(
        "Use these matchups as candidates for promotional "
        "pilots, featured-game scheduling, and targeted "
        "marketing campaigns. Validate audience demand "
        "and expected financial returns before committing "
        "substantial resources."
    )

    st.caption(
        "Small differences between opportunity scores "
        "should not be interpreted as statistically "
        "significant differences in commercial potential."
    )

# 9. Rivalry Explorer

elif page == "Rivalry Explorer":

    st.title("Rivalry Explorer")

    st.markdown(
        "Explore individual matchups and investigate "
        "the evidence behind their strategic potential."
    )

    st.divider()

    # Create filtering controls

    filter1, filter2, filter3 = st.columns(3)

    with filter1:

        categories = [
            "All categories"
        ] + sorted(
            master["opportunity_category"]
            .dropna().unique().tolist()
        )

        selected_category = st.selectbox(
            "Strategic category",
            categories
        )

    with filter2:

        conferences = sorted(
            set(master["team_a_conference"].dropna())
            | set(master["team_b_conference"].dropna())
        )

        selected_conference = st.selectbox(
            "Conference",
            ["All conferences"] + conferences
        )

    with filter3:

        minimum_games = st.slider(
            "Minimum historical games",
            min_value=1,
            max_value=int(master["games_played"].max()),
            value=5
        )

    # Apply filters

    explorer_data = master[
        master["games_played"] >= minimum_games
    ].copy()

    if selected_category != "All categories":

        explorer_data = explorer_data[
            explorer_data["opportunity_category"]
            == selected_category
        ]

    if selected_conference != "All conferences":

        explorer_data = explorer_data[
            (
                explorer_data["team_a_conference"]
                == selected_conference
            )
            |
            (
                explorer_data["team_b_conference"]
                == selected_conference
            )
        ]

    st.caption(
        f"{len(explorer_data):,} matchups match your filters."
    )

    if explorer_data.empty:

        st.warning(
            "No matchups satisfy the selected filters."
        )

    else:

        explorer_data = explorer_data.sort_values(
            ["opportunity_score", "rsi", "games_played"],
            ascending=[False, False, False],
            na_position="last"
        )

        matchup_labels = dict(
            zip(
                explorer_data["rivalry_id"],
                explorer_data["matchup_name"]
            )
        )

        selected_rivalry = st.selectbox(
            "Search or select a matchup",
            options=explorer_data["rivalry_id"].tolist(),
            format_func=lambda x: matchup_labels[x]
        )

        rivalry = explorer_data[
            explorer_data["rivalry_id"]
            == selected_rivalry
        ].iloc[0]

        st.divider()

                # Team matchup profile with logos

        def display_team_logo(url, name):

            if (
                pd.notna(url)
                and str(url).startswith("https://")
            ):

                st.markdown(
                    f"""
                    <div style="text-align:center;">
                        <img
                            src="{escape(str(url), quote=True)}"
                            alt="{escape(str(name), quote=True)}"
                            width="100"
                            height="100"
                            style="object-fit:contain;"
                        >
                    </div>
                    """,
                    unsafe_allow_html=True
                )

        team_a_col, vs_col, team_b_col = st.columns(
            [2, 1, 2]
        )

        with team_a_col:

            display_team_logo(
                rivalry.get("team_a_logo"),
                rivalry["team_a_name"]
            )

            st.markdown(
                f"""
                <div style="
                    text-align:center;
                    font-family:'Times New Roman';
                    color:black;
                ">
                    <h3 style="font-weight:bold;">
                        {escape(school(
                            rivalry["team_a_id"],
                            rivalry["team_a_name"]
                        ))}
                    </h3>

                    {escape(str(
                        rivalry["team_a_conference"]
                    ))}
                </div>
                """,
                unsafe_allow_html=True
            )

        with vs_col:

            st.markdown(
                """
                <div style="
                    text-align:center;
                    padding-top:35px;
                    font-family:'Times New Roman';
                    font-size:30px;
                    font-weight:bold;
                    color:black;
                ">
                    VS
                </div>
                """,
                unsafe_allow_html=True
            )

        with team_b_col:

            display_team_logo(
                rivalry.get("team_b_logo"),
                rivalry["team_b_name"]
            )

            st.markdown(
                f"""
                <div style="
                    text-align:center;
                    font-family:'Times New Roman';
                    color:black;
                ">
                    <h3 style="font-weight:bold;">
                        {escape(school(
                            rivalry["team_b_id"],
                            rivalry["team_b_name"]
                        ))}
                    </h3>

                    {escape(str(
                        rivalry["team_b_conference"]
                    ))}
                </div>
                """,
                unsafe_allow_html=True
            )

        st.divider()

        st.caption(
            f"{rivalry['team_a_conference']} | "
            f"{rivalry['team_b_conference']}"
        )

        category = rivalry["opportunity_category"]
        st.markdown(f'<span style="border-left:4px solid {CATEGORY_COLORS.get(category, GRAY)};padding-left:8px">{escape(str(category))}</span>', unsafe_allow_html=True)

        # Format unavailable scores correctly

        def format_score(value):

            if pd.isna(value):
                return "N/A"

            return f"{value:.2f}"

        m1, m2, m3, m4 = st.columns(4)

        m1.metric(
            "Rivalry Strength Index",
            format_score(rivalry["rsi"])
        )

        m2.metric(
            "Rivalry Momentum Index",
            format_score(rivalry["rmi"])
        )

        m3.metric(
            "Opportunity Score",
            format_score(rivalry["opportunity_score"])
        )

        m4.metric(
            "Total games",
            int(rivalry["games_played"])
        )

        st.caption(
            "Unavailable scores indicate that the matchup "
            "does not meet the corresponding eligibility "
            "or priority classification requirements."
        )

        st.caption(
            "Conference information reflects the supplied "
            "team metadata, not necessarily historical "
            "conference membership."
        )

# Strategic Opportunities: same selection and ranking logic as Step 51.1.
elif page == "Strategic Opportunities":
    st.title("Strategic Opportunities")
    st.write("Identify and prioritize promising matchups for sports marketing, event promotion, and competitive scheduling.")
    strategic_categories = ["Priority opportunities", "Established strength", "Developing opportunities"]
    strategic_data = master[master["opportunity_category"].isin(strategic_categories)].copy()
    cols = st.columns(4)
    cols[0].metric("Strategic candidates", f"{len(strategic_data):,}")
    for c,category in zip(cols[1:],strategic_categories):
        c.metric(category, int((strategic_data["opportunity_category"]==category).sum()))
    f1,f2,f3 = st.columns(3)
    with f1:
        selected_category = st.selectbox("Strategic objective", ["All strategic opportunities"]+strategic_categories,index=1)
    with f2:
        conferences = sorted(set(strategic_data["team_a_conference"].dropna()) | set(strategic_data["team_b_conference"].dropna()))
        selected_conference = st.selectbox("Select conference",["All conferences"]+conferences)
    with f3:
        conference_relationship = st.selectbox("Conference relationship",["All relationships","Same conference","Different conferences","Unknown"])
    filtered = strategic_data.copy()
    if selected_category != "All strategic opportunities":
        filtered = filtered[filtered["opportunity_category"]==selected_category]
    if selected_conference != "All conferences":
        filtered = filtered[(filtered["team_a_conference"]==selected_conference)|(filtered["team_b_conference"]==selected_conference)]
    if conference_relationship != "All relationships":
        filtered = filtered[filtered["conference_relationship"]==conference_relationship]
    f4,f5,f6 = st.columns(3)
    with f4: minimum_rsi = st.slider("Minimum rivalry strength",0,100,0)
    with f5: minimum_rmi = st.slider("Minimum rivalry momentum",0,100,0)
    with f6: minimum_games = st.slider("Minimum total games",min_value=1,max_value=int(strategic_data["games_played"].max()),value=5)
    filtered = filtered[(filtered["rsi"]>=minimum_rsi)&(filtered["rmi"]>=minimum_rmi)&(filtered["games_played"]>=minimum_games)].copy()
    st.caption(f"{len(filtered):,} matchups satisfy the selected criteria.")
    if filtered.empty:
        st.warning("No matchups satisfy the selected criteria. Adjust the filters to expand your search.")
    else:
        ranking_options = {"Rivalry strength":"rsi","Rivalry momentum":"rmi","Strategic opportunity score":"opportunity_score","Total games":"games_played","Recent games":"recent_games"}
        default_ranking = {"Priority opportunities":"Strategic opportunity score","Established strength":"Rivalry strength","Developing opportunities":"Rivalry momentum","All strategic opportunities":"Rivalry strength"}
        ranking_labels = [label for label in ranking_options if filtered[ranking_options[label]].notna().any()]
        preferred_ranking = default_ranking[selected_category]
        ranking_choice = st.selectbox("Rank opportunities by",ranking_labels,index=ranking_labels.index(preferred_ranking) if preferred_ranking in ranking_labels else 0)
        ranking_column = ranking_options[ranking_choice]
        filtered = filtered.dropna(subset=[ranking_column]).sort_values([ranking_column,"rivalry_id"],ascending=[False,True])
        a,b,c,d = st.columns(4)
        a.metric("Selected matchups",f"{len(filtered):,}")
        b.metric("Average RSI",f"{filtered['rsi'].mean():.2f}")
        c.metric("Average RMI",f"{filtered['rmi'].mean():.2f}")
        d.metric("Total games represented",f"{filtered['games_played'].sum():,}")
        st.subheader("Leading strategic opportunities")
        display_count = st.selectbox("Number of matchups to display",[5,10,15,20,25],index=1)
        top = filtered.head(display_count).copy()
        top["chart_name"] = chart_names(top)
        fig = px.bar(top,x=ranking_column,y="chart_name",color="opportunity_category",color_discrete_map=CATEGORY_COLORS,orientation="h",text=ranking_column,hover_name="matchup_name",hover_data={"rsi":":.2f","rmi":":.2f","games_played":True,"recent_games":True},labels={ranking_column:ranking_choice,"chart_name":"","opportunity_category":"Category"})
        fig.update_traces(texttemplate="%{x:.0f}" if ranking_column in ["games_played","recent_games"] else "%{x:.2f}",textposition="outside",cliponaxis=False,textfont=dict(color="#000000",family=FONT))
        fig.update_layout(height=max(400,36*len(top)+110),yaxis=dict(categoryorder="array",categoryarray=top.chart_name.tolist(),autorange="reversed"),xaxis=dict(range=[0,max(1,top[ranking_column].max()*1.15)]),legend=dict(orientation="h",y=1.04),margin=dict(l=15,r=45,t=65,b=20))
        render_chart(fig)
        st.subheader("Strategic shortlist")
        strategic_table = filtered[["matchup_name","opportunity_category","team_a_conference","team_b_conference","historical_games","recent_games","rsi","rmi","opportunity_score"]].copy()
        strategic_table.columns = ["Matchup","Strategic category","Conference A","Conference B","Games 2017–2021","Games 2022–2026","RSI","RMI","Opportunity Score"]
        strategic_table.insert(0,"Selection rank",range(1,len(strategic_table)+1))
        compact_table(strategic_table,{"RSI":"{:.2f}","RMI":"{:.2f}","Opportunity Score":"{:.2f}"})
        st.caption("Based on past games; confirm future scheduling.")
        st.download_button("Download strategic opportunities",strategic_table.to_csv(index=False),file_name="strategic_opportunities.csv",mime="text/csv")
        st.subheader("Recommended strategic actions")
        recommendations = {"Priority opportunities":"Prioritize these matchups for promotional pilots, featured-game scheduling, sponsorship exploration, and targeted marketing campaigns.","Established strength":"Maintain existing promotional activities and capitalize on sustained competitive strength while monitoring recent momentum.","Developing opportunities":"Explore targeted promotional investments and scheduling opportunities to support matchups with increasing competitive momentum.","All strategic opportunities":"Allocate promotional resources according to rivalry strength, recent development, and the organization's strategic objectives."}
        st.write(recommendations[selected_category])
        st.caption(LIMITATION)
    with st.expander("Understanding the strategic classifications"):
        st.write("Priority: high strength and momentum. Established: high strength, lower momentum. Developing: lower strength, high momentum. Thresholds are the 75th percentiles among jointly scored matchups. Selection rank is within the filtered selection. Opportunity Score is calculated for priority opportunities only. Conference classifications reflect supplied metadata rather than historical membership.")



elif page == "Key Findings":

    st.title("Key Findings")

    st.markdown(
        "**Strategic Business Opportunities in NCAA "
        "Women's Basketball | 2017–2026**"
    )


    # Reusable function for ranking graphs

    def summary_ranking(column, title, color):

        ranked = (
            master
            .dropna(subset=[column])
            .sort_values(column, ascending=False)
            .head(5)
            .copy()
        )

        ranked["chart_name"] = chart_names(ranked)

        fig = px.bar(
            ranked,
            x=column,
            y="chart_name",
            orientation="h",
            text=column,
            hover_name="matchup_name"
        )

        fig.update_traces(
            marker_color=color,
            texttemplate="%{x:.2f}",
            textposition="outside",
            cliponaxis=False,
            textfont=dict(
                family="Times New Roman",
                color="black",
                size=13
            )
        )

        fig.update_layout(
            title=dict(
                text=f"<b>{title}</b>",
                font=dict(
                    family="Times New Roman",
                    size=17,
                    color="black"
                )
            ),
            height=260,
            showlegend=False,
            margin=dict(l=10, r=35, t=45, b=20),
            xaxis=dict(
                range=[0, 110],
                title=None,
                tickvals=[0, 25, 50, 75, 100]
            ),
            yaxis=dict(
                title=None,
                autorange="reversed"
            )
        )

        render_chart(fig)

    # First row of graphs

    left, right = st.columns(2)

    with left:

        summary_ranking(
            "rsi",
            "1. Strongest Rivalries",
            NAVY
        )

    with right:

        summary_ranking(
            "rmi",
            "2. Fastest-Developing Rivalries",
            GRAY
        )

    # Second row of graphs

    left, right = st.columns(2)

    with left:

        joint_data = master.dropna(
            subset=["rsi", "rmi"]
        )

        distribution = (
            joint_data["opportunity_category"]
            .value_counts()
            .rename_axis("Category")
            .reset_index(name="Matchups")
        )

        fig = px.pie(
            distribution,
            names="Category",
            values="Matchups",
            color="Category",
            color_discrete_map=CATEGORY_COLORS,
            hole=0.60
        )

        fig.update_traces(
            textposition="outside",
            textinfo="percent",
            textfont=dict(
                family="Times New Roman",
                color="black",
                size=12
            )
        )

        fig.add_annotation(
            text=f"<b>{len(joint_data):,}</b>",
            x=0.5,
            y=0.5,
            showarrow=False,
            font=dict(
                size=24,
                color="black",
                family="Times New Roman"
            )
        )

        fig.update_layout(
            title=dict(
                text="<b>3. Strategic Opportunity Distribution</b>",
                font=dict(
                    family="Times New Roman",
                    size=17,
                    color="black"
                )
            ),
            height=260,
            margin=dict(l=15, r=15, t=45, b=45),
            legend=dict(
                orientation="h",
                y=-0.10,
                font=dict(size=11)
            )
        )

        render_chart(fig)

    with right:

        summary_ranking(
            "opportunity_score",
            "4. Best Strategic Opportunities",
            GOLD
        )

    # Business takeaway

    st.markdown("### Business Takeaway")

    priority_count = int(
        master["opportunity_score"].notna().sum()
    )

    joint_count = len(joint_data)

    priority_share = (
        priority_count / joint_count * 100
        if joint_count else 0
    )

    st.markdown(
        f"Only **{priority_share:.1f}%** of jointly "
        f"scored matchups qualify as priority "
        f"opportunities. These **{priority_count} "
        f"matchups** represent promising candidates "
        "for targeted sports marketing, sponsorship "
        "exploration, promotional pilots, and "
        "competitive scheduling."
    )

    st.caption(
        "Based on historical games; confirm future "
        "scheduling and financial feasibility. "
        + LIMITATION
    )

elif page == "Methods":
    st.title("Methods")
    st.caption(LIMITATION)
    with st.expander("Key metrics and definitions", expanded=True):
        st.markdown("""
- **Games analyzed:** Number of valid recorded games, 2017–2026.
- **Unique matchups:** Distinct unordered pairs of teams.
- **Seasons analyzed:** Number of observed study seasons.
- **RSI candidates:** Matchups meeting the strength-index eligibility criteria.
- **RMI candidates:** Matchups with at least three games in each five-season period.
- **Rivalry Strength Index (RSI):** Relative score combining continuity (25%), competitiveness (35%) and excitement (40%).
- **Rivalry Momentum Index (RMI):** Relative score combining changes in adjusted encounter frequency (30%), competitive balance (35%) and score closeness (35%).
- **Strategic Opportunity Score:** Geometric mean of RSI and RMI, reported for priority opportunities.
- **Priority opportunities:** Matchups at or above both index thresholds (75th percentiles among jointly scored matchups).
- **Emerging candidates:** Newly observed matchups meeting recurrence, competitiveness and recency criteria.
- **Excitement games:** Games with validated play-by-play records used in the excitement analysis (2020–2026).
- **Historical continuity:** Share of the ten study seasons with an observed encounter.
- **Competitive balance:** One minus the absolute difference in team wins divided by total encounters.
- **Score margin:** Absolute difference in final scores.
- **Lead changes:** Switches between leading teams, ignoring intervening ties.
- **Comeback rate:** Share of games where the eventual winner overcame a deficit of at least ten points.
- **Late-game competitiveness:** Share of valid observations with a margin of five points or fewer near two minutes remaining in regulation.
- **Excitement coverage:** Share of observed games with validated excitement data in the applicable period.
        """)

    # Historical trends and data coverage

    st.subheader("Historical Trends and Data Coverage")

    st.markdown(
        "Explore the evolution of observed games and "
        "the availability of validated excitement data."
    )

    annual_summary = (

        seasonal.groupby("season", as_index=False)

        .agg(
            total_games=("games_played", "sum"),
            excitement_games=("excitement_games", "sum"),
            unique_matchups=("rivalry_id", "nunique")
        )

    )

    annual_summary["excitement_coverage"] = (

        annual_summary["excitement_games"]
        / annual_summary["total_games"] * 100

    )

    # Excitement analysis begins in 2020

    annual_summary.loc[
        annual_summary["season"] < 2020,
        ["excitement_games", "excitement_coverage"]
    ] = np.nan

    chart_col1, chart_col2 = st.container(), st.container()

    with chart_col1:

        fig_games = go.Figure()

        fig_games.add_trace(

            go.Bar(
                x=annual_summary["season"],
                y=annual_summary["total_games"],
                name="Total games",
                marker_color=NAVY
            )

        )

        fig_games.add_trace(

            go.Bar(
                x=annual_summary["season"],
                y=annual_summary["excitement_games"],
                name="Validated excitement games",
                marker_color=GOLD
            )

        )

        fig_games.update_layout(

            title="Annual Game Coverage",
            template="plotly_white",
            barmode="group",
            height=400,
            xaxis_title="Season",
            yaxis_title="Number of games",
            xaxis=dict(dtick=1),
            legend=dict(
                orientation="h",
                y=1.02
            )

        )

        render_chart(fig_games)

    with chart_col2:

        fig_coverage = px.line(

            annual_summary[
                annual_summary["season"] >= 2020
            ],

            x="season",
            y="excitement_coverage",

            markers=True,

            labels={
                "season": "Season",
                "excitement_coverage": "Coverage (%)"
            }

        )

        fig_coverage.update_traces(

            line=dict(
                color=NAVY,
                width=3
            ),

            marker=dict(size=9)

        )

        fig_coverage.update_layout(

            title="Validated Excitement Coverage",
            template="plotly_white",
            height=400,
            xaxis=dict(dtick=1),
            yaxis=dict(
                range=[0, 105],
                ticksuffix="%"
            )

        )

        render_chart(fig_coverage)



    st.info(
        "Changes in recorded game counts may reflect "
        "changes in data coverage, scheduling, or "
        "competition participation."
    )

# 14. Application footer

st.divider()

st.caption(
    "The Business of Rivalries by Jean Fritz Saint Preux " 

)