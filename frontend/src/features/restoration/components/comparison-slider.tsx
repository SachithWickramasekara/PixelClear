import { useState } from "react"

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"

type ComparisonSliderProps = {
  beforeImageUrl: string
  afterImageUrl: string
}

export function ComparisonSlider({
  beforeImageUrl,
  afterImageUrl,
}: ComparisonSliderProps) {
  const [position, setPosition] = useState(50)

  return (
    <Card className="gap-4">
      <CardHeader>
        <CardTitle className="text-lg">Before / After</CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        <div className="relative mx-auto w-full max-w-5xl aspect-[16/9] overflow-hidden rounded-xl border border-border/70 bg-muted">
          <img
            src={afterImageUrl}
            alt="Restored"
            className="absolute inset-0 h-full w-full object-cover"
            draggable={false}
          />
          <div
            className="absolute inset-0 overflow-hidden"
            style={{ width: `${position}%` }}
          >
            <img
              src={beforeImageUrl}
              alt="Original"
              className="h-full w-full object-cover"
              draggable={false}
            />
          </div>
          <div
            className="absolute inset-y-0 w-0.5 bg-background/90"
            style={{ left: `${position}%` }}
          />
        </div>

        <input
          type="range"
          min={0}
          max={100}
          value={position}
          onChange={(event) => setPosition(Number(event.target.value))}
          className="w-full"
          aria-label="Adjust before and after comparison"
        />
      </CardContent>
    </Card>
  )
}
