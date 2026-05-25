import unittest
from htmlnode import HTMLNODE
from htmlnode import LeafNode
from htmlnode import ParentNode
from textnode import *
from split_nodes import *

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
        self.assertEqual(node.to_html(), '<p>Hello, world!</p>')

        node2 = LeafNode("p", "Hello, world!", {"href": "https://www.google.com"})
        self.assertEqual(node2.to_html(), '<p href="https://www.google.com">Hello, world!</p>')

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
        self.assertEqual(node5.to_html(), '<p 1="one" 2="two" 3="three" 4="four" 5="five">Hello, world!</p>')

        node6 = LeafNode(None, "Hello, world!", {"href": "https://www.google.com"})
        self.assertEqual(node6.to_html(), "Hello, world!")
    
    def test_to_html_with_children(self):
        child_node = LeafNode("span", "child")
        parent_node = ParentNode("div", [child_node])
        self.assertEqual(parent_node.to_html(), "<div><span>child</span></div>")

    def test_to_html_with_grandchildren(self):
        grandchild_node2 = LeafNode("b", "grandchild")
        child_node2 = ParentNode("span", [grandchild_node2])
        parent_node2 = ParentNode("div", [child_node2])
        self.assertEqual(parent_node2.to_html(), "<div><span><b>grandchild</b></span></div>")

    def test_to_html_with_multiple_children(self):
        child_node3_1 = LeafNode("span", "child1")
        child_node3_2 = LeafNode("span", "child2")
        child_node3_3 = LeafNode("span", "child3")
        parent_node3 = ParentNode("div", [child_node3_1, child_node3_2, child_node3_3])
        self.assertEqual(parent_node3.to_html(), "<div><span>child1</span><span>child2</span><span>child3</span></div>")

    def test_to_html_with_no_children(self):
        parent_node4 = ParentNode("div", [])
        with self.assertRaises(ValueError):
            parent_node4.to_html()

        parent_node5 = ParentNode("div", "")
        with self.assertRaises(ValueError):
            parent_node5.to_html()

    def test_to_html_with_parentnode_as_child(self):
        child_node6 = LeafNode("span", "child")
        parent_node6_1 = ParentNode("div1", [child_node6])
        parent_node6_2 = ParentNode("div2", [parent_node6_1])
        self.assertEqual(parent_node6_2.to_html(), "<div2><div1><span>child</span></div1></div2>")

    def test_text(self):
        node = TextNode("This is a text node", TextType.TEXT)
        html_node = text_node_to_html_node(node)
        self.assertEqual(html_node.tag, None)
        self.assertEqual(html_node.value, "This is a text node")
    
    def test_text_bold(self):
        node = TextNode("This is a text node", TextType.BOLD)
        html_node = text_node_to_html_node(node)
        self.assertEqual(html_node.tag, "b")
        self.assertEqual(html_node.value, "This is a text node")

    def test_text_italic(self):
        node = TextNode("This is a text node", TextType.ITALIC)
        html_node = text_node_to_html_node(node)
        self.assertEqual(html_node.tag, "i")
        self.assertEqual(html_node.value, "This is a text node")

    def test_text_code(self):
        node = TextNode("This is a text node", TextType.CODE)
        html_node = text_node_to_html_node(node)
        self.assertEqual(html_node.tag, "code")
        self.assertEqual(html_node.value, "This is a text node")

    def test_text_link(self):
        node = TextNode("This is a text node", TextType.LINK, "https://example.com")
        html_node = text_node_to_html_node(node)
        self.assertEqual(html_node.tag, "a")
        self.assertEqual(html_node.value, "This is a text node")
        self.assertEqual(html_node.props, {"href": "https://example.com"})

    def test_text_image(self):
        node = TextNode("", TextType.IMAGE, "https://example.com")
        html_node = text_node_to_html_node(node)
        self.assertEqual(html_node.tag, "img")
        self.assertEqual(html_node.value, "")
        self.assertEqual(html_node.props, {"src": "https://example.com", "alt": ""})

    def test_text_fail(self):
        node = TextNode("This is a text node", "Fail")
        with self.assertRaises(TypeError):
            text_node_to_html_node(node)

        with self.assertRaisesRegex(TypeError, "TextType is none of the possible types"):
            text_node_to_html_node(node)

    def test_split_nodes(self):
        node = TextNode("This is text with a `code block` word", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "`", TextType.CODE)
        self.assertEqual(new_nodes, [TextNode("This is text with a ", TextType.TEXT), 
                                     TextNode("code block", TextType.CODE), 
                                     TextNode(" word", TextType.TEXT)])

    def test_split_multiple_nodes(self):
        node1 = TextNode("This is text with a `code block` word", TextType.TEXT)
        node2 = TextNode("This is text with a `second code block` word", TextType.TEXT)
        node3 = TextNode("This is text with a `third code block` word", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node1, node2, node3], "`", TextType.CODE)
        self.assertEqual(new_nodes, [TextNode("This is text with a ", TextType.TEXT), 
                                     TextNode("code block", TextType.CODE), 
                                     TextNode(" word", TextType.TEXT),
                                     TextNode("This is text with a ", TextType.TEXT), 
                                     TextNode("second code block", TextType.CODE), 
                                     TextNode(" word", TextType.TEXT),
                                     TextNode("This is text with a ", TextType.TEXT), 
                                     TextNode("third code block", TextType.CODE), 
                                     TextNode(" word", TextType.TEXT)])
        
    def test_split_nodes_italic(self):
        node1 = TextNode("This is text with an _italic block_ word", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node1], "_", TextType.ITALIC)
        self.assertEqual(new_nodes, [TextNode("This is text with an ", TextType.TEXT), 
                                     TextNode("italic block", TextType.ITALIC), 
                                     TextNode(" word", TextType.TEXT)])
        
    def test_split_nodes_bold(self):
        node1 = TextNode("This is text with an **bold block** word", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node1], "**", TextType.BOLD)
        self.assertEqual(new_nodes, [TextNode("This is text with an ", TextType.TEXT), 
                                     TextNode("bold block", TextType.BOLD), 
                                     TextNode(" word", TextType.TEXT)])
        
    def test_split_nodes_delim_fail(self):
        node1 = TextNode("This is text with an **bold block word", TextType.TEXT)
        with self.assertRaisesRegex(ValueError, "Delimiter not found in node text"):
            split_nodes_delimiter([node1], "**", TextType.BOLD)

    def test_split_nodes_with_empty_text(self):
        node = TextNode("", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "`", TextType.CODE)
        self.assertEqual(new_nodes, [TextNode("", TextType.TEXT)])

    def test_split_nodes_with_empty_text(self):
        node = TextNode("", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "`", TextType.CODE)
        self.assertEqual(new_nodes, [])

    def test_split_nodes_that_cause_an_empty_item(self):
        node = TextNode("`code block` word", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "`", TextType.CODE)
        self.assertEqual(new_nodes, [TextNode("code block", TextType.CODE),
                                     TextNode(" word", TextType.TEXT)])
        
    def test_extract_markdown_images(self):
        text = "This is text with a ![rick roll](https://i.imgur.com/aKaOqIh.gif) and ![obi wan](https://i.imgur.com/fJRm4Vk.jpeg)"
        self.assertEqual(extract_markdown_images(text), [("rick roll", "https://i.imgur.com/aKaOqIh.gif"),
                                                         ("obi wan", "https://i.imgur.com/fJRm4Vk.jpeg")])
        
        text2 = "This is text with an ![image](https://i.imgur.com/zjjcJKZ.png)"
        self.assertEqual(extract_markdown_images(text2), [("image", "https://i.imgur.com/zjjcJKZ.png")])

        text3 = "[image](https://i.imgur.com/zjjcJKZ.png)"
        self.assertEqual(extract_markdown_images(text3), [("image", "https://i.imgur.com/zjjcJKZ.png")])

        text4 = "asdf"
        self.assertEqual(extract_markdown_images(text4), [])
        
    def test_extract_markdown_links(self):
        text = "This is text with a link [to boot dev](https://www.boot.dev) and [to youtube](https://www.youtube.com/@bootdotdev)"
        self.assertEqual(extract_markdown_links(text), [("to boot dev", "https://www.boot.dev"),
                                                        ("to youtube", "https://www.youtube.com/@bootdotdev")])
        
        text3 = "[image](https://i.imgur.com/zjjcJKZ.png)"
        self.assertEqual(extract_markdown_links(text3), [("image", "https://i.imgur.com/zjjcJKZ.png")])

        text4 = "asdf"
        self.assertEqual(extract_markdown_links(text4), [])