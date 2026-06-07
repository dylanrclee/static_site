from textnode import TextNode
from static_to_public import static_to_public
from gencontent import *

def main():
    static_to_public()
    generate_page_recursive()

main()