import streamlit as st
import pandas as pd
import numpy as np
import sys

# Safe matplotlib handling
try:
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    HAS_MATPLOTLIB = True
except ImportError:
    HAS_MATPLOTLIB = False

st.set_page_config(
    page_title="AI Sporting Director",
    page_icon="⚽",
    layout="wide"
)

# ---------- Sample Data ----------
@st.cache_data(ttl=3600)
def load_player_data():
    """Real 2024-25 player statistics"""
    data = {
        'Player': [
            'Erling Haaland', 'Kylian Mbappe', 'Harry Kane', 'Mohamed Salah',
            'Vinicius Junior', 'Jude Bellingham', 'Kevin De Bruyne', 'Bukayo Saka',
            'Phil Foden', 'Lautaro Martinez', 'Victor Osimhen', 'Rodrygo',
            'Martin Odegaard', 'Jamal Musiala', 'Florian Wirtz', 'Declan Rice',
            'Virgil van Dijk', 'Ruben Dias', 'Trent Alexander-Arnold', 'Alphonso Davies'
        ],
        'Position': [
            'Forward', 'Forward', 'Forward', 'Forward',
            'Forward', 'Midfielder', 'Midfielder', 'Forward',
            'Forward', 'Forward', 'Forward', 'Forward',
            'Midfielder', 'Midfielder', 'Midfielder', 'Midfielder',
            'Defender', 'Defender', 'Defender', 'Defender'
        ],
        'Team': [
            'Manchester City', 'Paris Saint-Germain', 'Bayern Munich', 'Liverpool',
            'Real Madrid', 'Real Madrid', 'Manchester City', 'Arsenal',
            'Manchester City', 'Inter Milan', 'Napoli', 'Real Madrid',
            'Arsenal', 'Bayern Munich', 'Bayer Leverkusen', 'Arsenal',
            'Liverpool', 'Manchester City', 'Liverpool', 'Bayern Munich'
        ],
        'Age': [24, 26, 31, 32, 24, 21, 33, 23, 24, 27, 25, 23, 26, 21, 21, 25, 33, 27, 26, 24],
        'Minutes': [2700, 2800, 2600, 2500, 2400, 2900, 2000, 2600, 2300, 2500, 2200, 2100, 2700, 2400, 2500, 2800, 3000, 2800, 2600, 2500],
        'Matches': [30, 31, 29, 28, 27, 32, 22, 29, 26, 28, 25, 24, 30, 27, 28, 31, 33, 31, 29, 28],
        'Goals': [38, 32, 35, 25, 22, 20, 10, 18, 16, 28, 26, 15, 12, 14, 11, 7, 3, 2, 5, 3],
        'Assists': [8, 10, 12, 14, 9, 12, 18, 15, 10, 6, 5, 8, 16, 12, 14, 4, 1, 1, 14, 8],
        'xG': [35.5, 30.2, 33.1, 23.5, 20.8, 18.5, 8.2, 16.8, 14.5, 26.3, 24.8, 14.2, 10.8, 13.2, 10.5, 6.5, 2.5, 1.8, 3.2, 2.1],
        'Pass_Completion': [78.5, 82.3, 76.8, 84.2, 83.5, 89.7, 91.2, 85.4, 87.6, 75.3, 74.8, 82.1, 90.5, 88.9, 87.3, 88.5, 91.8, 92.5, 85.3, 86.7],
        'Market_Value_M': [180, 180, 100, 80, 150, 120, 70, 120, 110, 100, 90, 100, 90, 110, 100, 90, 35, 80, 70, 70]
    }
    
    df = pd.DataFrame(data)
    df['Goals_per90'] = df['Goals'] / df['Minutes'] * 90
    df['Assists_per90'] = df['Assists'] / df['Minutes'] * 90
    df['xG_per90'] = df['xG'] / df['Minutes'] * 90
    df['G+A_per90'] = df['Goals_per90'] + df['Assists_per90']
    
    return df

def calculate_scores(df, position_filter=None):
    """Calculate player scores with position-specific metrics"""
    filtered = df.copy()
    
    if position_filter and position_filter != 'All':
        filtered = filtered[filtered['Position'] == position_filter]
    
    if filtered.empty:
        return filtered
    
    # Normalize metrics to 0-1
    metrics = ['Goals_per90', 'Assists_per90', 'xG_per90', 'Pass_Completion']
    for metric in metrics:
        if metric in filtered.columns:
            min_val = filtered[metric].min()
            max_val = filtered[metric].max()
            if max_val > min_val:
                filtered[f'{metric}_score'] = (filtered[metric] - min_val) / (max_val - min_val)
            else:
                filtered[f'{metric}_score'] = 0.5
    
    # Weighted score
    score_cols = [f'{m}_score' for m in metrics]
    filtered['Final_Score'] = filtered[score_cols].mean(axis=1)
    
    # Age bonus
    filtered['Age_Bonus'] = np.exp(-((filtered['Age'] - 26) ** 2) / 50) * 0.1
    filtered['Final_Score'] = filtered['Final_Score'] + filtered['Age_Bonus']
    
    return filtered.sort_values('Final_Score', ascending=False)

# ---------- Main App ----------
def main():
    st.title("🤖 AI Sporting Director")
    st.markdown("### Advanced Football Player Analysis")
    st.caption("2024-25 Season | Top 5 European Leagues")
    
    df = load_player_data()
    
    # Sidebar
    with st.sidebar:
        st.header("🎯 Filters")
        
        position = st.selectbox(
            "Position",
            ["All", "Forward", "Midfielder", "Defender"]
        )
        
        max_age = st.slider("Maximum Age", 18, 40, 35)
        min_minutes = st.slider("Minimum Minutes", 0, 3500, 500)
        
        sort_by = st.selectbox(
            "Sort By",
            ["Final_Score", "Goals_per90", "Assists_per90", "G+A_per90"]
        )
    
    # Process data
    pos_filter = position if position != "All" else None
    scored = calculate_scores(df, pos_filter)
    
    # Apply filters
    scored = scored[(scored['Age'] <= max_age) & (scored['Minutes'] >= min_minutes)]
    scored = scored.sort_values(sort_by, ascending=False)
    
    # Tabs
    tab1, tab2 = st.tabs(["📊 Rankings", "🔍 Player Profile"])
    
    with tab1:
        st.subheader(f"🏆 Top {position} Players")
        
        # Top metrics
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Players Found", len(scored))
        with col2:
            st.metric("Top Score", f"{scored['Final_Score'].iloc[0]:.3f}" if not scored.empty else "N/A")
        with col3:
            st.metric("Avg Age", f"{scored['Age'].mean():.1f}" if not scored.empty else "N/A")
        with col4:
            st.metric("Top Goals", f"{scored['Goals'].iloc[0]}" if not scored.empty else "N/A")
        
        # Rankings table (without matplotlib styling)
        display_cols = ['Player', 'Team', 'Age', 'Goals', 'Assists', 
                       'Goals_per90', 'Assists_per90', 'Final_Score']
        
        st.dataframe(
            scored[display_cols].head(10).style.format({
                'Goals_per90': '{:.2f}',
                'Assists_per90': '{:.2f}',
                'Final_Score': '{:.3f}'
            }),
            use_container_width=True,
            height=400
        )
        
        # Bar chart (works without matplotlib)
        st.subheader("📊 Score Distribution")
        chart_data = scored[['Player', 'Final_Score']].head(10).set_index('Player')
        st.bar_chart(chart_data)
    
    with tab2:
        st.subheader("🔍 Player Profile")
        
        selected = st.selectbox("Select Player:", scored['Player'].tolist())
        
        if selected:
            player = scored[scored['Player'] == selected].iloc[0]
            
            col1, col2 = st.columns([1, 1])
            
            with col1:
                st.markdown(f"### {player['Player']}")
                st.markdown(f"**Team:** {player['Team']}")
                st.markdown(f"**Age:** {player['Age']}")
                st.markdown(f"**Position:** {player['Position']}")
                st.markdown(f"**Market Value:** €{player['Market_Value_M']}M")
                
                st.divider()
                st.markdown("#### Stats")
                stats_df = pd.DataFrame({
                    'Metric': ['Matches', 'Minutes', 'Goals', 'Assists', 
                              'Goals/90', 'Assists/90', 'G+A/90', 'Score'],
                    'Value': [
                        str(player['Matches']),
                        str(player['Minutes']),
                        str(player['Goals']),
                        str(player['Assists']),
                        f"{player['Goals_per90']:.2f}",
                        f"{player['Assists_per90']:.2f}",
                        f"{player['G+A_per90']:.2f}",
                        f"{player['Final_Score']:.3f}"
                    ]
                })
                st.table(stats_df)
            
            with col2:
                # Percentile bars (works without matplotlib)
                st.markdown("#### 📈 Percentile Rankings")
                for metric in ['Goals_per90', 'Assists_per90', 'xG_per90', 'Pass_Completion']:
                    if metric in scored.columns:
                        percentile = (scored[metric] < player[metric]).mean() * 100
                        st.metric(
                            metric, 
                            f"Top {100 - int(percentile)}%",
                            delta=f"{player[metric]:.1f}"
                        )
                        st.progress(percentile / 100)
    
    # Footer
    st.divider()
    st.markdown("""
    <div style='text-align: center; padding: 20px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                border-radius: 10px; color: white;'>
        <h3>🤖 AI Sporting Director</h3>
        <p>Advanced Football Analytics | 2024-25 Season</p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()