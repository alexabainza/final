import { BarChart3 } from "lucide-react"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"

interface MetricsCardProps {
  metrics: {
    pitch_accuracy: string
    average_pitch_error: string
    pitch_tendency: string
    melody_correlation: string
  }
}

export function MetricsCard({ metrics }: MetricsCardProps) {
  return (
    <Card className="border-2 shadow-lg">
      <CardHeader>
        <CardTitle className="flex items-center gap-2 text-xl">
          <div className="p-2 bg-primary/10 rounded-lg">
            <BarChart3 className="w-5 h-5 text-primary" />
          </div>
          Detailed Metrics
        </CardTitle>
      </CardHeader>
      <CardContent>
        <div className="grid md:grid-cols-4 gap-4">
          <div className="text-center p-5 bg-linear-to-br from-primary/10 to-primary/5 rounded-xl border border-primary/10">
            <p className="text-sm text-muted-foreground mb-2 font-medium">Pitch Accuracy</p>
            <p className="text-3xl font-bold text-foreground">{metrics.pitch_accuracy}</p>
          </div>
          <div className="text-center p-5 bg-linear-to-br from-success/10 to-success/5 rounded-xl border border-success/10">
            <p className="text-sm text-muted-foreground mb-2 font-medium">Average Error</p>
            <p className="text-3xl font-bold text-foreground">{metrics.average_pitch_error}</p>
          </div>
          <div className="text-center p-5 bg-linear-to-br from-warning/10 to-warning/5 rounded-xl border border-warning/10">
            <p className="text-sm text-muted-foreground mb-2 font-medium">Tendency</p>
            <p className="text-3xl font-bold text-foreground">{metrics.pitch_tendency}</p>
          </div>
          <div className="text-center p-5 bg-linear-to-br from-chart-2/10 to-chart-2/5 rounded-xl border border-chart-2/10">
            <p className="text-sm text-muted-foreground mb-2 font-medium">Melody Match</p>
            <p className="text-3xl font-bold text-foreground">{metrics.melody_correlation}</p>
          </div>
        </div>
      </CardContent>
    </Card>
  )
}
