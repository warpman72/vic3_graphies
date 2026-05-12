#!/usr/bin/env python
# coding: utf-8

# # IMPORTS

# In[1]:


#moving  AUTO COPY
import cv2
import os
import glob
import shutil
import time
import datetime
from time import sleep
from copy import deepcopy
import math
import copy
import pandas as pd
import numpy as np
import scipy as sp
import re
import pickle 
import matplotlib
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
from matplotlib.ticker import NullFormatter
from matplotlib.ticker import (MultipleLocator, AutoMinorLocator)
from scipy.interpolate import interp1d
import matplotlib.gridspec as gridspec
#from  matplotlib.colors import LinearSegmentedColormap
import squarify 

#import numpy as np
import matplotlib.colors as mcolors
from matplotlib.patches import Rectangle
import imageio
import colorsys
import imageio.v3 as iio
import plotly.graph_objects as go
import plotly.express as px
import random


# In[2]:


### FILES
# Map.SavePNG countries z yes
# Map.SavePNG countries image_name yes
# https://www.youtube.com/watch?v=GADW8Nlnc1s
### IF 'ENABLE_auto_move' is set to True then the script will go to the 'VICTORIA_3_FILE_SAVE_LOCATION' and copy all files in that directory which have been produced with in the last 'copy_timing_period' seconds (ignores autosaves) 





ENABLE_auto_move=0
copy_timing_period = 60 * 60 * 6 # in seconds, so 3600 would copy all files which have been made in the last hour

ENABLE_REREAD = 0
TESTING_QUICK_PLOT = 0

campaign_name = "name_game_CoC_18_07_2025"
#campaign_name = "steeb79_kenneth_lay_13_07_2025"#
#campaign_name = "tbg_magik_21_06_2025"#???????
#campaign_name = "henry_korea_100_japanese_samurai_19_02_2025"#???????
#campaign_name = "steeb79_kenneth_lay_08_06_2025"#???????
#campaign_name = "dod_venetian_century_18_05_2025"
#campaign_name = "monday_duo_31_03_2025"
#campaign_name = "kaiser_england"
#campaign_name = "bobg"
#campaign_name = "dod_deng_30_03_2025"
#campaign_name = "goat_coda_game_saves_17_02_2025"
#campaign_name = "nina_old_australia_save"
#campaign_name = "newdeng_23_02_2025"
#campaign_name = "testing"
#campaign_name = "deng_game_austria_5_01_2025"
#campaign_name = "sunday_game_australia_6_01_2025"
#campaign_name = "impromptu_deng_game_bel_19_01_2025"
#campaign_name = "henry mexico"
#campaign_name = "mr_zero2406"


# In[3]:


cwd = os.getcwd()
ENABLE_EMPTY_FOLDERS = True

MOVE_v3_folder = cwd+"\\"+"past campaigns\\"+campaign_name+"\\saves"
LOAD_v3_folder = cwd+"\\"+"saves"
countries_file_path = cwd + "\\00_countries.txt"
if "dod_" in campaign_name:
    countries_file_path = cwd + "\\00_dod_countries.txt"
ENABLE_load_data = True
if ENABLE_REREAD:
    LOAD_v3_folder = MOVE_v3_folder
    ENABLE_load_data = False

pickle_path_dir = cwd+"\\"+"past campaigns\\"+campaign_name+"\\compressed"
pickle_path_load = pickle_path_dir + "\\data"
ENABLE_save_data = True ## will be over written to false later IF no acutral new files were read
#pickle_path_save = cwd+"\\pickled_data\\vic3pickle_load"
pickle_path_save = pickle_path_load
#pickle_path_save = cwd+"\\picklebay\\vic3pickle_load"


### RECENT PICK
recent_pickle_dir = cwd+"\\recent_data"

ENABLE_plot_from_game_start = True
ENABLE_show_player_names = True
ENABLE_SMOOTHING = True
ENABLE_SESSION_LINES = True
ENABLE_ONLY_SHOW_3_LETTERS_TAG = True

if not os.path.exists(pickle_path_dir):
    os.makedirs(pickle_path_dir)


## COPING
VICTORIA_3_FILE_SAVE_LOCATION = "C:\\Users\\henry\\Documents\\Paradox Interactive\\Victoria 3\\save games"
## if 'ENABLE_move_again_after_reading' is true then all copied files will get moved after being read for the first time
ENABLE_move_again_after_reading = True


### WHERE TO SAVE graphs and tables
GRAPHS_FOLDER = cwd+"\\output\\graphs\\"
TABLES_FOLDER = cwd+"\\output\\tables\\"

MIN_figysize=(30,25)
MAX_figysize=(60,25)
MAIN_figysize=(30,30)
EXTRA_figysize = (10,0)
BASE_figysize = (0,25)

## BLOCS AND COALITOPNS
### BLOCS
#ENABLE_PLOT_COMBINED = False
#ENABLE_PLOT_SPLIT_MINORS = True
ENABLE_PLOT_BLOCS = 1
ENABLE_PLOT_BLOCS_ONLY = False
ENABLE_AUTO_LOG = False
ENABLE_swap_legend_y_labels_sides = True
ENABLE_suptitle = True
ENABLE_HIDE_WHEN_0_NOT_EXIST = False ## NOT WORK
########## GREAT POWERS
#Tags that will be plotted separatelyS
#great_powers = ["GBR","RUS",'FRA','AUS','USA','GER','JAP','TUR','CHI','BIC']
great_powers = ["GBR","RUS",'FRA','AUS','USA','GER','CHI']
great_powers += ['PRU','NGF']
potential_great_powers = ['ITA','JAP','TUR']#+['SPA','IBE']+['SCA','UNL','BRZ']
potential_great_power_threshold = 8 #potential great powers which have a peak 'power metric' in the top "threshhold" become plotted as majors 
all_great_power_threshold = 8 #ANY tag which has a peak 'power metric' in the top "threshhold" become plotted as majors 
great_power_dropout_threshold = 10 #great powers which have a peak 'power metric' NOT in the top "threshhold" become plotted as minors 
power_metric_fun = lambda x:x['prestige']

### DO NOT PLOT 
DO_NOT_PLOT_AS_PLAYER = []#["BIC"]
DO_NOT_PLOT_AS_PLAYER = ["BIC","CHI"]#["BIC"]
ALWAYS_PLOT_AS_PLAYER = [] # CURRENTLY DOES NOT DO ANYTHING
ALWAYS_PLOT_AS_PLAYER_MAJOR = []#["CHI","WORLD"]
ALWAYS_PLOT_AS_PLAYER_MINOR = ["BAV"]


# In[4]:


f = open(cwd+"\\settings.txt", "r", encoding="utf8")
txt = f.read().strip() #.strip to remove white spaces or new lines
for i in txt.split('\n'):
    p1 = i[0:i.find("=")].strip()
    p2 = i[i.find("=")+1:].strip()
    if "#" in p2:
        p2 = p2[0:p2.find("#")].strip()
    match p1:
        case "ENABLE_auto_move":
            ENABLE_auto_move = p2.lower() in ['1','true','yes','on'] 
        case "copy_timing_period":
            ENABLE_auto_move = float(p2)
        case "ENABLE_REREAD":
            ENABLE_REREAD = p2.lower() in ['1','true','yes','on'] 
        case "campaign_name":
            campaign_name = p2
        case "VICTORIA_3_FILE_SAVE_LOCATION":
            VICTORIA_3_FILE_SAVE_LOCATION = p2
        case "potential_great_power_threshold":
            potential_great_power_threshold = float(p2)
        case "all_great_power_threshold":
            all_great_power_threshold = float(p2)
        case "great_power_dropout_threshold":
            great_power_dropout_threshold = float(p2)
        case "STANDARD_GREAT_POWERS":        
            STANDARD_GREAT_POWERS = p2.split(' ')    
        case "COMMON_GREAT_POWERS":
            COMMON_GREAT_POWERS = p2.split(' ')
        case "DO_NOT_PLOT_AS_PLAYER":
            DO_NOT_PLOT_AS_PLAYER = p2.split(' ')
        case "ALWAYS_PLOT_AS_PLAYER_MAJOR":
            ALWAYS_PLOT_AS_PLAYER_MAJOR = p2.split(' ')
        case "ALWAYS_PLOT_AS_PLAYER_MINOR":
            ALWAYS_PLOT_AS_PLAYER_MINOR = p2.split(' ')
        case "ALWAYS_PLOT_AS_PLAYER_MINOR":
            ALWAYS_PLOT_AS_PLAYER_MINOR = p2.split(' ')


# In[ ]:





# In[ ]:





# In[5]:


### COALITIONS
#ENABLE_plot_coalitions = False
#COALITIONS  = {"Unholy Alliance" : ["GBR","GER"], "Big Number Coalition" : ["FRA","USA","AUS","TUR","JAP","IBE","ITA"],"Sleepy Vartun Gang" : ["RUS","SCA"]}
#COALITIONS_cols = {"Unholy Alliance" : "xkcd:radioactive green", "Big Number Coalition" : "xkcd:azure", "Zoomers Chud box" : "xkcd:purple", "Axis" : "black", "Commonwealth": "red", "Sleepy Vartun Gang": "xkcd:pine"}
COALITIONS  = {}
COALITIONS_cols = {}


# In[6]:


#for i in data[years[0]]["GBR"]:
#    print(i)


# # Line Plotting Funs

# ## Line funs 1

# In[7]:


def score(x):
    return x['gdp']+100*(x['gov_dividends']+x['dividends_taxes']+x['investment']) + 20 * x['population_subsisting_workforce'] * x['primary_cultures_population'] /x['population'] 
    return x['gdp']+100*(x['gov_dividends']+x['dividends_taxes']+x['investment']) + 10 * min(1,x['literacy']) * x['population_by_profession_peasants'] * x['primary_cultures_population'] /x['population'] 
    return x['gdp']+100*(x['gov_dividends']+x['dividends_taxes']+x['investment']) + 40 * min(1,x['literacy']) * x['population_subsisting_workforce'] * x['primary_cultures_population'] /x['population'] 

    base = (x['gdp']+100*(x['gov_dividends']+x['dividends_taxes']+x['investment']))
    pea = (x['population_by_profession_peasants']/x['population'])
    low = (x['population_lower_strata']/x['population'])
    acc = (x['fully_accepted_population']/x['population'])
    pri = (x['primary_cultures_population']/x['population'])
    #return base + 10*x['primary_cultures_population']
    p_a = x['fully_accepted_population_lower_strata']-(x['population_lower_strata']-x['population_by_profession_peasants'])/x['population_middle_strata'] * x['fully_accepted_population_middle_strata']
    #return base * (1+p_a/(x['population']-x['population_by_profession_peasants']))


    return base+(1+4*pri)*pea*x['population'] 

    return base+5*p_a 

    #return base + x['primary_cultures_population']*5
    #p_acc = (x['fully_accepted_population']/x['population'])

    #return base
    #return base/(max(0.5,1-max(pea-(1-acc),0)))
    return base+5*pea*x['population']
    return base+5*pea*acc*x['population'] 
    #return base+5*pea*pri*x['population']
    return base+5*pri*x['population'] #/max(0.4,1-(0.5*pea+0.5*low)*acc)  
    return base/max(0.4,1-pea*pri)     
    div = (1-0.99**(x['fully_accepted_population']/x['population']))
    return base/div

def simple_inv(x):
    if x ==0:
        return x
    return 1/x
def discretionary_income(x):
    return x['income']-x['expenses']+x["mil_cost"]+x["uni_cost"]+x["const_cost"]+x["subsidies_cost"]


FREE_CONSTRUCTION=10
GAME_START_YEAR = 1836
#GAME_START_YEAR = 1176


# In[8]:


plot_names_and_funs = {



    "10_gdp":{
        "10_gdp|0":lambda x:x['gdp'],
        "10_gdp_LOG":lambda x:x['gdp'],
        "PERCENT_OF_WORLD_gdp_LOG|BOTH":lambda x:x['gdp']},
    ## Hegemony military

    "11_income_(investment_included)":{
        "discretionary|0":discretionary_income,
        "discretionary_LOG|0":discretionary_income,
        "national_rev|0":lambda x:x['income']-x['investment'],
        "reinvestment|0":lambda x:x['investment'],
        "national_rev+reinvestment|0":lambda x:x['income'],
        "gold_reserves_plus_debt_limit|0":lambda x:x['money']+x['investment_pool']-x['principal']+x['credit'],
        "percent_to_debt_limit|0":lambda x:100*min(1,x['principal']*simple_inv(x['credit'])),
    },
    # "12_income_breakdown":{
    #     "income_taxes|0":lambda x:x['income_taxes'],
    #     "poll_taxes|0":lambda x:x['poll_taxes'],
    #     "consumption_taxes|0":lambda x:x['consumption_taxes'],
    #     "dividends_taxes|0":lambda x:x['dividends_taxes'],
    #     #"diplo_pacts":lambda x:x['diplo_pacts'],
    #     #"minting":lambda x:x['minting'],
    #     #"tariffs":lambda x:x['tariffs'],
    #     "gov_dividends|0":lambda x:x['gov_dividends'],
    #     "investment|0":lambda x:x['investment']
    #     #"additional_income":lambda x:x['additional_income']/x['income']*100,
    # },
    "12_income_breakdown_by_percent":{
       "income_taxes|MINMAX_start0,60MINMAX_end":lambda x:x['income_taxes']/x['income']*100,
       "poll_taxes|MINMAX_start0,60MINMAX_end":lambda x:x['poll_taxes']/x['income']*100,
       "consumption_taxes|MINMAX_start0,30MINMAX_end":lambda x:x['consumption_taxes']/x['income']*100,
       "dividends_taxes|MINMAX_start0,20MINMAX_end":lambda x:x['dividends_taxes']/x['income']*100,
       "diplo_pacts|MINMAX_start0,35MINMAX_end":lambda x:x['diplo_pacts']/x['income']*100,
       "minting|MINMAX_start0,70MINMAX_end":lambda x:x['minting']/x['income']*100,
       "tariffs|MINMAX_start0,15MINMAX_end":lambda x:x['tariffs']/x['income']*100,
       "gov_dividends|MINMAX_start0,30MINMAX_end":lambda x:x['gov_dividends']/x['income']*100,
       "investment|MINMAX_start0,50MINMAX_end":lambda x:x['investment']/x['income']*100,
       "additional_income|MINMAX_start0,30MINMAX_end":lambda x:x['additional_income']/x['income']*100,
    },
    "13_expenses_breakdown_by_percent_of_income":{
        "gov_cost|MINMAX_start0,100MINMAX_end":lambda x:x['gov_cost']/x['income']*100,
        "mil_cost(zoom)|MINMAX_start0,50MINMAX_end":lambda x:x['mil_cost']/x['income']*100,
        "mil_cost|MINMAX_start0,150MINMAX_end":lambda x:x['mil_cost']/x['income']*100,
        "const_cost|MINMAX_start0,100MINMAX_end":lambda x:x['const_cost']/x['income']*100,
        "subsidies_cost|MINMAX_start0,40MINMAX_end":lambda x:x['subsidies_cost']/x['income']*100,
        "interest|MINMAX_start0,50MINMAX_end":lambda x:x['interest']/x['income']*100,
        "diplo_pact_costs|MINMAX_start0,40MINMAX_end":lambda x:x['diplo_pact_costs']/x['income']*100,
        "welfare_cost|MINMAX_start0,30MINMAX_end":lambda x:x['welfare_cost']/x['income']*100,
        "nationally_ownded_losses|MINMAX_start0,10MINMAX_end":lambda x:x['losses_from_nationally_ownded_buildings']/x['income']*100,
        "additional_expenses|MINMAX_start0,20MINMAX_end":lambda x:x['additional_expenses']/x['income']*100,
    },
    "14_construction_(cost_includes_wages_for_construction_workers)":{
        "construction_output|0":lambda x:x['construction_output'],
        "cumulative_output|CUMSUM":lambda x:x['construction_output'],
        "construction_spending":lambda x:x['const_cost'],
        "avg_cost_per_output|SMOOTHBIG_MINMAX_start500,2000MINMAX_end":lambda x:x['const_cost']*simple_inv(x['construction_output']*max(0,(1-FREE_CONSTRUCTION*simple_inv(x['construction_base'])))),
    },
    "15_population":{
        "population|0":lambda x:x['population'],
        "population_LOG":lambda x:x['population'],
        "fully_accepted_population|0":lambda x:x['fully_accepted_population'],
        "percent_fully_accepted_population":lambda x:100*x['fully_accepted_population']/x['population']
    },
    "16_employment":{
        "workforce_ratio":lambda x:100*(x['population_salaried_workforce']+x['population_subsisting_workforce']+x['population_unemployed_workforce'])/x['population'],
        "salaried_workforce|0":lambda x:x['population_salaried_workforce'],
        "percent_of_workforce_salaried|0":lambda x:100*x['population_salaried_workforce']/x['workforce'],
        #"peasants|":lambda x:x['population_subsisting_workforce'],
        #"percent_of_workforce_peasants|":lambda x:100*x['population_subsisting_workforce']/x['workforce'],
        #"unemployed|":lambda x:x['population_unemployed_workforce'],
        "percent_of_workforce_unemployed|0":lambda x:100*x['population_unemployed_workforce']/x['workforce'],
        #"laborers|":lambda x:x['population_laborer_workforce'],
        "percent_of_workforce_laborers|0":lambda x:100*x['population_laborer_workforce']/x['workforce'],
    },
    "17_military|BLOCS":{
        "prestige|BLOCS0":lambda x:x['prestige'],
        "soldiers,_sailors_and_airmen|BLOCS0":lambda x:x['population_military_workforce'],
        "military_spending|BLOCS0":lambda x:x['mil_cost'],
        #"infamy|NOBLOCS":lambda x:x['infamy'],
    },
    "18_tech":{
        "technology|":lambda x:x['technology'],
        "literacy|0":lambda x:100*x['literacy'],
        "university_spending|0":lambda x:x['uni_cost'],
    },
    #"19_egalitarian":{
    #    "sol|":lambda x:x['sol'],
    #    "primary_cultures_sol|":lambda x:x['primary_cultures_standard_of_living']/x['primary_cultures_population'],
    #    "gdp_per_capita|":lambda x:x['gdp']/x['population'],
    #    "percent_of_radicals|0":lambda x:100*x['population_radicals']/x['population'],
    #},
    "19_egalitarian":{
        "30_sol|":lambda x:x['sol'],
        "31_primary_cultures_sol|":lambda x:x['primary_cultures_standard_of_living']/(1+x['primary_cultures_population']),
        "32_gdp_per_capita|":lambda x:x['gdp']/(1+x['population']),
        "33_average_wealth|":lambda x:x['total_wealth']/(1+x['population']),
        "35_base_wage|":lambda x:x['base_wage']/192.4,
        "34_average_productivity|0":lambda x:x['average_productivity'],
        "38_percent_of_radicals|":lambda x:100*x['population_radicals']/(1+x['population']),
        "39_percent_of_loyalists|":lambda x:100*x['population_loyalists']/(1+x['population']),   
    },
    "94_special":{
       "dividends_taxes|0":lambda x:x['dividends_taxes'],
       "gov_dividends|0":lambda x:x['gov_dividends'],
       "investment|0":lambda x:x['investment'],
       "gov_dividends+investment|0":lambda x:x['gov_dividends']+x['investment'],
       "gov_dividends+investment+dividends_taxes|0":lambda x:x['gov_dividends']+x['dividends_taxes']+x['investment'],
    },
    "96_jobs_by_percent_of_workforce":{
        "slaves":lambda x:x['population_workforce_by_profession_slaves']/x['workforce']*100,

        "peasants":lambda x:x['population_workforce_by_profession_peasants']/x['workforce']*100,
        "laborers":lambda x:x['population_workforce_by_profession_laborers']/x['workforce']*100,
        "servicemen":lambda x:x['population_workforce_by_profession_servicemen']/x['workforce']*100,
        "clerks":lambda x:x['population_workforce_by_profession_clerks']/x['workforce']*100,
        "machinists":lambda x:x['population_workforce_by_profession_machinists']/x['workforce']*100,

        "academics":lambda x:x['population_workforce_by_profession_academics']/x['workforce']*100,
        "bureaucrats":lambda x:x['population_workforce_by_profession_bureaucrats']/x['workforce']*100,
        "clergymen":lambda x:x['population_workforce_by_profession_clergymen']/x['workforce']*100,
        "engineers":lambda x:x['population_workforce_by_profession_engineers']/x['workforce']*100,
        "farmers":lambda x:x['population_workforce_by_profession_farmers']/x['workforce']*100,
        "officers":lambda x:x['population_workforce_by_profession_officers']/x['workforce']*100,
        "shopkeepers":lambda x:x['population_workforce_by_profession_shopkeepers']/x['workforce']*100,

        "aristocrats":lambda x:x['population_workforce_by_profession_aristocrats']/x['workforce']*100,
        "capitalists":lambda x:x['population_workforce_by_profession_capitalists']/x['workforce']*100,
    },
    "96_strata_by_percent_of_population":{
        "peasant":lambda x:x['population_by_profession_peasants']/x['population']*100,
        "population_lower_strata-non-peasant":lambda x:(x['population_lower_strata']-x['population_by_profession_peasants'])/x['population']*100,
        "population_middle_strata":lambda x:x['population_middle_strata']/x['population']*100,
        "population_upper_strata":lambda x:x['population_upper_strata']/x['population']*100,
    },
    "97_companies":{
        "levels":lambda x:x['total_company_levels'],
        #"levels_LOG":lambda x:x['total_company_levels'],
        "company_levels_as_PERCENT_of_country_buildings":lambda x:100*x['total_company_levels']/x['buildings'],
        "income":lambda x:x['total_company_ownership_income'],
        "income_LOG":lambda x:x['total_company_ownership_income'],
        "max_levels":lambda x:x['max_company_levels'],
        "max_revenue":lambda x:x['max_company_revenue'],
        "max_productivity":lambda x:x['max_company_productivity'],
        "max_prosperity":lambda x:x['max_company_prosperity'],
        "avg_prosperity":lambda x:x['total_company_prosperity_levels']*simple_inv(x['total_company_levels']),
    }
}

if TESTING_QUICK_PLOT:
    #plot_names_and_funs = {
    #    "10_gdp":{
    #        "10_gdp|0":lambda x:x['gdp'],
    #        "10_gdp_LOG":lambda x:x['gdp'],
    #        "PERCENT_OF_WORLD_gdp_LOG|BOTH":lambda x:x['gdp']},
    #}
    plot_names_and_funs = {
        "10_score":{
            "10_score|0":score,
            "10_score_LOG": score,
            "PERCENT_OF_WORLD_score_LOG|BOTH":score,
        }
    }


# In[ ]:





# In[9]:


 #       DATA[game_date][tag]["max_company_levels"]=0
  #      DATA[game_date][tag]["max_company_prosperity"]=0
   #     DATA[game_date][tag]["max_company_revenue"]=0
#
 #       DATA[game_date][tag]["total_company_revenue"]=0
  #      DATA[game_date][tag]["total_company_prosperity_levels"]=0
   #     DATA[game_date][tag]["total_company_levels"]=0
#
 #       DATA[game_date][tag]["total_company_ownership_income"]=0
  #      DATA[game_date][tag]["total_company_cash_reserves"]=0
   #     DATA[game_date][tag]["total_company_staffing"]=0

     #   DATA[game_date][tag]["total_company_salary_rate"]=0
    #    DATA[game_date][tag]["total_company_profit_after_reserves"]=0
 #       DATA[game_date][tag]["total_company_ownership_income"]=0
#        DATA[game_date][tag]["total_company_profit_after_investments"]=0
   #     DATA[game_date][tag]["total_company_income_taxes"]=0
  #      DATA[game_date][tag]["total_company_dividends_taxes"]=0
    #    DATA[game_date][tag]["total_company_dividends"]=0
     #   DATA[game_date][tag]["total_companies"]=0


# ### Line funs old

# In[10]:


plot_names_and_funs_old = {



    "10_gdp":{
        "10_gdp":lambda x:x['gdp'],
        "10_gdp_LOG":lambda x:x['gdp'],
        "PERCENT_OF_WORLD_gdp_LOG|BOTH":lambda x:x['gdp']},
    ## Hegemony military

    "11_income_(investment_included)":{
        "income":lambda x:x['income'],
        "income_LOG":lambda x:x['income'],
        "discretionary|0":discretionary_income,
        "discretionary_LOG|0":discretionary_income,
        "gold_reserves_plus_debt_limit":lambda x:x['money']+x['investment_pool']-x['principal']+x['credit'],
    },
    "12_income_breakdown_by_percent":{
        "income_taxes":lambda x:x['income_taxes']/x['income']*100,
        "poll_taxes":lambda x:x['poll_taxes']/x['income']*100,
        "consumption_taxes":lambda x:x['consumption_taxes']/x['income']*100,
        "dividends_taxes":lambda x:x['dividends_taxes']/x['income']*100,
        #"diplo_pacts":lambda x:x['diplo_pacts']/x['income']*100,
        #"minting":lambda x:x['minting']/x['income']*100,
        #"tariffs":lambda x:x['tariffs']/x['income']*100,
        "gov_dividends":lambda x:x['gov_dividends']/x['income']*100,
        "investment":lambda x:x['investment']/x['income']*100,
        #"additional_income":lambda x:x['additional_income']/x['income']*100,
    },
    "13_expensives_breakdown_by_percent_of_income":{
        "gov_cost":lambda x:x['gov_cost']/x['income']*100,
        "mil_cost":lambda x:x['mil_cost']/x['income']*100,
        "const_cost":lambda x:x['const_cost']/x['income']*100,
        #"subsidies_cost":lambda x:x['subsidies_cost']/x['income']*100,
        "interest":lambda x:x['interest']/x['income']*100,
        #"diplo_pact_costs":lambda x:x['diplo_pact_costs']/x['income']*100,
        "welfare_cost":lambda x:x['welfare_cost']/x['income']*100,
        #"nationally_ownded_losses":lambda x:x['losses_from_nationally_ownded_buildings']/x['income']*100,
        #"additional_expenses":lambda x:x['additional_expenses']/x['income']*100,
    },
    "14_construction_(cost_includes_wages_for_construction_workers)":{
        "construction_output|0":lambda x:x['construction_output'],
        "cumulative_output|CUMSUM":lambda x:x['construction_output'],
        "construction_spending":lambda x:x['const_cost'],
        "avg_cost_per_output":lambda x:x['const_cost']*simple_inv(x['construction_output']*max(0,(1-FREE_CONSTRUCTION*simple_inv(x['construction_base'])))),
    },
    "15_population":{
        "population":lambda x:x['population'],
        "population_LOG":lambda x:x['population'],
        "fully_accepted_population":lambda x:x['fully_accepted_population'],
        "percent_fully_accepted_population":lambda x:100*x['fully_accepted_population']/x['population']
    },
    "16_employment":{
        "workforce_ratio":lambda x:100*(x['population_salaried_workforce']+x['population_subsisting_workforce']+x['population_unemployed_workforce'])/x['population'],
        "salaried_workforce|":lambda x:x['population_salaried_workforce'],
        "percent_of_workforce_salaried|":lambda x:100*x['population_salaried_workforce']/x['workforce'],
        #"peasants|":lambda x:x['population_subsisting_workforce'],
        "percent_of_workforce_peasants|":lambda x:100*x['population_subsisting_workforce']/x['workforce'],
        #"unemployed|":lambda x:x['population_unemployed_workforce'],
        "percent_of_workforce_unemployed|":lambda x:100*x['population_unemployed_workforce']/x['workforce'],
        #"laborers|":lambda x:x['population_laborer_workforce'],
        "percent_of_workforce_laborers|":lambda x:100*x['population_laborer_workforce']/x['workforce'],
    },
    "17_military":{
        "soldiers,_sailors_and_airmen|":lambda x:x['population_military_workforce'],
        "military_spending":lambda x:x['mil_cost'],
        "prestige":lambda x:x['prestige'],
        "infamy|":lambda x:x['infamy'],
    },
    "18_tech":{
        "technology|":lambda x:x['technology'],
        "literacy|":lambda x:100*x['literacy'],
        "university_spending":lambda x:x['uni_cost'],
    },
    "19_egalitarian":{
        "30_sol|":lambda x:x['sol'],
        "31_primary_cultures_sol|":lambda x:x['primary_cultures_standard_of_living']/x['primary_cultures_population'],
        "32_gdp_per_capita|":lambda x:x['gdp']/x['population'],
        "33_average_wealth|":lambda x:x['total_wealth']/x['population'],
        "35_base_wage|":lambda x:x['base_wage']/192.4,
        "34_average_productivity|0":lambda x:x['average_productivity'],
        "38_percent_of_radicals|":lambda x:100*x['population_radicals']/x['population'],
        "39_percent_of_loyalists|":lambda x:100*x['population_loyalists']/x['population'],   
    },
    "90_PERCENT_OF_WORLD_gdp_LOG|BOTH":lambda x:x['gdp'],
    "92_income_breakdown_by_percent":{
        "income_taxes":lambda x:x['income_taxes']/x['income']*100,
        "poll_taxes":lambda x:x['poll_taxes']/x['income']*100,
        "consumption_taxes":lambda x:x['consumption_taxes']/x['income']*100,
        "dividends_taxes":lambda x:x['dividends_taxes']/x['income']*100,
        "diplo_pacts":lambda x:x['diplo_pacts']/x['income']*100,
        "minting":lambda x:x['minting']/x['income']*100,
        "tariffs":lambda x:x['tariffs']/x['income']*100,
        "gov_dividends":lambda x:x['gov_dividends']/x['income']*100,
        "investment":lambda x:x['investment']/x['income']*100,
        "additional_income":lambda x:x['additional_income']/x['income']*100,
    },
    "93_expensives_breakdown_by_percent_of_income":{
        "gov_cost":lambda x:x['gov_cost']/x['income']*100,
        "mil_cost":lambda x:x['mil_cost']/x['income']*100,
        "const_cost":lambda x:x['const_cost']/x['income']*100,

        #"gov_slaves_cost":lambda x:x['gov_slaves_cost']/x['expenses']*100
        #"gov_goods_cost":lambda x:x['gov_goods_cost']/x['expenses']*100,
        #"gov_wage_cost":lambda x:x['gov_wage_cost']/x['expenses']*100,
        "unknown_cost_1":lambda x:x['unknown_cost_1']/x['income']*100,
        #"mil_goods_cost":lambda x:x['mil_goods_cost']/x['expenses']*100,
        #"mil_wage_cost":lambda x:x['mil_wage_cost']/x['expenses']*100,
        #"const_goods_cost":lambda x:x['const_goods_cost']/x['expenses']*100,
        "subsidies_cost":lambda x:x['subsidies_cost']/x['income']*100,
        "interest":lambda x:x['interest']/x['income']*100,
        "diplo_pact_costs":lambda x:x['diplo_pact_costs']/x['income']*100,
        "unknown_cost_2":lambda x:x['unknown_cost_2']/x['income']*100,
        "welfare_cost":lambda x:x['welfare_cost']/x['income']*100,
        "nationally_ownded_losses":lambda x:x['losses_from_nationally_ownded_buildings']/x['income']*100,
        "additional_expenses":lambda x:x['additional_expenses']/x['income']*100,
    },
    "94_special":{
        "dividends_taxes":lambda x:x['dividends_taxes'],
        "gov_dividends":lambda x:x['gov_dividends'],
        "investment":lambda x:x['investment'],
        "gov_dividends+investment":lambda x:x['gov_dividends']+x['investment'],
    },
    "95_jobs":{
        "slaves":lambda x:x['population_workforce_by_profession_slaves'],

        "peasants":lambda x:x['population_workforce_by_profession_peasants'],
        "laborers":lambda x:x['population_workforce_by_profession_laborers'],
        "servicemen":lambda x:x['population_workforce_by_profession_servicemen'],
        "clerks":lambda x:x['population_workforce_by_profession_clerks'],
        "machinists":lambda x:x['population_workforce_by_profession_machinists'],

        "academics":lambda x:x['population_workforce_by_profession_academics'],
        "bureaucrats":lambda x:x['population_workforce_by_profession_bureaucrats'],
        "clergymen":lambda x:x['population_workforce_by_profession_clergymen'],
        "engineers":lambda x:x['population_workforce_by_profession_engineers'],
        "farmers":lambda x:x['population_workforce_by_profession_farmers'],
        "officers":lambda x:x['population_workforce_by_profession_officers'],
        "shopkeepers":lambda x:x['population_workforce_by_profession_shopkeepers'],

        "aristocrats":lambda x:x['population_workforce_by_profession_aristocrats'],
        "capitalists":lambda x:x['population_workforce_by_profession_capitalists'],
    },
    "97_jobs_pops":{
        "slaves":lambda x:x['population_by_profession_slaves'],

        "peasants":lambda x:x['population_by_profession_peasants'],
        "laborers":lambda x:x['population_by_profession_laborers'],
        "servicemen":lambda x:x['population_by_profession_servicemen'],
        "clerks":lambda x:x['population_by_profession_clerks'],
        "machinists":lambda x:x['population_by_profession_machinists'],

        "academics":lambda x:x['population_by_profession_academics'],
        "bureaucrats":lambda x:x['population_by_profession_bureaucrats'],
        "clergymen":lambda x:x['population_by_profession_clergymen'],
        "engineers":lambda x:x['population_by_profession_engineers'],
        "farmers":lambda x:x['population_by_profession_farmers'],
        "officers":lambda x:x['population_by_profession_officers'],
        "shopkeepers":lambda x:x['population_by_profession_shopkeepers'],

        "aristocrats":lambda x:x['population_by_profession_aristocrats'],
        "capitalists":lambda x:x['population_by_profession_capitalists'],
    },
    "96_jobs_by_percent_of_workforce":{
        "slaves":lambda x:x['population_workforce_by_profession_slaves']/x['workforce']*100,

        "peasants":lambda x:x['population_workforce_by_profession_peasants']/x['workforce']*100,
        "laborers":lambda x:x['population_workforce_by_profession_laborers']/x['workforce']*100,
        "servicemen":lambda x:x['population_workforce_by_profession_servicemen']/x['workforce']*100,
        "clerks":lambda x:x['population_workforce_by_profession_clerks']/x['workforce']*100,
        "machinists":lambda x:x['population_workforce_by_profession_machinists']/x['workforce']*100,

        "academics":lambda x:x['population_workforce_by_profession_academics']/x['workforce']*100,
        "bureaucrats":lambda x:x['population_workforce_by_profession_bureaucrats']/x['workforce']*100,
        "clergymen":lambda x:x['population_workforce_by_profession_clergymen']/x['workforce']*100,
        "engineers":lambda x:x['population_workforce_by_profession_engineers']/x['workforce']*100,
        "farmers":lambda x:x['population_workforce_by_profession_farmers']/x['workforce']*100,
        "officers":lambda x:x['population_workforce_by_profession_officers']/x['workforce']*100,
        "shopkeepers":lambda x:x['population_workforce_by_profession_shopkeepers']/x['workforce']*100,

        "aristocrats":lambda x:x['population_workforce_by_profession_aristocrats']/x['workforce']*100,
        "capitalists":lambda x:x['population_workforce_by_profession_capitalists']/x['workforce']*100,
    },

}
#def sum_all_jobs_pop(x):
#    return x['population_by_profession_academics']+x['population_by_profession_aristocrats']+x['population_by_profession_bureaucrats']+x['population_by_profession_capitalists']+x['population_by_profession_clergymen']+x['population_by_profession_clerks']+x['population_by_profession_engineers']+x['population_by_profession_farmers']+x['population_by_profession_laborers']+x['population_by_profession_machinists']+x['population_by_profession_officers']+x['population_by_profession_peasants']+x['population_by_profession_shopkeepers']+x['population_by_profession_slaves']+x['population_by_profession_servicemen']
#def sum_all_jobs_work(x):
#    return x['population_workforce_by_profession_academics']+x['population_workforce_by_profession_aristocrats']+x['population_workforce_by_profession_bureaucrats']+x['population_workforce_by_profession_capitalists']+x['population_workforce_by_profession_clergymen']+x['population_workforce_by_profession_clerks']+x['population_workforce_by_profession_engineers']+x['population_workforce_by_profession_farmers']+x['population_workforce_by_profession_laborers']+x['population_workforce_by_profession_machinists']+x['population_workforce_by_profession_officers']+x['population_workforce_by_profession_peasants']+x['population_workforce_by_profession_shopkeepers']+x['population_workforce_by_profession_slaves']+x['population_workforce_by_profession_servicemen']

#plot_names_and_funs_deng = {
#    "999_test":{
#        "all_jobs":lambda  x:sum_all_jobs_work(x)-x['workforce'],
#        "pop dif":lambda  x:sum_all_jobs_pop(x)-x['population'],
#    }
#}


# ### TREE

# In[11]:


tree_plots = {
    "00_GDP":lambda x: x["gdp"],
    "01_Population":lambda x: x["population"],
    "02_Prestige":lambda x:x['prestige'],
    "03_Discretionary Income":discretionary_income,
    "04_Gold Reserves + Debt Limit":lambda x:x['money']+x['investment_pool']-x['principal']+x['credit'],
    "05_employed_population":lambda x:x['population_salaried_workforce'],
    "06_Soldiers, Sailors and Airmen" : lambda x:x['population_military_workforce'],
    "07_Military Spending":lambda x:x['mil_cost'],
    "08_fully_accepted_population":lambda x:x['fully_accepted_population'],
    "09_Radicals":lambda x:x['population_radicals'],
    #"09_Loyalists_(no_china)":lambda x:x['population_loyalists'],
}


# # COPY FILES

# In[12]:


destination_folder = LOAD_v3_folder
file_destination = destination_folder
if not os.path.exists(file_destination):
    os.makedirs(file_destination)
current_time = time.time()
if ENABLE_auto_move:
    temp_files_times = {}
    from_file_location = VICTORIA_3_FILE_SAVE_LOCATION
    path = from_file_location
    save_files = glob.glob(path+"/*")

    for file in save_files:
        ti_c = os.path.getctime(file)
        ti_m = os.path.getmtime(file)
        #print(file,ti_c,ti_m)

        if "autosave" not in file and current_time - ti_m < copy_timing_period:
            #print(file,ti_c,ti_m)
            #print(file)
            temp_files_times[file]=ti_m
            file_destination_name = file.split("\\")[-1]
            to_path = file_destination + "\\" + file_destination_name
            #shutil.move(file, to_path)

    temp_files_times = {k: v for k, v in sorted(temp_files_times.items(), key=lambda item: -item[1])}
    temp_files_times = list(temp_files_times)
    for file in temp_files_times:
        print(file)
        file_destination_name = file.split("\\")[-1]
        to_path = file_destination + "\\" + file_destination_name
        if file == temp_files_times[0]:
            shutil.copy(file, to_path)
        else:
            shutil.move(file, to_path)
    temp_files_times


# # FUNCTIONS

# ## Plotting FUNCTIONS 2

# In[13]:


def to_num(x):
    if x in ["","{"]:
        return 0
    else:
        return float(x)
def rgb2rgb(x):
    if type(x) == type(""):
        x=[int(i) for i in x.replace("  "," ").split(" ")]
    hexkey = "0123456789ABCDEF"
    x = [x[0]%256, x[1]%256,x[2]%256]
    out = "#"
    out += hexkey[x[0]//16] + hexkey[x[0]-x[0]//16*16]
    out += hexkey[x[1]//16] + hexkey[x[1]-x[1]//16*16]
    out += hexkey[x[2]//16] + hexkey[x[2]-x[2]//16*16]
    return out
def hex2list(x):
    x=x.upper()
    hexkey2= {"0":0,"1":1,"2":2,"3":3,"4":4,"5":5,"6":6,"7":7,"8":8,"9":9,"A":10,"B":11,"C":12,"D":13,"E":14,"F":15}
    out = [
        16*hexkey2[x[1]]+hexkey2[x[2]],
        16*hexkey2[x[3]]+hexkey2[x[4]],
        16*hexkey2[x[5]]+hexkey2[x[6]],
    ]
    return out
def list2hex(x):
    hexkey = "0123456789ABCDEF"
    out = "#"
    out += hexkey[x[0]//16] + hexkey[x[0]-x[0]//16*16]
    out += hexkey[x[1]//16] + hexkey[x[1]-x[1]//16*16]
    out += hexkey[x[2]//16] + hexkey[x[2]-x[2]//16*16]
    return out
def get_between(txt,start_end_txt):
    if (start_end_txt[0] not in txt):# or (start_end_txt[1] not in txt):
        return ''
    txt2 = txt[len(start_end_txt[0])+txt.find(start_end_txt[0]):]
    return txt2[:txt2.find(start_end_txt[1])]
def get_date_from_save_txt(txt):
    start_end_txt = ["game_date=","\n"]
    game_date = get_between(txt,start_end_txt)
    game_date = [int(i) for i in game_date.split(".")]
    game_date = game_date[0]+(game_date[1]-1)/12 + (game_date[2]-1)/365
    return game_date
def get_brightness(col):
    if "#" not in col:
        rgb = mcolors.to_rgb(col)
        return rgb[0]*0.299+0.587*rgb[1] + 0.114*rgb[2]
        #return  sum(mcolors.to_rgb(col))/3
    #return sum(hex2list("#FFAABB"))/255/3
    rgb = hex2list(col)
    return (rgb[0]*0.299+0.587*rgb[1] + 0.114*rgb[2])/255
def vic3col_to_hex(color): ## NOT AT ALL good or even slightly done
    if "rgb" in color:
        color = color + 1
        #DATA_blocs[max(years)] look at this for inspo
    return None



# In[14]:


#DATA_blocs[max(years)]
'sally is a cool girl'[-1:-1]


# In[15]:


get_between('sally is a cool girl',['ad','lly'])


# ## DATA FUNCTIONS

# ### power blocks

# In[16]:


def txt_to_dict_power_blocks(txt):
    ### CLEANING ALITTLE 
    start_end_txt = ["power_bloc_manager","travel_node_manager"]
    txt = txt[txt.find(start_end_txt[0]):]
    txt = txt[len(start_end_txt[0]):txt.find(start_end_txt[1])]

    cur_data = {}

    split_up = txt.split("={\n\tstatus=")
    numbers = [i.split('\n')[-1] for i in split_up[:-1]]
    temp_other_data = split_up[1:]
    for i,txt2 in enumerate(temp_other_data):
        num = numbers[i]
        cur_data[num]={}

        txt2=txt2.replace("localized_name","power_bloc_name")
        txt2=txt2.replace("custom","power_bloc_name")

        start_end_txt = ["founding_date=","\n"]
        txt3 = get_between(txt2,start_end_txt)
        cur_data[num]["founding_date"] = txt3

        start_end_txt = ["power_bloc_name=","\n"]
        txt3 = get_between(txt2,start_end_txt)
        cur_data[num]["power_bloc_name"] = txt3
        txt3 = txt3.replace("\\","").replace("_"," ")
        if txt3[0] == "\"" and txt3[-1] == "\"":
            txt3 = txt3[1:-1]
        else:
            txt3 = " ".join([i.capitalize() for i in txt3.split(" ")])
        cur_data[num]["name"] = txt3

        start_end_txt = ["map_color=","\n"]
        txt3 = get_between(txt2,start_end_txt)
        cur_data[num]["map_color"] = txt3

        start_end_txt = ["identity=","\n"]
        txt3 = get_between(txt2,start_end_txt)
        cur_data[num]["identity"] = txt3

        start_end_txt = ["founder_definition=","\n"]
        txt3 = get_between(txt2,start_end_txt)
        cur_data[num]["founder_definition"] = txt3

        start_end_txt = ["founder=","\n"]
        txt3 = get_between(txt2,start_end_txt)
        cur_data[num]["founder"] = txt3

        start_end_txt = ["leader=","\n"]
        txt3 = get_between(txt2,start_end_txt)
        cur_data[num]["leader"] = txt3

        start_end_txt = ["cohesion=","\n"]
        txt3 = get_between(txt2,start_end_txt)
        cur_data[num]["cohesion"] = to_num(txt3)

        start_end_txt = ["previous_name=","\n"]
        txt3 = get_between(txt2,start_end_txt)
        cur_data[num]["previous_name"] = txt3




    return cur_data


# ### big single tag

# In[17]:


## FOLLowing line severs no                                
all_stats = ["const_wage_cost","uni_goods_cost","uni_wage_cost","uni_cost","expenses","additional_expenses","gov_goods_cost","gov_wage_cost","mil_goods_cost","mil_wage_cost","const_goods_cost","subsidies_cost","interest","diplo_pact_costs","welfare_cost","losses_from_nationally_ownded_buildings","gov_cost","mil_cost","const_cost","gov_income","additional_income","income_taxes","poll_taxes","consumption_taxes","dividends_taxes","diplo_pacts","investment_pool_transfer","minting","tariffs","gov_dividends","direct_income","investment","income","infamy","average_productivity","money","base_wage","credit","principal","tax_level_counter","investment_pool","government_cash_reserves_ownership","gdp","prestige","literacy","sol","population_lower_strata","population_middle_strata","population_upper_strata","population_radicals","population_loyalists","population_salaried_workforce","population_subsisting_workforce","population_unemployed_workforce","population_government_workforce","population_military_workforce","population_laborer_workforce","military_political_strength","total_wealth","primary_cultures_population","primary_cultures_standard_of_living","population_political_participants","workforce","population","fully_accepted_population_lower_strata","fully_accepted_population_middle_strata","fully_accepted_population_upper_strata","fully_accepted_population","previous_definitions"]

CATEGORICAL_STATS = ["market","market_capital","capital","power_bloc_as_core","previous_definitions","cultures","religion","country_type","SAVE_TAG_ID","subject_relationships","acquired_technologies"]

culture_religion_stats = ["population_by_culture","population_by_religion",
                          "political_participants_by_culture","political_participants_by_religion",
                          "wealth_by_culture","wealth_by_religion",
                          "military_pol_str_by_culture","military_pol_str_by_religion",
                          "standard_of_living_by_culture","standard_of_living_by_religion"]
CATEGORICAL_STATS+=culture_religion_stats
def txt_to_dict_single(txt2):
    tag_data = {}
    if "previous_definitions={" in txt2:
        start_end_txt = ["previous_definitions={ "," }"]
        cur_pref_defs = get_between(txt2,start_end_txt)
        tag_data["previous_definitions"] = cur_pref_defs.split(" ")
    #else:
    #    tag_data["previous_definitions"] = 

    ### Contruction wages
    start_end_txt = ["building_construction_sector=","\n"]
    txt3 = txt2[txt2.find(start_end_txt[0]):]
    txt3 = txt3[len(start_end_txt[0]):txt3.find(start_end_txt[1])]
    tag_data["const_wage_cost"] = to_num(txt3)

    ### Uni cost
    start_end_txt = ["government_goods={","government_wages={"]
    txt3 = get_between(txt2,start_end_txt)
    start_end_txt = ["building_university=","\n"]
    txt3 = get_between(txt3,start_end_txt)
    tag_data["uni_goods_cost"] = to_num(txt3)

    start_end_txt = ["government_wages={","military_goods={"]
    txt3 = get_between(txt2,start_end_txt)
    start_end_txt = ["building_university=","\n"]
    txt3 = get_between(txt3,start_end_txt)
    tag_data["uni_wage_cost"] = to_num(txt3)
    tag_data["uni_cost"] = tag_data["uni_goods_cost"]+tag_data["uni_wage_cost"]




    ### EXPENSES
    start_end_txt = ["weekly_expenses={ "," }"]
    txt3 = txt2[txt2.find(start_end_txt[0]):]
    txt3 = txt3[len(start_end_txt[0]):txt3.find(start_end_txt[1])]
    expesnses = [float(i) for i in txt3.split(" ")]
    tag_data["expenses"] = sum(expesnses)
    tag_data["additional_expenses"] = expesnses[0]
    tag_data["gov_slaves_cost"] = expesnses[1]
    tag_data["gov_goods_cost"] = expesnses[2]
    tag_data["gov_wage_cost"] = expesnses[3]
    tag_data["unknown_cost_1"] = expesnses[4]##################################################################
    tag_data["mil_goods_cost"] = expesnses[5]
    tag_data["mil_wage_cost"] = expesnses[6]
    tag_data["const_goods_cost"] = expesnses[7]
    tag_data["subsidies_cost"] = expesnses[8]
    tag_data["interest"] = expesnses[9]
    tag_data["diplo_pact_costs"] = expesnses[10]
    tag_data["unknown_cost_2"] = expesnses[11]###################################################################
    tag_data["welfare_cost"] = expesnses[12]
    tag_data["losses_from_nationally_ownded_buildings"] = expesnses[13]
    tag_data["gov_cost"] = tag_data["gov_goods_cost"]+tag_data["gov_wage_cost"]+tag_data["gov_slaves_cost"]
    tag_data["mil_cost"] = tag_data["mil_goods_cost"]+tag_data["mil_wage_cost"]
    tag_data["const_cost"] = tag_data["const_goods_cost"]+tag_data["const_wage_cost"]

    ### INCOME
    start_end_txt = ["weekly_income={ "," }"]
    txt3 = txt2[txt2.find(start_end_txt[0]):]
    txt3 = txt3[len(start_end_txt[0]):txt3.find(start_end_txt[1])]
    income = [to_num(i) for i in txt3.split(" ")]
    tag_data["gov_income"] = sum(income)
    tag_data["additional_income"] = income[0]
    tag_data["income_taxes"] = income[1]
    tag_data["poll_taxes"] = income[2]
    tag_data["consumption_taxes"] = income[3]
    tag_data["dividends_taxes"] = income[4]#THIS IS JUST A GUESS
    tag_data["diplo_pacts"] = income[5]
    #tag_data["?????"] = income[6]
    tag_data["investment_pool_transfer"] = income[7]
    tag_data["minting"] = income[8]
    tag_data["tariffs"] = income[9]
    tag_data["gov_dividends"] = income[10]
    #tag_data["???"] = income[11]
    #tag_data["???"] = income[12]
    #tag_data["???"] = income[13]
    tag_data["direct_income"] = sum(income)-income[7]

    ### investment [money added to investment pool perweek]
    start_end_txt = ["investment={\n","}\n"]
    txt3 = txt2[txt2.find(start_end_txt[0]):]
    txt3 = txt3[len(start_end_txt[0]):txt3.find(start_end_txt[1])]
    txt3 = txt3.split("\n")[:-1]
    investment = sum([float(i.split("=")[1]) for i in txt3])
    tag_data["investment"] = investment
    tag_data["income"] = tag_data["direct_income"]+investment

    ############ WOO HOOO
    temp_stuff = """
    infamy
    average_productivity
    legitimacy
    money
    base_wage
    credit
    principal
    tax_level_counter
    investment_pool
    government_cash_reserves_ownership
    market
    market_capital
    capital
    power_bloc_as_core
    country_type
    """
    temp_stuff = temp_stuff.replace(" ","")
    temp_stuff = temp_stuff.split("\n")
    if temp_stuff[0] =="": temp_stuff = temp_stuff[1:]
    if temp_stuff[-1] =="":temp_stuff = temp_stuff[:-1]

    for i in temp_stuff:
        start_end_txt = [i+"=","\n"]
        txt3 = txt2[txt2.find(start_end_txt[0]):]
        txt3 = txt3[len(start_end_txt[0]):txt3.find(start_end_txt[1])]
        if i not in CATEGORICAL_STATS:
            tag_data[i] = to_num(txt3)
        else:
            tag_data[i] = txt3
    txt3=txt2.replace("_buildi","_Buildi")
    tag_data["buildings"] = to_num(get_between(txt3,["buildings=","\n"]))


            ### powerbloc is now handeled by part above, this part is commented out incase i need to undo
    ### POWERBLOC 
#    start_end_txt = ["power_bloc_as_core=","\n"]
#    txt3 = txt2[txt2.find(start_end_txt[0]):]
#    txt3 = txt3[len(start_end_txt[0]):txt3.find(start_end_txt[1])]
#    tag_data["power_bloc_as_core"] = txt3
#    if txt3 == "":
#        tag_data["power_bloc_as_core"] = "-1"


    ### gdp OLD
    start_end_txt = ["gdp={","prestige={"]
    txt3 = txt2[txt2.find(start_end_txt[0]):]
    txt3 = txt3[len(start_end_txt[0]):txt3.find(start_end_txt[1])]
    start_end_txt = ["values={ "," }"]
    txt3 = txt3[txt3.find(start_end_txt[0]):]
    txt3 = txt3[len(start_end_txt[0]):txt3.find(start_end_txt[1])]
    tag_data["gdp"] = [to_num(i) for i in txt3.split(" ")][-1]

    ## GDP NEW
    #if "flag=\"current_gdp\"" not in txt2:
    #    print(txt2[0:100])
    start_end_txt = ["flag=\"current_gdp\"","}"]
    txt3 = get_between(txt2,start_end_txt)
    start_end_txt = ["identity=","\n"]
    txt3 = get_between(txt3,start_end_txt)
    gdp2 = to_num(txt3)/100000
    if gdp2>0:
        tag_data["gdp"] = gdp2



    ### prestige
    start_end_txt = ["prestige={","literacy={"]
    txt3 = txt2[txt2.find(start_end_txt[0]):]
    txt3 = txt3[len(start_end_txt[0]):txt3.find(start_end_txt[1])]
    start_end_txt = ["values={ "," }"]
    txt3 = txt3[txt3.find(start_end_txt[0]):]
    txt3 = txt3[len(start_end_txt[0]):txt3.find(start_end_txt[1])]
    tag_data["prestige"] = [to_num(i) for i in txt3.split(" ")][-1]

    ### literacy
    start_end_txt = ["literacy={","avgsoltrend={"]
    txt3 = txt2[txt2.find(start_end_txt[0]):]
    txt3 = txt3[len(start_end_txt[0]):txt3.find(start_end_txt[1])]
    start_end_txt = ["values={ "," }"]
    txt3 = txt3[txt3.find(start_end_txt[0]):]
    txt3 = txt3[len(start_end_txt[0]):txt3.find(start_end_txt[1])]
    tag_data["literacy"] = [to_num(i) for i in txt3.split(" ")][-1]

    ### sol
    start_end_txt = ["avgsoltrend={","leverage={"]
    txt3 = txt2[txt2.find(start_end_txt[0]):]
    txt3 = txt3[len(start_end_txt[0]):txt3.find(start_end_txt[1])]
    start_end_txt = ["values={ "," }"]
    txt3 = txt3[txt3.find(start_end_txt[0]):]
    txt3 = txt3[len(start_end_txt[0]):txt3.find(start_end_txt[1])]
    tag_data["sol"] = [to_num(i) for i in txt3.split(" ")][-1]


    #### cutlures and religions
    start_end_txt = ["cultures={ "," }"]
    txt3 = txt2[txt2.find(start_end_txt[0]):]
    txt3 = txt3[len(start_end_txt[0]):txt3.find(start_end_txt[1])]
    tag_data["cultures"] = txt3.split(" ")
    #### cutlures and religions
    start_end_txt = ["religion=","\n"]
    txt3 = txt2[txt2.find(start_end_txt[0]):]
    txt3 = txt3[len(start_end_txt[0]):txt3.find(start_end_txt[1])]
    tag_data["religion"] = txt3



    ### CONSTRUCTION
    #### GOV CONSTRUCTION
    start_end_txt = ["government_queue={","\t\t\t} }"]
    txt3 = get_between(txt2,start_end_txt)
    tag_data["gov_construction_output"] = sum([float(i.split("\n")[0]) for i in txt3.split("\tconstruction_speed=")[1:]])
    tag_data["gov_construction_base"] = sum([float(i.split("\n")[0]) for i in txt3.split("base_construction_speed=")[1:]])


    #### PRIV CONSTRUCTION
    start_end_txt = ["private_queue={","\t\t\t} }"]
    txt3 = get_between(txt2,start_end_txt)
    tag_data["priv_construction_output"] = sum([float(i.split("\n")[0]) for i in txt3.split("\tconstruction_speed=")[1:]])
    tag_data["priv_construction_base"] = sum([float(i.split("\n")[0]) for i in txt3.split("base_construction_speed=")[1:]])


    tag_data["construction_base"] = tag_data["gov_construction_base"]+tag_data["priv_construction_base"]
    tag_data["construction_output"] = tag_data["gov_construction_output"]+tag_data["priv_construction_output"]




    ### POPULATION #########################
    start_end_txt = ["pop_statistics={","trend_population={"]
    txt3 = txt2[txt2.find(start_end_txt[0]):]
    txt3 = txt3[len(start_end_txt[0]):txt3.find(start_end_txt[1])]

    temp_stuff = """
    population_lower_strata
    population_middle_strata
    population_upper_strata
    population_radicals
    population_loyalists
    population_salaried_workforce
    population_subsisting_workforce
    population_unemployed_workforce
    population_government_workforce
    population_military_workforce
    population_laborer_workforce
    military_political_strength
    total_wealth
    primary_cultures_population
    primary_cultures_standard_of_living
    population_political_participants
    """
    temp_stuff = temp_stuff.replace(" ","")
    temp_stuff = temp_stuff.split("\n")
    if temp_stuff[0] =="": temp_stuff = temp_stuff[1:]
    if temp_stuff[-1] =="":temp_stuff = temp_stuff[:-1]

    for i in temp_stuff:
        start_end_txt = [i+"=","\n"]
        txt4 = txt3[txt3.find(start_end_txt[0]):]
        txt4 = txt4[len(start_end_txt[0]):txt4.find(start_end_txt[1])]
        tag_data[i] = to_num(txt4)


    #### PROFESSIONS
    #professions_list_key=["academics","aristocrats","capitalists","bureaucrats","clerks","engineers","farmers","laborers","clergymen","machinists","officers","peasants","shopkeepers","slaves","servicemen"]
    professions_list_key=["academics","aristocrats","bureaucrats","capitalists","clergymen","clerks","engineers","farmers","laborers","machinists","officers","peasants","shopkeepers","slaves","servicemen"]

    profession_stats = ["population_by_profession","population_workforce_by_profession","population_employable_qualifications"]
    for temp_profession_stat in profession_stats:
        start_end_txt = [temp_profession_stat+"={ "," }"]
        txt4 = txt3[txt3.find(start_end_txt[0]):]
        txt4 = txt4[len(start_end_txt[0]):txt4.find(start_end_txt[1])]
        for prof in professions_list_key:
            tag_data[temp_profession_stat+"_"+prof]=0
        for txt5 in txt4.split(" ")[1:]:
            txt5 = txt5.split("=")
            prof= professions_list_key[int(txt5[0])]
            tag_data[temp_profession_stat+"_"+prof]=int(txt5[1])
        #for txt5 in txt4.split(" ")[1:]:
        #    txt5 = txt5.split("=")
        #    prof= professions_list_key[int(txt5[0])]
        #    temp_dict[prof]=int(txt5[1])
        #temp_dict = {}
        #tag_data[temp_profession_stat]=temp_dict


    ## X by culture and religion

    for temp_culture_religion_stat in culture_religion_stats:
        start_end_txt = [temp_culture_religion_stat+"={","}"]
        txt4 = txt3[txt3.find(start_end_txt[0]):]
        txt4 = txt4[len(start_end_txt[0]):txt4.find(start_end_txt[1])]
        txt4 = txt4.replace("\t","")
        temp_dict = {}

        #for prof in professions_list_key:
        #    tag_data[temp_profession_stat+"_"+prof]=0
        for txt5 in txt4.split("\n")[1:-1]:
            txt5 = txt5.split("=")
            temp_dict[txt5[0]]= int(txt5[1])
        tag_data[temp_culture_religion_stat]=temp_dict




    ### WORKFORCE TOTAL
    tag_data["workforce"] = tag_data["population_salaried_workforce"] + tag_data["population_subsisting_workforce"] + tag_data["population_unemployed_workforce"]

    ### population (total)
    tag_data["population"] = tag_data["population_lower_strata"] + tag_data["population_middle_strata"] + tag_data["population_upper_strata"]

    ### fully_accepted_population_by_strata
    start_end_txt = ["fully_accepted_population_by_strata={ "," }"]
    txt4 = txt3[txt3.find(start_end_txt[0]):]
    txt4 = txt4[len(start_end_txt[0]):txt4.find(start_end_txt[1])]
    fully_accepted_population_by_strata = [float(i.split("=")[-1]) for i in txt4.split(" ")[1:]]
    while len(fully_accepted_population_by_strata)<3:
        fully_accepted_population_by_strata +=[0]
    tag_data["fully_accepted_population_lower_strata"] = fully_accepted_population_by_strata[0]
    tag_data["fully_accepted_population_middle_strata"] = fully_accepted_population_by_strata[1]
    tag_data["fully_accepted_population_upper_strata"] = fully_accepted_population_by_strata[2]
    tag_data["fully_accepted_population"] = sum(fully_accepted_population_by_strata)
    return tag_data






# In[18]:


#DATA[years[-1]]["GBR"]


# ### many tags single tag

# In[19]:


def txt_to_dict(txt,tags):
    ### CLEANING ALITTLE 
    start_end_txt = ["country_manager","state_region_to_state_array"]
    txt = txt[txt.find(start_end_txt[0]):]
    txt = txt[len(start_end_txt[0]):txt.find(start_end_txt[1])]

    time_data = {}
    for tag in tags:
        #print(tag)
        tag_data = {}
        thing_before = '\tdefinition="' + tag + '"'
        thing_after = "is_main_tag"

        if thing_before in txt:
            txt2 = txt[txt.find(thing_before):]
            txt2 = txt2[len(thing_before):txt2.find(thing_after)]

            time_data[tag] = txt_to_dict_single(txt2)
    return time_data


# # DATA

# ## preping data and zip

# In[20]:


DATA = {}
player_and_date_tags_PURE = {}
PREVIOUS_DEFINITIONS = {}
tag_to_last_player = {}
played_tags = []
years = []
year_to_date_file_modified_and_created = {}
DATA_blocs = {}
id_to_tag_years={}


if ENABLE_load_data and os.path.isfile(pickle_path_load):
    f = open(pickle_path_load,'rb')
    loaded = pickle.load(f)
    f.close()
    DATA = loaded["DATA"]
    player_and_date_tags_PURE = loaded["player_and_date_tags_PURE"]
    PREVIOUS_DEFINITIONS = loaded["PREVIOUS_DEFINITIONS"]
    tag_to_last_player = loaded["tag_to_last_player"]
    played_tags = loaded["played_tags"]
    years = loaded["years"]
    year_to_date_file_modified_and_created = loaded["year_to_date_file_modified_and_created"]
    DATA_blocs = loaded["DATA_blocs"]
    id_to_tag_years = loaded["id_to_tag_years"]

INFO = {}
INFO["DATA"] = DATA
INFO["player_and_date_tags_PURE"] = player_and_date_tags_PURE
INFO["PREVIOUS_DEFINITIONS"] = PREVIOUS_DEFINITIONS
INFO["tag_to_last_player"] = tag_to_last_player
INFO["played_tags"] = played_tags
INFO["years"] = years
INFO["year_to_date_file_modified_and_created"] = year_to_date_file_modified_and_created
INFO["DATA_blocs"] = DATA_blocs
INFO["DATA_id_to_tag_years"] = id_to_tag_years


# ## reading files

# In[21]:


### LOOKING AT FINDING LIST OF PLAYER NATIONS
path = LOAD_v3_folder

files = glob.glob(path+"/*")

start_time = time.time()

civil_war_tag_addon = "cw"

failure_txt = ""

file_counter = 0

## if no files were copy then do not bother to save data
if len(files) == 0: 
    ENABLE_save_data = False

ENABLE_READ_TECH_AND_SUBJECT_DATA = True
ENABLE_READ_TECH = ENABLE_READ_TECH_AND_SUBJECT_DATA
ENABLE_READ_SUBJECT = ENABLE_READ_TECH_AND_SUBJECT_DATA

for file in files:
    file_counter+=1
    time_modifed = os.path.getmtime(file)
    time_created = os.path.getctime(file)

    print(str(file_counter)+"/"+str(len(files)),file)
    f = open(file, "r", encoding="utf8")
    txt = f.read()
    f.close()

    game_date = get_date_from_save_txt(txt)
    years+=[game_date]
    ## civil war cleaning
    civilwar_key_text = 'civil_war=yes\n\tdefinition="'
    txt = txt.replace(civilwar_key_text,civilwar_key_text+civil_war_tag_addon)
    txt = txt.replace(civilwar_key_text,'is_main_tag=yes\n\tdefinition="')

    ## FINDING PLAYERS OLD
#     start_end_txt = ["previous_played={ {","} }"]
#     txt2 = txt[txt.find(start_end_txt[0]):]
#     txt2 = txt2[len(start_end_txt[0]):txt2.find(start_end_txt[1])]
#     #print(txt2)
#     list_of_player_ids = [i.split("\n")[0] for i in txt2.split("idtype=")[1:]]
#     list_of_player_names = [i.split("\"\n")[0] for i in txt2.split("name=\"")[1:]]
#     id_to_player_name = dict(zip(list_of_player_ids, list_of_player_names))

    ## FINDING PLAYERS NEW
    start_end_txt = ["player_manager={\n\tdatabase={\n","}\n}"]
    txt2 = get_between(txt,start_end_txt)
    list_of_player_names = [i.split("\"\n")[0] for i in txt2.split("user=\"")[1:]]
    list_of_player_ids = [i.split("\n")[0] for i in txt2.split("country=")[1:]]
    id_to_player_name = dict(zip(list_of_player_ids, list_of_player_names))


    temp_blocs_dict=txt_to_dict_power_blocks(txt)## must be dont before cleaning


    ### CLEANING ALITTLE 
    txt0 = txt
    start_end_txt = ["country_manager","state_region_to_state_array"]
    txt = txt[txt.find(start_end_txt[0]):]
    txt = txt[len(start_end_txt[0]):txt.find(start_end_txt[1])]
    txt = txt.replace('\n\tcivil_war=yes','')
    txt = txt.replace('={\n\tdefinition=\"','={\n\tis_main_tag=yes\n\tdefinition=\"')#deal with edge case (found in our_miracle.v3, line 4830040)
    splitter = """={\n\tis_main_tag=yes\n\tdefinition=\""""
    txt2 = txt.split(splitter)

    temp_year_dict = {}


    for txt3 in txt2[1:]:

        tag = txt3.split('\"')[0]
        temp_year_dict[tag] = txt_to_dict_single(txt3)
        if "previous_definitions={" in txt3:
            start_end_txt = ["previous_definitions={","}"]
            cur_pref_defs = get_between(txt3,start_end_txt)
            if tag not in PREVIOUS_DEFINITIONS:
                PREVIOUS_DEFINITIONS[tag] = []
            cur_pref_defs = cur_pref_defs.split(" ")
            for i in cur_pref_defs:
                if i!="":
                    if i not in PREVIOUS_DEFINITIONS[tag]:
                        PREVIOUS_DEFINITIONS[tag] +=[i]
    DATA[game_date] = temp_year_dict

    temp_file_modified_and_created = {"time_file_modifed": time_modifed,"time_file_created": time_created}
    year_to_date_file_modified_and_created[game_date] = temp_file_modified_and_created

    idtypes = [i.split("\n")[-1] for i in txt2][:-1]
    temp_tags = [i.split("\"\n")[0] for i in txt2][1:]
    id_to_tag = {}
    for i in range(len(temp_tags)):
        id_to_tag[idtypes[i]] = temp_tags[i]
    temp_player_and_date_tags = {}
    for i in list_of_player_ids:
        if i in id_to_tag:
            temp_player_and_date_tags[id_to_player_name[i]] = id_to_tag[i]#combine_tag(id_to_tag[i],country_true_tag)
            if id_to_tag[i] not in played_tags:
                played_tags +=[id_to_tag[i]]
            temp_player = id_to_player_name[i]
            temp_tag = id_to_tag[i]#combine_tag(id_to_tag[i],country_true_tag)
            if temp_tag in tag_to_last_player:
                if tag_to_last_player[temp_tag][1]<game_date:
                    tag_to_last_player[temp_tag] = (temp_player,game_date)    
            else:
                tag_to_last_player[temp_tag] = (temp_player,game_date)
        else:
            #print(id_to_player_name[i],i)
            failure_txt += id_to_player_name[i] + ":" + i + ", "



    # PRESTIGE
    ENABLE_READ_PRESTIGE_METHOD2 = True
    if ENABLE_READ_PRESTIGE_METHOD2:
        start_end_txt = ["""country_rankings={""","""}\n}"""]
        txt = get_between(txt0,start_end_txt)
        start_end_txt = ["""country_rankings={""","""}\n}"""]#this is done intentionally
        txt = get_between(txt+"}\n}",start_end_txt)#this is done intentionally
        list_of_tag_country_ids = [i.split("\n")[0] for i in txt.split("country=")[1:]]
        list_of_tag_prestige_vals = [to_num(i.split("\n")[0]) for i in txt.split("prestige=")[1:]]
        list_of_tag_prestige_score = [to_num(i.split("\n")[0]) for i in txt.split("score=")[1:]]#not used
        list_of_tag_rank = [i.split("\n")[0] for i in txt.split("rank=")[1:]]# not used
        list_of_tag_rank_target = [i.split("\n")[0] for i in txt.split("target=")[1:]]#not used
        id_to_prestige = dict(zip(list_of_tag_country_ids, list_of_tag_prestige_vals))
        #print(id_to_prestige)
        for tag_id in id_to_prestige:
            tag = id_to_tag[tag_id]
            #print(tag,tag_id,id_to_prestige[tag_id])
            DATA[game_date][tag]["prestige"]=id_to_prestige[tag_id]

    #PUPPETS AND OVERLORDS

    if ENABLE_READ_SUBJECT:
        different_subject_types = ['colony', 'personal_union', 'dominion', 'puppet', 'vassal', 'tributary', 'protectorate','chartered_company']
        start_end_txt = ["""pacts={\n\tdatabase={""","""relations={\n\tdatabase={"""]
        txt = get_between(txt0,start_end_txt)
        temp = txt.split("\n}\n")
        for tag in DATA[game_date]:
            DATA[game_date][tag]["subject_relationships"]={"overlord":[],"subject_type":[],"subjects":[]}

        for tempi in temp:



            if ("liberty_desire" in tempi) + sum([i in tempi for i in different_subject_types]):
                start_end_txt = ["""first=""","""\n"""]
                temp_overlord_id = get_between(tempi,start_end_txt)
                start_end_txt = ["""second=""","""\n"""]
                temp_subject_id = get_between(tempi,start_end_txt)
                start_end_txt = ["""action=""","""\n"""]
                temp_subject_type = get_between(tempi,start_end_txt)
                temp_overlord = id_to_tag[temp_overlord_id]
                temp_subject = id_to_tag[temp_subject_id]


                DATA[game_date][temp_subject]["subject_relationships"]["overlord"]+=[temp_overlord]
                DATA[game_date][temp_subject]["subject_relationships"]["subject_type"]+=[temp_subject_type]
                DATA[game_date][temp_overlord]["subject_relationships"]["subjects"]+=[temp_subject]

    #TECHS
    if ENABLE_READ_TECH:
        start_end_txt = ["""technology={\n\tdatabase={""","""events={\n\tgeneric_events={"""]
        txt = get_between(txt0,start_end_txt)
        temp = txt.split("\n}\n")
        for tempi in temp:
            if "country=" in tempi:
                start_end_txt = ["country=","\n"]
                temp_country_id = get_between(tempi,start_end_txt)
                if temp_country_id in id_to_tag:
                    if "acquired_technologies={ " in tempi:
                        temp_country = id_to_tag[temp_country_id]

                        start_end_txt = ["acquired_technologies={ "," }"]
                        temp_acquired_technologies = get_between(tempi,start_end_txt)

                        temp_acquired_technologies = temp_acquired_technologies.split(" ")
                        DATA[game_date][temp_country]["acquired_technologies"]=temp_acquired_technologies
                        DATA[game_date][temp_country]["technology"]=len(temp_acquired_technologies)




    for tag_id in id_to_tag:
         DATA[game_date][id_to_tag[tag_id]]['SAVE_TAG_ID'] = tag_id
    id_to_tag_years[game_date] = id_to_tag
    player_and_date_tags_PURE[game_date]=temp_player_and_date_tags

    ## COMPANIES

    for tag in DATA[game_date]:
        DATA[game_date][tag]["max_company_levels"]=0
        DATA[game_date][tag]["max_company_prosperity"]=0
        DATA[game_date][tag]["max_company_revenue"]=0
        DATA[game_date][tag]["total_company_revenue"]=0
        DATA[game_date][tag]["max_company_productivity"]=0
        DATA[game_date][tag]["total_company_productivity_levels"]=0
        DATA[game_date][tag]["total_company_prosperity_levels"]=0
        DATA[game_date][tag]["total_company_levels"]=0
        DATA[game_date][tag]["total_company_ownership_income"]=0
        DATA[game_date][tag]["total_company_cash_reserves"]=0
        DATA[game_date][tag]["total_company_staffing"]=0
        DATA[game_date][tag]["total_company_salary_rate"]=0
        DATA[game_date][tag]["total_company_profit_after_reserves"]=0
        DATA[game_date][tag]["total_company_ownership_income"]=0
        DATA[game_date][tag]["total_company_profit_after_investments"]=0
        DATA[game_date][tag]["total_company_income_taxes"]=0
        DATA[game_date][tag]["total_company_dividends_taxes"]=0
        DATA[game_date][tag]["total_company_dividends"]=0
        DATA[game_date][tag]["total_companies"]=0

    txt=txt0
    txt_buildings=get_between(txt,["building_manager={\n\tdatabase={","zzzzzzzzzzz"])
    txt_companies=get_between(txt,["companies={\n\tdatabase={","database={"])
    txt_companies_list = txt_companies.split("={\n\tcountry=")[1:]
    for i,snip in enumerate(txt_companies_list):
        country_num = snip.split("\n")[0]

        building_num = snip.split("building=")[1].split("\n")[0]
        building_snip = get_between(txt_buildings,['\n'+building_num+'={\n','\n}\n'])
        levels = to_num(get_between(building_snip,['levels=','\n']))
        ownership_income = to_num(get_between(building_snip,['ownership_income=','\n']))
        tag = id_to_tag[country_num]
        DATA[game_date][tag]["max_company_levels"]=max(levels,DATA[game_date][tag]["max_company_levels"])
        DATA[game_date][tag]["max_company_prosperity"]=max(to_num(get_between(snip,['prosperity=','\n'])),DATA[game_date][tag]["max_company_prosperity"])

        productivity = to_num(get_between(get_between(snip,['productivity_trend=','zzzzzzzzzz']),["values={ "," }"]).split(' ')[-1])
        DATA[game_date][tag]["max_company_productivity"]=max(productivity,DATA[game_date][tag]["max_company_productivity"])
        DATA[game_date][tag]["total_company_productivity_levels"]+= productivity*levels

        revenue = to_num(get_between(get_between(snip,['revenue_trend=','zzzzzzzzzz']),["values={ "," }"]).split(' ')[-1])
        DATA[game_date][tag]["max_company_revenue"]=max(revenue,DATA[game_date][tag]["max_company_revenue"])
        DATA[game_date][tag]["total_company_revenue"]+= revenue

        DATA[game_date][tag]["total_company_prosperity_levels"]+=levels*to_num(get_between(snip,['prosperity=','\n']))

        DATA[game_date][tag]["total_company_levels"]+=levels
        DATA[game_date][tag]["total_company_ownership_income"]+=ownership_income
        DATA[game_date][tag]["total_company_cash_reserves"]+=to_num(get_between(building_snip,['cash_reserves=','\n']))

        DATA[game_date][tag]["total_company_staffing"]+=to_num(get_between(building_snip,['staffing=','\n']))
        DATA[game_date][tag]["total_company_salary_rate"]+=to_num(get_between(building_snip,['salary_rate=','\n']))
        DATA[game_date][tag]["total_company_profit_after_reserves"]+=to_num(get_between(building_snip,['profit_after_reserves=','\n']))

        DATA[game_date][tag]["total_company_ownership_income"]+=to_num(get_between(building_snip,['ownership_income=','\n']))
        DATA[game_date][tag]["total_company_profit_after_investments"]+=to_num(get_between(building_snip,['profit_after_investments=','\n']))
        DATA[game_date][tag]["total_company_income_taxes"]+=to_num(get_between(building_snip,['income_taxes=','\n']))

        DATA[game_date][tag]["total_company_dividends_taxes"]+=to_num(get_between(building_snip,['dividends_taxes=','\n']))
        DATA[game_date][tag]["total_company_dividends"]+=to_num(get_between(building_snip,['dividends=','\n']))
        DATA[game_date][tag]["total_companies"]+=1

    ## BLOCS

    for bloc in temp_blocs_dict:
        if temp_blocs_dict[bloc]["leader"] in id_to_tag:
            temp_blocs_dict[bloc]["leader_tag"] = id_to_tag[temp_blocs_dict[bloc]["leader"]]
        else:
            temp_blocs_dict[bloc]["leader_tag"] = "???"
    for bloc in temp_blocs_dict:
        if temp_blocs_dict[bloc]["founder"] in id_to_tag:
            temp_blocs_dict[bloc]["founder_tag"] = id_to_tag[temp_blocs_dict[bloc]["founder"]]
        else:
            temp_blocs_dict[bloc]["founder_tag"] = "???"
    DATA_blocs[game_date] = temp_blocs_dict


DATA = dict(sorted(DATA.items()))
years = list(DATA)

data_pure=DATA





print("Time taken:", time.time()-start_time)
#years = list(data_pure)


# In[ ]:





# In[22]:


#txt_companies


# In[ ]:





# In[ ]:





# In[23]:


#DATA[years[5]]['GBR']


# # POST READING

# ## Moving files after reading

# In[24]:


destination_folder = MOVE_v3_folder
file_destination = destination_folder
if not os.path.exists(file_destination):
    os.makedirs(file_destination)

if ENABLE_move_again_after_reading:
    from_file_location = LOAD_v3_folder
    path = from_file_location
    save_files = glob.glob(path+"/*")

    for file in save_files:
        ti_c = os.path.getctime(file)
        #ti_m = os.path.getmtime(file)
        print(file)
        file_destination_name = file.split("\\")[-1]
        to_path = file_destination + "\\" + file_destination_name
        shutil.move(file, to_path)


# ## Cleaning data

# In[25]:


LIST_OF_STATS_TO_FIX = ["gdp","population","prestige","sol"]
for i,year in enumerate(years):
    for tag in DATA[year]:
        for stat in LIST_OF_STATS_TO_FIX:
            if DATA[year][tag][stat] == 0:
                if year == max(years):
                    if tag in DATA[years[i-1]]:
                        if DATA[years[i-1]][tag][stat]!=0:
                            DATA[year][tag][stat] = DATA[years[i-1]][tag][stat]
                elif i!=0:
                    if tag in DATA[years[i-1]] and tag in DATA[years[i+1]]:
                        if DATA[years[i-1]][tag][stat]!=0 and DATA[years[i+1]][tag][stat]!=0:
                            temp = DATA[years[i-1]][tag][stat] * (years[i+1]-year)/(years[i+1]-years[i-1]) + DATA[years[i+1]][tag][stat] * (year-years[i-1])/(years[i+1]-years[i-1])
                            DATA[year][tag][stat] = temp
                            if temp > 1000000:
                                print(year,tag,stat,temp)


# ## Pickling DATA

# ### BACK UPING PICKLE

# In[26]:


### BACKUPS
n_backups = 10
if ENABLE_save_data:
    for i in range(-5,1):
        i=-i
        if os.path.isfile(pickle_path_load+"_backup_"+str(i)):
            shutil.copy(pickle_path_load+"_backup_"+str(i), pickle_path_load+"_backup_"+str(i+1))
        if os.path.isfile(pickle_path_load):
            shutil.copy(pickle_path_load, pickle_path_load+"_backup_1")


# ### SAVING DATA

# In[27]:


### BACKUPS
if ENABLE_save_data:
    INFO = {}
    INFO["DATA"] = data_pure
    INFO["player_and_date_tags_PURE"] = player_and_date_tags_PURE
    INFO["PREVIOUS_DEFINITIONS"] = PREVIOUS_DEFINITIONS
    INFO["tag_to_last_player"] = tag_to_last_player
    INFO["played_tags"] = played_tags
    INFO["years"] = years
    INFO["year_to_date_file_modified_and_created"] = year_to_date_file_modified_and_created
    INFO["DATA_blocs"] = DATA_blocs
    INFO["id_to_tag_years"] = id_to_tag_years
    f = open(pickle_path_save,'wb')
    pickle.dump(INFO,f)
    f.close()

    ### recent_pickle
    f = open(recent_pickle_dir,'wb')
    pickle.dump(INFO,f)
    f.close()


# In[28]:


for tag in ALWAYS_PLOT_AS_PLAYER: ##EXPERIEMNTAL
    if tag not in played_tags:
        played_tags += [tag]


# ## True tags

# In[29]:


temp_super_prev_defs = {}
for tag1 in PREVIOUS_DEFINITIONS:
    temp_super_prev_defs[tag1]=[]
    for tag2 in PREVIOUS_DEFINITIONS[tag1]:
        if tag2 in temp_super_prev_defs:
            for tag3 in temp_super_prev_defs[tag2]:
                if tag3 not in PREVIOUS_DEFINITIONS[tag1]:
                    temp_super_prev_defs[tag1]+=[tag3]
        temp_super_prev_defs[tag1]+=[tag2]
temp_super_prev_defs
country_true_tag = {}
for tag1 in temp_super_prev_defs:
    for tag2 in temp_super_prev_defs[tag1]:
        if tag1!=tag2:
            country_true_tag[tag2] = tag1
        if tag1==tag2 and tag1 in country_true_tag:
            print(tag1)
            del country_true_tag[tag1]


for tag1 in list(country_true_tag): # this whole paragraph might not be needed
    temp_list=[tag1] #used to avoid infinite loops
    while country_true_tag[tag1] in country_true_tag and country_true_tag[tag1] not in temp_list:
        print(tag1,country_true_tag[tag1] , country_true_tag[country_true_tag[tag1]])
        if country_true_tag[tag1] == country_true_tag[country_true_tag[tag1]]:
            break
        temp_list+=[country_true_tag[tag1]]
        country_true_tag[tag1] = country_true_tag[country_true_tag[tag1]]


# In[30]:


def combine_tag(tag,country_true_tag):
    target_tag = tag
    if civil_war_tag_addon in target_tag:
        target_tag = target_tag[len(civil_war_tag_addon):]
    if target_tag in country_true_tag:
        target_tag = country_true_tag[target_tag]
    return target_tag


# ## PLAYER TAGS

# In[31]:


player_and_date_tags = {}
for y in player_and_date_tags_PURE:
    player_and_date_tags[y]={}
    for p in player_and_date_tags_PURE[y]:
        t = player_and_date_tags_PURE[y][p]
        t= combine_tag(t,country_true_tag)
        player_and_date_tags[y][p] = t


# In[32]:


year_weights = [(years[i]-([GAME_START_YEAR]+years)[i]) for i in range(len(years))] ### USED FOR CALCULATING WHO IS WHO
year_weights = dict(zip(years, year_weights))
tags_to_player_playtime = {}
for year in player_and_date_tags:
    for player in player_and_date_tags[year]:
        tag = player_and_date_tags[year][player]
        if tag not in tags_to_player_playtime:
            tags_to_player_playtime[tag]={}
        if player not in tags_to_player_playtime[tag]:
            tags_to_player_playtime[tag][player]=0

        tags_to_player_playtime[tag][player]+=year_weights[year]


# In[33]:


### COMBINED PLAYED_TAGS
combined_played_tags = []

for tag in played_tags:
    target_tag = tag
    if civil_war_tag_addon in target_tag:
        target_tag = target_tag[len(civil_war_tag_addon):]
    if target_tag in country_true_tag:
        target_tag = country_true_tag[target_tag]
    if target_tag not in combined_played_tags:
        combined_played_tags+=[target_tag]


### COMBINEING TAG NAMES

## AVG STATS use weighted average based on population, used for WORLD and also blocs later
avg_stat_weight = "population"
avg_stats = ["literacy","government_cash_reserves_ownership","sol","base_wage","average_productivity","technology"]
#["previous_definitions","power_bloc_as_core"]
non_number_stats = CATEGORICAL_STATS+['current_tag_name']

data = {}
CLEANED_TAG_NAMES_LIST = []
for date in data_pure:
    temp_data = {}



    for tag in data_pure[date]:


        target_tag = combine_tag(tag,country_true_tag)
        if target_tag not in CLEANED_TAG_NAMES_LIST:
            CLEANED_TAG_NAMES_LIST+=[target_tag]
        if target_tag not in temp_data:
            temp_data[target_tag] = data_pure[date][tag]
            temp_data[target_tag]['current_tag_name'] = tag
        else:
            if temp_data[target_tag]["gdp"]<data_pure[date][tag]["gdp"]:
                temp_data[target_tag] = data_pure[date][tag]
                temp_data[target_tag]['current_tag_name'] = tag

    ###ERROR DETECTING PART FOR MISSING DATA, prints if any tag has missing data for any date
#    for i in combined_played_tags:
#        if i not in temp_data:
            #print(i)
    ###END OF: ERROR DETECTING PART FOR MISSING DATA, prints if any tag has missing data for any date

    world_data = {}
    for tag in data_pure[date]:
        for stat in data_pure[date][tag]:
            if stat not in non_number_stats:
                if stat not in world_data:
                    world_data[stat] = 0
                world_data[stat] += data_pure[date][tag][stat]
    temp_data["WORLD"] = world_data
    data[date] = temp_data


# ## SORTING TAGS

# In[34]:


### SORTING TAGS BY MAX GDP
max_metric_by_combined_tag = {}
for year in data:
    for tag in data[year]:
        target_tag = combine_tag(tag,country_true_tag)
        if "gdp" in data[year][tag] and target_tag in combined_played_tags:
            if target_tag not in max_metric_by_combined_tag:
                max_metric_by_combined_tag[target_tag] = power_metric_fun(data[year][tag])
            elif power_metric_fun(data[year][tag])>max_metric_by_combined_tag[target_tag]:
                max_metric_by_combined_tag[target_tag] = power_metric_fun(data[year][tag])

combined_played_tags = [i[0] for i in sorted(max_metric_by_combined_tag.items(), key=lambda item: -item[1])]

#for tag in potential_great_powers:
#    if tag in combined_played_tags:
#        if combined_played_tags.index(tag)<=potential_great_power_threshold:
#            great_powers+=[tag]
for tag in combined_played_tags:
    if tag not in great_powers:
        if (combined_played_tags.index(tag)<all_great_power_threshold) or ((tag in potential_great_powers) and (combined_played_tags.index(tag)<potential_great_power_threshold)):
            great_powers+=[tag]


great_powers2 = []
for tag in great_powers:
    if tag in combined_played_tags:
        if combined_played_tags.index(tag)<great_power_dropout_threshold:
            great_powers2+=[tag]

great_powers = great_powers2


# In[ ]:





# ## SESSION STARTS

# In[35]:


session_start_years = []
temp = INFO["year_to_date_file_modified_and_created"]
temp_years = list(temp)
temp_years.sort(reverse=False)
prev = 0
prevy = GAME_START_YEAR
for y in temp_years:
    temp_time = temp[y]['time_file_modifed']
    if temp_time-prev>60*60*12:
        session_start_years += [prevy]
    prev = temp_time
    prevy = y
session_start_years += [y]


# In[ ]:





# # GRAPHS PREP

# ## COLORS AND ploting upkeep FUNS

# In[36]:


def format_player_name_for_legend(player_name):
    max_len = 8
    if len(player_name)>max_len:
        player_name = player_name[:max_len]+"-"
    return player_name
def format_y_nums(x):
    if abs(x)>=1000000000:
        x=x/1000000000
        return '{:g}'.format(float('{:.3g}'.format(x)))+"B"
    if abs(x)>=1000000:
        x=x/1000000
        return '{:g}'.format(float('{:.3g}'.format(x)))+"M"
    if abs(x)>=1000:
        x=x/1000
        return '{:g}'.format(float('{:.3g}'.format(x)))+"k"
    return '{:g}'.format(float('{:.3g}'.format(x)))
def format_y_nums_og(x):
    if abs(x)>=1000000000:
        x=x/1000000000
        return '{:g}'.format(float('{:.2g}'.format(x)))+"B"
    if abs(x)>=1000000:
        x=x/1000000
        return '{:g}'.format(float('{:.2g}'.format(x)))+"M"
    if abs(x)>=1000:
        x=x/1000
        return '{:g}'.format(float('{:.2g}'.format(x)))+"k"
    return '{:g}'.format(float('{:.2g}'.format(x)))


# In[ ]:





# In[37]:


country_cols = {}

f = open(countries_file_path, "r", encoding="utf8")
txt = f.read().strip() #.strip to remove white spaces or new lines
#temp_remove_chars = "\n\t"
#txt.replace(" ","")
f.close()
txt = txt.split("color")
tags = [i.split("\n")[-2][:3] for i in txt][0:-1]
cols0 = [i.split("\n")[0].replace("= ","=").split("=")[1] for i in txt][1:]
cols = []
for i in cols0:
    if "hsv" not in i:
        #i=i.replace("{ ","{")
        #i=i.replace(" }","}")
        i=i.split("}")[0][1:]
        while i[0]==" ":
            i=i[1:]
        while i[-1]==" ":
            i=i[:-1]
        #print(i)
        cols+=[rgb2rgb(i)]
    elif "hsv360" in i:
        i=i.split("}")[0][7:]
        while i[0]==" ":
            i=i[1:]
        while i[-1]==" ":
            i=i[:-1]
        i=i.replace("  "," ")
        i=i.split(" ")
        i=[float(i2) for i2 in i]
        i=[i[0]/360,i[1]/100,i[2]/100]

        i=colorsys.hsv_to_rgb(i[0],i[1],i[2])
        i=[int(255*i2) for i2 in i]
        cols+=[rgb2rgb(i)]
    else:
        i=i.split("}")[0][4:]
        while i[0]==" ":
            i=i[1:]
        while i[-1]==" ":
            i=i[:-1]
        i=i.replace("  "," ")
        i=i.split(" ")
        i=[float(i2) for i2 in i]

        i=colorsys.hsv_to_rgb(i[0],i[1],i[2])
        i=[int(255*i2) for i2 in i]
        cols+=[rgb2rgb(i)]
country_cols = dict(zip(tags, cols))
country_cols["GBR"] = "red"
#country_cols["BRZ"] = "#279C54"
#country_cols["SPA"] = "#D48806"
#country_cols["JAP"] = rgb2rgb("229 229 229")
country_cols["JAP"] = "orchid"
country_cols["KOR"] = "xkcd:indigo"#rgb2rgb("25 53 175")
#country_cols["USA"] = "cornflowerblue"
country_cols["GER"] = "black"
country_cols["ITA"] = "xkcd:neon blue"#country_cols["SAR"]
country_cols["MEX"] = "yellowgreen"
country_cols["PER"] = "xkcd:purple"
country_cols["SCA"] = "xkcd:baby blue"
#country_cols["AUS"] = "white"
#country_cols["ROM"] = "xkcd:off blue"
country_cols["NET"] = "xkcd:yellowish orange"
#country_cols["AST"] = "#00843D"
country_cols["AST"] = country_cols["NSW"] # too similar to brazil and sokoto
#country_cols["CAN"] = country_cols["ONT"]
country_cols["BRZ"] = "#00c74d" ## changed for sokoto
#country_cols["EGY"] = '#ffd64f' 
country_cols["BEL"] = "#ebb57f" ## changed for egypt, maybe i made belgium tooooo orange reddish but idk
country_cols["PBC"] = '#ff8fc0' ## changed for being too similar to punjab
country_cols["IBE"] = country_cols["SPA"] ## changed for being too similar to netherlands
def get_country_col(x):
    if x in country_cols:
        return country_cols[x]

    key = "0123456789ABCDEF"
    col = "#"
    random.seed(x)
    for i in range(6):
        col += key[random.randint(0, 15)]
    country_cols[x] = col
    return col


# In[ ]:





# In[ ]:





# In[ ]:





# In[38]:


tag_to_disp_name = {}
for tag in combined_played_tags:
    if tag not in tags_to_player_playtime:
        tag_to_disp_name[tag] = "AI"
    else:
        temp_players = list(tags_to_player_playtime[tag])
        if len(temp_players)!=1:
            if tags_to_player_playtime[tag][temp_players[0]]/tags_to_player_playtime[tag][temp_players[1]]>4:
                temp_players=[temp_players[0]]
        if len(temp_players) == 1:
            if len(temp_players[0])<=12:
                tag_to_disp_name[tag] = temp_players[0]
            else:
                tag_to_disp_name[tag] = temp_players[0][:12-1]+"-"
        else:
            name1 = temp_players[0]
            name2 = temp_players[1]
            #tag_to_disp_name[tag] = name1[:min(4,len(name1))]+"'"+name2[-min(4,len(name2)):]
            if len(name1)+len(name2)<=11:
                tag_to_disp_name[tag] = name1+"'"+name2
            elif len(name1)>6 and len(name2)>5:
                tag_to_disp_name[tag] = name1[:min(6,len(name1))]+"'"+name2[-min(5,len(name2)):]
            elif len(name1)<=6:
                tag_to_disp_name[tag] = name1+"'"+name2[-(11-len(name1)):]
            elif len(name2)<=5:
                tag_to_disp_name[tag] = name1[:(11-len(name2))]+"'"+name2



# ## Bloc and COALITION DATA PLOTTING

# ### Combining BLOC data 

# In[39]:


country_cols['???']='pink' ## TO FIX BUG OF NO COLOR FOR BLOC
bloc_to_name = {}
bloc_to_leader = {}
bloc_to_founder = {}
for y in years:
    if y in DATA_blocs:
        for num in DATA_blocs[y]:
            temp_name = DATA_blocs[y][num]['name']
            ## MAKING SURE BLOC NAME ISNT TOO LONG
            if len(temp_name) > 12:
                temp_name = temp_name[0:11] + '-'
            #bloc_to_name[num] =  ""+DATA_blocs[y][num]['leader_tag']+"~"+temp_name
            bloc_to_name[num] =  ""+DATA_blocs[y][num]['founder_tag']+"~"+temp_name
            bloc_to_leader[num] = DATA_blocs[y][num]['leader_tag']
            bloc_to_founder[num] = DATA_blocs[y][num]['founder_tag']
BLOC_NAMES_LIST=[bloc_to_name[i] for i in bloc_to_name]

for bloc in bloc_to_name:
    #country_cols[bloc_to_name[bloc]] = country_cols[bloc_to_leader[bloc]]
    if bloc_to_founder[bloc] in country_cols:
        country_cols[bloc_to_name[bloc]] = country_cols[bloc_to_founder[bloc]]


### NEUTRAL BLOC
bloc_to_name[""]="Neutral"
country_cols["Neutral"] = "grey"


# In[ ]:





# In[40]:


def get_true_tag(tag):
    if tag in country_true_tag:
        return country_true_tag[tag]
    return tag


# In[41]:


def get_bloc(year_data,tag):
    if len(year_data[tag]['subject_relationships']['overlord'])>0:
        return get_bloc(year_data,year_data[tag]['subject_relationships']['overlord'][0])
    return year_data[tag]["power_bloc_as_core"]
def get_bloc_comb(year_data,tag):
    if len(year_data[tag]['subject_relationships']['overlord'])>0:
        #return get_bloc(year_data,year_data[tag]['subject_relationships']['overlord'][0]
        return get_bloc_comb(year_data,get_true_tag(year_data[tag]['subject_relationships']['overlord'][0]))
    return year_data[tag]["power_bloc_as_core"]


# In[42]:


for y in years:
    temp_dict = {}
    temp_dict_size = {}
    for tag in DATA[y]:
        if True:
            bloc = get_bloc(DATA[y],tag)

            #if bloc != "":
            if bloc in bloc_to_name:
                if bloc not in temp_dict:
                    temp_dict[bloc] = {}
                    temp_dict_size[bloc] = 0
                temp_dict_size[bloc] +=DATA[y][tag][avg_stat_weight]
                for stat in DATA[y][tag]:
                    if stat not in non_number_stats:
                        if stat not in temp_dict[bloc]:
                            temp_dict[bloc][stat] = 0
                        if stat in avg_stats:
                            temp_dict[bloc][stat]+=DATA[y][tag][stat]*DATA[y][tag][avg_stat_weight]
                        else:
                            temp_dict[bloc][stat]+=DATA[y][tag][stat]

    for bloc in temp_dict:
        for stat in temp_dict[bloc]:
            if stat in avg_stats:
                temp = temp_dict[bloc][stat] / temp_dict_size[bloc]
                temp_dict[bloc][stat] = temp

    for bloc in temp_dict:
        data[y][bloc_to_name[bloc]] =  temp_dict[bloc]


# In[ ]:





# In[ ]:





# In[43]:


### SORTING bloc  BY MAX GDP
max_gdp_by_bloc = {}
for year in data:
    for bloc in BLOC_NAMES_LIST:
        if bloc in data[year]:
            if "gdp" in data[year][bloc]:
                if bloc not in max_gdp_by_bloc:
                    max_gdp_by_bloc[bloc] = data[year][bloc]['gdp']
                elif data[year][bloc]['gdp']>max_gdp_by_bloc[bloc]:
                    max_gdp_by_bloc[bloc] = data[year][bloc]['gdp']

BLOC_NAMES_LIST = [i[0] for i in sorted(max_gdp_by_bloc.items(), key=lambda item: -item[1])]



# In[ ]:





# ### Coalition

# In[44]:


for coalition in COALITIONS:
    for y in years:
        temp = {}
        for tag in COALITIONS[coalition]:
            if tag in data[y]:
                for stat in data[y][tag]:
                    if stat not in  non_number_stats:
                        if stat not in temp:
                            temp[stat] = 0
                        temp[stat]+=data[y][tag][stat]
        for avg_stat in avg_stats:
            temp[avg_stat] = temp[avg_stat]/len(COALITIONS[coalition])
        data[y][coalition] = temp

for coalition in COALITIONS_cols:
    country_cols[coalition] = COALITIONS_cols[coalition]



# In[45]:


### SORTING COAL BY MAX GDP
max_gdp_by_coalition = {}
for year in data:
    for coalition in list(COALITIONS):
        if "gdp" in data[year][coalition]:
            if coalition not in max_metric_by_combined_tag:
                max_gdp_by_coalition[coalition] = data[year][coalition]['gdp']
            elif data[year][coalition]['gdp']>max_gdp_by_coalition[coalition]:
                max_gdp_by_coalition[coalition] = data[year][coalition]['gdp']

coalitions_sorted = [i[0] for i in sorted(max_gdp_by_coalition.items(), key=lambda item: -item[1])]
temp = {}
for i in coalitions_sorted:
    temp[i] = COALITIONS[i]
COALITIONS = temp



# # GRAPHS

# ## SET UP

# In[46]:


figysize=MAIN_figysize
Y_TICKS_N = 12
X_TICKS_N = 12
grid_size_horizontal = 3
grid_size_verticle = 3
minor_grid_size_horizontal = 0
minor_grid_size_verticle = 0
marker_size = 4
legend_fontsize = 16
line_alpha = 1 
grid_color = '#c5c7d9'#'w'
session_line_color = 'w'
session_line_size = 3
background_color = "#82838F"#'#323239'
outside_color = '#323239'
outline_color = 'k'#"#82838F"
outline_size = 2
text_color = "w"
title_fontsize = 32
tick_fontsize = 20;xtick_fontsize = tick_fontsize; ytick_fontsize = tick_fontsize
label_fontsize = 24;xlabel_fontsize = label_fontsize; ylabel_fontsize = label_fontsize
tick_color = "w";xtick_color = tick_color; ytick_color = tick_color


# ## MAIN FIGS

# In[47]:


def tempfun(x,tag):
    if tag in x:
        if 'gdp' in x[tag]:
            return 1*(0<x[tag]['gdp'])
    return 0
valid_tags_in_dataset = set(sum([list(data[year])for year in data],[]))
EXIST_DF = {tag:[tempfun(data[year],tag) for year in years] for tag in valid_tags_in_dataset}
EXIST_DF['year'] = years
if GAME_START_YEAR not in years:
    EXIST_DF = {tag:[tempfun(data[years[0]],tag)]+[tempfun(data[year],tag) for year in years] for tag in valid_tags_in_dataset}
    EXIST_DF['year'] = [GAME_START_YEAR]+years

EXIST_DF = pd.DataFrame.from_dict(EXIST_DF)
EXIST_DF = EXIST_DF.set_index('year')

played_majors = []
played_minors = []
for tag in combined_played_tags:
    if tag not in DO_NOT_PLOT_AS_PLAYER+ALWAYS_PLOT_AS_PLAYER_MAJOR+ALWAYS_PLOT_AS_PLAYER_MINOR:
        if tag in great_powers:
            played_majors +=[tag]
        else:
            played_minors +=[tag]
for tag in ALWAYS_PLOT_AS_PLAYER_MAJOR:
    if tag in valid_tags_in_dataset:
        played_majors +=[tag]
for tag in ALWAYS_PLOT_AS_PLAYER_MINOR:
    if tag in valid_tags_in_dataset:
        played_minors +=[tag]



# In[ ]:





# In[48]:


def smoothdata1(data,window):
    data = list(data)
    order=3
    temp = sp.signal.savgol_filter(data, window, order) # window size 51, polynomial order 3
    temp[-1]=data[-1]
    for i,j in enumerate(data):
        if temp[i]<=0 and j >= 0:
            temp[i] = j
    return temp
def smoothdata(data,window):
    data = list(data)

    d = (window-1-(window-1)//2)*[data[1]]+data +((window-1)//2)*[data[-1]]
    cumsum_vec = np.cumsum(np.insert(d, 0, 0)) 
    ma_vec = (cumsum_vec[window:] - cumsum_vec[:-window]) / window
    ma_vec[-1]=data[-1]
    return ma_vec


# In[49]:


def title_to_enable(title):
    enable = {}
    return enable
def clean_title(title):
    if "|" in title:
        title = title[:title.find("|")]
    title = " ".join([i.capitalize() for i in title.split("_")])
    title = title.replace("Gdp", "GDP")
    title = title.replace("Sol", "SoL")
    title = title.replace("SoLd", "Sold")
    title = title.replace(" Log", " (Log Scale)")
    while title[0] in "1234567890_":
        title=title[1:]
    while title[-1] in "0":
        title=title[:-1]
    return title


# In[ ]:





# In[ ]:





# In[ ]:





# In[50]:


def plot_plot_plot(
    plot_name,
    plot_titles,
    funs,
    meta_PLOTTING_TAGS_SETS,
    enables,
    #figysize=MAIN_figysize,
    ENABLE_show_player_names = ENABLE_show_player_names,
    ENABLE_minor_gridlines = True,
    ENABLE_many_minor_ticks = False,
    ENABLE_double_x_ticks = True,
    Y_TICKS_N = 36,
    X_TICKS_N = 12,
    #grid_size = 1,
    #minor_grid_size = 0.5,
    marker_size = 4,
    legend_fontsize = 16,
    line_alpha = 1 ,
    #grid_color = 'w',
    #background_color = "#82838F",#'#323239'
    #outside_color = '#323239',
    outline_color = 'k',#"#82838F"
    outline_size = 2,
    text_color = "w",
    title_fontsize = 45,
):


    legend_marker_size=marker_size
    tick_fontsize = 20;xtick_fontsize = tick_fontsize; ytick_fontsize = tick_fontsize
    label_fontsize = 24;xlabel_fontsize = label_fontsize; ylabel_fontsize = label_fontsize
    tick_color = "w";xtick_color = tick_color; ytick_color = tick_color


    marker_size_MASTER = marker_size
    ### FONT





    plt.rcParams["font.family"] = "monospace"
    plt.rcParams["font.monospace"] = ["Lucida Sans Typewriter"] #AMAZING


    PLOTTING_TAGS_SETS = meta_PLOTTING_TAGS_SETS[0]
    #if height_ratios is None:
    #    height_ratios = [1]*nrows
    #nrows=len(PLOTTING_TAGS_SETS)
    #ncols = len(plot_titles)
    nrows=len(height_ratios)
    ncols = len(width_ratios)
    figs, axs = plt.subplots(
        nrows=nrows,
        ncols=ncols,
        figsize=figysize,
        sharex=not ENABLE_double_x_ticks,
        width_ratios=width_ratios,
        height_ratios = height_ratios,
    )
    figs.patch.set_facecolor(outside_color)
    #if len(PLOTTING_TAGS_SETS) == 1:
    if nrows == 1 and ncols==1:
        axs = np.array([axs])
    axs = axs.reshape((nrows,ncols))

    figs.suptitle(clean_title(plot_name),fontsize=title_fontsize,color=text_color,verticalalignment="baseline")


    for ax_col_num in range(ncols):
        fun=funs[ax_col_num]
        PLOTTING_TAGS_SETS = meta_PLOTTING_TAGS_SETS[ax_col_num]
        enable = enables[ax_col_num]

        if enable['rank']:
            marker_size = marker_size_MASTER*6
        else:
            marker_size = marker_size_MASTER

        data_frames = []
        if len(PLOTTING_TAGS_SETS)<nrows:
            #print('cools')
            difference = nrows-len(PLOTTING_TAGS_SETS)
            gs = axs[0, 0].get_gridspec()
            for ax in axs[0:difference+1, ax_col_num]:
                ax.remove()
            axs[0,ax_col_num] = figs.add_subplot(gs[0:difference+1, ax_col_num])
            for i in range(1,len(PLOTTING_TAGS_SETS)):
                axs[i,ax_col_num]=axs[i+difference,ax_col_num]
        if ENABLE_suptitle and ncols>1:
            axs[0,ax_col_num].set_title(clean_title(plot_titles[ax_col_num]),fontsize=title_fontsize*0.7,color=text_color)



        for ax_num,tags in enumerate(PLOTTING_TAGS_SETS):
            all_y_vals = []
            #print(ax_num,ax_col_num,axs.shape)
            ax = axs[ax_num,ax_col_num]


            ### START: READING DATA ##############
            dict_frame = {}
            #dict_frame = {"year":years};
            for tag in tags:
                y_vals = []
                for i in years:
                    if tag in data[i]:
                        y_vals += [fun(data[i][tag])]
                    else:
                        y_vals += [0]
                dict_frame[tag]=y_vals

            ### END: READING DATA  ##############

            plotting_years = years
            df = pd.DataFrame(data=dict_frame)
            data_frames += [df]

        if enable['auto log']:
            temp_scores = []
            for df in data_frames:
                temp = df.to_numpy().flatten()
                temp = temp[temp != 0]
                if len(temp)>0:
                    temp_med = np.median(temp)
                    temp_avg = np.average(temp)
                    temp_min = np.min(temp)
                    temp_scores += [temp_avg/temp_med]
                    #temp_scores += [(temp_min>0)*temp_avg/temp_med]
            if len(temp_scores)>0:
                if sum(temp_scores)/len(temp_scores)>1.7:
                    enable['log'] = True


        for ax_num,tags in enumerate(PLOTTING_TAGS_SETS):
            df = data_frames[ax_num]
            CUR_Y_TICKS_N = int(Y_TICKS_N*height_ratios[ax_num]/sum(height_ratios))
            if ax_num == 0 and len(PLOTTING_TAGS_SETS)<nrows:
                CUR_Y_TICKS_N = int((1+nrows-len(PLOTTING_TAGS_SETS))*Y_TICKS_N*height_ratios[ax_num]/sum(height_ratios))
            CUR_X_TICKS_N = int(X_TICKS_N*width_ratios[ax_col_num]/sum(width_ratios))
            all_y_vals = []
            ax = axs[ax_num,ax_col_num]
            min_y = df.to_numpy().flatten().min()
            max_y = df.to_numpy().flatten().max()

            min_y_nonzero = np.min(np.append(df.to_numpy().flatten()[np.nonzero(df.to_numpy().flatten())],[np.inf]))
            if min_y_nonzero == np.inf:
                min_y_nonzero = 0
            TEMP2_ENABLE_set_min_0 = enable['min 0']
            if min_y_nonzero>=0 and max_y>5*min_y_nonzero:
                TEMP2_ENABLE_set_min_0=True

            if enable['relative to start']:
                temp = 1/df.loc[0]
                temp.replace([np.inf, -np.inf], 0, inplace=True)
                df=100*df*temp
            if enable['relative to end']:
                temp = 1/df.loc[len(df.index)-1]
                temp.replace([np.inf, -np.inf], 0, inplace=True)
                df=100*df*temp
            if enable['relative to session start']:
                temp = 1/df.loc[years.index(session_start_years[-2])]
                temp.replace([np.inf, -np.inf], 0, inplace=True)
                df=100*df*temp

            if enable['percent of total']:
                df=100*df.div(df.sum(1),axis=0)
            if enable['percent of world']:
                temp_world_series = []
                for i in years:
                    temp_world_series += [fun(data[i]["WORLD"])]
                temp_world_series = pd.DataFrame(temp_world_series)


                df=100*df.div(temp_world_series.sum(axis=1), axis=0)
            if enable['smooth']:
                years2 = np.arange(GAME_START_YEAR, max(years),0.1)
                years2[-1]=max(years)
                dict_frame2 = {}
                for col in df.columns:
                    y_interp = interp1d(years, np.array(df[col]))
                    temp = y_interp(years2)
                    window = 10
                    if enable['smooth big']:
                        window = 100
                    dict_frame2[col] = smoothdata(temp,window)

                df = pd.DataFrame(data=dict_frame2)
                plotting_years=years2
            if enable['rank']:
                years2 = np.arange(GAME_START_YEAR, max(years),0.1)
                years2[-1]=max(years)
                dict_frame2 = {}
                for col in df.columns:
                    y_interp = interp1d(plotting_years, np.array(df[col]))
                    temp = y_interp(years2)
                    window = int(len(years2)/10)
                    dict_frame2[col] = smoothdata(temp,window)

                df = pd.DataFrame(data=dict_frame2)
                plotting_years=years2
                df=df.rank(axis=1,ascending=False)
            if enable['cumsum']:
                df=365/7*0.1*df.cumsum()

            ### START: PLOTTING LINES ##############
            for tag in [x for _,x in sorted(zip(df.iloc[-1],tags))]:
                exists = EXIST_DF[tag]
                if enable['smooth']:
                    years2 = np.arange(GAME_START_YEAR, max(years),0.1)
                    years2[-1]=max(years)
                    dict_frame2 = {}
                    y_interp = interp1d(years, np.array(exists))
                    temp = y_interp(years2)
                    window = 10
                    if enable['smooth big']:
                        window = 100
                    exists = smoothdata(temp,window)
                    exists = [1*((i>=1) or (not ENABLE_HIDE_WHEN_0_NOT_EXIST))  for i in exists]
                exists = [1*((i>=1) or (not ENABLE_HIDE_WHEN_0_NOT_EXIST))  for i in exists]


                y_vals = df[tag]

                all_y_vals += list(y_vals)
                temp_col = get_country_col(tag)
                temp_label = tag
                if tag in tag_to_disp_name and ENABLE_show_player_names:
                    temp_label += "~"+tag_to_disp_name[tag]
                if ENABLE_ONLY_SHOW_3_LETTERS_TAG and len(temp_label)>=3:
                    temp_label =  temp_label[0:3]
                temp_plotting_years = plotting_years.copy()
                for i,j in enumerate(exists):
                    if not j:
                        temp_plotting_years[i]=None
                ax.plot(temp_plotting_years,y_vals,linewidth=marker_size,color=temp_col,
                                        label=temp_label,
                                        alpha=line_alpha,#linestyle='dashed',
                        path_effects=[pe.Stroke(linewidth=marker_size+outline_size, foreground=outline_color), pe.Normal()])
            for tag in [x for _,x in sorted(zip(df.iloc[-1],tags),reverse=True)]: ### plotting lines again in reverse order so that no lines getcompelely hidden, with thinner line, without outline, without label 

                exists = EXIST_DF[tag]
                if enable['smooth']:
                    years2 = np.arange(GAME_START_YEAR, max(years),0.1)
                    years2[-1]=max(years)
                    dict_frame2 = {}
                    y_interp = interp1d(years, np.array(exists))
                    temp = y_interp(years2)
                    window = 10
                    if enable['smooth big']:
                        window = 100
                    exists = smoothdata(temp,window)
                    exists = [1*(i>=1) for i in exists]

                y_vals = df[tag]
                temp_col = get_country_col(tag)
                if tag in tag_to_disp_name and ENABLE_show_player_names:
                    temp_label += "~"+tag_to_disp_name[tag]
                temp_plotting_years = plotting_years.copy()
                for i,j in enumerate(exists):
                    if not j:
                        temp_plotting_years[i]=None
                ax.plot(temp_plotting_years,y_vals,linewidth=marker_size/2,color=temp_col,
                                        alpha=line_alpha)#linestyle='dashed')


            if not ENABLE_swap_legend_y_labels_sides:

                if ax_col_num == ncols-1:
                    temp_legend_title = None
                    temp_title_fontproperties = None
                    temp_legend_title_key = {"Minors":"MINORS","Majors":"MAJORS","Minors 1/2":"MINORS 1","Minors 2/2": "MINORS 2", "Power Blocs":"BLOCS","Minors+Majors":"ALL TAGS"}
                    if PLOTTING_TAGS_SETS_NAMES[ax_num] in temp_legend_title_key:
                        temp_legend_title =  temp_legend_title_key[PLOTTING_TAGS_SETS_NAMES[ax_num]]
                    legend = ax.legend(bbox_to_anchor=(1.01, 1), loc = "upper left", ncol=1,fontsize=legend_fontsize,labelcolor=text_color,
                                            facecolor=background_color, framealpha=1,reverse = True, title=temp_legend_title,title_fontsize=legend_fontsize)
                    legend.get_title().set_color(text_color)
            else:
                ax.yaxis.tick_right()
                if ax_col_num == 0:
                    temp_legend_title = None
                    temp_title_fontproperties = None
                    temp_legend_title_key = {"Minors":"MINORS","Majors":"MAJORS","Minors 1/2":"MINORS 1","Minors 2/2": "MINORS 2", "Power Blocs":"BLOCS"}
                    if PLOTTING_TAGS_SETS_NAMES[ax_num] in temp_legend_title_key:
                        temp_legend_title =  temp_legend_title_key[PLOTTING_TAGS_SETS_NAMES[ax_num]]
    #                legend = ax.legend(bbox_to_anchor=(1.01, 1), loc = "upper left", ncol=1,fontsize=legend_fontsize,labelcolor=text_color,
    #                                        facecolor=background_color, framealpha=1,reverse = True, title=temp_legend_title,title_fontsize=legend_fontsize)
                    legend = ax.legend(bbox_to_anchor=(-0.01, 1), loc = "upper right", ncol=1,fontsize=legend_fontsize,labelcolor=text_color,
                                            facecolor=background_color, framealpha=1,reverse = True, title=temp_legend_title,title_fontsize=legend_fontsize)
                    legend.get_title().set_color(text_color)

            ax.set_facecolor(background_color)
            ### END: PLOTTING LINES ##############

            # CLEANING AXIS




            #### START: X AXIS PART ##############
            ax.locator_params(axis='x', nbins=CUR_X_TICKS_N)
            xticks = list(ax.get_xticks())
            while xticks[0]<=GAME_START_YEAR:
                xticks = xticks[1:]
            while xticks[-2]>max(years):
                xticks = xticks[:-1]
            #xticks = [GAME_START_YEAR]+xticks
            xlabels = [str(round(tick,1)).replace(".0","") for tick in xticks]
            ax.set_xticks(ticks = xticks, labels = xlabels, fontsize=xtick_fontsize, color=text_color);
            #ax.set_xlim([GAME_START_YEAR,max(years)+1])
            #ax.set_xlim([GAME_START_YEAR,max(xticks)])
            ax.set_xlim([GAME_START_YEAR,max(years)])
            #### END: X AXIS PART

            #### START: Y AXIS PART ##############
            #max_y = max([0 if v is None else v for v in all_y_vals])
            #min_y = min([0 if v is None else v for v in all_y_vals])
            max_y = max(all_y_vals) ##### here to deal with cumsum case and with percentage cases, and morelike that
            #min_y = min(all_y_vals)
            #if max_y !=0:
            #    min_y_pos = min(filter(lambda x:x>0,all_y_vals))
            #else:
            #    min_y_pos = 0


            if not enable['log']:
                if not enable['rank']:
                    temp_ylim_strech_val = 0.02
                    if enable['MINMAX'][0] != None:
                        ax.set_ylim(enable['MINMAX'])
                    elif TEMP2_ENABLE_set_min_0:
                        ax.set_ylim([0,max_y+temp_ylim_strech_val*abs(max_y)])
                    else:
                        ax.set_ylim([min_y_nonzero-temp_ylim_strech_val*abs(min_y_nonzero),max_y+temp_ylim_strech_val*abs(max_y)])

                    ax.locator_params(axis='y', nbins=CUR_Y_TICKS_N)
                    yticks = ax.get_yticks()
                    ax.yaxis.set_minor_locator(AutoMinorLocator(2))
                    ax.set_yticks(yticks,labels=[format_y_nums(i) for i in yticks],fontsize=ytick_fontsize, color=text_color)

                    if enable['MINMAX'][0] != None:
                        ax.set_ylim(enable['MINMAX'])
                    elif TEMP2_ENABLE_set_min_0: # repeating to make sure limit is correct
                        ax.set_ylim([0,max_y+temp_ylim_strech_val*abs(max_y)])
                    else:
                        ax.set_ylim([min_y_nonzero-temp_ylim_strech_val*abs(min_y_nonzero),max_y+temp_ylim_strech_val*abs(max_y)])

                else:
                    max_y = max(all_y_vals)
                    min_y = min(all_y_vals)
                    yticks = range(1,int(max(all_y_vals))+1)
                    ax.set_yticks(yticks,labels=[format_y_nums(i) for i in yticks],fontsize=ytick_fontsize, color=text_color)
                    ax.set_ylim([0.5,max_y+0.5])


            else:
                all_y_positive = list(filter(lambda x: x>0, all_y_vals))
                min_y_not_0 = min(all_y_positive)

                ax.set_yscale('log')
                temp_y_lower_bound_culling = 0.2
                y_lower_bound = min_y_not_0
                y_lower_bound = sorted(all_y_positive)[int(temp_y_lower_bound_culling*len(all_y_positive))]

                y_lim_vals = [y_lower_bound,max_y]
                if enable['MINMAX'][0] != None:
                    y_lim_vals = enable['MINMAX']
                yticks=[]
                mini = math.floor(math.log10(y_lim_vals[0]))
                maxi = math.ceil(math.log10(y_lim_vals[1]))
                ### AUTO
                temp_log_scale_tick_spacing_lists = []
                temp_ticks_per_ten = int((CUR_Y_TICKS_N)/(math.log10(y_lim_vals[1]/y_lim_vals[0])))
                #temp_ticks_per_ten = min(6,temp_ticks_per_ten) # CAPPING TICKS###############################################################
                temp_ticks_per_ten = min(20,temp_ticks_per_ten) # CAPPING TICKS
                for temp_tick in range(temp_ticks_per_ten):
                    temp_tick_target = 10**(temp_tick/temp_ticks_per_ten)
                    #temp_log_scale_tick_spacing_lists+=[round(temp_tick_target,temp_tick_target<1.8)]#######################################
                    temp_log_scale_tick_spacing_lists+=[round(temp_tick_target,1)]

                for i2 in range(mini,1+maxi):
                    for i3 in temp_log_scale_tick_spacing_lists:
                        yticks+=[i3*10**i2]

                while yticks[1]<y_lim_vals[0]:
                    del yticks[0]
                while yticks[-2]>y_lim_vals[1]:
                    del yticks[-1]
                ax.set_yticks(yticks,labels=[format_y_nums(i) for i in yticks],fontsize=ytick_fontsize, color=text_color)
                tick_based_y_lim_vals = [min(yticks),max(yticks)]
                ax.set_ylim(tick_based_y_lim_vals)
            #### END: Y AXIS PART ##############


            if enable['session lines']:
                for year in session_start_years:
                    ax.axvline(x = year, lw=session_line_size, linestyle = '--', color = session_line_color)


            if ENABLE_many_minor_ticks:
                ax.xaxis.set_minor_locator(matplotlib.ticker.MultipleLocator(base=int((xticks[-1]-xticks[-2])/5) ))
            else:
                ax.xaxis.set_minor_locator(matplotlib.ticker.MultipleLocator(base=2.5*((xticks[-1]-xticks[-2])/5) ))

            ax.grid(color=grid_color,which="major",axis='x',linewidth = grid_size_verticle, linestyle='-');
            ax.grid(color=grid_color,which="major",axis='y',linewidth = grid_size_horizontal, linestyle='-');
            if ENABLE_minor_gridlines:
                ax.grid(color=grid_color,which="minor",axis='x', linewidth = minor_grid_size_verticle, linestyle='-')
                ax.grid(color=grid_color,which="minor",axis='y',linewidth = minor_grid_size_horizontal, linestyle='-')
            ax.yaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())

            if not ENABLE_swap_legend_y_labels_sides:
                if ax_col_num == 0:
                    ax.set_ylabel(PLOTTING_TAGS_SETS_NAMES[ax_num], fontsize=ylabel_fontsize, color=text_color);


            if enable['rank']:
                ax.invert_yaxis()






    figs.tight_layout()
    file_saving_name = plot_name.replace("|","_")
    #plt.text(0.5, 0.5, 'Henrys MultiPlayer Stats',
    # horizontalalignment='center',
    # verticalalignment='center',
    # transform = ax.transAxes)
    #plt.figtext(0.02, 0.5, 'Henrys MultiPlayer Statsadadad', fontsize=14)
    plt.figtext(0.005, 0.99, "HMPS - Henry's MultiPlayer Stats", fontsize=20, color='silver')#text_color)
    plt.savefig(output_figure_location+file_saving_name+".png", bbox_inches='tight')

    combined_df = pd.concat(data_frames, axis=1, ignore_index=False, sort=False)


    df_file_saving_name = file_saving_name.replace("_log","")
    combined_df.to_csv(output_table_location+df_file_saving_name+".csv", encoding='utf-8', index=False)
    plt.close()



# In[61]:





# In[51]:


if ENABLE_plot_from_game_start:
    if GAME_START_YEAR in years:
        data[GAME_START_YEAR]=data[min(years[1:])]
    else:
        data[GAME_START_YEAR]=data[min(years)]
        years = [GAME_START_YEAR]+years





#played_majors += ["WORLD"]
start_time = time.time()

output_figure_location = GRAPHS_FOLDER
output_table_location = TABLES_FOLDER

ENABLE_auto_delete_old_plots = True

if ENABLE_auto_delete_old_plots:
    shutil.rmtree(output_figure_location,ignore_errors=True)
if not os.path.exists(output_figure_location):
    os.makedirs(output_figure_location)

if ENABLE_auto_delete_old_plots:
    shutil.rmtree(output_table_location,ignore_errors=True)
if not os.path.exists(output_table_location):
    os.makedirs(output_table_location)

########################################################################################################################
for plot_name in plot_names_and_funs:

    TEMP_ENABLE_PLOT_BLOCS = ('NOBLOCS' not in plot_name) and (ENABLE_PLOT_BLOCS or ('BLOCS' in plot_name))
    TEMP_ENABLE_PLOT_BLOCS_ONLY = 'BLOCSONLY' in plot_name
    TEMP_ENABLE_PLOT_COMBINED = 'BOTH' in plot_name
    TEMP_ENABLE_PLOT_SPLIT_MINORS = 15<len(played_minors)
    if len(played_minors)<=3:
        TEMP_ENABLE_PLOT_COMBINED=True




    PLOTTING_TAGS_SETS = [played_majors,played_minors]
    PLOTTING_TAGS_SETS_NAMES = ["Majors","Minors"]
    if TEMP_ENABLE_PLOT_SPLIT_MINORS:
        PLOTTING_TAGS_SETS = [played_majors,played_minors[:(len(played_minors)//2)],played_minors[(len(played_minors)//2):]]
        PLOTTING_TAGS_SETS_NAMES = ["Majors","Minors 1/2","Minors 2/2"]
    if TEMP_ENABLE_PLOT_COMBINED:
        PLOTTING_TAGS_SETS = [played_majors+played_minors]
        PLOTTING_TAGS_SETS_NAMES = ["Majors+Minors"]
    if TEMP_ENABLE_PLOT_BLOCS:
        PLOTTING_TAGS_SETS = PLOTTING_TAGS_SETS+[BLOC_NAMES_LIST]
        PLOTTING_TAGS_SETS_NAMES = PLOTTING_TAGS_SETS_NAMES+["Power Blocs"]
    if TEMP_ENABLE_PLOT_BLOCS_ONLY:
        PLOTTING_TAGS_SETS = [BLOC_NAMES_LIST]
        PLOTTING_TAGS_SETS_NAMES = ["Power Blocs"]



    if type(plot_names_and_funs[plot_name]) == dict:
        plot_titles = [tit for tit in plot_names_and_funs[plot_name]]
        funs = [plot_names_and_funs[plot_name][tit] for tit in plot_names_and_funs[plot_name]]
    else:
        plot_titles = [plot_name]
        funs = [plot_names_and_funs[plot_name]]


    TEMP_ENABLES = []
    meta_PLOTTING_TAGS_SETS = []
    for title in plot_titles:
        TEMP_ENABLE = {
            "auto log":ENABLE_AUTO_LOG,
            "session lines":ENABLE_SESSION_LINES,
            "log":'LOG' in title,
            "rank":'RANK' in title,
            "min 0":title[-1] == "0",
            "relative to start":'RELATIVE' in title,
            "relative to end":'RELATIVEEND' in title,
            "relative to session start":"RELATIVESESSIONSTART" in title,
            "percent of total":'PERCENT_OF_TOTAL' in title,
            "percent of world":'PERCENT_OF_WORLD' in title,
            "smooth":ENABLE_SMOOTHING or ('SMOOTH' in title),
            "smooth big":"SMOOTHBIG" in title,
            "cumsum":"CUMSUM" in title,
            "MINMAX":[None, None]
        }
        if "MINMAX_start" in title:
            TEMP_ENABLE['MINMAX'] = [float(i) for i in title.split("MINMAX_start")[1].split("MINMAX_end")[0].split(",")]
        TEMP_ENABLES+=[TEMP_ENABLE]

        if "BOTH" in title:
            if TEMP_ENABLE_PLOT_BLOCS:
                meta_PLOTTING_TAGS_SETS += [[sum(PLOTTING_TAGS_SETS[:-1],[])] + [PLOTTING_TAGS_SETS[-1]]]
            else:
                meta_PLOTTING_TAGS_SETS += [[sum(PLOTTING_TAGS_SETS,[])]]
        else:
            meta_PLOTTING_TAGS_SETS += [PLOTTING_TAGS_SETS]

    #for i in range(len(plot_titles)):
    #    meta_PLOTTING_TAGS_SETS += [PLOTTING_TAGS_SETS]
    #meta_PLOTTING_TAGS_SETS[-1] = [sum(meta_PLOTTING_TAGS_SETS[-1][:-1],[])] + [meta_PLOTTING_TAGS_SETS[-1][-1]]

    height_ratios = [1]*len(PLOTTING_TAGS_SETS)
    if TEMP_ENABLE_PLOT_BLOCS:
        height_ratios[-1]=(len(PLOTTING_TAGS_SETS)-1)/3
    if len(height_ratios)==1:
        height_ratios = [1]
    width_ratios = [1]*len(plot_titles)

    figysize = (EXTRA_figysize[0]*len(width_ratios)+BASE_figysize[0],EXTRA_figysize[1]*len(height_ratios)+BASE_figysize[1])
    figysize = (max(figysize[0],MIN_figysize[0]),max(figysize[1],MIN_figysize[1]))
    figysize = (min(figysize[0],MAX_figysize[0]),min(figysize[1],MAX_figysize[1]))
    #figysize = MAIN_figysize
    X_TICKS_Nz = figysize[0]*0.8
    Y_TICKS_Nz = figysize[1]*1.6
    plot_plot_plot(
        plot_name,
        plot_titles,
        funs,
        meta_PLOTTING_TAGS_SETS,
        enables = TEMP_ENABLES,
        X_TICKS_Nz = X_TICKS_Nz,
        Y_TICKS_Nz = Y_TICKS_Nz,
    )

print("GRAPHS DONE, Time taken:", time.time()-start_time)


# In[ ]:





# In[ ]:





# ## PLAYERS

# In[52]:


temp_text = ''

for tag in tag_to_disp_name:
    temp_score = 0
    if tag in data[years[-1]]:
        if 'gdp' in data[years[-1]][tag]:
            temp_score = data[years[-1]][tag]['gdp']
    temp_player_name = tag_to_disp_name[tag]
    temp_text += ' '*8
    temp_text += '["' +temp_player_name+'","'+ tag +'",'+str(temp_score)+ '],'
    temp_text += '\n'
#print(temp_text)


# In[ ]:





# In[53]:


tags_to_player_playtime_start_end = {}
for tag in combined_played_tags:
    tags_to_player_playtime_start_end[tag] = []
tempy = list(player_and_date_tags)
tempy.sort()
for year in tempy:
    start_year = year-year_weights[year]
    for player in player_and_date_tags[year]:
        tag = player_and_date_tags[year][player]

        temp_list = tags_to_player_playtime_start_end[tag]

        has_extended_entry=False
        for entry in temp_list:
            if (entry[2]==start_year) and (entry[0]==player):
            #if (start_year-entry[2]<1) and (entry[0]==player):
                entry[2]=year
                has_extended_entry=True

        if not has_extended_entry:
            temp_list+=[[player,start_year,year]]

## FIGURE ######################################
ENABLE_change_plot_size = False
figysize=MAIN_figysize
if ENABLE_change_plot_size:
    fig, ax = plt.subplots(figsize=(figysize[0],len(tags_to_player_playtime_start_end)*0.4))
    cell_height = 1
    swatch_height = 0.8
    up_down_buffer = 0.6
    player_fontsize=14
    y_tick_fontsize=14
else:
    fig, ax = plt.subplots(figsize=(figysize[0],10))
    cell_height = 1
    swatch_height = 0.8
    up_down_buffer = 0.6
    player_fontsize=360/len(tags_to_player_playtime_start_end)
    y_tick_fontsize=360/len(tags_to_player_playtime_start_end)
player_grid_size=1
plt.plot()
plt.rcParams["font.family"] = "Arial"
#ax.grid(color=grid_color,axis="x",which="major",linewidth = player_grid_size, linestyle='--');
for i, tag in enumerate(tags_to_player_playtime_start_end):
    row = i
    col = 0
    y = (len(tags_to_player_playtime_start_end)-row) * cell_height

    swatch_start_x = GAME_START_YEAR
    text_pos_x = swatch_start_x 

    temp_text = tag

    for entry in tags_to_player_playtime_start_end[tag]:
        player = entry[0]
        start_year = entry[1]
        end_year = entry[2]
        length = end_year-start_year
        patch_col = get_country_col(tag)
        text_pos_x = start_year

        temp_player_text_color = "white"
        if get_brightness(patch_col)>0.5:
            temp_player_text_color = "black"
        ax.text(text_pos_x, y, " "+player, fontsize=player_fontsize, weight="bold",
                horizontalalignment='left',
                verticalalignment='center',color=temp_player_text_color)
        ax.add_patch(
            Rectangle(xy=(start_year, y-swatch_height/2), width=length,
                      height=swatch_height, facecolor=patch_col, edgecolor='0')
        )

yticks = [len(combined_played_tags)-i for i in range(len(combined_played_tags))]
#ax.set_yticks(yticks,labels=[combined_played_tags[-i] for i in yticks],fontsize=ytick_fontsize, color=text_color)
ylabels = [""+str(i+1)+"-"+combined_played_tags[i] for i in range(len(yticks))]
ax.set_yticks(yticks,labels=ylabels,fontsize=y_tick_fontsize, color=text_color)
ax.set_ylim([1-up_down_buffer,up_down_buffer+len(combined_played_tags)])



if ENABLE_SESSION_LINES:
    for year in session_start_years:
        ax.axvline(x = year, lw=session_line_size, linestyle = '--', color = session_line_color)

ax.locator_params(axis='x', nbins=X_TICKS_N)
xticks = list(ax.get_xticks())
while xticks[0]<=GAME_START_YEAR:
    xticks = xticks[1:]
while xticks[-2]>max(years):
    xticks = xticks[:-1]
#xticks = [GAME_START_YEAR]+xticks
xlabels = [str(int(tick)) for tick in xticks]
plt.xticks(ticks = xticks, labels = xlabels, fontsize=xtick_fontsize, color=text_color);
plt.xlim([GAME_START_YEAR,max(years)+1])
plt.xlim([GAME_START_YEAR,max(xticks)])
plt.xticks(ticks=xticks,fontsize=xtick_fontsize, color=text_color);
ax.set_xlim([GAME_START_YEAR,max(xticks)])
plt.xlabel("Players by Year (Can mistakenly show player as being present after they leave)",fontsize=xtick_fontsize, color=text_color);
#plt.ylabel("Tags by Peak GDP",fontsize=xtick_fontsize, color=text_color);
#plt.title("Players",fontsize=xtick_fontsize, color=text_color)
fig.patch.set_facecolor(outside_color)
ax.set_facecolor(background_color)
ax.tick_params(axis='both', color=tick_color)
#for direction in ["top","left","bottom","right"]:
#    ax.spines[direction].set_color(tick_color)
ax.tick_params(which='both', length=5,width=2, color=tick_color)

plt.figtext(0.1, 0.05, "HMPS - Henry's MultiPlayer Stats", fontsize=16, color='silver')#text_color)

file_saving_name = "50_players"
plt.savefig(output_figure_location+file_saving_name+".png", bbox_inches='tight')
#plt.close()


# In[64]:





# In[ ]:





# In[ ]:





# ## TREES

# In[54]:


for plot_name in tree_plots:
    fun = tree_plots[plot_name]
    tree_sizes = []
    tree_sizes_session_start = []
    tree_tags = []
    nrows = 1
    ncols = 1
    figs, axs = plt.subplots(figsize = (11,10),
                            nrows = nrows,
                            ncols = ncols)
    if nrows == 1 and ncols == 1:
        axs = np.array([axs])
    axs = axs.reshape(nrows,ncols)
    ax = axs[0,0]

    for tag in DATA[years[-1]]:
        temp_size = fun(DATA[years[-1]][tag])
        if session_start_years[-2] not in DATA:
            DATA_prev = DATA[years[1]]
        else:
            DATA_prev = DATA[session_start_years[-2]]
        if tag in DATA_prev:
            temp_size_session_start = fun(DATA_prev[tag])
        elif tag in data[session_start_years[-2]]:
            temp_size_session_start = fun(data[session_start_years[-2]][tag])
        else:
            temp_size_session_start = 0
        if temp_size_session_start == 0:
            temp_size_session_start = 1
        #if tag in played_tags and temp_size > 0:
        if temp_size > 0 and not ('no_china' in plot_name and tag=='CHI'):
            tree_sizes += [temp_size]
            tree_sizes_session_start += [temp_size_session_start]
            tree_tags += [tag]



    tree_tags = [x for _,x in sorted(zip(tree_sizes,tree_tags))]
    tree_sizes_session_start= [x for _,x in sorted(zip(tree_sizes,tree_sizes_session_start))]
    tree_sizes = [x for _,x in sorted(zip(tree_sizes,tree_sizes))]

    tree_colors = []
    for tag in tree_tags:
        temp = get_country_col(tag)
        #if tag == "AUS":
        #    temp = "#DDDDDD"
        tree_colors += [temp]



    #tree_names = [(tag+'\n'+format_y_nums(tree_sizes[i])+ '\n' + format_y_nums(100*tree_sizes[i]/sum(tree_sizes)) + "%" ) * ((tree_sizes[i]/sum(tree_sizes) > 0.001)and tag in (played_tags + ["CHI","BIC"])) for i,tag in enumerate(tree_tags)]
    #tree_names = [(tag+'\n'+format_y_nums(tree_sizes[i])+ '\n' + format_y_nums(100*tree_sizes[i]/sum(tree_sizes)) + "%" + '\n' + format_y_nums(100*tree_sizes[i]/tree_sizes_session_start[i]-100) + "%") * ((tree_sizes[i]/sum(tree_sizes) > 0.001)and tag in (played_tags + ["CHI","BIC"])) for i,tag in enumerate(tree_tags)]
    ####################
    tree_names = []
    for i,tag in enumerate(tree_tags):
        temp_val = format_y_nums(tree_sizes[i])
        temp_growth = "x"+format_y_nums(tree_sizes[i]/tree_sizes_session_start[i])
        temp_perc_of_world = format_y_nums(round(100*tree_sizes[i]/sum(tree_sizes),2)) + "%" 
        temp_perc_of_world_change = '+'*((tree_sizes[i]/sum(tree_sizes)-tree_sizes_session_start[i]/sum(tree_sizes_session_start))>=0)+ format_y_nums(round(100*(tree_sizes[i]/sum(tree_sizes)-tree_sizes_session_start[i]/sum(tree_sizes_session_start)),2)) + "%"
        #temp += '\n' + format_y_nums(100*tree_sizes[i]/tree_sizes_session_start[i]-100) + "%" 
        temp = tag
        temp +='\n'+temp_val
        temp +='\n' + temp_growth
        temp +='\n' + temp_perc_of_world
        #temp +='\n' + temp_perc_of_world_change
        #temp +='\n'+temp_val +'('+temp_growth+')'
        ##temp +='\n' + temp_perc_of_world+'('+temp_perc_of_world_change+')'

        temp = temp * ((tree_sizes[i]/sum(tree_sizes) > 0.001)and tag in (played_tags + ALWAYS_PLOT_AS_PLAYER_MINOR + ALWAYS_PLOT_AS_PLAYER_MAJOR + ["CHI","BIC"])) 
        tree_names+=[temp]
    #####################
    figs.patch.set_facecolor(outside_color)
#plt.rc('font', color='w') 
    squarify.plot(sizes=tree_sizes, color=tree_colors, label = tree_names,alpha=.8,
                 text_kwargs={'fontsize':10,'color':text_color,'weight':'bold'}) 
    plt.title("GDP",fontsize=title_fontsize,color=text_color)
    #plt.title(plot_name+" (players only)",fontsize=title_fontsize)

    plot_title = plot_name
    plot_title = " ".join([i.capitalize() for i in plot_title.replace("_"," ").split(" ")])
    plot_title = plot_title.replace("Gdp", "GDP")
    plot_title = plot_title.replace("Sol", "SoL")
    plot_title = plot_title.replace("SoLd", "Sold")
    while plot_title[0] in "1234567890_":
        plot_title=plot_title[1:]
    #plot_title += "\n" + 'World Session Growth = x' + format_y_nums(sum(tree_sizes)/sum(tree_sizes_session_start))+""

    plt.title(plot_title,fontsize=title_fontsize)
    plt.xlabel("dada")
    plt.axis("off")
    plt.text(0.5, -0.015,  'Average Growth this Session: x' + format_y_nums(sum(tree_sizes)/sum(tree_sizes_session_start))+"\nKey: Tag, Value, Relative to Session Start, % of World", horizontalalignment='center',
     verticalalignment='top', transform=ax.transAxes,
            color = text_color, fontsize = title_fontsize/2)
    #axs[0].set_title(plot_title,fontsize=title_fontsize,color=text_color)
    file_saving_name = plot_name.replace("|","_")

    plt.figtext(0.125, 0.91, "HMPS - Henry's MultiPlayer Stats", fontsize=10, color='silver')#text_color)
    plt.savefig(output_figure_location+plot_name+"_tree.png", bbox_inches='tight')
    plt.close()


# In[ ]:





# In[ ]:





# In[55]:


# religions_over_time = {}
# list_of_rels = []
# for year in DATA:
#     religions_over_time[year] = {}
#     for tag in DATA[year]:
#         for rel in DATA[year][tag]['population_by_religion']:
#             if rel not in religions_over_time[year]:
#                 religions_over_time[year][rel]=0
#             if rel not in list_of_rels:
#                 list_of_rels+=[rel]
#             religions_over_time[year][rel]+=DATA[year][tag]['population_by_religion'][rel]
# religions_over_time_new= {}
# for rel in list_of_rels:
#     religions_over_time_new[rel]=[]
#     for i,year in enumerate(religions_over_time):
#         religions_over_time_new[rel]+=[0]
#         if rel in religions_over_time[year]:
#             religions_over_time_new[rel][-1] = religions_over_time[year][rel]
# rel_df = pd.DataFrame(religions_over_time_new)

# plt.plot(years, rel_df)
# #plt.legend(rel_df.columns,bbox_to_anchor=(-0.01, 1), loc = "upper right")
# plt.legend(rel_df.columns,bbox_to_anchor=(1, 1), loc = "upper left")
# plt.show()
# rel_df2 = 100*rel_df.div(rel_df.sum(axis=1),axis=0)

# plt.plot(years, rel_df2)
# plt.legend(rel_df2.columns,bbox_to_anchor=(1, 1), loc = "upper left")
# plt.show()


# ## S&P

# ### S&P 1

# In[56]:


l = [
    [0.0 ,'darkred'],
    [.1  ,'red'],
    [.2  ,'orange'],
    [.3  ,'khaki'],
    [.4  ,'white'],
    [.5  ,'palegreen'],
    #[.57  ,'limegreen'],
    #[.63  ,'green'],
    [.58,'green'],
    [.62  ,'steelblue'],
    #[.75  ,'darkslategray'],
    #[.8  ,'teal'],
    #[.8  ,'teal'],
    #[.85 ,'steelblue'],
    [.66  ,'steelblue'],
    [.70  ,'royalblue'],
    [.8  ,'navy'],
    [.85 ,'indigo'],
    [.9 ,'darkviolet'],
    [.999  ,'magenta'],
    [1.  ,'deeppink'],
    #[.9  ,''],
]
l2 = []
tempsqueeze = 0.003
for i in l:
    v = i[0]
    c = i[1]
    if v-tempsqueeze>=0 and v-tempsqueeze<=1:
        l2 += [[v-tempsqueeze,c]]
    l2 += [[v,'black']]
    if v+tempsqueeze>=0 and v+tempsqueeze<=1:
        l2 += [[v+tempsqueeze,c]]
#l2=l2[1:-1]
temp_cmap= matplotlib.colors.LinearSegmentedColormap.from_list('rg',l, N=10000)
#temp_cmap= matplotlib.colormaps['jet_r']
#temp_cmap.set_bad(color='violet')
good_plotly_cmap = l
#temp_cmap


# In[ ]:





# ### S&P 2 REALLY GOOD

# In[57]:


c = ["darkred","red","lightcoral","white", "palegreen","green","darkgreen"]
v = [0,.15,.4,.5,0.6,.9,1.]
l = list(zip(v,c))
cmin=-10
cmax=15
cmap= matplotlib.colors.LinearSegmentedColormap.from_list('rg',l, N=256)
cmap= matplotlib.colormaps['jet_r']
#cmap = matplotlib.colors.LinearSegmentedColormap.from_list('rg',["r", "w", "g"], N=256) 
def nan_to_num(x,num):
    if np.isnan(x):
        return num
    return x
for YYY in range(len(session_start_years)-1):
    container_name="Henry's MultiPlayer Stats - GDP (% of world) and Avg % yearly growth session "+ str(1+YYY) + " ("+str(int(session_start_years[YYY])) +"-" +str(int(session_start_years[YYY+1])) +")"
    #container_name+=""
    t0 = session_start_years[YYY]
    if YYY == 0:
        t0 = min([i+1000*(i<min(years)+1) for i in years])
    t1 = session_start_years[YYY+1]
    dt = t1-t0
    fun = lambda x:x['gdp']
    #fun = lambda x:x['population']
    #fun = lambda x:x['population_salaried_workforce']
    #fun = lambda x:x['population_subsisting_workforce']
    #fun = lambda x:x['population_military_workforce']
    def bloc_name_fun(x):
        if x=='Neutral':
            return 'NO BLOC'
        return x[0:3] + ' BLOC'



    data_temp = {}
    data_temp['tag'] = []
    data_temp['bloc0'] = []
    data_temp['bloc1'] = []
    data_temp['v0'] = []
    data_temp['v1'] = []
    data_temp['v'] = []
    data_blocs = {}

    #CLEANED_TAG_NAMES_LIST
    for tag in CLEANED_TAG_NAMES_LIST:

        v1 = 0
        bloc1 = bloc_name_fun(bloc_to_name[''])
        if tag in data[t1]:
            v1 = fun(data[t1][tag])
            bloc1 = bloc_name_fun(bloc_to_name[get_bloc_comb(data[t1],tag)])

            v0 = 0
            bloc0 = bloc_name_fun(bloc_to_name[''])
            if tag in data[t0]:
                v0 = fun(data[t0][tag])
                bloc0 = bloc_name_fun(bloc_to_name[get_bloc_comb(data[t0],tag)])


            #data_temp['tag'] += [tag]
            data_temp['tag'] += [data[t1][tag]['current_tag_name']]
            data_temp['bloc0'] += [bloc0]
            data_temp['bloc1'] += [bloc1]
            data_temp['v0'] += [v0]
            data_temp['v1'] += [v1]
            data_temp['v'] += [v1]

            if bloc0 not in data_blocs:
                data_blocs[bloc0] = {'v0':0,'v1':0,'v':0}
            if bloc1 not in data_blocs:
                data_blocs[bloc1] = {'v0':0,'v1':0,'v':0}
            data_blocs[bloc0]['v0'] += v0
            data_blocs[bloc1]['v1'] += v1
            data_blocs[bloc1]['v'] += 0
    for tag in CLEANED_TAG_NAMES_LIST:

        if tag in data[t0]:
            if tag not in data[t1]:
                v1 = 0
                bloc1 = bloc_name_fun(bloc_to_name[''])

                #v0 = 0
                #bloc0 = bloc_name_fun(bloc_to_name[''])
                #if tag in data[t0]:
                #    v0 = fun(data[t0][tag])
                #    bloc0 = bloc_name_fun(bloc_to_name[get_bloc_comb(data[t0],tag)])
                v0 = fun(data[t0][tag])
                bloc0 = bloc_name_fun(bloc_to_name[get_bloc_comb(data[t0],tag)])


                #data_temp['tag'] += [tag]
                data_temp['tag'] += [data[t0][tag]['current_tag_name']]
                data_temp['bloc0'] += [bloc0]
                data_temp['bloc1'] += [bloc1]
                data_temp['v0'] += [v0]
                data_temp['v1'] += [v1]
                data_temp['v'] += [v1]

                #if bloc0 not in data_blocs:
                #    data_blocs[bloc0] = {'v0':0,'v1':0,'v':0}
                if bloc0 in data_blocs:
                    data_blocs[bloc0]['v0'] += v0
                #if bloc1 not in data_blocs:
                #    data_blocs[bloc1] = {'v0':0,'v1':0,'v':0}
                #if bloc1 in data_blocs:
                    #data_blocs[bloc1]['v1'] += v1
                    #data_blocs[bloc1]['v'] += 0



    tot0 = sum(data_temp['v0'])
    tot1 = sum(data_temp['v1'])


    def tempfun(v0,v1):
        if v0==0 or v1 == 0:
            return np.nan

        v = v1/v0/(tot1/tot0)
        #return (v-1)/(max(v,1))
        #print(v)
        return v/(1+v)

    #temp = [tempfun(data_temp['v0'][i],data_temp['v1'][i]) for i in range(len(data_temp['tag']))]
    #tempstd = np.nanstd(temp)

    #V0 = np.array([data_temp['v0'][i] for i in range(len(data_temp['tag']))])
    #V1 = np.array([data_temp['v1'][i] for i in range(len(data_temp['tag']))])
    #V = np.log(V1)-np.log(V0)
    #np.nanstd(V)


    data_temp['tag']= list(data_blocs)+data_temp['tag']
    #data_temp['bloc0'] = len(data_blocs)*[container_name]+data_temp['bloc0']
    #data_temp['bloc1'] = len(data_blocs)*[container_name]+data_temp['bloc1']
    data_temp['bloc0'] = len(data_blocs)*['WORLD']+data_temp['bloc0']
    data_temp['bloc1'] = len(data_blocs)*['WORLD']+data_temp['bloc1']
    data_temp['v0'] = [data_blocs[i]['v0'] for i in list(data_blocs)]+data_temp['v0']
    data_temp['v1'] = [data_blocs[i]['v1'] for i in list(data_blocs)]+data_temp['v1']
    data_temp['v'] = [data_blocs[i]['v'] for i in list(data_blocs)]+data_temp['v']

    data_temp['tag']= ['WORLD']+data_temp['tag']
    data_temp['bloc0'] = [container_name]+data_temp['bloc0']
    data_temp['bloc1'] = [container_name]+data_temp['bloc1']
    data_temp['v0'] = [tot0]+data_temp['v0']
    data_temp['v1'] = [tot1]+data_temp['v1']
    data_temp['v'] = [0]+data_temp['v']

    data_colors = []



    def start_end_to_color(v0,v1):
        if v0 == 0 or v1 == 0:
            return 'lightblue'
        v=v1/v0/(tot1/tot0)
        #v=v**(1/(5*tempstd))
        v=v**(1/1)
        #v=1/2+((v-1)/max(v,1))/2
        v=v/(v+1)
        col = cmap(int(v*cmap.N))
        col = matplotlib.colors.rgb2hex(col)
        return col
    def start_end_to_color(v0,v1):
        if v0 == 0 or v1 == 0:
            return np.nan
            return 'lightblue'
        v=v1/v0
        #v=v**(1/(5*tempstd))
        v=v**(1/dt)
        v=100*(v-1)
        return v

    data_colors = [start_end_to_color(data_temp['v0'][i],data_temp['v1'][i]) for i in range(len(data_temp['tag']))]


    fig = go.Figure(go.Treemap(
        labels = data_temp['tag'],
        # labels = tree_names,
        values = data_temp['v'],
        #color=data_colors,
        parents = data_temp['bloc1'],
        #color_continuous_scale='RdBu',

        marker=dict(
            colors=data_colors,
            cmin=cmin,
            cmax=cmax,
            #cmid = 0,#start_end_to_color(tot0,tot1),
            #colorscale='turbo_r',  # Choose a colorscale
            #colorscale=l,  # Choose a colorscale
            colorscale=good_plotly_cmap,  # Choose a colorscale
            #colorscale='spectral',  # Choose a colorscale
            colorbar=dict(title="%/y")  # Add a colorbar with a title
        )
    ))
    fig.update_traces(marker_line_width = 1)
    fig.update_traces(marker_line_color = 'black')
    #fig.update_traces(marker=dict(cornerradius=5))
    fig.update_layout(margin = dict(t=0, l=0, r=0, b=0))
    fig.update_layout(
        paper_bgcolor='rgba(1,0,0,0)',
        plot_bgcolor='rgba(1,0,0,0)',
        autosize=False,
        width=800,
        height=800,
    )
    fig.update_traces(textinfo='label+percent root')
    fig.data[0]['textfont']['size'] = 20
    #print(start_end_to_color(tot0,tot1))
    #print( [(x,y) for y,x in sorted(zip([nan_to_num(c,0) for c in data_colors],data_temp['tag']))] )
    px.Constant(" "),
    #fig.show()
    fig.write_image(output_figure_location+"92_powerbloc_gdp_snp_good_session"+str(1+YYY)+".png") 
    fig.write_html(output_figure_location+"93_powerbloc_gdp_snp_good_session"+str(1+YYY)+".html")
    #fig.show()



# ## GIFFFFFFFFFF

# In[58]:


DATA[GAME_START_YEAR]= DATA[min(DATA)]
scandi_map = [("NOR",'DEN'),['SCA','SWE'],('FIN','UBD')] 
#german_map = [([('HAN',['SCM','LIP','BRA','ANH']),'OLD','BRE','HAM',('SCH','HOL'),'LUB','MEC','MST'],[(['NAS','WLD'],'HES','FRM'),'HEK','MEI','COB','SCW','WEI','SAX'],['BAD','WUR','BAV']),'GER','NGF','PRU'] # WITH schleshwig holestion
german_map = [([('HAN',['SCM','LIP','BRA','ANH']),'OLD','BRE','HAM',('SCH','HOL'),'LUB','MEC','MST'],'GER','NGF',[(['NAS','WLD'],'HES','FRM'),'HEK','MEI','COB','SCW','WEI','SAX'],['BAD','WUR','BAV']),'PRU']
poland_map = ('PLC','POL') #KRA is not in cause KRAKOW IS PLACED ABOVE TO ROMANIA
italy_map = ('SAR','ITA','PAR',['LUC','MOD'],'TUS','PAP','SIC')
lowlands_map = ('NET','UNL','BEL','LUX')
iberia_map = ['POR','IBE','SPA'] # maybe add 'SPA'?
austria_map = ('AUS','KUK','HUN')
romania_map = ('KRA','MOL','ROM','WAL') # KRA include with romania cause i think it looks nice
yugoslavia_map = ['MON','YUG','SER']
balkan_map = ([austria_map,romania_map],[yugoslavia_map,'BUL'],[('ALB','BYZ','GRE'),'TUR']) #ALTERNATE MAP THAT KEEPS AH TOGETHER
#balkan_map = ('AUS','KUK',['HUN',romania_map],[yugoslavia_map,'BUL'],[('ALB','GRE'),'TUR']) #ALTERNATE MAP THAT SPLITS AH TO HACR

#([(austria_map,yugoslavia_map),(romania_map,'BUL')],[('ALB','GRE'),'TUR'])
uk_map = ['IRE',('SCO',['WLS','GBR','ENG'])]

europe_map = [([([uk_map,"ocean#0.02"],"ocean#0.02"),lowlands_map],('FRA',iberia_map)),(scandi_map, [german_map,poland_map],[('SWI',italy_map),balkan_map])]



bolivia_map = ('NPU','PEU','IQU','SPU','PBC','BOL','FND')
colombia_map = ['ECU','CLM','VNZ']
brazil_map = ('PRA','BRZ','PNI','URU')
argentina_map =['CHL',('PRG','ARG')]
southamerica_map = (colombia_map,[bolivia_map,brazil_map],argentina_map)
canada_map = ('HBC',['ORG','ONT','CAN','QUE','NBS','NVS','NEW'])
centralamerica_map = [(['GUA','ALT'],['ESL','UCA','HON'],['NIC','MKT'],'COS','PNM'),'HAI']
america_map = ((['ALK',canada_map],['HAW',("USA",'SEQ','TEX',"MEX",centralamerica_map)]),southamerica_map)


australia_map = [('WAS','SAS','SAS'),('NSW','AST','TAS'),('UNT','NZL')]
kazakhstan_map = ['KZH','KAZ',('OZH','UZH')]
turkestan_map = (kazakhstan_map,['KHI','BUK','KOK',],'TRH')
northcentralasia_map = (turkestan_map,['MAI','KUN'])
afpakistan_map = [([('HER','KAN'),'AFG',('KAF','KAB')],['MAK','BLH','KAL']),'PAK',('KAS','PAN','SIN')]

#princelystates_map = ('AWA','HYB','MYS')
#princelystates_map_north = [(BHW,[JAS,BIK],JOD,[([KUT,PLP],NAW,[JUN,BHV]),(BER,DHA),IDA,MEW]),([PTA,GAR],[JAI,(MUG,ALW)],[KOT,GWA,JHN,(AWA,BUN),[IND,BHO]])] #ND
#princelystates_map_south = ([KHP,SAT,(HYD,KNO),(NAG,[BAS,JEY]),(BAG,SUR,[PTN,MYB],NAR)],'MYS',[('COC','TRA'),'PUD','BCE']) #ND
#princelystates_map_east = [COO,(ASM,MNP)]
princelystatesnorthwest_map = [('BHW',['JAS','BIK'],'JOD',[(['KUT','PLP'],'NAW',['JUN','BHV']),('BER','DHA'),'IDA','MEW']),(['PTA','GAR'],['JAI',('MUG','ALW')],['KOT','GWA','JHN',('AWA','BUN'),['IND','BHO']])]
princelystatesnortheast_map= ['COO',('ASM','MNP')]
princelystatessouth_map = (['KHP','SAT',('HYD','KNO'),('NAG',['BAS','JEY']),('BAG','SUR',['PTN','MYB'],'NAR')],'MYS',[('COC','TRA'),'PUD','BCE'])
princelystates_map = ([princelystatesnorthwest_map,princelystatesnortheast_map],princelystatessouth_map)
india_map = ['PAN',princelystates_map,'BIC']


himalayas_map = ['CHT','LAD',('TIB',['NEP','SIK','BHU'])] #ND?????
indochina_map = ['BUR',(['SHS','CMI','LUA'],'IDO',[('SAI',[('PRK','SEL'),'JOH']),('CHP','CAM')]),'DAI']
borneo_map = (['SMB','BRU',('SUL','BLG')],[('LAN','PON'),'STG',('KTI','BNJ')])
indonesia_map = (['ACE','SAK','JMB',borneo_map,'BTN','TID'],['DEI',('SRK','YOG'),'BAL'])
china_map = ['XIN',('XIB','GUI','GNG','YUN',),('MCH',['SIH',('BEI','ZHI')],'SHA','AHU','HNA','YUE'),'CHI'] #might need more if mod added more from shattering
#china shatters tags MCH,AHU BEI GNG  GUI HNA  SHA SHN SIH  XIB  ZHI XIN YUN YUE 
asia_map = (['UKR','RUS'],[[(['CIR','CHC'],['ARB','PER']),([northcentralasia_map,himalayas_map],[afpakistan_map,india_map])],([china_map,[('KOR','ocean#0.002'),"ocean#0.02",('ocean#0.001','JAP','ocean#0.005')]],([indochina_map,('PHI','MGD')],indonesia_map,australia_map))])
#east_asia_map = ('RUS',["CHI",('KOR','PHI'),'JAP'],(["DAI","DEI"],"AST"))
#tag_map = [[america_map,(europe_map,[africa_map,asia_map])]]

arabia_map=(['EGY','HDJ','ARA',('JAB','NEJ')],[('ZAI','LAH'),'KAT','MAH','OMA','ABU','BHN'])
senegal_map = (['FTR','KRT','MAL','SGU','MSN'],'FTJ','SIL','LIB')
nigeria_map = ['ASH',('BRG','DAH'),('HAU','SOK',['OYO','BEN']),('BOR','BGI'),'WAD','DFR']
lakevictoria_map = ('ACH',[('BNY','ANK','RWD','BRD'),('BUG','KRG')])
ethiopia_map = [('TGR',[('BGM','GJM','WLG','KFA'),('WLO','SHW','SDM','BRN')]),(['AWS','ISQ','WSG'],'HAR'),('MJT','GLD')]
southafrica_map = [('ZIM',['TRN','GZA'],['ORA','ZUL'],'SAF'),'MAD']
northafrica_map = ['MOR','MAS','ALD','MGB',(['AIT','CON'],'TUG'),'TUN','TRI']
congo_map = ('AFS','KON')
africa_map = ([(northafrica_map,[senegal_map,nigeria_map]),arabia_map],([congo_map,(ethiopia_map,lakevictoria_map)],southafrica_map))

tag_map = [[america_map,"ocean#0.1",[(europe_map,"ocean#0.05",africa_map),asia_map]]]

OCEAN_MULTI = 0


TARG_FRAMES = 600
N_YEARS = max(years)-min(years)
FRAMES_PER_YEAR = int(TARG_FRAMES/N_YEARS)
FRAME_YEARS = np.append(np.arange(min(years),max(years),1/20),max(years))
FRAME_YEARS = np.append(np.arange(min(years),max(years),1/5),max(years))
FRAME_YEARS = np.append(np.arange(min(years),max(years),1/FRAMES_PER_YEAR),max(years))

#cdata = data[cur_year]
#cdata = DATA[cur_year]
dict_of_groups_and_pos = {}

counter = 1
list_of_ind = [0]
DONE = False
def deep_index(a,i):
    if len(i)==0:
        return a
    return deep_index(a[i[0]],i[1:])
def name_from_ind(i):
    return 'index'+''.join([str(i2) for i2 in i])

INDEXED = tag_map
tag_to_index = {}
while len(list_of_ind)>0:
    #print(list_of_ind)
    name = name_from_ind(list_of_ind)
    if name not in dict_of_groups_and_pos:
        dict_of_groups_and_pos[name] = {}
    temp = deep_index(INDEXED,list_of_ind)
    if type(temp) == str:
        dict_of_groups_and_pos[name]['tag'] = temp
        tag_to_index[temp]=name
        dict_of_groups_and_pos[name]['vert'] = type(deep_index(tag_map,list_of_ind))==tuple
        list_of_ind[-1] +=1
    else:
        #dict_of_groups_and_pos[name]['sub'] = type(deep_index(tag_map,list_of_ind))([name + str(i) for i in range(len(temp))])
        dict_of_groups_and_pos[name]['sub'] = [name + str(i) for i in range(len(temp))]
        dict_of_groups_and_pos[name]['vert'] = type(deep_index(tag_map,list_of_ind))==tuple
        list_of_ind +=[0]


    while list_of_ind[-1] == len(deep_index(INDEXED,list_of_ind[0:-1])):
        list_of_ind = list_of_ind[0:-1]
        if len(list_of_ind) == 0:
            break
        list_of_ind[-1] +=1

for ind in dict_of_groups_and_pos:
    if 'sub' in dict_of_groups_and_pos[ind]:
        for ind2 in dict_of_groups_and_pos[ind]['sub']:
            dict_of_groups_and_pos[ind2]['parent']=ind 



def tempfun(x):
    if type(x)==str:
        return [x]
    return sum([list(tempfun(i)) for i in x],[])

LIST_OF_MAPPED_TAGS = tempfun(tag_map)


def tempfun(tag):
    templist = []
    for y in years:
        if tag in DATA[y]:
            templist+=[DATA[y][tag]['gdp']]
        else:
            templist+=[0]
    templist = np.array(templist)
    templist = np.interp(FRAME_YEARS, years, templist)
    return templist

WORLD_TOTAL = 0
for tag in LIST_OF_MAPPED_TAGS:
    WORLD_TOTAL += tempfun(tag)

def tempfun(tag):
    templist = []
    for y in years:
        if tag in DATA[y]:
            templist+=[DATA[y][tag]['gdp']]
        else:
            templist+=[0]
    templist = np.array(templist)

    templist = np.interp(FRAME_YEARS, years, templist)

    if 'ocean' in tag:
        coe = float(tag.split('#')[1])*OCEAN_MULTI
        templist = coe * WORLD_TOTAL
    return templist
def get_val(ind,dic,fun = lambda tag:0):
    if 'val' in dic[ind]:
        return dic[ind]['val']
    if 'tag' in dic[ind]:
        val = fun(dic[ind]['tag'])
    elif 'sub' in dic[ind]:
        val = sum([get_val(ind2,dic,fun) for ind2 in dic[ind]['sub']])
    dic[ind]['val']=val
    return val

for ind in dict_of_groups_and_pos:
    if 'val' not in dict_of_groups_and_pos[ind]:
        dict_of_groups_and_pos[ind]['val']=get_val(ind,dict_of_groups_and_pos,tempfun)



dict_of_groups_and_pos['index0']['pos']=[
    0*FRAME_YEARS,
    0*FRAME_YEARS,
    1+0*FRAME_YEARS,
    1+0*FRAME_YEARS] #x,y,width,height

# dict_of_groups_and_pos['index0']['pos']=[ # THIS PART WOULD MAKE THE TOTAL AREA SCALE WITH TIME
#     0.5-0.5*(np.sqrt(WORLD_TOTAL/np.max(WORLD_TOTAL))),
#     0.5-0.5*(np.sqrt(WORLD_TOTAL/np.max(WORLD_TOTAL))),
#     1*(np.sqrt(WORLD_TOTAL/np.max(WORLD_TOTAL))),
#     1*(np.sqrt(WORLD_TOTAL/np.max(WORLD_TOTAL)))] #x,y,width,height


def get_pos(ind,dic,fun = lambda tag:0):
    if 'pos' in dic[ind]:
        return dic[ind]['pos']
    if 'tag' in dic[ind]:
        val = fun(dic[ind]['tag'])
    elif 'sub' in dic[ind]:
        val = sum([get_val(ind2,dic,fun) for ind2 in dic[ind]['sub']])
    dic[ind]['val']=val
    return val

gif_path = output_figure_location+r'\gif_frames' 
if not os.path.exists(gif_path):
    os.makedirs(gif_path)
if ENABLE_EMPTY_FOLDERS:
    for i in range(1,10):
        temp_path = output_figure_location+r'\empty_folder'+str(i)+'_' 
        if not os.path.exists(temp_path):
            os.makedirs(temp_path)
for ind in dict_of_groups_and_pos:
    if 'sub' in dict_of_groups_and_pos[ind]:
        #vals = [dict_of_groups_and_pos[ind2]['val'] for ind2 in dict_of_groups_and_pos[ind]['sub']]
        temp_sum = 0
        val = dict_of_groups_and_pos[ind]['val']
        #if val == 0:
        #    print(ind,dict_of_groups_and_pos[ind]['pos'])
        #if val > 0:
        if True:
            x,y,w,h=dict_of_groups_and_pos[ind]['pos']
            if dict_of_groups_and_pos[ind]['vert'] == False:
                for ind2 in dict_of_groups_and_pos[ind]['sub']:
                    cval = dict_of_groups_and_pos[ind2]['val']

                    cx=x+w*np.divide(temp_sum, val, where=val!=0)
                    cy=y
                    cw=w*np.divide(cval, val, where=val!=0)
                    ch=h
                    dict_of_groups_and_pos[ind2]['pos'] = [cx,cy,cw,ch]
                    temp_sum+=cval

            elif dict_of_groups_and_pos[ind]['vert'] == True:
                for ind2 in dict_of_groups_and_pos[ind]['sub']:
                    cval = dict_of_groups_and_pos[ind2]['val']

                    cx=x
                    cy=y+h*np.divide(temp_sum, val, where=val!=0)
                    cw=w
                    ch=h*np.divide(cval, val, where=val!=0)
                    dict_of_groups_and_pos[ind2]['pos'] = [cx,cy,cw,ch]
                    temp_sum+=cval
        else:
            for ind2 in dict_of_groups_and_pos[ind]['sub']:
                dict_of_groups_and_pos[ind2]['pos'] = dict_of_groups_and_pos[ind]['pos']

img_file_list = []
for year_index, cur_year in enumerate(FRAME_YEARS):
    ## FIGURE ######################################
    ENABLE_change_plot_size = False
    fig, ax = plt.subplots(figsize=(10,5))
    for ind in dict_of_groups_and_pos:
        if 'tag' in dict_of_groups_and_pos[ind]:
            if dict_of_groups_and_pos[ind]['val'][year_index]>0:
                tag =  dict_of_groups_and_pos[ind]['tag']
                color = get_country_col(tag)
                if 'ocean' in tag:
                    color = 'navy'
                x,y,width,height = dict_of_groups_and_pos[ind]['pos']
                ax.add_patch(
                        Rectangle(xy=(x[year_index], 1-y[year_index]-height[year_index]), width=width[year_index],
                                    height=height[year_index], facecolor=color, edgecolor='0',lw=0)
                    )

    plt.tick_params(left = False, right = False , labelleft = False , 
                    labelbottom = False, bottom = False) 
    plt.title(str(round(cur_year)),fontsize=30)
    #ax.set_ylim(0.1, 1.1)

    temp_name = gif_path+r'\fig'+str(cur_year)+'.png'
    img_file_list += [temp_name]
    plt.figtext(0.125, 0.93, "HMPS - Henry's MultiPlayer Stats", fontsize=10, color='grey')#text_color)
    plt.savefig(temp_name, bbox_inches='tight')
    plt.close()

imgs_list = []
for filename in img_file_list:
    imgs_list.append(iio.imread(filename))
iio.imwrite(output_figure_location+r'\80_geotree_gif.gif',imgs_list, duration = 50,loop=0)


###### VIDEO
video_name = output_figure_location+r'\81_geotree_mp4.mp4'

#images = [img for img in os.listdir(image_folder) if img.endswith(".png")]
images = img_file_list
frame = cv2.imread(images[0])
height, width, layers = frame.shape
video = cv2.VideoWriter(video_name, 0, 30, (width,height))
for image in images:
    video.write(cv2.imread(image))
cv2.destroyAllWindows()
video.release()


# In[ ]:





# In[ ]:





# ## GIF 2 (SOL)

# In[59]:


TARG_FRAMES = 500
N_YEARS = max(years)-min(years)
FRAMES_PER_YEAR = int(TARG_FRAMES/N_YEARS)
FRAME_YEARS = np.append(np.arange(min(years),max(years),1/20),max(years))
FRAME_YEARS = np.append(np.arange(min(years),max(years),1/5),max(years))
FRAME_YEARS = np.append(np.arange(min(years),max(years),1/FRAMES_PER_YEAR),max(years))




gif_path = output_figure_location+r'\gif_frames' 
if not os.path.exists(gif_path):
    os.makedirs(gif_path)
if ENABLE_EMPTY_FOLDERS:
    for i in range(1,10):
        temp_path = output_figure_location+r'\empty_folder'+str(i)+'_' 
        if not os.path.exists(temp_path):
            os.makedirs(temp_path)
for ind in dict_of_groups_and_pos:
    if 'sub' in dict_of_groups_and_pos[ind]:
        #vals = [dict_of_groups_and_pos[ind2]['val'] for ind2 in dict_of_groups_and_pos[ind]['sub']]
        temp_sum = 0
        val = dict_of_groups_and_pos[ind]['val']
        #if val == 0:
        #    print(ind,dict_of_groups_and_pos[ind]['pos'])
        #if val > 0:
        if True:
            x,y,w,h=dict_of_groups_and_pos[ind]['pos']
            if dict_of_groups_and_pos[ind]['vert'] == False:
                for ind2 in dict_of_groups_and_pos[ind]['sub']:
                    cval = dict_of_groups_and_pos[ind2]['val']

                    cx=x+w*np.divide(temp_sum, val, where=val!=0)
                    cy=y
                    cw=w*np.divide(cval, val, where=val!=0)
                    ch=h
                    dict_of_groups_and_pos[ind2]['pos'] = [cx,cy,cw,ch]
                    temp_sum+=cval

            elif dict_of_groups_and_pos[ind]['vert'] == True:
                for ind2 in dict_of_groups_and_pos[ind]['sub']:
                    cval = dict_of_groups_and_pos[ind2]['val']

                    cx=x
                    cy=y+h*np.divide(temp_sum, val, where=val!=0)
                    cw=w
                    ch=h*np.divide(cval, val, where=val!=0)
                    dict_of_groups_and_pos[ind2]['pos'] = [cx,cy,cw,ch]
                    temp_sum+=cval
        else:
            for ind2 in dict_of_groups_and_pos[ind]['sub']:
                dict_of_groups_and_pos[ind2]['pos'] = dict_of_groups_and_pos[ind]['pos']

img_file_list = []
for year_index, cur_year in enumerate(FRAME_YEARS):
    ## FIGURE ######################################
    ENABLE_change_plot_size = False
    fig, ax = plt.subplots(figsize=(10,5))
    for ind in dict_of_groups_and_pos:
        if 'tag' in dict_of_groups_and_pos[ind]:
            if dict_of_groups_and_pos[ind]['val'][year_index]>0:
                tag =  dict_of_groups_and_pos[ind]['tag']
                color = get_country_col(tag)
                if 'ocean' in tag:
                    color = 'navy'
                x,y,width,height = dict_of_groups_and_pos[ind]['pos']
                ax.add_patch(
                        Rectangle(xy=(x[year_index], 1-y[year_index]-height[year_index]), width=width[year_index],
                                    height=height[year_index], facecolor=color, edgecolor='0',lw=0)
                    )

    plt.tick_params(left = False, right = False , labelleft = False , 
                    labelbottom = False, bottom = False) 
    plt.title(str(round(cur_year)),fontsize=30)
    #ax.set_ylim(0.1, 1.1)

    temp_name = gif_path+r'\fig'+str(cur_year)+'.png'
    img_file_list += [temp_name]
    plt.savefig(temp_name, bbox_inches='tight')
    plt.close()

imgs_list = []
for filename in img_file_list:
    imgs_list.append(iio.imread(filename))
#iio.imwrite(output_figure_location+r'\80_geotree\gif.gif',imgs_list, duration = 50,loop=0)
iio.imwrite(output_figure_location+r'\80_geotree_gif.gif',imgs_list, duration = 50,loop=0)

