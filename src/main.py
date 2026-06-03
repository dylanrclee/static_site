from textnode import TextNode
from static_to_public import static_to_public

def main():
    print(TextNode("This is some anchor text", "link", "https://www.boot.dev"))
    static_to_public()

main()