import unittest
from pathlib import Path

from src.podcast_rss_md.podcast_rss_md import (
    InvalidOutputDirectoryException,
    InvalidRSSFeedException,
    InvalidTemplatePathException,
    PodcastRSSMDConverter,
)

TEMPLATE_FILE = "templates/hugo_post_template.jinja"
RSS_FEED_FILE = Path("tests/rss_test.xml").absolute().as_uri()
OUTPUT_DIR_VALUE = "tests/test_output"


class TestConverter(unittest.TestCase):
    def test_get_template(self):
        prc = PodcastRSSMDConverter(RSS_FEED_FILE, TEMPLATE_FILE, OUTPUT_DIR_VALUE)
        self.assertTrue(prc.get_template().is_up_to_date)

    def test_create_file_name(self):
        test_file_name = "*filename|is&just$another!one"
        test_post = {}
        test_post["title"] = test_file_name
        prc = PodcastRSSMDConverter(RSS_FEED_FILE, TEMPLATE_FILE, OUTPUT_DIR_VALUE)
        file_name_result = prc.create_file_name(test_post)
        self.assertEqual("filenameisjustanotherone.md", file_name_result)

    def test_process_success(self):
        prc = PodcastRSSMDConverter(RSS_FEED_FILE, TEMPLATE_FILE, OUTPUT_DIR_VALUE)
        posts = prc.get_posts_details()
        prc.process_posts(posts)
        # todo check outputdir for expected outputs

    def test_template_fail(self):
        template_file = "./me"
        rss_feed_file = RSS_FEED_FILE
        output_dir_value = OUTPUT_DIR_VALUE
        with self.assertRaises(InvalidTemplatePathException):
            prc = PodcastRSSMDConverter(rss_feed_file, template_file, output_dir_value)

    def test_RSS_fail(self):
        rss_feed_file = "me or something"
        with self.assertRaises(InvalidRSSFeedException):
            prc = PodcastRSSMDConverter(rss_feed_file, TEMPLATE_FILE, OUTPUT_DIR_VALUE)

    def test_output_dir_fail(self):
        output_dir_value = "some output value"
        with self.assertRaises(InvalidOutputDirectoryException):
            prc = PodcastRSSMDConverter(RSS_FEED_FILE, TEMPLATE_FILE, output_dir_value)
