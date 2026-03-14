import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.io as pio

# Set "" as the default template
# pio.templates.default = "plotly_dark"


st.set_page_config(layout="centered"
                ,initial_sidebar_state='collapsed')

# /* ensure the app-view container fills the viewport */
#       [data-testid="stAppViewContainer"] 


  # Page title
st.markdown("""     
<h1 style="
    text-align: center;
    background: linear-gradient(90deg, #ff8000 20%, #ffaa00 40%, #ffff00 100%);
    -webkit-background-clip: text;
    color: transparent;
    font-size: 3em;
    font-weight: bold;
">
    Cricket BashBoard
</h1>
""", unsafe_allow_html=True)  



df = pd.read_csv("data/cricbuzz.csv").drop(columns='Unnamed: 0').set_index('ROWHEADER')


# This is the section for all the helpful functions
# <functions>

def player(name,batting=False,bowling=False,stats=False):

    # To filter batting and bowling stats
    if 'Wickets' in df.groupby('Player').get_group(f'{name}').iloc[:14,:].index: # Filtering name,team columns from df
        bowling_stats = df.groupby('Player').get_group(f'{name}').iloc[:14,:4]   # batting stats start from row 14 onwards
        batting_stats = df.groupby('Player').get_group(f'{name}').iloc[14:,:4]   # Slicing up to 4th column to remove team and name
    else:
        batting_stats = df.groupby('Player').get_group(f'{name}').iloc[:16,:4]
        bowling_stats = df.groupby('Player').get_group(f'{name}').iloc[16:,:4]

    # To return batting or bowling stats, or both

    if batting == True and bowling == False:
        return batting_stats.astype(float)
    elif bowling == True and batting == False:
        if stats == True:   # Stats arg is necessary for player bowling analysis, and visualization
            return bowling_stats.drop(index=['BBI','BBM']).astype(float)  # Bowling datatype cannot be directly converted due to these text columns
        else:
            return bowling_stats
    
    else:
        return df.groupby('Player').get_group(f'{name}') # (No keyword args) Returns df grouped by player name, and includes name,team columns
                                                         # Recommended only when team name is required of the player
    

def bat_bar_plot(name,stat):      # for continuous data , use color_continuous_scale=["#ff8000", "#ffaa00", "#ffff00"] in px chart parameters for gradient color
    plot_df = player(name,batting=True).loc[stat].sort_values(ascending=False)
    return px.bar(plot_df,x=plot_df.index,y=stat,title=f"{stat} in different formats"
                ,width=500,height=600,color_discrete_sequence=["#ffaa00"])\
                .update_layout(xaxis_title="Format",yaxis_title=f"{stat}")  # labels

def bat_group_bar_plot(name,stat):      # grouped bar chart
    plot_df = player(name,batting=True).loc[[stat,'Innings']].sort_values(ascending=False,by=stat,axis=1)
    return px.bar(plot_df.T,y=['Innings',stat],barmode='group',title=f"{stat} in different formats"
                ,width=500,height=600,color_discrete_sequence=["yellow","#ffaa00"])\
                .update_layout(xaxis_title="Format",yaxis_title=f"{stat}")


def bat_pie_plot(name,stat):
    plot_df = player(name,batting=True).loc[stat].sort_values(ascending=False)
    return px.pie(plot_df,names=plot_df.index,values=stat,color_discrete_sequence=["#ffff00","#ffaa00","#ff8000",])\
                .update_layout(width=600,height=600)

def bowl_bar_plot(name,stat):      # for continuous data , use color_continuous_scale=["#ff8000", "#ffaa00", "#ffff00"] in px chart parameters for gradient color
    plot_df = player(name,bowling=True,stats=True).loc[stat].sort_values(ascending=False)
    return px.bar(plot_df,x=plot_df.index,y=stat,title=f"{stat} in different formats"
                ,width=500,height=600,color_discrete_sequence=["#ffaa00"])\
                .update_layout(xaxis_title="Format",yaxis_title=f"{stat}")

def bowl_group_bar_plot(name,stat):     # grouped bar chart
    plot_df = player(name,bowling=True,stats=True).loc[[stat,'Innings']].sort_values(ascending=False,by=stat,axis=1)
    return px.bar(plot_df.T,y=['Innings',stat],barmode='group',title=f"{stat} in different formats"
                ,width=500,height=600,color_discrete_sequence=["yellow","#ffaa00"])\
                .update_layout(xaxis_title="Format",yaxis_title=f"{stat}")


def bowl_pie_plot(name,stat):
    plot_df = player(name,bowling=True,stats=True).loc[stat].sort_values(ascending=False)
    return px.pie(plot_df,names=plot_df.index,values=stat,color_discrete_sequence=["#ffff00","#ffaa00","#ff8000",])\
                .update_layout(width=600,height=600)

# </functions>
    

team = st.selectbox('Select a team',placeholder="Enter team name",options=df.Team.unique(),index=None)
if team:
    name =  st.selectbox('Look up a cricketer for stats',placeholder="Enter cricketer name",options=df.groupby('Team').get_group(team).Player.unique(),index=None)
else:
    name =  st.selectbox('Look up a cricketer for stats',placeholder="Enter cricketer name",options=df.Player.unique(),index=None)


if name:
    # Have to mention team inside 'if' block, because 'name' hasn't been initialized yet before this block
    team = player(name).Team.iloc[0]
    st.subheader(f"{name} - {team}")

    with st.expander("Batting stats"):
        st.dataframe(player(name,batting=True)#.iloc[:,:4] 
                #  ,selection_mode="multi-row"
                 ,column_config= {'ROWHEADER': 'Stat'}
                , use_container_width=True )
        
        # Visualisations
        stat = st.selectbox(label="Stat dashboards",placeholder="Select a stat to visualize",options=player(name,batting=True).index,index=None)
        if stat:       # 2 columns for 2 visuaizations of the same stat
            col1,col2 = st.columns(2)
            with col1:
                # st.plotly_chart(bat_bar_plot(name,stat),use_container_width=False,)
                st.plotly_chart(bat_group_bar_plot(name,stat),use_container_width=False,)
            with col2:
                st.plotly_chart(bat_pie_plot(name,stat),use_container_width=False)

    with st.expander("Bowling stats"):
        st.dataframe(player(name,bowling=True)#.iloc[:,:4] #batting stats starts from row 13 onwards
                #  ,selection_mode="multi-row"
                 ,column_config= {'ROWHEADER': 'Stat'}
                 ,use_container_width=True )
        
        #visualizations
        stat = st.selectbox(label="Stat dashboards",placeholder="Select a stat to visualize",options=player(name,bowling=True).index,index=None)
        if stat:       # 2 columns for 2 visuaizations of the same stat
            col1,col2 = st.columns(2)
            with col1:
                st.plotly_chart(bowl_group_bar_plot(name,stat),use_container_width=False,)
                # st.plotly_chart(bowl_bar_plot(name,stat),use_container_width=False,)
            with col2:
                st.plotly_chart(bowl_pie_plot(name,stat),use_container_width=False)

        
    


# Application design:

# Current design: 
# -> There are format comparison of stats of only the player that you select,
#    along with an option to select the stat whose chart should be viewed.


# Future design plans:  
# -> Will update the bar charts to stacked/grouped bar charts for both batting and bowling.
#    Should stack the stat with innings, in both batting charts, and bowling charts.
# -> Will add option of team stats, and respective charts.
# -> Will add option of player vs player comparison stats, and respective charts.
# -> Will add option of team vs team comparison stats, and respective charts.
# -> Will add option of intra-team players comparison stats, and respective charts.


