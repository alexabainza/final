import { Badge } from "@/components/ui/badge"
import { Card, CardContent } from "@/components/ui/card"

interface ScoreCardProps {
  performanceLevel: string
  overallScore: string
  overallAssessment: string
}

const getPerformanceLevelStyles = (level: string) => {
  const styles: Record<string, { className: string; image: string }> = {
    Expert: {
      className: "bg-chart-2 text-white border-chart-2/20",
      image: "/levels/expert.png",
    },
    Advanced: {
      className: "bg-primary text-primary-foreground border-primary/20",
      image: "/levels/advanced.png",
    },
    Intermediate: {
      className: "bg-success text-success-foreground border-success/20",
      image: "/levels/intermediate.jpeg",
    },
    Beginner: {
      className: "bg-warning text-warning-foreground border-warning/20",
      image: "/levels/beginner.jpeg",
    },
    Novice: {
      className: "bg-chart-4 text-foreground border-chart-4/20",
      image: "/levels/novice.jpeg",
    },
  }
  return (
    styles[level] || {
      className: "bg-muted text-foreground",
      image: "/levels/intermediate.jpeg",
    }
  )
}

export function ScoreCard({ performanceLevel, overallScore, overallAssessment }: ScoreCardProps) {
  const levelStyles = getPerformanceLevelStyles(performanceLevel)

  return (
    <Card className="border-2 shadow-xl bg-linear-to-br from-primary/5 via-card to-chart-2/5 overflow-hidden">
      <CardContent className="flex flex-row gap-3 items-center justify-between p-0">
        <div className="relative h-full overflow-hidden">
          <img
            src={levelStyles.image || "/hero.png"}
            alt={`${performanceLevel} level`}
            className="object-cover w-96 h-96"
          />
          <div className="absolute inset-0 bg-linear-to-b from-transparent via-card/10 to-card/50" />
        </div>

        <div className="text-center space-y-6 p-6">
          <Badge className={`${levelStyles.className} px-4 py-1.5 text-base font-semibold border-2`}>
            {performanceLevel}
          </Badge>
          <div className="text-8xl font-bold bg-linear-to-br from-primary via-chart-2 to-primary bg-clip-text text-transparent">
            {overallScore}
          </div>
          <p className="text-xl text-foreground max-w-2xl mx-auto leading-relaxed font-medium">{overallAssessment}</p>
        </div>
      </CardContent>
    </Card>
  )
}
