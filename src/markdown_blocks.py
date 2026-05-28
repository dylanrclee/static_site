from enum import Enum

def markdown_to_blocks(markdown):
    new_blocks = []
    blocks = markdown.split("\n\n")
    for block in blocks:
        new_block = block.strip()
        if new_block == "":
            continue
        new_blocks.append(new_block)

    return new_blocks

class BlockType(Enum):
    PARAGRAPH = "paragraph"
    HEADING = "heading"
    CODE = "code"
    QUOTE = "quote"
    UNORDERED_LIST = "unordered_list"
    ORDERED_LIST = "ordered_list"

def block_to_block_type(markdown_block):
    if markdown_block[0:1] == "#" and markdown_block[1] == " ":
        return BlockType.HEADING
    if markdown_block[0:2] == "##" and markdown_block[2] == " ":
        return BlockType.HEADING
    if markdown_block[0:3] == "###" and markdown_block[3] == " ":
        return BlockType.HEADING
    if markdown_block[0:4] == "####" and markdown_block[4] == " ":
        return BlockType.HEADING
    if markdown_block[0:5] == "#####" and markdown_block[5] == " ":
        return BlockType.HEADING
    if markdown_block[0:6] == "######" and markdown_block[6] == " ":
        return BlockType.HEADING

    if markdown_block.startswith("```\n") and markdown_block.endswith("```"):
        return BlockType.CODE  
    
    list_lines = markdown_block.split("\n")
    if list_lines[0].startswith(">"):
        for line in list_lines:
            if not line.startswith(">"):
                return BlockType.PARAGRAPH
        return BlockType.QUOTE
        
    if list_lines[0].startswith("- "):
        for line in list_lines:
            if not line.startswith("- "):
                return BlockType.PARAGRAPH
        return BlockType.UNORDERED_LIST
        
    if list_lines[0].startswith("1. "):
        line_num = 1
        for line in list_lines:
            if not line.startswith(f'{line_num}. '):
                return BlockType.PARAGRAPH
            line_num += 1
        return BlockType.ORDERED_LIST
    
    return BlockType.PARAGRAPH