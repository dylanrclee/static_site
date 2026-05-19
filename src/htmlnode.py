class HTMLNODE():
    def __init__(self, tag=None, value=None, children=None, props=None):
        self.tag = tag
        self.value = value
        self.children = children
        self.props = props

    def to_html(self):
        raise NotImplementedError
    
    def props_to_html(self):
        if self.props is None or self.props == {}:
            return ""
        
        html_string = ""
        for prop in self.props:
            html_string += f'{prop}="{self.props[prop]}" '
        return html_string[:len(html_string)-1]

    def __repr__(self):
        print(self.tag)
        print(self.value)
        print(self.children)
        print(self.props)