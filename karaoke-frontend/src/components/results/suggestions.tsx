import { Lightbulb } from "lucide-react"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"

interface SuggestionsCardProps {
  suggestions: string[]
}

export function SuggestionsCard({ suggestions }: SuggestionsCardProps) {
  if (suggestions.length === 0) return null

  return (
    <Card className="border-2 shadow-lg border-chart-5/20">
      <CardHeader>
        <CardTitle className="flex items-center gap-2 text-xl text-chart-5">
          <div className="p-2 bg-chart-5/10 rounded-lg">
            <Lightbulb className="w-5 h-5" />
          </div>
          Suggestions for Improvement
        </CardTitle>
      </CardHeader>
      <CardContent>
        <ul className="space-y-4">
          {suggestions.map((suggestion, idx) => (
            <li key={idx} className="flex gap-3">
              <span className="text-chart-5 font-bold text-lg shrink-0">•</span>
              <span className="text-muted-foreground leading-relaxed">{suggestion}</span>
            </li>
          ))}
        </ul>
      </CardContent>
    </Card>
  )
}
