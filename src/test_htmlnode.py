import unittest
from htmlnode import HTMLNODE
from htmlnode import LeafNode

class testhtmlnode(unittest.TestCase):
    def test_eq(self):
        node = HTMLNODE("tag", "value", "children", {
    "href": "https://www.google.com",
    "target": "_blank",
})
        self.assertEqual(node.props_to_html(), ' href="https://www.google.com" target="_blank"')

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
        self.assertEqual(node5.props_to_html(), ' 1="one" 2="two" 3="three" 4="four" 5="five"')

    def test_leaf_to_html_p(self):
        node = LeafNode("p", "Hello, world!")
        self.assertEqual(node.to_html(), '"<p>Hello, world!</p>"')

        node2 = LeafNode("p", "Hello, world!", {"href": "https://www.google.com"})
        self.assertEqual(node2.to_html(), '"<p href="https://www.google.com">Hello, world!</p>"')

        node3 = LeafNode("p", "", {"href": "https://www.google.com"})
        with self.assertRaises(ValueError):
            node3.to_html()
        with self.assertRaisesRegex(ValueError, "LeafNodes must have a value"):
            node3.to_html()

        node4 = LeafNode("p", None, {"href": "https://www.google.com"})
        with self.assertRaises(ValueError):
            node4.to_html()
        with self.assertRaisesRegex(ValueError, "LeafNodes must have a value"):
            node4.to_html()

        node5 = LeafNode("p", "Hello, world!", {
    "1": "one",
    "2": "two",
    "3": "three",
    "4": "four",
    "5": "five"
})
        self.assertEqual(node5.to_html(), '"<p 1="one" 2="two" 3="three" 4="four" 5="five">Hello, world!</p>"')

        node6 = LeafNode(None, "Hello, world!", {"href": "https://www.google.com"})
        self.assertEqual(node6.to_html(), "Hello, world!")