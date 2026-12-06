# What Makes a Song Popular?
### A Data Analytics Study of Spotify Tracks, Genres and Audio Features

**YBS405 Big Data Management – Project 3** · Piri Reis University, Management Information Systems
Team: Ayşe Melek Demirhan (20220305044), Mustafa Demirhan (20220305054)

**Power BI dashboard (university account sign-in):** https://app.powerbi.com/links/nf8iBUzHDs?ctid=94038d92-77fe-4ba6-b1b7-f5819356689c&pbi_source=linkShare  
**Presentation (PowerPoint):** https://pirireisedutr-my.sharepoint.com/:p:/g/personal/aysemelek_demirhan_stu_pirireis_edu_tr/IQB87cWvKBQ2RZl66YZGzS2MAfUVRumSH3sqmiNqqs-aeO4?e=7l2LZ8  
**Report:** `report/Project3_Report.docx`

## Research questions
1. Which genres, sub-genres and artists have the highest average popularity, and which artists appear most often?
2. Which audio features are related to a song's popularity, and how strong are these relationships?
3. How do the audio profiles of the six genres (pop, rap, rock, latin, R&B, EDM) differ?
4. How have song characteristics changed over time (1960s → 2020)?

## Dataset
Spotify Songs, TidyTuesday 2020-01-21 – collected from the Spotify Web API with the `spotifyr` package.
Source: https://github.com/rfordatascience/tidytuesday/tree/master/data/2020/2020-01-21

32,833 rows × 23 columns · 28,356 unique songs · 10,692 artists · 471 playlists · 6 genres / 24 sub-genres · released 1957–2020 · snapshot January 2020.

## Key findings
| | |
|---|---|
| Most / least popular genre | pop 48.9 · latin 47.9 … edm 38.6 (average popularity, songs with popularity > 0) |
| Most / least popular sub-genre | post-teen pop 58.1 … progressive electro house 31.5 |
| Artist with most songs | Queen (130); highest average (≥10 songs): Billie Eilish 77.0 |
| Feature–popularity links | all weak: instrumentalness r = −0.13, duration −0.11, energy −0.08, acousticness +0.07 |
| Explained variance | audio features R² = 0.046; features + genre R² = 0.077 |
| Trends 1960s → 2010s | louder (−9.8 → −6.4 dB), more danceable (0.52 → 0.66), less acoustic (0.35 → 0.18), less positive (valence 0.62 → 0.47); duration peaked in the 1980s (4.47 min) and fell to 3.24 min in early 2020 |

## Repository contents
| Path | Content |
|---|---|
| `spotify_analysis.ipynb` | Full analysis: quality check, cleaning, RQ1–RQ4, figures, exports (executed, outputs included) |
| `build_notebook.py` | Script that generates and runs the notebook |
| `data/spotify_songs.csv` | Raw data |
| `data/clean/` | Clean tables: `songs_clean`, `song_genre`, `artists`, `genres`, `subgenres`, `decade_trends`, `feature_correlations` |
| `figures/` | Figures used in the report (incl. Power BI screenshots) |
| `report/Project3_Report.docx` | Final project report |
| `powerbi/POWERBI_GUIDE.md` | Power Query steps and DAX measures used in the Power BI dashboard |

## Cleaning steps
- 5 rows with missing track/artist/album names removed.
- 4,477 duplicate rows (same song in several playlists): one row per song for song-level analysis, one row per song × genre for genre comparisons.
- Release date in 3 formats (YYYY-MM-DD, YYYY-MM, YYYY) → `release_year`, `decade`.
- 2,620 songs with popularity 0 flagged (`zero_popularity`) and excluded from popularity analyses.
- `duration_ms` → `duration_min`; `popularity_group` = Low (0–33) / Medium (34–66) / High (67–100); `mode` → Major/Minor.

## How to run
```bash
pip install -r requirements.txt
jupyter notebook spotify_analysis.ipynb      # or open it in Google Colab
# to regenerate and re-execute the notebook from scratch:
python build_notebook.py
```

## Limitations
The data is a January 2020 snapshot sampled from genre playlists, not a random sample of Spotify; popularity favours recently played songs; correlation is not causation.
