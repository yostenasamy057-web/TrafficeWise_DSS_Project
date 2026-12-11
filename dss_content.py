"""Static text of Section A (Problem Definition).

PRIMARY SOURCE: "TrafficWise - Problem Definition Document" (final PDF). Text in PROJECT ... CRITERIA is taken from it.
SECONDARY (clearly separated in the UI): notes from the Stage 3 dataset where the dataset models something differently.
"""

PROJECT = "TrafficWise \u2013 Smart Traffic Management System"
SYSTEM_NAME = "TrafficWise DSS"
DOC_TYPE = "Project Problem Definition \u2013 DSS Project 2026\u20132027"
METHODS = "AHP & TOPSIS"
ORGANIZATION = "Urban Traffic & Transportation Authority (Cairo / Alexandria Metropolitan District)"
TEAM = "Alaa Ahmed, Yostina Samy, Haneen Khaled, Mariam Hany, Julia Malak, Marian Samy"

BACKGROUND = [
    "Major metropolitan areas such as Cairo and Alexandria experience severe, recurring traffic congestion across primary "
    "arterial corridors, particularly during daily peak commuting hours. The municipal traffic management authority is "
    "responsible for maintaining smooth mobility, reducing commuter delays, improving road safety, and minimizing vehicle "
    "emissions within a constrained public infrastructure budget.",
    "Currently, traffic intervention strategies are often evaluated through subjective expert judgment or isolated "
    "engineering estimates. Because urban infrastructure projects involve high capital expenditures and long-term "
    "operational trade-offs, relying on intuition rather than structured quantitative evaluation risks misallocating "
    "public funds toward solutions that either fail to relieve bottlenecks or exceed budget and spatial limits.",
]

PROBLEM = (
    "How can the Urban Traffic & Transportation Authority objectively evaluate, prioritize, and select the optimal traffic "
    "congestion mitigation strategy for a high-density urban district from five competing infrastructure and technology "
    "alternatives, given conflicting operational, financial, safety, and environmental criteria?"
)
PROBLEM_DETAIL = (
    "Each candidate intervention presents distinct operational trade-offs. For instance, retiming traffic signals requires "
    "relatively low capital investment but may yield limited capacity gains under extreme saturation. Conversely, "
    "constructing alternative routes or expanding road lanes can substantially reduce congestion, yet both demand high "
    "financial budgets, available urban land, and extended construction timelines. TrafficWise resolves this complexity by "
    "replacing ad-hoc decision-making with a data-driven Multi-Criteria Decision-Making (MCDM) system."
)

OBJECTIVES = [
    ("Standardize Strategy Evaluation", "Define clear operational scopes for five distinct traffic management alternatives "
     "to ensure a fair, apples-to-apples comparison."),
    ("Quantify Stakeholder Priorities", "Capture the relative importance of conflicting evaluation criteria (cost, congestion "
     "relief, travel time, safety, and environmental impact) using structured pairwise comparisons."),
    ("Rank & Recommend Optimal Solutions", "Evaluate candidate strategies mathematically against ideal and anti-ideal "
     "performance benchmarks to identify the most effective strategy."),
    ("Deliver an Interactive DSS Application", "Build an interactive software tool allowing decision-makers to adjust criteria "
     "weights, update alternative performance data, recalculate rankings dynamically, and inspect sensitivity across methods."),
]

# From the Problem Definition (section 4)
ALTERNATIVES = {
    "A": dict(
        description="Optimizing signal phase splits, cycle lengths, and corridor green-wave offsets across key urban "
                    "intersections to improve traffic flow efficiency using existing roadway infrastructure.",
        advantages="Low capital investment and rapid deployment without land acquisition.",
        limitations="Yields limited capacity gains under extreme saturation.",
        dataset_note="The Stage 3 dataset costs this as adaptive signal control on 12 intersections of a 10 km corridor, "
                     "including central control and communications (effects based on US DOT evidence plus team assumptions)."),
    "B": dict(
        description="Developing new secondary bypass roads, connector links, or parallel diversion corridors to redistribute "
                    "peak-hour traffic volumes away from saturated primary arterials.",
        advantages="Substantially reduces main-corridor congestion and network bottlenecks.",
        limitations="Demands high financial budgets, available urban land, and extended construction timelines.",
        dataset_note="DIFFERENCE: the Stage 3 dataset models this alternative as diversion onto existing parallel roads using "
                     "dynamic message signs, signage, road marking and minor junction works (no new roads). It is therefore the "
                     "cheapest alternative in the dataset, which differs from the 'high financial budgets' described above. "
                     "The dataset values are used unchanged."),
    "C": dict(
        description="Widening existing congested arterial roadways by adding physical travel lanes and expanding intersection "
                    "approach capacity to accommodate higher vehicle throughput.",
        advantages="Directly increases physical corridor capacity and relieves peak queues.",
        limitations="Requires high capital expenditure, right-of-way land availability, and long construction timelines.",
        dataset_note="The dataset models one added lane per direction over 10 km, costed from a real Cairo Ring Road widening "
                     "project, with induced demand (elasticity 1.04) absorbing most of the capacity gain."),
    "D": dict(
        description="Allocating exclusive lanes for public transit buses to improve transit speed, encourage modal shift, and "
                    "reduce private car volume.",
        advantages="High environmental and public transit gain; encourages modal shift.",
        limitations="Reduces roadway lanes available to private cars.",
        dataset_note="The dataset models a BRT-based dedicated bus-lane package (stations and electric buses included); its "
                     "cost per km is an estimate because sources disagree on the phase-one length."),
    "E": dict(
        description="Deploying IoT road sensors, CCTV analytics, and centralized dashboards exclusively for real-time traffic "
                    "surveillance, congestion detection, and incident/accident detection (without direct physical or "
                    "automated signal actuation).",
        advantages="High situational awareness and rapid incident detection.",
        limitations="No direct physical capacity expansion or automated signal control.",
        dataset_note="Consistent with the dataset: monitoring only, costed from Egyptian ITS figures; effects are projections."),
}

# From the Problem Definition (section 5): goal and measurement text
CRITERIA_TEXT = {
    "C1": "Total upfront capital expenditure, infrastructure construction, hardware installation, and initial deployment cost.",
    "C2": "Expected percentage reduction in peak-hour vehicle queue length and intersection saturation levels.",
    "C3": "Average commuter transit duration across the target corridor during peak hours (in minutes or delay index).",
    "C4": "Standardized Safety Score (1\u201310 scale) evaluating overall road protection, accident prevention, conflict-point "
          "reduction, and incident response effectiveness (1 = minimal safety improvement, 10 = maximum road safety level).",
    "C5": "Net positive environmental score reflecting reductions in CO\u2082 emissions, idle fuel burn, and urban noise pollution.",
}
# How the application / Stage 3 dataset measures each criterion
CRITERIA_APP = {
    "C1": "EGP (shown as million EGP in the input table)",
    "C2": "% reduction (dataset value)",
    "C3": "Minutes (the dataset does not use a delay index)",
    "C4": "Score 1\u201310",
    "C5": "% CO\u2082 emission reduction",
}
WORDING_NOTE = (
    "The Problem Definition describes Environmental Impact as a net environmental score covering CO\u2082 emissions, idle fuel "
    "burn and noise, whereas the Stage 3 dataset measures it only as the percentage of CO\u2082 emission reduction. The "
    "application uses the dataset's specific measurement (CO\u2082 Emission Reduction, %) and does not change the underlying "
    "data. Likewise, Traffic Reduction is stored as a percentage reduction and Travel Time in minutes."
)
NAMING_NOTE = (
    "Alternative and criterion names follow the final Problem Definition. The Stage 3 dataset and Stage 5 results label the "
    "alternatives A = Smart Traffic Lights, B = Alternative Routes, C = Road Expansion, D = BRT-Based Dedicated Bus Lanes "
    "Package, E = Smart Traffic Monitoring. Data and calculations are unchanged."
)
DATA_NOTE = (
    "Data status: the project's values are literature-informed estimates and team assumptions for a hypothetical 10 km, "
    "12-intersection corridor (baseline peak travel time 35 min), not field measurements. Costs of C, D and E use real "
    "Egyptian project figures scaled to 10 km; costs of A and B use foreign unit costs \u00d7 an assumed exchange rate; many "
    "effect sizes and all safety scores are assumptions or projections. See provenance in section B."
)

METHODOLOGY = [
    ("Step 1 \u2013 AHP (criteria weighting)", "Structured pairwise comparisons (1\u20139 Saaty scale) across the five criteria "
     "derive the relative criteria weights and verify judgment consistency via the Consistency Ratio (CR < 0.10)."),
    ("Step 2 \u2013 TOPSIS (alternative ranking)", "The validated AHP weights are applied to normalize and score alternatives "
     "A\u2013E, ranking them by their Euclidean distance from the Positive Ideal Solution (A\u207a) and the Negative Ideal "
     "Solution (A\u207b)."),
]
