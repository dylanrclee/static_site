import unittest
from htmlnode import HTMLNODE
from htmlnode import LeafNode
from htmlnode import ParentNode
from textnode import *
from split_nodes import *
from markdown_blocks import *
from markdown_to_html import *
from gencontent import *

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
        self.assertEqual(node3.to_html(), '<p href="https://www.google.com"></p>')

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
        
    def test_split_nodes_with_multiple_blocks_with_same_type(self):
        node = TextNode("This is text with a **bold block** word and **another bold block** word", 
                        TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "**", TextType.BOLD)
        self.assertEqual(new_nodes, [TextNode("This is text with a ", TextType.TEXT), 
                                     TextNode("bold block", TextType.BOLD), 
                                     TextNode(" word and ", TextType.TEXT),
                                     TextNode("another bold block", TextType.BOLD),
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

        text3 = "![image](https://i.imgur.com/zjjcJKZ.png)"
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

    def test_split_links(self):
        node = TextNode("This is text with a link [to boot dev](https://www.boot.dev) and [to youtube](https://www.youtube.com/@bootdotdev)",
                        TextType.TEXT)
        new_nodes = split_nodes_link([node])
        self.assertEqual(new_nodes, [TextNode("This is text with a link ", TextType.TEXT),
                                     TextNode("to boot dev", TextType.LINK, "https://www.boot.dev"),
                                     TextNode(" and ", TextType.TEXT),
                                     TextNode("to youtube", TextType.LINK, "https://www.youtube.com/@bootdotdev"),
                                     ])
    
    def test_split_links_trailing_text(self):
        node = TextNode("This is text with a link [to boot dev](https://www.boot.dev) and nothing else",
                        TextType.TEXT)
        new_nodes = split_nodes_link([node])
        self.assertEqual(new_nodes, [TextNode("This is text with a link ", TextType.TEXT),
                                     TextNode("to boot dev", TextType.LINK, "https://www.boot.dev"),
                                     TextNode(" and nothing else", TextType.TEXT),
                                     ])
        
    def test_split_links_multi_nodes(self):
        node1 = TextNode("This is text with a link [to boot dev](https://www.boot.dev) and [to youtube](https://www.youtube.com/@bootdotdev)",
                        TextType.TEXT)
        node2 = TextNode("This is a second text with a link [to google](https://www.google.com) and [to twitter, no I will not call it X](https://www.X.com)",
                        TextType.TEXT)
        new_nodes = split_nodes_link([node1, node2])
        self.assertEqual(new_nodes, [TextNode("This is text with a link ", TextType.TEXT),
                                     TextNode("to boot dev", TextType.LINK, "https://www.boot.dev"),
                                     TextNode(" and ", TextType.TEXT),
                                     TextNode("to youtube", TextType.LINK, "https://www.youtube.com/@bootdotdev"),
                                     TextNode("This is a second text with a link ", TextType.TEXT),
                                     TextNode("to google", TextType.LINK, "https://www.google.com"),
                                     TextNode(" and ", TextType.TEXT),
                                     TextNode("to twitter, no I will not call it X", TextType.LINK, "https://www.X.com"),
                                     ])
        
    def test_split_links_starts_with_link(self):
        node = TextNode("[to boot dev](https://www.boot.dev) and [to youtube](https://www.youtube.com/@bootdotdev)",
                        TextType.TEXT)
        new_nodes = split_nodes_link([node])
        self.assertEqual(new_nodes, [TextNode("to boot dev", TextType.LINK, "https://www.boot.dev"),
                                     TextNode(" and ", TextType.TEXT),
                                     TextNode("to youtube", TextType.LINK, "https://www.youtube.com/@bootdotdev"),
                                     ])
        
    def test_split_images(self):
        node = TextNode("This is text with an ![image](https://i.imgur.com/zjjcJKZ.png) and another ![second image](https://i.imgur.com/3elNhQu.png)",
                        TextType.TEXT,)
        new_nodes = split_nodes_image([node])
        self.assertEqual(new_nodes, [TextNode("This is text with an ", TextType.TEXT),
                                     TextNode("image", TextType.IMAGE, "https://i.imgur.com/zjjcJKZ.png"),
                                     TextNode(" and another ", TextType.TEXT),
                                     TextNode("second image", TextType.IMAGE, "https://i.imgur.com/3elNhQu.png"),
                                     ])
        
    def test_split_images_trailing_text(self):
        node = TextNode("This is text with an ![image](https://i.imgur.com/zjjcJKZ.png) and nothing else",
                        TextType.TEXT)
        new_nodes = split_nodes_image([node])
        self.assertEqual(new_nodes, [TextNode("This is text with an ", TextType.TEXT),
                                     TextNode("image", TextType.IMAGE, "https://i.imgur.com/zjjcJKZ.png"),
                                     TextNode(" and nothing else", TextType.TEXT),
                                     ])
        
    def test_split_images_multi_nodes(self):
        node1 = TextNode("This is text with an ![image](https://i.imgur.com/zjjcJKZ.png) and another ![second image](https://i.imgur.com/3elNhQu.png)",
                        TextType.TEXT,)
        node2 = TextNode("This is text with a third ![image](https://i.imgur.com/picture3.png) and a fourth ![image](https://i.imgur.com/picture4.png)",
                        TextType.TEXT,)
        new_nodes = split_nodes_image([node1, node2])
        self.assertEqual(new_nodes, [TextNode("This is text with an ", TextType.TEXT),
                                     TextNode("image", TextType.IMAGE, "https://i.imgur.com/zjjcJKZ.png"),
                                     TextNode(" and another ", TextType.TEXT),
                                     TextNode("second image", TextType.IMAGE, "https://i.imgur.com/3elNhQu.png"),
                                     TextNode("This is text with a third ", TextType.TEXT),
                                     TextNode("image", TextType.IMAGE, "https://i.imgur.com/picture3.png"),
                                     TextNode(" and a fourth ", TextType.TEXT),
                                     TextNode("image", TextType.IMAGE, "https://i.imgur.com/picture4.png"),
                                     ])
        
    def test_split_images_starts_with_image(self):
        node = TextNode("![image](https://i.imgur.com/zjjcJKZ.png) and another ![second image](https://i.imgur.com/3elNhQu.png)",
                        TextType.TEXT,)
        new_nodes = split_nodes_image([node])
        self.assertEqual(new_nodes, [TextNode("image", TextType.IMAGE, "https://i.imgur.com/zjjcJKZ.png"),
                                     TextNode(" and another ", TextType.TEXT),
                                     TextNode("second image", TextType.IMAGE, "https://i.imgur.com/3elNhQu.png"),
                                     ])
        
    def test_text_to_textnodes(self):
        text = "This is **text** with an _italic_ word and a `code block` and an ![obi wan image](https://i.imgur.com/fJRm4Vk.jpeg) and a [link](https://boot.dev)"
        text_node = TextNode(text, TextType.TEXT)
        new_nodes = split_nodes_image([text_node])
        self.assertEqual(new_nodes, [TextNode("This is **text** with an _italic_ word and a `code block` and an ", TextType.TEXT),
                                     TextNode("obi wan image", TextType.IMAGE, "https://i.imgur.com/fJRm4Vk.jpeg"),
                                     TextNode(" and a [link](https://boot.dev)", TextType.TEXT),
                                     ])
        
        new_nodes2 = text_to_textnodes(text)
        self.assertEqual(new_nodes2, [TextNode("This is ", TextType.TEXT),
                                      TextNode("text", TextType.BOLD),
                                      TextNode(" with an ", TextType.TEXT),
                                      TextNode("italic", TextType.ITALIC),
                                      TextNode(" word and a ", TextType.TEXT),
                                      TextNode("code block", TextType.CODE),
                                      TextNode(" and an ", TextType.TEXT),
                                      TextNode("obi wan image", TextType.IMAGE, "https://i.imgur.com/fJRm4Vk.jpeg"),
                                      TextNode(" and a ",TextType.TEXT),
                                      TextNode("link", TextType.LINK, "https://boot.dev")
                                      ])
        
    def test_text_to_textnodes_with_back_to_back_images(self):
        text = "![obi wan image](https://i.imgur.com/fJRm4Vk.jpeg)![second image](https://i.imgur.com/second.jpeg)"
        new_nodes = text_to_textnodes(text)
        self.assertEqual(new_nodes, [TextNode("obi wan image", TextType.IMAGE, "https://i.imgur.com/fJRm4Vk.jpeg"),
                                     TextNode("second image", TextType.IMAGE, "https://i.imgur.com/second.jpeg")])
        
    def test_text_to_textnodes_with_back_to_back_links(self):
        text = "[link](https://boot.dev)[other link](https://boot2.dev)"
        new_nodes = text_to_textnodes(text)
        self.assertEqual(new_nodes, [TextNode("link", TextType.LINK, "https://boot.dev"),
                                     TextNode("other link", TextType.LINK, "https://boot2.dev")])
        
    def test_text_to_textnodes_with_blank_text(self):
        text = ""
        new_nodes = text_to_textnodes(text)
        self.assertEqual(new_nodes, [])

    def test_text_to_textnodes_with_just_text(self):
        text = "There is nothing special with this text, it is just text"
        new_nodes = text_to_textnodes(text)
        self.assertEqual(new_nodes, [TextNode("There is nothing special with this text, it is just text", TextType.TEXT)])




    def test_markdown_to_blocks(self):
        md = """This is **bolded** paragraph

This is another paragraph with _italic_ text and `code` here
This is the same paragraph on a new line

- This is a list
- with items"""
        blocks = markdown_to_blocks(md)
        self.assertEqual(blocks, ["This is **bolded** paragraph",
                                  "This is another paragraph with _italic_ text and `code` here\nThis is the same paragraph on a new line",
                                  "- This is a list\n- with items"])
        



    def test_markdown_to_blocks_with_additional_space(self):
        md = """This is **bolded** paragraph


This is another paragraph with _italic_ text and `code` here
This is the same paragraph on a new line


- This is a list
- with items"""
        blocks = markdown_to_blocks(md)
        self.assertEqual(blocks, ["This is **bolded** paragraph",
                                  "This is another paragraph with _italic_ text and `code` here\nThis is the same paragraph on a new line",
                                  "- This is a list\n- with items"])
        



    def test_markdown_to_blocks_with_beg_end_newlines(self):
        md = """

This is **bolded** paragraph

- This is a list
- with items"""
        blocks = markdown_to_blocks(md)
        self.assertEqual(blocks, ["This is **bolded** paragraph",
                                  "- This is a list\n- with items"])
        

    def test_block_to_block_type_Heading(self):
        Block_Type = block_to_block_type("### This is a header")
        self.assertEqual(Block_Type, BlockType.HEADING)

    def test_block_to_block_type_Heading_6_digits(self):
        Block_Type = block_to_block_type("###### This is a header")
        self.assertEqual(Block_Type, BlockType.HEADING)

    def test_block_to_block_type_Heading_7_digits(self):
        Block_Type = block_to_block_type("####### This is a header")
        self.assertEqual(Block_Type, BlockType.PARAGRAPH)

    def test_block_to_block_type_Heading_fail(self):
        Block_Type = block_to_block_type("######This is a header")
        self.assertEqual(Block_Type, BlockType.PARAGRAPH)

    def test_block_to_block_type_code(self):
        Block_Type = block_to_block_type("```\nThis is code```")
        self.assertEqual(Block_Type, BlockType.CODE)

    def test_block_to_block_type_code_with_a_line_break(self):
        Block_Type = block_to_block_type("""```
                                         This is code```""")
        self.assertEqual(Block_Type, BlockType.CODE)

    def test_block_to_block_type_quote(self):
        Block_Type = block_to_block_type(">This is a quote")
        self.assertEqual(Block_Type, BlockType.QUOTE)

    def test_block_to_block_type_quote_multiple_lines(self):
        Block_Type = block_to_block_type(""">This is a quote
>This is another quote
>This is a third quote""")
        self.assertEqual(Block_Type, BlockType.QUOTE)

    def test_block_to_block_type_quote_multiple_lines_fail(self):
        Block_Type = block_to_block_type(""">This is a quote
>This is another quote
<This is not a third quote""")
        self.assertEqual(Block_Type, BlockType.PARAGRAPH)

    def test_block_to_block_type_quote_multiple_lines_spaces(self):
        Block_Type = block_to_block_type("""> This is a quote
> This is another quote
> This is a third quote""")
        self.assertEqual(Block_Type, BlockType.QUOTE)

    def test_block_to_block_type_unordered_list(self):
        Block_Type = block_to_block_type("""- This is a list item
- This is another list item
- This is a third list item""")
        self.assertEqual(Block_Type, BlockType.UNORDERED_LIST)

    def test_block_to_block_type_unordered_list_fail(self):
        Block_Type = block_to_block_type("""- This is a list item
-This is not another list item
- This is a third list item""")
        self.assertEqual(Block_Type, BlockType.PARAGRAPH)

    def test_block_to_block_type_ordered_list(self):
        Block_Type = block_to_block_type("""1. This is an ordered list item
2. This is another ordered list item
3. This is a third ordered list item""")
        self.assertEqual(Block_Type, BlockType.ORDERED_LIST)

    def test_block_to_block_type_ordered_list_fail(self):
        Block_Type = block_to_block_type("""1. This is an ordered list item
2. This is another ordered list item
3.This is not a third ordered list item""")
        self.assertEqual(Block_Type, BlockType.PARAGRAPH)

    def test_block_to_block_type_ordered_list_fail_2(self):
        Block_Type = block_to_block_type("""1. This is an ordered list item
2. This is another ordered list item
5. This is not a third ordered list item""")
        self.assertEqual(Block_Type, BlockType.PARAGRAPH)

    
    def test_paragraphs_basic(self):
        md = """This is **bolded** paragraph"""

        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(html, "<div><p>This is <b>bolded</b> paragraph</p></div>")
    


    def test_paragraphs(self):
        md = """
This is **bolded** paragraph
text in a p
tag here

This is another paragraph with _italic_ text and `code` here

"""
        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(html, "<div><p>This is <b>bolded</b> paragraph text in a p tag here</p><p>This is another paragraph with <i>italic</i> text and <code>code</code> here</p></div>")

    

    def test_codeblock(self):
        md = """
```
This is text that _should_ remain
the **same** even with inline stuff
```
"""

        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(html, "<div><pre><code>This is text that _should_ remain\nthe **same** even with inline stuff\n</code></pre></div>",)

    

    def test_ordered_and_unordered_lists(self):
        self.maxDiff = None
        md = """
- This is the first unordered item
- This is the second unordered item
- This is the third unordered item

1. This is the first ordered item
2. This is the second ordered item
3. This is the third ordered item
4. Fourth
5. Fifth
6. Sixth
7. Seventh
8. Eighth
9. Ninth
10. Tenth
"""
        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(html, "<div><ul><li>This is the first unordered item</li><li>This is the second unordered item</li><li>This is the third unordered item</li></ul><ol><li>This is the first ordered item</li><li>This is the second ordered item</li><li>This is the third ordered item</li><li>Fourth</li><li>Fifth</li><li>Sixth</li><li>Seventh</li><li>Eighth</li><li>Ninth</li><li>Tenth</li></ol></div>")



    def test_quote_and_headings(self):
        self.maxDiff = None
        md = """# Heading 1

## Heading 2

### Heading 3

#### Heading 4

##### Heading 5

###### Heading 6

####### Heading 7
This is a new line for this heading

> Quote 1
> Quote 2

> Quote 3
"""

        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(html, "<div><h1>Heading 1</h1><h2>Heading 2</h2><h3>Heading 3</h3><h4>Heading 4</h4><h5>Heading 5</h5><h6>Heading 6</h6><p>####### Heading 7 This is a new line for this heading</p><blockquote>Quote 1 Quote 2</blockquote><blockquote>Quote 3</blockquote></div>")



    def test_links_and_images(self):
        self.maxDiff = None
        md = """This is the start
of a paragraph with a ![rick roll](https://i.imgur.com/aKaOqIh.gif) image 
and a [link](https://boot.dev)"""

        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(html, "<div><p>This is the start of a paragraph "\
                         "with a <img src=\"https://i.imgur.com/aKaOqIh.gif\" alt=\"rick roll\"> image and a <a href=\"https://boot.dev\">link</a></p></div>")



    def test_ordered_and_unordered_lists(self):
        self.maxDiff = None
        md = """
- This is the first unordered item with ![rick roll](https://i.imgur.com/aKaOqIh.gif)
- This is the second unordered item with [link](https://boot.dev)
- This is the third unordered item with ![rick roll](https://i.imgur.com/aKaOqIh.gif)
- This is the fourth unordered item with [link](https://boot.dev)

1. This is the first ordered item with ![rick roll](https://i.imgur.com/aKaOqIh.gif)
2. This is the second ordered item with [link](https://boot.dev)
3. This is the third ordered item with ![rick roll](https://i.imgur.com/aKaOqIh.gif)
4. This is the fourth ordered item with [link](https://boot.dev)
"""
        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(html, "<div><ul><li>This is the first unordered item with <img src=\"https://i.imgur.com/aKaOqIh.gif\" alt=\"rick roll\"></li><li>"\
                         "This is the second unordered item with <a href=\"https://boot.dev\">link</a></li><li>"\
                         "This is the third unordered item with <img src=\"https://i.imgur.com/aKaOqIh.gif\" alt=\"rick roll\"></li>"\
                         "<li>This is the fourth unordered item with <a href=\"https://boot.dev\">link</a></li></ul><ol><li>"\
                         "This is the first ordered item with <img src=\"https://i.imgur.com/aKaOqIh.gif\" alt=\"rick roll\"></li><li>"\
                         "This is the second ordered item with <a href=\"https://boot.dev\">link</a></li><li>"\
                         "This is the third ordered item with <img src=\"https://i.imgur.com/aKaOqIh.gif\" alt=\"rick roll\"></li><li>"\
                         "This is the fourth ordered item with <a href=\"https://boot.dev\">link</a></li></ol></div>")

    def test_extract_header(self):
        md = "# Hello"
        self.assertEqual(extract_title(md), "Hello")

    def test_extract_header_no_header(self):
        md = "not a header"
        with self.assertRaisesRegex(Exception, "No h1 header found"):
            extract_title(md)

    def test_extract_header_multi_lines(self):
        md = """# First Line
second line
third line"""
        self.assertEqual(extract_title(md), "First Line")

    def test_extract_header_h2_header(self):
        md = "## header"
        with self.assertRaisesRegex(Exception, "No h1 header found"):
            extract_title(md)

    def test_extract_header_h5_header(self):
        md = "##### header"
        with self.assertRaisesRegex(Exception, "No h1 header found"):
            extract_title(md)