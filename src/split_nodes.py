import re
from htmlnode import *
from textnode import *

# takes a node and if it is text, 
# splits it and makes the text between the delimiters the assigned text type
# not used for images or links
def split_nodes_delimiter(old_nodes, delimiter, text_type):
    new_nodes = []
    for node in old_nodes:
        if node.text_type is not TextType.TEXT:
            new_nodes.append(node)
            continue

        split_text_list = node.text.split(delimiter)
        for i, split_text in enumerate(split_text_list):
            if split_text == "":
                continue
            if i % 2 == 0:
                new_nodes.append(TextNode(split_text, TextType.TEXT))
            else:
                new_nodes.append(TextNode(split_text, text_type))

        if len(split_text_list) % 2 == 0:
            raise ValueError("Delimiter not found in node text")
    return new_nodes

def extract_markdown_images(text):
    matches = re.findall(r"!\[(.*?)\]\((.*?)\)", text)
    return matches

def extract_markdown_links(text):
    matches = re.findall(r"\[(.*?)\]\((.*?)\)", text)
    return matches

def split_nodes_image(old_nodes):
    new_nodes = []
    for node in old_nodes:
        if node.text_type is not TextType.TEXT:
            new_nodes.append(node)
            continue
        node_text = node.text
        markdown_extract = extract_markdown_images(node.text)
        for markdown in markdown_extract:
            split_text = node_text.split(f'![{markdown[0]}]({markdown[1]})', 1)
            if split_text[0] != "":
                new_nodes.append(TextNode(split_text[0], TextType.TEXT))
            new_nodes.append(TextNode(markdown[0], TextType.IMAGE, markdown[1]))
            node_text = split_text[1]
        if node_text != "":
            new_nodes.append(TextNode(node_text, TextType.TEXT))

    return new_nodes

def split_nodes_link(old_nodes):
    new_nodes = []
    for node in old_nodes:
        if node.text_type is not TextType.TEXT:
            new_nodes.append(node)
            continue
        node_text = node.text
        markdown_extract = extract_markdown_links(node.text)
        for markdown in markdown_extract:
            split_text = node_text.split(f'[{markdown[0]}]({markdown[1]})', 1)
            if split_text[0] != "":
                new_nodes.append(TextNode(split_text[0], TextType.TEXT))
            new_nodes.append(TextNode(markdown[0], TextType.LINK, markdown[1]))
            node_text = split_text[1]
        if node_text != "":
            new_nodes.append(TextNode(node_text, TextType.TEXT))

    return new_nodes

def text_to_textnodes(text):
    text_node = TextNode(text, TextType.TEXT)
    new_nodes = split_nodes_image([text_node])
    new_nodes = split_nodes_link(new_nodes)
    new_nodes = split_nodes_delimiter(new_nodes, "**", TextType.BOLD)
    new_nodes = split_nodes_delimiter(new_nodes, "_", TextType.ITALIC)
    new_nodes = split_nodes_delimiter(new_nodes, "`", TextType.CODE)
    return new_nodes