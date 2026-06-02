from markdown_blocks import *
from htmlnode import *
from split_nodes import *

def markdown_to_html_node(markdown):
    blocks = markdown_to_blocks(markdown)

    new_node_list = []
    for block_text in blocks:
        block_type = block_to_block_type(block_text)
        new_node_list.append(block_type_to_html_node(block_type, block_text))
    
    return ParentNode("div", new_node_list)



def block_type_to_html_node(block_type, block_text):
    if block_type == BlockType.HEADING:
        hash_split = block_text.split(" ", 1)
        return ParentNode(f'h{len(hash_split[0])}', text_to_children(hash_split[1]))
    
    if block_type == BlockType.QUOTE:
        split_quotes = block_text.split("\n")
        cleaned_quotes = []
        for item in split_quotes:
            cleaned_quotes.append(item.lstrip(">").strip())

        replaced_quotes = " ".join(cleaned_quotes)
        return ParentNode("blockquote", text_to_children(replaced_quotes))
    
    if block_type == BlockType.PARAGRAPH:
        paragraph_lines = block_text.split("\n")
        replaced_paragraph = []
        for line in paragraph_lines:
            replaced_paragraph.append(line.strip())
        replaced_paragraph = " ".join(replaced_paragraph)
        return ParentNode("p", text_to_children(replaced_paragraph))
    
    if block_type == BlockType.UNORDERED_LIST:
        split_unordered_list = block_text.split("\n")
        replaced_unordered_list = []
        for item in split_unordered_list:
            replaced_unordered_list.append(item[2:])
        unordered_list_nodes = []
        for item in replaced_unordered_list:
            unordered_list_nodes.append(ParentNode("li", text_to_children(item)))
        return ParentNode("ul", unordered_list_nodes)

    if block_type == BlockType.ORDERED_LIST:
        replaced_ordered_list = block_text.split("\n")
        list_nodes_with_numbers = []
        for item in replaced_ordered_list:
            list_nodes_with_numbers.append(item[len(item.split(".", 1)[0])+2:])
        ordered_list_nodes = []
        for item in list_nodes_with_numbers:
            ordered_list_nodes.append(ParentNode("li", text_to_children(item)))
        return ParentNode("ol", ordered_list_nodes)
    
    if block_type == BlockType.CODE:
        replaced_code = block_text.strip("`")[1:]
        code_node = text_node_to_html_node(TextNode(replaced_code, TextType.CODE))
        return ParentNode("pre", [code_node])

def text_to_children(block_text):
    text_nodes = text_to_textnodes(block_text)
    html_nodes = []
    for text_node in text_nodes:
        html_nodes.append(text_node_to_html_node(text_node))
    return html_nodes