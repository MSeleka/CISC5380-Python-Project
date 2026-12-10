# Which source material earned the most worldwide box office revenue?

from pathlib import Path

import pandas as pd


def main():
    # Look for both data files in the same folder as this script.
    folder = Path(__file__).resolve().parent

    # Read both CSV files into two pandas tables (Lecture 7, slide 49).
    sources = pd.read_csv(folder / "movie_source.csv")
    box_office = pd.read_csv(folder / "tmdb_top_1000_movies.csv")

    # Pick the columns we need from each table (Lecture 7, slide 23).
    sources = sources[["movie_id", "source_material"]]
    box_office = box_office[["movie_id", "tmdb_worldwide_revenue"]]

    # A left merge keeps every movie on our list, even if its revenue is missing.
    # The ID matches the same movie in both files. Each ID should appear only once.
    movies = pd.merge(sources, box_office, on="movie_id", how="left", validate="one_to_one")
    movies["source_material"] = movies["source_material"].fillna("Unclassified")

    # In this dataset, a zero or blank means we don't have a reported gross.
    revenue = movies["tmdb_worldwide_revenue"]
    movies["reported_revenue"] = revenue.where(revenue > 0)

    # size() counts every movie in the category, even if its revenue is missing.
    groups = movies.groupby("source_material")
    summary = groups.size().to_frame(name="movie_count")
    # Add the reported grosses. A category with no reported revenue stays blank.
    summary["total_worldwide_revenue_usd"] = groups["reported_revenue"].sum(min_count=1)

    # Put the highest total first. Keep the dollar amounts numeric in the CSV.
    summary = summary.sort_values("total_worldwide_revenue_usd", ascending=False)
    summary = summary.reset_index()
    output = folder / "source_material_summary.csv"
    summary.to_csv(output, index=False)

    # Add dollar signs and commas for the table in Spyder.
    print(summary.to_string(
        index=False,
        header=["Source material", "Movie count", "Total worldwide revenue (USD)"],
        formatters={"total_worldwide_revenue_usd": "${:,.0f}".format},
        na_rep="No reported revenue",
    ))
    print(f"\nSaved results for {len(movies)} movies to {output.name}.")


if __name__ == "__main__":
    main()
