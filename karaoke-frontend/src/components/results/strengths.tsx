import { Badge } from "@/components/ui/badge"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { CheckCircle2, AlertCircle, BicepsFlexed, EarOff } from "lucide-react"

interface StrengthsWeaknessesProps {
  strengths: string[]
  weaknesses: string[]
}

export function StrengthsWeaknesses({ strengths, weaknesses }: StrengthsWeaknessesProps) {
  return (
    <div className="grid md:grid-cols-2 gap-6">
      <Card className="border-2 border-success/20 shadow-lg">
        <CardHeader>
          <CardTitle className="text-success flex items-center gap-2">
            <CheckCircle2 className="w-5 h-5" />
            Your Strengths
          </CardTitle>
        </CardHeader>
        <CardContent className="space-y-2">
          {strengths.map((strength, idx) => (
            <Badge
              key={idx}
              variant="secondary"
              className="bg-success/10 text-success border-success/20 p-4 py-1.5 text-sm font-medium"
            >
              <BicepsFlexed className="w-4 h-4 mr-2 inline-block shrink-0" />
              {strength}
            </Badge>
          ))}
        </CardContent>
      </Card>

      <Card className="border-2 border-warning/20 shadow-lg">
        <CardHeader>
          <CardTitle className="text-warning flex items-center gap-2">
            <AlertCircle className="w-5 h-5" />
            Areas to Improve
          </CardTitle>
        </CardHeader>
        <CardContent className="space-y-2">
          {weaknesses.map((weakness, idx) => (
            <Badge
              key={idx}
              variant="secondary"
              className="bg-warning/10 text-warning border-warning/20 p-4 py-1.5 text-sm font-medium"
            >
              <EarOff className="w-4 h-4 mr-2 inline-block shrink-0" />
              {weakness}
            </Badge>
          ))}
        </CardContent>
      </Card>
    </div>
  )
}
