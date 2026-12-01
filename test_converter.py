import unittest
from pathlib import Path

import podcast_rss_md_converter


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
        self.assertEqual("filenameisjustanotherone", file_name_result)

    def test_process_success(self):
        template_file = "./templates/post_template.jinja"
        rss_feed_file = Path("./tests/rss_test.xml").absolute().as_uri()
        output_dir_value = "./tests"

        class arg_class:
            feed = rss_feed_file
            template = template_file
            output_dir = output_dir_value

        cls = arg_class()
        podcast_rss_md_converter.process(cls)
