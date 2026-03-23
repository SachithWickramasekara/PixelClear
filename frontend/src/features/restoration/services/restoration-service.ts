import type { RestorationTask } from "@/features/restoration/types"

export type RestorationProgress = {
  progress: number
  message: string
}

export type RestoreImageParams = {
  imageFile: File
  task: RestorationTask
  onProgress?: (update: RestorationProgress) => void
}

export type RestoreImageResult = {
  restoredImageUrl: string
  task: RestorationTask
  completedAt: string
  metrics?: Record<string, unknown>
}

export interface RestorationService {
  restoreImage: (params: RestoreImageParams) => Promise<RestoreImageResult>
}

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL?.toString().trim() || "http://localhost:5000"

const endpointByTask: Record<RestorationTask, string> = {
  deblurring: "/api/restore/deblur",
  denoising: "/api/restore/denoise",
}

function requireBackendSuccess(data: unknown): asserts data is {
  success: true
  outputUrl: string
  metrics?: Record<string, unknown>
} {
  if (
    typeof data !== "object" ||
    data === null ||
    !("success" in data) ||
    (data as { success?: unknown }).success !== true
  ) {
    throw new Error("Restoration failed")
  }

  if (!("outputUrl" in data) || typeof (data as { outputUrl?: unknown }).outputUrl !== "string") {
    throw new Error("Backend response missing outputUrl")
  }
}

export const restorationService: RestorationService = {
  async restoreImage({ imageFile, task, onProgress }) {
    const endpoint = endpointByTask[task]
    const url = `${API_BASE_URL}${endpoint}`

    onProgress?.({ progress: 12, message: "Processing image..." })

    const form = new FormData()
    form.append("image", imageFile)

    onProgress?.({
      progress: 48,
      message:
        task === "deblurring"
          ? "Applying deblurring model..."
          : "Applying denoising model...",
    })

    const res = await fetch(url, {
      method: "POST",
      body: form,
    })

    let data: unknown = null
    try {
      data = await res.json()
    } catch {
      data = null
    }

    if (!res.ok) {
      const msg =
        typeof (data as { message?: unknown } | null)?.message === "string"
          ? ((data as { message: string }).message as string)
          : `Backend request failed (${res.status})`
      throw new Error(msg)
    }

    requireBackendSuccess(data)

    onProgress?.({ progress: 100, message: "Finalizing output..." })

    return {
      restoredImageUrl: data.outputUrl,
      task,
      completedAt: new Date().toISOString(),
      metrics: data.metrics,
    }
  },
}
