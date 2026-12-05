export interface Project {
  id: string;
  title: string;
  slug: string;
  logline: string | null;
  description: string | null;
  genre: string | null;
  visual_style: string;
  aspect_ratio: string;
  status: string;
  version: number;
  created_at: string;
  updated_at: string;
}

export interface RecurringObjectMemory {
  name: string;
  description?: string;
  narrative_significance?: string;
  location_or_owner?: string;
}

export interface ProjectDecisionMemory {
  timestamp: string;
  action: string;
  script_id?: string;
  note: string;
}

export interface ProjectMemory {
  id: string;
  project_id: string;
  creative_direction: string | null;
  cinematic_tone: string | null;
  color_palette: string[];
  lighting_bible: string | null;
  camera_language: string | null;
  visual_references_summary: string[];
  recurring_objects: RecurringObjectMemory[];
  character_identities: Array<Record<string, unknown>>;
  environment_profiles: Array<Record<string, unknown>>;
  previous_decisions: ProjectDecisionMemory[];
  continuity_rules: string[];
  active_skills: string[];
  aesthetic_approved: boolean;
  version: number;
  created_at: string;
  updated_at: string;
}

export interface ProjectDetail extends Project {
  memory: ProjectMemory | null;
  scripts_count: number;
  scenes_count: number;
  approved_scenes_count: number;
  characters_count: number;
  environments_count: number;
}

export interface RevisionHistory {
  id: string;
  project_id: string | null;
  entity_type: string;
  entity_id: string;
  action: string;
  summary: string;
  actor: string;
  version: number;
  snapshot: Record<string, unknown>;
  created_at: string;
}

export interface ScriptItem {
  id: string;
  project_id: string;
  title: string;
  version: number;
  language: string;
  raw_content: string;
  status: string;
  analysis_summary: Record<string, unknown> | null;
  model_used: string | null;
  last_error: string | null;
  created_at: string;
  updated_at: string;
}

export interface AnalysisStage {
  stage: string;
  agent: string;
  label: string;
  status: "pending" | "running" | "completed" | "failed" | string;
  model: string | null;
  tokens: number;
  latency_ms: number | null;
  summary: string | null;
}

export interface AnalysisRun {
  id: string;
  project_id: string;
  script_id: string;
  status: "queued" | "running" | "completed" | "failed" | string;
  current_stage: string;
  current_agent: string;
  progress_percent: number;
  stages: AnalysisStage[];
  model_requested: string | null;
  model_used: string | null;
  total_tokens: number;
  error_code: string | null;
  error_message: string | null;
  created_at: string;
  updated_at: string;
}

export interface ScriptAnalyzeResponse {
  script: ScriptItem;
  analysis_run_id: string | null;
  model_used: string;
  total_tokens: number;
  scenes_created: number;
  characters_synced: number;
  environments_synced: number;
  important_objects: Array<Record<string, unknown>>;
  creative_direction: string | null;
  stages: AnalysisStage[];
  agents_executed: string[];
  skills_applied: string[];
  warnings: string[];
}

export interface CharacterItem {
  id: string;
  project_id: string;
  name: string;
  role: string | null;
  apparent_age: string | null;
  physical_description: string;
  hair_description: string | null;
  wardrobe: string | null;
  accessories: string | null;
  personality_notes: string | null;
  continuity_rules: string | null;
  is_approved: boolean;
  version: number;
  created_at: string;
  updated_at: string;
}

export interface EnvironmentItem {
  id: string;
  project_id: string;
  name: string;
  location_type: string;
  description: string;
  architecture_style: string | null;
  key_props: string | null;
  lighting_notes: string | null;
  time_of_day: string | null;
  weather_atmosphere: string | null;
  color_palette: string | null;
  continuity_rules: string | null;
  is_approved: boolean;
  version: number;
  created_at: string;
  updated_at: string;
}

export interface VisualReferenceItem {
  id: string;
  project_id: string;
  character_id: string | null;
  environment_id: string | null;
  title: string;
  reference_type: string;
  file_path: string | null;
  description: string;
  is_source_of_truth: boolean;
  approved_at: string | null;
  created_at: string;
  updated_at: string;
}

export interface StructuredPrompt {
  main_prompt: string;
  visual_description: string;
  characters: string;
  environment: string;
  action: string;
  camera: string;
  lighting: string;
  movement: string;
  continuity: string;
  negative_constraints: string;
}

export interface SceneItem {
  id: string;
  scene_id: string;
  project_id: string;
  script_id: string;
  scene_number: number;
  slugline: string;
  title: string;
  narrative_summary: string;
  narrative_context: string;
  original_script_excerpt: string | null;
  location: string;
  time_of_day: string;
  emotional_tone: string;
  shot_type: string;
  framing: string;
  lens: string;
  camera_angle: string;
  depth_of_field: string;
  camera_movement: string;
  composition: string;
  character_blocking: string;
  main_action: string;
  action: string;
  secondary_actions: string | null;
  lighting: string;
  color_temperature: string;
  color_palette: string;
  atmosphere: string;
  visual_description: string;
  duration_seconds: number;
  estimated_duration: number;
  transition_in: string;
  transition_out: string;
  continuity_notes: string | null;
  continuity_status: string;
  continuity_warnings: string[];
  confirmed_traits: string[];
  undefined_traits: string[];
  applied_skills: string[];
  compiled_prompt: string | null;
  generation_prompt: string | null;
  negative_prompt: string | null;
  negative_constraints: string | null;
  structured_prompt: StructuredPrompt | null;
  provider_payload_preview: Record<string, unknown> | null;
  approval_status: string;
  director_notes: string | null;
  version: number;
  created_at: string;
  updated_at: string;
  characters: CharacterItem[];
  environments: EnvironmentItem[];
  environment: EnvironmentItem | null;
  references: VisualReferenceItem[];
}

export interface ProviderItem {
  id: string;
  slug: string;
  name: string;
  category: string;
  status: string;
  is_enabled: boolean;
  base_url: string | null;
  capabilities: Record<string, unknown>;
  pricing_notes: string | null;
  documentation_url: string | null;
}

export interface GenerationJobItem {
  id: string;
  project_id: string;
  scene_id: string;
  provider_id: string | null;
  provider_slug: string;
  target_model: string;
  attempt_number: number;
  status: string;
  external_job_id: string | null;
  request_payload: Record<string, unknown>;
  response_metadata: Record<string, unknown> | null;
  error_message: string | null;
  created_at: string;
  updated_at: string;
}

export interface GeneratedAssetItem {
  id: string;
  project_id: string;
  scene_id: string;
  generation_job_id: string;
  asset_type: string;
  file_path: string;
  mime_type: string;
  duration_seconds: number | null;
  resolution: string | null;
  file_size_bytes: number | null;
  is_selected: boolean;
  created_at: string;
  updated_at: string;
}

export interface DashboardMetrics {
  projects_count: number;
  scripts_count: number;
  scenes_count: number;
  approved_scenes_count: number;
  characters_count: number;
  environments_count: number;
  prepared_jobs_count: number;
  generated_assets_count: number;
}

export interface DashboardData {
  metrics: DashboardMetrics;
  recent_projects: Project[];
  recent_activities: RevisionHistory[];
  openrouter_configured: boolean;
  ffmpeg_available: boolean;
}

export interface SystemStatus {
  app_name: string;
  version: string;
  environment: string;
  database_dialect: string;
  storage_path: string;
  openrouter_configured: boolean;
  openrouter_base_url: string;
  openrouter_default_model: string;
  openrouter_timeout_seconds: number;
  openrouter_max_retries: number;
  role_models: Record<string, { model: string; temperature: number; max_tokens: number }>;
  ffmpeg_available: boolean;
  skills_loaded: number;
  video_generation_mode: string;
}

export interface ModelsCatalog {
  openrouter_configured: boolean;
  default_model: string;
  role_models: Record<string, { model: string; temperature: number; max_tokens: number }>;
  available_models: Array<{
    id: string;
    name: string;
    context_length?: number;
    supported_parameters?: string[];
  }>;
}

export interface SkillInfo {
  slug: string;
  name: string;
  version: string;
  description: string;
  file_path: string;
  content: string;
}

export interface AgentInfo {
  order: number;
  slug: string;
  name: string;
  role: string;
  status: string;
  description: string;
  skills_used: string[];
}
