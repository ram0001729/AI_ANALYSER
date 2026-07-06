import tree_sitter_java as tsjava
from tree_sitter import Language, Parser as TSParser
from app.parsers.shared.base import Parser, ASTBuilderFactory
from app.schemas.domain import ASTMetadata, ClassInfo, FunctionInfo, ImportInfo

JAVA_LANGUAGE = Language(tsjava.language())

class JavaParser(Parser):
    @property
    def language(self) -> str:
        return "java"

    def _parse_function(self, node, code_bytes) -> FunctionInfo:
        name_node = node.child_by_field_name('name')
        name = name_node.text.decode('utf8') if name_node else "anonymous"
        
        params_node = node.child_by_field_name('parameters')
        parameters = []
        if params_node:
            for child in params_node.named_children:
                if child.type == 'formal_parameter':
                    id_node = child.child_by_field_name('name')
                    if id_node:
                        parameters.append(id_node.text.decode('utf8'))
        
        return FunctionInfo(
            name=name,
            start_line=node.start_point[0] + 1,
            end_line=node.end_point[0] + 1,
            parameters=parameters,
            docstring=None, 
            complexity=1 
        )

    def _parse_class(self, node, code_bytes) -> ClassInfo:
        name_node = node.child_by_field_name('name')
        name = name_node.text.decode('utf8') if name_node else "anonymous"
        
        methods = []
        body_node = node.child_by_field_name('body')
        if body_node:
            for child in body_node.named_children:
                if child.type == 'method_declaration':
                    methods.append(self._parse_function(child, code_bytes))

        return ClassInfo(
            name=name,
            base_classes=[],
            methods=methods,
            docstring=None
        )

    def _parse_import(self, node, code_bytes) -> ImportInfo | None:
        if node.type == 'import_declaration':
            for child in node.named_children:
                if child.type == 'scoped_identifier' or child.type == 'identifier':
                    return ImportInfo(module=child.text.decode('utf8'))
        return None

    def parse(self, code: str) -> ASTMetadata:
        parser = TSParser(JAVA_LANGUAGE)
        code_bytes = bytes(code, "utf8")
        tree = parser.parse(code_bytes)
        
        functions = []
        classes = []
        imports = []
        
        def traverse(node):
            if node.type == 'method_declaration':
                functions.append(self._parse_function(node, code_bytes))
            elif node.type == 'class_declaration':
                classes.append(self._parse_class(node, code_bytes))
            elif node.type == 'import_declaration':
                imp = self._parse_import(node, code_bytes)
                if imp:
                    imports.append(imp)
            for child in node.named_children:
                traverse(child)

        traverse(tree.root_node)

        return ASTMetadata(
            language="java",
            imports=imports,
            classes=classes,
            functions=functions
        )

# Register automatically on import
ASTBuilderFactory.register_parser(JavaParser())
