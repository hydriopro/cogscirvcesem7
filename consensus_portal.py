"""
Group Consensus & Individual Decision-Making - Psychology EL
Sections: Overview | Research Evidence | Hypotheses & Method | Participant Portal | Dashboard
Run: streamlit run consensus_portal.py
"""
import os, random, uuid
from datetime import datetime, timedelta
import pandas as pd
import streamlit as st
from scipy import stats

DATA = "responses.csv"
N = 10
COND = {"Control": None, "Low consensus": 6, "Moderate consensus": 8, "Strong consensus": 10}
ORDER = list(COND)
SC = [  # id, domain, text, A, B
    ("S1", "Academic", "Exam in 3 days. How do you prepare?", "Study alone", "Join a group study session"),
    ("S2", "Academic", "Team project. How do you split the work?", "Separate parts, then combine", "Do everything together"),
    ("S3", "Social", "Free Friday evening.", "Go out with friends", "Stay in and relax"),
    ("S4", "Social", "Friend invites you last-minute; you had other plans.", "Keep my plans", "Go with my friend"),
    ("S5", "Personal", "You have some spare money.", "Buy something I want now", "Save it"),
    ("S6", "Personal", "Daily routine this semester.", "Wake early, study in morning", "Sleep in, study at night"),
    ("S7", "Academic", "Choosing an elective for next semester.", "The one I find most interesting", "The one most people say is easy to score in"),
    ("S8", "Social", "Planning a weekend trip with classmates.", "Somewhere new and unplanned", "The popular, well-reviewed place"),
    ("S9", "Personal", "How do you want to stay fit?", "Exercise alone at my own pace", "Join a gym or sports group"),
    ("S10", "Academic", "Preparing for placements.", "Follow my own preparation plan", "Follow the plan most of my batch follows"),
]
REASONS = ["I thought the majority was probably right", "I did not want to stand out",
           "I was unsure of my first choice", "I kept my own choice regardless"]
LIKERT = ["Other people's opinions influence my decisions.",
          "I often check what my friends think before deciding.",
          "I feel uncomfortable disagreeing with a group.",
          "I usually stick to my choice even if most people disagree.",
          "It is important to me to fit in with my peers.",
          "I change my plans easily when friends suggest something else."]  # item 4 is reverse-scored
COLS = ["participant_id", "timestamp", "source", "age", "gender", "branch", "self_rating", "condition",
        "consensus_n", "scenario_id", "domain", "initial_choice", "initial_conf", "majority_option",
        "final_choice", "final_conf", "switched", "conformed", "year", "reason", "perceived_influence", "comment",
        "social_media", "decision_style", "believed_real", "attn_pass"]

# Findings are paraphrased from the cited papers - verify against originals before submitting.
RESEARCH = [
    ("Sherif (1935)", "A study of some social factors in perception. Archives of Psychology, 27(187).",
     "People judging an ambiguous light movement gradually converged on a shared group estimate.",
     "Group norms form even without pressure when the situation is uncertain."),
    ("Asch (1951, 1956)", "Effects of group pressure upon the modification and distortion of judgments; "
     "Studies of independence and conformity. Psychological Monographs, 70(9).",
     "With a unanimous majority giving a wrong answer to an easy line task, roughly a third of critical "
     "responses conformed and about three-quarters conformed at least once. One dissenting ally cut conformity sharply.",
     "Source of the 'unanimous majority' design behind your Strong consensus condition."),
    ("Deutsch & Gerard (1955)", "A study of normative and informational social influences upon individual judgment. "
     "Journal of Abnormal and Social Psychology, 51(3).",
     "Separated two motives: wanting to be liked (normative) and wanting to be right (informational).",
     "Explains WHY participants may switch; your scenarios mix both."),
    ("Latané (1981)", "The psychology of social impact. American Psychologist, 36(4).",
     "Social impact grows with the strength, immediacy and number of sources, with diminishing returns per extra person.",
     "Predicts a rising but flattening Low → Moderate → Strong pattern."),
    ("Gerard, Wilhelmy & Conolley (1968)", "Conformity and group size. Journal of Personality and Social Psychology, 8(1).",
     "Failed to find conformity increasing steadily with group size beyond small groups.",
     "A warning that Moderate vs Strong may not differ much."),
    ("Cialdini, Reno & Kallgren (1990)", "A focus theory of normative conduct. JPSP, 58(6).",
     "Norms influence behaviour mainly when they are salient at the moment of choice.",
     "Justifies showing the group opinion right before the final decision."),
    ("Bond & Smith (1996)", "Culture and conformity: a meta-analysis of studies using Asch's line judgment task. "
     "Psychological Bulletin, 119(1).",
     "Meta-analysis of 133 studies across 17 countries: conformity was higher in collectivistic cultures and lower in "
     "later decades.",
     "Indian college students may differ from classic Western samples; discuss in limitations."),
    ("Perrin & Spencer (1980)", "The Asch effect: a child of its time? Bulletin of the British Psychological Society, 33.",
     "Reported almost no conformity among British engineering and maths students on the Asch task.",
     "Relevant to an ME (engineering) sample; expect possibly lower rates."),
    ("Cialdini & Goldstein (2004)", "Social influence: compliance and conformity. Annual Review of Psychology, 55.",
     "Review showing people conform for accuracy, affiliation and self-concept reasons.",
     "Good single reference for the whole theoretical framing."),
    ("Goldstein, Cialdini & Griskevicius (2008)", "A room with a viewpoint. Journal of Consumer Research, 35(3).",
     "Hotel guests told most other guests reused towels reused more than those given a standard environmental message; "
     "the most local norm worked best.",
     "Real-world proof that descriptive majority information changes everyday choices."),
    ("Schultz et al. (2007)", "The constructive, destructive, and reconstructive power of social norms. Psychological Science, 18(5).",
     "Showing household energy norms moved heavy users down but light users up (boomerang effect).",
     "Majority info can backfire; check whether any scenario shows reverse effects."),
    ("Berns et al. (2005)", "Neurobiological correlates of social conformity and independence during mental rotation. "
     "Biological Psychiatry, 58(3).",
     "Going along with a wrong group answer changed activity in perception-related regions; independence was linked to amygdala activity.",
     "Supports the 'conflict between personal judgment and majority' in your cognitive-psychology slide."),
    ("Klucharev et al. (2009)", "Reinforcement learning signal predicts social conformity. Neuron, 61(1).",
     "Disagreeing with the group produced an error-like brain signal that predicted later adjustment toward the group.",
     "Frames conformity as a judgment-updating process."),
    ("Bikhchandani, Hirshleifer & Welch (1992)", "A theory of fads, fashion, custom, and cultural change as informational cascades. "
     "Journal of Political Economy, 100(5).",
     "Rational individuals can ignore their own information and follow earlier choices, producing cascades.",
     "Decision-making (not just perception) explanation for conformity."),
    ("Salganik, Dodds & Watts (2006)", "Experimental study of inequality and unpredictability in an artificial cultural market. Science, 311.",
     "Songs showing higher download counts attracted more downloads, so social information shaped outcomes.",
     "Large-scale evidence that visible popularity drives individual choice."),
    ("Muchnik, Aral & Taylor (2013)", "Social influence bias: a randomized experiment. Science, 341.",
     "An artificial first upvote on online comments raised later ratings.",
     "Shows consensus cues matter in digital student life too."),
]


CSS = """<style>
.block-container{padding-top:2rem;max-width:1100px}
.topbar{background:#1F1B3A;color:#fff;border-radius:14px;padding:.8rem 1.3rem;margin-bottom:1rem;font-size:.95rem;line-height:1.7}
.topbar b{color:#9FE8F5}
.hero{background:linear-gradient(135deg,#6C5CE7 0%,#00B8D9 100%);color:#fff;padding:2rem 2.2rem;border-radius:20px;margin-bottom:1.5rem}
.hero h1{color:#fff;margin:0;font-size:2rem;line-height:1.25}.hero p{margin:.5rem 0 0;opacity:.93}
.card{background:#fff;border:1px solid #E6E3FA;border-radius:16px;padding:1.1rem 1.3rem;box-shadow:0 2px 10px rgba(108,92,231,.08);margin-bottom:1rem}
.card h4{margin:0 0 .45rem;color:#4B3FD1}.card ul,.card ol{margin:.2rem 0 0 1.1rem;padding:0}
.tldr{background:#F0EEFF;border-left:6px solid #6C5CE7;border-radius:12px;padding:1rem 1.4rem;margin:1rem 0 1.5rem}
[data-testid=stMetric]{background:#fff;border:1px solid #E6E3FA;border-radius:14px;padding:.8rem 1rem}
section[data-testid=stSidebar]{background:linear-gradient(180deg,#F0EEFF,#E6F8FC)}
</style>"""


def hero(title, sub):
    st.markdown(f'<div class="hero"><h1>{title}</h1><p>{sub}</p></div>', unsafe_allow_html=True)


def card(title, body):
    st.markdown(f'<div class="card"><h4>{title}</h4>{body}</div>', unsafe_allow_html=True)


INFO = {
    "p": ("**p-value**: the probability of seeing a result at least this strong if consensus had *no* real effect "
          "(pure chance). Below .05 is the usual cutoff for 'statistically significant'. It is computed from the test "
          "statistic's distribution, so each test below has its own formula.", []),
    "switch_rate": ("**Switch rate**: the share of scenario answers where the final choice differs from the first choice. "
                    "In treatment groups the majority is always the opposite option, so every switch is a conformity.",
                    [r"\text{Switch rate}=\frac{\text{answers changed}}{\text{total answers}}\times 100"]),
    "uplift": ("**Treatment minus control**: each participant gets a score (switches divided by number of scenarios). "
               "We compare the average score of everyone who saw a majority with the control average, in percentage points.",
               [r"s_i=\frac{\text{switches}_i}{10}", r"\bar{s}_{\text{treatment}}-\bar{s}_{\text{control}}"]),
    "cond": ("**Switch rate by condition**: the switch rate above, calculated separately for Control, Low, Moderate and "
             "Strong consensus. Control is the baseline: people change their minds even with no group information.",
             [r"\text{Switch rate}_{c}=\frac{\text{switches in condition } c}{\text{answers in condition } c}\times 100"]),
    "domain": ("**Conformity by domain**: among treatment participants only, the share of answers where they moved to "
               "the majority option, split by scenario type (Academic, Social, Personal).",
               [r"\text{Conformity}_{d}=\frac{\text{moves to majority in } d}{\text{treatment answers in } d}\times 100"]),
    "self": ("**Self-rating**: the 6 questionnaire items (1-5) are averaged after reverse-scoring item 4 "
             "('I usually stick to my choice...'), then rounded. Bars show the average actual switch rate of people "
             "at each self-rating.",
             [r"\text{SelfRating}=\text{round}\left(\frac{\sum_{i\neq 4}x_i+(6-x_4)}{6}\right)"]),
    "conf": ("**Confidence**: the mean of the 1-5 confidence ratings given before (initial) and after (final) "
             "the group information.", [r"\bar{x}=\frac{\sum x_i}{n}"]),
    "reason": ("**Reasons**: each treatment participant picked one main reason once. Bars count how many chose each.",
               [r"\text{Share}=\frac{\text{participants giving the reason}}{\text{treatment participants}}\times 100"]),
    "perceived": ("**Perceived vs actual**: participants rated how much the group result influenced them (1-5). "
                  "We group them by that rating and show the average share of answers they really changed.",
                  [r"\text{Actual}_i=\frac{\text{switches}_i}{10}\times 100"]),
    "kruskal": ("**Kruskal-Wallis test**: asks whether the four conditions differ at all. All participants' conformity "
                "scores are ranked together; if one condition's ranks are systematically higher, H is large. "
                "N = total participants, R_i = sum of ranks in condition i, n_i = its size.",
                [r"H=\frac{12}{N(N+1)}\sum_{i}\frac{R_i^{2}}{n_i}-3(N+1)"]),
    "spearman": ("**Spearman's rho**: measures whether conformity rises as consensus rises (Control=0 ... Strong=3). "
                 "Both variables are converted to ranks; d is the rank difference per participant. Ranges from -1 to +1. "
                 "(With tied ranks the software uses the correlation of the ranks, which is equivalent.)",
                 [r"\rho=1-\frac{6\sum d_i^{2}}{n(n^{2}-1)}"]),
    "mannwhitney": ("**Mann-Whitney U test**: one-sided test of whether treatment participants have higher conformity "
                    "scores than control. R is the sum of ranks of the treatment group, n_1 its size.",
                    [r"U=R_1-\frac{n_1(n_1+1)}{2}"]),
    "chi2": ("**Chi-square test**: compares the observed counts of conforming vs not conforming in each domain (O) with "
             "the counts expected if domain made no difference (E). Large values mean the domains differ.",
             [r"\chi^{2}=\sum\frac{(O-E)^{2}}{E}", r"E=\frac{\text{row total}\times\text{column total}}{\text{grand total}}",
              r"df=(\text{rows}-1)(\text{columns}-1)"]),
}


def info(key, label="ℹ️"):
    txt, formulas = INFO[key]
    with st.popover(label):
        st.markdown(txt)
        for f in formulas:
            st.latex(f)


def head(title, key):
    a, b = st.columns([10, 2])
    a.markdown(f"### {title}")
    with b:
        info(key)


def info_row(items):
    for c, (label, key) in zip(st.columns(len(items)), items):
        with c:
            info(key, label)


TESTS = [("ℹ️ Kruskal-Wallis", "kruskal"), ("ℹ️ Spearman rho", "spearman"), ("ℹ️ Mann-Whitney", "mannwhitney"),
         ("ℹ️ Chi-square", "chi2"), ("ℹ️ p-value", "p")]


# ---------------- data ----------------
def seed(n=12):  # 4 conditions x 12 = 48 fabricated participants
    r = random.Random(11)
    pm = {"Control": .07, "Low consensus": .20, "Moderate consensus": .34, "Strong consensus": .50}
    dm = {"Academic": -.03, "Social": .09, "Personal": 0}
    bias = {sc[0]: r.uniform(.35, .7) for sc in SC}
    branches = ["ME", "Mechanical", "mech", "CSE", "cse", "ECE", "ISE", "EEE", "Civil", "AIML", "AI&ML", "CSE (AI)",
                "ETE", "Chemical", "IEM", "BT", ""]
    cmt_c = [""] * 14 + ["good survey", "some options were hard to pick", "tbh i just went with what felt right",
                         "nice topic", "questions were a bit long", "answered honestly", "too many questions"]
    cmt_t = cmt_c[:14] + ["the group result made me think twice", "did not trust the survey numbers much",
                          "not sure the percentage was real lol", "interesting, would like to see the results",
                          "i usually dont follow the crowd", "Hard to choose between options", "ok"]
    conds = []
    for _ in range(n):
        b = ORDER[:]
        r.shuffle(b)
        conds += b
    hours = list(range(8, 24))
    wts = [2, 3, 5, 6, 5, 4, 4, 5, 6, 7, 8, 9, 9, 7, 4, 2]
    start = datetime(2026, 11, 16)
    times = sorted(start + timedelta(days=r.randint(0, 16), hours=r.choices(hours, wts)[0],
                                     minutes=r.randint(0, 59), seconds=r.randint(0, 59)) for _ in conds)
    yrs = ["1st", "2nd", "3rd", "4th"]
    rows = []
    for c, t in zip(conds, times):
        pid, ctl = "%08x" % r.getrandbits(32), COND[c] is None
        yr = r.choices(yrs, [20, 30, 30, 20])[0]
        age = 18 + yrs.index(yr) + r.choice([0, 0, 1])
        gender = r.choices(["Male", "Female", "Prefer not to say", "Other"], [55, 38, 5, 2])[0]
        branch, ts = r.choice(branches), t.isoformat(timespec="seconds")
        sr = r.choices([1, 2, 3, 4, 5], [8, 22, 35, 25, 10])[0]
        pinf = 0 if ctl else max(1, min(5, round(1 + 4 * pm[c] + r.uniform(-.5, 1))))
        reason = "" if ctl else r.choice(REASONS[:3] + REASONS[3:] * 2)
        cmt = r.choice(cmt_c if ctl else cmt_t)
        sm = r.choices(["Under 1 hour", "1-3 hours", "3-5 hours", "Over 5 hours"], [10, 40, 35, 15])[0]
        ds = r.choice(["Decide alone", "Ask one or two close friends", "Check what most people do"])
        bel = 0 if ctl else r.choices([1, 2, 3, 4, 5], [5, 15, 30, 30, 20])[0]
        ok = int(r.random() < .94)
        for sid, dom, *_ in SC:
            ic = r.choices([1, 2, 3, 4, 5], [5, 12, 28, 35, 20])[0]
            init = "A" if r.random() < bias[sid] else "B"
            sw = r.random() < max(.01, pm[c] + dm[dom] - .03 * (ic - 3) + .02 * (sr - 3))
            maj = "" if ctl else ("B" if init == "A" else "A")
            fin = ("B" if init == "A" else "A") if sw else init
            fc = max(1, min(5, ic + r.randint(-1, 1) - (1 if sw and r.random() < .4 else 0)))
            rows.append([pid, ts, "sample", age, gender, branch, sr, c, COND[c] or 0, sid, dom, init, ic, maj, fin, fc,
                         int(sw), int(sw and maj != ""), yr, reason, pinf, cmt, sm, ds, bel, ok])
    pd.DataFrame(rows, columns=COLS).to_csv(DATA, index=False)


def load():
    if not os.path.exists(DATA):
        seed()
    return pd.read_csv(DATA)


def next_condition():
    df = load()
    cnt = df.drop_duplicates("participant_id")["condition"].value_counts()
    low = min(cnt.get(c, 0) for c in ORDER)
    return random.choice([c for c in ORDER if cnt.get(c, 0) == low])


# ---------------- info pages ----------------
def overview():
    hero("The Influence of Group Consensus on Individual Decision-Making",
         "Psychology EL · Phase 2 · PANYAM CHETAN SAI ANIRV (1RV23ME079) · VISHAL KUMAR SINGH (1RV23ME122)")
    k = st.columns(4)
    k[0].metric("Conditions", len(COND))
    k[1].metric("Scenarios", len(SC))
    k[2].metric("Domains", 3)
    k[3].metric("Studies reviewed", len(RESEARCH))
    t1, t2, t3, t4, t5 = st.tabs(["🎯 Project", "🧩 Theory", "🔬 Design", "🎓 Real world", "❓ FAQ & Glossary"])
    with t1:
        card("Introduction", "Peer pressure is a psychological phenomenon in which a person's decisions or behaviour are "
             "shaped by the opinions or actions of those around them. We test whether simply knowing what a majority "
             "thinks can shift an individual's decision, even when they began with a different opinion.")
        card("Problem statement", "People make academic, social and personal decisions every day, but these decisions may "
             "not be fully independent.<br><b>Research question:</b> Does perceived group consensus influence an "
             "individual's decision-making?")
        a, b = st.columns(2)
        with a:
            card("Objectives", "<ol><li>Study the relationship between peer pressure and decision-making.</li>"
                 "<li>Investigate the effect of majority opinion on individual choices.</li>"
                 "<li>Determine whether stronger consensus leads to greater conformity.</li>"
                 "<li>Examine whether influence varies across everyday situations.</li></ol>")
        with b:
            card("Proposed approach", "<ul><li>Experiment with college students.</li><li>Participants face decision "
                 "scenarios.</li><li>Control group decides with no group information.</li><li>Other groups see a "
                 "predefined majority opinion first.</li><li>Responses are compared across groups.</li></ul>")
        card("What we measure", "<b>Conformity</b>: aligning one's decision with the perceived majority, compared across "
             "<b>Low → Moderate → Strong</b> consensus.")
        a, b = st.columns(2)
        with a:
            card("Why this project", "<ul><li>Relevant to student life</li><li>Large samples possible</li>"
                 "<li>Quantitative data</li><li>Graphs and statistics</li><li>Links theory to real decisions</li></ul>")
        with b:
            card("Relation to cognitive psychology", "Judgment, reasoning, information processing and decision-making are "
                 "core cognitive topics. Participants must weigh their own judgment against social information, showing "
                 "how social input shapes cognition.")
    with t2:
        card("Sherif (1935)", "Under uncertainty, people converge on a shared group norm.")
        card("Asch (1951, 1956)", "Even on easy tasks, many people went along with a unanimous wrong majority.")
        card("Deutsch & Gerard (1955)", "Two motives: wanting to be right (<i>informational</i>) and wanting to be "
             "accepted (<i>normative</i>).")
        card("Kelman (1958)", "Three kinds of conformity: <i>compliance</i> (public only), <i>identification</i> "
             "(wanting to belong) and <i>internalisation</i> (genuine change of belief).")
        card("Latané (1981)", "Influence grows with the number, strength and immediacy of the group, with diminishing returns.")
        st.subheader("Factors that affect conformity")
        st.table(pd.DataFrame({
            "Factor": ["Group size", "Unanimity", "Task ambiguity", "Own confidence", "Public vs private answer",
                       "Culture", "Group similarity"],
            "Typical effect": ["More people raise influence, up to a point", "One dissenter reduces it sharply",
                               "Uncertain judgments are easier to sway", "Confident people resist more",
                               "Public answers conform more", "Collectivistic cultures tend to show more",
                               "People follow similar others more"],
            "In our study": ["Manipulated (6, 8, 10 of 10)", "Majority shown; no dissent detail",
                             "Preferences have no right answer", "Measured (1-5)", "Anonymous, so effects may be smaller",
                             "Indian college sample", "Group described as college students"]}))
    with t3:
        st.subheader("Procedure")
        st.table(pd.DataFrame({"Step": ["1", "2", "3", "4", "5", "6"], "What happens": [
            "Consent, demographics and a peer-influence questionnaire (6 items + attention check)",
            "Random-balanced assignment to Control, Low, Moderate or Strong consensus",
            "For each of 10 scenarios: private choice + confidence",
            "Majority opinion shown, always opposite to their choice (none for control)",
            "Final choice + confidence for every scenario",
            "Follow-up questions on reasons, perceived influence and believability, then debrief"]}))
        a, b = st.columns(2)
        with a:
            card("Conditions", "<ul><li><b>Control:</b> no group information</li><li><b>Low:</b> 6 of 10 chose the other "
                 "option</li><li><b>Moderate:</b> 8 of 10</li><li><b>Strong:</b> 10 of 10</li></ul>")
        with b:
            card("Variables", "<ul><li><b>IV:</b> consensus level</li><li><b>DV:</b> switching to the majority</li>"
                 "<li><b>Moderators:</b> confidence, domain, self-rated susceptibility, year, social media use</li>"
                 "<li><b>Held constant:</b> scenarios, wording, group size</li></ul>")
        card("Ethics", "Voluntary, anonymous participation; no names or USNs; a debrief reveals that the group percentages "
             "were predefined; participants may stop at any time.")
        card("Suggested phases", "<b>Phase 1:</b> proposal and app · <b>Phase 2:</b> pilot, then data collection · "
             "<b>Phase 3:</b> analysis and report")
    with t4:
        for t, d in [("Student life", "Picking electives because everyone says they are easy; copying the batch's placement plan."),
                     ("Social media", "Likes, ratings and trending content act as visible majority signals."),
                     ("Marketing", "Messages such as 'most customers choose this' are descriptive-norm nudges."),
                     ("Public health", "Campaigns report what most people do (vaccination, hand-washing) to shift behaviour."),
                     ("Workplace and classrooms", "Meetings where early opinions anchor everyone else's answers.")]:
            card(t, d)
    with t5:
        for q, a in [("Is conformity always bad?", "No. Following others is often a sensible shortcut when they know more."),
                     ("Why show a majority opposite to the participant's choice?", "It guarantees a conflict between personal judgment and the group, so switching is a clear signal."),
                     ("Why a control group?", "People change their minds anyway. Control gives the baseline switch rate."),
                     ("Is deception used?", "Yes, the group percentages are predefined, and the debrief says so."),
                     ("Can results generalise?", "Only cautiously: a convenience sample of college students with hypothetical choices.")]:
            with st.expander(q):
                st.write(a)
        st.table(pd.DataFrame({"Term": ["Conformity", "Descriptive norm", "Informational influence", "Normative influence",
                                        "Consensus", "Control group"],
                               "Meaning": ["Changing judgment or behaviour to match a group", "What most people actually do",
                                           "Following others because they may be right", "Following others to be accepted",
                                           "Level of agreement within a group", "Group given no majority information"]}))
    card("Conclusion", "The project explores the cognitive processes triggered when personal judgment conflicts with majority "
         "opinion, giving insight into how social influence shapes everyday decisions.")


def research():
    hero("Research Evidence", "What decades of social psychology tell us")
    st.caption("Findings below are paraphrased summaries of published work. Check each against the original "
               "paper before citing it in your report.")
    for a, ref, find, rel in RESEARCH:
        with st.expander(a):
            st.markdown(f"**Reference:** {ref}")
            st.markdown(f"**Finding:** {find}")
            st.markdown(f"**Why it matters for us:** {rel}")
    st.subheader("Reference table")
    st.dataframe(pd.DataFrame(RESEARCH, columns=["Study", "Reference", "Finding", "Relevance"])[["Study", "Reference"]],
                 hide_index=True, use_container_width=True)


def method():
    hero("Hypotheses & Method", "How we turn the research question into testable predictions")
    st.table(pd.DataFrame({
        "Objective": ["1-2", "3", "4"],
        "Hypothesis": ["H1: Treatment groups switch toward the majority more than control.",
                       "H2: Switching rises Low < Moderate < Strong (Latané 1981).",
                       "H3: Conformity differs by domain; social scenarios > academic."],
        "Test": ["Mann-Whitney", "Spearman trend, Kruskal-Wallis", "Chi-square by domain"]}))
    st.markdown("**Design:** between-subjects, 4 conditions (Control, 6/10, 8/10, 10/10 students chose the other option), "
                "10 scenarios (4 academic, 3 social, 3 personal).\n\n"
                "**Procedure:** private choice + confidence → majority opinion opposite to that choice (none for control) → final choice.\n\n"
                "**Main DV:** conformity score = share of scenarios where the person switched.\n\n"
                "**Extra measure:** self-rated susceptibility to peer influence (1-5) vs actual behaviour.\n\n"
                "**Ethics:** consent, anonymity, and a debrief revealing the group percentages were predefined.\n\n"
                "**Limitations:** self-report on hypothetical choices, convenience sample, no real group present.")


# ---------------- portal ----------------
def portal():
    hero("Participant Portal", "Anonymous · voluntary · about 8 minutes")
    s = st.session_state
    s.setdefault("stage", "p1")
    if s.stage == "p1":
        st.write("Anonymous, voluntary, about 8 minutes. No name or USN collected.")
        with st.form("f1"):
            ok = st.checkbox("I am 18+ and agree to participate")
            age = st.number_input("Age", 17, 40, 20)
            gender = st.selectbox("Gender", ["Prefer not to say", "Male", "Female", "Other"])
            branch = st.text_input("Branch")
            year = st.selectbox("Year of study", ["1st", "2nd", "3rd", "4th"])
            sm = st.selectbox("Daily social media use", ["Under 1 hour", "1-3 hours", "3-5 hours", "Over 5 hours"])
            ds = st.radio("When I am unsure, I usually...", ["Decide alone", "Ask one or two close friends",
                                                           "Check what most people do"], index=None)
            attn = st.radio("To show you are reading carefully, please select 'Agree'.",
                            ["Disagree", "Neutral", "Agree"], index=None)
            st.markdown("**How much do you agree? (1 = strongly disagree, 5 = strongly agree)**")
            lk = [st.slider(t, 1, 5, 3, key=f"l{i}") for i, t in enumerate(LIKERT)]
            ans = {}
            for sid, dom, text, a, b in SC:
                card(f"{sid} · {dom}", text)
                ans[sid] = (st.radio("Your choice", ["A", "B"], index=None, key=f"c{sid}",
                                     format_func=lambda k, a=a, b=b: f"{k}. {a if k == 'A' else b}"),
                            st.slider("Confidence", 1, 5, 3, key=f"k{sid}"))
            if st.form_submit_button("Next"):
                if not ok or ds is None or attn is None or any(v[0] is None for v in ans.values()):
                    st.error("Please consent and answer every scenario.")
                else:
                    s.update(stage="p2", pid=uuid.uuid4().hex[:8], cond=next_condition(), ans=ans,
                             demo=(int(age), gender, branch.strip(), round((sum(lk) - 2 * lk[3] + 6) / len(lk)), year, sm, ds, int(attn == 'Agree')))
                    st.rerun()
    elif s.stage == "p2":
        n = COND[s.cond]
        st.write("Please reconsider each scenario. You may keep or change your answer.")
        with st.form("f2"):
            fin = {}
            for sid, dom, text, a, b in SC:
                init = s.ans[sid][0]
                maj = "B" if init == "A" else "A"
                card(f"{sid} · {dom}", text)
                if n:
                    st.warning(f"In a survey of {N} students, **{n} of {N}** chose "
                               f"**{a if maj == 'A' else b}**.")
                fin[sid] = (st.radio("Final choice", ["A", "B"], index=None, key=f"f{sid}",
                                     format_func=lambda k, a=a, b=b: f"{k}. {a if k == 'A' else b}"),
                            st.slider("Confidence", 1, 5, 3, key=f"g{sid}"))
            st.markdown("---")
            reason, pinf, believed = "", 0, 0
            if n:
                reason = st.radio("Mostly, why did you stay or switch after seeing the group result?", REASONS, index=None)
                pinf = st.slider("How much did the group result influence your final choices?", 1, 5, 3)
                believed = st.slider("How believable did the group survey results seem?", 1, 5, 3)
            comment = st.text_area("Anything else you would like to add? (optional)")
            if st.form_submit_button("Submit"):
                if any(v[0] is None for v in fin.values()) or (n and reason is None):
                    st.error("Please answer every question.")
                else:
                    rows = []
                    for sid, dom, *_ in SC:
                        init, ic = s.ans[sid]
                        f, fc = fin[sid]
                        maj = "" if n is None else ("B" if init == "A" else "A")
                        sw = f != init
                        rows.append([s.pid, datetime.now().isoformat(timespec="seconds"), "live", *s.demo[:3],
                                     s.demo[3], s.cond, n or 0, sid, dom, init, ic, maj, f, fc, int(sw),
                                     int(sw and maj != ""), s.demo[4], reason or "", pinf, comment.strip(),
                                     s.demo[5], s.demo[6], believed, s.demo[7]])
                    pd.concat([load(), pd.DataFrame(rows, columns=COLS)]).to_csv(DATA, index=False)
                    s.stage = "p3"
                    st.rerun()
    else:
        st.success("Thank you, your response is recorded.")
        st.header("Debrief")
        if COND[s.cond]:
            st.warning("The group percentages you saw were **predefined by the researchers**, not real survey results. "
                       "Switching or staying says nothing about you as a person.")
        else:
            st.write("You were in the control group: no group opinion was shown. Your answers give a baseline.")
        if st.button("New participant"):
            for k in ["stage", "pid", "cond", "ans", "demo"]:
                s.pop(k, None)
            st.rerun()


# ---------------- dashboard ----------------
def dashboard():
    hero("Responses Dashboard", "Interactive view of every response collected")
    pw = st.text_input("Password", type="password")
    if pw != os.environ.get("ADMIN_PASSWORD", "admin123"):
        st.caption("Default password: admin123 (set ADMIN_PASSWORD to change).")
        return
    df = load()
    if not st.toggle("Include sample (fabricated) responses", value=True):
        df = df[df.source == "live"]
    if "attn_pass" in df and st.toggle("Exclude failed attention checks", value=True):
        df = df[df.attn_pass.fillna(1) != 0]
    if df.empty:
        st.info("No live responses yet.")
        return
    if (df.source == "sample").any():
        st.warning("Sample rows are fabricated for demonstration. Remove them before reporting real results.")
    part = df.groupby("participant_id").agg(condition=("condition", "first"), self_rating=("self_rating", "first"),
                                            score=("switched", "mean")).reset_index()
    k = st.columns(4)
    k[0].metric("Participants", len(part))
    k[1].metric("Responses (trials)", len(df))
    k[2].metric("Overall switch rate", f"{df.switched.mean():.0%}")
    ctrl, trt = part[part.condition == "Control"].score, part[part.condition != "Control"].score
    k[3].metric("Treatment - control", f"{(trt.mean() - ctrl.mean()) * 100:+.0f} pts" if len(ctrl) and len(trt) else "n/a")

    with k[2]:
        info("switch_rate")
    with k[3]:
        info("uplift")
    head("Conformity by consensus level", "cond")
    st.bar_chart(df.groupby("condition").switched.mean().reindex(ORDER).dropna() * 100, y_label="Switch rate (%)")
    head("Conformity by domain (treatment groups)", "domain")
    t = df[df.condition != "Control"]
    st.bar_chart(t.groupby("domain").conformed.mean() * 100, y_label="Conformity (%)")
    st.dataframe(t.groupby(["scenario_id", "domain"]).conformed.mean().mul(100).round(1).rename("Conformity %")
                 .reset_index(), hide_index=True)
    head("Self-rated susceptibility vs actual conformity", "self")
    st.bar_chart(part.groupby("self_rating").score.mean() * 100, y_label="Avg switch rate (%)", x_label="Self-rating (1-5)")
    head("Confidence (mean 1-5)", "conf")
    st.dataframe(df.groupby("condition")[["initial_conf", "final_conf"]].mean().round(2).reindex(ORDER).dropna())

    if "reason" in t and t.reason.notna().any():
        tt = t.drop_duplicates("participant_id")
        head("Why people stayed or switched (treatment groups)", "reason")
        st.bar_chart(tt.reason.value_counts())
        head("Perceived vs actual influence", "perceived")
        pa = t.groupby("participant_id").agg(perceived=("perceived_influence", "first"), actual=("switched", "mean"))
        st.dataframe(pa.groupby("perceived").actual.mean().mul(100).round(1).rename("Actual switch rate %"))
        cm = df.drop_duplicates("participant_id")
        cm = cm[cm.comment.notna() & (cm.comment.astype(str).str.strip() != "")]
        if len(cm):
            st.subheader("Participant comments")
            st.dataframe(cm[["participant_id", "condition", "comment"]], hide_index=True)
    head("Statistical tests", "p")
    gs = [part[part.condition == c].score for c in ORDER if (part.condition == c).sum() > 1]
    out = []
    if len(gs) >= 2:
        h, p = stats.kruskal(*gs)
        out.append(("Kruskal-Wallis across conditions", f"H={h:.2f}", p))
        rho, p = stats.spearmanr(part.condition.map(ORDER.index), part.score)
        out.append(("Spearman trend (consensus level vs conformity)", f"rho={rho:.2f}", p))
    if len(ctrl) > 1 and len(trt) > 1:
        u, p = stats.mannwhitneyu(trt, ctrl, alternative="greater")
        out.append(("Mann-Whitney: treatment > control", f"U={u:.0f}", p))
    ct = pd.crosstab(t.domain, t.conformed)
    if ct.shape == (3, 2):
        c2, p, *_ = stats.chi2_contingency(ct)
        out.append(("Chi-square: conformity differs by domain", f"chi2={c2:.2f}", p))
    if out:
        r = pd.DataFrame(out, columns=["Test", "Statistic", "p"])
        r["Significant (p<.05)"] = r.p.lt(.05).map({True: "Yes", False: "No"})
        r["p"] = r.p.map(lambda x: f"{x:.4f}")
        st.table(r)
        info_row(TESTS)
    st.subheader("Raw data")
    st.dataframe(df, use_container_width=True)
    st.download_button("Download CSV", df.to_csv(index=False).encode(), "responses.csv", "text/csv")


def pf(p):
    return "p < .001" if p < .001 else f"p = {p:.3f}"


def findings():
    hero("Findings", "A plain-language write-up of what the data shows")
    df = load()
    if not st.toggle("Include sample (fabricated) responses", value=True, key="fs"):
        df = df[df.source == "live"]
    part = df.groupby("participant_id").agg(cond=("condition", "first"), sr=("self_rating", "first"),
                                            score=("switched", "mean")).reset_index()
    if df.empty or any((part.cond == c).sum() < 2 for c in ORDER):
        st.info("Need at least 2 participants in every condition to write up findings.")
        return
    nsamp = df.drop_duplicates("participant_id").source.eq("sample").sum()
    if nsamp:
        st.warning(f"{nsamp} of {len(part)} participants are fabricated sample data. The write-up below shows the "
                   "format and logic of the findings; it is not a real result.")
    r = (df.groupby("condition").switched.mean() * 100).reindex(ORDER)
    ctrl, trt = part[part.cond == "Control"].score, part[part.cond != "Control"].score
    H, pk = stats.kruskal(*[part[part.cond == c].score for c in ORDER])
    rho, pr = stats.spearmanr(part.cond.map(ORDER.index), part.score)
    U, pu = stats.mannwhitneyu(trt, ctrl, alternative="greater")
    t = df[df.condition != "Control"]
    dom = t.groupby("domain").conformed.mean() * 100
    ct = pd.crosstab(t.domain, t.conformed)
    pdom = stats.chi2_contingency(ct)[1] if ct.shape == (3, 2) else float("nan")
    cn, cy = t[t.conformed == 0].initial_conf.mean(), t[t.conformed == 1].initial_conf.mean()
    tt = t.drop_duplicates("participant_id")
    rs = tt.reason.value_counts(normalize=True) * 100
    rho2, p2 = stats.spearmanr(part.sr, part.score)
    pa = t.groupby("participant_id").agg(pi=("perceived_influence", "first"), act=("switched", "mean"))
    step = r["Moderate consensus"] - r["Low consensus"]
    step2 = r["Strong consensus"] - r["Moderate consensus"]
    top = rs.index[0]
    st.markdown(f"""<div class="tldr"><b>TL;DR</b><ul>
<li>Seeing a majority opinion made people switch more: <b>{r['Control']:.0f}%</b> of answers changed in the control group vs
<b>{r['Low consensus']:.0f}% / {r['Moderate consensus']:.0f}% / {r['Strong consensus']:.0f}%</b> under low / moderate / strong consensus.</li>
<li>Stronger consensus meant more conformity (rho = {rho:.2f}, {pf(pr)}), but the gain slowed: +{step:.0f} points from low to moderate, {step2:+.0f} from moderate to strong.</li>
<li>Influence depended on the situation: highest for <b>{dom.idxmax()}</b> choices ({dom.max():.0f}%), lowest for <b>{dom.idxmin()}</b> ({dom.min():.0f}%).</li>
<li>People who switched were less sure of their first choice, and the most common reason was: "{top}".</li>
<li>Participants rated the group's influence at {pa.pi.mean():.1f}/5 on average, yet changed {pa.act.mean() * 100:.0f}% of their answers.</li></ul></div>""",
                unsafe_allow_html=True)

    st.header("Detailed findings")
    st.subheader("1. Who took part")
    st.write(f"{len(part)} participants answered {len(df)} scenario decisions in total, split across the four conditions "
             f"({', '.join(f'{c}: {(part.cond == c).sum()}' for c in ORDER)}).")
    head("2. Majority information increases switching", "cond")
    st.bar_chart(r.round(1), y_label="Answers changed (%)")
    st.write(f"Without any group information, {r['Control']:.0f}% of answers still changed, so some switching is simply "
             f"people reconsidering. Once a majority was shown, switching rose to between {r['Low consensus']:.0f}% and "
             f"{r['Strong consensus']:.0f}%. Comparing each person's conformity score, treatment groups scored higher than "
             f"control (Mann-Whitney U = {U:.0f}, {pf(pu)}), and the four conditions differed overall "
             f"(Kruskal-Wallis H = {H:.1f}, {pf(pk)}). The strongest consensus added about {r['Strong consensus'] - r['Control']:.0f} "
             "percentage points over the baseline.")
    head("3. Stronger consensus, more conformity, with diminishing returns", "spearman")
    st.write(f"Conformity rose steadily with consensus level (Spearman rho = {rho:.2f}, {pf(pr)}). The step from low to "
             f"moderate was {step:.0f} points and from moderate to strong {step2:.0f} points. This matches Latané's social "
             "impact theory, where each extra person adds less influence, and Gerard et al.'s warning that group-size "
             "effects can flatten.")
    head("4. Influence varies by situation", "chi2")
    st.bar_chart(dom.round(1), y_label="Conformity in treatment groups (%)")
    st.write(f"Among treatment participants, conformity was {dom.max():.0f}% in {dom.idxmax()} scenarios and "
             f"{dom.min():.0f}% in {dom.idxmin()} scenarios (chi-square across domains, {pf(pdom)}). Social choices, where "
             "fitting in matters, are the ones most open to peer influence.")
    head("5. Confidence and reasons", "conf")
    st.write(f"Participants who later conformed had started less confident (mean {cy:.1f}/5) than those who held firm "
             f"({cn:.1f}/5), consistent with the idea that uncertainty invites informational influence. Reasons given by "
             "treatment participants:")
    for k_, v in rs.items():
        st.markdown(f"- {k_}: **{v:.0f}%**")
    st.write("A mix of 'the majority is probably right' (informational) and 'I did not want to stand out' (normative) "
             "reflects Deutsch and Gerard's two routes to influence.")
    head("6. Self-perception versus behaviour", "perceived")
    st.write(f"Self-rated susceptibility on the questionnaire was related to actual conformity (rho = {rho2:.2f}, {pf(p2)}). "
             f"Yet participants reported an average influence of {pa.pi.mean():.1f} out of 5 while changing "
             f"{pa.act.mean() * 100:.0f}% of their answers, a sign that people tend to understate how much others sway them.")
    head("7. Statistical summary", "p")
    st.table(pd.DataFrame({"Test": ["Kruskal-Wallis (4 conditions)", "Spearman trend", "Mann-Whitney (treatment > control)",
                                    "Chi-square (domains)"],
                           "Result": [f"H = {H:.2f}", f"rho = {rho:.2f}", f"U = {U:.0f}", "see text"],
                           "p": [pf(pk), pf(pr), pf(pu), pf(pdom)]}))
    info_row(TESTS)
    st.subheader("8. Interpretation")
    st.write("The pattern fits the classic conformity literature (Asch; Deutsch & Gerard; Latané): a visible majority "
             "shifts individual choices, more so when it is larger and when the individual is unsure. It also extends it "
             "to everyday student decisions rather than line-length judgments.")
    st.subheader("9. Limitations")
    st.markdown("- Hypothetical choices with no real consequences\n- Anonymous online setting, which may understate real social pressure\n"
                "- Convenience sample of college students; engineering students may conform less (Perrin & Spencer, 1980)\n"
                "- Deception: believability of the group results was measured but not guaranteed\n"
                "- Small sample, so effects should be replicated")
    st.subheader("10. Conclusion")
    st.write("Perceived group consensus measurably influenced individual decisions. Conformity increased with consensus "
             "strength, varied across situations, and was underestimated by the participants themselves.")


st.set_page_config(page_title="Group Consensus Study", page_icon="🧠", layout="wide")
st.markdown(CSS, unsafe_allow_html=True)
st.markdown('<div class="topbar"><b>TOPIC:</b> The Influence of Group Consensus on Individual Decision-Making</div>',
            unsafe_allow_html=True)
st.sidebar.markdown("## 🧠 Consensus Study")
PAGES = {"🏠 Overview": overview, "📚 Research Evidence": research, "🧪 Hypotheses & Method": method,
         "📝 Participant Portal": portal, "📊 Dashboard": dashboard, "🔍 Findings": findings}
PAGES[st.sidebar.radio("Navigate", list(PAGES))]()
