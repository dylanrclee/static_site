import os
from markdown_to_html import *

def extract_title(markdown):
    split_markdown_lines = markdown.split("\n")
    for line in split_markdown_lines:
        if "#" == line.split(" ")[0]:
            return line.replace("#", "").strip()
    raise Exception("No h1 header found")

def generate_page(from_path, template_path, dest_path):
    print(f'Generating page from {from_path} to {dest_path} using {template_path}')
    
    with open(from_path) as f:
        markdown_contents = f.read()

    with open(template_path) as t:
        template_contents = t.read()
    
    html_string = markdown_to_html_node(markdown_contents).to_html()
    title = extract_title(markdown_contents)

    dest_contents = template_contents.replace("{{ Title }}", title).replace("{{ Content }}", html_string)

    dest_directory = os.path.dirname(dest_path)
    if not os.path.exists(dest_directory):
        os.makedirs(dest_directory)
    with open(dest_path, "w") as d:
        d.write(dest_contents)