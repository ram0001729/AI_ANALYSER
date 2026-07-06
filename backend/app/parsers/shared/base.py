from abc import ABC, abstractmethod
from app.schemas.domain import ASTMetadata

class Parser(ABC):
    @property
    @abstractmethod
    def language(self) -> str:
        """Name of the parsed language"""
        pass

    @abstractmethod
    def parse(self, code: str) -> ASTMetadata:
        """Parse the raw code into a structured ASTMetadata object"""
        pass

class ASTBuilderFactory:
    _parsers = {}

    @classmethod
    def register_parser(cls, parser: Parser):
        cls._parsers[parser.language.lower()] = parser

    @classmethod
    def get_parser(cls, language: str) -> Parser:
        language_key = language.lower()
        if language_key not in cls._parsers:
            raise ValueError(f"No AST parser registered for language: {language}")
        return cls._parsers[language_key]
