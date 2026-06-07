from pathlib import Path
import os
from markdown_to_html import *

def extract_title(markdown):
    split_markdown_lines = markdown.split("\n")
    for line in split_markdown_lines:
        if "#" == line.split(" ")[0]:
            return line.replace("#", "").strip()
    raise Exception("No h1 header found")

def generate_page(from_path, template_path, dest_path, basepath=None):
    print(f'Generating page from {from_path} to {dest_path} using {template_path}')
    
    with open(from_path) as f:
        markdown_contents = f.read()

    with open(template_path) as t:
        template_contents = t.read()
    
    html_string = markdown_to_html_node(markdown_contents).to_html()
    title = extract_title(markdown_contents)

    dest_contents = template_contents.replace("{{ Title }}", title).replace("{{ Content }}", html_string)
    dest_contents = dest_contents.replace('href="/', f'href="{basepath}').replace('src="/', f'src="{basepath}')

    dest_directory = os.path.dirname(dest_path)
    if not os.path.exists(dest_directory):
        os.makedirs(dest_directory)
    with open(dest_path, "w") as d:
        d.write(dest_contents)

def generate_page_recursive(dir_path_content="./content", template_path="./template.html", dest_dir_path="./public", basepath=None):
    content_list = os.listdir(dir_path_content)

    for item in content_list:
        item_path = f'{dir_path_content}/{item}'
        dest_path = Path(f'{dest_dir_path}/{item}')
        dest_path_html = dest_path.with_suffix(".html")
        
        if os.path.isfile(item_path):
            generate_page(item_path, template_path, str(dest_path_html), basepath)
        
        if os.path.isdir(item_path):
            generate_page_recursive(item_path, template_path, str(dest_path), basepath)