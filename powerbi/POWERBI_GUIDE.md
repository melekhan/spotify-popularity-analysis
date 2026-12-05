# Rebuilding the dashboard in Power BI Desktop

The clean tables in `data/clean/` are ready to load into Power BI. This guide recreates the web dashboard's views.

## 1. Load the data
Home → Get data → Text/CSV, and load:
- `songs_clean.csv` (one row per song – main fact table)
- `song_genre.csv` (one row per song × genre)
- `artists.csv`, `genres.csv`, `decade_trends.csv`, `feature_correlations.csv` (summary tables)

In Power Query, check the types: `track_popularity`, `release_year` = Whole number; audio features, `duration_min` = Decimal number; `zero_popularity` = True/False.

## 2. Model
- Relationship: `song_genre[track_id]` (many) → `songs_clean[track_id]` (one), single direction.
- Optional: a Genre dimension from `genres.csv` related to `song_genre[playlist_genre]`.

## 3. Measures (DAX)
```DAX
Songs = DISTINCTCOUNT ( songs_clean[track_id] )
Artists = DISTINCTCOUNT ( songs_clean[track_artist] )
Avg Popularity = CALCULATE ( AVERAGE ( songs_clean[track_popularity] ), songs_clean[zero_popularity] = FALSE () )
High Popularity % =
    DIVIDE (
        CALCULATE ( [Songs], songs_clean[track_popularity] >= 67 ),
        CALCULATE ( [Songs], songs_clean[zero_popularity] = FALSE () )
    )
Avg Duration (min) = AVERAGE ( songs_clean[duration_min] )
Avg Popularity by Genre =
    CALCULATE (
        AVERAGE ( songs_clean[track_popularity] ),
        songs_clean[zero_popularity] = FALSE (),
        CROSSFILTER ( song_genre[track_id], songs_clean[track_id], BOTH )
    )
```

## 4. Report page
| Visual | Fields |
|---|---|
| Slicers (top) | `song_genre[playlist_genre]` (buttons), `songs_clean[release_year]` (between), `songs_clean[track_artist]` (search) |
| 5 KPI cards | Songs, Artists, Avg Popularity, High Popularity %, Avg Duration (min) |
| Clustered bar | Axis `playlist_genre`, value `Avg Popularity by Genre`, sorted descending |
| Bar (diverging) | `feature_correlations[feature]` × `pearson_r`, conditional colour: red < 0, blue > 0 |
| Line chart | `songs_clean[decade_label]` × average of the chosen feature (use a field parameter for the metric switch) |
| Bar | `playlist_subgenre` × Avg Popularity (Top N 6 / Bottom N 6 filter) |
| Matrix | rows `playlist_genre`, values: average danceability, energy, valence, acousticness, speechiness, instrumentalness, liveness; background colour scale |
| Table | `track_artist`, Songs, Avg Popularity, Top N 12 by Songs |

Use the genre colours from the analysis so the charts match: edm `#257de0`, latin `#f47230`, pop `#00b894`, r&b `#f2a600`, rap `#ee7fac`, rock `#008a17`.

## 5. Publish
File → Publish → Power BI Service, then File → Embed report → Publish to web (public) to get a public link (your organisation's admin must allow "Publish to web").
