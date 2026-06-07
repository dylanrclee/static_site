from textnode import TextNode
from static_to_public import static_to_public
from gencontent import *
import sys

if len(sys.argv) > 1:
    basepath = sys.argv[1]
else:
    basepath = "/"

def main():
    static_to_public("./static", "./docs")
    generate_page_recursive("./content", "./template.html", "./docs", basepath)

main()