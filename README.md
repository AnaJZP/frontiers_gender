# Where Women Lead Matters: replication materials

Code and processed data for the article *Where Women Lead Matters: Portfolio Segregation and Gendered Experiences of Corruption in Mexico's State Administrations*, by Ana Lorena Jiménez-Preciado, Humberto Ríos-Bolívar and Nora Gavira-Durón, submitted to the Research Topic "Gender and Corruption: Bureaucratic Integrity and Governance in the Global South" (*Frontiers in Political Science*).

## Data sources

All data are public:

| Source | Use |
|---|---|
| INEGI, National Census of State Governments (CNGSPSPE 2011–2020, CNGE 2021–2025), open data, module on public administration | Sex and main function of the head of every state institution; staff; sanctioned staff |
| INEGI, National Survey of Government Quality and Impact (ENCIG) 2017–2025, microdata | Corruption experiences of users of public services, by sex |
| INEGI, GDP by state, base year 2018 | Control: GDP per capita |
| CONAPO, population projections 2020–2070 | Control: population |

The full list of files is in `data/raw/download_list.txt`.

## Repository structure

```
code/            analysis scripts, run in numerical order from the repository root
data/raw/        original files (not tracked; see download_list.txt)
data/processed/  processed datasets and model results used in the article
output/          Figures 1 and 2
```

## How to reproduce

```bash
pip install -r requirements.txt
python code/00_download_data.py      # downloads and unzips the raw files into data/raw/
python code/01_titulares.py          # heads of institutions 2019-2024 (census editions 2020-2025)
python code/02_funciones.py          # INEGI main-function codes harmonized into portfolios
python code/03_join_tit.py           # joins heads and portfolios (Table 1)
python code/04_encig.py              # ENCIG users and victims by person, 2017-2025
python code/05_panel.py              # state-year panel
python code/06_controles.py          # GDP per capita and population
python code/07_tablas.py             # Table 1 and descriptive statistics
python code/08_sanciones.py          # institution-level sanctions
python code/09_sanc_fe.py            # sanction models with institution fixed effects (Table 5)
python code/10_tablas2.py            # main models with controls and robustness (Tables 2-4)
python code/11_figura1.py            # Figure 1
python code/12_figura2.py            # Figure 2 (gender gap by share of women heads)
```

INEGI's website sometimes blocks scripted downloads. If `00_download_data.py` fails, download the files in `data/raw/download_list.txt` with a browser into `data/raw/` and run the script again: it skips files that already exist and unzips them.

## Main processed files

| File | Content |
|---|---|
| `titulares_institucion.csv` | One row per institution and year (close of 2019–2024): state, institution, sex of the head, INEGI main function and harmonized portfolio |
| `titulares_estatal.csv` | Share of women heads by state and census edition (2017–2025), overall and by portfolio group |
| `encig_personas.parquet` | ENCIG selected respondents 2017–2025: state, sex, expansion factor, contact with officials, victim of corruption |
| `encig_estatal.csv` | Corruption prevalence per 100,000 users by state, wave and sex |
| `panel_estatal.csv` | Analysis panel: 32 states × 5 ENCIG waves |
| `sanciones_institucion.csv` | Institution-year sanctions, staff and sex of the head (2020–2024) |
| `tablas.json` | Estimates reported in Tables 1–5 |

The ENCIG indicators reproduce INEGI's official figures: the number of victims matches exactly in 2023 and 2025, and national prevalence rates differ by less than 1% in 2017–2021.
