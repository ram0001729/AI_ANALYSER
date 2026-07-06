import tree_sitter_python as tspython
from tree_sitter import Language, Parser as TSParser
from app.parsers.shared.base import Parser, ASTBuilderFactory
from app.schemas.domain import ASTMetadata, ClassInfo, FunctionInfo, ImportInfo

PY_LANGUAGE = Language(tspython.language())

class PythonParser(Parser):
    @property
    def language(self) -> str:
        return "python"

    def _extract_docstring(self, node, code_bytes) -> str | None:
        if node.type == 'expression_statement':
            child = node.named_children[0]
            if child.type == 'string':
                return child.text.decode('utf8').strip('\'"')
        return None

    def _parse_function(self, node, code_bytes) -> FunctionInfo:
        name_node = node.child_by_field_name('name')
        name = name_node.text.decode('utf8') if name_node else "anonymous"
        
        params_node = node.child_by_field_name('parameters')
        parameters = []
        if params_node:
            for child in params_node.named_children:
                if child.type == 'identifier':
                    parameters.append(child.text.decode('utf8'))
        
        # Simple docstring extraction (first statement if string)
        docstring = None
        body_node = node.child_by_field_name('body')
        if body_node and body_node.named_children:
            first_stmt = body_node.named_children[0]
            docstring = self._extract_docstring(first_stmt, code_bytes)

        return FunctionInfo(
            name=name,
            start_line=node.start_point[0] + 1,
            end_line=node.end_point[0] + 1,
            parameters=parameters,
            docstring=docstring,
            complexity=1 # Will be populated by Radon later
        )

    def _parse_class(self, node, code_bytes) -> ClassInfo:
        name_node = node.child_by_field_name('name')
        name = name_node.text.decode('utf8') if name_node else "anonymous"
        
        base_classes = []
        superclasses = node.child_by_field_name('superclasses')
        if superclasses:
            for child in superclasses.named_children:
                base_classes.append(child.text.decode('utf8'))
                
        methods = []
        docstring = None
        body_node = node.child_by_field_name('body')
        if body_node:
            for child in body_node.named_children:
                if child.type == 'function_definition':
                    methods.append(self._parse_function(child, code_bytes))
                elif child.type == 'expression_statement' and docstring is None:
                    docstring = self._extract_docstring(child, code_bytes)

        return ClassInfo(
            name=name,
            base_classes=base_classes,
            methods=methods,
            docstring=docstring
        )

    def _parse_import(self, node, code_bytes) -> ImportInfo | None:
        # Simplistic import parsing for demonstration
        if node.type == 'import_statement':
            for child in node.named_children:
                if child.type == 'dotted_name':
                    return ImportInfo(module=child.text.decode('utf8'))
        elif node.type == 'import_from_statement':
            module_name = node.child_by_field_name('module_name')
            if module_name:
                return ImportInfo(module=module_name.text.decode('utf8'))
        return None

    def parse(self, code: str) -> ASTMetadata:
        parser = TSParser(PY_LANGUAGE)
        code_bytes = bytes(code, "utf8")
        tree = parser.parse(code_bytes)
        
        functions = []
        classes = []
        imports = []
        
        for node in tree.root_node.named_children:
            if node.type == 'function_definition':
                functions.append(self._parse_function(node, code_bytes))
            elif node.type == 'class_definition':
                classes.append(self._parse_class(node, code_bytes))
            elif node.type in ('import_statement', 'import_from_statement'):
                imp = self._parse_import(node, code_bytes)
                if imp:
                    imports.append(imp)
                    
        return ASTMetadata(
            language="python",
            imports=imports,
            classes=classes,
            functions=functions
        )

# Register automatically on import
ASTBuilderFactory.register_parser(PythonParser())
