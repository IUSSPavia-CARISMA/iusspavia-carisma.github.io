# Editing CARISMA

Start in [content](content). Click a file to edit the text. Keep its filename so existing links continue to work. Use the [templates](templates) for new entries.

| I want to change | Open |
| --- | --- |
| Homepage text and slideshow | [homepage.md](content/homepage.md) |
| A profile, portrait, country or ORCID | [people](content/people) |
| A seminar or announcement | [news](content/news) |
| A course card and syllabus | [education](content/education) |
| A project or research area | [research](content/research) or [research.md](content/research.md) |
| An outreach event | [outreach](content/outreach) |
| History, location or contact details | [about.md](content/about.md), [location.md](content/location.md), [contact.md](content/contact.md) |
| Resource links | [resources.md](content/resources.md) |
| Publication page title | [publications.md](content/publications.md) |

## Add someone

1. Copy [person.md](templates/person.md) into [content/people](content/people) and rename it with the person's name, such as jane-smith.md.
2. Fill in the fields above the second line of three dashes. A biography is optional. Leave the space below the header blank to show only the profile details. Add text there to display the Biography section. Leave unknown fields blank.
3. For an optional portrait, upload the picture to [images/people](images/people) and enter just its filename, including the extension.

That profile supplies the directory, member count, country map and publication search. Use the same country spelling as existing profiles. A country without a stored map position still appears in the totals and list. To move someone to former members, add **former: true** in the header. The previous former members are listed in [people.md](content/people.md).

## Add an announcement, course, project or event

Copy the matching [template](templates) into the corresponding folder under content. Use a short lowercase filename with hyphens and the .md extension. For news use a date prefix such as 2027-03-15-climate-seminar.md. Change **published: false** to **published: true** when ready. Future dates appear immediately. For courses use a full English month with year, such as March 2027. Course cards are grouped automatically. Leave the space below the header empty for a card only. Add a description there to display a View syllabus link.

To edit on GitHub, open the relevant folder and use **Add file → Create new file**. Paste the template, fill in the details, then use **Preview** to check the text. Use **Commit changes** to save to a branch for review. Merging into main publishes the site.

## Email icons

Use the email field in a profile, contact in a course, or contact_email and contact_name in an announcement. Leave an address blank to omit the envelope. Avoid typing addresses in the body text if you want to show only the icon. Anyone can still read the address from the link or the public source files.

## Markdown basics

    ## What to bring

    Please arrive **ten minutes early**.

    - Notebook
    - [Programme](/assets/pdf/programme.pdf)

Put PDFs in [content/pdf](content/pdf). The public path starts with /assets/pdf/. Put slideshow photos in [images/slider](images/slider). Quote header values containing a colon followed by a space.

## Publications

Enter the member's confirmed ORCID once. The site checks Crossref every Monday and on publication. It shows the current calendar year and the previous two. The homepage shows three recent results and member profiles show up to five. Matching requires the publisher to supply the author's ORCID. Names alone are never used. The existing twelve unmatched articles remain until they age out.

[Build and maintenance notes](website-system/README.md)
