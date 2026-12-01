import unittest
from pathlib import Path

import podcast_rss_md_converter

TEMPLATE_FILE = "./templates/hugo_post_template.jinja"
RSS_FEED_FILE = Path("./tests/rss_test.xml").absolute().as_uri()
OUTPUT_DIR_VALUE = "./test_output"


class TestConverter(unittest.TestCase):
    def test_get_template(self):
        template_location = "templates/post_template.jinja"
        template = podcast_rss_md_converter.get_template(
            template_path=template_location
        )
        self.assertTrue(template.is_up_to_date)

    def test_create_file_name(self):
        test_file_name = "*filename|is&just$another!one"
        test_post = {}
        test_post["title"] = test_file_name
        file_name_result = podcast_rss_md_converter.create_file_name(test_post)
        self.assertEqual("filenameisjustanotherone.md", file_name_result)

    def test_process_success(self):

        class arg_class:
            feed = RSS_FEED_FILE
            template = TEMPLATE_FILE
            output_dir = OUTPUT_DIR_VALUE

        cls = arg_class()
        podcast_rss_md_converter.process(cls)

    def test_template_fail(self):
        template_file = "./me"
        rss_feed_file = RSS_FEED_FILE
        output_dir_value = OUTPUT_DIR_VALUE

        class arg_class:
            feed = rss_feed_file
            template = template_file
            output_dir = output_dir_value

        cls = arg_class()
        with self.assertRaises(SystemExit):
            podcast_rss_md_converter.process(cls)

    def test_RSS_fail(self):
        template_file = TEMPLATE_FILE
        rss_feed_file = "me or something"
        output_dir_value = OUTPUT_DIR_VALUE

        class arg_class:
            feed = rss_feed_file
            template = template_file
            output_dir = output_dir_value

        cls = arg_class()
        with self.assertRaises(SystemExit):
            podcast_rss_md_converter.process(cls)

    def test_output_dir_fail(self):
        template_file = TEMPLATE_FILE
        rss_feed_file = RSS_FEED_FILE
        output_dir_value = "some output value"

        class arg_class:
            feed = rss_feed_file
            template = template_file
            output_dir = output_dir_value

        cls = arg_class()
        with self.assertRaises(SystemExit):
            podcast_rss_md_converter.process(cls)
