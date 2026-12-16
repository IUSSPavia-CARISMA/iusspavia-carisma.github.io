# Maintaining the site

Editors only need the [main guide](../README.md). GitHub Actions builds on main, on demand and on Mondays at 05:23 UTC.

## Local preview

From the repository root with Python 3.10+ and Ruby 3.2 with Bundler installed, run

    python -m pip install PyYAML==6.0.3
    bundle install
    python website-system/build.py
    python -m http.server 4000 --directory _site

Open http://localhost:4000/ and rebuild after edits. Use python website-system/build.py --refresh for a live Crossref update. The offline preview uses the included snapshot. The workflow refreshes it within the temporary build only. A failed refresh stops deployment and leaves the previous public site up.

## File locations

- build.py prepares a temporary Jekyll source, restoring the public URLs for images, PDFs and collections. Run this wrapper for builds.
- site contains the Jekyll configuration, layouts, navigation, CSS, browser scripts and interactive outreach game. Map coordinates are in site/_layouts/about.html. Only aggregate country counts are embedded in the map.
- sync_publications.py queries Crossref and merges original_articles.json by DOI. The snapshot for local use is site/_data/member_articles.json.
- Set head to true on one active profile to identify the centre head. The existing former member list lives in content/people.md. For new departures use former on the individual profile.
- The course order field is optional. It only sorts cards within the same month. Each bullet in an outreach file creates one card.

The build excludes the old CSV, import scripts and Excel file. The original download retains those files. When migrating an existing checkout, apply the full patch so obsolete files are removed from the working tree too.
