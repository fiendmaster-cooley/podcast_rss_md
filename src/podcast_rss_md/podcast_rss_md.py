"""
Copyright (c) 2026 Paul E Cooley

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""

import re
import unicodedata
from pathlib import Path
from typing import Annotated
from urllib.parse import urlparse

import feedparser
from jinja2 import Template
from markdownify import markdownify as md
from typer import Argument

RSS_ENTRY_FIELDS = [
    "title",
    "link",
    "published",
    "author",
    "summary",
    "enclosure",  # podcast specific field
]


class BadInitArgumentException(Exception):
    def __init__(self, *args):
        super().__init__(*args)


class InvalidRSSFeedException(BadInitArgumentException):
    pass


class InvalidTemplatePathException(BadInitArgumentException):
    pass


class InvalidOutputDirectoryException(BadInitArgumentException):
    pass


class InvalidTagPathException(BadInitArgumentException):
    pass


class PodcastRSSMDConverter:
    def __init__(
        self,
        rss_feed: str,
        jinja_template_file: Path,
        output_dir: Path,
        tag_file: Path | None,
    ):
        self.rss_feed = rss_feed
        self.jinja_template_file = jinja_template_file
        self.output_dir = output_dir

        url = urlparse(self.rss_feed)
        result = all([url.scheme, url.path])
        if not result:
            raise InvalidRSSFeedException(
                "Feed url is not valid. Check argument and try again."
            )

        template_path = Path(self.jinja_template_file)
        if not template_path.exists() or not template_path.is_file():
            raise InvalidTemplatePathException("Template file must exist.")

        output_path = Path(self.output_dir)
        if not output_path.exists() or not output_path.is_dir():
            raise InvalidOutputDirectoryException(
                "Output path must exist and be a directory. Create directory and try again."
            )

        self.template = self.get_template()
        self.tag_list = []

        if tag_file:
            if tag_file.exists():
                with open(tag_file) as file_:
                    self.tag_list = file_.readlines()
            else:
                raise InvalidTagPathException(
                    "Tag file must exist and be a valid file. Check path and try again."
                )

    def get_template(self) -> Template:
        with open(self.jinja_template_file) as file_:
            return Template(file_.read())

    def create_file_name(self, post):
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
            unicodedata.normalize("NFKD", value)
            .encode("ascii", "ignore")
            .decode("ascii")
        )
        value = re.sub(r"[^\w\s-]", "", value.lower())
        value = re.sub(r"[-\s]+", "-", value).strip("-_")
        value = f"{value}.md"
        return value

    def process_posts(self, posts):
        for post in posts:
            outputText = self.template.render(item=post)
            file_name = self.create_file_name(post)
            with open(f"{self.output_dir}/{file_name}", "w") as f:
                f.writelines(outputText)

    def get_posts_details(self):
        """
        Take link of rss feed as argument
        """
        if self.rss_feed is not None:
            # parsing blog feed
            rss_feed_posts = feedparser.parse(self.rss_feed)

            post_list = []

            # iterating over individual posts
            for entry in rss_feed_posts.entries:
                temp = {}

                # if any post doesn't have information then throw error.
                try:
                    for field in RSS_ENTRY_FIELDS:
                        temp[field] = getattr(entry, field, "")
                        if field == "summary":
                            temp[field] = md(temp[field])  # markdownify the description
                        elif field == "enclosure" and len(entry.enclosures) > 0:
                            temp[field] = entry.enclosures[0].href
                    temp["tags"] = []
                    for t in self.tag_list:
                        t = t.strip("\n")
                        if temp["title"].find(t) != -1:
                            temp["tags"].append(t)

                except (ValueError, TypeError) as e:
                    print("Error", e)
                post_list.append(temp)

            return post_list
        else:
            raise ValueError("Can't parse an empty URL. Please provide a valid URL.")


def main(
    rss_feed: Annotated[
        str,
        Argument(
            help="The RSS Feed with 'enclosure' elements to parse.",
        ),
    ],
    jinja_template_file: Annotated[
        Path,
        Argument(
            help="Jinja2 template to use for generating markdown.",
            file_okay=True,
            dir_okay=False,
            exists=True,
        ),
    ],
    output_dir: Annotated[
        Path,
        Argument(
            help="Existing directory to store generated markdown files.",
            file_okay=False,
            dir_okay=True,
            exists=True,
        ),
    ],
    tag_file: Annotated[
        Path | None,
        Argument(
            help="Existing file contaning list of tags",
            file_okay=True,
            dir_okay=False,
            exists=True,
        ),
    ] = None,
):

    try:
        prc = PodcastRSSMDConverter(rss_feed, jinja_template_file, output_dir, tag_file)
        print(f"Creating markdown files from:\t {rss_feed}")
        print(f"Using jinja2 template:\t {jinja_template_file}")
        print(f"Saving markdown files to:\t {output_dir}")
        posts = prc.get_posts_details()
        print(f"Processing {len(posts)} posts")
        prc.process_posts(posts=posts)
        print("...finished.")
    except BadInitArgumentException as e:
        print("Couldn't start run\n".join(e.args))
