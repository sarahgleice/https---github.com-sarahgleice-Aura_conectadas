import type {
  AgentInfo,
  AnalysisRun,
  CharacterItem,
  DashboardData,
  EnvironmentItem,
  GeneratedAssetItem,
  GenerationJobItem,
  ModelsCatalog,
  Project,
  ProjectDetail,
  ProjectMemory,
  ProviderItem,
  RevisionHistory,
  SceneItem,
  ScriptAnalyzeResponse,
  ScriptItem,
  SkillInfo,
  SystemStatus,
  VisualReferenceItem,
} from "@/types/studio";

const API_BASE =
  process.env.NEXT_PUBLIC_API_URL?.replace(/\/$/, "") ?? "http://127.0.0.1:8000/api/v1";

export class ApiError extends Error {
  status: number;
  code?: string;

  constructor(message: string, status: number, code?: string) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.code = code;
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  let response: Response;
  try {
    response = await fetch(`${API_BASE}${path}`, {
      ...init,
      headers: {
        "Content-Type": "application/json",
        ...(init?.headers ?? {}),
      },
      cache: "no-store",
    });
  } catch {
    throw new ApiError(
      "Não foi possível conectar à API do IRA FLOW. Verifique se o backend FastAPI está em execução na porta 8000.",
      0,
      "BACKEND_UNREACHABLE"
    );
  }

  if (response.status === 204) {
    return undefined as T;
  }

  const data = await response.json().catch(() => null);
  if (!response.ok) {
    const detail =
      data && typeof data.detail === "string"
        ? data.detail
        : `Erro HTTP ${response.status} ao acessar ${path}`;
    const code = data && typeof data.code === "string" ? data.code : undefined;
    throw new ApiError(detail, response.status, code);
  }

  return data as T;
}

export const studioApi = {
  getDashboard: () => request<DashboardData>("/dashboard"),
  getSystemStatus: () => request<SystemStatus>("/system/status"),
  getModelsCatalog: () => request<ModelsCatalog>("/models"),
  getSkills: () => request<SkillInfo[]>("/skills"),
  getAgents: () => request<AgentInfo[]>("/agents"),

  // Projects & Visual Memory
  listProjects: () => request<Project[]>("/projects"),
  getProject: (id: string) => request<ProjectDetail>(`/projects/${id}`),
  createProject: (body: {
    title: string;
    logline?: string;
    description?: string;
    genre?: string;
    visual_style?: string;
    aspect_ratio?: string;
  }) => request<Project>("/projects", { method: "POST", body: JSON.stringify(body) }),
  updateProject: (id: string, body: Partial<Project>) =>
    request<Project>(`/projects/${id}`, { method: "PATCH", body: JSON.stringify(body) }),
  deleteProject: (id: string) => request<void>(`/projects/${id}`, { method: "DELETE" }),
  getProjectMemory: (id: string) => request<ProjectMemory>(`/projects/${id}/memory`),
  approveProjectMemory: (id: string, approved: boolean, decision_note?: string) =>
    request<ProjectMemory>(`/projects/${id}/memory/approve`, {
      method: "POST",
      body: JSON.stringify({ approved, decision_note }),
    }),
  getProjectHistory: (id: string) => request<RevisionHistory[]>(`/projects/${id}/history`),

  // Scripts & Analysis Runs
  listScripts: (projectId?: string) =>
    request<ScriptItem[]>(projectId ? `/scripts?project_id=${projectId}` : "/scripts"),
  createScript: (body: {
    project_id: string;
    title: string;
    language?: string;
    raw_content: string;
  }) => request<ScriptItem>("/scripts", { method: "POST", body: JSON.stringify(body) }),
  deleteScript: (id: string) => request<void>(`/scripts/${id}`, { method: "DELETE" }),
  analyzeScript: (
    scriptId: string,
    body?: { model_override?: string; replace_existing_scenes?: boolean }
  ) =>
    request<ScriptAnalyzeResponse>(`/scripts/${scriptId}/analyze`, {
      method: "POST",
      body: JSON.stringify(body ?? {}),
    }),
  analyzeScriptAsync: (
    scriptId: string,
    body?: { model_override?: string; replace_existing_scenes?: boolean }
  ) =>
    request<AnalysisRun>(`/scripts/${scriptId}/analyze-async`, {
      method: "POST",
      body: JSON.stringify(body ?? {}),
    }),
  getAnalysisRun: (runId: string) => request<AnalysisRun>(`/scripts/runs/${runId}`),
  getLatestAnalysisRun: (scriptId: string) =>
    request<AnalysisRun>(`/scripts/${scriptId}/runs/latest`),

  // Scenes / Storyboard
  listScenes: (projectId?: string, scriptId?: string) => {
    const params = new URLSearchParams();
    if (projectId) params.set("project_id", projectId);
    if (scriptId) params.set("script_id", scriptId);
    const qs = params.toString();
    return request<SceneItem[]>(qs ? `/scenes?${qs}` : "/scenes");
  },
  updateScene: (sceneId: string, body: Record<string, unknown>) =>
    request<SceneItem>(`/scenes/${sceneId}`, { method: "PATCH", body: JSON.stringify(body) }),
  compileScenePrompt: (sceneId: string) =>
    request<SceneItem>(`/scenes/${sceneId}/compile-prompt`, { method: "POST" }),
  reinterpretScene: (
    sceneId: string,
    body?: { director_guidance?: string; model_override?: string }
  ) =>
    request<SceneItem>(`/scenes/${sceneId}/reinterpret`, {
      method: "POST",
      body: JSON.stringify(body ?? {}),
    }),
  approveScene: (
    sceneId: string,
    action: "approve" | "reject" | "request_revision",
    director_notes?: string
  ) =>
    request<SceneItem>(`/scenes/${sceneId}/approve`, {
      method: "POST",
      body: JSON.stringify({ action, director_notes }),
    }),

  // Bibles & References
  listCharacters: (projectId?: string) =>
    request<CharacterItem[]>(projectId ? `/characters?project_id=${projectId}` : "/characters"),
  createCharacter: (body: Record<string, unknown>) =>
    request<CharacterItem>("/characters", { method: "POST", body: JSON.stringify(body) }),
  updateCharacter: (id: string, body: Record<string, unknown>) =>
    request<CharacterItem>(`/characters/${id}`, { method: "PATCH", body: JSON.stringify(body) }),
  deleteCharacter: (id: string) => request<void>(`/characters/${id}`, { method: "DELETE" }),

  listEnvironments: (projectId?: string) =>
    request<EnvironmentItem[]>(projectId ? `/environments?project_id=${projectId}` : "/environments"),
  createEnvironment: (body: Record<string, unknown>) =>
    request<EnvironmentItem>("/environments", { method: "POST", body: JSON.stringify(body) }),
  updateEnvironment: (id: string, body: Record<string, unknown>) =>
    request<EnvironmentItem>(`/environments/${id}`, { method: "PATCH", body: JSON.stringify(body) }),
  deleteEnvironment: (id: string) => request<void>(`/environments/${id}`, { method: "DELETE" }),

  listReferences: (projectId?: string) =>
    request<VisualReferenceItem[]>(projectId ? `/references?project_id=${projectId}` : "/references"),
  createReference: (body: Record<string, unknown>) =>
    request<VisualReferenceItem>("/references", { method: "POST", body: JSON.stringify(body) }),

  // Generation & Library
  listProviders: () => request<ProviderItem[]>("/providers"),
  listGenerationJobs: (projectId?: string) =>
    request<GenerationJobItem[]>(projectId ? `/generations?project_id=${projectId}` : "/generations"),
  prepareGeneration: (body: {
    scene_id: string;
    provider_slug?: string;
    target_model?: string;
    aspect_ratio?: string;
    resolution?: string;
    generate_audio?: boolean;
  }) => request<GenerationJobItem>("/generations/prepare", { method: "POST", body: JSON.stringify(body) }),
  listLibraryAssets: (projectId?: string) =>
    request<GeneratedAssetItem[]>(projectId ? `/library/assets?project_id=${projectId}` : "/library/assets"),
};
