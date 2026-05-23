// Shared types used by frontend pages + components.
// Field names match the Supabase columns and the FastAPI Pydantic models.

export type SourceType = "github" | "website" | "akaunting_demo";

export type ProjectStatus =
  | "pending"
  | "scanning"
  | "reviewing"
  | "generating"
  | "deployed"
  | "failed";

export type ScanStep =
  | "fetching_source"
  | "classifying"
  | "extracting_actions"
  | "designing_tools"
  | "complete"
  | "failed";

export type FetchProgress = { fetched: number; total: number };

export type ContentType =
  | "application/json"
  | "application/x-www-form-urlencoded";

export type AuthType =
  | "basic"
  | "bearer"
  | "api_key_header"
  | "api_key_query"
  | "none";

export type AuthCredentials = {
  username?: string;
  password?: string;
  token?: string;
  key_name?: string;
  key_value?: string;
};

export type Classification = {
  type: string;
  confidence: number;
  signals: string[];
};

export type JsonSchemaProperty = {
  type?: string;
  description?: string;
  enum?: (string | number)[];
  items?: JsonSchemaProperty;
  properties?: Record<string, JsonSchemaProperty>;
  required?: string[];
};

export type JsonSchema = {
  type: string;
  properties?: Record<string, JsonSchemaProperty>;
  required?: string[];
};

export type DetectedAction = {
  name: string;
  description: string;
  http_method: string;
  path: string | null;
  inputs: { name: string; type: string; description: string }[];
  output_description: string;
  is_write: boolean;
  requires_auth: boolean;
  content_type: ContentType;
  source_file: string;
  confidence: number;
};

export type ProposedTool = {
  name: string;
  description: string;
  inputSchema: JsonSchema;
  is_write: boolean;
  source_action: string[];
};

export type ConfirmedTool = ProposedTool & { enabled: boolean };

export type ToolEndpoint = {
  path: string;
  method: string;
  content_type: ContentType;
  requires_auth: boolean;
};

export type BackendConfig = {
  api_base: string;
  auth_type: AuthType;
  auth_credentials: AuthCredentials;
  tool_endpoints: Record<string, ToolEndpoint>;
};

export type ToolTestResult = {
  pass: boolean;
  status?: number;
  snippet?: string;
  error?: string;
  tested_at: string;
};

export type ToolTestResults = Record<string, ToolTestResult>;

export type Project = {
  id: string;
  created_at: string;
  source_url: string;
  source_type: SourceType;
  status: ProjectStatus;
  classification: Classification | null;
  detected_actions: DetectedAction[] | null;
  proposed_tools: ProposedTool[] | null;
  confirmed_tools: ConfirmedTool[] | null;
  generated_code: string | null;
  mcp_url: string | null;
  error: string | null;
  current_step: ScanStep | null;
  fetch_progress: FetchProgress | null;
  backend_config: BackendConfig | null;
  tool_test_results: ToolTestResults | null;
};
