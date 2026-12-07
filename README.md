# Podcast RSS MD Converter
A simple utility to create Markdown files from an RSS feed, which typically has podcast enclosures for audio.
The converter rips through each entry in an RSS Feed using [FeedParser](https://github.com/kurtmckee/feedparser) and populates an object with the details of that entry. The object is then passed to a [Jinja2](https://jinja.palletsprojects.com/en/stable/) template to create a properly formatted Markdown file. Any HTML in the summary/description fields are then converted from HTML into Markdown compatible code using [Markdownify](https://github.com/matthewwithanm/python-markdownify).

## Installation
### From Source
The converter is easily installed from the source code using [pipx](https://pipx.pypa.io/stable/). The source code contains a sample template designed for using with the [Hugo](https://gohugo.io/documentation/) static site generator. While the utility was originally designed for Hugo, the system can use any Jinja2 template and provide it with the fields for an entry.

### From Pipx
`pipx install podcast_rss_md`

### From Pip
`pip3 install podcast_rss_md`

## Fields
The following fields are populated by the converter:
* `published`: Date/time the RSS entry was originally published
* `title`: The RSS entry's title
* `enclosure`: The URL pointing to the audio file used in the entry.
* `author`: The entry's author field
* `summary`: The summary field typically has HTML tags which are converted into Markdown.

 These are by no means the entire set of fields available via the FeedParser library, but are sufficient for most needs. You are more than welcome to add more fields and logic into the converter.

##  Tag File
`podcast_rss_md` supports the creation of Hugo taxonomies by using the `tags` field.
Tags are assigned based on the title of the RSS post.
For episodes named something like `[title]-[podcast-series][episode number]`, the names in the `tag file` will be used to do an `in` match on the title field.
For instance, if the episode is named `[title]-An Ancient Trap-[episode number]`, the tag file should contain an entry named `An Ancient Trap`. All RSS entries that have `An Ancient Trap` in the title, will automatically be tagged with `An Ancient Trap`.

To use it, create a text file (a sample is located in the `tests` directory), enter your title matching terms, and include the `tag_file` location as the final argument.

## Usage
### Running from source
Download the github repository. With pipx installed, run the following command in the project root:

`pipx run --no-cache --spec . podcast_rss_md [feedURL] [templateFile] [outputdir]`

### Validation
The converter requires all three arguments (*feedURL*, *templateFile*, and *outputdir*).
It expects that the *templateFile* exists and is valid, as well as the *outputdir*.
The *feedURL* should be a URL pointing to a file on the internet, or a `file:///` pointing to a local file.

### Local installation
From the project root directory, run:

`pipx install .`

This will created a command called `podcast_rss_md` which you can then run at the command line.


## Testing and Sample RSS Feed
Rather than pointing to an RSS Feed located online and thus requiring network access, the `tests` directory includes a sample RSS file, `rss_test.xml`, containing two entries with enclosures. The pair of entries are *real* in the sense that they were taken directly from an existing RSS feed.

## Caveats
While [FeedParser](https://feedparser.readthedocs.io/en/latest/reference/) will provide the caller with dozens of entries, the converter makes use of only a small subset. Therefore, it would be preferable to have the converter provide all of the fields for a template, regardless of whether or not it needs them. Perhaps in the future, one will provide a simple text file containing the fields to populate from FeedParser's API.

## Room for improvement
The converter doesn't currently handle Hugo's [taxonomy](https://gohugo.io/content-management/taxonomies/). I didn't want to make the entire utility specific for Hugo, but it's quite simple to add logic into the base converter to populate the taxonomies based on elements in the RSS Entry. In the case of Shadowpublications.com, I used simple parsing rules to populate these tags.

`book_names = [
 "An Ancient Trap",
 "Sacculina",
 "Neptune Scars",
 "Kill Shelter",
 "The Black",
 "The Black: Arrival",
 "The Black: Outbreak",
 "The Black: Evolution",
 "The Black: Oceania"
]`

`...`

`for x in book_names:
    if post.title.find(x) != -1:
        temp["tags"] = [x]
`

Again, these are simple rules, but were sufficient for my needs.

## Why this utility exists
After deciding to abandon WordPress for Hugo, I needed a mechanism to create static pages from every entry in my RSS Feeds.
Rather than attempting to manually create an entry for each RSS entry (my original feeds contain several hundred podcast entries), I wanted something I could use again and again to repopulate my site files.

This utility, in one form or another, was used to create [Shadowpublications.com](https://shadowpublications.com) and [Dead Robots' Society](https://deadrobotssociety.com). Each markdown file was then processed in batch by Hugo during site creation.
