import argparse
import re
import sys
import unicodedata
from pathlib import Path
from urllib.parse import urlparse

import feedparser
from jinja2 import Template
from markdownify import markdownify as md

RSS_ENTRY_FIELDS = [
    "title",
    "link",
    "time_published",
    "author",
    "description",
    "enclosure",  # podcast specific field
]


def get_template(template_path) -> Template:
    with open(template_path) as file_:
        return Template(file_.read())


def create_file_name(post):
    # need to create a file name from the title.
    # meaning it needs to be escaped.
    """
    Convert to ASCII if 'allow_unicode' is False. Convert spaces or repeated
    dashes to single dashes. Remove characters that aren't alphanumerics,
    underscores, or hyphens. Convert to lowercase. Also strip leading and
    trailing whitespace, dashes, and underscores.
    The following code borrowed from django/utils/text.py
    """
    value = post["title"]
    value = (
        unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode("ascii")
    )
    value = re.sub(r"[^\w\s-]", "", value.lower())
    return re.sub(r"[-\s]+", "-", value).strip("-_")


def process_posts(template, posts, output_dir):
    for post in posts:
        outputText = template.render(item=post)
        file_name = create_file_name(post)
        with open(f"{output_dir}/{file_name}", "w") as f:
            f.writelines(outputText)


def get_posts_details(rssFeedURL=None):
    """
    Take link of rss feed as argument
    """
    if rssFeedURL is not None:
        # parsing blog feed
        rss_feed_posts = feedparser.parse(rssFeedURL)

        post_list = []

        # iterating over individual posts
        for entry in rss_feed_posts.entries:
            temp = {}

            # if any post doesn't have information then throw error.
            try:
                for field in RSS_ENTRY_FIELDS:
                    temp[field] = getattr(entry, field, "")
                    if field == "description":
                        temp[field] = md(temp[field])  # markdownify the description
                    if field == "enclosure":
                        temp[field] = entry.links[1]

            except (ValueError, TypeError) as e:
                print("Error", e)
            post_list.append(temp)

        return post_list
    else:
        raise ValueError("Can't parse an empty URL. Please provide a valid URL.")


def process(args):
    # convert template to path
    output_path = Path(args.output_dir)
    if not output_path.exists or not output_path.is_dir:
        print(
            "Output path must exist and be a directory. Create directory and try again."
        )
        sys.exit(0)

    # check feed url
    try:
        urlparse(args.feed)
    except AttributeError:
        print("Feed url is not valid. Check argument and try again.")
        sys.exit(0)

    # validate template exists
    template_path = Path(args.template)
    if not template_path.exists or not template_path.is_file:
        print("Template file must exist")
        sys.exit(0)
    print(f"Creating markdown files from:\t {args.feed}")
    print(f"Using jinja2 template:\t {args.template}")
    print(f"Saving markdown files to:\t {args.output_dir}")

    posts = get_posts_details(args.feed)
    print("Processing {len(posts)} posts")
    process_posts(get_template(template_path), posts=posts, output_dir=output_path)

    print("...finished.")


if __name__ == "__main__":
    # take rss feed url
    # take template arg
    # take output dir arg (optional)

    parser = argparse.ArgumentParser(
        prog="Podcast RSS MD Converter",
        description="Parses an RSS feed into markdown files",
    )
    parser.add_argument("feed")
    parser.add_argument("template")
    parser.add_argument("output_dir")
    args = parser.parse_args()
    process(args)
