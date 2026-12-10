# How does worldwide box office vary by movie source material?

from pathlib import Path

import pandas as pd


def main():
    # Look for both data files in the same folder as this script.
    folder = Path(__file__).resolve().parent

    # Read the Excel sheet and the CSV into two pandas tables (Lecture 7, slide 49).
    sources = pd.read_excel(folder / "movie_source.csv.xlsx")
    box_office = pd.read_csv(folder / "tmdb_top_1000_movies.csv")

    # Pick the columns we need from each table (Lecture 7, slide 23).
    sources = sources[["movie_id", "source_material"]]
    box_office = box_office[["movie_id", "tmdb_worldwide_revenue"]]

    # A left merge keeps every movie on our list, even if its revenue is missing.
    # The ID matches the same movie in both files. Each ID should appear only once.
    movies = pd.merge(sources, box_office, on="movie_id", how="left", validate="one_to_one")
    movies["source_material"] = movies["source_material"].fillna("Unclassified")

    # Keep positive dollar amounts for the median. Movies with missing or zero
    # revenue stay in the table so we can still count them.
    revenue = movies["tmdb_worldwide_revenue"]
    movies["reported_revenue"] = revenue.where(revenue > 0)

    # Group movies with the same source, like Book or Comic (Lecture 7, slides 45–46).
    groups = movies.groupby("source_material")
    summary = pd.DataFrame()
    # size() counts all movies. count() skips the blanks in the revenue column.
    summary["movie_count"] = groups.size()
    summary["movies_with_revenue"] = groups["reported_revenue"].count()

    # The median is the middle gross after sorting. For an even count, it averages
    # the two middle grosses (Lecture 7 Ext, slide 26).
    summary["median_worldwide_revenue_usd"] = groups["reported_revenue"].median()

    # Put the largest groups first. The category names are saved with the numbers.
    summary = summary.sort_values("movie_count", ascending=False, kind="stable")
    output = folder / "source_material_summary.csv"
    summary.to_csv(output)
    print(summary.to_string(float_format="${:,.2f}".format))
    print(f"\nSaved results for {len(movies)} movies to {output.name}.")


if __name__ == "__main__":
    main()
