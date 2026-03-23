import { motion } from "framer-motion"
import { Download, RotateCcw } from "lucide-react"
import { useNavigate } from "react-router-dom"

import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card"
import { taskOptions } from "@/features/restoration/constants"
import { ActionButton } from "@/features/restoration/components/action-button"
import { ComparisonSlider } from "@/features/restoration/components/comparison-slider"
import { ImagePreview } from "@/features/restoration/components/image-preview"
import { MissingImageFallback } from "@/features/restoration/components/missing-image-fallback"
import { useRestorationStore } from "@/features/restoration/store/use-restoration-store"

export function ResultPage() {
  const navigate = useNavigate()

  const uploadedImageUrl = useRestorationStore(
    (state) => state.uploadedImageUrl
  )
  const uploadedFileName = useRestorationStore(
    (state) => state.uploadedFileName
  )
  const restoredImageUrl = useRestorationStore(
    (state) => state.restoredImageUrl
  )
  const selectedTask = useRestorationStore((state) => state.selectedTask)
  const resetSession = useRestorationStore((state) => state.resetSession)

  if (!uploadedImageUrl || !restoredImageUrl || !selectedTask) {
    return (
      <MissingImageFallback message="No restoration result found. Start from upload." />
    )
  }

  const selectedTaskLabel =
    taskOptions.find((option) => option.id === selectedTask)?.title ?? "Unknown"

  const handleMockDownload = () => {
    const anchor = document.createElement("a")
    anchor.href = restoredImageUrl
    anchor.download = `pixelclear-restored-${uploadedFileName ?? "image"}`
    anchor.click()
  }

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.35 }}
      className="mx-auto w-full max-w-6xl space-y-6"
    >
      <Card>
        <CardHeader>
          <CardTitle>Restoration Complete</CardTitle>
          <CardDescription>
            Task applied:{" "}
            <span className="font-medium">{selectedTaskLabel}</span>
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-6">
          <div className="grid gap-4 md:grid-cols-2">
            <ImagePreview imageUrl={uploadedImageUrl} title="Original" />
            <ImagePreview imageUrl={restoredImageUrl} title="Restored" />
          </div>

          <ComparisonSlider
            beforeImageUrl={uploadedImageUrl}
            afterImageUrl={restoredImageUrl}
          />

          <div className="flex flex-col gap-3 sm:flex-row">
            <ActionButton
              type="button"
              className="flex-1"
              onClick={handleMockDownload}
            >
              <Download className="size-4" />
              Download Image
            </ActionButton>
            <ActionButton
              type="button"
              variant="outline"
              className="flex-1"
              onClick={() => {
                resetSession()
                navigate("/upload")
              }}
            >
              <RotateCcw className="size-4" />
              Restore Another Image
            </ActionButton>
          </div>
        </CardContent>
      </Card>
    </motion.div>
  )
}
