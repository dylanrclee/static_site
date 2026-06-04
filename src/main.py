from textnode import TextNode
from static_to_public import static_to_public
from gencontent import *

def main():
    print(TextNode("This is some anchor text", "link", "https://www.boot.dev"))
    static_to_public()
    generate_page("./content/index.md", "./template.html", "./public/index.html")

main()