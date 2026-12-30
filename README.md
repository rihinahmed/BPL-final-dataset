# BPL final dataset

Every ball bowled in the Bangladesh Premier League (BPL) from the first season in 2012 to the 2025/26 season, in one Excel workbook. Each match is linked to the weather at the ground, the pitch report for that season, and press photographs taken at the game.

The dataset is described in the paper *A Linked Ball-by-Ball Dataset of the Bangladesh Premier League with Weather, Pitch Reports and Match Photographs*.

## What is inside

| | |
|---|---|
| Seasons | 12 (2011/12 to 2025/26) |
| Matches | 469 |
| Deliveries (balls) | 111,232 |
| Players | 543 |
| Venues | 5 |
| Photographs | 485, of which 453 are linked to a match |
| Weather | 8 numeric readings for every match |

## Files

```
BPL-final-dataset/
├── BPL_final_dataset (2).xlsx   main workbook, all tables
├── BPL_images_by_match.zip      photographs, one folder per match
├── BPL_photo_gallery.xlsx       photographs shown next to their captions
├── BPL_ER_diagram.pdf           how the tables connect
├── requirements.txt             Python packages for the scripts
└── code/
    ├── validate.py              runs the 19 checks from the paper
    ├── make_assets.py           redraws the data figures and tables
    ├── data_dictionary.csv      meaning of every column
    └── validation_results.csv   output of validate.py
```

### Sheets in the workbook

| Sheet | Rows | One row is |
|---|---|---|
| `BPL_final` | 111,232 | one ball, with match, weather and pitch columns attached |
| `matches` | 469 | one match |
| `images` | 485 | one photograph |
| `image_players` | 520 | one player named in a photo caption |
| `pitch_report` | 15 | one season's pitch report |
| `pitch_report_venues` | 32 | one venue in one season's report |
| `venues` | 5 | one ground |
| `teams` | 34 | one team name |
| `players` | 543 | one player |
| `officials` | 51 | one umpire or match referee |

`code/data_dictionary.csv` explains each column. The usual join key is `match_id`, which is the Cricsheet match number.

## Running the checks yourself

You need Python 3.9 or newer. Nothing else has to be installed by hand; the steps below set up the packages.

**1. Get the repository**

```bash
git clone https://github.com/rihinahmed/BPL-final-dataset.git
cd BPL-final-dataset
```

Or download the ZIP from the green *Code* button on GitHub and unzip it. Do not unzip `BPL_images_by_match.zip`; the script reads it as it is.

**2. Create a virtual environment and install the packages**

On Windows (Command Prompt or PowerShell):

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

On macOS or Linux:

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

**3. Run the checks**

```bash
python code/validate.py
```

Reading the workbook takes about a minute. The script prints one line per check, marked PASS or FAIL, and writes the table to `code/validation_results.csv`. The expected ending is:

```
19 checks, 1 with failures
```

If the workbook or zip is somewhere else, give the paths:

```bash
python code/validate.py "path/to/BPL_final_dataset (2).xlsx" path/to/BPL_images_by_match.zip
```

**4. Redraw the figures and tables (optional)**

```bash
python code/make_assets.py
```

This writes four PDF figures to `output/figures/` and five LaTeX tables to `output/tables/`. They are the same files used in the paper: scoring by season and by phase, wicket types, weather by month, dew spread against chasing wins, run rate per over, first-innings totals and weather distributions.

### What the checks test

| Group | Checks |
|---|---|
| Balls | runs off the bat plus extras equal total runs; no ball appears twice; no innings has more than ten wickets or more than 120 legal balls |
| Results | the stored winning margin and target agree with the balls |
| Weather | all readings present; humidity and cloud cover between 0 and 100; rain not negative; dew point not above air temperature; dew spread equals temperature minus dew point |
| Pitch | the pitch label agrees with the match run rate; the run rate agrees with the balls |
| Links | every player id exists; every linked photo points to a real match of the same season; every photo file exists in the zip |

### The one known failure

Match `1208093` (31 December 2019, Chattogram Challengers against Cumilla Warriors) fails the winning-margin check. Cumilla Warriors won by 2 wickets, so they lost 8, but the chasing innings adds up to 7 wickets in the data. One ball in the 20th over has two dismissals in the Cricsheet file, a run out and a retired out. The flat table keeps both names in one row (`run out; retired out`) but sets `is_wicket` to 1, so any wicket count for this match is one short. We did not edit the table. If you count dismissals, add one for this ball. The script prints the row when you run it.

### Common problems

- `ModuleNotFoundError: No module named 'pandas'`: the virtual environment is not active. Run the `activate` line from step 2 again.
- `File not found`: run the command from the repository folder, or pass the file paths as shown above.
- `python` not found on macOS or Linux: use `python3`.

## Sources

- Ball-by-ball data: [Cricsheet](https://cricsheet.org), under the Open Data Commons Attribution License (ODC-By 1.0).
- Weather: [Open-Meteo](https://open-meteo.com) historical weather API, under CC BY 4.0.
- Pitch reports: compiled from published season reports and match previews.
- Photographs: press photographs. The archive is provided for research reference; copyright stays with the original photographers and outlets, and the `images` sheet keeps the caption and source of each one.

Photos in the `BPL 2021` folder are from the Bangabandhu T20 Cup 2020, not a BPL season, so they have no `match_id`.

## Licence

The workbook and its tables are released under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). You may copy, share and adapt them for any purpose if you give credit. Please keep these notices when you reuse the data:

> Contains information from Cricsheet, made available under the ODC Attribution License.
> Weather data by Open-Meteo.com.

The photographs are not covered by this licence.

## Citation

If you use the dataset, please cite the paper and the repository:

```bibtex
@misc{bpl_dataset,
  author       = {Rihin, Md. Mahfuz Ahmed and Taki, Md. Azmain and Hossain, Md. Tamim and Sharmin, Nusrat},
  title        = {A Linked Ball-by-Ball Dataset of the Bangladesh Premier League with Weather, Pitch Reports and Match Photographs},
  year         = {2026},
  howpublished = {\url{https://github.com/rihinahmed/BPL-final-dataset}},
  note         = {Version 1.0.0}
}
```

## Authors

Department of Computer Science and Engineering, Military Institute of Science and Technology, Dhaka, Bangladesh.

- Md. Mahfuz Ahmed Rihin, ahmedrihin.official@gmail.com
- Md. Azmain Taki, ajmaintaki.1@gmail.com
- Md. Tamim Hossain, tamim0072276@gmail.com
- Dr. Nusrat Sharmin, nusrat.cse@aust.edu

Questions and corrections are welcome through GitHub issues.
