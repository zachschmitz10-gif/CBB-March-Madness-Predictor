# -*- coding: utf-8 -*-
"""
Created on Sun Sep 20 23:16:28 2026

@author: Zach Schmitz
"""

#%% Library Imports
import os
#from pathlib import Path
from dotenv import load_dotenv 
import cbbd
#from cbbd.rest import ApiException
import requests
import pandas as pd
import unicodedata
import re
from rapidfuzz import process, fuzz
import numpy as np
from datetime import date

#%% API Calls
load_dotenv()
# YOUR_API_KEY = os.getenv('CBBD_API_KEY')


# url = "https://api.collegebasketballdata.com/games"
# params = {"season": 2027, "team": "Minnesota"}
# headers = {"Authorization": f"Bearer {YOUR_API_KEY}"}

# response = requests.get('https://api.collegebasketballdata.com/teams', headers=headers)
# teams = response.json()

# response = requests.get('https://api.collegebasketballdata.com/conferences', headers=headers)
# confs = response.json()

# d1_confs = []
# for i in confs:
#     d1_confs.append(i['shortName'])
    
# d1_teams = []
# for i in teams:
#     if i['conference'] in d1_confs:
#         print(i['school'])
#         d1_teams.append(i['school'])


# req = requests.get('https://api.collegebasketballdata.com/games', headers=headers)
# games = req.json()






#getting data from Torvik
req = requests.get('http://barttorvik.com/2027_team_results.json')
torvik_2026 = req.json()
torvik2026_df = pd.DataFrame(torvik_2026)
torvik2026_df = torvik2026_df.iloc[:,[0,1,2,3,4,5,6,7,8,10,11,14,41,42,44,43]]

torvik_headers = ["rank","team","conf","rec","adj_o","adj_o_rk","adj_d","adj_d_rk","barthag","proj_rec_w","proj_rec_l","proj_conf_rec","wab","wab_rk","adj_tempo","adj_tempo_rk"]

torvik2026_df.columns = torvik_headers

#%% calling and cleaning games data
configuration = cbbd.Configuration(
    host="https://api.collegebasketballdata.com",
    access_token=os.environ["CBBD_API_KEY"]
)


date_ranges = [
    ("2026-11-01T00:00:00Z", "2026-11-30T23:59:59Z"),
    ("2026-12-01T00:00:00Z", "2027-01-31T23:59:59Z"),
    ("2027-02-01T00:00:00Z", "2027-03-31T23:59:59Z"),
    ("2027-04-01T00:00:00Z", "2027-05-31T23:59:59Z"),
]



today_date = date.today()
if str(today_date)[0:4] == '2026':
    if str(today_date)[5:7] == '11':
        date_ranges[0] = (str(today_date)+date_ranges[0][0][10:], date_ranges[0][1])
        
    if str(today_date)[5:7] == '12':
        date_ranges[1] = (str(today_date)+date_ranges[1][0][10:], date_ranges[1][1])
        date_ranges = date_ranges[1:3]

if str(today_date)[0:4] == '2027':
    if str(today_date)[5:7] == '01':
        date_ranges[1] = (str(today_date)+date_ranges[1][0][10:], date_ranges[1][1])
        date_ranges = date_ranges[1:3]
        
    if str(today_date)[5:7] == '02' or str(today_date)[5:7] == '03':
        date_ranges[2] = (str(today_date)+date_ranges[2][0][10:], date_ranges[2][1])
        date_ranges = date_ranges[2:3]
    
    if str(today_date)[5:7] == '04' or str(today_date)[5:7] == '05':
        date_ranges[3] = (str(today_date)+date_ranges[3][0][10:], date_ranges[3][1])
        date_ranges = date_ranges[3]
        



all_games2027 = []

with cbbd.ApiClient(configuration) as api_client:

    games_api = cbbd.GamesApi(api_client)

    for start_date, end_date in date_ranges:

        print(f"Downloading {start_date[:10]} through {end_date[:10]}...")

        games = games_api.get_games(
            season=2027,
            start_date_range=start_date,
            end_date_range=end_date
        )

        print(f"  Retrieved {len(games)} games")

        # Convert API objects to dictionaries
        all_games2027.extend([game.to_dict() for game in games])



games2027_df = pd.DataFrame(all_games2027)

print("\nTotal games:", len(games2027_df))
print("\nColumns:")
print(games2027_df.columns.tolist())

print("\nFirst five games:")
print(games2027_df.head())

# games2027_df.to_csv(
#     "data/raw/cbbd/cbbd_2027_games.csv",
#     index=False
# )





# Basic checks
print("Total games 2027:", len(games2027_df))
print("Duplicate IDs 2027:", games2027_df["id"].duplicated().sum())
print("First date 2027:", games2027_df["startDate"].min())
print("Last date 2027:", games2027_df["startDate"].max())



def normalize_team_name(name):
    if pd.isna(name):
        return None

    name = unicodedata.normalize("NFKD", str(name))
    name = name.encode("ascii", "ignore").decode("ascii")
    name = name.lower()

    # Common punctuation/abbreviation cleanup
    name = name.replace("&", "and")
    name = re.sub(r"\bst\b", "state", name)
    name = re.sub(r"\bsaint\b", "st", name)
    name = re.sub(r"[^a-z0-9 ]", "", name)
    name = re.sub(r"\s+", " ", name).strip()
    
    #fixing st johns, st mary's, etc.
    if name[0:5] == 'state':
        name = name.replace(name[0:5], 'st')
    
    #hard fix for mt st mary's
    if name[0:11] == 'mount state':
        name = name.replace(name[6:11], 'st')
    
    #manual fixes of other mismatches
    
    if name == 'dixie state':
        name = name.replace('dixie state', 'utah tech')
        
    if name == 'grambling':
        name = name.replace('houston baptist', 'houston christian')
        
    if name == 'se louisiana':
        name = 'southeastern louisiana'
    
    if name == 'charleston':
        name = 'college of charleston'
        
    if name == 'sam houston':
        name = 'sam houston state'
        
    if name == 'louisiana':
        name = 'louisiana lafayette'
    
    if name == 'nc state':
        name = 'north carolina state'
    
    if name == 'loyola maryland':
        name = 'loyola md'
    
    if name == 'miami':
        name == 'miami fl'
    
    if name == 'app state':
        name = 'appalachian state'
    
    if name == 'california baptist':
        name = 'cal baptist'
        
    if name == 'arkansaspine bluff':
        name = 'arkansas pine bluff'
    
    if name == 'grambling':
        name = 'grambling state'
    
    if name == 'purdue fort wayne':
        name = 'fort wayne'
    
    if name == 'texas aandmcorpus christi':
        name = 'texas aandm corpus chris'
        
    if name == 'nicholls':
        name = 'nicholls state'
        
    if name == 'long island university':
        name = 'liu'
    
    if name == 'liu brooklyn':
        name = 'liu'
        
    if name == 'kansas city':
        name = 'umkc'
        
    if name == 'detroit mercy':
        name = 'detroit'
        
    if name == 'mcneese':
        name = 'mcneese state'
        
    if name == 'houston baptist':
        name = 'houston christian'
    
    if name == 'american university':
        name = 'american'
        
    if name == 'humboldt state':
        name = 'cal poly'
        
    if name == 'ole miss':
        name = 'mississippi'
        
    if name == 'st thomasminnesota':
        name = 'st thomas'
        
    if name == 'uic':
        name = 'illinois chicago'
    
    if name == 'ut martin':
        name = 'tennessee martin'
        
    if name == 'florida international':
        name = 'fiu'
        
    if name == 'iu indianapolis':
        name = 'iu indy'
    
    if name == 'houston baptist':
        name = 'houston christian'
    
    if name == 'st francis brooklyn':
        name = 'st francis ny'
        
    if name == 'omaha':
        name = 'nebraska omaha'
        
    if name == 'ul monroe':
        name = 'louisiana monroe'
        
    if name == 'uconn':
        name = 'connecticut'
    
    if name == 'pennsylvania':
        name = 'penn'
        
    if name == 'miami':
        name = 'miami fl'
        
    if name == 'bethunecookman':
        name = 'bethune cookman'
        
    if name == 'gardnerwebb':
        name = 'gardner webb'
        
    if name == 'south carolina upstate':
        name = 'usc upstate'
        
    if name == 'ualbany':
        name = 'albany'
        
    if name == 'seattle u':
        name = 'seattle'
        

    return name

games2027_df = pd.read_csv('data/raw/cbbd/cbbd_2027_games.csv')
games2027_df['homeTeam'] = games2027_df['homeTeam'].apply(normalize_team_name)
games2027_df['awayTeam'] = games2027_df['awayTeam'].apply(normalize_team_name)
torvik2026_df['team'] = torvik2026_df['team'].apply(normalize_team_name)


torvik_names = (
    torvik2026_df["team"]
    .dropna()
    .drop_duplicates()
    .tolist()
)
cbbd_names = pd.unique(
    pd.concat([
        games2027_df["homeTeam"],
        #test["awayTeam"]
    ])
).tolist()

mapping = []

for name in cbbd_names:
    result = process.extractOne(
        name,
        torvik_names,
        scorer=fuzz.token_sort_ratio
    )

    mapping.append({
        "cbbd_name": name,
        "torvik_name": result[0],
        "match_score": result[1]
    })

mapping_df = pd.DataFrame(mapping)

torvik_teams = set(torvik2026_df["team"].dropna().str.strip())

d1_mask = (
    games2027_df["homeTeam"].isin(torvik_teams)
    & games2027_df["awayTeam"].isin(torvik_teams)
)

allgames_d1 = games2027_df.loc[d1_mask].copy()

print(f"Games before filtering: {len(games2027_df):,}")
print(f"D1 vs. D1 games retained: {len(allgames_d1):,}")
print(f"Games excluded: {(~d1_mask).sum():,}")

cleaned_ag_df = allgames_d1[
    [
        "startDate",
        "neutralSite",
        "homeTeam",
        "homePoints",
        "homeWinner",
        "awayTeam",
        "awayPoints",
    ]
].copy()

torvik_ratings = torvik2026_df[
    ["team", "adj_o", "adj_d", "adj_tempo", "barthag", "wab"]
].copy()

#log5 / barthag method

home_ratings = torvik_ratings.rename(
    columns={
        "team": "homeTeam",
        "adj_o": "home_adjO",
        "adj_d": "home_adjD",
        "adj_tempo": "home_adjT",
        "barthag": "home_barthag",
        "wab":"wab_h"
    }
)

cleaned_ag_df = cleaned_ag_df.merge(
    home_ratings,
    on=["homeTeam"],
    how="left",
    validate="many_to_one",
)

away_ratings = torvik_ratings.rename(
    columns={
        "team": "awayTeam",
        "adj_o": "away_adjO",
        "adj_d": "away_adjD",
        "adj_tempo": "away_adjT",
        "barthag": "away_barthag",
        "wab":"wab_a"
    }
)

cleaned_ag_df = cleaned_ag_df.merge(
    away_ratings,
    on=["awayTeam"],
    how="left",
    validate="many_to_one",
)

#%% Statistics (LOG5 METHOD)
# Log5: (P(A) - (P(A)*P(B))) / (P(A) + P(B) - (2*P(A)*P(B)))
cleaned_ag_df['win_probability'] = (cleaned_ag_df['home_barthag'] - (cleaned_ag_df['home_barthag'] * cleaned_ag_df['away_barthag'])) / (cleaned_ag_df['home_barthag'] + cleaned_ag_df['away_barthag'] - (2*cleaned_ag_df['home_barthag']*cleaned_ag_df['away_barthag']))

bubble_team = torvik_ratings.nlargest(45, "barthag").iloc[-1]                                   
bubble_barthag = bubble_team['barthag']
                                    

cleaned_ag_df['bubble_v_away_winprobability'] = (bubble_barthag - (bubble_barthag * cleaned_ag_df['away_barthag'])) / (bubble_barthag + cleaned_ag_df['away_barthag'] - (2*bubble_barthag*cleaned_ag_df['away_barthag']))

cleaned_ag_df['bubble_v_home_winprobability'] = (cleaned_ag_df['home_barthag'] - (cleaned_ag_df['home_barthag'] * bubble_barthag)) / (cleaned_ag_df['home_barthag'] + bubble_barthag - (2*cleaned_ag_df['home_barthag']*bubble_barthag))


#%% Simulation Loop

print("\nSimulating season 10,000 times...")
i = 0
sim_games = cleaned_ag_df.copy()

minnesota_wab_rank = []

while i < 10000:
    rng = np.random.default_rng()
    float_series = pd.Series(rng.random(len(cleaned_ag_df)))
    
    sim_games = cleaned_ag_df.copy()
    sim_torvik = torvik_ratings.copy()
    sim_games['rng'] = float_series
    
    sim_games['home_wab_diff'] = np.where(
        sim_games['rng'] <= sim_games['win_probability'],
        float(1-sim_games['bubble_v_away_winprobability'].iloc[0]), 
        float(-1+sim_games['bubble_v_away_winprobability'].iloc[0])
        )
    sim_games['away_wab_diff'] = np.where(
        sim_games['rng'] <= sim_games['win_probability'],
        float(1-sim_games['bubble_v_home_winprobability'].iloc[0]), 
        float(-1+sim_games['bubble_v_home_winprobability'].iloc[0])
        )
    
    wab_delta_h = sim_games.groupby('homeTeam', as_index = False)['home_wab_diff'].sum()
    wab_delta_h = wab_delta_h.rename(columns = {'homeTeam':'team'})
        

    wab_delta_a = sim_games.groupby('awayTeam', as_index = False)['away_wab_diff'].sum()
    wab_delta_a = wab_delta_a.rename(columns = {'awayTeam':'team'})
    
    wab_delta_all = pd.merge(wab_delta_h, wab_delta_a, on='team', how='left')
    wab_delta_all['total_wab_diff'] = wab_delta_all['home_wab_diff'] + wab_delta_all['away_wab_diff']
    
    #merge wab differential with torvik
    sim_torvik = pd.merge(sim_torvik, wab_delta_all[['team', 'total_wab_diff']], on='team', how='left')
    
    sim_torvik['wab_final'] = sim_torvik['wab'] + sim_torvik['total_wab_diff']
    
    sim_torvik['score_rank'] = sim_torvik['wab_final'].rank(ascending=False)
    minnesota_rank = sim_torvik.loc[sim_torvik['team'] == 'minnesota', 'score_rank'].iloc[0]
        
    minnesota_wab_rank.append(minnesota_rank)
    
    i += 1
    if i%1000 == 0:
        print(f"{int(i/100)}% Done!")

#%% Statistics

wab_stats = pd.Series(minnesota_wab_rank)
threshold = 45
print(f'\nMedian WAB rank: {wab_stats.median()}')
print(f'Gophers March Madness Percentage: {(((wab_stats < threshold).sum())/10000)}')
tournament_average_wab = wab_stats[wab_stats < threshold].median()
print(f'Median seed in Sims where the Gophers Make the Tournament: {tournament_average_wab/4}')

