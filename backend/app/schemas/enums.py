from enum import Enum

class AppType(str, Enum):
    WEB_APP = "WEB_APP"
    MOBILE_APP = "MOBILE_APP"
    CLI_TOOL = "CLI_TOOL"
    BACKGROUND_WORKER = "BACKGROUND_WORKER"
    DESKTOP_APP = "DESKTOP_APP"

class HttpMethod(str, Enum):
    GET = "GET"
    POST = "POST"
    PUT = "PUT"
    PATCH = "PATCH"
    DELETE = "DELETE"

class FieldType(str, Enum):
    STRING = "STRING"
    INTEGER = "INTEGER"
    FLOAT = "FLOAT"
    BOOLEAN = "BOOLEAN"
    DATETIME = "DATETIME"
    JSON = "JSON"
    UUID = "UUID"

class RelationshipType(str, Enum):
    ONE_TO_ONE = "ONE_TO_ONE"
    ONE_TO_MANY = "ONE_TO_MANY"
    MANY_TO_MANY = "MANY_TO_MANY"
