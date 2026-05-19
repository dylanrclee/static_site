import unittest
from htmlnode import HTMLNODE

class testhtmlnode(unittest.TestCase):
    def test_eq(self):
        node = HTMLNODE("tag", "value", "children", {
    "href": "https://www.google.com",
    "target": "_blank",
})
        self.assertEqual(node.props_to_html(), 'href="https://www.google.com" target="_blank"')

        node2 = HTMLNODE("tag", "value", "children", {})
        self.assertEqual(node2.props_to_html(), "")

        node3 = HTMLNODE("tag", "value", "children")
        self.assertEqual(node3.props_to_html(), "")

        node4 = HTMLNODE("tag", "value", "children", None)
        self.assertEqual(node4.props_to_html(), "")

        node5 = HTMLNODE("tag", "value", "children", {
    "1": "one",
    "2": "two",
    "3": "three",
    "4": "four",
    "5": "five"
})
        self.assertEqual(node5.props_to_html(), '1="one" 2="two" 3="three" 4="four" 5="five"')