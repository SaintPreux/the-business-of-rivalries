
# The Business of Rivalries

### A Data-Driven Strategic Intelligence Dashboard for NCAA Women's Basketball (2017–2026)

An interactive data intelligence dashboard exploring the business and strategic value of NCAA Women's Basketball rivalries (2017–2026) for the Purdue University Love Data Week 2027.

[![Live Dashboard](https://img.shields.io/badge/Live-Dashboard-success)](https://the-business-of-rivalries.streamlit.app/)
![Python](https://img.shields.io/badge/Python-3776AB)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B)
![DuckDB](https://img.shields.io/badge/DuckDB-FFF000)
![Plotly](https://img.shields.io/badge/Plotly-3F4F75)

## Live Dashboard

**[Explore the interactive dashboard](https://the-business-of-rivalries.streamlit.app/)**

## Project Overview

The Business of Rivalries is an interactive sports analytics and decision-support platform designed to identify, evaluate, and prioritize existing and emerging rivalries in NCAA women's basketball.

The project integrates historical game records, competitive performance, game excitement, and rivalry development to identify strategic opportunities for sports marketing, event promotion, and competitive scheduling.

Rather than relying exclusively on traditionally recognized rivalries, this project uses a quantitative framework to investigate which matchups demonstrate strong competitive characteristics and emerging strategic potential.

## Research Question

Which existing and emerging rivalries offer the greatest strategic opportunities for sports marketing, event promotion, and competitive scheduling?

## Project Objectives

- Quantify rivalry strength using historical and competitive indicators.
- Evaluate changes in rivalry momentum over time.
- Identify emerging and potentially underrecognized rivalries.
- Examine relationships between teams through network analysis.
- Translate sports analytics into actionable strategic recommendations.
- Assess the sensitivity of rivalry rankings to alternative analytical assumptions.

## Analytical Framework

The project integrates several complementary analytical components.

| Component | Purpose |
|---|---|
| Rivalry Strength Index (RSI) | Quantifies established rivalry strength. |
| Rivalry Momentum Index (RMI) | Evaluates recent rivalry development. |
| Strategic Opportunity Score | Prioritizes matchups using rivalry strength and momentum. |
| Network Analysis | Examines structural relationships among competing teams. |
| Sensitivity Analysis | Evaluates the robustness of rivalry rankings. |
| Emerging Rivalry Analysis | Identifies matchups with developing strategic potential. |

The analytical framework combines descriptive statistics, composite indicators, temporal comparisons, network analysis, and interactive visualization.

## Dashboard Features

| Section | Description |
|---|---|
| Executive Overview | Summary indicators and prioritized strategic opportunities. |
| Key Findings | Major analytical results and visual interpretations. |
| Rivalry Explorer | Interactive investigation of individual matchups, historical performance, and rivalry indicators. |
| Strategic Opportunities | Identification and comparison of established and emerging opportunities. |
| Methods | Documentation of the analytical framework, methodological assumptions, and sensitivity analysis. |

## Data

The analysis covers NCAA women's basketball records from 2017 to 2026.

The analytical datasets incorporate:

- Game-level records
- Play-by-play information
- Team and conference metadata
- Historical matchup characteristics
- Seasonal rivalry indicators
- Network relationships

The dashboard uses processed Parquet datasets to reduce storage requirements and improve computational efficiency.

The original large-scale datasets are not included in this repository.

## Technology Stack

| Technology | Application |
|---|---|
| Python | Data processing and application development |
| Pandas | Data manipulation and analysis |
| NumPy | Numerical computation |
| DuckDB | Analytical database queries |
| Apache Parquet | Efficient data storage |
| Plotly | Interactive data visualization |
| NetworkX | Network analysis |
| Streamlit | Interactive dashboard development |
| GitHub | Version control and project hosting |
| Streamlit Community Cloud | Web application deployment |

## Repository Structure

    the-business-of-rivalries/
    ├── app.py
    ├── requirements.txt
    ├── README.md
    └── data/
        ├── dashboard_master.parquet
        ├── dashboard_seasonal.parquet
        ├── emerging_rivalry_watchlist.parquet
        ├── rivalry_network_components.parquet
        ├── rivalry_network_edges.parquet
        ├── rivalry_network_nodes.parquet
        ├── rsi_quality_sensitivity.parquet
        ├── rsi_sensitivity.parquet
        └── teams_metadata_raw.parquet

## Run Locally

Clone the repository:

    git clone https://github.com/SaintPreux/the-business-of-rivalries.git

Navigate to the project directory:

    cd the-business-of-rivalries

Install the required dependencies:

    python -m pip install -r requirements.txt

Launch the dashboard:

    python -m streamlit run app.py

## Practical Applications

The analytical framework can support:

- Athletic departments
- Sports marketing professionals
- Event organizers
- Conference administrators
- Sports media organizations
- Researchers and sports analysts

Potential applications include featured-game selection, promotional campaigns, competitive scheduling, audience development, and preliminary sponsorship opportunity assessment.

## Limitations

The rivalry indicators measure competitive and strategic characteristics rather than directly observed commercial value.

The opportunity scores should not be interpreted as estimates of revenue, profitability, ticket demand, television viewership, or sponsorship returns.

Additional financial and audience data would be necessary to validate the commercial potential of identified opportunities.

The results are intended to support strategic decision-making rather than replace managerial judgment.

## Author

**Jean Fritz Saint Preux**

Ph.D. Student — Natural Resources Economics and Policy  
Department of Forestry and Natural Resources  
Purdue University, West Lafayette, Indiana, USA

[GitHub Profile](https://github.com/SaintPreux)

## Acknowledgments

Developed for Purdue University's Love Data Week 2027. 

## Project Status

Dashboard developed, tested, and publicly deployed.

**From sports data to strategic decisions.**
