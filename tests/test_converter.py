import os
import unittest
from pathlib import Path

from src.podcast_rss_md.podcast_rss_md import (
    InvalidOutputDirectoryException,
    InvalidRSSFeedException,
    InvalidTagPathException,
    InvalidTemplatePathException,
    PodcastRSSMDConverter,
)

TEMPLATE_FILE = Path("templates/hugo_post_template.jinja")
RSS_FEED_FILE = Path("tests/rss_test.xml").absolute().as_uri()
OUTPUT_DIR_VALUE = Path("tests/test_output")
TAG_FILE_VALUE = Path("tests/tag_file.txt")


class TestConverter(unittest.TestCase):
    def test_get_template(self):
        prc = PodcastRSSMDConverter(RSS_FEED_FILE, TEMPLATE_FILE, OUTPUT_DIR_VALUE, tag_file=None)
        self.assertTrue(prc.get_template().is_up_to_date)

    def test_create_file_name(self):
        test_file_name = "*filename|is&just$another!one"
        test_post = {}
        test_post["title"] = test_file_name
        prc = PodcastRSSMDConverter(RSS_FEED_FILE, TEMPLATE_FILE, OUTPUT_DIR_VALUE, tag_file=None)
        file_name_result = prc.create_file_name(test_post)
        self.assertEqual("filenameisjustanotherone.md", file_name_result)

    def test_process_success(self):
        prc = PodcastRSSMDConverter(RSS_FEED_FILE, TEMPLATE_FILE, OUTPUT_DIR_VALUE, None)
        posts = prc.get_posts_details()
        prc.process_posts(posts)
        # todo check outputdir for expected outputs

    def test_template_fail(self):
        template_file = "./me"
        rss_feed_file = RSS_FEED_FILE
        output_dir_value = OUTPUT_DIR_VALUE
        with self.assertRaises(InvalidTemplatePathException):
            prc = PodcastRSSMDConverter(rss_feed_file, template_file, output_dir_value, None)

    def test_RSS_fail(self):
        rss_feed_file = "me"
        with self.assertRaises(InvalidRSSFeedException):
            prc = PodcastRSSMDConverter(rss_feed_file, TEMPLATE_FILE, OUTPUT_DIR_VALUE, None)

    def test_output_dir_fail(self):
        output_dir_value = "some output value"
        with self.assertRaises(InvalidOutputDirectoryException):
            prc = PodcastRSSMDConverter(RSS_FEED_FILE, TEMPLATE_FILE, output_dir_value,None)

    def test_tag_file_fail(self):
        tag_file_value = "blah"
        with self.assertRaises(InvalidTagPathException):
            prc = PodcastRSSMDConverter(
                RSS_FEED_FILE, TEMPLATE_FILE, OUTPUT_DIR_VALUE, tag_file=Path("some")
            )

    def test_process_success_with_tags(self):
        prc = PodcastRSSMDConverter(
            RSS_FEED_FILE, TEMPLATE_FILE, OUTPUT_DIR_VALUE, tag_file=TAG_FILE_VALUE
        )
        posts = prc.get_posts_details()
        prc.process_posts(posts)
        # todo check outputdir for expected outputs
        tags = ["An Ancient Trap"]
        # get files from output_dir
        dir = os.listdir(OUTPUT_DIR_VALUE)
        for f in dir:
            file_path = Path(OUTPUT_DIR_VALUE,f)
            with open(file_path) as post:
                lines = post.readlines()
                assert(tags[0] in lines[4])
                return
