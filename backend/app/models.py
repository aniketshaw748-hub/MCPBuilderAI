"""Pydantic models — wire shapes for Supabase rows + route request/response bodies."""

from __future__ import annotations

from typing import Any, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field

# --- enums -------------------------------------------------------------------

SourceType = Literal["github", "website", "akaunting_demo"]

ProjectStatus = Literal[
    "pending", "scanning", "reviewing", "generating", "deployed", "failed"
]

ScanStep = Literal[
    "fetching_source",
    "classifying",
    "extracting_actions",
    "designing_tools",
    "complete",
    "failed",
]

ContentType = Literal["application/json", "application/x-www-form-urlencoded"]

AuthType = Literal[
    "basic", "bearer", "api_key_header", "api_key_query", "none"
]

# --- scan progress -----------------------------------------------------------


class FetchProgress(BaseModel):
    fetched: int
    total: int


class Classification(BaseModel):
    type: str
    confidence: float = 0.0
    signals: list[str] = Field(default_factory=list)


# --- scanner output ----------------------------------------------------------


class ActionInput(BaseModel):
    name: str
    type: str = ""
    description: str = ""


class DetectedAction(BaseModel):
    name: str
    description: str = ""
    http_method: str = "GET"
    path: Optional[str] = None
    inputs: list[ActionInput] = Field(default_factory=list)
    output_description: str = ""
    is_write: bool = False
    requires_auth: bool = False
    content_type: ContentType = "application/json"
    source_file: str = ""
    confidence: float = 0.0


# --- JSON schema (tool input) ------------------------------------------------


class JsonSchemaProperty(BaseModel):
    model_config = ConfigDict(extra="allow")

    type: Optional[str] = None
    description: Optional[str] = None
    enum: Optional[list[Any]] = None
    items: Optional["JsonSchemaProperty"] = None
    properties: Optional[dict[str, "JsonSchemaProperty"]] = None
    required: Optional[list[str]] = None


class JsonSchema(BaseModel):
    type: str = "object"
    properties: dict[str, JsonSchemaProperty] = Field(default_factory=dict)
    required: list[str] = Field(default_factory=list)


# --- MCP tools ---------------------------------------------------------------


class ProposedTool(BaseModel):
    # camelCase to match the MCP spec on the wire (inputSchema)
    model_config = ConfigDict(populate_by_name=True)

    name: str
    description: str = ""
    inputSchema: JsonSchema = Field(default_factory=JsonSchema)
    is_write: bool = False
    source_action: list[str] = Field(default_factory=list)


class ConfirmedTool(ProposedTool):
    enabled: bool = True


# --- backend wiring ----------------------------------------------------------


class AuthCredentials(BaseModel):
    model_config = ConfigDict(extra="allow")

    username: Optional[str] = None
    password: Optional[str] = None
    token: Optional[str] = None
    key_name: Optional[str] = None
    key_value: Optional[str] = None


class ToolEndpoint(BaseModel):
    path: str
    method: str = "GET"
    content_type: ContentType = "application/json"
    requires_auth: bool = True


class BackendConfig(BaseModel):
    api_base: str
    auth_type: AuthType
    # TODO(v2): encrypt credentials at rest (Supabase Vault).
    auth_credentials: AuthCredentials = Field(default_factory=AuthCredentials)
    tool_endpoints: dict[str, ToolEndpoint] = Field(default_factory=dict)


class ToolTestResult(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    pass_: bool = Field(alias="pass")
    status: Optional[int] = None
    snippet: Optional[str] = None
    error: Optional[str] = None
    tested_at: str


# --- persisted project row ---------------------------------------------------


class ProjectRecord(BaseModel):
    model_config = ConfigDict(extra="allow")

    id: str
    created_at: str
    source_url: str
    source_type: SourceType
    status: ProjectStatus
    classification: Optional[Classification] = None
    detected_actions: Optional[list[DetectedAction]] = None
    proposed_tools: Optional[list[ProposedTool]] = None
    confirmed_tools: Optional[list[ConfirmedTool]] = None
    generated_code: Optional[str] = None
    mcp_url: Optional[str] = None
    error: Optional[str] = None
    current_step: Optional[ScanStep] = None
    fetch_progress: Optional[FetchProgress] = None
    backend_config: Optional[BackendConfig] = None
    tool_test_results: Optional[dict[str, ToolTestResult]] = None


# --- request / response bodies (Phase 5 routes) ------------------------------


class ScanRequest(BaseModel):
    sourceUrl: str


class ScanCreateResponse(BaseModel):
    projectId: str


class GenerateToolsRequest(BaseModel):
    projectId: str


class GenerateToolsResponse(BaseModel):
    tools: list[ProposedTool]


class ConfirmedToolsRequest(BaseModel):
    projectId: str
    confirmedTools: list[ConfirmedTool]


class TestConnectionRequest(BaseModel):
    projectId: str
    apiBase: str
    authType: AuthType
    credentials: AuthCredentials = Field(default_factory=AuthCredentials)


class TestConnectionResponse(BaseModel):
    ok: bool
    status: Optional[int] = None
    error: Optional[str] = None


class TestToolsRequest(BaseModel):
    projectId: str
    toolEndpoints: dict[str, ToolEndpoint]


class TestToolsResponse(BaseModel):
    results: dict[str, ToolTestResult]


class GenerateMcpRequest(BaseModel):
    projectId: str
    confirmedTools: Optional[list[ConfirmedTool]] = None


class GenerateMcpResponse(BaseModel):
    code: str


class DeployRequest(BaseModel):
    projectId: str


class DeployResponse(BaseModel):
    mcpUrl: str


class OkResponse(BaseModel):
    ok: bool = True


JsonSchemaProperty.model_rebuild()
