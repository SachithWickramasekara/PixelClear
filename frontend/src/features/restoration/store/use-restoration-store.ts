import { create } from "zustand"

import type { RestorationTask } from "@/features/restoration/types"
import { restorationService } from "@/features/restoration/services/restoration-service"

const SUPPORTED_MIME_TYPES = ["image/jpeg", "image/png", "image/webp"]

function isBlobUrl(url: string | null) {
  return Boolean(url && url.startsWith("blob:"))
}

type RestorationState = {
  uploadedImageUrl: string | null
  uploadedFile: File | null
  uploadedFileName: string | null
  selectedTask: RestorationTask | null
  restoredImageUrl: string | null
  progress: number
  processingMessage: string
  isProcessing: boolean
  error: string | null
  setUploadedFile: (file: File) => boolean
  setSelectedTask: (task: RestorationTask) => void
  clearError: () => void
  startProcessing: () => Promise<boolean>
  resetSession: () => void
}

const initialState = {
  uploadedImageUrl: null,
  uploadedFile: null,
  uploadedFileName: null,
  selectedTask: null,
  restoredImageUrl: null,
  progress: 0,
  processingMessage: "",
  isProcessing: false,
  error: null,
}

export const useRestorationStore = create<RestorationState>((set, get) => ({
  ...initialState,
  setUploadedFile: (file) => {
    if (!SUPPORTED_MIME_TYPES.includes(file.type)) {
      set({ error: "Unsupported file type. Please upload JPG, PNG, or WEBP." })
      return false
    }

    const previousImageUrl = get().uploadedImageUrl
    if (isBlobUrl(previousImageUrl)) {
      URL.revokeObjectURL(previousImageUrl)
    }

    const imageUrl = URL.createObjectURL(file)
    set({
      uploadedImageUrl: imageUrl,
      uploadedFile: file,
      uploadedFileName: file.name,
      restoredImageUrl: null,
      selectedTask: null,
      progress: 0,
      processingMessage: "",
      isProcessing: false,
      error: null,
    })

    return true
  },
  setSelectedTask: (task) => {
    set({ selectedTask: task, error: null })
  },
  clearError: () => {
    set({ error: null })
  },
  startProcessing: async () => {
    const { uploadedFile, selectedTask } = get()

    if (!uploadedFile || !selectedTask) {
      set({
        error: "Upload an image and choose a task before starting restoration.",
      })
      return false
    }

    set({
      isProcessing: true,
      error: null,
      progress: 12,
      processingMessage: "Processing image...",
    })
    try {
      const result = await restorationService.restoreImage({
        imageFile: uploadedFile,
        task: selectedTask,
        onProgress: (update) => {
          set({
            progress: update.progress,
            processingMessage: update.message,
          })
        },
      })

      set({
        restoredImageUrl: result.restoredImageUrl,
        isProcessing: false,
      })

      return true
    } catch (e) {
      const msg =
        e instanceof Error ? e.message : "Restoration failed. Please try again."
      set({
        error: msg,
        isProcessing: false,
        progress: 0,
        processingMessage: "",
      })
      return false
    }
  },
  resetSession: () => {
    const { uploadedImageUrl, restoredImageUrl } = get()

    if (isBlobUrl(uploadedImageUrl)) {
      URL.revokeObjectURL(uploadedImageUrl)
    }
    if (isBlobUrl(restoredImageUrl)) {
      URL.revokeObjectURL(restoredImageUrl)
    }

    set(initialState)
  },
}))
