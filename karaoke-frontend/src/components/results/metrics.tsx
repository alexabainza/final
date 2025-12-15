import { BarChart3, TrendingUp, Target } from "lucide-react"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"

interface MetricsCardProps {
  metrics: {
    scoring_mode?: string
    pitch_accuracy: string
    average_pitch_error: string
    pitch_tendency?: string
    melody_correlation?: string
    // Relative mode specific
    direction_accuracy?: string
    interval_correlation?: string
    interval_accuracy?: string
    octave_offset?: string
  }
}

export function MetricsCard({ metrics }: MetricsCardProps) {
  const isRelativeMode = metrics.scoring_mode === 'Relative (Octave-Independent)'

  return (
    <Card className="border-2 shadow-lg">
      <CardHeader>
        <CardTitle className="flex items-center gap-2 text-xl">
          <div className="p-2 bg-primary/10 rounded-lg">
            <BarChart3 className="w-5 h-5 text-primary" />
          </div>
          Detailed Metrics
          {metrics.scoring_mode && (
            <Badge variant={isRelativeMode ? "default" : "outline"} className="ml-auto">
              {isRelativeMode ? (
                <><TrendingUp className="w-3 h-3 mr-1" />Relative Mode</>
              ) : (
                <><Target className="w-3 h-3 mr-1" />Absolute Mode</>
              )}
            </Badge>
          )}
        </CardTitle>
      </CardHeader>
      <CardContent>
        {isRelativeMode ? (
          // Relative Mode Metrics
          <div className="grid md:grid-cols-4 gap-4">
            <div className="text-center p-5 bg-linear-to-br from-primary/10 to-primary/5 rounded-xl border border-primary/10">
              <p className="text-sm text-muted-foreground mb-2 font-medium">Direction Accuracy</p>
              <p className="text-3xl font-bold text-foreground">{metrics.direction_accuracy || 'N/A'}</p>
              <p className="text-xs text-muted-foreground mt-1">Melodic ups/downs</p>
            </div>
            <div className="text-center p-5 bg-linear-to-br from-success/10 to-success/5 rounded-xl border border-success/10">
              <p className="text-sm text-muted-foreground mb-2 font-medium">Interval Correlation</p>
              <p className="text-3xl font-bold text-foreground">{metrics.interval_correlation || 'N/A'}</p>
              <p className="text-xs text-muted-foreground mt-1">Pitch change similarity</p>
            </div>
            <div className="text-center p-5 bg-linear-to-br from-warning/10 to-warning/5 rounded-xl border border-warning/10">
              <p className="text-sm text-muted-foreground mb-2 font-medium">Interval Accuracy</p>
              <p className="text-3xl font-bold text-foreground">{metrics.interval_accuracy || 'N/A'}</p>
              <p className="text-xs text-muted-foreground mt-1">Jump size matching</p>
            </div>
            <div className="text-center p-5 bg-linear-to-br from-chart-2/10 to-chart-2/5 rounded-xl border border-chart-2/10">
              <p className="text-sm text-muted-foreground mb-2 font-medium">Octave Offset</p>
              <p className="text-3xl font-bold text-foreground">{metrics.octave_offset || 'N/A'}</p>
              <p className="text-xs text-muted-foreground mt-1">Your range vs original</p>
            </div>
          </div>
        ) : (
          // Absolute Mode Metrics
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
              <p className="text-3xl font-bold text-foreground">{metrics.pitch_tendency || 'N/A'}</p>
            </div>
            <div className="text-center p-5 bg-linear-to-br from-chart-2/10 to-chart-2/5 rounded-xl border border-chart-2/10">
              <p className="text-sm text-muted-foreground mb-2 font-medium">Melody Match</p>
              <p className="text-3xl font-bold text-foreground">{metrics.melody_correlation || 'N/A'}</p>
            </div>
          </div>
        )}
      </CardContent>
    </Card>
  )
}
