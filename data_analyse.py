import time
import requests
import pandas as pd
import matplotlib.pyplot as plt
neutral_queries = ["the", "love", "you", "me", "my", "in", "on", "to", "a", "it"]
raw_tracks = []

url = "https://itunes." + "apple.com" + "/search"

for word in neutral_queries:
    params = {
        "term": word,
        "media": "music",
        "entity": "song",
        "limit": 200,
        "country": "DE"
    }
    response = requests.get(url, params=params, timeout=10)
    if response.status_code == 200:
        raw_tracks.extend(response.json().get("results", []))
    time.sleep(0.2)

df_raw = pd.DataFrame(raw_tracks)
df_raw.to_csv("itunes_top_tracks.csv", index=False)

print(f"Всего загружено записей: {len(df_raw)}")
df = df_raw[['trackId', 'artistName', 'trackName', 'primaryGenreName', 'trackTimeMillis', 'releaseDate']].copy()

df.drop_duplicates(subset=['trackId'], inplace=True)
df.dropna(inplace=True)

df['duration_min'] = df['trackTimeMillis'] / 60000
df['release_year'] = pd.to_datetime(df['releaseDate'], errors='coerce').dt.year
df.dropna(subset=['release_year'], inplace=True)
df['release_year'] = df['release_year'].astype(int)

df = df[(df['duration_min'] >= 1.0) & (df['duration_min'] <= 10.0)]

print(f"Уникальных песен после очистки: {len(df)}\n")

genre_counts = df['primaryGenreName'].value_counts()
top_genre = genre_counts.index[0]
top_genre_count = genre_counts.iloc[0]
top_genre_share = (top_genre_count / len(df)) * 100

print(f"🏆 САМЫЙ ПОПУЛЯРНЫЙ ЖАНР: {top_genre} ({top_genre_count} треков, {top_genre_share:.1f}% от всей выборки)")

print("\nТоп-5 жанров:")
print(genre_counts.head(5))
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 5))

top_10 = genre_counts.head(10)
colors = ['crimson' if genre == top_genre else 'steelblue' for genre in top_10.index]

ax1.bar(top_10.index, top_10.values, color=colors, edgecolor='black')
ax1.set_title(f'Топ-10 жанров в iTunes (Лидер — {top_genre})')
ax1.set_xlabel('Жанр')
ax1.set_ylabel('Количество треков')
ax1.tick_params(axis='x', rotation=45)
ax1.grid(axis='y', linestyle='--', alpha=0.5)

top_genre_df = df[df['primaryGenreName'] == top_genre]
ax2.hist(top_genre_df['duration_min'], bins=20, color='crimson', alpha=0.75, edgecolor='black')
ax2.axvline(top_genre_df['duration_min'].mean(), color='black', linestyle='--', linewidth=1.5,
            label=f"Среднее: {top_genre_df['duration_min'].mean():.2f} мин")
ax2.axvline(top_genre_df['duration_min'].median(), color='yellow', linestyle='-', linewidth=1.5,
            label=f"Медиана: {top_genre_df['duration_min'].median():.2f} мин")
ax2.set_title(f'Распределение длительности треков в жанре {top_genre}')
ax2.set_xlabel('Длительность (минуты)')
ax2.set_ylabel('Количество треков')
ax2.legend()
ax2.grid(axis='y', linestyle='--', alpha=0.5)

plt.tight_layout()
plt.show()

print("\nПРОВЕРКА СТАТИСТИЧЕСКИХ ГИПОТЕЗ ЧЕРЕЗ PANDAS")
mean_val = top_genre_df['duration_min'].mean()
median_val = top_genre_df['duration_min'].median()
skew_val = top_genre_df['duration_min'].skew()

print(f"\n1. Проверка нормальности распределения длительности в жанре {top_genre}:")
print(f"   Среднее: {mean_val:.2f} мин | Медиана: {median_val:.2f} мин | Асимметрия (skew): {skew_val:.2f}")
if abs(skew_val) < 0.5:
    print("   Вывод: Среднее и медиана почти совпадают, асимметрия близка к 0 — распределение близко к нормальному.")
else:
    print("   Вывод: Наблюдается асимметрия (смещение), распределение отличается от нормального.")

recent_df = df[df['release_year'] >= 1990]
corr_val = recent_df['release_year'].corr(recent_df['duration_min'])

print(f"\n2. Проверка корреляции между годом релиза и длительностью песни (с 1990 г.):")
print(f"   Коэффициент корреляции Пирсона: {corr_val:.4f}")
if corr_val < -0.1:
    print("   Вывод: Гипотеза подтвердилась — наблюдается отрицательная корреляция (с годами песни становятся короче).")
else:
    print("   Вывод: Выраженной линейной корреляции в данной выборке не обнаружено.")
