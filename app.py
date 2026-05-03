import streamlit as st
import pandas as pd
from predictor import predict_match, solve_mcq, CONTEXT_DATA
from strategy import recommend_strategy
from simulator import simulate_strategies
from agents import generate_explanation, extract_mcq_from_image, generate_local_explanation
from tracker import get_accuracy_insights, add_prediction_result

st.set_page_config(page_title="UPL AI Coach", page_icon="🏏", layout="wide")

st.title("🏏 UPL AI Coach")
st.markdown("Your decision intelligence system for maximizing UPL points.")

def get_teams_from_api():
    return {
        "CSK": "Chennai Super Kings",
        "MI": "Mumbai Indians",
        "RCB": "Royal Challengers Bangalore",
        "KKR": "Kolkata Knight Riders",
        "SRH": "Sunrisers Hyderabad",
        "DC": "Delhi Capitals",
        "GT": "Gujarat Titans",
        "PBKS": "Punjab Kings",
        "RR": "Rajasthan Royals",
        "LSG": "Lucknow Super Giants"
    }

# Sidebar for tracker
st.sidebar.header("📊 Performance Tracker")
insights = get_accuracy_insights()
st.sidebar.metric("Overall Accuracy", f"{insights['overall']:.1f}%")
st.sidebar.info(insights['insight'])

if insights['categories']:
    for cat, acc in insights['categories'].items():
        st.sidebar.text(f"{cat}: {acc:.1f}%")

st.sidebar.divider()
st.sidebar.subheader("Log Actual Result")
with st.sidebar.form("log_result_form"):
    log_match = st.text_input("Match (e.g., CSK vs MI)")
    log_cat = st.selectbox("Category", ["Winner", "Top Batsman", "Top Bowler", "Runs Range", "MCQ"])
    log_pred = st.text_input("What you predicted")
    log_actual = st.text_input("Actual Result")
    submitted = st.form_submit_button("Log Result")
    if submitted and log_match and log_pred and log_actual:
        add_prediction_result(log_match, log_cat, log_pred, log_actual)
        st.success("Logged successfully!")

tab1, tab2 = st.tabs(["Match Prediction", "MCQ Solver"])

with tab1:
    col1, col2, col3 = st.columns([1, 1, 1])

    with col1:
        st.subheader("Match Selection")
        teams_dict = get_teams_from_api()
        
        col_t1, col_t2 = st.columns(2)
        with col_t1:
            team_a = st.selectbox(
                "Select Team 1",
                list(teams_dict.keys()),
                format_func=lambda x: teams_dict[x],
                index=list(teams_dict.keys()).index("CSK")
            )
            
        with col_t2:
            available_team_b = [t for t in teams_dict.keys() if t != team_a]
            team_b = st.selectbox(
                "Select Team 2",
                available_team_b,
                format_func=lambda x: teams_dict[x],
                index=available_team_b.index("MI") if "MI" in available_team_b else 0
            )
            
        st.success(f"Selected Match: {teams_dict[team_a]} vs {teams_dict[team_b]}")
        
        pitch_type = st.selectbox("Pitch Type", ["Flat", "Balanced", "Spin-friendly", "Pace-friendly"])
        current_score = st.number_input("Current Weekly Score", min_value=0, value=200)

    with col2:
        st.subheader("Prediction Engine")
        if st.button("Generate Predictions", type="primary"):
            with st.spinner("Analyzing match data..."):
                predictions = predict_match(team_a, team_b, pitch_type)
                preds_only = {k: v for k, v in predictions.items() if isinstance(v, dict) and 'confidence' in v}
                
                st.session_state['predictions'] = predictions
                st.session_state['preds_only'] = preds_only
                st.session_state['team_a'] = team_a
                st.session_state['team_b'] = team_b
                st.session_state['pitch_type'] = pitch_type

    if 'predictions' in st.session_state:
        with col2:
            preds_only = st.session_state['preds_only']
            winner = preds_only['winner']
            bat = preds_only['top_batsman']
            bowl = preds_only['top_bowler']
            runs = preds_only['runs_range']
            
            st.markdown(f"**Winner:** {winner['prediction']} *(Confidence: {winner['confidence']:.1f}%)*")
            st.progress(int(winner['confidence']))
            
            st.markdown(f"**Top Batsman:** {bat['prediction']} *(Confidence: {bat['confidence']:.1f}%)*")
            st.progress(int(bat['confidence']))
            
            st.markdown(f"**Top Bowler:** {bowl['prediction']} *(Confidence: {bowl['confidence']:.1f}%)*")
            st.progress(int(bowl['confidence']))
            
            st.markdown(f"**Runs Range:** {runs['prediction']} *(Confidence: {runs['confidence']:.1f}%)*")
            st.progress(int(runs['confidence']))

    with col3:
        st.subheader("Strategy & Insights")
        if 'predictions' in st.session_state:
            preds_only = st.session_state['preds_only']
            strategy = recommend_strategy(preds_only, current_score)
            
            st.info(f"**Recommended Strategy:** {strategy['recommended']} | **Avg Confidence:** {strategy['avg_confidence']:.1f}%")
            
            st.markdown("### Classifications")
            for k, v in strategy['classifications'].items():
                color = "green" if v == "SAFE" else "orange" if v == "BALANCED" else "red"
                st.markdown(f"- **{k.replace('_', ' ').title()}:** :{color}[{v}]")
                
            st.markdown("### Copy for Unstop")
            copy_text = f"Winner: {preds_only['winner']['prediction']}\nTop Batsman: {preds_only['top_batsman']['prediction']}\nTop Bowler: {preds_only['top_bowler']['prediction']}\nRuns: {preds_only['runs_range']['prediction']}"
            st.code(copy_text, language="text")

    st.divider()

    if 'predictions' in st.session_state:
        col4, col5 = st.columns([1, 1])
        
        with col4:
            st.subheader("🤖 Explainable AI Reasoning")
            use_ai_1 = st.checkbox("Enable AI Explanation (limited usage)", value=False, key="use_ai_1")
            
            if st.button("Explain Predictions"):
                with st.spinner("Generating explanation..."):
                    try:
                        prompt = f"Explain the following predictions for {st.session_state['team_a']} vs {st.session_state['team_b']} on {st.session_state['pitch_type']}: {st.session_state['preds_only']}"
                        if use_ai_1:
                            explanation = generate_explanation(prompt)
                        else:
                            explanation = generate_local_explanation(prompt)
                        st.write(explanation)
                    except Exception as e:
                        st.error("Failed to generate prediction explanation.")
                
        with col5:
            st.subheader("🎲 What-If Simulation")
            sim_results = simulate_strategies(st.session_state['preds_only'])
            sim_df = pd.DataFrame(sim_results).T
            st.dataframe(sim_df, width='stretch')

with tab2:
    st.subheader("Dynamic MCQ Solver")
    
    uploaded_file = st.file_uploader("Upload UPL Screenshot (Optional)", type=['png', 'jpg', 'jpeg'])
    
    if uploaded_file is not None:
        if "last_uploaded_file" not in st.session_state or st.session_state.last_uploaded_file != uploaded_file.name:
            with st.spinner("Extracting text using Gemini Vision..."):
                try:
                    bytes_data = uploaded_file.getvalue()
                    extracted_data = extract_mcq_from_image(bytes_data)
                    
                    if extracted_data:
                        st.session_state.mcq_q = extracted_data.get("question", "")
                        st.session_state.mcq_o1 = extracted_data.get("option1", "")
                        st.session_state.mcq_o2 = extracted_data.get("option2", "")
                        st.session_state.mcq_o3 = extracted_data.get("option3", "")
                        st.session_state.mcq_o4 = extracted_data.get("option4", "")
                        st.success("Extracted text successfully!")
                    else:
                        st.warning("Failed to extract text from the image (AI may be disabled or quota exceeded).")
                except Exception as e:
                    st.error(f"Error processing image: {e}")
            st.session_state.last_uploaded_file = uploaded_file.name
    
    question = st.text_input("Enter UPL Question", value=st.session_state.get("mcq_q", ""))
    
    col_opt1, col_opt2 = st.columns(2)
    
    with col_opt1:
        option1 = st.text_input("Option 1", value=st.session_state.get("mcq_o1", ""))
        option2 = st.text_input("Option 2", value=st.session_state.get("mcq_o2", ""))
        
    with col_opt2:
        option3 = st.text_input("Option 3", value=st.session_state.get("mcq_o3", ""))
        option4 = st.text_input("Option 4", value=st.session_state.get("mcq_o4", ""))
        
    options = [option1, option2, option3, option4]
    
    if st.button("Solve Question", type="primary"):
        if question.strip() == "" or any(opt.strip() == "" for opt in options):
            st.error("Please enter question and all 4 options")
        else:
            with st.spinner("Evaluating options..."):
                result = solve_mcq(question, options, CONTEXT_DATA)
                
                st.success(f"**Best Option:** {result['best']}")
                st.write(f"**Confidence:** {result['confidence']:.2f}%")
                st.write(f"**Strategy:** {result['strategy']}")

                st.subheader("Option Scores")
                for opt, score in result["scores"].items():
                    st.write(f"{opt}: {score:.2f}")
                    
                st.session_state['mcq_result'] = result
                st.session_state['mcq_question'] = question
                st.session_state['mcq_options'] = options
                
    if 'mcq_result' in st.session_state:
        st.subheader("🤖 AI Explanation")
        use_ai_2 = st.checkbox("Enable AI Explanation (limited usage)", value=False, key="use_ai_2")
        
        if st.button("Explain MCQ"):
            with st.spinner("Generating reasoning..."):
                try:
                    res = st.session_state['mcq_result']
                    prompt = f"Explain why {res['best']} is the best answer for: {st.session_state['mcq_question']}. The available options were {st.session_state['mcq_options']} and their calculated scores were {res['scores']}."
                    if use_ai_2:
                        explanation = generate_explanation(prompt)
                    else:
                        explanation = generate_local_explanation(prompt)
                    st.write(explanation)
                except Exception as e:
                    st.error("Failed to generate MCQ explanation.")
