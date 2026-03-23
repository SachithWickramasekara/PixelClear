export type RestorationTask = "deblurring" | "denoising"

export type TaskOption = {
  id: RestorationTask
  title: string
  description: string
}
