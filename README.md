# vic3_graphies

HoI4-style stat graphs for Victoria 3 multiplayer campaigns. It reads a series of
Vic3 save files and plots every country over time: GDP, income and expenses,
construction, population, prestige, power blocs, treemaps, a player timeline,
and animated GIF/MP4 maps.

## Files

| File | What it is |
| --- | --- |
| `reading.ipynb` | The whole tool: reads saves, builds the data and draws every graph |
| `00_countries.txt` | Vanilla Vic3 country definitions, used for country colours |
| `00_dod_countries.txt` | Country definitions for "dod" campaigns, used when `campaign_name` contains `dod_` |

## Setup (once)

1. Install Python 3.11 or newer.
2. In this folder, install the libraries:
   ```
   pip install -r requirements.txt
   ```
3. **Make Vic3 write plain-text saves.** By default the game compresses its saves,
   and the reader cannot open those. In Steam, open Victoria 3 → Properties →
   Launch Options and add `-debug_mode`. To check, open a `.v3` file in Notepad:
   it should be readable text with `game_date=` near the top. Ironman saves
   don't work. Compressed saves are skipped with a `SKIPPED` message.

## Each campaign

1. Open `reading.ipynb` in Jupyter (`jupyter notebook`) or VS Code.
2. In the **FILES** cell, set `campaign_name` to a name for the campaign,
   e.g. `"sunday_game_20_04_2026"`.
3. Play, and save the game manually at each point you want on the graphs.
   Autosaves are ignored.
4. Run all cells. With `ENABLE_auto_move = 1` the notebook copies every save
   made in the last `copy_timing_period` seconds (6 hours by default) from
   `Documents\Paradox Interactive\Victoria 3\save games` into `saves\`, reads
   them, then archives them in `past campaigns\<campaign_name>\saves\`.
   Parsed data is cached in `past campaigns\<campaign_name>\compressed\data`,
   so each session only reads the new saves.
5. The graphs go to `output\graphs\` and the CSV tables to `output\tables\`.
   Both folders are emptied on every run.

The save folder is found automatically, including OneDrive Documents. If yours
is somewhere else, set `VICTORIA_3_FILE_SAVE_LOCATION` in the settings cell.

### Useful settings (settings cell)

- `ENABLE_REREAD = 1`: rebuild a campaign from its archived saves instead of the cache.
- `great_powers`, `potential_great_powers`, the `*_threshold` values: which tags count as majors.
- `DO_NOT_PLOT_AS_PLAYER`, `ALWAYS_PLOT_AS_PLAYER_MAJOR`, `ALWAYS_PLOT_AS_PLAYER_MINOR`: force tags in or out.
- `power_metric_fun`: what majors are ranked by (prestige by default).
- `GAME_START_YEAR`: 1836 for vanilla.

To add or change a graph, edit `plot_names_and_funs` (line graphs) or
`tree_plots` (treemaps) in the "Line funs 1" and "TREE" cells.
