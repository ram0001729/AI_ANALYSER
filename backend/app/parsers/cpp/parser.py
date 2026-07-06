import tree_sitter_cpp as tscpp
from tree_sitter import Language, Parser as TSParser
from app.parsers.shared.base import Parser, ASTBuilderFactory
from app.schemas.domain import ASTMetadata, ClassInfo, FunctionInfo, ImportInfo

CPP_LANGUAGE = Language(tscpp.language())

class CppParser(Parser):
    @property
    def language(self) -> str:
        return "cpp"

    def _parse_function(self, node, code_bytes) -> FunctionInfo:
        name_node = node.child_by_field_name('declarator')
        # C++ function names might be nested inside function_declarator
        if name_node and name_node.type == 'function_declarator':
            id_node = name_node.child_by_field_name('declarator')
            name = id_node.text.decode('utf8') if id_node else "anonymous"
        else:
            name = name_node.text.decode('utf8') if name_node else "anonymous"
        
        parameters = []
        if name_node and name_node.type == 'function_declarator':
            params_node = name_node.child_by_field_name('parameters')
            if params_node:
                for child in params_node.named_children:
                    if child.type == 'parameter_declaration':
                        decl_node = child.child_by_field_name('declarator')
                        if decl_node:
                            parameters.append(decl_node.text.decode('utf8'))
        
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
                if child.type in ('function_definition', 'declaration'):
                    methods.append(self._parse_function(child, code_bytes))

        return ClassInfo(
            name=name,
            base_classes=[],
            methods=methods,
            docstring=None
        )

    def _parse_import(self, node, code_bytes) -> ImportInfo | None:
        if node.type == 'preproc_include':
            path_node = node.child_by_field_name('path')
            if path_node:
                return ImportInfo(module=path_node.text.decode('utf8'))
        return None

    def parse(self, code: str) -> ASTMetadata:
        parser = TSParser(CPP_LANGUAGE)
        code_bytes = bytes(code, "utf8")
        tree = parser.parse(code_bytes)
        
        functions = []
        classes = []
        imports = []
        
        def traverse(node):
            if node.type == 'function_definition':
                functions.append(self._parse_function(node, code_bytes))
            elif node.type in ('class_specifier', 'struct_specifier'):
                classes.append(self._parse_class(node, code_bytes))
            elif node.type == 'preproc_include':
                imp = self._parse_import(node, code_bytes)
                if imp:
                    imports.append(imp)
            for child in node.named_children:
                traverse(child)

        traverse(tree.root_node)

        return ASTMetadata(
            language="cpp",
            imports=imports,
            classes=classes,
            functions=functions
        )

# Register automatically on import
ASTBuilderFactory.register_parser(CppParser())
