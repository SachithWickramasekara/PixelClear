import { motion } from "framer-motion"
import {
  ArrowRight,
  Cpu,
  Layers3,
  ScanLine,
  Sparkles,
  WandSparkles,
} from "lucide-react"
import { useNavigate } from "react-router-dom"

import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card"
import { ActionButton } from "@/features/restoration/components/action-button"

const featurePoints = [
  "Dual-model pipeline for deblurring and denoising",
  "Detail-aware restoration that protects edges and textures",
  "Lightweight architecture suitable for constrained devices",
  "Modular, user-friendly workflow for everyday use",
]

const heroStats = [
  { label: "Models", value: "2", icon: Layers3 },
  { label: "Primary Tasks", value: "Deblur + Denoise", icon: ScanLine },
  { label: "Design Focus", value: "Efficiency", icon: Cpu },
]

export function LandingPage() {
  const navigate = useNavigate()

  return (
    <div className="mx-auto w-full max-w-6xl space-y-8">
      <section className="grid items-center gap-8 lg:grid-cols-[1.05fr_0.95fr]">
        <motion.div
          initial={{ opacity: 0, y: 24 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.45 }}
          className="space-y-6"
        >
          <p className="inline-flex items-center gap-2 rounded-full border border-border/70 bg-background/70 px-3 py-1 text-xs tracking-wide text-muted-foreground uppercase">
            <WandSparkles className="size-3.5" />
            AI Restoration Demo
          </p>

          <h1 className="text-4xl font-semibold tracking-tight text-balance sm:text-5xl lg:text-6xl">
            PixelClear
            <span className="mt-2 block bg-[linear-gradient(90deg,#d97706,#0ea5e9)] bg-clip-text text-2xl text-transparent sm:text-3xl">
              Lightweight Image Restoration
            </span>
          </h1>

          <p className="max-w-2xl text-base text-pretty text-foreground/80 sm:text-lg dark:text-foreground/90">
            PixelClear is a lightweight image restoration system designed to
            improve degraded images affected by blur and noise. It uses two
            specialized deep learning models to restore clarity while preserving
            key visual details such as edges and textures.
          </p>

          <p className="max-w-2xl text-sm text-pretty text-foreground/75 sm:text-base dark:text-foreground/85">
            Built with efficiency in mind, the framework is suitable for
            resource-limited devices. By combining deep learning with a modular
            design, PixelClear offers a practical and user-friendly way to
            enhance image quality in everyday applications.
          </p>

          <div className="flex flex-wrap items-center gap-3">
            <ActionButton
              type="button"
              size="lg"
              className="h-11"
              onClick={() => navigate("/upload")}
            >
              Start Restoration
              <ArrowRight className="size-4" />
            </ActionButton>
            <ActionButton
              type="button"
              variant="outline"
              size="lg"
              className="h-11"
              onClick={() => navigate("/task")}
            >
              View Tasks
            </ActionButton>
          </div>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, scale: 0.95 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ duration: 0.45, delay: 0.1 }}
        >
          <Card className="overflow-hidden border-border/70 bg-[linear-gradient(160deg,rgba(255,255,255,0.9),rgba(255,255,255,0.78))] dark:bg-[linear-gradient(160deg,rgba(22,27,34,0.9),rgba(17,22,30,0.88))]">
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Sparkles className="size-4 text-primary" />
                Before & After Preview
              </CardTitle>
              <CardDescription className="text-foreground/70 dark:text-foreground/80">
                Static sample visualization of degraded versus restored output.
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="grid gap-3 sm:grid-cols-2">
                <div className="overflow-hidden rounded-xl border border-border/70 bg-muted/30">
                  <p className="border-b border-border/70 px-3 py-2 text-xs font-medium text-muted-foreground uppercase">
                    Before
                  </p>
                  <div className="relative aspect-[4/3] p-3">
                    <img
                      src="/vite.svg"
                      alt="Before restoration sample"
                      className="h-full w-full rounded-md object-contain opacity-70 blur-[1.8px] saturate-50"
                    />
                  </div>
                </div>

                <div className="overflow-hidden rounded-xl border border-border/70 bg-muted/30">
                  <p className="border-b border-border/70 px-3 py-2 text-xs font-medium text-muted-foreground uppercase">
                    After
                  </p>
                  <div className="relative aspect-[4/3] p-3">
                    <img
                      src="/vite.svg"
                      alt="After restoration sample"
                      className="h-full w-full rounded-md object-contain saturate-110"
                    />
                  </div>
                </div>
              </div>

              <div className="grid grid-cols-2 gap-2 text-xs text-muted-foreground sm:grid-cols-4">
                {featurePoints.map((point, index) => (
                  <motion.div
                    key={point}
                    initial={{ opacity: 0, y: 6 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ duration: 0.35, delay: 0.15 + index * 0.07 }}
                    className="rounded-md border border-border/70 bg-background/60 px-2 py-1.5"
                  >
                    {point.split(" ").slice(0, 3).join(" ")}
                  </motion.div>
                ))}
              </div>
            </CardContent>
          </Card>
        </motion.div>
      </section>

      <section className="grid gap-3 sm:grid-cols-3">
        {heroStats.map((stat, index) => (
          <motion.div
            key={stat.label}
            initial={{ opacity: 0, y: 12 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.35, delay: 0.08 * index }}
          >
            <Card className="gap-3 border-border/70 py-4">
              <CardContent className="flex items-center gap-3 px-4">
                <span className="rounded-md bg-primary/10 p-2 text-primary">
                  <stat.icon className="size-4" />
                </span>
                <div>
                  <p className="text-sm text-muted-foreground">{stat.label}</p>
                  <p className="text-sm font-semibold text-foreground">
                    {stat.value}
                  </p>
                </div>
              </CardContent>
            </Card>
          </motion.div>
        ))}
      </section>
    </div>
  )
}
