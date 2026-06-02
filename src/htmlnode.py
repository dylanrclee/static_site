class HTMLNODE():
    def __init__(self, tag=None, value=None, children=None, props=None):
        self.tag = tag
        self.value = value
        self.children = children
        self.props = props

    def to_html(self):
        raise NotImplementedError
    
    # converts props parameter from dictionary to html
    def props_to_html(self):
        if self.props is None or self.props == {}:
            return ""
        
        html_string = ""
        for prop in self.props:
            html_string += f' {prop}="{self.props[prop]}"'
        return html_string[:len(html_string)]

    def __repr__(self):
        print(self.tag)
        print(self.value)
        print(self.children)
        print(self.props)

class LeafNode(HTMLNODE):
    def __init__(self, tag, value, props=None):
        super().__init__(tag, value, None, props)

    # adds html tag parameter to front and back of value
    def to_html(self):
        if self.value is None:
            raise ValueError("LeafNodes must have a value")
        if self.tag is None:
            return self.value
        if self.tag == "img":
            return f'<{self.tag}{self.props_to_html()}>{self.value}'
        return f'<{self.tag}{self.props_to_html()}>{self.value}</{self.tag}>'
        
    def __repr__(self):
        super().__repr__()

class ParentNode(HTMLNODE):
    def __init__(self, tag, children, props=None):
        super().__init__(tag, None, children, props)

    def to_html(self):
        if self.tag is None or self.tag == "":
            raise ValueError("ParentNode must have a tag")
        if self.children is None or self.children == [] or self.children == "":
            raise ValueError("ParentNode must have children")
        child_list = ""
        for child in self.children:
            child_list += child.to_html()

        return f'<{self.tag}>{child_list}</{self.tag}>'
    
    def __repr__(self):
        super().__repr__()