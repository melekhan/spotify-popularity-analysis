"""Builds and executes spotify_analysis.ipynb."""
import nbformat as nbf
from nbclient import NotebookClient

nb = nbf.v4.new_notebook()
C = []
def md(s): C.append(nbf.v4.new_markdown_cell(s))
def code(s): C.append(nbf.v4.new_code_cell(s))

md("""# What Makes a Song Popular?
### A Data Analytics Study of Spotify Tracks, Genres and Audio Features
**YBS405 Big Data Management – Project 3** · Ayşe Melek Demirhan (20220305044), Mustafa Demirhan (20220305054)

**Dataset:** Spotify Songs (TidyTuesday 2020-01-21, collected from the Spotify Web API with the `spotifyr` package).
Source: https://github.com/rfordatascience/tidytuesday/tree/master/data/2020/2020-01-21

**Research questions**
1. Which genres, sub-genres and artists have the highest average popularity, and which artists appear most often?
2. Which audio features are related to a song's popularity, and how strong are these relationships?
3. How do the audio profiles of the six genres differ?
4. How have song characteristics changed over time (1960s → 2020)?""")

code("""import pandas as pd, numpy as np
import matplotlib.pyplot as plt, seaborn as sns
from pathlib import Path
pd.set_option('display.width', 140); pd.set_option('display.max_columns', 30)
FIG = Path('figures'); FIG.mkdir(exist_ok=True)
OUT = Path('data/clean'); OUT.mkdir(parents=True, exist_ok=True)

# Validated categorical palette (fixed order, one colour per genre – never re-cycled)
GENRES = ['edm', 'latin', 'pop', 'r&b', 'rap', 'rock']
GENRE_COL = dict(zip(GENRES, ['#257de0', '#f47230', '#00b894', '#f2a600', '#ee7fac', '#008a17']))
BLUE = '#257de0'
plt.rcParams.update({'figure.dpi': 110, 'savefig.dpi': 160, 'axes.spines.top': False, 'axes.spines.right': False,
                     'axes.grid': True, 'grid.color': '#e6e6e6', 'grid.linewidth': 0.6, 'axes.axisbelow': True,
                     'axes.edgecolor': '#999999', 'axes.labelcolor': '#333333', 'xtick.color': '#555555',
                     'ytick.color': '#555555', 'font.size': 10, 'axes.titleweight': 'bold', 'axes.titlesize': 12})
def save(fig, name):
    fig.tight_layout(); fig.savefig(FIG / f'{name}.png', bbox_inches='tight', facecolor='white'); plt.show()""")

md("## 1. Load the raw data")
code("""raw = pd.read_csv('data/spotify_songs.csv')
print(raw.shape)
raw.head(3)""")
code("""raw.info()""")

md("""## 2. Data quality check
We check for missing values, duplicated songs, the format of the release date and songs with a popularity of 0.""")
code("""quality = pd.Series({
    'rows': len(raw),
    'columns': raw.shape[1],
    'unique songs (track_id)': raw.track_id.nunique(),
    'unique artists': raw.track_artist.nunique(),
    'playlists': raw.playlist_id.nunique(),
    'rows with a missing name/artist/album': int(raw[['track_name','track_artist','track_album_name']].isna().any(axis=1).sum()),
    'duplicate rows (same track_id in several playlists)': int(raw.duplicated('track_id').sum()),
    'exact duplicate rows': int(raw.duplicated().sum()),
    'rows with popularity = 0': int((raw.track_popularity == 0).sum()),
    'unique songs with popularity = 0': int(raw.drop_duplicates('track_id').track_popularity.eq(0).sum()),
})
quality""")
code("""# Release date comes in three formats
fmt = raw.track_album_release_date.astype(str).str.len().map({10: 'YYYY-MM-DD', 7: 'YYYY-MM', 4: 'YYYY'})
fmt.value_counts()""")

md("""## 3. Cleaning and transformation
* **Missing values:** 5 rows have no track/artist/album name → removed (the audio features alone cannot be attributed to a song).
* **Release date:** the three formats are unified by taking the first 4 characters as `release_year`; `decade` is derived from it.
* **Duration:** `duration_ms` → `duration_min`.
* **Popularity groups:** Low (0–33), Medium (34–66), High (67–100).
* **Popularity = 0:** these songs are kept in the data but flagged (`zero_popularity`). They are mostly tracks whose Spotify ID was later replaced (re-releases, removed versions), so a score of 0 does not mean "unpopular". Popularity analyses use songs with popularity > 0.
* **Duplicates:** the same song appears in several playlists. We build two tables:
  * `songs` – one row per song (first playlist kept) → used for popularity, feature and time analyses;
  * `song_genre` – one row per song × genre → used for genre comparisons, so a song listed in both a pop and a rap playlist counts once for each genre.""")
code("""df = raw.dropna(subset=['track_name', 'track_artist', 'track_album_name']).copy()
df['release_year'] = df.track_album_release_date.astype(str).str[:4].astype(int)
df['decade'] = (df.release_year // 10 * 10)
df['decade_label'] = df.decade.astype(str) + 's'
df['duration_min'] = (df.duration_ms / 60000).round(3)
df['zero_popularity'] = df.track_popularity.eq(0)
df['popularity_group'] = pd.cut(df.track_popularity, bins=[-1, 33, 66, 100], labels=['Low (0-33)', 'Medium (34-66)', 'High (67-100)'])
df['mode_label'] = df['mode'].map({1: 'Major', 0: 'Minor'})

songs = df.drop_duplicates('track_id', keep='first').reset_index(drop=True)
song_genre = df.drop_duplicates(['track_id', 'playlist_genre']).reset_index(drop=True)
pop = songs[~songs.zero_popularity]          # popularity analyses
pop_sg = song_genre[~song_genre.zero_popularity]
print('rows after removing missing names:', len(df))
print('songs table:', len(songs), '| song x genre table:', len(song_genre), '| songs with popularity > 0:', len(pop))""")

md("## 4. Exploratory overview")
code("""FEATURES = ['danceability', 'energy', 'valence', 'acousticness', 'speechiness', 'instrumentalness',
            'liveness', 'loudness', 'tempo', 'duration_min']
songs[['track_popularity'] + FEATURES].describe().T.round(3)""")
code("""fig, ax = plt.subplots(figsize=(8, 3.6))
ax.hist(songs.track_popularity, bins=50, color=BLUE, edgecolor='white', linewidth=0.6)
ax.set(title='Distribution of track popularity (unique songs)', xlabel='Popularity (0–100)', ylabel='Number of songs')
ax.annotate(f"{int(songs.zero_popularity.sum()):,} songs at 0", xy=(1, songs.zero_popularity.sum()),
            xytext=(12, songs.zero_popularity.sum()*0.9), arrowprops=dict(arrowstyle='->', color='#666'), color='#333')
save(fig, '01_popularity_distribution')""")

md("## 5. RQ1 – Genres, sub-genres and artists")
code("""genre_stats = (pop_sg.groupby('playlist_genre')
               .agg(songs=('track_id', 'count'), avg_popularity=('track_popularity', 'mean'),
                    median_popularity=('track_popularity', 'median'),
                    share_high=('popularity_group', lambda s: (s == 'High (67-100)').mean() * 100))
               .round(1).sort_values('avg_popularity', ascending=False))
genre_stats""")
code("""fig, ax = plt.subplots(figsize=(8, 3.8))
g = genre_stats.sort_values('avg_popularity')
bars = ax.barh(g.index, g.avg_popularity, color=[GENRE_COL[x] for x in g.index], height=0.6)
for b, v in zip(bars, g.avg_popularity):
    ax.text(v + 0.5, b.get_y() + b.get_height()/2, f'{v:.1f}', va='center', color='#333')
ax.set(title='Average popularity by genre (songs with popularity > 0)', xlabel='Average popularity', xlim=(0, 60))
ax.grid(axis='y', visible=False)
save(fig, '02_genre_popularity')""")
code("""sub_stats = (pop_sg.groupby(['playlist_genre', 'playlist_subgenre'])
             .agg(songs=('track_id', 'count'), avg_popularity=('track_popularity', 'mean'))
             .round(1).reset_index().sort_values('avg_popularity', ascending=False))
print('Top 5 sub-genres'); display(sub_stats.head(5))
print('Bottom 5 sub-genres'); display(sub_stats.tail(5))""")
code("""fig, ax = plt.subplots(figsize=(8, 6.5))
s = sub_stats.sort_values('avg_popularity')
ax.barh(s.playlist_subgenre, s.avg_popularity, color=[GENRE_COL[x] for x in s.playlist_genre], height=0.65)
ax.set(title='Average popularity by sub-genre (coloured by genre)', xlabel='Average popularity')
ax.grid(axis='y', visible=False)
handles = [plt.Rectangle((0, 0), 1, 1, color=GENRE_COL[x]) for x in GENRES]
ax.legend(handles, GENRES, title='Genre', loc='lower right', frameon=False)
save(fig, '03_subgenre_popularity')""")
code("""artist_stats = (songs.groupby('track_artist')
                .agg(songs=('track_id', 'count'), avg_popularity=('track_popularity', 'mean'),
                     main_genre=('playlist_genre', lambda s: s.mode().iat[0]))
                .round(1))
most_frequent = artist_stats.sort_values(['songs', 'avg_popularity'], ascending=False).head(10)
print('Artists that appear most often (unique songs)'); display(most_frequent)
top_pop_artists = artist_stats[artist_stats.songs >= 10].sort_values('avg_popularity', ascending=False).head(10)
print('Most popular artists (at least 10 songs in the data)'); display(top_pop_artists)""")
code("""fig, axes = plt.subplots(1, 2, figsize=(12, 4.6))
a = most_frequent.sort_values('songs')
axes[0].barh(a.index, a.songs, color=[GENRE_COL[x] for x in a.main_genre], height=0.6)
axes[0].set(title='Artists with the most songs', xlabel='Number of unique songs')
b = top_pop_artists.sort_values('avg_popularity')
axes[1].barh(b.index, b.avg_popularity, color=[GENRE_COL[x] for x in b.main_genre], height=0.6)
axes[1].set(title='Highest average popularity (≥10 songs)', xlabel='Average popularity')
for ax in axes: ax.grid(axis='y', visible=False)
handles = [plt.Rectangle((0, 0), 1, 1, color=GENRE_COL[x]) for x in GENRES]
fig.legend(handles, GENRES, title='Main genre', loc='lower center', ncol=6, frameon=False, bbox_to_anchor=(0.5, -0.06))
save(fig, '04_artists')""")

md("""## 6. RQ2 – Which audio features are related to popularity?
We use the 25,7xx unique songs with popularity > 0 and compute Pearson (linear) and Spearman (rank) correlations.""")
code("""corr = pd.DataFrame({
    'pearson_r': pop[FEATURES].corrwith(pop.track_popularity),
    'spearman_rho': pop[FEATURES].corrwith(pop.track_popularity, method='spearman'),
}).round(3).sort_values('pearson_r')
corr""")
code("""fig, ax = plt.subplots(figsize=(8, 4.2))
c = corr.sort_values('pearson_r')
colors = ['#ec4647' if v < 0 else BLUE for v in c.pearson_r]
ax.barh(c.index, c.pearson_r, color=colors, height=0.6)
ax.axvline(0, color='#666', lw=0.8)
for i, v in enumerate(c.pearson_r):
    ax.text(v + (0.004 if v >= 0 else -0.004), i, f'{v:+.2f}', va='center', ha='left' if v >= 0 else 'right', color='#333', fontsize=9)
ax.set(title='Correlation of each audio feature with popularity (Pearson r)', xlabel='r  (negative = red, positive = blue)', xlim=(-0.2, 0.12))
ax.grid(axis='y', visible=False)
save(fig, '05_feature_popularity_correlation')""")
code("""cm = pop[['track_popularity'] + FEATURES].corr().round(2)
fig, ax = plt.subplots(figsize=(9, 7.2))
sns.heatmap(cm, annot=True, fmt='.2f', cmap=sns.diverging_palette(250, 12, s=80, l=55, as_cmap=True), center=0,
            vmin=-1, vmax=1, linewidths=0.6, linecolor='white', annot_kws={'size': 8}, cbar_kws={'shrink': 0.7}, ax=ax)
ax.set_title('Correlation matrix: popularity and audio features')
save(fig, '06_correlation_matrix')""")
code("""# Feature profile of popularity groups (songs with popularity > 0)
grp = pop.groupby('popularity_group', observed=True)[FEATURES].mean().round(3)
grp['songs'] = pop.groupby('popularity_group', observed=True).size()
grp""")
code("""# How much of popularity can audio features explain together? (multiple linear regression, OLS)
X = pop[FEATURES].copy(); X = (X - X.mean()) / X.std()
X.insert(0, 'const', 1.0)
y = pop.track_popularity.values
beta, *_ = np.linalg.lstsq(X.values, y, rcond=None)
r2 = 1 - ((y - X.values @ beta) ** 2).sum() / ((y - y.mean()) ** 2).sum()
coef = pd.Series(beta[1:], index=FEATURES).round(2).sort_values()
print(f'R² of audio features alone: {r2:.3f}')
coef.rename('standardised coefficient (popularity points per 1 SD)')""")
code("""# Adding genre as a variable
Xg = pd.concat([X, pd.get_dummies(pop.playlist_genre, drop_first=True, dtype=float)], axis=1)
bg, *_ = np.linalg.lstsq(Xg.values, y, rcond=None)
r2g = 1 - ((y - Xg.values @ bg) ** 2).sum() / ((y - y.mean()) ** 2).sum()
print(f'R² with audio features + genre: {r2g:.3f}')""")
code("""fig, axes = plt.subplots(1, 3, figsize=(12, 3.6), sharey=True)
for ax, f in zip(axes, ['energy', 'acousticness', 'danceability']):
    bins = pd.qcut(pop[f], 10, duplicates='drop')
    m = pop.groupby(bins, observed=True).agg(x=(f, 'mean'), y=('track_popularity', 'mean'))
    ax.plot(m.x, m.y, marker='o', color=BLUE, lw=2, ms=6)
    ax.set(title=f'Popularity by {f} (deciles)', xlabel=f)
axes[0].set_ylabel('Average popularity')
save(fig, '07_feature_deciles')""")

md("## 7. RQ3 – Audio profiles of the six genres")
code("""PROFILE = ['danceability', 'energy', 'valence', 'acousticness', 'speechiness', 'instrumentalness', 'liveness']
genre_profile = song_genre.groupby('playlist_genre')[PROFILE + ['tempo', 'loudness', 'duration_min']].mean().round(3)
genre_profile""")
code("""fig, ax = plt.subplots(figsize=(9, 3.8))
sns.heatmap(genre_profile[PROFILE], annot=True, fmt='.2f', cmap=sns.light_palette(BLUE, as_cmap=True), vmin=0, vmax=0.8,
            linewidths=0.6, linecolor='white', cbar_kws={'label': 'mean (0–1)'}, ax=ax)
ax.set(title='Average audio profile by genre', xlabel='', ylabel='')
save(fig, '08_genre_profile_heatmap')""")
code("""fig, axes = plt.subplots(2, 3, figsize=(12, 6.4))
for ax, f in zip(axes.flat, ['danceability', 'energy', 'valence', 'acousticness', 'speechiness', 'tempo']):
    sns.boxplot(data=song_genre, x='playlist_genre', y=f, order=GENRES, palette=GENRE_COL, hue='playlist_genre',
                legend=False, fliersize=1, linewidth=0.8, width=0.6, ax=ax)
    ax.set(title=f, xlabel='', ylabel='')
save(fig, '09_genre_boxplots')""")
code("""# Radar chart of the genre profiles (min-max scaled across genres so differences are visible)
scaled = (genre_profile[PROFILE] - genre_profile[PROFILE].min()) / (genre_profile[PROFILE].max() - genre_profile[PROFILE].min())
ang = np.linspace(0, 2 * np.pi, len(PROFILE), endpoint=False).tolist(); ang += ang[:1]
fig, axes = plt.subplots(2, 3, figsize=(12, 7.5), subplot_kw=dict(polar=True))
for ax, gname in zip(axes.flat, GENRES):
    v = scaled.loc[gname].tolist(); v += v[:1]
    ax.plot(ang, v, color=GENRE_COL[gname], lw=2); ax.fill(ang, v, color=GENRE_COL[gname], alpha=0.25)
    ax.set_xticks(ang[:-1]); ax.set_xticklabels(PROFILE, fontsize=8); ax.set_yticklabels([]); ax.set_ylim(0, 1)
    ax.set_title(gname.upper(), pad=14)
fig.suptitle('Genre audio fingerprints (scaled 0 = lowest genre, 1 = highest genre)', fontweight='bold')
save(fig, '10_genre_radar')""")

md("""## 8. RQ4 – How have songs changed over time?
Unique songs by release decade. The 1950s (only 3 songs) are merged into the 1960s, and the last point is the songs released in January 2020 (the data snapshot), so it is a partial year.""")
code("""songs['decade_plot'] = songs.decade.clip(lower=1960)
trend = songs.groupby('decade_plot').agg(songs=('track_id', 'count'), duration_min=('duration_min', 'mean'),
        loudness=('loudness', 'mean'), danceability=('danceability', 'mean'), energy=('energy', 'mean'),
        acousticness=('acousticness', 'mean'), valence=('valence', 'mean'),
        popularity=('track_popularity', 'mean')).round(3)
trend.index = [f'{d}s' if d < 2020 else '2020 (Jan)' for d in trend.index]
trend""")
code("""yearly = songs[songs.release_year >= 1970].groupby('release_year').agg(n=('track_id', 'count'), duration=('duration_min', 'mean'))
print('Average duration (min): 2010 vs 2019 →', yearly.loc[2010, 'duration'].round(2), 'vs', yearly.loc[2019, 'duration'].round(2))
print('Songs released per decade:'); songs.decade_label.value_counts().sort_index()""")
code("""fig, axes = plt.subplots(2, 3, figsize=(12, 6.4))
specs = [('duration_min', 'Average duration (minutes)'), ('loudness', 'Average loudness (dB)'),
         ('danceability', 'Danceability'), ('energy', 'Energy'), ('acousticness', 'Acousticness'), ('valence', 'Valence (positivity)')]
for ax, (f, t) in zip(axes.flat, specs):
    ax.plot(trend.index, trend[f], marker='o', color=BLUE, lw=2, ms=6)
    ax.set_title(t); ax.tick_params(axis='x', labelsize=8)
fig.suptitle('How songs changed by release decade (unique songs; 1950s merged into 1960s)', fontweight='bold')
save(fig, '11_decade_trends')""")
code("""fig, ax = plt.subplots(figsize=(9, 3.8))
ax.bar(trend.index, trend.songs, color=BLUE, width=0.6)
for i, v in enumerate(trend.songs): ax.text(i, v + 200, f'{v:,}', ha='center', color='#333', fontsize=9)
ax.set(title='Number of songs by release decade', ylabel='Songs'); ax.grid(axis='x', visible=False)
save(fig, '12_songs_by_decade')""")
code("""# Genre mix by decade (share of song x genre rows)
mix = pd.crosstab(song_genre.decade.clip(lower=1960), song_genre.playlist_genre, normalize='index')[GENRES] * 100
mix.index = [f'{d}s' if d < 2020 else '2020 (Jan)' for d in mix.index]
fig, ax = plt.subplots(figsize=(9, 4))
bottom = np.zeros(len(mix))
for gname in GENRES:
    ax.bar(mix.index, mix[gname], bottom=bottom, color=GENRE_COL[gname], width=0.65, label=gname, edgecolor='white', linewidth=1)
    bottom += mix[gname].values
ax.set(title='Genre mix of songs by release decade', ylabel='% of songs'); ax.grid(axis='x', visible=False)
ax.legend(ncol=6, loc='upper center', bbox_to_anchor=(0.5, -0.1), frameon=False)
save(fig, '13_genre_mix_by_decade')
mix.round(1)""")

md("## 9. Export clean tables (used by the dashboard and Power BI)")
code("""cols = ['track_id', 'track_name', 'track_artist', 'track_popularity', 'popularity_group', 'zero_popularity',
        'track_album_name', 'release_year', 'decade_label', 'playlist_genre', 'playlist_subgenre'] + \\
       ['danceability', 'energy', 'key', 'loudness', 'mode_label', 'speechiness', 'acousticness', 'instrumentalness',
        'liveness', 'valence', 'tempo', 'duration_min']
songs[cols].to_csv(OUT / 'songs_clean.csv', index=False)
song_genre[['track_id', 'playlist_genre', 'playlist_subgenre', 'playlist_name']].to_csv(OUT / 'song_genre.csv', index=False)
artist_stats.reset_index().to_csv(OUT / 'artists.csv', index=False)
genre_stats.join(genre_profile).reset_index().to_csv(OUT / 'genres.csv', index=False)
sub_stats.to_csv(OUT / 'subgenres.csv', index=False)
trend.reset_index(names='decade').to_csv(OUT / 'decade_trends.csv', index=False)
corr.reset_index(names='feature').to_csv(OUT / 'feature_correlations.csv', index=False)
sorted(p.name for p in OUT.iterdir())""")

md("""## 10. Key findings
The numbers below are printed from the analysis above.""")
code("""print(f"Cleaned data: {len(songs):,} unique songs, {songs.track_artist.nunique():,} artists, {len(song_genre):,} song-genre pairs.")
print(f"Most popular genre: {genre_stats.index[0]} ({genre_stats.avg_popularity.iat[0]}), least popular: {genre_stats.index[-1]} ({genre_stats.avg_popularity.iat[-1]}).")
print(f"Most popular sub-genre: {sub_stats.playlist_subgenre.iat[0]} ({sub_stats.avg_popularity.iat[0]}); least: {sub_stats.playlist_subgenre.iat[-1]} ({sub_stats.avg_popularity.iat[-1]}).")
print(f"Artist with most songs: {most_frequent.index[0]} ({most_frequent.songs.iat[0]} songs).")
print(f"Strongest negative correlate: {corr.pearson_r.idxmin()} (r = {corr.pearson_r.min():+.2f}); strongest positive: {corr.pearson_r.idxmax()} (r = {corr.pearson_r.max():+.2f}).")
print(f"Audio features explain R² = {r2:.3f} of popularity; adding genre raises it to {r2g:.3f}.")
print(f"Average duration peaked at {trend.duration_min.max():.2f} min ({trend.duration_min.idxmax()}) and fell to {trend.loc['2010s','duration_min']:.2f} min in the 2010s and {trend.duration_min.iat[-1]:.2f} min in {trend.index[-1]}.")
print(f"1960s → 2010s: loudness {trend.loudness.iat[0]:.1f} → {trend.loc['2010s','loudness']:.1f} dB, danceability {trend.danceability.iat[0]:.2f} → {trend.loc['2010s','danceability']:.2f}, acousticness {trend.acousticness.iat[0]:.2f} → {trend.loc['2010s','acousticness']:.2f}, valence {trend.valence.iat[0]:.2f} → {trend.loc['2010s','valence']:.2f}.")""")

md("""## 11. Limitations
* The data is a **snapshot from January 2020**; popularity changes daily.
* Songs were sampled from **genre playlists**, not at random from Spotify, so results describe this sample, not the whole catalogue.
* Spotify's popularity score depends mostly on **recent plays**, so older songs are disadvantaged.
* Correlation does not imply causation; the low R² shows that popularity depends mostly on factors outside the audio features (artist fame, marketing, playlists, release timing).""")

nb['cells'] = C
nb['metadata']['kernelspec'] = {'name': 'python3', 'display_name': 'Python 3', 'language': 'python'}
NotebookClient(nb, timeout=600, kernel_name='python3', resources={'metadata': {'path': '.'}}).execute()
nbf.write(nb, 'spotify_analysis.ipynb')
print('done')
